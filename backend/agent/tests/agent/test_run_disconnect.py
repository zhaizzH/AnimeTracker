import asyncio

import pytest

from app.chat.event_sink import emit_answer_delta
from app.chat.events import AgentEventType
from app.chat.runs import ChatRunManager
from app.chat.streaming import StreamConfig, stream_agent_events

def _events(workflow):
    return stream_agent_events(
        StreamConfig(workflow=workflow, build_initial_state=dict, recursion_limit=60)
    )

async def _collect(wf, *, disconnect_after_first_answer: bool) -> list[str]:
    saved: list[str] = []

    async def save(answer: str, _tools: list[str]) -> None:
        saved.append(answer)

    manager = ChatRunManager(store=None)
    run = await manager.start(
        session_id="s", user_id=1, events=_events(wf), on_answer_completed=save
    )
    if disconnect_after_first_answer:
        subscriber = manager.subscribe(run.run_id)
        async for event in subscriber:
            if event.type is AgentEventType.ANSWER:
                break
        await subscriber.aclose()
    if hasattr(wf, "release"):
        wf.release.set()
    await asyncio.wait_for(run.task, timeout=1.0)
    return saved

class _HangingWorkflow:

    def __init__(self) -> None:
        self.release = asyncio.Event()

    async def astream(self, _state, stream_mode, config=None):
        emit_answer_delta("A")
        yield "values", {}
        await self.release.wait()

class _FastWorkflow:
    async def astream(self, _state, stream_mode, config=None):
        emit_answer_delta("A")
        yield "values", {}

@pytest.mark.asyncio
async def test_disconnect_keeps_partial_answer_while_running() -> None:
    workflow = _HangingWorkflow()
    manager = ChatRunManager(store=None)
    run = await manager.start(
        session_id="s", user_id=1, events=_events(workflow)
    )
    subscriber = manager.subscribe(run.run_id)
    async for event in subscriber:
        if event.type is AgentEventType.ANSWER:
            break
    await subscriber.aclose()

    await asyncio.sleep(0)
    assert not run.task.done(), "断连不得取消 run"

    workflow.release.set()
    await asyncio.wait_for(run.task, timeout=1.0)
    assert run.status.value == "done"

@pytest.mark.asyncio
async def test_full_read_persists_answer() -> None:
    assert await _collect(_FastWorkflow(), disconnect_after_first_answer=False) == ["A"]

@pytest.mark.asyncio
async def test_disconnect_during_tail_still_persists() -> None:
    assert await _collect(_FastWorkflow(), disconnect_after_first_answer=True) == ["A"]

@pytest.mark.asyncio
async def test_answer_survives_client_disconnect() -> None:
    assert await _collect(_HangingWorkflow(), disconnect_after_first_answer=True) == ["A"]
