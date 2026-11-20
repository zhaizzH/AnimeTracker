"""AC8：预算配置的启动期校验契约（design D6）。

五个字段都不允许「0 = 关闭预算」；历史字符预算不得低于 ``ChatRequest.content``
的 4096 上限，否则合法请求可能在窗口里放不下。
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
from pydantic import ValidationError

from app.config import Settings

BUDGET_DEFAULTS: dict[str, int] = {
    "agent_history_max_messages": 40,
    "agent_history_max_chars": 12000,
    "agent_tool_call_limit": 12,
    "agent_model_call_limit": 8,
    "agent_recursion_limit": 60,
}

_TEMPLATE = Path(__file__).resolve().parent.parent / ".env.example"
_KEY_PATTERN = re.compile(r"^([A-Z][A-Z0-9_]*)=", re.MULTILINE)


@pytest.fixture(autouse=True)
def _isolate_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """环境变量与真实 .env 都不参与，断言的是代码里的默认值。"""
    for name in BUDGET_DEFAULTS:
        monkeypatch.delenv(name.upper(), raising=False)


def _settings(**overrides: int) -> Settings:
    return Settings(_env_file=None, **overrides)


@pytest.mark.parametrize(("field", "expected"), sorted(BUDGET_DEFAULTS.items()))
def test_budget_defaults(field: str, expected: int) -> None:
    assert getattr(_settings(), field) == expected


@pytest.mark.parametrize("field", sorted(BUDGET_DEFAULTS))
@pytest.mark.parametrize("value", [0, -1, -100])
def test_non_positive_budget_fails_at_startup(field: str, value: int) -> None:
    """0 不是「无限」，是不合法配置。"""
    with pytest.raises(ValidationError):
        _settings(**{field: value})


def test_history_chars_floor_matches_chat_request_limit() -> None:
    assert _settings(agent_history_max_chars=4096).agent_history_max_chars == 4096
    with pytest.raises(ValidationError):
        _settings(agent_history_max_chars=4095)


def test_no_outer_recursion_setting() -> None:
    """内外层共用同一个 recursion 值，不存在第二个配置项。"""
    assert "agent_recursion_limit_outer" not in Settings.model_fields


def test_template_declares_every_budget_key() -> None:
    """模板缺键不致命但会误导部署；5 个键必须写在 `.env.example` 里。"""
    declared = set(_KEY_PATTERN.findall(_TEMPLATE.read_text(encoding="utf-8")))
    missing = {name.upper() for name in BUDGET_DEFAULTS} - declared
    assert not missing, f".env.example 缺少预算配置键: {sorted(missing)}"
