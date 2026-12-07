
from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import os
import re
import sys
import time
import uuid
from collections.abc import Awaitable, Callable
from contextvars import ContextVar, Token

from starlette.requests import Request
from starlette.responses import Response

HEADER_X_REQUEST_ID = "X-Request-ID"
SERVICE_NAME = "animetracker-agent"
_VALID_ID = re.compile(r"^[A-Za-z0-9._-]{1,128}$")

logger = logging.getLogger(__name__)

_trace_id: ContextVar[str | None] = ContextVar("trace_id", default=None)
_session_hash: ContextVar[str | None] = ContextVar("session_hash", default=None)
_user_hash: ContextVar[str | None] = ContextVar("user_hash", default=None)

_ALLOWED_FIELDS = {
    "provider", "model", "slot", "durationMs", "firstTokenMs",
    "success", "errorType", "toolName", "routeTarget", "businessStatus",
    "inputTokens", "outputTokens", "totalTokens",
    "sessionHash", "userHash", "toolCount",
    "jobId", "indexVersion", "dimensions", "candidateCount", "filteredCount", "fallbackType",
    "routeSource", "routeLatencyMs", "retryCount",
    "historyDropped", "historyBudget",
    "toolLimitHit", "modelLimitHit",
}

_RAG_EVENTS = frozenset({
    "rag.import.completed", "rag.index.completed", "rag.retrieval.completed",
    "rag.index.switch", "rag.fallback.used", "rag.data_quality.completed",
    "rag.evidence.enriched",
})

_RAG_ALLOWED_FIELDS = frozenset({
    "jobId", "indexVersion", "dimensions", "candidateCount", "filteredCount", "fallbackType",
    "success", "errorType",
})

_HASH_SALT = "animetracker-agent-observability-salt-v1"

def set_trace_context(trace_id: str | None, session_id: str | None = None, user_id: str | None = None) -> Token:
    token = _trace_id.set(trace_id)
    if session_id is not None:
        _session_hash.set(hash_value(session_id))
    if user_id is not None:
        _user_hash.set(hash_value(str(user_id)))
    return token

def get_trace_id() -> str | None:
    return _trace_id.get()

def get_session_hash() -> str | None:
    return _session_hash.get()

def get_user_hash() -> str | None:
    return _user_hash.get()

def reset_trace_context(token: Token) -> None:
    _trace_id.reset(token)
    _session_hash.set(None)
    _user_hash.set(None)

def sanitize_trace_id(value: str | None) -> str:
    if value and _VALID_ID.match(value.strip()):
        return value.strip()
    return str(uuid.uuid4())

async def trace_context_middleware(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    trace_id = sanitize_trace_id(request.headers.get(HEADER_X_REQUEST_ID))
    token = set_trace_context(trace_id)
    try:
        response = await call_next(request)
        response.headers[HEADER_X_REQUEST_ID] = trace_id
        return response
    finally:
        reset_trace_context(token)

def hash_value(value: str | None) -> str | None:
    if not value:
        return None
    return hashlib.sha256(f"{_HASH_SALT}:{value}".encode("utf-8")).hexdigest()[:16]

def llm_model_name(llm) -> str | None:
    if llm is None:
        return None
    name = getattr(llm, "model_name", None)
    if name:
        return str(name)
    return getattr(llm, "model", None)

def elapsed_ms(started: float) -> int:
    return round((time.perf_counter() - started) * 1000)

def classify_error(exc: BaseException) -> str:
    if isinstance(exc, asyncio.CancelledError):
        return "CLIENT_DISCONNECTED"
    if isinstance(exc, TimeoutError):
        return "MODEL_TIMEOUT"
    if isinstance(exc, (ValueError, TypeError)):
        return "MODEL_RESPONSE_INVALID"
    return "INTERNAL_ERROR"

def log_event(event: str, **fields) -> None:
    if event.startswith("rag.") and event not in _RAG_EVENTS:
        return
    payload = {"service": SERVICE_NAME, "event": event, "traceId": _trace_id.get()}
    allowed_fields = _RAG_ALLOWED_FIELDS if event in _RAG_EVENTS else _ALLOWED_FIELDS
    payload.update({k: v for k, v in fields.items() if k in allowed_fields})
    payload = {k: v for k, v in payload.items() if v is not None}
    logger.info(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))

class JsonFormatter(logging.Formatter):

    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
            "level": record.levelname,
            "service": SERVICE_NAME,
            "traceId": _trace_id.get(),
            "logger": record.name,
            "message": record.getMessage(),
        }
        payload = {k: v for k, v in payload.items() if v is not None}
        return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))

_C = {
    "reset": "\033[0m", "dim": "\033[2m", "bold": "\033[1m",
    "grey": "\033[90m", "cyan": "\033[36m", "blue": "\033[34m",
    "yellow": "\033[33m", "magenta": "\033[35m", "green": "\033[32m",
    "red": "\033[31m",
}
_LEVEL_COLOR = {"DEBUG": "grey", "INFO": "green", "WARNING": "yellow",
                "ERROR": "red", "CRITICAL": "red"}
_EVENT_COLOR = {"agent.model.completed": "blue", "agent.request.completed": "cyan"}

class HumanFormatter(logging.Formatter):

    def format(self, record: logging.LogRecord) -> str:
        t = self.formatTime(record, "%H:%M:%S")
        level = record.levelname
        lc = _LEVEL_COLOR.get(level, "grey")
        head = f"{_C['dim']}{t}{_C['reset']} {_C[lc]}{level:<7}{_C['reset']}"

        trace = _trace_id.get()
        trace_part = f" {_C['grey']}tid={trace[:8]}{_C['reset']}" if trace else ""

        msg = record.getMessage()
        if "agent.model.completed" in msg or "agent.request.completed" in msg:
            try:
                ev = json.loads(msg)
            except json.JSONDecodeError:
                ev = None
            if ev:
                color = _EVENT_COLOR.get(ev.get("event", ""), "cyan")
                name = (f"{_C['bold']}{_C[color]}{ev.get('event')}{_C['reset']}")
                lines = [f"{head}{trace_part} {name}"]
                for k, v in ev.items():
                    if k in ("service", "event", "traceId"):
                        continue
                    lines.append(f"    {_C['cyan']}{k:<14}{_C['reset']}{v}")
                return "\n".join(lines)

        if record.name in ("uvicorn.access", "uvicorn.error"):
            return f"{head} {msg}"

        return f"{head}{trace_part} {msg}"

def configure_logging() -> None:
    human = os.getenv("ANIMETRACKER_LOG", "").lower() in ("1", "true", "yes", "human")
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(HumanFormatter() if human else JsonFormatter())
    for name in ("", "uvicorn", "uvicorn.error", "uvicorn.access"):
        target = logging.getLogger(name)
        target.handlers = [handler]
        target.setLevel(logging.INFO)
        target.propagate = False
