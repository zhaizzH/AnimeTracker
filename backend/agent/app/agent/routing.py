"""路由的单一事实来源：合法目标、降级兜底。

`graph.py` 的节点注册与条件边、`gateway.py` 的载荷校验都从这里派生，
避免两份 `_ALLOWED_TARGETS` 拷贝（PRD G2）。路由失败一律落到
`fallback_target()`，不让一次坏 JSON 打掉整轮对话（PRD G1）。

本模块只放常量与纯函数：不 import gateway、不碰 state、不调 LLM。
"""

from __future__ import annotations

from enum import StrEnum
from typing import Literal

# 本轮路由是怎么定下来的。进日志，用来区分「确定性命中」与「模型判的」。
RouteSource = Literal["pending", "write_intent", "llm", "fallback"]


class RouteTarget(StrEnum):
    """域节点 id。必须与 `graph.add_node` 的节点名逐字相同。"""

    SEARCH = "search_agent"
    DISCOVER = "discover_agent"
    RECOMMEND = "recommend_agent"


ALLOWED_TARGETS: tuple[str, ...] = tuple(target.value for target in RouteTarget)

# 降级默认落点：三个域里唯一不注册写工具、不写 Redis 的节点。
# 路由错的代价是答得差，不能是写错数据（写路径另有 write_confirmed + write_guard）。
DEFAULT_TARGET: str = RouteTarget.SEARCH.value

# 只在 LLM 路由失败后使用。命中不了任何规则就回 DEFAULT_TARGET，宁可粗也不错。
_FALLBACK_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        RouteTarget.DISCOVER.value,
        ("日程", "新番", "本季", "这季", "季度", "播出", "番表", "下周", "本周"),
    ),
    (RouteTarget.RECOMMEND.value, ("推荐", "类似", "值得看", "好不好看")),
)


def fallback_target(question: str) -> str:
    """按关键词给一个保守的域；认不出来就回默认。返回值恒在 ALLOWED_TARGETS 内。"""
    text = question or ""
    for target, keywords in _FALLBACK_RULES:
        if any(keyword in text for keyword in keywords):
            return target
    return DEFAULT_TARGET
