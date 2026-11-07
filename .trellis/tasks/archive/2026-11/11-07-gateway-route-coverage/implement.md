# 实施计划：路由缺口收口

顺序固定：G2 → G1 → G3 → G4 → G5。每步先红后绿，每步跑一次相关测试。

## 1. G2 单一来源

- [x] 新建 `backend/agent/app/agent/routing.py`：`RouteTarget`、`ALLOWED_TARGETS`、`DEFAULT_TARGET`、`RouteSource`、`fallback_target()`
- [x] `graph.py` 删除本地 `_ALLOWED_TARGETS`，节点用 `_DOMAIN_NODES` 表注册，导入期断言 `set(_DOMAIN_NODES) == set(ALLOWED_TARGETS)`
- [x] `gateway.py` 删除本地 `_ALLOWED_TARGETS`，校验改用 `ALLOWED_TARGETS`
- [x] 测试：`tests/agent/test_route_single_source.py` 断言唯一来源与节点覆盖
- [x] 改 `tests/agent/test_gateway_routing_result.py` 的 import 与断言

验证：`pytest tests/agent/test_route_single_source.py tests/agent/test_gateway_routing_result.py tests/agent/test_graph_post_routing.py -q`

## 2. G1 降级链

- [x] 红测：`tests/agent/test_route_fallback.py` —— 6 种坏载荷 → `route_source == "fallback"`，节点不抛
- [x] 红测：重试 2 次后兜底（用计数假 agent）
- [x] 红测：降级默认 `search_agent`；关键词命中 discover / recommend
- [x] 绿：`gateway_router` 包 `_route_via_llm`，失败两次走 `fallback_target`
- [x] 绿：`_resolve_routing_result` 保持抛错语义不变

验证：`pytest tests/agent/test_route_fallback.py tests/agent/test_gateway_routing_result.py -q`

## 3. G3 取消粘 recommend

- [x] 红测：6 条取消语句 + 存在 pending → `recommend_agent`
- [x] 红测：长句含「不要」→ 不粘（长度上限 12 字）
- [x] 绿：`_CANCEL_MARKERS` + `_is_cancel_request`，接入 `_resolve_forced_pending_route`
- [x] 绿：`write_confirmed` 在取消回合仍为 False（安全不变量）

验证：`pytest tests/agent/test_write_intent_routing.py tests/agent/test_subject_resolution.py tests/agent/test_write_guard.py -q`

## 4. G4 路由可观测

- [x] `AgentState` 增 `route_source`
- [x] `shared/observability._ALLOWED_FIELDS` 增 `routeSource`、`routeLatencyMs`、`retryCount`
- [x] `gateway_router` 发 `agent.route.completed`
- [x] `streaming.py` 的 `agent.request.completed` 增 `routeSource`
- [x] 测试：四种来源各一条断言（`test_route_completed_covers_all_four_sources`）

验证：`pytest tests/agent/test_route_fallback.py -q`

## 5. G5 历史窗口

- [x] 红测：60 条历史 → prompt 有上限，含截断标记，最后一条用户消息在
- [x] 绿：`_recent_history_text`

验证：`pytest tests/agent/ -q`

## 收尾

- [x] `pytest tests/ -q` → 1021 passed
- [x] `ruff check app/ tests/` → 全绿
- [x] 变异验证三条：删取消支路 / 关掉关键词表 / 放开历史上限，各自都有测试转红
- [x] 更新 `.trellis/spec/backend/agent-guidelines.md` 的「Gateway 路由结果解析」一节
- [ ] 提交

## 审查修补（trellis-check 对 26ab120a）

- [x] 取消词表加否定守卫：「不取消」「别取消」不再判成取消（`_negated_before`）
- [x] 字符预算真正生效：单条超长截断而不丢弃，补两条能杀死 `_HISTORY_MAX_CHARS` 变异的用例
- [x] `gateway.py` 最后一处 target 字面量改用 `RouteTarget.RECOMMEND.value`
- [x] `agent.route.retry` 只在还有下一次尝试时发，避免失败计数翻倍
- [x] `test_non_confirmation_not_forced_for_set_collection_type` 改名
- [x] `_extract_route_source` 直接单测

再变异验证两条：把 `_HISTORY_MAX_CHARS` 放开 / 去掉否定守卫，各自都有测试转红。

## 未做（PRD 里保留）

- 「6 种坏载荷不产生 `status=error` 帧」只在节点层断言（节点不抛 = 不产生 error 帧），
  没有跑完整 SSE 集成。要补时走 `tests/agent/test_streaming.py` 的假 workflow 路线。
- 「取消后 Redis 无残留」依赖 `cancel_*` 工具既有行为，已有
  `tests/agent/test_graph_post_routing.py:193` 与 `tests/agent/test_collection_progress.py:280` 覆盖；
  本轮只保证路由能到达这些工具。
