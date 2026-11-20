"""瞬时故障判据：区分「等一会儿再试就有机会」与「改请求才有用」。

为什么放在 adapters 而不是领域层：`directory-structure.md` 的「Python Agent 放置
规则」要求 httpx / redis 这类客户端知识只留在 `app/adapters`。领域层（含
`app/agent/budget_middleware.py` 的重试包装）只调 ``is_transient_exception``，
不 import 任何供应商异常类型。

与 ``business_envelope`` 的分工：信封把 HTTP 失败归一成四值结局（消费方据此决定
重试/降级）；本模块只处理**异常路径**——信封之外直接冒到工具层的连接中断、超时。
"""

from __future__ import annotations

import httpx
import redis

# 明确可重试的 HTTP 状态：429 表示「等一会儿」，5xx 表示对端暂时故障。
_RETRYABLE_STATUS = frozenset({429})


def is_transient_exception(exc: BaseException) -> bool:
    """该异常是否属于「瞬时失败，可原样重试一次」。

    默认拒绝：``GraphBubbleUp``、取消、业务校验异常一律返回 ``False``，由调用方
    继续向上抛。``redis`` 的 ``TimeoutError`` / ``ConnectionError`` 与内置
    ````TimeoutError`` 不同类，必须分开判。
    """
    if isinstance(exc, (httpx.TimeoutException, httpx.NetworkError)):
        return True
    if isinstance(exc, httpx.HTTPStatusError):
        code = exc.response.status_code
        return code in _RETRYABLE_STATUS or 500 <= code <= 599
    return isinstance(exc, (redis.ConnectionError, redis.TimeoutError))
