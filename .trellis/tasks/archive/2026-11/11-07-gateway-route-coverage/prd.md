# Gateway 路由缺口收口

来源：LangGraph 设计梳理（[am 页面](file:///C:/Users/zzz/.answer-me-with-html/pages/agent-langgraph-design-20261107-214455.html)）面板 C「路由先短后长」。

## Problem Statement

`gateway_router` 是唯一决定本轮进哪个域节点的位置，但它只覆盖了「路由成功」这一条路。

### G1 路由失败直接打掉整轮（P1）

`app/agent/client/gateway.py:132` 抛 `ValueError`，沿节点冒到 `app/chat/streaming.py:114` 变成 error 帧，
`app/chat/service.py:176` 统一文案「处理请求时出错，请重试」。**这一轮没有回答。**

触发面（`_resolve_routing_result` 六条路径，`tests/agent/test_gateway_routing_result.py` 已逐条钉住）：
非 mapping、`messages` 空、content 空、JSON 非法、JSON 非对象、`route_target` 缺失或越界。
模型偶发返回带前缀的 JSON 或数组，就会命中最后两条。

### G2 合法 target 有两份拷贝（P2）

`app/agent/graph.py:14` 与 `app/agent/client/gateway.py:15` 各定义一份 `_ALLOWED_TARGETS`，
`tests/agent/test_gateway_routing_result.py:111` 再断言一次字面量。

加第四个节点时只改一处：网关放行了 graph 没有边的 target → 走到 `graph.py:29` 抛错 → 回到 G1。
这是机械故障，不是判断问题。

### G3 pending 只在「明确确认」时粘 recommend（P1）

`gateway.py:83` 的 `_resolve_forced_pending_route` 分两支：

| pending 类型 | 粘 recommend 的条件 |
|---|---|
| `SUBJECT_RESOLUTION` | 无条件 |
| `ADD_TO_WISHLIST` / `SET_COLLECTION_TYPE` / `COLLECTION_PROGRESS_UPDATE` | 必须命中确认词表 |

空档在于**取消**。用户说「取消」「算了」「不要了」时：

1. `_is_explicit_confirmation` 返回 False，不粘 recommend；
2. `_is_explicit_recommendation_request` 也不命中，落到 LLM 路由；
3. LLM 可能选 `search_agent`，而 `app/agent/client/search.py` 不注册任何 action 工具，
   `run.py` 的 `include_pending_action=False` 也不注入 pending 上下文；
4. 结果：pending 留在 Redis 到 600 秒 TTL 过期，下一轮又被注入，用户看到「过期的待确认动作」。

`tests/agent/test_write_intent_routing.py:58` 现在把这个行为当作正确断言（"换个番吧" → None）。

### G4 路由来源不可观测（P2）

`streaming.py::_extract_route_target` 只记 `routeTarget`。日志分不清三种事实：
确定性短路的命中、LLM 判出来的、降级兜底的。也看不到 gateway 那次 LLM 调用的耗时占比。

### G5 gateway prompt 拼全量历史（P2）

`gateway.py:103` 把每次会话的全部历史原文拼进 prompt。每轮一次额外 LLM 调用，token 随会话线性涨。
长会话里 gateway 成了比域节点更贵的调用。

## Solution

按此顺序做，G2 必须先完成——G1 的降级表要用同一份 target 定义。

1. **G2 单一来源**：`RouteTarget` 枚举（`search_agent` / `discover_agent` / `recommend_agent`）
   放一个模块。`graph.py` 的条件边 map 与 `gateway.py` 的校验都从它派生。
2. **G1 降级链**：`gateway_router` 内捕获路由失败，按「重试 1 次 → 确定性关键词兜底 → 默认节点」降级。
   默认节点选 `search_agent`：它是三个域里唯一纯读的，路由错了也不会写数据。
   连兜底都失败才向上抛。降级只影响本轮，不写 `write_confirmed`。
3. **G3 取消表态也粘 recommend**：否定/取消词表命中也强制 `recommend_agent`，
   让 `cancel_*` 工具把 pending 清掉。无关新查询仍允许离开（保留现有放行）。
4. **G4 路由可观测**：state 增 `route_source`（`pending` / `write_intent` / `llm` / `fallback`），
   新日志事件 `agent.route.completed` 带 `routeSource`、`routeLatencyMs`、`retryCount`。
5. **G5 历史窗口**：gateway prompt 只取最近 N 轮或字符预算，截断处显式标注
   （不能静默丢，模型会重复问）。域节点不收窄——那里需要完整上下文。

## 非目标

- 不做一次 run 内串两个域节点。
- 不改 `write_confirmed` 的判定表，也不改 `write_guard` 的校验顺序。
- 不改 SSE 帧契约（`is_end` 语义、`meta` 结构）。
- 不做能力/闲聊专用节点（见 G6）。

## 验收

- [x] 合法 target 只有一处定义（`app/agent/routing.py::ALLOWED_TARGETS`，由 `RouteTarget` 枚举派生）
- [x] 新增 target 时只改单一来源，`graph.py` 启动期断言 + 条件边 map 同步生效（`test_route_single_source.py`）
- [x] `_resolve_routing_result` 的 6 种坏载荷全部走到降级，节点返回 dict 且 `route_source="fallback"`
- [ ] 上述 6 种坏载荷在任何一种都不产生 `status=error` 帧；整轮有回答 —— **节点层已证（不抛即无 error 帧），端到端未做**
- [x] 降级默认节点是 `search_agent` —— 该节点结构上不注册任何写工具；「business 只收 GET」未单独断言
- [x] 「取消 / 算了 / 不要了 / 不用了 / 放弃 / 停下」在存在 pending 时粘 `recommend_agent`
- [x] 否定形式（「不取消」「别取消」）不算取消表态
- [ ] 取消支路执行后 pending 被清空（Redis 无残留）—— **依赖 `cancel_*` 工具既有行为，路由侧只保证可达**
- [x] 无关查询仍放行给 LLM 路由（`test_unrelated_query_is_not_forced_for_set_collection_type`）
- [x] `agent.route.completed` 日志覆盖四种 `route_source`，各一条断言
- [x] 60 轮历史下 gateway prompt 长度有上限（12 条 + 2000 字双约束），最后一条用户消息仍保留
- [x] 单条超长消息截断而非丢弃

## 待定

1. 默认兜底节点选 `search_agent`（只读、最常用）还是 `recommend_agent`（工具最全）？
   当前 PRD 按 `search_agent` 写。
2. 取消语句粘 recommend 后，是否需要用户再说一次确认才真正清 pending？
   当前按「取消即清」写，与 `cancel` 工具的既有语义一致。
3. G5 的窗口按轮数（6 轮）还是字符数（2000 字）？当前倾向字符数，可预测成本。

## 延后（G6，不在本单）

能力自述 / 超范围问题没有专用节点。`agent-guidelines.md` 已记录该现状。
需要产品先定答复口径，否则「你有 RAG 吗」这类问题仍靠提示词兜。
