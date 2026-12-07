
from __future__ import annotations

from typing import Any, Mapping, Sequence

from app.agent.ports import BusinessEnvelope, BusinessOutcome

_ITEM_KEYS: Sequence[str] = ("items", "candidates", "content", "data")

def _code_of(response: Mapping) -> int | None:
    value = response.get("code")
    try:
        code = int(value)
    except (TypeError, ValueError):
        return None
    return code

def classify(response: Any, *, timed_out: bool = False) -> BusinessEnvelope:
    if isinstance(response, BusinessEnvelope):
        return response
    message = error_message(response)
    if timed_out:
        return BusinessEnvelope(outcome=BusinessOutcome.UNKNOWN, message=message)
    if not (isinstance(response, Mapping) and response.get("error")):
        return BusinessEnvelope(outcome=BusinessOutcome.OK, data=response)
    code = _code_of(response)
    if code is None:
        return BusinessEnvelope(outcome=BusinessOutcome.UNAVAILABLE, message=message)
    if code == 429 or code >= 500:
        return BusinessEnvelope(outcome=BusinessOutcome.UNAVAILABLE, code=code, message=message)
    return BusinessEnvelope(outcome=BusinessOutcome.REJECTED, code=code, message=message)

def is_error(response: Any) -> bool:
    if isinstance(response, BusinessEnvelope):
        return not response.ok
    return isinstance(response, Mapping) and bool(response.get("error"))

def error_message(response: Any, *, default: str = "业务侧返回未知错误") -> str:
    if isinstance(response, BusinessEnvelope):
        return response.message or default
    if not isinstance(response, Mapping):
        return default
    message = response.get("message")
    return str(message) if message else default

def payload(response: Any) -> Any:
    if isinstance(response, BusinessEnvelope):
        return response.data if response.ok else None
    return response

def result_payload(response: Any) -> Any:
    if not isinstance(response, BusinessEnvelope):
        return response
    if response.ok:
        return response.data
    error: dict[str, Any] = {"error": True, "message": response.message}
    if response.code is not None:
        error["code"] = response.code
    if response.retryable:
        error["retryable"] = True
    if response.indeterminate:
        error["indeterminate"] = True
    return error

def items(response: Any) -> list[Any] | None:
    if isinstance(response, BusinessEnvelope):
        if not response.ok:
            return None
        response = response.data
    if isinstance(response, Mapping):
        for key in _ITEM_KEYS:
            value = response.get(key)
            if isinstance(value, list):
                return value
        return None
    if isinstance(response, list):
        return response
    return None

def index_version(response: Any) -> str | None:
    response = payload(response)
    if not isinstance(response, Mapping):
        return None
    value = response.get("indexVersion", response.get("index_version"))
    if not isinstance(value, str):
        return None
    value = value.strip()
    if not value or ":" in value or any(char.isspace() for char in value):
        return None
    return value
