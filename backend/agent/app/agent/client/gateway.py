import json
import re
import time
from typing import Any

from langchain.agents import create_agent
from langchain_core.messages import SystemMessage

from app.agent.dependencies import AgentDependencies
from app.agent.ports import AgentChatModelSlot
from app.agent.routing import (
    ALLOWED_TARGETS,
    RouteSource,
    RouteTarget,
    fallback_target,
)
from app.agent.state import AgentState
from app.agent.time_tool import _build_current_time_info
from app.agent.runtime import agent_invoke, extract_text
from app.shared.observability import classify_error, elapsed_ms, llm_model_name, log_event

# 路由重试次数：1 次原始 + 1 次重试，再失败就降级（PRD G1）
_ROUTE_ATTEMPTS = 2

# 支持确定性强制路由到 recommend_agent 的待确认动作类型
RECOMMEND_PENDING_ACTION_TYPES = {"COLLECTION_PROGRESS_UPDATE", "ADD_TO_WISHLIST", "SET_COLLECTION_TYPE"}

# 候选选择状态：任何用户回合都确定性交给 recommend_agent 处理选择/取消，
# 但明确确认词只对写入类待确认动作（ADD_TO_WISHLIST / SET_COLLECTION_TYPE / 进度更新）生效，
# 选择状态下的“确认”只是选择意图，不能被当成写入确认。
SUBJECT_RESOLUTION_PENDING_TYPE = "SUBJECT_RESOLUTION"

# 保守的确认词表: 仅精确匹配的简短肯定,拒绝否定词与含糊长文本
_CONFIRMATION_PHRASES = {
    "确认", "确定", "是", "是的", "好", "好的", "可以", "行",
    "执行", "按这个更新", "确认更新", "确认执行", "没问题",
}
_NEGATION_MARKERS = ("不", "取消", "算了", "不要", "等等", "别", "否")

# 取消表态词表：pending 存在时这些句子必须进 recommend_agent（PRD G3）。
# 不这么做的话 search_agent 没有清除工具，pending 会留到 600 秒 TTL 过期再被注入。
_CANCEL_MARKERS = ("取消", "算了", "不要了", "不用了", "不弄了", "放弃", "停下", "别弄")
# 上限：长句里的「不要」是修饰，不是取消表态
_CANCEL_MAX_CHARS = 12

# 写入意图 = 写入动词 + 可选填充词 + 收藏类型名。自然语言常在动词与类型名之间插词
# （如“添加到我的追番”“把这部设为在看”），连续短语匹配会漏，因此用正则。
_WRITE_VERBS = (
    r"(?:添加到|添加进|添加|标记为|标记成|标记|设置为|设为|设成|改成|改为|加入|加到|放入)"
)
_WRITE_FILLER = r"(?:我的|咱的|到|为|成|进|它|他|她|这个|这部|这些|那部)?"
_WRITE_TARGETS = r"(?:追番|在看|看过|搁置|抛弃|想看|愿望单)"
_WRITE_INTENT_RE = re.compile(_WRITE_VERBS + _WRITE_FILLER + _WRITE_TARGETS)

# 无类型名但仍是写入意图的旧短语（多指代推荐结果批量收藏）
_LEGACY_WRITE_PHRASES = ("收藏这些", "帮我收藏", "添加收藏", "开始追番")

_WRITE_NEGATION_MARKERS = ("不要", "别", "取消", "不想", "不")


def _is_explicit_confirmation(text: str) -> bool:
    t = text.strip().rstrip("。.!！?？").strip()
    if not t:
        return False
    # 先匹配完整肯定短语，再检查子串否定；
    # otherwise “没问题” is rejected because it contains “没”.
    if t in _CONFIRMATION_PHRASES:
        return True
    if any(m in t for m in _NEGATION_MARKERS):
        return False
    return False


def _is_cancel_request(text: str) -> bool:
    """识别短句形式的取消表态（「取消」「算了」「不要了」）。

    与 `_is_explicit_confirmation` 同一策略：只认短句精确表态，不猜长句语义。
    命中词前面带否定（「不取消」「别取消」）时不算取消——那就是在拒绝取消。
    """
    normalized = (text or "").strip().rstrip("。.!！?？~").strip()
    if not normalized or len(normalized) > _CANCEL_MAX_CHARS:
        return False
    for marker in _CANCEL_MARKERS:
        start = normalized.find(marker)
        while start >= 0:
            if not _negated_before(normalized, start):
                return True
            start = normalized.find(marker, start + 1)
    return False


def _negated_before(normalized: str, start: int) -> bool:
    prefix = normalized[max(0, start - 4):start]
    return any(prefix.endswith(marker) for marker in _WRITE_NEGATION_MARKERS)


def _is_explicit_recommendation_request(text: str) -> bool:
    """识别“写入/修改收藏”的确定性意图，用于强制路由 recommend_agent。

    只匹配 动词+类型名 的复合写入短语；纯查询即使含“追番/在看/收藏”也不匹配。
    """
    normalized = " ".join((text or "").split())
    if not normalized:
        return False
    for match in _WRITE_INTENT_RE.finditer(normalized):
        if not _negated_before(normalized, match.start()):
            return True
    for phrase in _LEGACY_WRITE_PHRASES:
        start = normalized.find(phrase)
        if start >= 0 and not _negated_before(normalized, start):
            return True
    return False


def _resolve_forced_pending_route(state: AgentState) -> dict[str, str] | None:
    """存在支持的待确认动作且当前问题为明确确认时,确定性强制路由 recommend_agent。"""
    pending = state.get("pending_action")
    pending_type = getattr(pending, "type", None)
    if pending_type is None:
        return None
    # 候选选择状态：任何回合都交给 recommend_agent；确认词不会触发写入，
    # 因为 execute_add_to_wishlist 只接受 ADD_TO_WISHLIST 待确认动作。
    if pending_type == SUBJECT_RESOLUTION_PENDING_TYPE:
        return {"routing": {"route_target": RouteTarget.RECOMMEND.value}}
    if pending_type not in RECOMMEND_PENDING_ACTION_TYPES:
        return None
    question = state.get("current_question") or ""
    if not (_is_explicit_confirmation(question) or _is_cancel_request(question)):
        return None
    # 确认与取消都进 recommend：确认走 execute_*，取消走 cancel_* 清 pending。
    # write_confirmed 不在这里改，取消回合的写入授权仍为 False。
    return {"routing": {"route_target": RouteTarget.RECOMMEND.value}}

# 历史窗口：路由只需近期意图。全量拼接让 gateway 成为长会话里最贵的调用（PRD G5）。
_HISTORY_MAX_MESSAGES = 12
_HISTORY_MAX_CHARS = 2000
_HISTORY_OMITTED_MARK = "（更早的对话已省略）"


def _recent_history_text(history: list[Any]) -> str:
    """取最近的若干条消息，总字符不超预算。最新一条永远保留（超预算则截断）。"""
    picked: list[str] = []
    used = 0
    for message in reversed(history):
        is_user = str(getattr(message, "type", "")).lower() == "human"
        line = f"{'用户' if is_user else '助手'}: {getattr(message, 'content', '')}"
        remaining = _HISTORY_MAX_CHARS - used
        if picked and (len(picked) >= _HISTORY_MAX_MESSAGES or len(line) > remaining):
            break
        if len(line) > remaining:
            # 单条就超预算：截断而不是整段丢弃，最新消息不能被静默吃掉
            line = line[: max(remaining - 1, 0)] + "…"
        picked.append(line)
        used += len(line)
    picked.reverse()
    if not picked:
        return "(无)"
    text = "\n".join(picked)
    if len(picked) < len(history):
        return f"{_HISTORY_OMITTED_MARK}\n{text}"
    return text


# 提示词含 JSON 示例花括号,不能走 str.format();仅替换占位符
def _build_gateway_prompt(state: AgentState, dependencies: AgentDependencies) -> str:
    template = dependencies.prompt_repository.get("client_gateway_prompt", "client/gateway_prompt.md")
    history = list(state.get("history_messages") or [])
    history_text = _recent_history_text(history)
    question = state.get("current_question") or (getattr(history[-1], "content", "") if history else "")
    return (template
            .replace("{date}", _build_current_time_info()["date"])
            .replace("{history}", history_text or "(无)")
            .replace("{question}", question))


def _resolve_routing_result(raw_payload: Any) -> dict[str, str]:
    """解析 gateway 结构化路由结果;非法输入抛 ValueError。"""
    if not isinstance(raw_payload, dict):
        raise ValueError("gateway 载荷必须是映射")
    messages = raw_payload.get("messages") or []
    if not messages:
        raise ValueError("gateway 载荷 messages 不能为空")
    # 部分模型返回 content 块列表,用 extract_text 统一抽取文本
    content = extract_text(messages[-1])
    if not content.strip():
        raise ValueError("gateway 最后一条消息 content 为空")
    try:
        data = json.loads(content.strip())
    except json.JSONDecodeError as exc:
        raise ValueError("gateway 返回的 JSON 无效") from exc
    # JSON 合法但非对象（"x"/123/true/["a"]）→ 与其余判定一致抛 ValueError。
    target = str(data.get("route_target") or "").strip() if isinstance(data, dict) else ""
    if target not in ALLOWED_TARGETS:
        raise ValueError(f"不支持的 route_target: {target}")
    return {"route_target": target}


def _route_via_llm(
    state: AgentState, dependencies: AgentDependencies
) -> tuple[dict[str, str], RouteSource, int]:
    """LLM 路由：失败重试一次，再失败按关键词兜底。

    返回 (routing, route_source, retryCount)。解析器本身仍然抛错，
    捕获只在这里——“路由失败不该打掉整轮对话”（PRD G1）。
    """
    llm = dependencies.llm_factory.create(slot=AgentChatModelSlot.CLIENT_ROUTE)
    model_name = llm_model_name(llm)
    agent = create_agent(
        model=llm,
        system_prompt=SystemMessage(content=_build_gateway_prompt(state, dependencies)),
    )
    attempts_made = 0
    for _attempt in range(_ROUTE_ATTEMPTS):
        attempts_made += 1
        try:
            result = agent_invoke(
                agent,
                list(state.get("history_messages") or []),
                slot=AgentChatModelSlot.CLIENT_ROUTE.value,
                provider=dependencies.llm_factory.provider,
                model=model_name,
            )
            return _resolve_routing_result(result.payload), "llm", attempts_made - 1
        except Exception as exc:  # noqa: BLE001 - 路由是增强项，任何失败都不能致命
            # 只在还有下一次尝试时记 retry；最后一次失败由 agent.route.completed 的
            # routeSource=fallback 表达，不重复计数。
            if attempts_made < _ROUTE_ATTEMPTS:
                log_event(
                    "agent.route.retry",
                    retryCount=attempts_made,
                    errorType=classify_error(exc),
                )
    target = fallback_target(state.get("current_question") or "")
    return {"route_target": target}, "fallback", attempts_made - 1


def build_gateway_router(dependencies: AgentDependencies):
    def gateway_router(state: AgentState) -> dict[str, Any]:
        started = time.perf_counter()
        # 服务端确定性判定“当前回合是否明确确认写入”；模型无法通过工具参数改写此标志。
        question = state.get("current_question") or ""
        confirmed = _is_explicit_confirmation(question)
        forced = _resolve_forced_pending_route(state)
        if forced is not None:
            routing, source, retry_count = forced["routing"], "pending", 0
        elif _is_explicit_recommendation_request(question):
            routing = {"route_target": RouteTarget.RECOMMEND.value}
            source, retry_count = "write_intent", 0
        else:
            routing, source, retry_count = _route_via_llm(state, dependencies)
        log_event(
            "agent.route.completed",
            routeSource=source,
            routeTarget=routing.get("route_target"),
            routeLatencyMs=elapsed_ms(started),
            retryCount=retry_count,
        )
        return {"routing": routing, "write_confirmed": confirmed, "route_source": source}

    return gateway_router
