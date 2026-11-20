# 技术设计：Agent 端上下文预算与工具调用治理

## D1 历史预算落在「模型可见视图」，不落在存储

### 边界

三个不同的东西必须分开命名，混用是这类改动的第一号错误源：

| 名词 | 载体 | 本任务是否改动 |
|---|---|---|
| 会话历史 | Redis `agent:messages:{session_id}` | 不改。`LRANGE 0 -1` 保持完整 |
| 模型可见视图 | `AgentState.history_messages` → `messages` | 改。在这里裁剪 |
| 路由视图 | `gateway.py::_recent_history_text` 的 12 条 / 2000 字 | 不改。它在更下游，天然被上游预算约束 |

依据：`chat/service.py:120-137` 是唯一把 `Message` 转成 LangChain 消息的地方，`run.py:100` 只是透传。裁剪放在这层，路由节点与域节点自动一致。

不放在 `chat_store.py` 的原因：AC2 要求存储完整。存储裁剪会让前端滚动回看丢历史，且不可逆。

### 新模块

`backend/agent/app/chat/history_window.py`，纯函数，不碰 IO、不读环境：

```python
@dataclass(frozen=True)
class HistoryWindow:
    messages: list[Message]      # 保留下来的，时间正序
    dropped: int                 # 被丢弃的条数

def apply_history_window(
    messages: list[Message],
    *,
    max_messages: int,
    max_chars: int,
) -> HistoryWindow: ...
```

### 算法契约

字符数定义为 `sum(len(m.content) for m in kept)`，只计算历史 `Message.content` 的 Unicode 字符，不伪称 token 数，也不包含系统 Prompt、角色名或消息序列化开销。

1. 空输入 → 返回空窗口、`dropped=0`。非空输入的**末条必须是 `role == "user"`**，否则抛 `ValueError`；这是 ChatService 先保存当前 user 再读历史的内部不变量，不允许返回全 assistant 窗口。
2. 先保留末条当前 user。若其 `len(content) > max_chars`，抛 `ValueError`，不得截断、改写或静默丢弃当前请求。
3. 从最新向最旧尝试加入消息；只要再加入一条会使条数 `> max_messages` **或**字符数 `> max_chars`，立即停止。两条都是硬上限，不存在“最后一条可以超预算”的例外。
4. 对初步窗口从头丢弃，直到首条 `role == "user"`。因为末条当前 user 必在窗口内，该过程必然终止；只会进一步降低条数与字符数，不会破坏硬上限。
5. 保留对象与时间正序不变，不修改任何 `Message`。`dropped = len(messages) - len(kept)`，包含预算截断与头部对偶清理两部分。
6. `max_messages <= 0` 或 `max_chars <= 0` 时抛 `ValueError`。Settings 额外要求 `agent_history_max_chars >= 4096`，与 `ChatRequest.content` 的 `max_length=4096` 对接，保证所有经 HTTP 进入的当前 user 都能完整放入窗口。

历史在真实数据里不保证严格交替：中途失败会落 `*（生成已中断）*` 的 assistant 消息，可能出现连续 assistant。第 4 步保证非空窗口以 user 开始、以本轮 user 结束；窗口内部允许连续 assistant，不虚构缺失消息。

### 装配

`chat/service.py::_prepare` 在 `history_messages = ...` 之前插入：

```python
window = apply_history_window(
    history,
    max_messages=self.settings.agent_history_max_messages,
    max_chars=self.settings.agent_history_max_chars,
)
if window.dropped:
    log_event("agent.history.trimmed", historyDropped=window.dropped,
              historyBudget=self.settings.agent_history_max_messages)
```

`ChatService` 构造签名不变（`settings` 已在 `main.py:286` 传入）。

## D2 调用预算挂在内层 `create_agent`，项目子类只补观测与收尾

`run.py:91-97` 已经是 `create_agent(middleware=[build_tool_status_middleware()])`。改成：

```python
middleware=[
    build_tool_status_middleware(),                       # 工具状态最外层；一次调用只发一组 start/end
    ObservedToolCallLimitMiddleware(run_limit=N, exit_behavior="continue"),
    ObservedModelCallLimitMiddleware(run_limit=M, exit_behavior="end"),
    build_readonly_tool_retry_middleware(tools),           # 只重试显式标记的安全读工具
]
```

两个 `Observed*LimitMiddleware` 放在新模块 `app/agent/budget_middleware.py`，分别继承内建限制类，不复制计数与拦截算法。`build_readonly_tool_retry_middleware` 也放在该模块；工具元数据仍由 `app/agent/middleware.py` 持有。列表由 `build_domain_middleware(tools, runtime_budget)` 统一产出，`run_domain_agent` 只调用这个组装入口，测试可同时检查构造参数与真实运行行为。

| 中间件 | 关键参数 | 项目扩展职责 |
|---|---|---|
| `ObservedToolCallLimitMiddleware` | `run_limit`、`exit_behavior="continue"` | 调用父类后，统计本次 update 中被拦的 `ToolMessage`，发 `agent.tool.limit`；`continue` 让其它工具继续，本轮仍能作答 |
| `ObservedModelCallLimitMiddleware` | `run_limit`、`exit_behavior="end"` | 父类判定跳 END 时，换成带内部标记的中文降级 `AIMessage` 并发 `agent.model.limit`；发射通道见 D5 |
| `build_readonly_tool_retry_middleware` | `max_retries=1`、显式只读标记 | 同时识别结构化瞬时错误与瞬时异常；一次重试即够，耗尽后保留原结果 |

同步与异步 hook 都显式覆写，并直接调用父类的同步实现，避免内建 `aafter_model` / `abefore_model` 再动态分派到子类同步 hook 造成重复日志。每个 hook 只观察父类 update，不重算预算。

**必须使用 `run_limit`。** `thread_limit` 面向同一 thread 的跨调用累计；本项目没有 checkpointer，且每个域节点调用都会重建内层 agent，不能把它当作跨请求预算。测试分两层：行为断言证明上限内实际执行次数；构造断言钉住 `run_limit == N` 且 `thread_limit is None`，从而能杀掉把 `run_limit` 改成 `thread_limit` 的变异。

### 中间件顺序

列表里靠前者在外层。`build_tool_status_middleware()` 放第一位，使一次实际工具调用（含内部重试）只发一组 start/end。

工具限制发生在 `after_model`：被拦调用只获得说明性 `ToolMessage`，**不会产生 `function_call start/end`**；获准执行的调用仍按原契约发状态帧。不得为 blocked 调用人工合成 start/end，否则前端会把未执行工具计入 `used_tools`。现有 SSE wire 与结束帧生产者均不变。

### 重试判据：结构化结果优先，异常只认瞬时集合

内建 `ToolRetryMiddleware` 不适合当前边界：`HttpBusinessGateway` 已把超时、连接错误和 HTTP 状态错误归一化为 `BusinessEnvelope`，工具再经 `result_payload` 返回普通 dict。异常型重试看不到这些失败。

项目内 `build_readonly_tool_retry_middleware` 使用 `@wrap_tool_call`，每次调用后按以下顺序判定：

1. 对已标记安全只读的工具，`ToolMessage` 的 JSON content 是对象且满足 `error is true`，并含 `retryable=true` 或 `indeterminate=true` → 可重试。前者对应 `UNAVAILABLE`（连接失败、429、5xx），后者覆盖只读请求超时。写工具的 `UNKNOWN` 永不进入此分支，因为写工具没有只读标记。
2. 普通成功值、非 JSON content、`Command`、4xx / `REJECTED` → 不重试，原样返回。
3. 异常仅对明确瞬时集合重试：`httpx.TimeoutException`、`httpx.NetworkError`、`redis.ConnectionError`、`redis.TimeoutError`，以及状态码为 429 / 5xx 的 `httpx.HTTPStatusError`。`GraphBubbleUp`、取消和其它异常直接抛出。
4. 最多重试 1 次，固定等待 0.2 秒，不启用 jitter。重试前发 `agent.tool.retry`，复用 `toolName` 与 `retryCount=1`。
5. 第二次仍返回可重试错误时，**原样返回第二次的 `ToolMessage`**；第二次仍抛瞬时异常时，**重新抛出**，由外层既有状态中间件转成 `{"error": ...}`。不得使用内建 `on_failure="continue"` 的英文文本替代现有错误契约。

只读 POST 不按 HTTP method 猜测安全性：只有工具级元数据显式标为 `retryable_read=True` 才进入本包装。这样 `batch_subjects` 等只读 POST 可由安全读工具使用，而 `preview_*` 等 POST 不会因方法或路径被误重试。只读超时由该工具元数据与 `indeterminate` 共同识别；Business 的四值信封及写操作 `UNKNOWN` 语义保持不变。

## D3 `recursion_limit` 显式声明，但两个图相互独立

`runtime.py::agent_stream` 与 `chat/streaming.py::produce` 分别调用独立的 LangGraph `astream`。两处都显式传同一个配置值 `R`，**不要求外层 > 内层**：

- 内层：`agent_instance.astream(..., config={"recursion_limit": R})`，约束域 agent 的模型/工具循环。
- 外层：`config.workflow.astream(..., config={"recursion_limit": R})`，约束 gateway → domain → navigation_emitter 的工作流。外层没有循环边，内层同步执行不会把内层步数累加进外层计数。
- gateway 自己的 `create_agent` 不注册工具，且已有至多 2 次路由尝试；本任务不把域节点的模型/工具预算复制到路由节点。

默认 `R=60`。原建议 30 经真实 `create_agent` 顺序工具循环探针否决：模型上限 8、工具上限 12 时，30 与 41 均先抛 `GraphRecursionError`，42 可正常由模型预算收尾，60 也可正常收尾。选 60 留中间件版本与接线余量；实现必须用完整生产中间件列表重跑该场景（切片 3 初验、切片 4 追加重试后复验），若 GraphRecursionError 先于 `agent.model.limit` 出现则默认组合不得交付。

`recursion_limit` 是最后防线，不替代工具/模型调用预算。默认组合必须先由语义预算收尾；提高 `agent_model_call_limit` 时，也必须同步跑顺序工具循环探针评估 R，而不能只改一个配置值。

## D4 工具重试资格：默认拒绝，显式只读

不维护 `WRITE_TOOLS` 全集，也不从 HTTP method、名称前缀或展示名推断安全性。新增工具天然不可重试；只有审查过副作用后，才能在 `@tool_call_status` 上显式声明：

```python
@tool_call_status(display_name="查看番剧详情", retryable_read=True)
```

装饰器在现有 `_REGISTERED` 之外维护 `_RETRYABLE_READ_TOOLS: set[str]`。`build_readonly_tool_retry_middleware(tools)` 只从当前节点实际注册的工具中挑选该集合成员，未标记者直接调用原 handler。现有 `@tool_call_status` 的 `retryable_read` 默认 `False`，因此：

- `preview_*` / `execute_*` / `select_resolved_subject` / `cancel_*` 不重试；
- `resolve_subject_by_title` / `set_subject_collection` 会清理或创建 PendingAction，也不重试；
- `trigger_recent_import` 虽不符合上述命名，但同样默认不重试；
- `request_navigation` 没有状态装饰器，不重试；
- `get_current_time` 无瞬时 IO，不标重试。

首批只允许 16 个纯读工具：9 个目录读（`subject_catalog.py`）、4 个收藏读（`collections.py`）、3 个 RAG 读（`rag_tools.py`）。该数字是当前基线，不是永久白名单；新增读工具仍需逐个审查。

核对命令与输出（2026-11-16）：
```bash
python -c "from pathlib import Path; root=Path(r'C:/workspace/project/AnimeTracker/backend/agent/app/agent'); files=['tools/subject_catalog.py','client/collections.py','client/rag_tools.py']; counts={f:(root/f).read_text(encoding='utf-8').count('@tool_call_status') for f in files}; print(counts); print('total=',sum(counts.values()))"
# {'tools/subject_catalog.py': 9, 'client/collections.py': 4, 'client/rag_tools.py': 3}
# total= 16
```

测试使用独立的预期工具名集合钉住这 16 个身份，并断言 `trigger_recent_import`、所有预览/执行/选择/取消工具及导航工具均不在 `_RETRYABLE_READ_TOOLS`。不按行号或名称前缀做白名单。这样新增未知写工具无需先更新集合也能保持安全，误把写工具标为只读则会破坏独立契约测试。

工具状态中间件仍放在重试包装外层：一次模型工具调用只发一组 start/end，重试只增加 `agent.tool.retry` 日志，不额外消耗 `ToolCallLimitMiddleware` 的调用次数。

## D5 可观测与模型超限的最终回答

### 专用预算事件

`log_event` 走 `_ALLOWED_FIELDS` 白名单。预算命中使用专用事件，不伪装成一次实际工具/模型调用完成：

| 字段 | 含义 | 事件与触发点 |
|---|---|---|
| `historyDropped` | 被裁掉的消息条数 | `agent.history.trimmed`；D1 截断后 |
| `historyBudget` | 生效的条数上限 | `agent.history.trimmed`；同上 |
| `toolLimitHit` | 本次 after_model 被拦的工具调用数 | `agent.tool.limit`；ObservedTool 的父类 update 含 blocked ToolMessage 时 |
| `modelLimitHit` | 本轮模型预算终止标记，恒为 1 | `agent.model.limit`；ObservedModel 的父类 update 跳 END 时 |
| `retryCount` | 已执行的第几次重试，本任务恒为 1 | `agent.tool.retry`；每次实际重试前 |

`toolLimitHit` 可以跨多个模型轮次累计分析；单条事件只记录当批 blocked 数。所有事件依赖现有 traceId 关联同一次用户请求，不向日志增加用户输入或工具参数。

### 模型预算终止消息必须进入 `streamed_text`

内建 `ModelCallLimitMiddleware(exit_behavior="end")` 注入的 AIMessage 不经过 model 流式节点；若只靠当前 `agent_stream` 的增量收集，该文本会消失。因此 ObservedModel 在父类返回 `jump_to="end"` 时替换为：

```python
AIMessage(
    content=MODEL_LIMIT_FINAL_TEXT,
    additional_kwargs={"agent_budget_limit": "model_call"},
)
```

`MODEL_LIMIT_FINAL_TEXT` 是固定中文用户文案：「本轮处理步骤已达上限，为避免重复调用已停止。请缩小问题范围后重试。」内部标记只用于运行时识别，不进入 SSE `meta`，也不新增 `AgentState` 字段。

`runtime.py::_collect` 在内部 `astream` 完成后，且仅此时，检查最终 `latest_state_inner["messages"]` 的末条 AI 消息是否带该标记：

1. 有标记且文本非空 → 追加到 `answer_chunks` 并调用一次 `on_model_delta`；此前已有正文时前缀 `\n\n`。
2. 若这是首段正文，同时设置 `first_token_at`，保证首 token 指标不丢失。
3. 无标记 → 不做通用末条 AI 回退，避免重复发射正常模型回答。
4. `run_domain_agent` 继续只消费 `streamed_text`；外层已有 `has_streamed` 判定，不会再从 `result` 重复补发。END 仍只由 `ChatRunManager._finish` 生成。

已用本机 LangChain 1.3.16 验证该子类方案：模型预算触发后的最终消息为 `{'content': '本轮处理步骤已达上限', 'marker': 'model_call'}`。实现计划仍须通过真实 `astream` 回归验证最终 values 与事件流，而不是只测 `ainvoke`。

## D6 配置与装配

`app/config.py::Settings` 新增 **5 项**，使用 Pydantic `Field` 在启动期校验；`.env.example` 同步对应大写键：

| 字段 | 默认 | 校验与说明 |
|---|---:|---|
| `agent_history_max_messages` | 40 | `gt=0`；模型可见历史条数硬上限 |
| `agent_history_max_chars` | 12000 | `ge=4096`；历史 content 字符硬上限，下限理由见 D1 |
| `agent_tool_call_limit` | 12 | `gt=0`；域 agent 单次 run 的工具调用上限 |
| `agent_model_call_limit` | 8 | `gt=0`；域 agent 单次 run 的模型调用上限 |
| `agent_recursion_limit` | 60 | `gt=0`；内层与外层分别使用的图步数最后防线 |

任一字段为 0 或负数均启动失败；`agent_history_max_chars < 4096` 也失败。不允许「设 0 = 关闭预算」。没有 `agent_recursion_limit_outer`。

### 域节点使用窄配置对象，不传整个 Settings

在 `app/agent/ports.py` 定义无默认值的 frozen dataclass：

```python
@dataclass(frozen=True)
class AgentRuntimeBudget:
    tool_call_limit: int
    model_call_limit: int
    recursion_limit: int
```

装配链固定为：

1. `main.py::_build_agent_dependencies` 从全局已校验 Settings 构造 `AgentRuntimeBudget`，写入新增的 `AgentDependencies.runtime_budget` 必填字段。
2. search / discover / recommend / admin 四个节点工厂把 `dependencies.runtime_budget` 传给 `run_domain_agent` 新增的必填关键字参数。
3. `run_domain_agent` 用前两个值构造 Observed 限制中间件，并把 `recursion_limit` 显式传给 `agent_stream`。
4. `ChatService._prepare` 直接读自己的 Settings 做历史窗口，并给 `StreamConfig` 新增必填 `recursion_limit` 字段传 `settings.agent_recursion_limit`；`produce` 不再吃框架默认值。
5. `AgentRuntimeBudget` 与 `StreamConfig` 均不提供隐式预算默认值，避免测试替身或新调用点绕开组合根配置。现有直接构造这些对象的测试必须显式传测试预算。

历史配置不复制进 `AgentRuntimeBudget`，保持 ChatService 与域节点各自只拿所需配置。

## 兼容与回滚

- **兼容**：不改 SSE wire 契约、不改 `MessageType` 枚举、不改 `AgentState` 公开字段语义、不引入新依赖、不改写操作协议。前端零改动。
- **回滚**：单个 commit 可整体 `git revert`。配置项带默认值，revert 后 `.env` 里多余键会因 `extra="forbid"` 导致启动失败——所以 `.env.example` 的改动要和代码同 commit，不能分两次。

## 风险

| 风险 | 观察点 | 缓解 |
|---|---|---|
| 40 条上限切掉用户刚提的关键上下文 | 上线后 `historyDropped>0` 的会话占比 | 直接启用已确认的宽松默认值，按裁剪日志评估后续是否需要独立摘要任务 |
| 把 `thread_limit` 当作跨请求预算 | 无 checkpointer 且每轮重建 agent，跨请求计数无法持久化 | 构造断言钉住 `run_limit` 且 `thread_limit is None`，行为断言验证实际上限 |
| 状态中间件不在重试外层 | 一次逻辑工具调用出现多组或缺失 start/end | 现有 SSE 序列化回归 + 获准/重试/blocked 三种事件流断言 |
| 默认 recursion 先于语义预算耗尽 | 用户看到工作流错误而非预算降级回答 | 默认取 60；用完整中间件列表跑满模型上限，GraphRecursionError 先出现则禁止交付 |
