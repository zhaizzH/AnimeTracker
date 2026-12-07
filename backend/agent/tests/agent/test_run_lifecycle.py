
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
    run = _run()
    lifecycle = RunLifecycle(run)

    lifecycle.complete()
    lifecycle.cancel()
    lifecycle.fail()

    assert run.status is RunStatus.DONE

def test_cancel_then_complete_keeps_cancelled() -> None:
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
    run = _run()
    assert run.lifecycle.absorb(AgentEvent(type=AgentEventType.END)) is AbsorbAction.DROP

def test_absorb_after_cancel_only_aggregates_answer() -> None:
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
