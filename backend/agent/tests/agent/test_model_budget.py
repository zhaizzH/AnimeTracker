"""AC9：模型调用预算命中后的用户可见降级回答（design D2 / D5）。

内建 ``ModelCallLimitMiddleware(exit_behavior="end")`` 注入的 AIMessage 不经过
model 流式节点，只靠增量收集会得到空的 ``streamed_text``——用户看到的是空白。
本测试因此必须走真实 ``astream``，不能只测 ``ainvoke``。
"""

from __future__ import annotations

import json
import logging

import pytest
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_core.tools import tool

from app.agent.budget_middleware import MODEL_LIMIT_FINAL_TEXT
from app.agent.middleware import _REGISTERED, tool_call_status
from app.agent.ports import AgentChatModelSlot, AgentRuntimeBudget
from app.agent.run import run_domain_agent
from app.chat.event_sink import reset_event_sink, set_event_sink
from app.chat.events import AgentEvent, AgentEventType

TOOL_NAME = "model_budget_probe"


class _AlwaysToolCallingModel(BaseChatModel):
    """每轮都要求调工具，制造「工具-模型」自激循环。"""

    model_calls: int = 0

    @property
    def _llm_type(self) -> str:
        return "fake-loop"

    def bind_tools(self, tools, **kwargs):  # noqa: ANN001, ANN201 - 测试替身
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:  # noqa: ANN001, ANN201
        self.model_calls += 1
        reply = AIMessage(
            content="",
            tool_calls=[{"name": TOOL_NAME, "args": {"q": "x"}, "id": f"c{self.model_calls}"}],
        )
        return ChatResult(generations=[ChatGeneration(message=reply)])


class _PlainAnswerModel(BaseChatModel):
    """一次就给出正常回答——反向基线：降级文本不得被通用末条回退重复发射。"""

    model_calls: int = 0

    @property
    def _llm_type(self) -> str:
        return "fake-plain"

    def bind_tools(self, tools, **kwargs):  # noqa: ANN001, ANN201 - 测试替身
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:  # noqa: ANN001, ANN201
        self.model_calls += 1
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content="正常回答"))])


class _Collector:
    def __init__(self) -> None:
        self.events: list[AgentEvent] = []

    def emit(self, event: AgentEvent) -> None:
        self.events.append(event)

    @property
    def answer_text(self) -> str:
        return "".join(e.text or "" for e in self.events if e.type is AgentEventType.ANSWER)


@pytest.fixture
def looper():
    @tool_call_status(display_name="模型预算探针")
    @tool(TOOL_NAME)
    def _probe(q: str) -> str:
        """模型预算探针：立即返回。"""
        return json.dumps({"ok": True, "q": q})

    yield _probe
    _REGISTERED.pop(TOOL_NAME, None)


class _Factory:
    provider = "fake"

    def __init__(self, model: BaseChatModel) -> None:
        self._model = model

    def create(self, slot, *, temperature=None):  # noqa: ANN001, ANN201 - 测试替身
        return self._model


class _PromptRepository:
    def get(self, key, path):  # noqa: ANN001, ANN201 - 测试替身
        return "你是测试助手"


def _run(model: BaseChatModel, probe, budget: AgentRuntimeBudget, caplog):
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
                llm_factory=_Factory(model),
                prompt_repository=_PromptRepository(),
                runtime_budget=budget,
            )
    finally:
        reset_event_sink(token)
    return result, collector


def _logs(caplog: pytest.LogCaptureFixture) -> list[dict]:
    return [json.loads(r.getMessage()) for r in caplog.records if r.getMessage().startswith("{")]


def test_model_limit_stops_loop_and_emits_chinese_fallback(looper, caplog) -> None:
    model = _AlwaysToolCallingModel()
    result, collector = _run(
        model,
        looper,
        AgentRuntimeBudget(tool_call_limit=12, model_call_limit=3, recursion_limit=60),
        caplog,
    )

    assert model.model_calls == 3, "实际模型调用次数不得超过预算"
    assert result["result"] == MODEL_LIMIT_FINAL_TEXT
    assert collector.answer_text == MODEL_LIMIT_FINAL_TEXT, "降级文案必须进入回答流"

    limits = [e for e in _logs(caplog) if e.get("event") == "agent.model.limit"]
    assert len(limits) == 1
    assert limits[0]["modelLimitHit"] == 1


def test_default_budget_combination_ends_by_model_limit(looper, caplog) -> None:
    """默认 12/8/60 组合必须由语义预算收尾，而不是 GraphRecursionError。"""
    model = _AlwaysToolCallingModel()
    result, collector = _run(
        model,
        looper,
        AgentRuntimeBudget(tool_call_limit=12, model_call_limit=8, recursion_limit=60),
        caplog,
    )

    assert model.model_calls == 8
    assert collector.answer_text == MODEL_LIMIT_FINAL_TEXT
    limits = [e for e in _logs(caplog) if e.get("event") == "agent.model.limit"]
    assert len(limits) == 1


def test_normal_answer_is_not_duplicated(looper, caplog) -> None:
    """反向基线：没有预算标记时不得追加任何末条 AI 回退。"""
    model = _PlainAnswerModel()
    result, collector = _run(
        model, looper, AgentRuntimeBudget(tool_call_limit=12, model_call_limit=8, recursion_limit=60), caplog
    )

    assert result["result"] == "正常回答"
    assert collector.answer_text == "正常回答"
    assert not [e for e in _logs(caplog) if e.get("event") == "agent.model.limit"]
