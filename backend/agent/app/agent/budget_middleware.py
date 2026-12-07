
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

MODEL_LIMIT_FINAL_TEXT = "本轮处理步骤已达上限，为避免重复调用已停止。请缩小问题范围后重试。"

MODEL_LIMIT_MARKER = "model_call"

RETRY_DELAY_SECONDS = 0.2

class ObservedToolCallLimitMiddleware(ToolCallLimitMiddleware):

    def __init__(self, *, run_limit: int) -> None:
        super().__init__(run_limit=run_limit, exit_behavior="continue")

    def _observe(self, update: dict[str, Any] | None) -> dict[str, Any] | None:
        if not isinstance(update, dict):
            return update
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
    from app.agent.middleware import get_tool_name, is_retryable_read

    eligible = {get_tool_name(tool) for tool in tools if is_retryable_read(get_tool_name(tool))}

    async def _call_again(
        request: ToolCallRequest,
        handler: Callable[[ToolCallRequest], Awaitable[ToolMessage | None]],
        tool_name: str,
    ) -> ToolMessage | None:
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
    from app.agent.middleware import build_tool_status_middleware

    return [
        build_tool_status_middleware(),
        ObservedToolCallLimitMiddleware(run_limit=runtime_budget.tool_call_limit),
        ObservedModelCallLimitMiddleware(run_limit=runtime_budget.model_call_limit),
        build_readonly_tool_retry_middleware(tools),
    ]
