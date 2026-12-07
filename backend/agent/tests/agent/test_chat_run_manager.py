import asyncio

import pytest

from app.chat.event_sink import emit_answer_delta, emit_function_call
import app.chat.runs as runs_module
from app.chat.events import AgentEvent, AgentEventType
from app.chat.run_state import RunState
from app.chat.runs import ChatRunManager, RunStatus
from app.chat.streaming import StreamConfig, stream_agent_events

class _GatedWorkflow:

    def __init__(self, *, tool: bool = False) -> None:
        self.release = asyncio.Event()
        self.tool = tool

    async def astream(self, _state, stream_mode, config=None):
        if self.tool:
            emit_function_call(node="search_agent", state="start", name="rag_search_subjects")
        emit_answer_delta("A")
        yield "values", {}
        await self.release.wait()
        emit_answer_delta("B")
        yield "values", {}

class _FastWorkflow:
    async def astream(self, _state, stream_mode, config=None):
        emit_answer_delta("A")
        yield "values", {}

def _events(workflow):
    return stream_agent_events(
        StreamConfig(workflow=workflow, build_initial_state=dict, recursion_limit=60)
    )

def _recorder():
    saved: list[tuple[str, list[str]]] = []

    async def save(answer: str, tools: list[str]) -> None:
        saved.append((answer, tools))

    return saved, save

async def _drain(subscriber) -> list:
    seen = []
    async for event in subscriber:
        seen.append(event)
    return seen

UI_ACTION_META = {
    "action": "open_anime_index",
    "params": {"year": 2022},
    "path": "/anime?year=2022&page=1",
    "label": "2022 年的番",
}

async def _scripted(events: list[AgentEvent]):
    for event in events:
        yield event

@pytest.mark.asyncio
async def test_disconnect_does_not_cancel_run_and_answer_persists() -> None:
    saved, save = _recorder()
    workflow = _GatedWorkflow()
    manager = ChatRunManager(store=None)
    run = await manager.start(
        session_id="s1", user_id=1, events=_events(workflow), on_answer_completed=save
    )

    subscriber = manager.subscribe(run.run_id)
    first = await subscriber.__anext__()
    assert first.type is AgentEventType.ANSWER
    await subscriber.aclose()

    await asyncio.sleep(0)
    assert not run.task.done(), "断连不得取消 run"
    assert run.status is RunStatus.RUNNING

    workflow.release.set()
    await asyncio.wait_for(run.task, timeout=1.0)

    assert run.status is RunStatus.DONE
    assert saved == [("AB", [])]

@pytest.mark.asyncio
async def test_stop_returns_immediately_and_marks_cancelled() -> None:
    saved, save = _recorder()
    workflow = _GatedWorkflow(tool=True)
    manager = ChatRunManager(store=None)
    run = await manager.start(
        session_id="s1", user_id=1, events=_events(workflow), on_answer_completed=save
    )

    subscriber = manager.subscribe(run.run_id)
    await subscriber.__anext__()

    stopped = await manager.stop(run.run_id)
    assert stopped is True
    assert run.status is RunStatus.CANCELLED
    assert not run.task.done(), "stop 不得取消底层 task（D3）"

    workflow.release.set()
    await asyncio.wait_for(run.task, timeout=1.0)
    assert saved and saved[0][0].startswith("*（生成已中断）*")

@pytest.mark.asyncio
async def test_stop_synthesises_aborted_tool_frame_and_single_end() -> None:
    workflow = _GatedWorkflow(tool=True)
    manager = ChatRunManager(store=None)
    run = await manager.start(session_id="s1", user_id=1, events=_events(workflow))

    subscriber = manager.subscribe(run.run_id)
    await subscriber.__anext__()
    await manager.stop(run.run_id)

    events = await _drain(subscriber)
    aborted = [
        e for e in events
        if e.type is AgentEventType.FUNCTION_CALL and e.result == "aborted"
    ]
    assert len(aborted) == 1
    assert aborted[0].name == "rag_search_subjects"
    assert [e for e in events if e.type is AgentEventType.END].__len__() == 1
    assert events[-1].type is AgentEventType.END
    workflow.release.set()
    await asyncio.wait_for(run.task, timeout=1.0)

@pytest.mark.asyncio
async def test_stop_seals_event_stream() -> None:
    workflow = _GatedWorkflow()
    manager = ChatRunManager(store=None)
    run = await manager.start(session_id="s1", user_id=1, events=_events(workflow))

    subscriber = manager.subscribe(run.run_id)
    await subscriber.__anext__()
    await manager.stop(run.run_id)
    await _drain(subscriber)

    workflow.release.set()
    await asyncio.wait_for(run.task, timeout=1.0)

    assert not any(e.text == "B" for e in run.events), "stop 后事件必须封存"

@pytest.mark.asyncio
async def test_stop_then_drive_finish_keeps_single_end() -> None:
    workflow = _GatedWorkflow(tool=True)
    manager = ChatRunManager(store=None)
    run = await manager.start(session_id="s1", user_id=1, events=_events(workflow))

    await manager.stop(run.run_id)
    workflow.release.set()
    await asyncio.wait_for(run.task, timeout=1.0)

    ends = [i for i, e in enumerate(run.events) if e.type is AgentEventType.END]
    assert len(ends) == 1, f"END 出现了 {len(ends)} 次"
    assert ends[0] == len(run.events) - 1, "END 必须在末尾"

@pytest.mark.asyncio
async def test_cancelled_run_skips_pending_action() -> None:
    from app.chat.pending_events import emit_pending_action_clear

    pending_written: list = []

    async def on_pending(event) -> None:
        pending_written.append(event)

    class _PendingWorkflow:
        async def astream(self, _state, stream_mode, config=None):
            emit_pending_action_clear()
            emit_answer_delta("A")
            yield "values", {}
            await manager_release.wait()

    manager_release = asyncio.Event()
    manager = ChatRunManager(store=None)
    run = await manager.start(
        session_id="s1",
        user_id=1,
        events=_events(_PendingWorkflow()),
        on_pending_action=on_pending,
    )
    await manager.stop(run.run_id)
    manager_release.set()
    await asyncio.wait_for(run.task, timeout=1.0)

    assert pending_written == [], "被 stop 的 run 不得落 pending_action"

@pytest.mark.asyncio
async def test_pending_action_persisted_on_normal_completion() -> None:
    from app.chat.pending_events import emit_pending_action_clear

    pending_written: list = []

    async def on_pending(event) -> None:
        pending_written.append(event)

    class _PendingWorkflow:
        async def astream(self, _state, stream_mode, config=None):
            emit_pending_action_clear()
            emit_answer_delta("A")
            yield "values", {}

    manager = ChatRunManager(store=None)
    run = await manager.start(
        session_id="s1", user_id=1, events=_events(_PendingWorkflow()), on_pending_action=on_pending
    )
    await asyncio.wait_for(run.task, timeout=1.0)

    assert [e.operation for e in pending_written] == ["CLEAR"]

@pytest.mark.asyncio
async def test_failed_run_does_not_fake_tool_terminal_but_persists_answer() -> None:
    saved, save = _recorder()

    class _ExplodingWorkflow:
        async def astream(self, _state, stream_mode, config=None):
            emit_function_call(node="search_agent", state="start", name="rag_search_subjects")
            emit_answer_delta("A")
            yield "values", {}
            raise RuntimeError("LLM 挂了")

    manager = ChatRunManager(store=None)
    run = await manager.start(
        session_id="s1", user_id=1, events=_events(_ExplodingWorkflow()), on_answer_completed=save
    )
    await asyncio.wait_for(run.task, timeout=1.0)

    aborted = [
        e for e in run.events
        if e.type is AgentEventType.FUNCTION_CALL and e.result == "aborted"
    ]
    assert aborted == [], "异常路径不得伪造工具终态；aborted 是 stop 的专属信号"
    assert [e for e in run.events if e.type is AgentEventType.END].__len__() == 1
    assert run.events[-1].type is AgentEventType.END
    assert saved and saved[0][0].startswith("A")
    assert "处理请求时出错" in saved[0][0]
    assert not saved[0][0].startswith("*（生成已中断）*")

@pytest.mark.asyncio
async def test_active_for_session_ignores_cancelled() -> None:
    workflow = _GatedWorkflow()
    manager = ChatRunManager(store=None)
    run = await manager.start(session_id="s1", user_id=1, events=_events(workflow))

    assert manager.active_for_session("s1") is run
    await manager.stop(run.run_id)
    assert manager.active_for_session("s1") is None
    assert manager.active_for_session("other") is None

    workflow.release.set()
    await asyncio.wait_for(run.task, timeout=1.0)

@pytest.mark.asyncio
async def test_subscribe_replays_from_cursor() -> None:
    manager = ChatRunManager(store=None)
    run = await manager.start(
        session_id="s1", user_id=1, events=_events(_FastWorkflow())
    )
    await asyncio.wait_for(run.task, timeout=1.0)

    all_events = await _drain(manager.subscribe(run.run_id, after=0))
    tail = await _drain(manager.subscribe(run.run_id, after=1))
    assert tail == all_events[1:]
    assert [e for e in all_events if e.type is AgentEventType.END].__len__() == 1

@pytest.mark.asyncio
async def test_replay_marks_ui_action_but_keeps_frames_one_to_one() -> None:
    manager = ChatRunManager(store=None)
    run = await manager.start(
        session_id="s1",
        user_id=1,
        events=_scripted([
            AgentEvent(type=AgentEventType.ANSWER, text="A"),
            AgentEvent(type=AgentEventType.UI_ACTION, meta=dict(UI_ACTION_META)),
            AgentEvent(type=AgentEventType.ANSWER, text="B"),
        ]),
    )
    await asyncio.wait_for(run.task, timeout=1.0)

    replayed = await _drain(manager.subscribe(run.run_id, after=0))
    assert len(replayed) == len(run.events), "重放帧数必须与缓冲下标 1:1"

    marked = [e for e in replayed if e.type is AgentEventType.UI_ACTION]
    assert len(marked) == 1, "重放段不得跳过 ui_action"
    assert marked[0].meta["replayed"] is True
    assert marked[0].meta["path"] == UI_ACTION_META["path"]
    assert marked[0].meta["run_id"] == run.run_id

    buffered = run.events[1]
    assert "replayed" not in buffered.meta, "缓冲里那份保持原样供回溯，不得原地改"

@pytest.mark.asyncio
async def test_live_subscription_does_not_mark_ui_action() -> None:
    release = asyncio.Event()

    async def events():
        yield AgentEvent(type=AgentEventType.UI_ACTION, meta=dict(UI_ACTION_META))
        await release.wait()

    manager = ChatRunManager(store=None)
    run = await manager.start(session_id="s1", user_id=1, events=events())

    subscriber = manager.subscribe(run.run_id)
    first = await subscriber.__anext__()
    assert first.type is AgentEventType.UI_ACTION
    assert "replayed" not in first.meta
    assert first.meta["run_id"] == run.run_id
    assert first.meta["action"] == UI_ACTION_META["action"]
    assert first.meta["path"] == UI_ACTION_META["path"]
    assert first.meta["label"] == UI_ACTION_META["label"]

    release.set()
    await asyncio.wait_for(run.task, timeout=1.0)
    await subscriber.aclose()

@pytest.mark.asyncio
async def test_two_consecutive_reconnects_neither_duplicate_nor_skip() -> None:
    manager = ChatRunManager(store=None)
    run = await manager.start(
        session_id="s1",
        user_id=1,
        events=_scripted([
            AgentEvent(type=AgentEventType.ANSWER, text="1"),
            AgentEvent(type=AgentEventType.UI_ACTION, meta=dict(UI_ACTION_META)),
            AgentEvent(type=AgentEventType.ANSWER, text="2"),
        ]),
    )
    await asyncio.wait_for(run.task, timeout=1.0)

    first = await _drain(manager.subscribe(run.run_id, after=0))
    second = await _drain(manager.subscribe(run.run_id, after=len(first)))
    assert len(first) == len(run.events)
    assert second == [], f"续订不应再收到帧，实际 {[e.type for e in second]}"
    assert [e.text for e in first if e.type is AgentEventType.ANSWER] == ["1", "2"]

@pytest.mark.asyncio
async def test_truncated_buffer_still_warns_first(monkeypatch) -> None:
    monkeypatch.setattr(runs_module, "MAX_BUFFER_EVENTS", 3)
    manager = ChatRunManager(store=None)
    run = await manager.start(
        session_id="s1",
        user_id=1,
        events=_scripted([
            AgentEvent(type=AgentEventType.ANSWER, text="1"),
            AgentEvent(type=AgentEventType.ANSWER, text="2"),
            AgentEvent(type=AgentEventType.ANSWER, text="3"),
            AgentEvent(type=AgentEventType.UI_ACTION, meta=dict(UI_ACTION_META)),
        ]),
    )
    await asyncio.wait_for(run.task, timeout=1.0)
    assert run.buffer_start > 0, "前提：缓冲确实被截断"

    seen = await _drain(manager.subscribe(run.run_id, after=0))
    assert seen[0].type is AgentEventType.STATUS and seen[0].state == "warning"
    marked = [e for e in seen if e.type is AgentEventType.UI_ACTION]
    assert marked and marked[0].meta["replayed"] is True

@pytest.mark.asyncio
async def test_persist_future_resolves_after_persistence() -> None:
    manager = ChatRunManager(store=None)
    run = await manager.start(session_id="s1", user_id=1, events=_events(_FastWorkflow()))
    assert not run.persist_future.done()
    await asyncio.wait_for(run.persist_future, timeout=1.0)
    assert run.persist_future.done()

@pytest.mark.asyncio
async def test_persistence_failure_emits_error_status_and_still_ends_once() -> None:

    async def boom(_answer: str, _tools: list[str]) -> None:
        raise RuntimeError("写库失败")

    manager = ChatRunManager(store=None)
    run = await manager.start(
        session_id="s", user_id=1, events=_events(_FastWorkflow()), on_answer_completed=boom
    )
    seen = await _drain(manager.subscribe(run.run_id))
    await asyncio.wait_for(run.task, timeout=1.0)

    errors = [e for e in seen if e.type is AgentEventType.STATUS and e.state == "error"]
    assert errors and errors[0].message
    assert [e for e in seen if e.type is AgentEventType.END].__len__() == 1
    assert seen[-1].type is AgentEventType.END

class _MemoryRunState:

    def __init__(self) -> None:
        self.states: dict[str, dict] = {}
        self.session_runs: dict[str, str] = {}

    async def save_run_state(self, state) -> None:
        self.states[state.run_id] = {
            "session_id": state.session_id,
            "user_id": state.user_id,
            "status": state.status,
            "event_count": state.event_count,
        }

    async def get_run_state(self, run_id: str):
        data = self.states.get(run_id)
        if data is None:
            return None
        return RunState(run_id=run_id, **data)

    async def save_session_run(self, session_id: str, run_id: str) -> None:
        self.session_runs[session_id] = run_id

    async def get_session_run(self, session_id: str) -> str | None:
        return self.session_runs.get(session_id)

@pytest.mark.asyncio
async def test_run_state_is_projected_to_store() -> None:
    state_store = _MemoryRunState()
    manager = ChatRunManager(store=None, run_state_store=state_store)
    run = await manager.start(session_id="s1", user_id=1, events=_events(_FastWorkflow()))
    await asyncio.wait_for(run.task, timeout=1.0)

    assert state_store.session_runs["s1"] == run.run_id
    assert state_store.states[run.run_id]["status"] == "done"
    assert state_store.states[run.run_id]["event_count"] > 0

@pytest.mark.asyncio
async def test_stale_running_state_converges_to_failed() -> None:
    state_store = _MemoryRunState()
    await state_store.save_run_state(
        RunState(run_id="dead", session_id="s1", user_id=1, status="running")
    )
    await state_store.save_session_run("s1", "dead")

    manager = ChatRunManager(store=None, run_state_store=state_store)
    info = await manager.resolve_session_run("s1")
    assert info is not None
    assert info.run_id == "dead"
    assert info.status == "failed"
    assert state_store.states["dead"]["status"] == "failed"

@pytest.mark.asyncio
async def test_resolve_session_run_uses_projection_when_memory_is_empty() -> None:
    state_store = _MemoryRunState()
    await state_store.save_run_state(
        RunState(run_id="r9", session_id="s1", user_id=1, status="done", event_count=4)
    )
    await state_store.save_session_run("s1", "r9")

    manager = ChatRunManager(store=None, run_state_store=state_store)
    info = await manager.resolve_session_run("s1")
    assert info is not None
    assert (info.run_id, info.status, info.event_count) == ("r9", "done", 4)

@pytest.mark.asyncio
async def test_drive_installs_turn_state_and_resets_after_run() -> None:
    from app.agent.client.actions.turn_state import get_turn_state, mark_pending_resolved

    inside: list = []

    class _TurnReadingWorkflow:
        async def astream(self, _state, stream_mode, config=None):
            turn = get_turn_state()
            inside.append(turn)
            mark_pending_resolved()
            inside.append(get_turn_state().pending_resolved)
            emit_answer_delta("A")
            yield "values", {}

    assert get_turn_state() is None

    manager = ChatRunManager(store=None)
    run = await manager.start(session_id="s1", user_id=1, events=_events(_TurnReadingWorkflow()))
    await asyncio.wait_for(run.task, timeout=1.0)

    assert inside[0] is not None, "run 内必须有 turn-bag"
    assert inside[1] is True, "打标对同一回合可见"
    assert get_turn_state() is None, "run 结束后必须 reset，避免跨回合残留"
