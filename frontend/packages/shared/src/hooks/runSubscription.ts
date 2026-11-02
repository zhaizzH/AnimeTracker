/** 一次订阅的句柄。所有权判据只有 `isCurrent()` 一个。 */
export interface Lease {
  /** 本次订阅的取消信号；被取代或 close 后 abort。 */
  readonly signal: AbortSignal;
  /** 是否仍是当前订阅。旧 lease 恒为 false。 */
  isCurrent(): boolean;
  /** 仍拥有时才执行；返回是否执行。收尾逻辑用它，避免清掉别人的状态。 */
  ifCurrent(fn: () => void): boolean;
  /** 写入 run 身份（来自首帧 meta.run_id）。只对当前 lease 生效。 */
  setRunId(id: string | null): void;
  /** 读 run 身份。旧 lease 读到 null，避免停错对象。 */
  getRunId(): string | null;
}

export interface RunSubscription {
  /** 作废并 abort 上一条订阅，返回新 lease；run 身份随新订阅清空。 */
  open(): Lease;
  /** 作废当前订阅并 abort。幂等。 */
  close(): void;
  /** 当前 lease；没有活跃订阅时 null。 */
  current(): Lease | null;
}

/**
 * 会话里「至多一条活跃订阅」的单一所有者。
 *
 * 取代 useAgentChat 里并存的两套判据（`ab.current === myAb` 与 `seq === replaySeq.current`）：
 * 实时流、回放、切会话都问同一个 lease「我还在位吗」。
 */
export function createRunSubscription(): RunSubscription {
  let active: { controller: AbortController; lease: Lease } | null = null;
  let runId: string | null = null;

  const open = (): Lease => {
    active?.controller.abort();
    const controller = new AbortController();
    runId = null;

    const lease: Lease = {
      signal: controller.signal,
      isCurrent: () => active?.controller === controller,
      ifCurrent: (fn) => {
        if (active?.controller !== controller) return false;
        fn();
        return true;
      },
      setRunId: (id) => {
        if (active?.controller === controller) runId = id;
      },
      getRunId: () => (active?.controller === controller ? runId : null),
    };
    active = { controller, lease };
    return lease;
  };

  const close = () => {
    if (!active) return;
    active.controller.abort();
    active = null;
    runId = null;
  };

  return { open, close, current: () => active?.lease ?? null };
}
