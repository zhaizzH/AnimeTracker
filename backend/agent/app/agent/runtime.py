import asyncio
import contextvars
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from typing import Any, Callable

from langchain_core.messages import HumanMessage

from app.agent.budget_middleware import MODEL_LIMIT_MARKER
from app.shared.observability import classify_error, elapsed_ms, log_event


def _run_async(coro: Any) -> Any:
    """在同步上下文安全执行异步协程;保留当前 contextvars(事件总线 emitter)。"""
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None

    if loop and loop.is_running():
        current_context = contextvars.copy_context()
        with ThreadPoolExecutor(max_workers=1) as pool:
            return pool.submit(current_context.run, asyncio.run, coro).result()
    return asyncio.run(coro)


def extract_text(chunk: Any) -> str:
    content = getattr(chunk, "content", None)
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                parts.append(str(item.get("text") or ""))
        return "".join(parts)
    return ""


def _normalize_history_messages(history_messages: list[Any] | str | None) -> list[Any]:
    if isinstance(history_messages, list):
        return list(history_messages)
    if history_messages is None:
        return []
    return [HumanMessage(content=str(history_messages))]


def _extract_reasoning_content_from_chunk(chunk: Any) -> str:
    parts: list[str] = []
    seen: set[str] = set()
    for raw in (
        getattr(chunk, "reasoning_content", None),
        (getattr(chunk, "additional_kwargs", None) or {}).get("reasoning_content"),
    ):
        if not isinstance(raw, str):
            continue
        normalized = raw.strip()
        if normalized and normalized not in seen:
            # 保留分块边界与有意的空格。仅丢弃空白分块和完全重复的载荷。
            parts.append(raw)
            seen.add(normalized)
    return "".join(parts)


@dataclass(frozen=True)
class _AgentInvokeResult:
    payload: Any


def _extract_usage(messages: list[Any]) -> tuple[int | None, int | None, int | None]:
    """从最后一条 AI 消息提取 usage_metadata;不可靠时返回 (None, None, None)。

    绝不根据文本长度伪造 token 数。
    """
    for message in reversed(messages):
        if str(getattr(message, "type", "") or "").lower() != "ai":
            continue
        meta = getattr(message, "usage_metadata", None)
        if isinstance(meta, dict):
            return (
                meta.get("input_tokens"),
                meta.get("output_tokens"),
                meta.get("total_tokens"),
            )
        return None, None, None
    return None, None, None


def _extract_budget_final_text(state: dict[str, Any]) -> str:
    """取出预算降级消息的正文；没有内部标记时返回空串。

    模型预算命中时，中间件注入的 AIMessage 不经过 model 流式节点，只靠增量收集
    会得到空回答。这里只认显式标记，不做「末条 AI 回退」——那会重复发射正常回答。
    """
    for message in reversed(list(state.get("messages") or [])):
        if str(getattr(message, "type", "") or "").lower() != "ai":
            continue
        kwargs = getattr(message, "additional_kwargs", None) or {}
        if kwargs.get("agent_budget_limit") != MODEL_LIMIT_MARKER:
            return ""
        return extract_text(message)
    return ""


def agent_invoke(
    agent_instance: Any,
    history_messages: list[Any] | str,
    *,
    slot: str | None = None,
    provider: str | None = None,
    model: str | None = None,
) -> _AgentInvokeResult:
    started = time.perf_counter()
    messages: list[Any] = []
    success = False
    error_type = None
    try:
        payload = {"messages": _normalize_history_messages(history_messages)}
        raw_result = _run_async(agent_instance.ainvoke(payload))
        messages = list(raw_result.get("messages") or []) if isinstance(raw_result, dict) else []
        success = True
        return _AgentInvokeResult(payload=raw_result)
    except Exception as exc:
        error_type = classify_error(exc)
        raise
    finally:
        input_tokens, output_tokens, total_tokens = _extract_usage(messages)
        log_event(
            "agent.model.completed",
            slot=slot,
            provider=provider,
            model=model,
            durationMs=elapsed_ms(started),
            success=success,
            errorType=error_type,
            inputTokens=input_tokens,
            outputTokens=output_tokens,
            totalTokens=total_tokens,
        )


def agent_stream(
    agent_instance: Any,
    history_messages: list[Any] | str,
    initial_state: dict | None = None,
    on_model_delta: Callable[[str], None] | None = None,
    on_thinking_delta: Callable[[str], None] | None = None,
    *,
    slot: str | None = None,
    provider: str | None = None,
    model: str | None = None,
    recursion_limit: int,
) -> dict[str, Any]:
    started = time.perf_counter()
    first_token_at: float | None = None
    latest_state: dict[str, Any] = {}
    success = False
    error_type = None
    try:
        normalized = _normalize_history_messages(history_messages)
        input_payload = {**(initial_state or {}), "messages": normalized}

        async def _collect():
            nonlocal first_token_at
            answer_chunks: list[str] = []
            thinking_chunks: list[str] = []
            latest_state_inner: dict[str, Any] = {}
            is_answering = False
            async for raw_event in agent_instance.astream(
                input_payload,
                stream_mode=["messages", "values"],
                config={"recursion_limit": recursion_limit},
            ):
                if not (isinstance(raw_event, tuple) and len(raw_event) == 2):
                    continue
                mode, payload = raw_event
                if mode == "values":
                    if isinstance(payload, dict):
                        latest_state_inner = payload
                    continue
                if mode != "messages":
                    continue
                if not (isinstance(payload, tuple) and len(payload) == 2):
                    continue
                message_chunk, metadata = payload
                if str((metadata or {}).get("langgraph_node") or "") != "model":
                    continue
                if not is_answering:
                    thinking = _extract_reasoning_content_from_chunk(message_chunk)
                    if thinking:
                        thinking_chunks.append(thinking)
                        if on_thinking_delta is not None:
                            on_thinking_delta(thinking)
                delta = extract_text(message_chunk)
                if delta:
                    if first_token_at is None:
                        first_token_at = time.perf_counter()
                    is_answering = True
                    answer_chunks.append(delta)
                    if on_model_delta is not None:
                        on_model_delta(delta)
            # 预算降级消息只存在于最终 values，必须在这里补进回答流。
            budget_text = _extract_budget_final_text(latest_state_inner)
            if budget_text:
                if first_token_at is None:
                    first_token_at = time.perf_counter()
                # 已有正文时另起一段，避免拼接成一句
                delta = f"\n\n{budget_text}" if answer_chunks else budget_text
                answer_chunks.append(delta)
                if on_model_delta is not None:
                    on_model_delta(delta)
            return answer_chunks, thinking_chunks, latest_state_inner

        answer_chunks, thinking_chunks, latest_state = _run_async(_collect())
        success = True
        return {
            "streamed_text": "".join(answer_chunks),
            "streamed_thinking": "".join(thinking_chunks),
            # 嵌套图（create_agent）的 state 与调用方隔离，意图只在这里可见，
            # 不回传则外层条件边永远读不到（design D1）。
            "navigation_intent": latest_state.get("navigation_intent"),
        }
    except Exception as exc:
        error_type = classify_error(exc)
        raise
    finally:
        first_token_ms = None
        if first_token_at is not None:
            first_token_ms = round((first_token_at - started) * 1000)
        input_tokens, output_tokens, total_tokens = _extract_usage(list(latest_state.get("messages") or []))
        log_event(
            "agent.model.completed",
            slot=slot,
            provider=provider,
            model=model,
            durationMs=elapsed_ms(started),
            firstTokenMs=first_token_ms,
            success=success,
            errorType=error_type,
            inputTokens=input_tokens,
            outputTokens=output_tokens,
            totalTokens=total_tokens,
        )
