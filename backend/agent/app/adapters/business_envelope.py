"""Business 响应信封的唯一解析点。

`HttpBusinessGateway` 已经把 `{code,message,data}` 拆掉、把 `data` 交给领域层，但 `data` 本身
还有几种形状：`{items: [...]}`、`{content: [...]}`、`{candidates: [...]}`、裸数组。
此前三处消费方各自猜键名与优先级：

- `app/rag/authority.py::items_of`
- `app/rag/entity_resolution.py::safe_resolved_subject_ids`
- `app/agent/client/actions/subject_resolution.py::_search_rows`

新端点只要换一种包装，就会落在其中一处之外。这里定死一套顺序，三处都改调它。

失败形状也一并收进来：网关用 `{"error": True, ...}` 表达失败（不抛异常），
判断与取文案散落在多个模块里。
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence

from app.agent.ports import BusinessEnvelope, BusinessOutcome

# 同时出现时的取值顺序。固定顺序是为了让不同端点的行为一致——
# 此前三处的顺序各不相同。
_ITEM_KEYS: Sequence[str] = ("items", "candidates", "content", "data")


def _code_of(response: Mapping) -> int | None:
    """取 HTTP 状态码；Business 的错误码就是状态码（见 Java 侧 `ErrorType`）。"""
    value = response.get("code")
    try:
        code = int(value)
    except (TypeError, ValueError):
        return None
    return code


def classify(response: Any, *, timed_out: bool = False) -> BusinessEnvelope:
    """把一次 Business 响应统一成信封——失败的唯一构造点。

    判定规则（`timed_out` 是传输层事实，响应体里看不出来，故由调用方显式传入）：

    - 成功载荷 → ``OK``，``data`` 即载荷本身；
    - ``timed_out`` → ``UNKNOWN``：写操作可能已经生效，不许重试，先读状态对账；
    - 无 code 的错误（连接失败等）→ ``UNAVAILABLE``：可以重试；
    - ``429`` / ``5xx`` → ``UNAVAILABLE``：要做的是「等一会儿」，不是「改请求」；
    - 其余 4xx → ``REJECTED``：按 ``code`` 分支，不重试。

    已经是信封的输入原样返回，调用方可重复分类而不改变语义。
    """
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
    """网关把失败包成 `{"error": True, ...}` 返回，不抛异常；信封按 ``ok`` 判。"""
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
    """取出载荷：信封取 ``data``，原始响应（旧替身、直传 dict）原样返回。

    消费方在过渡期需要同时接受两种输入时用这个函数，不要散落 ``isinstance`` 判断。
    """
    if isinstance(response, BusinessEnvelope):
        return response.data if response.ok else None
    return response


def result_payload(response: Any) -> Any:
    """把一次调用结果转成消费方能直接用的形状（工具返回值 / 领域 dict）。

    成功 → 载荷本身；失败 → ``{"error": True, "code": …, "message": …}``，
    与旧网关的失败形状一致，因此既有消费方与前端无需改动。
    """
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
        # 超时的写可能已经生效：消费方必须对账，不能直接重试。
        error["indeterminate"] = True
    return error


def items(response: Any) -> list[Any] | None:
    """从四种信封形状里取出列表。

    返回 `None` 表示**形状无法识别**，与「识别到但为空」的 `[]` 是两件事：
    前者必须 fail-closed，后者是合法的空结果。此前三处消费方用 `[]` 覆盖了这两种情况，
    于是畸形响应会被当成「没有结果」而放行。
    """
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
    """提取业务侧的索引发布指针。

    不含 `:` 与空白——它是发布标识，不是自由文本；非法值按缺失处理，
    由调用方 fail-closed（见 ADR 0006）。
    """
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
