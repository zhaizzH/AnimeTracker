
from __future__ import annotations

import pytest

from app.config import Settings, resolve_llm_provider

_MODEL = "MODEL-X"
_ROUTE = "ROUTE-Y"

def _settings(**overrides: str) -> Settings:
    return Settings(_env_file=None, **overrides)

class TestRouteModelContract:

    def test_explicit_deepseek_uses_route_model(self):
        resolved = resolve_llm_provider(_settings(
            llm_provider="deepseek",
            deepseek_api_key="k",
            deepseek_model=_MODEL,
            deepseek_model_route=_ROUTE,
        ))
        assert resolved.provider == "deepseek"
        assert resolved.model == _MODEL
        assert resolved.route_model == _ROUTE

    def test_key_fallback_deepseek_uses_route_model(self):
        resolved = resolve_llm_provider(_settings(
            llm_provider="",
            deepseek_api_key="k",
            deepseek_model=_MODEL,
            deepseek_model_route=_ROUTE,
        ))
        assert resolved.provider == "deepseek"
        assert resolved.route_model == _ROUTE

    def test_route_and_model_are_independent_fields(self):
        settings = _settings(deepseek_model=_MODEL, deepseek_model_route=_ROUTE)
        assert settings.deepseek_model != settings.deepseek_model_route

class TestDashScopeRemoved:

    def test_explicit_dashscope_is_rejected(self):
        with pytest.raises(ValueError, match="仅支持 deepseek"):
            resolve_llm_provider(_settings(
                llm_provider="dashscope",
                dashscope_api_key="k",
                deepseek_api_key="k",
            ))

    def test_key_fallback_with_only_dashscope_key_raises(self):
        with pytest.raises(ValueError, match="DEEPSEEK_API_KEY"):
            resolve_llm_provider(_settings(
                llm_provider="", dashscope_api_key="k", deepseek_api_key="",
            ))

    def test_both_keys_present_still_picks_deepseek(self):
        resolved = resolve_llm_provider(_settings(
            llm_provider="",
            deepseek_api_key="k",
            dashscope_api_key="k",
            deepseek_model=_MODEL,
            deepseek_model_route=_ROUTE,
        ))
        assert resolved.provider == "deepseek"
        assert resolved.route_model == _ROUTE
