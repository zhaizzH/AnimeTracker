"""模型可见历史窗口（design D1）。

只裁剪「送进模型的历史视图」，不碰 ``agent:messages:{session_id}`` 的存储。
字符数按 ``sum(len(m.content))`` 计算，不宣称 token 数。

三个视图必须分开命名，混用是这类改动的第一号错误源：

- 会话历史：Redis 里的全量，本模块不读写；
- 模型可见视图：本模块的输出；
- 路由视图：``gateway.py`` 的 12 条 / 2000 字，在更下游，天然被本模块约束。
"""

from dataclasses import dataclass

from app.chat.models import Message


@dataclass(frozen=True)
class HistoryWindow:
    """一次裁剪的结果：保留的消息（时间正序）与被丢弃的条数。"""

    messages: list[Message]
    dropped: int


def apply_history_window(
    messages: list[Message],
    *,
    max_messages: int,
    max_chars: int,
) -> HistoryWindow:
    """按条数与字符双硬上限保留最新历史，并保证窗口首条是 user。

    ``messages`` 的末条必须是本轮用户的 ``user`` 消息——这是 ChatService 先落库
    当前提问再读历史的内部不变量。非法输入 fail-fast，不返回畸形窗口。
    """
    if max_messages <= 0:
        raise ValueError(f"max_messages 必须为正数，实际为 {max_messages}")
    if max_chars <= 0:
        raise ValueError(f"max_chars 必须为正数，实际为 {max_chars}")
    if not messages:
        return HistoryWindow(messages=[], dropped=0)

    current = messages[-1]
    if current.role != "user":
        raise ValueError(f"历史末条必须是当前 user 消息，实际为 {current.role!r}")
    if len(current.content) > max_chars:
        # 不截断、不改写当前请求：宁可让 ChatService 失败，也不给模型半个问题。
        raise ValueError(
            f"当前 user 消息 {len(current.content)} 字符已超过字符预算 {max_chars}"
        )

    kept: list[Message] = [current]
    used_chars = len(current.content)
    for message in reversed(messages[:-1]):
        next_chars = used_chars + len(message.content)
        if len(kept) + 1 > max_messages or next_chars > max_chars:
            break
        kept.append(message)
        used_chars = next_chars
    kept.reverse()

    # 从最新向最旧收集必然可能出现以 assistant 开头的窗口；对偶清理只会更短。
    while kept and kept[0].role != "user":
        kept.pop(0)

    return HistoryWindow(
        messages=kept,
        dropped=len(messages) - len(kept),
    )
