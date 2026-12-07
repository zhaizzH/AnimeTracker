
from contextvars import ContextVar, Token
from dataclasses import dataclass

@dataclass
class TurnState:

    pending_resolved: bool = False

_turn_state: ContextVar[TurnState | None] = ContextVar("turn_state", default=None)

def set_turn_state() -> Token:
    return _turn_state.set(TurnState())

def reset_turn_state(token: Token) -> None:
    _turn_state.reset(token)

def get_turn_state() -> TurnState | None:
    return _turn_state.get()

def mark_pending_resolved() -> None:
    turn = _turn_state.get()
    if turn is not None:
        turn.pending_resolved = True
