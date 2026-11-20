"""域 agent 的调用预算中间件（design D2 / D5）。

两个子类只观察内建限制中间件的 update，不复制计数与拦截算法：

- ``ObservedToolCallLimitMiddleware``：工具超限后继续本轮，把后续调用替换成说明性
  ``ToolMessage``，并记 ``agent.tool.limit``。
- ``ObservedModelCallLimitMiddleware``：模型超限时把内建英文提示换成固定中文降级
  消息并打内部标记，让 ``runtime._collect`` 能把它补进回答流。

同步/异步 hook 各覆写一次，且异步实现直接调用父类的**同步**实现：内建的
``aafter_model`` / ``abefore_model`` 会动态转调 ``self.<sync hook>``，若异步入口再走
父类异步实现，命中会被记两次日志。
"""

from __future__ import annotations

import asyncio
import json
from typing import Any, Awaitable, Callable

from langchain.agents.middleware import wrap_tool_call
from langchain.agents.middleware.model_call_limit import ModelCallLimitMiddleware
from langchain.agents.middleware.tool_call_limit import ToolCallLimitMiddleware
from langchain.agents.middleware.types import hook_config
from langchain.messages import AIMessage, ToolMessage
from langchain.tools.tool_node import ToolCallRequest

from app.adapters.transient import is_transient_exception
from app.agent.ports import AgentRuntimeBudget
from app.shared.observability import log_event

# 用户可见的固定降级文案：只在模型调用预算耗尽时出现。
MODEL_LIMIT_FINAL_TEXT = "本轮处理步骤已达上限，为避免重复调用已停止。请缩小问题范围后重试。"

# AIMessage.additional_kwargs 上的内部标记，仅用于 runtime 识别，不进 SSE meta。
MODEL_LIMIT_MARKER = "model_call"

# 只读重试：一次就够，固定等待，不启用 jitter。测试把它改成 0 以免真实等待。
RETRY_DELAY_SECONDS = 0.2


class ObservedToolCallLimitMiddleware(ToolCallLimitMiddleware):
    """工具调用上限；超限后继续本轮，让模型基于已有结果作答。"""

    def __init__(self, *, run_limit: int) -> None:
        # thread_limit 不用：本项目没有 checkpointer，每轮重建内层 agent，
        # 跨 run 累计无从持久化。run_limit 才是「单次 run」预算。
        super().__init__(run_limit=run_limit, exit_behavior="continue")

    def _observe(self, update: dict[str, Any] | None) -> dict[str, Any] | None:
        if not isinstance(update, dict):
            return update
        # continue 分支的 messages 只含被拦调用的说明性 ToolMessage。
        blocked = sum(1 for m in update.get("messages") or [] if isinstance(m, ToolMessage))
        if blocked:
            log_event("agent.tool.limit", toolLimitHit=blocked)
        return update

    @hook_config(can_jump_to=["end"])
    def after_model(self, state, runtime):  # noqa: ANN001, ANN201 - 覆写父类签名
        return self._observe(super().after_model(state, runtime))

    @hook_config(can_jump_to=["end"])
    async def aafter_model(self, state, runtime):  # noqa: ANN001, ANN201 - 覆写父类签名
        return self._observe(super().after_model(state, runtime))


class ObservedModelCallLimitMiddleware(ModelCallLimitMiddleware):
    """模型调用上限；命中后以固定中文降级消息收尾，而不是英文框架提示。"""

    def __init__(self, *, run_limit: int) -> None:
        super().__init__(run_limit=run_limit, exit_behavior="end")

    def _observe(self, update: dict[str, Any] | None) -> dict[str, Any] | None:
        if not isinstance(update, dict) or update.get("jump_to") != "end":
            return update
        log_event("agent.model.limit", modelLimitHit=1)
        return {
            **update,
            "messages": [
                AIMessage(
                    content=MODEL_LIMIT_FINAL_TEXT,
                    additional_kwargs={"agent_budget_limit": MODEL_LIMIT_MARKER},
                )
            ],
        }

    @hook_config(can_jump_to=["end"])
    def before_model(self, state, runtime):  # noqa: ANN001, ANN201 - 覆写父类签名
        return self._observe(super().before_model(state, runtime))

    @hook_config(can_jump_to=["end"])
    async def abefore_model(self, state, runtime):  # noqa: ANN001, ANN201 - 覆写父类签名
        return self._observe(super().before_model(state, runtime))


def _is_retryable_tool_message(result: Any) -> bool:
    """结构化结果重试判据：``error=true`` 且标了 ``retryable`` / ``indeterminate``。

    写工具的 ``UNKNOWN`` 永远不会进入这里——它们根本没有只读标记。
    """
    content = getattr(result, "content", None)
    if not isinstance(content, str):
        return False
    try:
        payload = json.loads(content)
    except (TypeError, ValueError):
        return False
    if not isinstance(payload, dict) or payload.get("error") is not True:
        return False
    return bool(payload.get("retryable") or payload.get("indeterminate"))


def build_readonly_tool_retry_middleware(tools: list[Any]):
    """对显式标记的只读工具做一次结果感知重试（design D2 重试判据）。

    放在工具状态中间件内层：一次逻辑调用只发一组 start/end，重试只多一条
    ``agent.tool.retry`` 日志，不额外占用工具调用预算。
    """
    from app.agent.middleware import get_tool_name, is_retryable_read

    eligible = {get_tool_name(tool) for tool in tools if is_retryable_read(get_tool_name(tool))}

    async def _call_again(
        request: ToolCallRequest,
        handler: Callable[[ToolCallRequest], Awaitable[ToolMessage | None]],
        tool_name: str,
    ) -> ToolMessage | None:
        """重试一次（固定一次）。第二次的可重试错误原样返回；
        第二次的瞬时异常重新抛给外层状态中间件。"""
        log_event("agent.tool.retry", toolName=tool_name, retryCount=1)
        await asyncio.sleep(RETRY_DELAY_SECONDS)
        return await handler(request)

    @wrap_tool_call
    async def _readonly_retry_middleware(
        request: ToolCallRequest,
        handler: Callable[[ToolCallRequest], Awaitable[ToolMessage | None]],
    ) -> ToolMessage | None:
        tool_call = request.tool_call if isinstance(request.tool_call, dict) else {}
        tool_name = str(tool_call.get("name") or "").strip()
        if tool_name not in eligible:
            return await handler(request)
        try:
            result = await handler(request)
        except Exception as exc:
            if not is_transient_exception(exc):
                raise
            return await _call_again(request, handler, tool_name)
        if not _is_retryable_tool_message(result):
            return result
        return await _call_again(request, handler, tool_name)

    return _readonly_retry_middleware


def build_domain_middleware(tools: list[Any], runtime_budget: AgentRuntimeBudget) -> list[Any]:
    """域 agent 的中间件链。列表靠前者在外层。

    工具状态中间件放第一位：一次逻辑工具调用（含后续切片加入的内部重试）只发一组
    start/end；被预算拦下的调用不会产生任何状态帧。
    """
    from app.agent.middleware import build_tool_status_middleware

    return [
        build_tool_status_middleware(),
        ObservedToolCallLimitMiddleware(run_limit=runtime_budget.tool_call_limit),
        ObservedModelCallLimitMiddleware(run_limit=runtime_budget.model_call_limit),
        build_readonly_tool_retry_middleware(tools),
    ]
