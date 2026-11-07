# 设计：路由缺口收口

## 边界

| 模块 | 拥有 | 不拥有 |
|---|---|---|
| `app/agent/routing.py`（新） | `RouteTarget` 枚举、`ALLOWED_TARGETS`、`DEFAULT_TARGET`、`fallback_target()`、`RouteSource` | 任何 LLM 调用、任何 state 写 |
| `app/agent/client/gateway.py` | 用户原句判定（确认/取消/写入意图）、gateway prompt、LLM 路由调用与降级 | target 字面量、图拓扑 |
| `app/agent/graph.py` | 节点注册、条件边 map、启动期一致性断言 | 路由判定 |

`routing.py` 只依赖 `StrEnum` 与常量，不 import gateway，避免环。

## 契约

```python
# routing.py
class RouteTarget(StrEnum):
    SEARCH = "search_agent"
    DISCOVER = "discover_agent"
    RECOMMEND = "recommend_agent"

ALLOWED_TARGETS: tuple[str, ...]   # 由枚举派生，唯一一份
DEFAULT_TARGET = RouteTarget.SEARCH.value
RouteSource = Literal["pending", "write_intent", "llm", "fallback"]
def fallback_target(question: str) -> str
```

```python
# gateway.py
def resolve_forced_route(state) -> tuple[str, RouteSource] | None
def _resolve_forced_pending_route(state) -> dict | None   # 兼容包装，现有测试不动
```

`gateway_router(state)` 返回三个键：`routing`、`write_confirmed`、`route_source`。

## 降级链（G1）

```
LLM 第 1 次 → 失败 → LLM 第 2 次 → 失败 → fallback_target(question) → search_agent
```

- 「失败」= `_resolve_routing_result` 抛 `ValueError`，或 `agent_invoke` 抛任何异常。
- `_resolve_routing_result` 本身**仍然抛错**，语义不变（解析器不猜）。捕获在节点内。
- 兜底后 `route_source="fallback"`，且只可能是 `search_agent`（默认）或关键词命中项。
- 默认选 `search_agent`：三个域里唯一不注册写工具、不写 Redis 的节点。
- 重试次数固定 2（1 次重试）。不引入指数退避——路由调用超时已被 `agent_invoke` 日志覆盖。
- **降级不覆盖构造期失败**：`llm_factory.create()` / `create_agent()` / prompt 读取在重试循环之外。
  这三者失败时域节点会用同一个工厂，重试没有意义；能级的是「路由这次没给对答案」。

关键词表（只管两个有强特征的域，其余落默认）：

| 命中 | target |
|---|---|
| 日程 / 新番 / 本季 / 这季 / 季度 / 播出 / 番表 / 下周 / 本周 | `discover_agent` |
| 推荐 / 类似 / 值得看 / 好不好看 | `recommend_agent` |
| 其余 | `search_agent` |

理由：错路由的代价是答得差，不是写错数据。写路径另有 `write_confirmed` + `write_guard` 双门禁。

## pending 粘性（G3）

取消词表（短句 + 命中即粘）：`取消`、`算了`、`不要了`、`不用了`、`不弄了`、`放弃`、`停下`、`别弄`。
判定加长度上限 12 字符：长句里的「不要」是修饰，不是取消。

```
pending 存在
├── SUBJECT_RESOLUTION           → recommend（无条件，既有）
├── 写入类 + 明确确认            → recommend（既有）
├── 写入类 + 取消表态            → recommend（新增）
└── 写入类 + 其它                → LLM 路由（放行，既有）
```

取消支路不改 `write_confirmed`：取消回合的 `write_confirmed` 仍为 False，
所以即便模型误调 `execute_*`，`write_guard` 也会拒绝。安全不变量不依赖路由。

## 可观测（G4）

- `AgentState.route_source` 新字段，`gateway_router` 写。
- 新增事件 `agent.route.completed`：`routeSource`、`routeTarget`、`routeLatencyMs`、`retryCount`。
- `shared/observability._ALLOWED_FIELDS` 增 `routeSource`、`routeLatencyMs`、`retryCount`，
  否则字段被白名单静默丢弃。
- `agent.request.completed` 增 `routeSource`，从 `latest_state` 取。

## 历史窗口（G5）

gateway prompt 只取最近 12 条消息，且总字符 ≤ 2000。从最新往回取，超限即停。
被截断时首行加 `（更早的对话已省略）`。域节点不收窄。

## 权衡

| 选择 | 代价 | 为什么接受 |
|---|---|---|
| 降级默认 `search_agent` | 该答日程的会话答得差 | 只影响失败路径，不影响写安全 |
| 取消词表硬编码 | 措辞变化会漏 | 与确认词表同一策略；漏了退回 LLM 路由，不是故障 |
| 窗口 2000 字 | 早期上下文丢失 | 路由只需要近期意图；全量拼接是线性成本 |

## 回滚

无开关、无表结构、无 wire 契约变化。`git revert` 单个提交即回滚。
`routing.py` 新增文件，删除即恢复。
