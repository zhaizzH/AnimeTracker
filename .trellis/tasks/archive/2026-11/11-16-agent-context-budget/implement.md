# 执行计划：Agent 端上下文预算与工具调用治理

状态：**已确认，实施中。** 2026-11-16 用户确认：§1 六个公开测试接缝全部按方案执行；推进方式为连续跑完切片 1-5，仅在门禁失败、范围漂移或需要决策时回停。

基线：仓库 HEAD `a80627ed`。本计划只实施 `prd.md` 与 `design.md`，不扩展到 checkpointer、滚动摘要、工具结果裁剪、SSE wire、OpenAPI、前端或 Java。

> 除“已核对现状”一节外，本文命令都是实施后的必跑门禁，当前尚未执行；不得把它们读成已经通过。

## 1. 公开测试接缝（需用户确认一次）

| 接缝 | 测试文件 | 能抓住 | 明确抓不住 |
|---|---|---|---|
| `apply_history_window` 纯函数 | `tests/chat/test_history_window.py` | 双硬上限、先到先断、首 user/末当前 user、非法历史、输入不变 | Redis 是否真的保留全量、ChatService 是否装配 |
| `ChatService.stream_chat` + 捕获真实初始 state | `tests/chat/test_chat_service_history.py` | 当前 user 落库、模型可见窗口、完整 RedisChatStore 历史、裁剪日志 | 真实 DeepSeek token 数与语义质量 |
| `build_domain_middleware` + `run_domain_agent` | `tests/agent/test_tool_budget.py`、`test_model_budget.py` | 中间件顺序、`run_limit` 构造参数、实际工具/模型次数、专用日志、模型降级文本、默认 recursion 组合 | 完整 run 的唯一 `is_end` |
| `ChatService.stream_chat` + 真实 `build_graph` + `serialize_agent_event` | `tests/agent/test_budget_stream_contract.py` | AC4/AC9 的 answer、唯一末尾 is_end、无 blocked 工具假状态、无重复正文 | 浏览器视觉与真实 DeepSeek 收敛行为 |
| `build_readonly_tool_retry_middleware` + 真实 `create_agent` | `tests/agent/test_tool_retry.py` | 异常/结构化 5xx/只读超时重试、耗尽原形状、默认不重试、16 工具身份契约 | 真实 Business/Redis 故障概率与网络时序 |
| `Settings` / `.env.example` | `tests/test_config_budget.py`、既有 `test_env_template_contract.py` | 5 项默认值、0/负数、4096 下限、模板可加载 | 部署环境是否实际设置了合理覆盖值 |

测试替身只替换模型、Redis/Business 等 I/O。网关替身必须返回 `BusinessEnvelope`；不得复制旧测试中 raw dict 的宽松形状，也不得让替身实现窗口、预算或重试逻辑。

## 2. 实施顺序

### 切片 0：确认边界与保护工作区

- [x] 用户确认第 1 节测试接缝（2026-11-16）：六个接缝全部按方案执行。
- [x] 再跑 `git status --short` 与 `git diff --name-only`。出现本任务以外的意外文件时停止，不解释成“顺手改动”。
- [x] 不自动 commit、不自动 push、不修改 `task.json` 状态；由用户按 Trellis 流程启动。

当前基线已核对：

```text
$ git status --short
?? .trellis/tasks/11-16-agent-context-budget/
$ git rev-parse --short HEAD
a80627ed
```

任务目录尚未跟踪，因此旧计划“工作区当前干净”的说法已删除。

### 切片 1：Settings、历史窗口与 ChatService 装配

对应 D1、D6 配置部分；验收 AC1/AC2/AC3 与 AC8 的配置部分。

#### 1A. 先写配置契约

- [x] 新建 `tests/test_config_budget.py`：隔离环境变量与 env file，断言 40 / 12000 / 12 / 8 / 60 五个默认值。
- [x] 参数化五个字段的 0、负数，均断言 `ValidationError`；另测 `agent_history_max_chars=4095` 失败、4096 成功。
- [x] 断言不存在 `agent_recursion_limit_outer`。
- [x] 在 `app/config.py` 用 `Field` 声明 5 项及约束，在 `.env.example` 同步 5 个大写键与简短说明。
- [x] 复用既有 `tests/test_env_template_contract.py` 验证真实模板可直接加载，不复制第二份模板键列表。

验证：

```bash
uv run pytest tests/test_config_budget.py tests/test_env_template_contract.py -q
```

#### 1B. 历史纯函数 TDD

- [x] 新建 `app/chat/history_window.py` 的正确签名骨架，先让行为测试因未实现而红，不用 import error 冒充红灯。
- [x] 新建 `tests/chat/test_history_window.py`，覆盖：
  - 空输入、预算内原样保留、对象与时间顺序不变；
  - 条数恰等/超过、字符恰等/超过、任一超限即停止；
  - 初步窗口头部 assistant 与连续 assistant 的对偶清理；
  - `max_messages=1` 仍完整保留当前 user；
  - 末条非 user、全 assistant、当前 user 自身超字符预算均 `ValueError`；
  - 非正预算 `ValueError`；所有失败路径不得修改输入。
- [x] 实现 D1 算法。字符只按 `len(Message.content)` 求和，不截断 content，不引入 tokenizer。

验证：

```bash
uv run pytest tests/chat/test_history_window.py -q
```

#### 1C. 用真实 ChatService/RedisChatStore 装配

- [x] `chat/service.py` 在 LangChain 消息转换前调用窗口函数，之后只遍历 `window.messages`。
- [x] `agent.history.trimmed` 写 `historyDropped`、`historyBudget`；`observability._ALLOWED_FIELDS` 加这两个字段。
- [x] 新建 `tests/chat/test_chat_service_history.py`：
  - 用 `fakeredis.FakeAsyncRedis` 替换真实 `RedisChatStore` 的网络客户端，预先写 200 轮 user/assistant；
  - 经公开 `stream_chat` 启动并消费 run，让捕获 graph 记录实际初始 state；外层 recursion config 在切片 2 单独断言；
  - 分别制造条数命中和字符命中，断言 `history_messages` 双硬上限、首 user、末条完整当前 user；
  - 再经 `store.get_messages` 与 `LLEN agent:messages:{session_id}` 断言 400 条旧消息加当前 user 全在，未被 LTRIM/改写；
  - 解析实际 `caplog` JSON，断言裁剪事件与两个白名单字段存在。
- [x] 捕获 graph 只是 I/O 边界观察器，不实现路由或预算逻辑。

验证：

```bash
uv run pytest tests/chat tests/agent/test_streaming.py -q
```

回滚单元：配置 + `history_window.py` + ChatService/日志 + 对应测试与模板，必须同进同退；单独回滚代码会留下 `extra="forbid"` 配置键。

### 切片 2：预算配置传递与两处 recursion config

对应 D3、D6 装配部分，为调用预算铺路。

- [x] `app/agent/ports.py` 新增无默认值 frozen `AgentRuntimeBudget(tool_call_limit, model_call_limit, recursion_limit)`。
- [x] `AgentDependencies` 新增必填 `runtime_budget`；`main.py::_build_agent_dependencies` 从已校验 Settings 构造。
- [x] search / discover / recommend / admin 四个节点工厂显式传给 `run_domain_agent`。
- [x] `run_domain_agent` 新增必填 `runtime_budget`；`agent_stream` 新增必填关键字 `recursion_limit`，并传进内层 `astream(config=...)`。
- [x] `StreamConfig` 新增必填 `recursion_limit`；ChatService 从 Settings 传入；`produce` 传进外层 `astream(config=...)`。
- [x] 不给这些新对象添加隐式默认预算，避免新调用点绕过组合根。
- [x] 更新直接构造/调用点及测试替身。已核对当前涉及：
  - `main.py`、`tests/agent/test_graph_post_routing.py` 的 `AgentDependencies`；
  - 四个生产节点与 `tests/agent/test_run_domain_agent.py` 的 `run_domain_agent`；
  - `tests/agent/test_capability_route.py` 的 `agent_stream`；
  - `chat/service.py`、`tests/agent/test_streaming.py`、`test_chat_run_manager.py`、`test_run_disconnect.py`、`tests/contracts/test_sse_contract.py` 的 `StreamConfig`。
- [x] 上述 fake `astream` 增加 `config` 参数；至少在内外层各一条测试里断言收到的 recursion 值等于测试预算，而不是只兼容签名。
- [x] gateway 路由 agent 不加域工具预算；保持现有两次路由尝试。

验证：

```bash
uv run pytest tests/agent/test_run_domain_agent.py tests/agent/test_graph_post_routing.py tests/agent/test_capability_route.py -q
uv run pytest tests/agent/test_streaming.py tests/agent/test_chat_run_manager.py tests/agent/test_run_disconnect.py tests/contracts/test_sse_contract.py -q
```

回滚单元：配置传递与所有调用点一起回滚；不得留下“生产传 config、测试 fake 不接 config”的半成品。

### 切片 3：工具/模型预算、专用日志与可见降级回答

对应 D2、D3、D5；验收 AC4、AC9 与默认 recursion 组合。

#### 3A. 可观测限制中间件

- [x] 新建 `app/agent/budget_middleware.py`：两个 Observed 子类只调用父类并观察 update，不复制计数/拦截算法。
- [x] 同步/异步 hook 显式覆写并直接调用父类同步实现，确保一次命中只记一次日志。
- [x] `build_domain_middleware(tools, runtime_budget)` 在本切片先组装状态 → ObservedTool → ObservedModel；切片 4 再把只读重试包装追加到末尾。不得引入空操作包装或生产 TODO，也不得误用内建 ToolRetry。
- [x] `observability._ALLOWED_FIELDS` 加 `toolLimitHit`、`modelLimitHit`。
- [x] `run.py` 改用统一组装入口，N/M/R 全来自 `AgentRuntimeBudget`。

#### 3B. 工具预算行为与构造双重测试

- [x] `tests/agent/test_tool_budget.py` 用 scripted `BaseChatModel` 发并行工具调用，避免模型上限先于工具上限命中。
- [x] 断言底层工具实际执行数等于上限；其余调用有说明性 ToolMessage，后续模型能产出正常最终答案。
- [x] 检查 `agent.tool.limit` 的 `toolLimitHit` 等于当批 blocked 数；获准工具 start/end 正常，blocked 工具没有伪造状态帧。
- [x] 直接检查组装结果：两个限制器的 `run_limit` 等于预算且 `thread_limit is None`；该构造断言必须能杀 run_limit→thread_limit 变异。

#### 3C. 模型预算终止文本进入真实回答流

- [x] ObservedModel 在父类 `jump_to=end` 时写固定中文文本和 `additional_kwargs["agent_budget_limit"]="model_call"`，同时发 `agent.model.limit`。
- [x] `runtime.py::_collect` 只在内部 `astream` 完成后检查最终 values 末条标记消息；发射一次正文、维护 first token、必要时前置两个换行。
- [x] 不做通用末条 AI 回退。新增“正常最终回答不重复”反向基线。
- [x] `tests/agent/test_model_budget.py` 使用真实 `astream`，不能只测 `ainvoke`：断言实际模型调用数、结果文本、事件 sink 与日志。
- [x] 用本切片已接线的完整列表跑“顺序工具循环 + 模型上限 8 + 工具上限 12 + recursion 60”；必须先由 `agent.model.limit` 收尾，GraphRecursionError 先出现即阻断交付。切片 4 加入重试包装后再复验一次。

#### 3D. 真实 run/SSE 端到端回归

- [x] `tests/agent/test_budget_stream_contract.py` 使用真实 `build_graph`（ADMIN 短路径）、真实 ChatService/ChatRunManager、真实 `serialize_agent_event`。
- [x] 只替换 scripted model、BusinessEnvelope 网关和内存 ChatStore；不得用脚本事件直接喂 manager 代替预算路径。
- [x] 工具超限：至少一个正常 answer，唯一 `is_end=true` 且位于末尾，blocked 工具未执行/无假状态。
- [x] 模型超限：固定中文降级 answer 可见，唯一末尾 is_end，无重复正文。
- [x] 既有 `tests/api/test_sse_serialization.py` 与 `tests/contracts/test_sse_contract.py` 不改 wire 期望；若必须改期望，说明发生了范围漂移并停止。

验证：

```bash
uv run pytest tests/agent/test_tool_budget.py tests/agent/test_model_budget.py tests/agent/test_budget_stream_contract.py -q
uv run pytest tests/api/test_sse_serialization.py tests/contracts/test_sse_contract.py -q
```

回滚单元：Observed 中间件、runtime 标记收尾、日志字段、run 接线与对应测试一起回滚；ChatRunManager 的 END 生产逻辑不在本任务修改。

### 切片 4：结果感知的只读重试

对应 D2 重试判据、D4；验收 AC5/AC6。

#### 4A. 元数据默认拒绝

- [x] `app/agent/middleware.py` 的 `tool_call_status` 增加 `retryable_read=False`，另维护 `_RETRYABLE_READ_TOOLS`；不改变现有展示名注册表语义。
- [x] 只对以下 16 个当前纯读工具显式标 `retryable_read=True`：

```text
get_subject_detail, get_episodes, get_schedule, search_subjects,
get_subjects_by_tag, get_season_subjects, get_popular_subjects,
get_top_rated, get_stats,
get_my_collections, get_my_collection, get_my_stats, get_my_watch_profile,
rag_search_subjects, rag_discover_subjects, rag_recommend_subjects
```

- [x] `get_current_time`、导航、所有 preview/execute/cancel、`resolve_subject_by_title`、`set_subject_collection`、`select_resolved_subject`、`trigger_recent_import` 保持 False/未登记。
- [x] 测试用独立预期集合按工具名钉住 16 个身份，不按行号或前缀推断；另逐项断言上述副作用工具不可重试。
- [x] 合成工具测试后恢复全局注册表，避免测试间污染。

已用 AST 核对当前 16 个名称；输出为 `total=16`，三个文件分别为 9 / 4 / 3。新增工具默认 False，不要求维护 WRITE_TOOLS 全集。

#### 4B. 项目内重试包装

- [x] 在 `budget_middleware.py` 实现 `@wrap_tool_call` 异步包装；只处理当前节点工具中显式标记的名字。
- [x] 对 ToolMessage JSON：安全只读工具遇 `error=true` 且 `retryable=true` 或 `indeterminate=true` 时重试一次；其它返回、Command、非 JSON 原样返回。
- [x] 对异常：只重试 D2 列出的 httpx/Redis 瞬时集合与 429/5xx HTTPStatusError；GraphBubbleUp、取消、其它异常直接抛出。
- [x] 固定 0.2 秒、一次重试；测试把等待时间置 0 或替换 sleep，不做真实等待。
- [x] 每次实际重试前发 `agent.tool.retry`，复用 `retryCount=1`；重试不额外消耗工具调用预算。
- [x] 第二次结构化错误原样返回；第二次瞬时异常重新抛给外层状态中间件。禁止内建 ToolRetry 的英文 `on_failure` 文案。

#### 4C. 行为矩阵

- [x] 异常→成功、结构化 503→成功、只读 indeterminate 超时→成功：各执行 2 次、模型看到成功、各只有一条重试日志。
- [x] 连续两个结构化 503：执行 2 次，最终 ToolMessage 保留第二份 JSON 错误形状。
- [x] 4xx/REJECTED、普通成功、非 JSON：执行 1 次且无重试日志。
- [x] 写工具/PendingAction 工具/导入工具的异常或瞬时返回：均执行 1 次；异常仍由既有状态中间件转 `{"error": ...}`。
- [x] 状态中间件在外层，一次逻辑工具调用只发一组 start/end；重试不额外增加 ToolCallLimit 计数。
- [x] 加入重试包装后，重跑切片 3 的默认 recursion 组合；仍必须先由 `agent.model.limit` 收尾，不得出现 GraphRecursionError。

验证：

```bash
uv run pytest tests/agent/test_tool_retry.py tests/agent/test_tool_budget.py -q
uv run pytest tests/agent/test_collection_read_tools.py tests/agent/test_rag_tools.py tests/agent/test_request_navigation_tool.py -q
```

回滚单元：16 个标记、重试包装与测试一起回滚。默认 False 使新增工具即使漏改清单也不会获得重试资格。

### 切片 5：spec 同步、变异验证与全量门禁

- [x] 更新 `.trellis/spec/backend/agent-guidelines.md`：把“域节点 prompt 不收窄/完整上下文”改为三视图与硬窗口；记录 `run_limit`、独立 recursion、专用预算事件、模型降级回答与默认不重试。
- [x] 更新 `.trellis/spec/backend/directory-structure.md` 的 Python Agent 说明，登记 `app/chat/history_window.py` 与 `app/agent/budget_middleware.py` 职责。
- [x] 更新 `implement.jsonl`：补 `write-operations.md`，理由覆盖结果感知重试与新预算模块；`check.jsonl` 保留 review-bar 与 contract-tests。
- [x] 搜索 `.trellis/spec` 中 `ToolRetryMiddleware`、`agent_recursion_limit_outer`、“外层 > 内层”、“域节点完整历史”等旧形状；命中就同步，不改 ADR 0001 的两阶段写协议。
- [x] 不改 `docs/spec/openapi.yaml`、MessageType、前端或 Java；若 diff 出现这些文件，停止并重新审查范围。

#### 必做变异矩阵

实现后用 `scripts/dev/mutate.py`，从实际代码选择唯一 `--old`，不得手写备份/git checkout 还原：

| 变异 | 必须转红的测试 |
|---|---|
| 删除历史窗口头部 user 清理 | AC3 对偶测试 |
| 取消字符超限判断或把 `>` 改成 `>=` | AC1 字符硬上限/边界测试 |
| 删除末条当前 user 校验 | 非法历史 fail-fast 测试 |
| ObservedTool 的 run_limit 改 thread_limit | 构造参数断言 + 行为测试 |
| 删除模型标记收尾的 runtime 发射 | AC9 answer/is_end 测试 |
| 让重试包装忽略只读集合 | AC6 写/导入工具不重试 |
| 禁用结构化 retryable 结果识别 | AC5 503→成功 |
| 删除预算日志调用或字段 | AC4/AC5/AC9 对应日志断言 |

命令模板（仓库根执行；退出 0=KILLED，1=SURVIVED/错误）：

```bash
python scripts/dev/mutate.py --file <repo-relative-path> --old "<实现后唯一原文>" --new "<变异>" --cwd backend/agent -- uv run python -m pytest <target> -q
```

每条运行前后 `git status --short` 必须一致；SURVIVED 先补能杀变异的断言，禁止删测试或放宽断言。

#### 最终门禁（`backend/agent` 执行，除说明外）

```bash
uv run pytest tests/agent tests/api tests/adapters tests/chat -q
uv run pytest tests/contracts -q
uv run pytest tests/contracts/test_spec_links_resolve.py -q
uv run ruff check .
uv run pytest
```

全量后再回到仓库根：

```bash
git diff --check
git status --short
git diff --stat
```

`git diff --stat` 只用于审查，不用于判断暂存范围。本任务不自动暂存；若用户之后要求提交，再用 `git diff --cached --name-only` 逐条核对。

## 3. AC 追踪表

| AC | 直接证据 | 所属切片 |
|---|---|---|
| AC1 | 纯函数双硬上限 + ChatService 捕获实际 history_messages | 1 |
| AC2 | 真实 RedisChatStore/FakeAsyncRedis 全量消息与 LLEN | 1 |
| AC3 | 交替/连续 assistant、非法末条与全 assistant | 1 |
| AC4 | 工具实际次数、blocked ToolMessage、日志、真实 run/SSE answer + 唯一 is_end | 3 |
| AC5 | 异常、结构化 503、只读超时三条重试路径 | 4 |
| AC6 | 写/PendingAction/导入工具异常与返回矩阵 | 4 |
| AC7 | Python 子集、契约、全量 pytest 与 ruff | 5 |
| AC8 | 五字段非正数与 history chars 4095/4096 边界 | 1 |
| AC9 | 真实 astream 模型次数、中文降级、日志、真实 run/SSE 唯一 is_end | 3 |

## 4. 已核对现状与探针证据

这些是计划编写时已执行的检查，不是未来测试的“预先通过”：

- LangChain 本机版本 `1.3.16`；ToolCallLimit / ModelCallLimit 均提供 `run_limit`，ModelCallLimit 支持 `exit_behavior="end"`。
- 503 `BusinessEnvelope → result_payload` 经内建 ToolRetry 的探针：实际工具调用 1 次，证明必须使用结果感知包装。
- 当前 runtime 经内建 ModelCallLimit 的探针：`streamed_text=''`，证明必须补标记收尾发射。
- 两个并行工具、工具上限 1 的探针：实际执行 1 次，只有获准调用有 start/end。
- 顺序工具循环、模型上限 8、工具上限 12：recursion 30 与 41 先抛 GraphRecursionError；42 与 60 可由模型预算收尾。因此设计采用 60，完整生产中间件组合在切片 3 初验、切片 4 加装重试后复验。
- 16 个首批只读工具名称经 AST 提取，总数 16；不是凭名称前缀猜测。
- 当前 ChatRequest `content.max_length=4096`，与 Settings 字符预算下限一致。

## 5. 明确不做

- 不引入 checkpointer、滚动摘要、ContextEditing、工具结果裁剪或 supervisor。
- 不重试未知工具、写工具、PendingAction 状态工具、导航或导入。
- 不通过截断当前 user 文本来满足预算；非法内部历史 fail-fast。
- 不把字符数包装成 token 数，不宣称真实模型质量已由 scripted model 验证。
- 不为 blocked 工具伪造 start/end，不新增 SSE 类型，不让模型预算只留一条不可见 state 消息。
- 不在公开测试接缝确认前开始编码。
