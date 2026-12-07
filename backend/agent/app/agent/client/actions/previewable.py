
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, ClassVar, Generic, TypeVar

from app.agent.client.actions.turn_state import mark_pending_resolved
from app.agent.client.actions.write_guard import require_confirmed_write
from app.chat.pending_events import (
    emit_pending_action_clear,
    emit_pending_action_replace,
)
from app.chat.user import UserInfo

@dataclass(frozen=True)
class Clear:
    pass

@dataclass(frozen=True)
class Keep:
    pass

@dataclass(frozen=True)
class Replace:

    new_pending: Any

ClearAction = Clear | Keep | Replace

P = TypeVar("P")

class PreviewableAction(ABC, Generic[P]):

    pending_type: ClassVar[str]

    def cancel(self) -> dict:
        emit_pending_action_clear()
        mark_pending_resolved()
        return {"cancelled": True}

    def execute(
        self,
        *,
        pending: P | None,
        user: UserInfo | None,
        write_confirmed: bool,
    ) -> dict:
        gate = require_confirmed_write(
            user=user,
            pending=pending,
            expected_type=self.pending_type,
            write_confirmed=write_confirmed,
        )
        if gate is not None:
            return gate
        result = self.do_execute(pending=pending, user=user)
        action, response = self.classify_result(result=result, pending=pending, user=user)
        if isinstance(action, Clear):
            emit_pending_action_clear()
            mark_pending_resolved()
        elif isinstance(action, Replace):
            emit_pending_action_replace(action.new_pending)
        return response

    @abstractmethod
    def do_execute(self, *, pending: P, user: UserInfo) -> Any:
        pass

    @abstractmethod
    def classify_result(self, *, result: Any, pending: P, user: UserInfo) -> tuple[ClearAction, dict]:
        pass
