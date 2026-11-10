"""``RunLifecycle``：``ChatRun.status`` 的唯一写者。

design.md 定的转移表：``RUNNING`` → ``DONE`` / ``FAILED`` / ``CANCELLED``；
终态之后任何转移都不改状态。公开接缝是 ``ChatRunManager``，
这里测的是私有对象本身（转移表 + 幂等）。
"""

from __future__ import annotations

import pytest

from app.chat.events import AgentEvent, AgentEventType
from app.chat.runs import AbsorbAction, ChatRun, RunLifecycle, RunStatus


def _run() -> ChatRun:
    return ChatRun(run_id="r1", session_id="s1", user_id=2)


@pytest.mark.parametrize(
    ("method", "expected"),
    [("complete", RunStatus.DONE), ("fail", RunStatus.FAILED), ("cancel", RunStatus.CANCELLED)],
)
def test_running_transitions(method: str, expected: RunStatus) -> None:
    run = _run()
    getattr(RunLifecycle(run), method)()
    assert run.status is expected


def test_terminal_state_is_not_overwritten() -> None:
    """先到者定终态：第二个调用者不得覆盖结论。"""
    run = _run()
    lifecycle = RunLifecycle(run)

    lifecycle.complete()
    lifecycle.cancel()
    lifecycle.fail()

    assert run.status is RunStatus.DONE


def test_cancel_then_complete_keeps_cancelled() -> None:
    """``_drive`` 收尾时的兜底不能把已取消的 run 改回 DONE。"""
    run = _run()
    lifecycle = RunLifecycle(run)

    lifecycle.cancel()
    lifecycle.complete()

    assert run.status is RunStatus.CANCELLED


def test_chat_run_exposes_lifecycle_for_its_own_status() -> None:
    run = _run()

    run.lifecycle.cancel()

    assert run.status is RunStatus.CANCELLED


def test_repeated_calls_are_idempotent() -> None:
    run = _run()

    run.lifecycle.fail()
    run.lifecycle.fail()

    assert run.status is RunStatus.FAILED


def test_absorb_delivers_while_running() -> None:
    run = _run()
    assert run.lifecycle.absorb(AgentEvent(type=AgentEventType.ANSWER, text="hi")) is AbsorbAction.DELIVER


def test_absorb_drops_foreign_end() -> None:
    """END 的唯一生产者是 ``_finish``：外来帧不得提前收尾。"""
    run = _run()
    assert run.lifecycle.absorb(AgentEvent(type=AgentEventType.END)) is AbsorbAction.DROP


def test_absorb_after_cancel_only_aggregates_answer() -> None:
    """封存（D6）：stop 后事件不再对外可见，但答案仍要聚合以便落库。"""
    run = _run()
    run.lifecycle.cancel()

    assert run.lifecycle.absorb(
        AgentEvent(type=AgentEventType.ANSWER, text="残句")
    ) is AbsorbAction.AGGREGATE
    assert run.lifecycle.absorb(
        AgentEvent(type=AgentEventType.STATUS, state="error", message="x")
    ) is AbsorbAction.DROP
    assert run.lifecycle.absorb(AgentEvent(type=AgentEventType.END)) is AbsorbAction.DROP


def test_absorb_drops_empty_answer_after_cancel() -> None:
    run = _run()
    run.lifecycle.cancel()
    assert run.lifecycle.absorb(
        AgentEvent(type=AgentEventType.ANSWER, text="")
    ) is AbsorbAction.DROP
