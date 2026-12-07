import asyncio
import logging
import time
from collections.abc import AsyncIterator
from dataclasses import dataclass
from typing import Any, Awaitable, Callable

from app.chat.event_sink import reset_event_sink, set_event_sink
from app.chat.events import AgentEvent, AgentEventType
from app.shared.observability import (
    classify_error,
    elapsed_ms,
    get_session_hash,
    get_user_hash,
    log_event,
)
from app.chat.pending_events import PendingActionEvent

logger = logging.getLogger(__name__)

@dataclass
class StreamConfig:
    workflow: Any
    build_initial_state: Callable[[], dict]
    recursion_limit: int
    extract_final_content: Callable[[dict], str] | None = None
    map_exception: Callable[[Exception], str] | None = None
    on_answer_completed: Callable[[str, list[str]], Awaitable[None] | None] | None = None
    on_pending_action: Callable[[PendingActionEvent], Awaitable[None] | None] | None = None

def _build_agent_event(payload: AgentEvent | dict) -> AgentEvent | None:
    if isinstance(payload, AgentEvent):
        return payload
    if not isinstance(payload, dict):
        return None
    content = payload.get("content")
    if not isinstance(content, dict):
        return None
    try:
        event_type = AgentEventType(payload.get("type"))
    except ValueError:
        event_type = AgentEventType.STATUS
    node = content.get("node")
    return AgentEvent(
        type=event_type,
        text=content.get("text"),
        state=content.get("state"),
        message=content.get("message"),
        result=content.get("result"),
        name=content.get("name"),
        node=node,
        parent_node=content.get("parent_node"),
        arguments=content.get("arguments"),
        meta=payload.get("meta") if isinstance(payload.get("meta"), dict) else {},
    )

def _extract_route_target(latest_state: dict) -> str | None:
    routing = latest_state.get("routing") or {}
    target = routing.get("route_target")
    return target if isinstance(target, str) and target else None

def _extract_route_source(latest_state: dict) -> str | None:
    source = latest_state.get("route_source")
    return source if isinstance(source, str) and source else None

async def stream_agent_events(config: StreamConfig) -> AsyncIterator[AgentEvent]:
    state = config.build_initial_state()
    queue: asyncio.Queue = asyncio.Queue()
    loop = asyncio.get_running_loop()

    class _QueueEventSink:
        def emit(self, event: AgentEvent) -> None:
            try:
                running_loop = asyncio.get_running_loop()
            except RuntimeError:
                running_loop = None
            if running_loop is loop:
                queue.put_nowait(("emitted", event))
            else:
                loop.call_soon_threadsafe(queue.put_nowait, ("emitted", event))

    emitter_token = set_event_sink(_QueueEventSink())
    latest_state: dict = {}
    aggregated_answer: list[str] = []
    used_tools: list[str] = []
    has_streamed = False
    has_error = False
    request_started = time.perf_counter()
    first_answer_at: float | None = None
    success = False
    error_type: str | None = None

    async def produce():
        nonlocal latest_state
        try:
            async for mode, chunk in config.workflow.astream(
                state,
                stream_mode=["values"],
                config={"recursion_limit": config.recursion_limit},
            ):
                if mode == "values" and isinstance(chunk, dict):
                    latest_state = chunk
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            logger.exception("Agent 工作流执行异常")
            await queue.put(("error", exc))
        finally:
            await queue.put(("done", None))

    producer = asyncio.create_task(produce())
    try:
        while True:
            kind, payload = await queue.get()
            if kind == "done":
                break
            if kind == "error":
                has_error = True
                error_type = classify_error(payload)
                text = config.map_exception(payload) if config.map_exception else "处理请求时出错，请重试"
                yield AgentEvent(type=AgentEventType.ANSWER, text=text)
                yield AgentEvent(
                    type=AgentEventType.STATUS,
                    state="error",
                    message=text,
                    meta={"workflow": "error"},
                )
                continue
            event = _build_agent_event(payload)
            if event is None:
                continue
            if event.type is AgentEventType.ANSWER and event.text:
                if first_answer_at is None:
                    first_answer_at = time.perf_counter()
                has_streamed = True
                aggregated_answer.append(event.text)
            if (
                event.type is AgentEventType.FUNCTION_CALL
                and event.state == "start"
                and event.name
                and event.name not in used_tools
            ):
                used_tools.append(event.name)
            yield event

        if not has_streamed and not has_error and config.extract_final_content:
            text = config.extract_final_content(latest_state)
            if text:
                if first_answer_at is None:
                    first_answer_at = time.perf_counter()
                aggregated_answer.append(text)
                yield AgentEvent(type=AgentEventType.ANSWER, text=text)

        success = not has_error
    except asyncio.CancelledError:
        error_type = "CLIENT_DISCONNECTED"
        success = False
        raise
    except Exception as exc:
        error_type = classify_error(exc)
        success = False
        raise
    finally:
        first_token_ms = None
        if first_answer_at is not None:
            first_token_ms = round((first_answer_at - request_started) * 1000)
        log_event(
            "agent.request.completed",
            sessionHash=get_session_hash(),
            userHash=get_user_hash(),
            routeTarget=_extract_route_target(latest_state),
            routeSource=_extract_route_source(latest_state),
            durationMs=elapsed_ms(request_started),
            firstTokenMs=first_token_ms,
            toolCount=len(used_tools),
            success=success,
            errorType=error_type,
        )
        reset_event_sink(emitter_token)
        if not producer.done():
            producer.cancel()
