# Agent 端上下文预算与工具调用治理

## 背景（已核实的事实）

| 事实 | 证据 |
|---|---|
| 域节点收到**全量**会话历史 | `backend/agent/app/chat/service.py:120-137` 把 `store.get_messages()` 全量转成消息，`run.py:100` 原样传入 `agent_stream` |
| 历史存储本身无上限 | `app/adapters/redis/chat_store.py:85` 是 `LRANGE 0 -1`，写入侧无 `LTRIM` |
| 只有路由节点做了收窄 | `app/agent/client/gateway.py:135` `_HISTORY_MAX_MESSAGES = 12`、`_recent_history_text` 2000 字 |
| 图没有显式步数预算 | `app/agent/graph.py:73` 是裸 `graph.compile()`；`runtime.py:152-154` 的 `astream` 未传 `config`，实际吃 LangGraph 默认值 |
| 工具失败不重试 | `app/agent/middleware.py:63-82` 捕获异常后直接返回 `{"error": ...}` ToolMessage，无重试 |
| 中间件基建已就绪 | `run.py:91-97` 已经在用 `create_agent(middleware=[...])`；`langchain 1.3.16` 自带 `ToolCallLimitMiddleware` / `ModelCallLimitMiddleware` / `ToolRetryMiddleware` / `SummarizationMiddleware` / `ContextEditingMiddleware` |

## 问题陈述

一次对话的 token 成本随会话轮次单调上涨，且没有任何上限。会话足够长时必然出现两种后果之一：模型侧 400（超出上下文窗口），或成本与延迟失控。当前没有任何一层拦截，也没有可观测的上限触发点。

次要问题：单轮内模型可以无限次调用工具（仅受 LangGraph 默认 `recursion_limit` 间接约束），用户看到的是长时间无响应而不是明确收尾。

## Requirements

### R1 历史窗口预算（必须）

- 送进模型的历史 `messages` 必须同时满足条数硬上限与 `sum(len(content))` 字符硬上限，两者先到先断；包括当前 user 在内，不允许任何消息例外超限。
- 预算只作用于**模型可见视图**。`agent:messages:{session_id}` 里的历史保持完整，前端滚动回看不受影响。
- 截断必须成对：非空窗口首条必须是 `user`，末条必须完整保留本次 `user`；不得截断当前用户文本，也不能留下孤立 `AIMessage` 作为首条。保留最新消息，从最旧开始丢，窗口内部允许连续 assistant。
- 非空历史若不以当前 user 结尾，或当前 user 自身超过字符预算，必须 fail-fast，不得返回畸形窗口。
- 上限可配置，走 `Settings`（`extra="forbid"`，需同步 `.env.example`）；字符预算不得小于现有请求上限 4096。
- 窗口截断后应留下可观测信号（截掉了多少条），不得静默。

### R2 工具调用与模型调用预算（必须）

- 单轮工具调用总数有上限，超限后**不中止本轮**，而是把后续工具调用替换为说明性 `ToolMessage`，让模型基于已有结果作答。
- 单轮模型调用次数有上限，用于兜住「工具-模型」自激循环；达到上限后必须发射固定中文降级 `answer`，不得只在最终 state 留一条用户不可见的消息。
- 图上显式设置 `recursion_limit`，不依赖框架默认值。
- 上限命中必须产生日志事件，字段进 `observability._ALLOWED_FIELDS` 白名单。

### R3 工具失败重试（应该）

- 对**显式标记的安全只读工具**，瞬时失败（连接错误、只读超时、429、5xx）最多重试 1 次；结构化 `retryable=true` 与异常路径都必须生效。
- **默认不重试**。写操作、PendingAction 状态变更和导入工具均禁止重试，包括 `preview_*` / `execute_*` / `select_resolved_subject` / `cancel_*` / `resolve_subject_by_title` / `set_subject_collection` / `trigger_recent_import`。写入的 `UNKNOWN` 结局已由 `business_envelope` 标注为不确定，重试会造重复写入。
- 重试耗尽后维持现状：保留第二次的结构化错误 `ToolMessage`，或把第二次瞬时异常交给现有状态中间件转成 `{"error": ...}`，让模型自行收尾。

### R4 不改动的东西（约束）

- 不动「预览 → 确认 → 执行」协议与 `write_guard` 硬门禁（ADR 0001）。
- 不动 SSE wire 契约：`MessageType` 仍是五值，`is_end` 仍是唯一收尾（见 `agent-guidelines.md` SSE 章节）。
- 不动 `AgentState` 的公开字段语义；新增字段必须标为内部私有。
- 不引入 checkpointer。run 跨进程恢复是独立议题，本任务明确不做（见 out of scope）。
- 不新增外部依赖：调用限制复用已装的 `langchain 1.3.16`，项目内重试包装只复用现有 LangChain / httpx / Redis 依赖。
- 不用 `HumanInTheLoopMiddleware` 替换现有审批链路——现有实现是服务端硬门禁，比 prompt 级审批更强。

## Acceptance Criteria

- [x] AC1 构造 200 轮历史的会话，模型收到的 `messages` 条数与 `sum(len(content))` 均不超过配置硬上限，且最后一条完整保留本次用户消息。
- [x] AC2 同样的 200 轮会话，`agent:messages:{session_id}` 里仍是 200 轮以上完整历史（验证存储未被裁剪）。
- [x] AC3 构造 `user/assistant/user/assistant...` 与含连续 `assistant` 的两种历史，非空窗口首条均为 user、末条均为当前 user；全 assistant 或末条非 user 的非法输入抛 `ValueError`。
- [x] AC4 单轮工具调用超过上限时，本轮仍产出正常 `answer` 帧与唯一 `is_end` 帧，且日志含 `agent.tool.limit`、`toolLimitHit > 0`。
- [x] AC5 只读工具首次抛瞬时异常、第二次成功，以及首次返回 `{"error": true, "retryable": true}`、第二次成功，两条路径均让模型看到成功结果且日志各含一次重试；只读超时的 `indeterminate=true` 也允许这一次重试。
- [x] AC6 写操作、PendingAction 状态变更工具与 `trigger_recent_import` 抛瞬时异常或返回瞬时错误时均不重试；模型收到既有错误形状，日志无重试记录。
- [x] AC7 现有全量测试集绿：`pytest tests/agent tests/api tests/adapters tests/chat`、`pytest tests/contracts`，并最终通过全量 `pytest`。
- [x] AC8 任一预算上限为 0 或负数时启动期失败；`agent_history_max_chars < 4096` 同样失败。不允许把 0 当作「无限」，也不允许低于当前请求文本上限。
- [x] AC9 单轮模型调用达到上限时，实际模型调用次数不超过配置值，用户收到固定中文降级 `answer` 与唯一 `is_end`，日志含 `agent.model.limit` 且 `modelLimitHit=1`；不得重复补发正常回答。

## Out of scope

- **run 跨进程恢复**：`agent-guidelines.md` 已把「重启后不续跑」登记为既定边界。改成可恢复需要 checkpointer + 执行状态持久化，是独立任务。
- **滚动摘要（rolling summary）**：R1 只做窗口截断。摘要压缩需要额外模型调用与持久化设计，等窗口截断跑出实际数据再评估——先量出「多少会话真的撞上限」，再决定值不值得付摘要成本。
- **工具结果裁剪**（`ContextEditingMiddleware`）：工具当前返回值不大，先不动。
- **多 agent supervisor**：三个域节点已按业务边界切好，不加层。

## 实施取值

- 历史上限采用 `40` 条 / `12000` 字符；字符预算是含当前 user 的硬上限，配置下限为 `4096`。
- 工具 / 模型调用上限初值分别为 `12` / `8`；两个图分别显式使用 `recursion_limit=60`，不设置外层大于内层的关系。
