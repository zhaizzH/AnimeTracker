# 01 · RunSubscription 模块与用例

父任务：[11-02-agent-chat-run-subscription](../11-02-agent-chat-run-subscription/prd.md)

## Goal

新增 `frontend/packages/shared/src/hooks/runSubscription.ts`：不依赖 React 的订阅所有权模块。**本 ticket 不接线**，所以行为零变化。

## 接口

```ts
createRunSubscription(): RunSubscription

interface RunSubscription {
  open(): Lease;          // 作废并 abort 上一条订阅；runId 随新订阅清空
  close(): void;          // 作废当前订阅并 abort；幂等
  current(): Lease | null;
}

interface Lease {
  readonly signal: AbortSignal;
  isCurrent(): boolean;   // 唯一所有权判据
  ifCurrent(fn: () => void): boolean;   // 仍拥有时才执行，返回是否执行
  setRunId(id: string | null): void;    // 只对当前 lease 生效
  getRunId(): string | null;
}
```

## 必须成立的语义

- `open()` 会 abort 上一条的 `signal`，旧 lease 的 `isCurrent()` 从此为 false。
- `ifCurrent` 对旧 lease 不执行回调且返回 false。
- `close()` 幂等：连续两次不抛错，第二次无副作用。
- `setRunId` 在旧 lease 上调用不改变当前 runId（防止迟到帧写身份）。
- `close()` 后 `current()` 为 null，`open()` 可重新拿到可用 lease。

## 测试

新增 `runSubscription.test.ts`（纯函数，不用 renderHook），先红后绿。**不含**任何 hook 或 React 依赖。

## 验证

```bash
cd frontend/packages/shared && npx vitest run src/hooks/runSubscription.test.ts
cd frontend && npm run typecheck
```

## 非目标

- 不改 `useAgentChat`
- 不从 `index.ts` 导出

## 实施记录

- 10 条用例先红（`Failed to resolve import`）后绿，纯函数、无 React 依赖。
- `run 身份`存放在 subscription 上而非每个 lease：旧 lease 的 `setRunId` 不生效、`getRunId` 读 null —— 这是「停止不会停错对象」的结构保证。
- `opens` 中断上一条用 `AbortController.abort()`；`close()` 幂等靠 `active` 判空。
