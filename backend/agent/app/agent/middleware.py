import json
import time
from typing import Any, Awaitable, Callable

from langchain.agents.middleware import wrap_tool_call
from langchain.messages import ToolMessage
from langchain.tools.tool_node import ToolCallRequest

from app.chat.event_sink import emit_function_call
from app.shared.observability import elapsed_ms, log_event

_REGISTERED: dict[str, str] = {}  # tool_name -> display_name（工具名到展示名）
# 允许「瞬时失败重试一次」的显式白名单（design D4）。默认拒绝，不从名称/HTTP 方法推断。
_RETRYABLE_READ_TOOLS: set[str] = set()


def get_tool_name(tool_obj: Any) -> str:
    name = getattr(tool_obj, "name", None)
    if isinstance(name, str) and name.strip():
        return name.strip()
    callable_name = getattr(tool_obj, "__name__", None)
    if isinstance(callable_name, str) and callable_name.strip():
        return callable_name.strip()
    return "UNKNOWN_TOOL_NAME"


def tool_call_status(
    *,
    display_name: str | None = None,
    retryable_read: bool = False,
) -> Callable:
    """登记工具的展示名，并声明它能否安全重试。

    ``retryable_read`` 默认 ``False``：新增工具天然不可重试，只有审查过副作用后
    才能显式打开。写操作、PendingAction 状态变更与导入工具永远不开。
    """

    def _decorate(tool_obj):
        resolved_name = get_tool_name(tool_obj)
        _REGISTERED[resolved_name] = display_name or resolved_name
        if retryable_read:
            _RETRYABLE_READ_TOOLS.add(resolved_name)
        else:
            _RETRYABLE_READ_TOOLS.discard(resolved_name)
        return tool_obj

    return _decorate


def is_retryable_read(tool_name: str) -> bool:
    """该工具是否被显式标为可重试的只读工具。

    读取入口在这里公开：``budget_middleware`` 不得直接 import ``_RETRYABLE_READ_TOOLS``
    这个私有可变集合（见 ``directory-structure.md`` 的模块职责表）。
    """
    return tool_name in _RETRYABLE_READ_TOOLS


def _format_arguments(tool_args: Any) -> str:
    if isinstance(tool_args, (dict, list)):
        return json.dumps(tool_args, ensure_ascii=False, default=str)
    return str(tool_args)


def build_tool_status_middleware():
    """对被 @tool_call_status 标注的工具发送 function_call start/end/error 事件。"""

    @wrap_tool_call
    async def _tool_status_middleware(
        request: ToolCallRequest,
        handler: Callable[[ToolCallRequest], Awaitable[ToolMessage | None]],
    ) -> ToolMessage | None:
        tool_call = request.tool_call if isinstance(request.tool_call, dict) else {}
        tool_name = str(tool_call.get("name") or "").strip()
        tool_call_id = str(tool_call.get("id") or "tool_call").strip() or "tool_call"
        if not tool_name or tool_name not in _REGISTERED:
            return await handler(request)

        display_name = _REGISTERED[tool_name]
        emit_function_call(
            node=f"tool:{tool_name}",
            state="start",
            message=f"正在调用 {display_name}",
            name=display_name,
            arguments=_format_arguments(tool_call.get("args")),
        )
        started = time.perf_counter()
        try:
            result = await handler(request)
        except Exception as exc:
            # P2: 不 re-raise,保留吞异常→SSE error 事件→返回错误 ToolMessage 的既有行为,
            # 只在失败时补充结构化日志。
            log_event(
                "agent.tool.completed",
                toolName=tool_name,
                durationMs=elapsed_ms(started),
                success=False,
                errorType="TOOL_INTERNAL_ERROR",
            )
            emit_function_call(
                node=f"tool:{tool_name}",
                state="end",
                result="error",
                message=f"{display_name} 调用失败",
                name=display_name,
            )
            return ToolMessage(content=json.dumps({"error": str(exc)}, ensure_ascii=False), tool_call_id=tool_call_id)
        log_event(
            "agent.tool.completed",
            toolName=tool_name,
            durationMs=elapsed_ms(started),
            success=True,
        )
        emit_function_call(
            node=f"tool:{tool_name}",
            state="end",
            result="success",
            message=f"{display_name} 调用成功",
            name=display_name,
        )
        return result

    return _tool_status_middleware
