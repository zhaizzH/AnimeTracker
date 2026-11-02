# 04 · replay 与 select 改走 lease，删除旧判据

父任务：[11-02-agent-chat-run-subscription](../11-02-agent-chat-run-subscription/prd.md)
Blocked by: 02（send 已改完）

## Goal

回放与切会话收口到同一判据，`ab` 与 `replaySeq` 两个 ref 从文件里消失。

## 改动

- `replayRun(runIdNow, seq)` 去掉 `seq` 参数：内部 `sub.open()` 拿 lease，每帧 `if (!lease.isCurrent()) return`。
- `select()` 的 `replaySeq.current += 1; ab.current?.abort(); ab.current = null; runId.current = null` 四行 → `sub.close()`。
- `sessionRun` 的迟到响应判据 `seq !== replaySeq.current` → `!lease.isCurrent()`（`select` 内取 lease 的引用方式需先 `open` 或保留一个句柄）。
- 删除 `ab`、`replaySeq` 两个 ref 与组件卸载时的 `ab.current?.abort()`（改 `sub.close()`）。


## 验收

- [ ] `useAgentChat.replay.test.tsx` 16 条用例一行不改仍全绿（含「旧订阅迟到帧丢弃」「回放新开气泡」「截断后不再续订」）
- [ ] 5 个测试文件合计仍 100+ 用例全绿，`client` 72 / `admin` 82 不变
- [ ] 变异验证：删掉每帧的 `lease.isCurrent()` 判断 → `replay.test.tsx` 对应用例转红；跑完 `git diff --stat` 核对已还原
- [ ] `git grep -n "replaySeq\|ab.current" frontend/packages/shared/src/hooks/useAgentChat.ts` 无结果
- [ ] `cd frontend && npm test && npm run typecheck && npm run build`

## 非目标

- 不拆 `makeOnEvent`
- 不动 `sessionsRequest` / `historyRequest`

## 实施记录

- `select` 改为「`sub.close()` + `sub.open()` 拿一个世代令牌」，该 lease 直接交给 `replayRun` 复用，不重复开订阅。
- `replayRun` 去掉 `seq` 参数；每帧 `lease.isCurrent()`、收尾 `lease.ifCurrent(...)`；`ab` 与 `replaySeq` 两个 ref 删除，`stop`/卸载只剩 `sub.close()`。
- **变异暴露了一个既有覆盖洞**：删掉帧级在位判断后，原有「旧 run 的帧不写进新会话」用例仍然绿——因为脏帧的 assistantId 已不在消息列表里，`setMessages` 变成空操作。补了一条「迟到 `function_call` 帧不得进入新会话工具栏」（工具 state 跨气泡共享），现在删掉判断即转红。旧实现用 `seq` 时同样存在这个洞。
- 门禁：shared 115 / client 72 / admin 82，typecheck 无错。
