"""AC4：单轮工具调用预算（design D2 / D5）。

模型一次发出超过预算的并行工具调用：超出部分必须被替换成说明性 ToolMessage，
本轮仍能正常作答；被拦的调用不得产生伪造的 function_call 状态帧。
"""

from __future__ import annotations

import json
import logging

import pytest
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.tools import tool

from app.agent.middleware import _REGISTERED, tool_call_status
from app.agent.ports import AgentChatModelSlot, AgentRuntimeBudget
from app.agent.run import run_domain_agent
from app.chat.event_sink import reset_event_sink, set_event_sink
from app.chat.events import AgentEvent, AgentEventType

TOOL_NAME = "budget_probe_read"


class _ParallelToolModel(BaseChatModel):
    """第一轮发出 N 个并行工具调用，看到工具结果后收尾。"""

    tool_calls_per_turn: int = 5

    @property
    def _llm_type(self) -> str:
        return "fake-parallel-tools"

    def bind_tools(self, tools, **kwargs):  # noqa: ANN001, ANN201 - 测试替身
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:  # noqa: ANN001, ANN201
        if any(isinstance(m, ToolMessage) for m in messages):
            reply = AIMessage(content="根据已有结果回答")
        else:
            reply = AIMessage(
                content="",
                tool_calls=[
                    {"name": TOOL_NAME, "args": {"q": f"call-{i}"}, "id": f"call_{i}"}
                    for i in range(self.tool_calls_per_turn)
                ],
            )
        return ChatResult(generations=[ChatGeneration(message=reply)])


class _LlmFactory:
    provider = "fake"

    def create(self, slot, *, temperature=None):  # noqa: ANN001, ANN201 - 测试替身
        return _ParallelToolModel()


class _PromptRepository:
    def get(self, key, path):  # noqa: ANN001, ANN201 - 测试替身
        return "你是测试助手"


class _Collector:
    def __init__(self) -> None:
        self.events: list[AgentEvent] = []

    def emit(self, event: AgentEvent) -> None:
        self.events.append(event)


@pytest.fixture
def probe_tool():
    """唯一名工具，避免与其它测试的文件级注册表互相污染。"""
    executed: list[str] = []

    @tool_call_status(display_name="预算探针")
    @tool(TOOL_NAME)
    def _probe(q: str) -> str:
        """预算探针：只记录调用次数。"""
        executed.append(q)
        return json.dumps({"ok": True, "q": q}, ensure_ascii=False)

    yield _probe, executed
    _REGISTERED.pop(TOOL_NAME, None)


def _logs(caplog: pytest.LogCaptureFixture) -> list[dict]:
    return [json.loads(r.getMessage()) for r in caplog.records if r.getMessage().startswith("{")]


def test_parallel_tool_calls_are_capped_and_run_still_answers(probe_tool, caplog) -> None:
    probe, executed = probe_tool
    budget = AgentRuntimeBudget(tool_call_limit=2, model_call_limit=8, recursion_limit=60)
    collector = _Collector()
    token = set_event_sink(collector)
    try:
        with caplog.at_level(logging.INFO, logger="app.shared.observability"):
            result = run_domain_agent(
                {"history_messages": [], "navigation_intent": None},
                slot=AgentChatModelSlot.CLIENT_SEARCH,
                tools=[probe],
                prompt_key="client_search_agent_prompt",
                prompt_path="client/search_agent_prompt.md",
                llm_factory=_LlmFactory(),
                prompt_repository=_PromptRepository(),
                runtime_budget=budget,
            )
    finally:
        reset_event_sink(token)

    assert len(executed) == 2, "实际执行的工具数必须等于上限"
    assert result["result"] == "根据已有结果回答"

    limits = [e for e in _logs(caplog) if e.get("event") == "agent.tool.limit"]
    assert len(limits) == 1
    assert limits[0]["toolLimitHit"] == 3

    starts = [e for e in collector.events if e.type is AgentEventType.FUNCTION_CALL and e.state == "start"]
    ends = [e for e in collector.events if e.type is AgentEventType.FUNCTION_CALL and e.state == "end"]
    assert len(starts) == 2, "blocked 调用不得伪造 start 帧"
    assert len(ends) == 2


def test_limit_hit_emits_explanatory_tool_messages(probe_tool) -> None:
    """被拦调用必须拿到解释性 ToolMessage，模型才知道自己没执行到。"""
    probe, _executed = probe_tool
    seen: list[list] = []

    class _CapturingModel(_ParallelToolModel):
        def _generate(self, messages, stop=None, run_manager=None, **kwargs):  # noqa: ANN001, ANN201
            seen.append(list(messages))
            return super()._generate(messages, stop, run_manager, **kwargs)

    class _CapturingFactory:
        provider = "fake"

        def create(self, slot, *, temperature=None):  # noqa: ANN001, ANN201
            return _CapturingModel()

    run_domain_agent(
        {"history_messages": [], "navigation_intent": None},
        slot=AgentChatModelSlot.CLIENT_SEARCH,
        tools=[probe],
        prompt_key="client_search_agent_prompt",
        prompt_path="client/search_agent_prompt.md",
        llm_factory=_CapturingFactory(),
        prompt_repository=_PromptRepository(),
        runtime_budget=AgentRuntimeBudget(tool_call_limit=1, model_call_limit=8, recursion_limit=60),
    )

    second_turn = seen[1]
    tool_messages = [m for m in second_turn if isinstance(m, ToolMessage)]
    assert len(tool_messages) == 5, "5 个调用都应得到 ToolMessage（1 个真实 + 4 个说明）"
    assert tool_messages[-1].content != ""


def test_middleware_composition_pins_run_limit(probe_tool) -> None:
    """构造断言：run_limit 而非 thread_limit。

    位置与顺序不靠闭包函数名反射（改名即失效），而由行为测试钉住：
    ``test_tool_retry.py::test_retry_emits_single_function_call_pair`` 断言一次逻辑
    调用只发一组 start/end——那正是「状态中间件在重试包装外层」的可见后果。
    """
    from app.agent.budget_middleware import build_domain_middleware

    probe, _executed = probe_tool
    budget = AgentRuntimeBudget(tool_call_limit=2, model_call_limit=3, recursion_limit=60)
    chain = build_domain_middleware([probe], budget)

    assert len(chain) == 4
    # 两个限制器是链上唯一带 run_limit 的成员；位置由 run_limit 值唯一确定。
    limiters = [m for m in chain if getattr(m, "run_limit", None) is not None]
    assert len(limiters) == 2
    tool_limiter = next(m for m in chain if getattr(m, "run_limit", None) == 2)
    model_limiter = next(m for m in chain if getattr(m, "run_limit", None) == 3)
    assert tool_limiter.thread_limit is None
    assert tool_limiter.exit_behavior == "continue"
    assert model_limiter.thread_limit is None
    assert model_limiter.exit_behavior == "end"
