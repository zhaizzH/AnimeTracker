
import asyncio

import pytest

from app.chat.events import AgentEvent, AgentEventType
from app.chat.runs import INTERRUPTED_PREFIX, ChatRunManager, RunStatus

def _recorder():
    saved: list[tuple[str, list[str]]] = []

    async def save(answer: str, tools: list[str]) -> None:
        saved.append((answer, tools))

    return saved, save

async def _empty_events():
    yield AgentEvent(type=AgentEventType.END)

async def _failing_without_answer():
    yield AgentEvent(type=AgentEventType.STATUS, state="error", message="上游超时")
    yield AgentEvent(type=AgentEventType.END)

async def _open_tool(release: asyncio.Event):
    yield AgentEvent(
        type=AgentEventType.FUNCTION_CALL, name="rag_search_subjects", state="start"
    )
    await release.wait()

async def _stubborn(release: asyncio.Event):
    yield AgentEvent(
        type=AgentEventType.FUNCTION_CALL, name="rag_search_subjects", state="start"
    )
    while not release.is_set():
        try:
            await asyncio.sleep(0.01)
        except asyncio.CancelledError:
            continue
    yield AgentEvent(type=AgentEventType.END)

@pytest.mark.asyncio
async def test_failed_run_without_answer_still_persists_interrupted_marker() -> None:
    saved, save = _recorder()
    manager = ChatRunManager(store=None)
    run = await manager.start(
        session_id="s1", user_id=1, events=_failing_without_answer(), on_answer_completed=save
    )
    await asyncio.wait_for(run.task, timeout=1.0)

    assert run.status is RunStatus.FAILED
    assert len(saved) == 1
    assert saved[0][0] == INTERRUPTED_PREFIX, "不能落空串，否则历史里是一条空消息"

@pytest.mark.asyncio
async def test_successful_run_without_answer_does_not_persist_empty_message() -> None:
    saved, save = _recorder()
    manager = ChatRunManager(store=None)
    run = await manager.start(
        session_id="s1", user_id=1, events=_empty_events(), on_answer_completed=save
    )
    await asyncio.wait_for(run.task, timeout=1.0)

    assert run.status is RunStatus.DONE
    assert saved == []

@pytest.mark.asyncio
async def test_each_run_persists_exactly_once() -> None:
    saved, save = _recorder()
    manager = ChatRunManager(store=None)

    async def events():
        yield AgentEvent(type=AgentEventType.ANSWER, text="部分")
        yield AgentEvent(type=AgentEventType.END)

    run = await manager.start(
        session_id="s1", user_id=1, events=events(), on_answer_completed=save
    )
    await manager.stop(run.run_id)
    await asyncio.wait_for(run.task, timeout=1.0)

    assert len(saved) == 1
    assert saved[0][0] == f"{INTERRUPTED_PREFIX}部分"

@pytest.mark.asyncio
async def test_no_tool_frame_is_left_running_after_stop() -> None:
    release = asyncio.Event()
    manager = ChatRunManager(store=None)
    run = await manager.start(session_id="s1", user_id=1, events=_open_tool(release))
    subscriber = manager.subscribe(run.run_id)
    await subscriber.__anext__()
    await manager.stop(run.run_id)
    seen = [event async for event in subscriber]

    tool_frames = [e for e in seen if e.type is AgentEventType.FUNCTION_CALL]
    assert tool_frames[-1].state == "end"
    assert tool_frames[-1].result == "aborted"
    release.set()
    await asyncio.wait_for(run.task, timeout=1.0)

@pytest.mark.asyncio
async def test_disconnect_alone_does_not_synthesise_tool_terminal() -> None:
    release = asyncio.Event()
    manager = ChatRunManager(store=None)
    run = await manager.start(session_id="s1", user_id=1, events=_open_tool(release))
    subscriber = manager.subscribe(run.run_id)
    await subscriber.__anext__()
    await subscriber.aclose()

    await asyncio.sleep(0)
    aborted = [e for e in run.events if e.result == "aborted"]
    assert aborted == []
    assert run.status is RunStatus.RUNNING
    release.set()
    await asyncio.wait_for(run.task, timeout=1.0)

@pytest.mark.asyncio
async def test_failed_run_with_open_tool_does_not_fake_terminal_frame() -> None:
    async def failing_with_open_tool():
        yield AgentEvent(
            type=AgentEventType.FUNCTION_CALL, name="rag_search_subjects", state="start"
        )
        yield AgentEvent(type=AgentEventType.STATUS, state="error", message="上游超时")

    manager = ChatRunManager(store=None)
    run = await manager.start(session_id="s1", user_id=1, events=failing_with_open_tool())
    await asyncio.wait_for(run.task, timeout=1.0)

    assert run.status is RunStatus.FAILED
    aborted = [e for e in run.events if e.result == "aborted"]
    assert aborted == [], "异常路径不得伪造工具终态；只有 stop 才有这个语义"
    ends = [i for i, e in enumerate(run.events) if e.type is AgentEventType.END]
    assert len(ends) == 1 and ends[0] == len(run.events) - 1

@pytest.mark.asyncio
async def test_unsubscribe_removes_queue_from_run() -> None:
    release = asyncio.Event()
    manager = ChatRunManager(store=None)
    run = await manager.start(session_id="s1", user_id=1, events=_open_tool(release))
    subscriber = manager.subscribe(run.run_id)
    await subscriber.__anext__()
    assert len(run.subscribers) == 1

    await subscriber.aclose()
    assert run.subscribers == set()
    release.set()
    await asyncio.wait_for(run.task, timeout=1.0)

@pytest.mark.asyncio
async def test_shutdown_cancels_pending_runs() -> None:
    release = asyncio.Event()
    manager = ChatRunManager(store=None)
    run = await manager.start(session_id="s1", user_id=1, events=_open_tool(release))
    await asyncio.sleep(0)

    await asyncio.wait_for(manager.shutdown(), timeout=2.0)
    assert run.task.done()
    assert run.status is not RunStatus.RUNNING

@pytest.mark.asyncio
async def test_shutdown_gives_up_after_timeout(monkeypatch) -> None:
    import app.chat.runs as runs_module

    monkeypatch.setattr(runs_module, "SHUTDOWN_TIMEOUT_SECONDS", 0.05)
    release = asyncio.Event()
    manager = ChatRunManager(store=None)
    run = await manager.start(session_id="s1", user_id=1, events=_stubborn(release))
    await asyncio.sleep(0)

    started = asyncio.get_running_loop().time()
    await asyncio.wait_for(manager.shutdown(), timeout=2.0)
    assert asyncio.get_running_loop().time() - started < 1.0, "超时上限未生效"
    assert not run.task.done(), "故意的：底层不响应 cancel"

    release.set()
    await asyncio.wait_for(asyncio.gather(run.task, return_exceptions=True), timeout=2.0)
