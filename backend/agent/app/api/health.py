
from __future__ import annotations

import asyncio
import logging
from typing import Any

from app.adapters.business_envelope import is_error
from app.adapters.redis.vector_set import probe_vector_set_commands
from app.config import resolve_llm_provider

logger = logging.getLogger(__name__)

BUSINESS_LIVENESS_PATH = "/actuator/health/liveness"

PROBE_TIMEOUT_SECONDS = 2.0
TOTAL_TIMEOUT_SECONDS = 3.0

_PROBE_NAMES = ("redis", "business", "rag")
_DOWN = "down"

async def build_health_report(
    *,
    settings_obj: Any,
    store: Any,
    business: Any,
    rag_redis: Any,
) -> dict[str, Any]:
    llm = _probe_llm(settings_obj)
    checks: dict[str, str] = {name: _DOWN for name in _PROBE_NAMES}

    async def guarded(name: str, probe: Any) -> None:
        try:
            checks[name] = await asyncio.wait_for(probe, timeout=PROBE_TIMEOUT_SECONDS)
        except Exception:
            checks[name] = _DOWN

    try:
        await asyncio.wait_for(
            asyncio.gather(
                guarded("redis", _probe_redis(store)),
                guarded("business", _probe_business(business)),
                guarded("rag", _probe_rag(settings_obj, rag_redis)),
            ),
            timeout=TOTAL_TIMEOUT_SECONDS,
        )
    except asyncio.TimeoutError:
        logger.warning("health 探测超出总预算，未完成分项按 down 报告")

    checks["llm"] = llm
    return {
        "status": "degraded" if any(value == _DOWN for value in checks.values()) else "ok",
        "llm_configured": llm == "ok",
        "checks": checks,
    }

def _probe_llm(settings_obj: Any) -> str:
    try:
        resolve_llm_provider(settings_obj)
    except Exception:
        return _DOWN
    return "ok"

async def _probe_redis(store: Any) -> str:
    if store is None:
        return _DOWN
    await store.init_db()
    return "ok"

async def _probe_business(business: Any) -> str:
    if business is None:
        return _DOWN
    response = await asyncio.to_thread(
        business.request,
        "GET",
        BUSINESS_LIVENESS_PATH,
        timeout_seconds=PROBE_TIMEOUT_SECONDS,
    )
    if is_error(response):
        return _DOWN
    return "ok"

async def _probe_rag(settings_obj: Any, rag_redis: Any) -> str:
    if not getattr(settings_obj, "rag_enabled", False):
        return "disabled"
    if rag_redis is None:
        return _DOWN
    await asyncio.to_thread(probe_vector_set_commands, rag_redis)
    return "ok"
