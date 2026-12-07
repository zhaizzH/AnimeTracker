
from dataclasses import dataclass

from app.chat.models import Message

@dataclass(frozen=True)
class HistoryWindow:

    messages: list[Message]
    dropped: int

def apply_history_window(
    messages: list[Message],
    *,
    max_messages: int,
    max_chars: int,
) -> HistoryWindow:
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

    while kept and kept[0].role != "user":
        kept.pop(0)

    return HistoryWindow(
        messages=kept,
        dropped=len(messages) - len(kept),
    )
