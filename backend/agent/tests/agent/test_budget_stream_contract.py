"""AC4 / AC9 的端到端形状：真实 build_graph + 真实 ChatService/ChatRunManager + 真实序列化。

只替换 scripted model 和内存 store。不用脚本事件直接喂 manager 代替预算路径——
那只会验证测试自己写的假生产者。
"""

from __future__ import annotations

import json

import pytest
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult

from app.agent.budget_middleware import MODEL_LIMIT_FINAL_TEXT
from app.agent.dependencies import AgentDependencies
from app.agent.graph import build_graph
from app.agent.ports import AgentChatModelSlot, AgentRuntimeBudget
from app.api.sse import serialize_agent_event
from app.chat.models import Message, Session
from app.chat.service import ChatService
from app.config import Settings

TOOL = "get_current_time"


class _ParallelThenAnswerModel(BaseChatModel):
    @property
    def _llm_type(self) -> str:
        return "parallel"

    def bind_tools(self, tools, **kwargs):  # noqa: ANN001, ANN201 - 测试替身
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:  # noqa: ANN001, ANN201
        if any(isinstance(m, ToolMessage) for m in messages):
            reply = AIMessage(content="已按预算完成")
        else:
            reply = AIMessage(
                content="",
                tool_calls=[
                    {"name": TOOL, "args": {}, "id": f"call_{i}"} for i in range(5)
                ],
            )
        return ChatResult(generations=[ChatGeneration(message=reply)])


class _LoopingModel(BaseChatModel):
    model_calls: int = 0

    @property
    def _llm_type(self) -> str:
        return "looping"

    def bind_tools(self, tools, **kwargs):  # noqa: ANN001, ANN201 - 测试替身
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:  # noqa: ANN001, ANN201
        self.model_calls += 1
        return ChatResult(
            generations=[
                ChatGeneration(
                    message=AIMessage(
                        content="",
                        tool_calls=[{"name": TOOL, "args": {}, "id": f"c{self.model_calls}"}],
                    )
                )
            ]
        )


class _Factory:
    provider = "fake"

    def __init__(self, model: BaseChatModel) -> None:
        self._model = model

    def create(self, slot, *, temperature=None):  # noqa: ANN001, ANN201 - 测试替身
        assert slot is AgentChatModelSlot.ADMIN_NODE
        return self._model


class _PromptRepository:
    def get(self, key, path):  # noqa: ANN001, ANN201 - 测试替身
        return "你是测试助手"


class _MemoryStore:
    """只实现 ChatStore 协议；不参与预算逻辑。"""

    def __init__(self) -> None:
        self.messages: dict[str, list[Message]] = {}
        self.titles: dict[str, str] = {}

    async def init_db(self) -> None:
        return None

    async def create_session(self, user_id: int, session_id: str, title: str = "新对话") -> None:
        self.messages.setdefault(session_id, [])
        self.titles[session_id] = title

    async def get_user_sessions(self, user_id: int) -> list[Session]:
        return []

    async def get_messages(self, session_id: str) -> list[Message]:
        return list(self.messages.get(session_id, []))

    async def save_message(
        self, session_id: str, role: str, content: str, tool_calls: str | None = None
    ) -> None:
        self.messages.setdefault(session_id, []).append(
            Message(session_id=session_id, role=role, content=content, tool_calls=tool_calls)
        )

    async def delete_session(self, session_id: str, user_id: int) -> None:
        self.messages.pop(session_id, None)

    async def update_session_title(self, session_id: str, title: str) -> None:
        self.titles[session_id] = title

    async def get_pending_action(self, session_id: str, user_id: int):
        return None

    async def save_pending_action(self, session_id: str, action, ttl_seconds: int = 600) -> None:
        return None

    async def delete_pending_action(self, session_id: str, user_id: int) -> None:
        return None


def _payload(frame: str) -> dict:
    assert frame.startswith("data: "), frame[:40]
    assert frame.endswith("\n\n")
    return json.loads(frame[len("data: "):-2])


def _dependencies(model: BaseChatModel, budget: AgentRuntimeBudget) -> AgentDependencies:
    return AgentDependencies(
        business=object(),  # type: ignore[arg-type] - 本路径只用 get_current_time
        retrieval=object(),
        llm_factory=_Factory(model),
        prompt_repository=_PromptRepository(),
        import_service=object(),
        runtime_budget=budget,
    )


async def _frames(model: BaseChatModel, budget: AgentRuntimeBudget, settings: Settings) -> list[dict]:
    store = _MemoryStore()
    graph = build_graph(_dependencies(model, budget))
    service = ChatService(store=store, graph=graph, settings=settings)
    return [
        _payload(serialize_agent_event(event))
        async for event in service.stream_chat(
            session_id="s-budget", content="现在几点", user_id=1, role="ADMIN"
        )
    ]


def _answers(frames: list[dict]) -> list[str]:
    return [
        frame["content"]["text"]
        for frame in frames
        if frame.get("type") == "answer" and frame.get("content", {}).get("text")
    ]


@pytest.mark.asyncio
async def test_tool_budget_run_answers_once_with_single_end() -> None:
    frames = await _frames(
        _ParallelThenAnswerModel(),
        AgentRuntimeBudget(tool_call_limit=2, model_call_limit=8, recursion_limit=60),
        Settings(_env_file=None),
    )

    ends = [i for i, f in enumerate(frames) if f.get("is_end")]
    assert len(ends) == 1, f"应恰好一个 is_end，实际 {len(ends)}"
    assert ends[0] == len(frames) - 1
    assert "已按预算完成" in "".join(_answers(frames))

    # 获准执行的调用只有 2 个，blocked 调用不得伪造 function_call 帧
    starts = [
        frame
        for frame in frames
        if frame.get("type") == "function_call" and frame.get("content", {}).get("state") == "start"
    ]
    assert len(starts) == 2


@pytest.mark.asyncio
async def test_model_budget_run_shows_fallback_and_single_end() -> None:
    """默认 12 / 8 / 60 组合走完整生产链路：外层图不得先抛 GraphRecursionError。"""
    model = _LoopingModel()
    frames = await _frames(
        model,
        AgentRuntimeBudget(tool_call_limit=12, model_call_limit=8, recursion_limit=60),
        Settings(_env_file=None),
    )

    ends = [i for i, f in enumerate(frames) if f.get("is_end")]
    assert len(ends) == 1
    assert ends[0] == len(frames) - 1

    answers = _answers(frames)
    assert sum(1 for a in answers if MODEL_LIMIT_FINAL_TEXT in a) == 1, (
        f"降级文案必须恰好出现一次，实际 answers={answers}"
    )
    assert model.model_calls == 8
