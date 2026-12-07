
from __future__ import annotations

from typing import Any

IMPORT_LOCK_KEY = "animetracker:import:lock"
IMPORT_LOCK_TTL_SECONDS = 3600

def _matches(value: Any, token: str) -> bool:
    if isinstance(value, bytes):
        try:
            value = value.decode()
        except UnicodeDecodeError:
            return False
    return value == token

def acquire(redis_client: Any, token: str) -> bool:
    return bool(redis_client.set(IMPORT_LOCK_KEY, token, nx=True, ex=IMPORT_LOCK_TTL_SECONDS))

def release(redis_client: Any, token: str) -> bool:
    pipe = redis_client.pipeline()
    try:
        pipe.watch(IMPORT_LOCK_KEY)
        if not _matches(pipe.get(IMPORT_LOCK_KEY), token):
            return False
        pipe.multi()
        pipe.delete(IMPORT_LOCK_KEY)
        result = pipe.execute()
    except Exception:
        return False
    finally:
        pipe.reset()
    return bool(result)

def renew(redis_client: Any, token: str, ttl_seconds: int = IMPORT_LOCK_TTL_SECONDS) -> bool:
    pipe = redis_client.pipeline()
    try:
        pipe.watch(IMPORT_LOCK_KEY)
        if not _matches(pipe.get(IMPORT_LOCK_KEY), token):
            return False
        pipe.multi()
        pipe.pexpire(IMPORT_LOCK_KEY, int(ttl_seconds * 1000))
        result = pipe.execute()
    except Exception:
        return False
    finally:
        pipe.reset()
    return bool(result)
