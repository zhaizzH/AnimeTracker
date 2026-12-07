
import asyncio
import logging
import uuid
from collections.abc import AsyncIterator, Awaitable, Callable
from dataclasses import dataclass, field, replace
from enum import Enum
from typing import Any

from app.agent.client.actions.turn_state import reset_turn_state, set_turn_state
from app.chat.events import AgentEvent, AgentEventType
from app.chat.pending_events import (
    PendingActionEvent,
    get_pending_action_event,
    reset_pending_action_collector,
    set_pending_action_collector,
)

from app.chat.run_state import RunState

logger = logging.getLogger(__name__)

INTERRUPTED_PREFIX = "*（生成已中断）*"

MAX_BUFFER_EVENTS = 2000
MAX_BUFFER_BYTES = 1_000_000

SHUTDOWN_TIMEOUT_SECONDS = 10.0

class RunStatus(str, Enum):
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"
    CANCELLED = "cancelled"

class AbsorbAction(str, Enum):

    DELIVER = "deliver"
    AGGREGATE = "aggregate"
    DROP = "drop"

class RunLifecycle:

    __slots__ = ("_run",)

    def __init__(self, run: "ChatRun") -> None:
        self._run = run

    @property
    def status(self) -> "RunStatus":
        return self._run.status

    def _transition(self, target: "RunStatus") -> None:
        if self._run.status is not RunStatus.RUNNING:
            return
        self._run.status = target

    def complete(self) -> None:
        self._transition(RunStatus.DONE)

    def fail(self) -> None:
        self._transition(RunStatus.FAILED)

    def cancel(self) -> None:
        self._transition(RunStatus.CANCELLED)

    def absorb(self, event: AgentEvent) -> AbsorbAction:
        if event.type is AgentEventType.END:
            return AbsorbAction.DROP
        if self._run.status is RunStatus.CANCELLED:
            if event.type is AgentEventType.ANSWER and event.text:
                return AbsorbAction.AGGREGATE
            return AbsorbAction.DROP
        return AbsorbAction.DELIVER

@dataclass
class ChatRun:
    run_id: str
    session_id: str
    user_id: int
    status: RunStatus = RunStatus.RUNNING
    events: list[AgentEvent] = field(default_factory=list)
    buffer_start: int = 0
    subscribers: set[asyncio.Queue] = field(default_factory=set)
    task: asyncio.Task | None = None
    persist_future: asyncio.Future | None = None
    open_tools: list[str] = field(default_factory=list)

    @property
    def lifecycle(self) -> RunLifecycle:
        return RunLifecycle(self)

class ChatRunManager:

    def __init__(
        self,
        store: Any,
        ttl_seconds: int = 900,
        run_state_store: Any = None,
    ) -> None:
        self._store = store
        self._ttl_seconds = ttl_seconds
        self._run_state_store = run_state_store
        self._runs: dict[str, ChatRun] = {}
        self._tasks: set[asyncio.Task] = set()

    async def start(
        self,
        *,
        session_id: str,
        user_id: int,
        events: AsyncIterator[AgentEvent],
        on_answer_completed: Callable[[str, list[str]], Awaitable[None] | None] | None = None,
        on_pending_action: Callable[[PendingActionEvent], Awaitable[None] | None] | None = None,
    ) -> ChatRun:
        run = ChatRun(run_id=uuid.uuid4().hex, session_id=session_id, user_id=user_id)
        run.persist_future = asyncio.get_running_loop().create_future()
        self._runs[run.run_id] = run
        task = asyncio.create_task(
            self._drive(run, events, on_answer_completed, on_pending_action),
            name=f"chat-run-{run.run_id}",
        )
        run.task = task
        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)
        await self._project(run)
        return run

    async def _project(self, run: ChatRun) -> None:
        if self._run_state_store is None:
            return
        try:
            await self._run_state_store.save_run_state(
                RunState(
                    run_id=run.run_id,
                    session_id=run.session_id,
                    user_id=run.user_id,
                    status=run.status.value,
                    event_count=len(run.events),
                )
            )
            await self._run_state_store.save_session_run(run.session_id, run.run_id)
        except Exception:
            logger.warning("run 状态投影失败 run_id=%s", run.run_id, exc_info=True)

    async def resolve_session_run(self, session_id: str) -> RunState | None:
        active = self.active_for_session(session_id)
        if active is not None:
            return RunState(
                run_id=active.run_id,
                session_id=active.session_id,
                user_id=active.user_id,
                status=active.status.value,
                event_count=len(active.events),
            )
        latest = self.latest_for_session(session_id)
        if latest is not None:
            return RunState(
                run_id=latest.run_id,
                session_id=latest.session_id,
                user_id=latest.user_id,
                status=latest.status.value,
                event_count=len(latest.events),
            )
        if self._run_state_store is None:
            return None
        run_id = await self._run_state_store.get_session_run(session_id)
        if run_id is None:
            return None
        state = await self._run_state_store.get_run_state(run_id)
        if state is None:
            return None
        if state.status == RunStatus.RUNNING.value:
            state = RunState(
                run_id=state.run_id,
                session_id=state.session_id,
                user_id=state.user_id,
                status=RunStatus.FAILED.value,
                event_count=state.event_count,
            )
            await self._run_state_store.save_run_state(state)
            logger.info("收敛重启遗留的 running run run_id=%s", state.run_id)
        return state

    def get(self, run_id: str) -> ChatRun | None:
        return self._runs.get(run_id)

    def latest_for_session(self, session_id: str) -> ChatRun | None:
        latest: ChatRun | None = None
        for run in self._runs.values():
            if run.session_id == session_id:
                latest = run
        return latest

    def active_for_session(self, session_id: str) -> ChatRun | None:
        for run in self._runs.values():
            if run.session_id == session_id and run.status is RunStatus.RUNNING:
                return run
        return None

    async def stop(self, run_id: str) -> bool:
        run = self._runs.get(run_id)
        if run is None or run.status is not RunStatus.RUNNING:
            return False
        run.lifecycle.cancel()
        self._finish(run)
        await self._project(run)
        return True

    def subscribe(self, run_id: str, *, after: int = 0) -> AsyncIterator[AgentEvent]:
        run = self._runs.get(run_id)
        if run is None:
            raise KeyError(run_id)
        return self._subscription(run, after)

    async def shutdown(self) -> None:
        tasks = [
            run.task
            for run in self._runs.values()
            if run.task is not None and not run.task.done()
        ]
        if not tasks:
            return
        for task in tasks:
            task.cancel()
        _, pending = await asyncio.wait(tasks, timeout=SHUTDOWN_TIMEOUT_SECONDS)
        if pending:
            logger.warning(
                "chat run shutdown 超时 %.0fs，放弃等待 %d 条 run",
                SHUTDOWN_TIMEOUT_SECONDS,
                len(pending),
            )

    async def _subscription(self, run: ChatRun, after: int) -> AsyncIterator[AgentEvent]:
        queue: asyncio.Queue = asyncio.Queue()
        if after < run.buffer_start:
            yield self._with_run_id(
                run,
                AgentEvent(
                    type=AgentEventType.STATUS,
                    state="warning",
                    message="部分实时内容已过期，完整回答请查看历史记录",
                ),
            )
        start = max(after, run.buffer_start)
        for event in run.events[start - run.buffer_start :]:
            if event.type is AgentEventType.UI_ACTION:
                yield self._with_run_id(run, self._mark_replayed(event))
                continue
            yield self._with_run_id(run, event)
        if run.status is not RunStatus.RUNNING:
            return
        run.subscribers.add(queue)
        try:
            while True:
                event = await queue.get()
                if event is None:
                    return
                yield self._with_run_id(run, event)
        finally:
            run.subscribers.discard(queue)

    @staticmethod
    def _with_run_id(run: ChatRun, event: AgentEvent) -> AgentEvent:
        if event.meta.get("run_id"):
            return event
        return AgentEvent(
            type=event.type,
            text=event.text,
            state=event.state,
            message=event.message,
            result=event.result,
            name=event.name,
            node=event.node,
            parent_node=event.parent_node,
            arguments=event.arguments,
            meta={**event.meta, "run_id": run.run_id},
        )

    @staticmethod
    def _mark_replayed(event: AgentEvent) -> AgentEvent:
        return replace(event, meta={**event.meta, "replayed": True})

    async def _drive(
        self,
        run: ChatRun,
        events: AsyncIterator[AgentEvent],
        on_answer_completed: Callable[[str, list[str]], Awaitable[None] | None] | None,
        on_pending_action: Callable[[PendingActionEvent], Awaitable[None] | None] | None,
    ) -> None:
        aggregated: list[str] = []
        used_tools: list[str] = []
        buffer_bytes = 0
        failed = False
        error_message: str | None = None
        pending_token = set_pending_action_collector()
        turn_token = set_turn_state()
        try:
            async for event in events:
                action = run.lifecycle.absorb(event)
                if action is AbsorbAction.AGGREGATE:
                    aggregated.append(event.text)
                    continue
                if action is AbsorbAction.DROP:
                    continue
                if event.type is AgentEventType.STATUS and event.state == "error":
                    failed = True
                    error_message = event.message
                run.events.append(event)
                buffer_bytes += len(event.text or "")
                if event.type is AgentEventType.ANSWER and event.text:
                    aggregated.append(event.text)
                elif event.type is AgentEventType.FUNCTION_CALL and event.name:
                    if event.state == "start":
                        if event.name not in used_tools:
                            used_tools.append(event.name)
                        if event.name not in run.open_tools:
                            run.open_tools.append(event.name)
                    elif event.state == "end" and event.name in run.open_tools:
                        run.open_tools.remove(event.name)
                self._broadcast(run, event)
                self._trim_buffer(run, buffer_bytes)
            if failed:
                run.lifecycle.fail()
            else:
                run.lifecycle.complete()
        except asyncio.CancelledError:
            run.lifecycle.cancel()
            raise
        except Exception:
            logger.exception("chat run 驱动失败 run_id=%s", run.run_id)
            run.lifecycle.fail()
        finally:
            try:
                answer = "".join(aggregated)
                if answer:
                    if run.status is not RunStatus.DONE and error_message is None:
                        answer = f"{INTERRUPTED_PREFIX}{answer}"
                elif run.status is not RunStatus.DONE:
                    answer = INTERRUPTED_PREFIX
                if answer and on_answer_completed is not None:
                    try:
                        result = on_answer_completed(answer, used_tools)
                        if asyncio.iscoroutine(result):
                            await result
                    except Exception:
                        logger.exception("chat run 答案落库失败 run_id=%s", run.run_id)
                        self._emit_persistence_failure(run, "answer", "回答保存失败，请稍后重试")
                if on_pending_action is not None and run.status is not RunStatus.CANCELLED:
                    pending = get_pending_action_event()
                    if pending is not None:
                        try:
                            result = on_pending_action(pending)
                            if asyncio.iscoroutine(result):
                                await result
                        except Exception:
                            logger.exception(
                                "chat run pending_action 落库失败 run_id=%s", run.run_id
                            )
                            self._emit_persistence_failure(
                                run, "pending_action", "待确认动作保存失败，请重试"
                            )
            except asyncio.CancelledError:
                raise
            finally:
                self._finish(run)
                await self._project(run)
                reset_pending_action_collector(pending_token)
                reset_turn_state(turn_token)
                if run.persist_future is not None and not run.persist_future.done():
                    run.persist_future.set_result(None)

    def _emit_persistence_failure(self, run: ChatRun, kind: str, message: str) -> None:
        if run.status is RunStatus.CANCELLED:
            return
        event = AgentEvent(
            type=AgentEventType.STATUS,
            state="error",
            message=message,
            meta={"persistence": kind, "success": False},
        )
        run.events.append(event)
        self._broadcast(run, event)

    def _finish(self, run: ChatRun) -> None:
        run.lifecycle.complete()
        if run.status is RunStatus.CANCELLED:
            for name in list(run.open_tools):
                event = AgentEvent(
                    type=AgentEventType.FUNCTION_CALL,
                    name=name,
                    state="end",
                    result="aborted",
                    message="生成已中断",
                )
                run.events.append(event)
                self._broadcast(run, event)
            run.open_tools.clear()
        if not run.events or run.events[-1].type is not AgentEventType.END:
            end = AgentEvent(type=AgentEventType.END)
            run.events.append(end)
            self._broadcast(run, end)
        self._broadcast(run, None)

    def _trim_buffer(self, run: ChatRun, buffer_bytes: int) -> None:
        while run.events and (
            len(run.events) > MAX_BUFFER_EVENTS or buffer_bytes > MAX_BUFFER_BYTES
        ):
            dropped = run.events.pop(0)
            run.buffer_start += 1
            buffer_bytes -= len(dropped.text or "")

    def _broadcast(self, run: ChatRun, event: AgentEvent | None) -> None:
        for queue in list(run.subscribers):
            queue.put_nowait(event)
