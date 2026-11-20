import json

from langchain.agents import create_agent
from langchain_core.messages import AIMessage, SystemMessage

from app.admin.ports import PromptRepository
from app.agent.budget_middleware import build_domain_middleware
from app.agent.ports import AgentChatModelSlot, AgentLlmFactoryPort, AgentRuntimeBudget
from app.agent.state import AgentState
from app.agent.runtime import agent_stream
from app.chat.event_sink import emit_answer_delta, emit_thinking_delta
from app.shared.observability import llm_model_name
from app.chat.pending_action import PendingAction
from app.agent.client.actions.collection_type import collection_type_label


def _build_pending_context(pending: PendingAction) -> str:
    if pending.type == "SUBJECT_RESOLUTION":
        candidates = "\n".join(
            f"  {i + 1}. {c.subject_name}（subjectId={c.subject_id}）"
            for i, c in enumerate(pending.candidates)
        )
        target = getattr(pending, "collection_type", None)
        intent = "加入「想看」" if target is None else f"设置为「{collection_type_label(target)}」"
        target_line = "" if target is None else f"- 选中后目标类型: {collection_type_label(target)}（type={target}）\n"
        return (
            "\n\n【待选择候选】\n"
            f"用户按标题请求{intent}，但解析出多个候选，正在等待用户选择。这是选择状态，不是写入确认：\n"
            f"- 类型: {pending.type}\n"
            f"- 原始查询: {pending.query}\n"
            f"{target_line}"
            f"- 过期时间: {pending.expires_at.isoformat()}\n"
            f"- 候选:\n{candidates}\n"
            "把候选按序号展示给用户并请其选择；用户选择后只能调用 select_resolved_subject 传入序号或唯一候选名称，"
            "不得自行编造 subjectId，也不得把「确认/好」等词语当作写入确认；用户取消或转向无关新查询时清理该状态。"
        )
    if pending.type == "ADD_TO_WISHLIST":
        return (
            "\n\n【待确认动作】\n"
            "用户有待确认加入「想看」的番剧。执行必须使用系统注入的待确认条目,不得要求用户提供或自行编造:\n"
            f"- 类型: {pending.type}\n"
            f"- 过期时间: {pending.expires_at.isoformat()}\n"
            f"- 条目: {json.dumps([i.model_dump(by_alias=True) for i in pending.items], ensure_ascii=False)}\n"
        )
    if pending.type == "SET_COLLECTION_TYPE":
        change = (
            f"从「{collection_type_label(pending.current_type)}」改为「{collection_type_label(pending.target_type)}」"
            if pending.action == "CHANGE"
            else f"加入「{collection_type_label(pending.target_type)}」"
        )
        return (
            "\n\n【待确认动作】\n"
            f"用户有待确认的收藏类型设置：把《{pending.subject_name}》{change}。"
            "执行必须使用系统注入的待确认动作,不得要求用户提供或自行编造 subjectId/类型:\n"
            f"- 类型: {pending.type}\n"
            f"- 条目: subjectId={pending.subject_id}（{pending.subject_name}）\n"
            f"- 变更: {change}（targetType={pending.target_type}, currentType={pending.current_type}）\n"
            f"- 过期时间: {pending.expires_at.isoformat()}\n"
            "必须先向用户展示该变更并取得明确确认后才调用 execute_set_collection_type；用户含糊、否定或过期时不写入。"
        )
    preview_id = getattr(pending, "preview_id", None)
    items = getattr(pending, "items", [])
    return (
        "\n\n【待确认动作】\n"
        "用户有一个追番进度更新等待确认。写入必须使用以下 previewId,不得要求用户提供或自行编造:\n"
        f"- 类型: {pending.type}\n"
        f"- previewId: {preview_id}\n"
        f"- 过期时间: {pending.expires_at.isoformat()}\n"
        f"- 明细: {json.dumps([i.model_dump(by_alias=True) for i in items], ensure_ascii=False)}\n"
        "若执行返回 PREVIEW_CHANGED,必须先向用户展示新预览并再次询问确认,不得直接执行。"
    )


def run_domain_agent(
        state,
        *,
        slot: AgentChatModelSlot,
        tools: list,
        prompt_key: str,
        prompt_path: str,
        llm_factory: AgentLlmFactoryPort,
        prompt_repository: PromptRepository,
        runtime_budget: AgentRuntimeBudget,
        include_pending_action: bool = False,
) -> dict:
    prompt = prompt_repository.get(prompt_key, prompt_path)
    pending = state.get("pending_action") if include_pending_action else None
    if pending is not None:
        prompt += _build_pending_context(pending)
    llm = llm_factory.create(slot=slot)
    model_name = llm_model_name(llm)
    agent = create_agent(
        model=llm,
        tools=tools,
        system_prompt=SystemMessage(content=prompt),
        state_schema=AgentState,
        middleware=build_domain_middleware(tools, runtime_budget),
    )
    stream = agent_stream(
        agent,
        list(state.get("history_messages") or []),
        initial_state=state,
        on_model_delta=emit_answer_delta,
        on_thinking_delta=emit_thinking_delta,
        slot=slot.value,
        provider=llm_factory.provider,
        model=model_name,
        recursion_limit=runtime_budget.recursion_limit,
    )
    text = stream["streamed_text"]
    return {
        "result": text,
        "messages": [AIMessage(content=text)],
        # 工具在内层图写的意图必须显式回传，否则外层 navigation_emitter 永不执行（design D1）
        "navigation_intent": stream.get("navigation_intent"),
    }
