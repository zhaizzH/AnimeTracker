
from __future__ import annotations

from types import SimpleNamespace

import pytest

from app.agent.client.gateway import _resolve_routing_result
from app.agent.routing import ALLOWED_TARGETS

def _message(content):
    return SimpleNamespace(content=content)

def _payload(*, content, messages: int = 1) -> dict:
    return {"messages": [_message(content) for _ in range(messages)]}

@pytest.mark.parametrize("target", ALLOWED_TARGETS)
def test_valid_route_target_is_returned(target: str) -> None:
    raw = _payload(content=f'{{"route_target": "{target}"}}')
    assert _resolve_routing_result(raw) == {"route_target": target}

def test_uses_last_message_when_history_present() -> None:
    raw = {
        "messages": [
            _message('{"route_target": "search_agent"}'),
            _message('{"route_target": "recommend_agent"}'),
        ]
    }
    assert _resolve_routing_result(raw)["route_target"] == "recommend_agent"

def test_content_block_list_is_flattened_by_extract_text() -> None:
    raw = _payload(content=[{"type": "text", "text": '{"route_target": "discover_agent"}'}])
    assert _resolve_routing_result(raw)["route_target"] == "discover_agent"

@pytest.mark.parametrize(
    ("raw", "reason"),
    [
        (None, "非 mapping"),
        ("not-a-dict", "非 mapping"),
        ([], "非 mapping"),
    ],
)
def test_non_mapping_payload_raises(raw, reason: str) -> None:
    with pytest.raises(ValueError, match="载荷必须是映射"):
        _resolve_routing_result(raw)

@pytest.mark.parametrize("raw", [{}, {"messages": []}, {"messages": None}])
def test_empty_messages_raises(raw) -> None:
    with pytest.raises(ValueError, match="messages 不能为空"):
        _resolve_routing_result(raw)

@pytest.mark.parametrize("blank", ["", "   ", "\n"])
def test_blank_last_message_content_raises(blank: str) -> None:
    with pytest.raises(ValueError, match="content 为空"):
        _resolve_routing_result(_payload(content=blank))

def test_non_text_content_block_raises_as_empty() -> None:
    with pytest.raises(ValueError, match="content 为空"):
        _resolve_routing_result(_payload(content=[{"type": "image", "url": "x"}]))

@pytest.mark.parametrize("bad_json", ["not json", '{"route_target": ', "[]extra"])
def test_invalid_json_raises(bad_json: str) -> None:
    with pytest.raises(ValueError, match="JSON 无效"):
        _resolve_routing_result(_payload(content=bad_json))

@pytest.mark.parametrize(
    "target",
    ["", "   ", "search", "SEARCH_AGENT", "admin_agent", "'; DROP TABLE"],
)
def test_unsupported_route_target_raises(target: str) -> None:
    with pytest.raises(ValueError, match="不支持的 route_target"):
        _resolve_routing_result(_payload(content=f'{{"route_target": "{target}"}}'))

def test_surrounding_whitespace_is_tolerated() -> None:
    raw = _payload(content='{"route_target": "  search_agent  "}')
    assert _resolve_routing_result(raw) == {"route_target": "search_agent"}

@pytest.mark.parametrize("body", ["{}", '{"route_target": null}', '{"other": "x"}'])
def test_missing_route_target_raises(body: str) -> None:
    with pytest.raises(ValueError, match="不支持的 route_target"):
        _resolve_routing_result(_payload(content=body))

@pytest.mark.parametrize("content", ['"x"', "123", "true", '["a"]'])
def test_scalar_or_array_json_should_raise_value_error(content: str) -> None:
    with pytest.raises(ValueError, match="不支持的 route_target"):
        _resolve_routing_result(_payload(content=content))

def test_allowed_targets_is_the_frozen_contract() -> None:
    assert ALLOWED_TARGETS == ("search_agent", "discover_agent", "recommend_agent")
