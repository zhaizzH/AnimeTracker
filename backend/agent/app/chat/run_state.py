
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

RUN_STATE_TTL_SECONDS = 900

@dataclass(frozen=True)
class RunState:

    run_id: str
    session_id: str
    user_id: int
    status: str
    event_count: int = 0

@runtime_checkable
class RunStateStore(Protocol):
    async def save_run_state(self, state: RunState) -> None: ...
    async def get_run_state(self, run_id: str) -> RunState | None: ...
    async def save_session_run(self, session_id: str, run_id: str) -> None: ...
    async def get_session_run(self, session_id: str) -> str | None: ...
