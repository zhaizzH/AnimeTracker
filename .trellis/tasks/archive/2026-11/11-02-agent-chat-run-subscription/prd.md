# Agent chat 订阅收进单一 lease

来源：架构评审候选 #2（[.trellis/tasks/archive/2026-11/11-02-architecture-review/prd.md](../../archive/2026-11/11-02-architecture-review/prd.md)）。

## Problem Statement

`useAgentChat` 里 `Session` 的实时流与回放订阅是两份实现，共用 `ab` / `runId` / `streaming` 三个 `ref`，却用**两种不同的写法**仲裁所有权：

- `send` 的收尾：`if (ab.current === myAb)` —— 对象身份比较
- `replayRun` 的每帧与收尾、`select` 的清理：`if (seq === replaySeq.current)` —— 世代号比较

维护者改动停止、重连或切会话语义时，必须同时在两条路径上推理「现在谁拥有这三个 ref」，而这两条路径的判据不同形。`send` 里还有一处 `signal: ab.current.signal`（先取了 `ab.current` 又读它，而不是刚创建的 `myAb`），是同一类问题的症状。

评审证据：395 行 / 8 个职责 / 8 个 `ref`；测试已按 5 个关注点分文件（989 行），但 `replay.test.tsx` 一个人吞了历史排序、列表排序与重连三件事 —— 测试在分区，模块没分区。

## Solution

把「谁拥有当前订阅」这件事收进一个不依赖 React 的模块：`RunSubscription`。它只有一个判据 —— `lease.isCurrent()`，`send` 与 `replayRun` 都通过同一个 lease 判断自己是否仍然在位，`select` 通过 `close()` 作废旧订阅。

`useAgentChat` 保留自己的公开接口与全部可观测行为（含 5 个现有测试文件的断言），只是内部改为消费 lease。

## User Stories

维护者视角（本任务的直接受益者）：

1. 作为维护者，我希望实时流与回放共用同一个所有权判据，这样改一处停止/重连语义时不必在两条路径上分别推理。
2. 作为维护者，我希望「至多一条活跃订阅」是模块的结构约束而非调用方记住的约定，这样新增第三条订阅路径时不会再引入第三种写法。
3. 作为维护者，我希望订阅模块可以脱离 React 测试，这样世代与 abort 的边界能用纯函数用例钉住，不必经过 `renderHook`。
4. 作为维护者，我希望 `runId` 的读写只经过 lease，这样「停止要停对对象」不再依赖「同一时刻只有一条订阅」这个隐含前提。

用户视角（行为必须不变）：

5. 作为用户，我希望切会话时旧 run 的迟到帧不会写进新会话，这样我不会看到别人会话的回答。
6. 作为用户，我希望点停止时停的是当前这条 run，这样我不会停掉别处的回答。
7. 作为用户，我希望刷新后能回放进行中的回答，且回放不会把历史正文拼两遍。
8. 作为用户，我希望主动停止不写「中断」文案，而鉴权失败有单独提示。
9. 作为用户，我希望切走会话时不会把另一个会话的流式状态清掉。
10. 作为 agent，我希望既有 5 个测试文件（conflict / enabled / events / replay / stop）一行不改也能过，这样这次重构不靠改测试来「通过」。

## Implementation Decisions

- 新增模块 `RunSubscription`（`shared/src/hooks/`，不进 `index.ts` 公开面，属 hook 的内部接缝）：
  - `open(): Lease` —— 作废并 abort 上一条订阅，返回新 lease；`runId` 随新订阅清空。
  - `Lease.isCurrent(): boolean` —— 唯一所有权判据。
  - `Lease.ifCurrent(fn)` —— 仅在仍拥有时执行（收尾用）。
  - `Lease.signal` —— 该次订阅的 `AbortSignal`。
  - `Lease.setRunId(id) / getRunId()` —— 首帧 `meta.run_id` 的读写口；写只对当前 lease 生效。
  - `close()` —— 作废当前订阅并 abort；幂等。
- `streaming` 仍是 hook 的 `useState`，但只允许在 `lease.ifCurrent(...)` 里写；模块不持有 React 状态。
- `select` 用 `close()` 取代 `replaySeq.current += 1; ab.current?.abort(); ab.current = null; runId.current = null`。
- `stop` 读 `lease.getRunId()`，不再直接读 `runId` ref。
- `send` 用刚创建的 lease 的 `signal`，不再读 `ab.current.signal`。
- 两个旧判据（`ab.current === myAb`、`seq === replaySeq.current`）在最后一个 ticket 里删除，不留兼容层。
- 事件分发（`makeOnEvent` 的白名单与 `ended` 锁）**不动**：它已经是深模块，且被 `events.test.tsx` 覆盖。
- 会话列表 / 历史加载的两个序号计数器**不动**：它们各自解决「最后写赢」，不属于订阅所有权。

## Testing Decisions

- 好测试的标准：只断言外部行为。订阅模块的测试通过 `open/close/isCurrent/ifCurrent` 观察，不读内部字段。
- 接缝（两个，均已有或最小新增）：
  - `useAgentChat(api, opts)` —— **主接缝，复用**。5 个现有测试文件不改一行即验收。
  - `RunSubscription` —— 新增，纯函数式（无 React），专测世代与 abort 边界：新订阅作废旧订阅、`ifCurrent` 对旧 lease 无操作、`close` 幂等、`setRunId` 只作用于当前 lease。
- 先例：`shared/src/auth/stream.ts` 用同样的形态（小模块 + 直接用例）承载 401 刷新闭环；`useAgentChat.stop.test.tsx` 是「顺序即契约」的既有写法，保持。
- 变异验证：删掉 `isCurrent` 判据 → 回放迟到帧会写进新会话，`replay.test.tsx` 必须转红。

## Out of Scope

- 不拆 `makeOnEvent` / 事件白名单
- 不动会话列表与历史加载的序号计数器
- 不改 `api` / `token` / `onUiAction` 三个 identity-stabilising ref（评审候选 #4 的另一半）
- 不合并 client/admin 的两个 `AgentChat` 组件
- 不改 `send()` 的静默建会话行为
- 行为零变化：不改任何用户可见文案、时序或网络调用形状

## Further Notes

这是**宽重构但小半径**：改动集中在 `useAgentChat.ts` 一个文件加一个新模块，调用方（client/admin 两份页面）完全不动。因此按 tracer bullet 顺序推进，每个 ticket 自带绿灯。

评审另列的候选 #5（浮层导航顺序）、#4（subject→profile 读模型）、#1（JobQueue）不在此规格内。

## 实施记录（四条子任务全部完成）

| ticket | 提交 | 关键结果 |
| --- | --- | --- |
| 01 模块与用例 | `c2721a6` | `createRunSubscription`，10 条纯函数用例 |
| 02 send 所有权 | 见日志 | `lease.ifCurrent` 取代 `ab.current === myAb`；修掉 `signal` 读共享 ref |
| 03 replay 与 select | 见日志 | `lease.isCurrent` 取代 `seq === replaySeq.current`；`ab`/`replaySeq` 删除 |
| 04 run 身份与 stop | 见日志 | 身份写进 lease，旧 lease 写不生效；`runId` ref 删除 |

净效果：`useAgentChat` 从 8 个 ref 降到 5 个（`historyRequest` / `resolving` / `sessionsRequest` / `apiRef` / `tokenRef` / `onUiActionRef` 中与订阅无关的部分保留），两套所有权写法合并为一套，用户可见行为零变化。

变异暴露的既有覆盖洞：迟到 `function_call` 帧注入工具栏一条，原测试只断言消息正文，删掉帧级判断仍为绿；已补用例（03 的实施记录）。
