
from __future__ import annotations

from enum import StrEnum
from typing import Literal

RouteSource = Literal["pending", "write_intent", "llm", "fallback"]

class RouteTarget(StrEnum):

    SEARCH = "search_agent"
    DISCOVER = "discover_agent"
    RECOMMEND = "recommend_agent"

ALLOWED_TARGETS: tuple[str, ...] = tuple(target.value for target in RouteTarget)

DEFAULT_TARGET: str = RouteTarget.SEARCH.value

_FALLBACK_RULES: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        RouteTarget.DISCOVER.value,
        ("日程", "新番", "本季", "这季", "季度", "播出", "番表", "下周", "本周"),
    ),
    (RouteTarget.RECOMMEND.value, ("推荐", "类似", "值得看", "好不好看")),
)

def fallback_target(question: str) -> str:
    text = question or ""
    for target, keywords in _FALLBACK_RULES:
        if any(keyword in text for keyword in keywords):
            return target
    return DEFAULT_TARGET
