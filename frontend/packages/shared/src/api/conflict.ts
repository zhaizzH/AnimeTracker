
export interface RunConflict {

  activeRunId: string | null;
  status: string | null;

  capabilities: string[] | null;
}

export function asRunConflict(err: unknown): RunConflict | null {
  const error = err as { status?: unknown; data?: unknown; body?: unknown } | null;
  if (!error || typeof error !== 'object' || error.status !== 409) return null;
  const raw = (error.data ?? error.body) as { active_run_id?: unknown; data?: unknown } | null | undefined;

  const data = (raw && typeof raw === 'object' && !('active_run_id' in raw) && 'data' in raw ? raw.data : raw) as
    | { active_run_id?: unknown; status?: unknown; capabilities?: unknown }
    | null
    | undefined;
  const caps = data?.capabilities;
  return {
    activeRunId: typeof data?.active_run_id === 'string' ? data.active_run_id : null,
    status: typeof data?.status === 'string' ? data.status : null,
    capabilities: Array.isArray(caps) ? caps.filter((c): c is string => typeof c === 'string') : null,
  };
}
