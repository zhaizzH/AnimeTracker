"""AC1 / AC2：ChatService 装配历史窗口，但存储保持全量（design D1）。

接缝是公开的 ``ChatService.stream_chat``：用真实 ``RedisChatStore``（底层换
``FakeAsyncRedis``），捕获真实 graph 收到的初始 state。捕获 graph 只是 I/O 边界
观察器，不实现路由或预算逻辑。
"""

from __future__ import annotations

import json
import logging
from typing import Any

import fakeredis
import pytest
import redis

from app.adapters.redis.chat_store import RedisChatStore
from app.chat.service import ChatService
from app.config import Settings

SESSION_ID = "sess-history"
USER_ID = 7
TURNS = 200
CURRENT = "当前这一问：有没有评分高一点的科幻番"


class _CapturingWorkflow:
    """记录 graph 收到的初始 state，然后发一条 values 事件收尾。"""

    def __init__(self) -> None:
        self.states: list[dict[str, Any]] = []

    async def astream(self, state, stream_mode, config=None):  # noqa: ANN001, ANN201 - 测试替身
        self.states.append(state)
        yield "values", {"result": "好的"}


@pytest.fixture
async def store_and_redis(monkeypatch: pytest.MonkeyPatch):
    fake = fakeredis.FakeAsyncRedis(decode_responses=True)
    monkeypatch.setattr(redis.asyncio, "from_url", lambda *a, **k: fake)
    store = RedisChatStore("redis://fake")
    await store.create_session(USER_ID, SESSION_ID)
    yield store, fake
    await fake.flushall()


async def _seed(store: RedisChatStore, *, content_len: int) -> None:
    for i in range(TURNS):
        await store.save_message(SESSION_ID, "user", f"u{i}-" + "x" * content_len)
        await store.save_message(SESSION_ID, "assistant", f"a{i}-" + "y" * content_len)


async def _run_once(store: RedisChatStore, settings: Settings) -> dict[str, Any]:
    workflow = _CapturingWorkflow()
    service = ChatService(store=store, graph=workflow, settings=settings)
    async for _event in service.stream_chat(
        session_id=SESSION_ID, content=CURRENT, user_id=USER_ID, role="USER"
    ):
        pass
    assert len(workflow.states) == 1, "graph 必须只被启动一次"
    return workflow.states[0]


def _settings(**overrides: int) -> Settings:
    return Settings(_env_file=None, **overrides)


async def test_model_view_is_capped_by_message_count(store_and_redis) -> None:
    store, _fake = store_and_redis
    await _seed(store, content_len=5)

    state = await _run_once(
        store, _settings(agent_history_max_messages=10, agent_history_max_chars=12000)
    )
    view = state["history_messages"]

    assert len(view) <= 10
    assert view[-1].content == CURRENT
    assert view[0].type == "human"


async def test_model_view_is_capped_by_characters(store_and_redis) -> None:
    store, _fake = store_and_redis
    await _seed(store, content_len=400)

    state = await _run_once(
        store, _settings(agent_history_max_messages=40, agent_history_max_chars=5000)
    )
    view = state["history_messages"]

    assert sum(len(m.content) for m in view) <= 5000
    # 字符预算才是这里的约束：40 条 × 400 字远超 5000
    assert len(view) < 20
    assert view[-1].content == CURRENT


async def test_storage_keeps_full_history(store_and_redis) -> None:
    """AC2：裁剪只作用于模型视图，Redis 里的历史一条不少。"""
    store, fake = store_and_redis
    await _seed(store, content_len=400)

    await _run_once(
        store, _settings(agent_history_max_messages=10, agent_history_max_chars=5000)
    )

    stored = await store.get_messages(SESSION_ID)
    # 400 条旧消息 + 本次 user + 本次 assistant 回答（落库由 run 管理器完成）
    assert len(stored) == TURNS * 2 + 2
    assert stored[-2].role == "user"
    assert stored[-2].content == CURRENT
    assert await fake.llen(f"agent:messages:{SESSION_ID}") == TURNS * 2 + 2


async def test_trim_is_observed(store_and_redis, caplog: pytest.LogCaptureFixture) -> None:
    store, _fake = store_and_redis
    await _seed(store, content_len=5)

    with caplog.at_level(logging.INFO, logger="app.shared.observability"):
        await _run_once(
            store, _settings(agent_history_max_messages=10, agent_history_max_chars=12000)
        )

    events = [json.loads(r.getMessage()) for r in caplog.records if r.getMessage().startswith("{")]
    trimmed = [e for e in events if e.get("event") == "agent.history.trimmed"]
    assert len(trimmed) == 1, "裁剪必须留下可观测信号"
    # 401 条输入 → 10 条窗口的首条恰为 assistant，对偶清理再丢 1 条 → 保留 9
    assert trimmed[0]["historyDropped"] == 392
    assert trimmed[0]["historyBudget"] == 10


async def test_no_trim_event_when_history_fits(store_and_redis, caplog: pytest.LogCaptureFixture) -> None:
    store, _fake = store_and_redis
    await store.save_message(SESSION_ID, "user", "第一问")

    with caplog.at_level(logging.INFO, logger="app.shared.observability"):
        state = await _run_once(store, _settings())

    assert len(state["history_messages"]) == 2
    events = [json.loads(r.getMessage()) for r in caplog.records if r.getMessage().startswith("{")]
    assert not [e for e in events if e.get("event") == "agent.history.trimmed"]
