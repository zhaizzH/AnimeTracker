# 04 · run 身份移入 lease，stop 读 lease

父任务：[11-02-agent-chat-run-subscription](../11-02-agent-chat-run-subscription/prd.md)
Blocked by: 02、03（send 与 replay 都已拿到 lease）

## 为什么排在最后

`run 身份`由 `makeOnEvent` 写入，而 `send` 与 `replayRun` 共用这一个分发器。只有两条路径都持有 lease 之后，
才能把身份写入从 `runId` ref 改成 `lease.setRunId()`，否则必须留一个「有 lease 走 lease、没 lease 走 ref」的中间态分支。

## 改动

- `makeOnEvent(targetId, lease)` 增加必填 lease 参数：`meta.run_id` 到达时 `lease.setRunId(...)`，`is_end` 时 `lease.setRunId(null)`。
- `send` / `replayRun` 把自己的 lease 传进去。
- `stop()`：`const id = sub.current()?.getRunId()`，不再读 `runId` ref。
- 删除 `runId` ref。

## 验收

- [ ] `useAgentChat.stop.test.tsx` 一行不改仍全绿（含「run_id 未到时只 abort」「停止后再重发不 409」两条顺序断言）
- [ ] `useAgentChat.events.test.tsx` 全绿（首帧写身份、is_end 清身份）
- [ ] 变异验证：`setRunId` 改成写不再判 current → 「迟到帧不能改身份」用例转红（模块用例）；跑完还原
- [ ] `git grep -n "runId.current" frontend/packages/shared/src/hooks/useAgentChat.ts` 无结果
- [ ] `cd frontend && npm test && npm run typecheck`

## 非目标

- 不拆 `makeOnEvent` 的事件白名单

## 实施记录

- `makeOnEvent(targetId, lease)` 成为唯一写 run 身份的地方：首帧 `setRunId`、`is_end` 置 null；`send` 与 `replayRun` 都把 lease 传进去。
- `stop()` 读 `sub.current()?.getRunId()`；`runId` ref 删除，`git grep runId.current` 在 hook 内已无结果。
- 变异验证：`setRunId` 去掉 current 判断 → 模块用例「旧 lease 写 run 身份不生效」转红；已还原。
- 门禁：shared 115 / client 72 / admin 82，typecheck 无错，build 通过。
