"""G2：合法 target 只保留一份定义，节点注册与条件边都从它派生。

以前 ``graph.py`` 与 ``gateway.py`` 各有一份 ``_ALLOWED_TARGETS``，加第四个节点时
漏改一处就会在请求期抛错（见 PRD G2）。
"""

from __future__ import annotations

from app.agent.graph import _DOMAIN_NODES
from app.agent.routing import (
    ALLOWED_TARGETS,
    DEFAULT_TARGET,
    RouteTarget,
    fallback_target,
)


def test_targets_come_from_one_enum() -> None:
    assert ALLOWED_TARGETS == ("search_agent", "discover_agent", "recommend_agent")
    assert ALLOWED_TARGETS == tuple(target.value for target in RouteTarget)


def test_every_allowed_target_has_a_domain_node() -> None:
    assert set(_DOMAIN_NODES) == set(ALLOWED_TARGETS)


def test_default_target_is_the_read_only_domain() -> None:
    assert DEFAULT_TARGET == RouteTarget.SEARCH.value


def test_fallback_never_leaves_the_allow_list() -> None:
    for question in ("", "随便", "下周五有哪些新番", "推荐几部类似攻壳的", "搜索科幻动画"):
        assert fallback_target(question) in ALLOWED_TARGETS


def test_fallback_uses_keyword_table_then_default() -> None:
    assert fallback_target("下周五有哪些新番") == RouteTarget.DISCOVER.value
    assert fallback_target("推荐几部类似攻壳的") == RouteTarget.RECOMMEND.value
    assert fallback_target("宫崎骏的作品") == RouteTarget.SEARCH.value
