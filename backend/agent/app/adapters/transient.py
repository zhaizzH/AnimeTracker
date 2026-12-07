
from __future__ import annotations

import httpx
import redis

_RETRYABLE_STATUS = frozenset({429})

def is_transient_exception(exc: BaseException) -> bool:
    if isinstance(exc, (httpx.TimeoutException, httpx.NetworkError)):
        return True
    if isinstance(exc, httpx.HTTPStatusError):
        code = exc.response.status_code
        return code in _RETRYABLE_STATUS or 500 <= code <= 599
    return isinstance(exc, (redis.ConnectionError, redis.TimeoutError))
