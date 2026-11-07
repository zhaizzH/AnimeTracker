"""G1：路由失败必须降级出答案，不得打掉整轮。

``_resolve_routing_result`` 的抛错语义保持不变（解析器不猜），捕获与降级在节点内。
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from app.agent.client import gateway as gateway_module
from app.agent.client.gateway import build_gateway_router
from app.agent.routing import ALLOWED_TARGETS

_BAD_PAYLOADS = [
    '"x"',                          # JSON 合法但非对象
    "123",
    "true",
    '["a"]',
    "不是 JSON",                     # 模型加了说明文字
    '{"route_target": "admin_agent"}',  # target 越界
]


class _FakeAgent:
    """按顺序吐出预设 content；用来模拟模型第一次坏、第二次好。"""

    def __init__(self, contents: list[str]) -> None:
        self.contents = contents
        self.calls = 0

    async def ainvoke(self, _payload: dict) -> dict:
        self.calls += 1
        content = self.contents[min(self.calls - 1, len(self.contents) - 1)]
        return {"messages": [SimpleNamespace(type="ai", content=content, usage_metadata=None)]}


def _router(monkeypatch, contents: list[str]):
    agent = _FakeAgent(contents)
    monkeypatch.setattr(gateway_module, "create_agent", lambda **_kwargs: agent)
    dependencies = SimpleNamespace(
        llm_factory=SimpleNamespace(
            provider="deepseek",
            create=lambda **_kwargs: SimpleNamespace(model_name="fake"),
        ),
        prompt_repository=SimpleNamespace(get=lambda _key, _path: "prompt {history} {question} {date}"),
    )
    return build_gateway_router(dependencies), agent


def _state(question: str) -> dict:
    return {"current_question": question, "history_messages": [], "pending_action": None}


@pytest.mark.parametrize("payload", _BAD_PAYLOADS)
def test_bad_payload_degrades_instead_of_raising(monkeypatch, payload: str) -> None:
    router, agent = _router(monkeypatch, [payload])
    out = router(_state("搜索科幻动画"))
    assert out["route_source"] == "fallback"
    assert out["routing"]["route_target"] in ALLOWED_TARGETS
    assert agent.calls == 2  # 1 次重试


def test_retry_then_success_is_still_llm_source(monkeypatch) -> None:
    router, agent = _router(monkeypatch, ["不是 JSON", '{"route_target": "discover_agent"}'])
    out = router(_state("随便聊聊"))
    assert out["route_source"] == "llm"
    assert out["routing"]["route_target"] == "discover_agent"
    assert agent.calls == 2


def test_fallback_uses_keyword_table(monkeypatch) -> None:
    router, _agent = _router(monkeypatch, ["不是 JSON"])
    out = router(_state("下周五有哪些新番"))
    assert out["routing"]["route_target"] == "discover_agent"
    assert out["route_source"] == "fallback"


def test_fallback_defaults_to_search_agent(monkeypatch) -> None:
    router, _agent = _router(monkeypatch, ["不是 JSON"])
    out = router(_state("帮我看看这部"))
    assert out["routing"]["route_target"] == "search_agent"
    assert out["route_source"] == "fallback"


def test_fallback_does_not_change_write_confirmed(monkeypatch) -> None:
    # 降级只改路由，不碰写入授权：非确认句仍为 False，确认句仍为 True
    router, _agent = _router(monkeypatch, ["不是 JSON"])
    assert router(_state("帮我看看这部"))["write_confirmed"] is False
    assert router(_state("确认"))["write_confirmed"] is True


# --------------------------------------------------------------------------- #
# G4：四种来源各发一条 agent.route.completed
# --------------------------------------------------------------------------- #

def _route_events(caplog) -> list[dict]:
    import json

    events = []
    for record in caplog.records:
        try:
            payload = json.loads(record.getMessage())
        except (TypeError, ValueError):
            continue
        if payload.get("event") == "agent.route.completed":
            events.append(payload)
    return events


def _no_llm_router():
    return build_gateway_router(SimpleNamespace(llm_factory=None, prompt_repository=None))


def test_route_completed_covers_all_four_sources(monkeypatch, caplog) -> None:
    caplog.set_level("INFO")

    _no_llm_router()({
        "current_question": "确认",
        "pending_action": SimpleNamespace(type="ADD_TO_WISHLIST"),
    })
    _no_llm_router()({"current_question": "把某番加入想看", "pending_action": None})

    good_router, _ = _router(monkeypatch, ['{"route_target": "discover_agent"}'])
    good_router(_state("随便聊聊"))

    bad_router, _ = _router(monkeypatch, ["不是 JSON"])
    bad_router(_state("随便"))

    events = _route_events(caplog)
    assert [event["routeSource"] for event in events] == ["pending", "write_intent", "llm", "fallback"]
    for event in events:
        assert event["routeTarget"] in ALLOWED_TARGETS
        assert isinstance(event["routeLatencyMs"], int)
        assert "retryCount" in event


def test_fallback_event_reports_one_retry(monkeypatch, caplog) -> None:
    caplog.set_level("INFO")
    router, _ = _router(monkeypatch, ["不是 JSON"])
    router(_state("随便"))
    fallback = [e for e in _route_events(caplog) if e["routeSource"] == "fallback"]
    assert fallback and fallback[-1]["retryCount"] == 1


def test_request_log_reads_route_source_from_state() -> None:
    from app.chat.streaming import _extract_route_source, _extract_route_target

    state = {"routing": {"route_target": "discover_agent"}, "route_source": "fallback"}
    assert _extract_route_target(state) == "discover_agent"
    assert _extract_route_source(state) == "fallback"
    assert _extract_route_source({}) is None
