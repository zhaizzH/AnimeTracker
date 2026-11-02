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
