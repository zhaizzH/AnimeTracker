
export interface Lease {

  readonly signal: AbortSignal;

  isCurrent(): boolean;

  ifCurrent(fn: () => void): boolean;

  setRunId(id: string | null): void;

  getRunId(): string | null;
}

export interface RunSubscription {

  open(): Lease;

  close(): void;

  current(): Lease | null;
}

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
