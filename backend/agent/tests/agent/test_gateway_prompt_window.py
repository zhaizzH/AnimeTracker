
from __future__ import annotations

from types import SimpleNamespace

from app.agent.client.gateway import _build_gateway_prompt

def _msg(content: str, type_: str = "human") -> SimpleNamespace:
    return SimpleNamespace(type=type_, content=content)

def _deps() -> SimpleNamespace:
    return SimpleNamespace(
        prompt_repository=SimpleNamespace(
            get=lambda _key, _path: "日期:{date}\n历史:\n{history}\n问题:{question}"
        )
    )

def test_long_history_is_bounded_and_marked() -> None:
    history = [_msg(f"第{i}轮：我想找一部类似的番剧推荐看看") for i in range(60)]
    state = {"history_messages": history, "current_question": "那有没有评分高一点的"}
    prompt = _build_gateway_prompt(state, _deps())
    assert len(prompt) < 2500
    assert "更早的对话已省略" in prompt
    assert "那有没有评分高一点的" in prompt

def test_short_history_is_not_marked() -> None:
    history = [_msg("帮我找部番"), _msg("找到了这部", type_="ai")]
    state = {"history_messages": history, "current_question": "再来一部"}
    prompt = _build_gateway_prompt(state, _deps())
    assert "更早的对话已省略" not in prompt
    assert "帮我找部番" in prompt

def test_char_budget_binds_before_message_count() -> None:
    history = [_msg("长" * 396) for _ in range(10)]
    state = {"history_messages": history, "current_question": "继续"}
    prompt = _build_gateway_prompt(state, _deps())
    assert len(prompt) < 2500
    assert "更早的对话已省略" in prompt

def test_single_overlong_message_is_truncated_not_dropped() -> None:
    history = [_msg("旧" * 10), _msg("新" * 5000)]
    state = {"history_messages": history, "current_question": "继续"}
    prompt = _build_gateway_prompt(state, _deps())
    assert len(prompt) < 2500
    assert "新" * 100 in prompt
