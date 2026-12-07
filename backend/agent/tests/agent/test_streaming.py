import pytest

from app.chat.events import AgentEventType
from app.chat.streaming import StreamConfig, stream_agent_events

class _FallbackWorkflow:
    async def astream(self, _state, stream_mode, config=None):
        assert stream_mode == ["values"]
        yield "values", {"result": "fallback answer"}

class _ExplodingWorkflow:
    async def astream(self, _state, stream_mode, config=None):
        yield "values", {}
        raise RuntimeError("llm down")

@pytest.mark.asyncio
async def test_fallback_answer_is_emitted() -> None:
    events = [
        event
        async for event in stream_agent_events(
            StreamConfig(
                workflow=_FallbackWorkflow(),
                build_initial_state=lambda: {},
                recursion_limit=60,
                extract_final_content=lambda state: state.get("result", ""),
            )
        )
    ]

    assert [event.type for event in events] == [AgentEventType.ANSWER]
    assert events[0].text == "fallback answer"

@pytest.mark.asyncio
async def test_streaming_does_not_persist() -> None:
    saved: list[str] = []

    async def save_answer(answer: str, _tools: list[str]) -> None:
        saved.append(answer)

    events = [
        event
        async for event in stream_agent_events(
            StreamConfig(
                workflow=_FallbackWorkflow(),
                build_initial_state=lambda: {},
                recursion_limit=60,
                extract_final_content=lambda state: state.get("result", ""),
                on_answer_completed=save_answer,
            )
        )
    ]

    assert events[0].text == "fallback answer"
    assert saved == [], "落库必须由 ChatRunManager 负责，不得在事件生产者里发生"

@pytest.mark.asyncio
async def test_workflow_error_emits_answer_and_error_status() -> None:
    events = [
        event
        async for event in stream_agent_events(
            StreamConfig(
                workflow=_ExplodingWorkflow(),
                build_initial_state=lambda: {},
                recursion_limit=60,
                map_exception=lambda _exc: "处理请求时出错，请重试",
            )
        )
    ]

    assert events[0].type is AgentEventType.ANSWER
    assert events[0].text == "处理请求时出错，请重试"
    error_status = [
        e for e in events if e.type is AgentEventType.STATUS and e.state == "error"
    ]
    assert len(error_status) == 1
    assert AgentEventType.END not in [event.type for event in events]

@pytest.mark.asyncio
async def test_outer_graph_receives_explicit_recursion_limit() -> None:
    seen: list[dict] = []

    class _RecordingWorkflow:
        async def astream(self, _state, stream_mode, config=None):
            seen.append(config or {})
            yield "values", {"result": "ok"}

    _ = [
        event
        async for event in stream_agent_events(
            StreamConfig(
                workflow=_RecordingWorkflow(),
                build_initial_state=lambda: {},
                recursion_limit=42,
            )
        )
    ]

    assert seen == [{"recursion_limit": 42}]
