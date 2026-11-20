"""AC1 / AC3：模型可见历史窗口的双硬上限（design D1）。

期望值全部来自手算字面量，不由被测算法重算。
"""

from __future__ import annotations

import pytest

from app.chat.history_window import apply_history_window
from app.chat.models import Message

SESSION = "s1"


def _msg(role: str, content: str) -> Message:
    return Message(session_id=SESSION, role=role, content=content)


def _fixed_length_history(turns: int) -> list[Message]:
    """等长消息，让字符预算的手算边界可预测。"""
    out: list[Message] = []
    for _ in range(turns):
        out.append(_msg("user", "uuu"))
        out.append(_msg("assistant", "aaa"))
    out.append(_msg("user", "cccc"))
    return out


def _alternating(turns: int) -> list[Message]:
    out: list[Message] = []
    for i in range(turns):
        out.append(_msg("user", f"问题{i}"))
        out.append(_msg("assistant", f"回答{i}"))
    out.append(_msg("user", "当前问题"))
    return out


class TestHappyPath:
    def test_empty_history_returns_empty_window(self) -> None:
        window = apply_history_window([], max_messages=40, max_chars=12000)
        assert window.messages == []
        assert window.dropped == 0

    def test_history_within_budget_is_returned_unchanged(self) -> None:
        history = [_msg("user", "你好"), _msg("assistant", "在"), _msg("user", "找番")]
        window = apply_history_window(history, max_messages=40, max_chars=12000)
        assert window.messages == history
        assert [id(m) for m in window.messages] == [id(m) for m in history]
        assert window.dropped == 0

    def test_current_user_message_is_always_last(self) -> None:
        window = apply_history_window(_alternating(5), max_messages=40, max_chars=12000)
        assert window.messages[-1].content == "当前问题"
        assert window.messages[0].role == "user"


class TestMessageCountCeiling:
    def test_exactly_at_ceiling_keeps_everything(self) -> None:
        history = _alternating(2)  # user/ai/user/ai/user = 5 条
        window = apply_history_window(history, max_messages=5, max_chars=12000)
        assert len(window.messages) == 5
        assert window.dropped == 0

    def test_one_over_ceiling_drops_oldest(self) -> None:
        history = _alternating(2)  # 5 条
        window = apply_history_window(history, max_messages=4, max_chars=12000)
        # 保留 4 条后首条是 assistant("回答1")，头部对偶清理丢掉它 → 3 条
        assert len(window.messages) == 3
        assert window.messages[0].role == "user"
        assert window.messages[-1].content == "当前问题"
        assert window.dropped == 2

    def test_ceiling_of_one_still_keeps_current_user(self) -> None:
        window = apply_history_window(_alternating(3), max_messages=1, max_chars=12000)
        assert [m.content for m in window.messages] == ["当前问题"]
        assert window.dropped == 6

    def test_far_over_ceiling_is_capped(self) -> None:
        """上限于条数：只保证不超限、首条 user、末条是当前提问。"""
        window = apply_history_window(_alternating(100), max_messages=40, max_chars=10**6)
        # 40 条的窗口首条恰为 assistant，对偶清理再丢 1 条 → 39
        assert len(window.messages) == 39
        assert len(window.messages) <= 40
        assert window.dropped == 201 - 39
        assert window.messages[0].role == "user"
        assert window.messages[-1].content == "当前问题"


class TestCharacterCeiling:
    def test_exactly_at_ceiling_keeps_everything(self) -> None:
        history = [_msg("user", "ab"), _msg("assistant", "cd"), _msg("user", "ef")]
        window = apply_history_window(history, max_messages=10, max_chars=6)
        assert len(window.messages) == 3
        assert window.dropped == 0

    def test_one_char_over_ceiling_drops_oldest(self) -> None:
        history = [_msg("user", "ab"), _msg("assistant", "cd"), _msg("user", "ef")]
        window = apply_history_window(history, max_messages=10, max_chars=5)
        # 4 + 2 = 6 > 5，只能保留当前 user；头部 assistant 被对偶清理一并丢掉
        assert [m.content for m in window.messages] == ["ef"]
        assert window.dropped == 2

    def test_either_ceiling_stops_the_scan(self) -> None:
        """单个请求命中不同上限：条数先到与字符先到各给一个手算结果。"""
        history = _fixed_length_history(50)  # 101 条，每条 3 字，当前 user 4 字
        by_chars = apply_history_window(history, max_messages=1000, max_chars=28)
        assert len(by_chars.messages) == 9
        assert sum(len(m.content) for m in by_chars.messages) == 28
        assert by_chars.dropped == 92

        by_count = apply_history_window(history, max_messages=4, max_chars=10_000)
        assert [m.role for m in by_count.messages] == ["user", "assistant", "user"]
        assert by_count.dropped == 98


class TestDualityCleanup:
    def test_head_assistant_is_dropped(self) -> None:
        history = [
            _msg("user", "最早的"),
            _msg("assistant", "回答0"),
            _msg("user", "问题1"),
            _msg("assistant", "回答1"),
            _msg("user", "当前问题"),
        ]
        window = apply_history_window(history, max_messages=4, max_chars=12000)
        assert window.messages[0].role == "user"
        assert window.messages[0].content == "问题1"
        assert window.messages[-1].content == "当前问题"

    def test_consecutive_assistant_messages_are_not_rewritten(self) -> None:
        history = [
            _msg("user", "问题0"),
            _msg("assistant", "回答0"),
            _msg("assistant", "*（生成已中断）*"),
            _msg("user", "当前问题"),
        ]
        window = apply_history_window(history, max_messages=40, max_chars=12000)
        assert [m.role for m in window.messages] == ["user", "assistant", "assistant", "user"]
        assert window.dropped == 0


class TestFailFast:
    def test_last_message_must_be_the_current_user(self) -> None:
        with pytest.raises(ValueError):
            apply_history_window(
                [_msg("user", "问"), _msg("assistant", "答")], max_messages=40, max_chars=12000
            )

    def test_all_assistant_history_is_rejected(self) -> None:
        with pytest.raises(ValueError):
            apply_history_window(
                [_msg("assistant", "答一"), _msg("assistant", "答二")],
                max_messages=40,
                max_chars=12000,
            )

    def test_current_user_over_char_budget_is_not_truncated(self) -> None:
        with pytest.raises(ValueError):
            apply_history_window(
                [_msg("user", "x" * 11)], max_messages=40, max_chars=10
            )

    @pytest.mark.parametrize(("max_messages", "max_chars"), [(0, 10), (-1, 10), (10, 0), (10, -5)])
    def test_non_positive_budget_is_rejected(self, max_messages: int, max_chars: int) -> None:
        with pytest.raises(ValueError):
            apply_history_window(
                [_msg("user", "当前")], max_messages=max_messages, max_chars=max_chars
            )


class TestNoMutation:
    @pytest.mark.parametrize(
        "history",
        [
            _alternating(80),
            [_msg("user", "问"), _msg("assistant", "答")],
            [],
        ],
    )
    def test_input_list_is_not_modified(self, history: list[Message]) -> None:
        snapshot = list(history)
        try:
            apply_history_window(history, max_messages=4, max_chars=12)
        except ValueError:
            pass
        assert history == snapshot
