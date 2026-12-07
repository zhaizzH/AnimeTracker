import { get, post } from './http';
export const health = () => get<string>('/client/agent/health');
export const listSessions = () => get<Record<string, unknown>[]>('/client/agent/sessions');
export const createSession = () => post<Record<string, unknown>>('/client/agent/sessions', {});
export const history = (sessionId: string) => get<Record<string, unknown>[]>(`/client/agent/sessions/${encodeURIComponent(sessionId)}/history`);
export const deleteSession = (sessionId: string) => post<void>(`/client/agent/sessions/${encodeURIComponent(sessionId)}/remove`);

export const streamBody = (message: string, sessionId?: string) => ({ content: message, ...(sessionId ? { session_id: sessionId } : {}) });

export const sessionRun = (sessionId: string) =>
  get<{ run_id: string; status: string }>(`/client/agent/sessions/${encodeURIComponent(sessionId)}/run`);

export const stopRun = (runId: string) => post<void>(`/client/agent/runs/${encodeURIComponent(runId)}/stop`);

export const runStreamUrl = (runId: string, after: number) =>
  `/api/client/agent/runs/${encodeURIComponent(runId)}/stream?after=${after}`;
