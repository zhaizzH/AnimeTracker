
from __future__ import annotations

import pytest
from langchain_core.messages import AIMessageChunk
from langchain_deepseek import ChatDeepSeek

from app.adapters.llm.agent_factory import create_llm

def _deepseek(**overrides):
    kwargs = dict(
        provider="deepseek",
        model="deepseek-v4-flash",
        temperature=0.3,
        api_key="test-key",
        max_tokens=4096,
        base_url="https://api.deepseek.com",
        reasoning_effort="high",
    )
    kwargs.update(overrides)
    return create_llm(**kwargs)

class TestDeepSeekClient:
    def test_creates_deepseek_client(self):
        llm = _deepseek()
        assert isinstance(llm, ChatDeepSeek)
        assert llm.model_name == "deepseek-v4-flash"

    def test_thinking_enabled_via_extra_body(self):
        llm = _deepseek()
        assert llm.extra_body == {"thinking": {"type": "enabled"}}

    def test_reasoning_effort_passed_through(self):
        assert _deepseek(reasoning_effort="max").reasoning_effort == "max"

    def test_base_url_omitted_when_not_configured(self):
        llm = _deepseek(base_url=None)
        assert llm.openai_api_base is None

class TestRequestPayload:
    def test_max_tokens_keeps_legacy_field_name(self):
        payload = _deepseek()._get_request_payload("hi")
        assert payload["max_tokens"] == 4096
        assert "max_completion_tokens" not in payload

    def test_extra_body_survives_bind_tools(self):
        from langchain_core.tools import tool

        @tool
        def ping(x: int) -> int:
            """ping"""
            return x

        bound = _deepseek().bind_tools([ping])
        payload = bound._get_request_payload("hi", **bound.kwargs)
        assert payload["extra_body"] == {"thinking": {"type": "enabled"}}
        assert payload["tools"][0]["function"]["name"] == "ping"

class TestReasoningCapture:
    def test_deepseek_client_itself_captures_reasoning_content(self):
        llm = _deepseek()
        chunk = {
            "choices": [{"delta": {"reasoning_content": "思考中"}, "index": 0, "finish_reason": None}],
            "usage": None, "id": "x", "model": "deepseek-v4-flash", "created": 1,
            "object": "chat.completion.chunk",
        }
        generation = llm._convert_chunk_to_generation_chunk(chunk, AIMessageChunk, None)
        assert generation.message.additional_kwargs["reasoning_content"] == "思考中"

class TestDashScopeRemoved:
    def test_dashscope_provider_is_rejected(self):
        with pytest.raises(ValueError, match="仅支持 deepseek"):
            _deepseek(provider="dashscope")

    def test_dashscope_is_not_reachable_from_factory(self):
        from app.config import Settings, resolve_llm_provider

        settings = Settings(
            _env_file=None,
            llm_provider="dashscope",
            dashscope_api_key="k",
            deepseek_api_key="k",
        )
        with pytest.raises(ValueError, match="仅支持 deepseek"):
            resolve_llm_provider(settings)
