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

# 同时出现时的取值顺序。固定顺序是为了让不同端点的行为一致——
# 此前三处的顺序各不相同。
_ITEM_KEYS: Sequence[str] = ("items", "candidates", "content", "data")


def is_error(response: Any) -> bool:
    """网关把失败包成 `{"error": True, ...}` 返回，不抛异常。"""
    return isinstance(response, Mapping) and bool(response.get("error"))


def error_message(response: Any, *, default: str = "业务侧返回未知错误") -> str:
    if not isinstance(response, Mapping):
        return default
    message = response.get("message")
    return str(message) if message else default


def items(response: Any) -> list[Any] | None:
    """从四种信封形状里取出列表。

    返回 `None` 表示**形状无法识别**，与「识别到但为空」的 `[]` 是两件事：
    前者必须 fail-closed，后者是合法的空结果。此前三处消费方用 `[]` 覆盖了这两种情况，
    于是畸形响应会被当成「没有结果」而放行。
    """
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
    if not isinstance(response, Mapping):
        return None
    value = response.get("indexVersion", response.get("index_version"))
    if not isinstance(value, str):
        return None
    value = value.strip()
    if not value or ":" in value or any(char.isspace() for char in value):
        return None
    return value
