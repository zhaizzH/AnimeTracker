"""AC5 / AC6：只读工具的一次结果感知重试（design D2 重试判据 / D4）。

资格默认拒绝：只有 ``@tool_call_status(retryable_read=True)`` 的工具能重试。
写操作、PendingAction 状态工具与导入工具即使抛瞬时异常也不重试。
"""

from __future__ import annotations

import json

import httpx
import pytest
import redis
from langchain.agents import create_agent
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.tools import tool

from app.agent.budget_middleware import (
    build_readonly_tool_retry_middleware,
)
from app.agent.middleware import (
    _REGISTERED,
    _RETRYABLE_READ_TOOLS,
    build_tool_status_middleware,
    tool_call_status,
)

READ_TOOLS = {
    "get_subject_detail",
    "get_episodes",
    "get_schedule",
    "search_subjects",
    "get_subjects_by_tag",
    "get_season_subjects",
    "get_popular_subjects",
    "get_top_rated",
    "get_stats",
    "get_my_collections",
    "get_my_collection",
    "get_my_stats",
    "get_my_watch_profile",
    "rag_search_subjects",
    "rag_discover_subjects",
    "rag_recommend_subjects",
}


class _OneToolCallModel(BaseChatModel):
    """只调一次工具，看到 ToolMessage 后作答。"""

    tool_name: str = "x"

    @property
    def _llm_type(self) -> str:
        return "one-tool-call"

    def bind_tools(self, tools, **kwargs):  # noqa: ANN001, ANN201 - 测试替身
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:  # noqa: ANN001, ANN201
        if any(isinstance(m, ToolMessage) for m in messages):
            reply = AIMessage(content="收尾")
        else:
            reply = AIMessage(
                content="", tool_calls=[{"name": self.tool_name, "args": {}, "id": "c1"}]
            )
        return ChatResult(generations=[ChatGeneration(message=reply)])


def _run(tool_obj, *, name: str, with_status: bool = True) -> list:
    """真实 create_agent 跑一次工具调用；返回实际的 ToolMessage 列表。"""
    middleware = [build_readonly_tool_retry_middleware([tool_obj])]
    if with_status:
        middleware.insert(0, build_tool_status_middleware())
    agent = create_agent(
        model=_OneToolCallModel(tool_name=name),
        tools=[tool_obj],
        middleware=middleware,
    )
    import asyncio

    result = asyncio.run(agent.ainvoke({"messages": [AIMessage(content="开始")]}))
    messages = list(result.get("messages") or [])
    return [m for m in messages if isinstance(m, ToolMessage)]


class _Flaky:
    """前 N 次按脚本失败，之后成功。"""

    def __init__(self, outcomes: list[object]) -> None:
        self.outcomes = outcomes
        self.calls = 0

    def __call__(self) -> str:
        outcome = self.outcomes[min(self.calls, len(self.outcomes) - 1)]
        self.calls += 1
        if isinstance(outcome, BaseException):
            raise outcome
        return json.dumps(outcome, ensure_ascii=False)


@pytest.fixture(autouse=True)
def _fast_retry(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("app.agent.budget_middleware.RETRY_DELAY_SECONDS", 0)


@pytest.fixture
def unique_names():
    created: list[str] = []
    yield created
    for name in created:
        _REGISTERED.pop(name, None)
        _RETRYABLE_READ_TOOLS.discard(name)


def _read_tool(name: str, impl: _Flaky, created: list[str]):
    created.append(name)

    @tool_call_status(display_name="探针读", retryable_read=True)
    @tool(name)
    def _probe() -> str:
        """只读探针。"""
        return impl()

    return _probe


def _write_tool(name: str, impl: _Flaky, created: list[str]):
    created.append(name)

    @tool_call_status(display_name="探针写")
    @tool(name)
    def _probe() -> str:
        """写探针。"""
        return impl()

    return _probe


# --------------------------------------------------------------- 资格契约


def test_only_declared_read_tools_are_retryable() -> None:
    from app.agent.admin.import_tool import build_trigger_recent_import_tool
    from app.agent.client.actions.collection_progress import build_collection_progress_tools
    from app.agent.client.actions.collection_type import build_collection_type_tools
    from app.agent.client.actions.subject_resolution import build_subject_resolution_tools
    from app.agent.client.actions.wishlist import build_wishlist_tools
    from app.agent.client.collections import build_collection_read_tools
    from app.agent.client.navigation import build_request_navigation_tool
    from app.agent.client.rag_tools import build_rag_tools
    from app.agent.time_tool import get_current_time
    from app.agent.tools.subject_catalog import build_subject_catalog_tools

    dummy = object()
    reads = [
        *build_subject_catalog_tools(dummy),
        *build_collection_read_tools(dummy),
        *build_rag_tools(dummy),
    ]
    writes = [
        *build_collection_progress_tools(dummy),
        *build_collection_type_tools(dummy, dummy),
        *build_subject_resolution_tools(dummy, dummy),
        *build_wishlist_tools(dummy),
        build_trigger_recent_import_tool(dummy),
        # 导航无 IO 也无状态，但它是用户可见动作，不属「安全只读查询」
        build_request_navigation_tool(),
        # 纯本地时间工具，不涉瞬时故障；标成可重试只会无谓延迟作答
        get_current_time,
    ]

    read_names = {t.name for t in reads}
    assert read_names == READ_TOOLS
    assert read_names <= _RETRYABLE_READ_TOOLS

    for write_tool in writes:
        assert write_tool.name not in _RETRYABLE_READ_TOOLS, f"{write_tool.name} 不得重试"


def test_later_declaration_without_flag_revokes_retry(unique_names) -> None:
    created = unique_names

    @tool_call_status(display_name="先标读", retryable_read=True)
    @tool("probe_revoke")
    def _a() -> str:
        """探针。"""
        return "ok"

    created.append("probe_revoke")
    assert "probe_revoke" in _RETRYABLE_READ_TOOLS

    @tool_call_status(display_name="后标写")
    @tool("probe_revoke")
    def _b() -> str:
        """探针。"""
        return "ok"

    assert "probe_revoke" not in _RETRYABLE_READ_TOOLS


# --------------------------------------------------------------- 行为矩阵


@pytest.mark.parametrize(
    ("outcomes", "label"),
    [
        ([httpx.ConnectError("boom"), {"ok": True}], "瞬时异常→成功"),
        ([{"error": True, "retryable": True, "code": 503}, {"ok": True}], "结构化 503→成功"),
        ([{"error": True, "indeterminate": True}, {"ok": True}], "只读超时→成功"),
    ],
)
def test_retryable_failure_is_retried_once(unique_names, caplog, outcomes, label) -> None:
    import logging

    impl = _Flaky(outcomes)
    probe = _read_tool("probe_retry_ok", impl, unique_names)

    with caplog.at_level(logging.INFO, logger="app.shared.observability"):
        tool_messages = _run(probe, name="probe_retry_ok")

    assert impl.calls == 2, label
    payload = json.loads(tool_messages[-1].content)
    assert payload == {"ok": True}, f"{label}: 模型必须看到第二次的成功结果"
    retries = [
        json.loads(r.getMessage())
        for r in caplog.records
        if r.getMessage().startswith("{") and '"agent.tool.retry"' in r.getMessage()
    ]
    assert len(retries) == 1, f"{label}: 必须恰好一次重试日志"
    assert retries[0]["retryCount"] == 1
    assert retries[0]["toolName"] == "probe_retry_ok"


def test_exhausted_retry_keeps_second_error_shape(unique_names) -> None:
    impl = _Flaky([{"error": True, "retryable": True, "code": 503}])
    probe = _read_tool("probe_retry_503", impl, unique_names)

    tool_messages = _run(probe, name="probe_retry_503")

    assert impl.calls == 2
    payload = json.loads(tool_messages[-1].content)
    assert payload == {"error": True, "retryable": True, "code": 503}


@pytest.mark.parametrize(
    "outcome",
    [
        {"error": True, "code": 404},  # REJECTED
        {"ok": True},  # 普通成功
        "not-json",  # 非 JSON
    ],
)
def test_non_retryable_results_hit_once(unique_names, caplog, outcome) -> None:
    import logging

    impl = _Flaky([outcome])
    probe = _read_tool("probe_no_retry", impl, unique_names)

    with caplog.at_level(logging.INFO, logger="app.shared.observability"):
        _run(probe, name="probe_no_retry")

    assert impl.calls == 1
    assert not [r for r in caplog.records if "agent.tool.retry" in r.getMessage()]


@pytest.mark.parametrize(
    "outcome",
    [
        httpx.ConnectError("boom"),
        # UNAVAILABLE：写工具在 5xx/429/连接失败时真的会拿到这个形状
        {"error": True, "retryable": True, "code": 503},
        # UNKNOWN：写超时的真实形状（classify(timed_out=True)），重试会造重复写入
        {"error": True, "indeterminate": True},
    ],
)
def test_write_tools_are_never_retried(unique_names, caplog, outcome) -> None:
    import logging

    impl = _Flaky([outcome])
    probe = _write_tool("probe_write", impl, unique_names)

    with caplog.at_level(logging.INFO, logger="app.shared.observability"):
        tool_messages = _run(probe, name="probe_write")

    assert impl.calls == 1, "写工具不得重试"
    assert not [r for r in caplog.records if "agent.tool.retry" in r.getMessage()]
    # 结构化错误原样透传；异常由外层状态中间件转成既有 {"error": ...} 形状
    payload = json.loads(tool_messages[-1].content)
    assert payload.get("error")


def test_non_transient_exception_propagates_without_retry(unique_names) -> None:
    impl = _Flaky([ValueError("不允许重试")])
    probe = _read_tool("probe_value_error", impl, unique_names)

    tool_messages = _run(probe, name="probe_value_error")

    assert impl.calls == 1
    assert json.loads(tool_messages[-1].content) == {"error": "不允许重试"}


def test_read_only_timeout_classes_are_transient(unique_names) -> None:
    for exc in (
        httpx.ReadTimeout("t"),
        redis.ConnectionError("c"),
        redis.TimeoutError("t"),
        httpx.HTTPStatusError(
            "429", request=httpx.Request("GET", "http://x"), response=httpx.Response(429)
        ),
        httpx.HTTPStatusError(
            "500", request=httpx.Request("GET", "http://x"), response=httpx.Response(500)
        ),
    ):
        impl = _Flaky([exc, {"ok": True}])
        name = f"probe_{type(exc).__name__.lower()}_{id(impl)}"
        probe = _read_tool(name, impl, unique_names)
        _run(probe, name=name)
        assert impl.calls == 2, f"{exc!r} 属于瞬时异常，应重试一次"


def test_retry_emits_single_function_call_pair(unique_names) -> None:
    """一次逻辑工具调用只发一组 start/end；重试只多一条日志。"""
    from app.chat.event_sink import reset_event_sink, set_event_sink
    from app.chat.events import AgentEvent, AgentEventType

    class _Collector:
        def __init__(self) -> None:
            self.events: list[AgentEvent] = []

        def emit(self, event: AgentEvent) -> None:
            self.events.append(event)

    impl = _Flaky([httpx.ConnectError("boom"), {"ok": True}])
    probe = _read_tool("probe_status_pair", impl, unique_names)
    collector = _Collector()
    token = set_event_sink(collector)
    try:
        agent = create_agent(
            model=_OneToolCallModel(tool_name="probe_status_pair"),
            tools=[probe],
            middleware=[
                build_tool_status_middleware(),
                build_readonly_tool_retry_middleware([probe]),
            ],
        )
        import asyncio

        asyncio.run(agent.ainvoke({"messages": [AIMessage(content="开始")]}))
    finally:
        reset_event_sink(token)

    calls = [e for e in collector.events if e.type is AgentEventType.FUNCTION_CALL]
    assert [e.state for e in calls] == ["start", "end"]
    assert impl.calls == 2
