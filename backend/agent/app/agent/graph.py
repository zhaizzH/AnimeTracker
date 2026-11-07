from typing import Any

from langgraph.graph import END, START, StateGraph

from app.agent.admin.agent_node import build_admin_agent
from app.agent.client.discover import build_discover_agent
from app.agent.client.recommend import build_recommend_agent
from app.agent.client.gateway import build_gateway_router
from app.agent.client.search import build_search_agent
from app.agent.dependencies import AgentDependencies
from app.agent.navigation_emitter import build_navigation_emitter
from app.agent.routing import ALLOWED_TARGETS, RouteTarget
from app.agent.state import AgentState

# 域节点注册表：target 是唯一来源，这里只声明「哪个 target 由哪个工厂建」。
_DOMAIN_NODES = {
    RouteTarget.SEARCH.value: build_search_agent,
    RouteTarget.DISCOVER.value: build_discover_agent,
    RouteTarget.RECOMMEND.value: build_recommend_agent,
}

# 导入期失败，而不是第一个请求期失败：漏注册一个域节点 = 启动就炸。
if set(_DOMAIN_NODES) != set(ALLOWED_TARGETS):
    raise RuntimeError(
        f"_DOMAIN_NODES 与 ALLOWED_TARGETS 不一致："
        f"缺 {sorted(set(ALLOWED_TARGETS) - set(_DOMAIN_NODES))}，"
        f"多 {sorted(set(_DOMAIN_NODES) - set(ALLOWED_TARGETS))}"
    )


def _route_from_entry(state: AgentState) -> str:
    user = state.get("user")
    if user is not None and getattr(user, "role", None) == "ADMIN":
        return "admin_agent"
    return "gateway_router"


def _route_from_gateway(state: AgentState) -> str:
    routing = state.get("routing") or {}
    target = routing.get("route_target")
    if target not in ALLOWED_TARGETS:
        raise ValueError(f"gateway_router 必须提供有效的 route_target，实际为 {target!r}")
    return target


def _route_after_domain(state: AgentState) -> str:
    return "navigation_emitter" if state.get("navigation_intent") else END

def build_graph(dependencies: AgentDependencies) -> Any:
    graph = StateGraph(AgentState)
    graph.add_node("gateway_router", build_gateway_router(dependencies))
    for target, build in _DOMAIN_NODES.items():
        graph.add_node(target, build(dependencies))
    graph.add_node("admin_agent", build_admin_agent(dependencies))
    graph.add_node("navigation_emitter", build_navigation_emitter(dependencies))

    graph.add_conditional_edges(
        START,
        _route_from_entry,
        {"gateway_router": "gateway_router", "admin_agent": "admin_agent"},
    )
    graph.add_conditional_edges(
        "gateway_router",
        _route_from_gateway,
        {target: target for target in ALLOWED_TARGETS},
    )
    for node in ALLOWED_TARGETS:
        graph.add_conditional_edges(
            node, _route_after_domain, {"navigation_emitter": "navigation_emitter", END: END}
        )
    graph.add_edge("navigation_emitter", END)
    graph.add_edge("admin_agent", END)
    return graph.compile()
