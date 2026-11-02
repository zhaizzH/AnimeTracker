# 03 · send 改走 lease

父任务：[11-02-agent-chat-run-subscription](../11-02-agent-chat-run-subscription/prd.md)
Blocked by: 01（模块与用例）

本 ticket 只换**所有权判据**，`run 身份`仍由 `runId` ref 承载（04 才迁移），这样不必留中间态分支。

## Goal

实时流的所有权判据从 `ab.current === myAb` 换成 `lease.isCurrent()`，并修掉 `signal` 读共享 ref 的问题。

## 改动

- `send()` 开头 `const lease = sub.open()`，用 `lease.signal` 传给 `streamSseWithAuth`（原代码是 `ab.current.signal`，先取共享 ref 再读它）。
- 收尾：`if (ab.current === myAb)` → `lease.ifCurrent(() => setStreaming(false))`；`runId.current = null` 由 `sub.open()`/`close()` 负责。
- 401/409/abort 三条错误分支不变。

## 验收

- [ ] `useAgentChat.events.test.tsx`、`useAgentChat.stop.test.tsx`、`useAgentChat.enabled.test.tsx` 一行不改仍全绿
- [ ] 409 仍能拿到原文并收气泡（`useAgentChat.conflict.test.tsx`）
- [ ] 变异验证：把 `lease.ifCurrent` 换回无条件执行 → `replay.test.tsx` 里「回放接管后旧 send 不清 streaming」必须转红；跑完还原
- [ ] `cd frontend && npm test && npm run typecheck`

## 非目标

- 不动 `replayRun` / `select`
- 不删 `replaySeq`
