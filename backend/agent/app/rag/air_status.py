
from __future__ import annotations

from datetime import date, datetime
from typing import Any

def infer_air_status(air_date: Any, explicit_status: Any = None) -> str:
    normalized = str(explicit_status or "").upper()
    if normalized in {"UPCOMING", "AIRING", "FINISHED"}:
        return normalized
    parsed = _parse_date(air_date)
    if parsed is None:
        return "UNKNOWN"
    today = datetime.today().date()
    if parsed > today:
        return "UPCOMING"
    return "UNKNOWN"

def _parse_date(value: Any) -> date | None:
    if value is None:
        return None
    try:
        return datetime.fromisoformat(str(value)[:10]).date()
    except (TypeError, ValueError):
        return None
