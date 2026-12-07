
from __future__ import annotations

from datetime import datetime, timezone

from app.chat.user import UserInfo

def is_expired(expires_at: datetime | None) -> bool:
    if expires_at is None:
        return False
    now = datetime.now(timezone.utc)
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    return expires_at <= now

def require_confirmed_write(
    *,
    user: UserInfo | None,
    pending,
    expected_type: str,
    write_confirmed: bool,
) -> dict | None:
    if user is None:
        return {"error": True, "message": "用户上下文不可用"}
    if pending is None or getattr(pending, "type", None) != expected_type:
        return {"error": True, "message": "没有待确认的动作"}
    if getattr(pending, "user_id", None) != user.user_id:
        return {"error": True, "message": "待确认动作不属于当前用户"}
    if is_expired(getattr(pending, "expires_at", None)):
        return {"error": True, "message": "待确认动作已过期，请重新发起"}
    if not write_confirmed:
        return {"error": True, "message": "需要用户明确确认后才能执行写入"}
    return None
