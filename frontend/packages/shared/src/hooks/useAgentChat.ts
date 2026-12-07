import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { createRunSubscription, type Lease } from './runSubscription';
import { useAuthStore } from '../store/auth';
import { SseAbortError, SseError } from '../sse';
import { streamSseWithAuth } from '../auth/stream';
import { asRunConflict, type RunConflict } from '../api/conflict';

export interface ChatMsg { id: string; role: 'user' | 'assistant'; content: string; thinking?: string }
export interface ToolStep { name: string; status: 'running' | 'done' | 'error'; message?: string }

export interface SendConflict extends RunConflict { text: string; error?: string }

const STOP_FAILED = '无法打断当前回答，请稍后重试';
export type ConflictChoice = 'interrupt' | 'wait' | 'cancel';
const nextId = () => `${Date.now()}-${Math.random().toString(36).slice(2)}`;

export interface UiAction {
  action: string;
  params: Record<string, unknown>;

  path?: string;

  label?: string;
}

interface SsePayload {
  type?: string;
  is_end?: boolean;
  meta?: {
    run_id?: string;
    action?: string;
    params?: Record<string, unknown>;
    path?: string;
    label?: string;

    replayed?: boolean;
  };
  content?: { text?: string; name?: string; state?: string; message?: string; result?: string };
}

function parseEvent(data: string): SsePayload | null {
  try { return JSON.parse(data) as SsePayload; } catch { return null; }
}

export interface AgentChatApi {
  listSessions: () => Promise<Record<string, unknown>[]>;
  createSession: () => Promise<Record<string, unknown>>;
  history: (id: string) => Promise<Record<string, unknown>[]>;
  deleteSession: (id: string) => Promise<void>;
  streamBody: (message: string, sessionId?: string) => Record<string, unknown>;
  streamUrl: string;

  sessionRun: (id: string) => Promise<{ run_id: string; status: string }>;

  stopRun: (runId: string) => Promise<void>;

  runStreamUrl: (runId: string, after: number) => string;
  health?: () => Promise<string>;
}

export function useAgentChat(
  api: AgentChatApi,
  { enabled = true, onUiAction }: { enabled?: boolean; onUiAction?: (action: UiAction) => void } = {},
) {
  const token = useAuthStore((s) => s.token);
  const [sessions, setSessions] = useState<Record<string, unknown>[]>([]);
  const [activeId, setActiveId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMsg[]>([]);
  const [tools, setTools] = useState<ToolStep[]>([]);
  const [health, setHealth] = useState<string>('n/a');
  const [streaming, setStreaming] = useState(false);
  const [ready, setReady] = useState(false);
  const [conflict, setConflict] = useState<SendConflict | null>(null);
  const historyRequest = useRef(0);

  const resolving = useRef(false);

  const sub = useMemo(() => createRunSubscription(), []);
  useEffect(() => () => sub.close(), [sub]);

  const apiRef = useRef(api);
  apiRef.current = api;
  const tokenRef = useRef(token);
  tokenRef.current = token;

  const onUiActionRef = useRef(onUiAction);
  onUiActionRef.current = onUiAction;

  const [notice, setNotice] = useState<{ text: string } | null>(null);
  const addNotice = useCallback((text: string) => {

    setNotice({ text });
  }, []);

  const [runFailed, setRunFailed] = useState(false);

  const makeOnEvent = useCallback((targetId: string, lease: Lease) => {

    const ended = { current: false };
    const dispatch = (ev: SsePayload) => {
      if (ended.current) return;
      if (ev.meta?.run_id) lease.setRunId(ev.meta.run_id);
      if (ev.is_end) { ended.current = true; lease.setRunId(null); return; }
      const c = ev.content ?? {};

      switch (ev.type) {
        case 'thinking':

          if (c.text) setMessages((m) => m.map((x) => (x.id === targetId ? { ...x, thinking: (x.thinking ?? '') + c.text! } : x)));
          break;
        case 'answer':
          if (c.text) setMessages((m) => m.map((x) => (x.id === targetId ? { ...x, content: x.content + c.text! } : x)));
          break;
        case 'function_call':
          if (!c.name) break;

          if (c.state === 'end') {
            const failed = c.result === 'error';
            setTools((ts) => ts.map((t) => (t.name === c.name ? { ...t, status: failed ? 'error' : 'done', message: c.message } : t)));
          }
          else if (c.state === 'start') setTools((ts) => (ts.some((t) => t.name === c.name) ? ts : [...ts, { name: c.name!, status: 'running', message: c.message }]));
          break;
        case 'status':

          if (c.state === 'error' && c.message) {
            setMessages((m) => m.map((x) => (x.id === targetId ? { ...x, content: `${x.content}${x.content ? '\n\n' : ''}${c.message}` } : x)));
          } else if (c.state === 'warning') {

            addNotice(c.message || '(部分实时内容已过期，完整回答见历史)');
          }
          break;
        case 'ui_action': {

          const m = ev.meta ?? {};
          if (m.replayed) break;

          if (typeof m.action !== 'string') break;
          onUiActionRef.current?.({
            action: m.action,
            params: m.params ?? {},
            path: typeof m.path === 'string' ? m.path : undefined,
            label: typeof m.label === 'string' ? m.label : undefined,
          });
          break;
        }
        default:

          break;
      }
    };

    const onEvent = (data: string) => {
      const ev = parseEvent(data);
      if (ev) dispatch(ev);
    };
    return { ended, onEvent, dispatch };
  }, [addNotice]);

  const sessionsRequest = useRef(0);
  const refreshSessions = useCallback(() => {
    const request = ++sessionsRequest.current;
    return apiRef.current.listSessions()
      .then((list) => {
        const normalized = list.map((s) => ({ ...s, id: (s as { session_id?: unknown }).session_id ?? (s as { id?: unknown }).id }));
        if (request === sessionsRequest.current) setSessions(normalized);
        return normalized;
      })
      .catch(() => []);
  }, []);

  const loadHistory = useCallback(async (id: string) => {
    const request = ++historyRequest.current;
    setReady(false);
    const h = await apiRef.current.history(id).catch(() => []);
    if (request !== historyRequest.current) return false;
    setMessages((h as Array<{ role?: string; content?: string }>).map((m) => ({ id: nextId(), role: m.role === 'user' ? 'user' : 'assistant', content: String(m.content ?? '') })));
    return true;
  }, []);

  const replayRun = useCallback(async (runIdNow: string, lease: Lease) => {

    const assistantId = nextId();
    setMessages((m) => [...m, { id: assistantId, role: 'assistant', content: '' }]);
    lease.setRunId(runIdNow);
    setStreaming(true);

    let frames = 0;
    const { ended, dispatch } = makeOnEvent(assistantId, lease);

    let truncated = false;
    try {

      for (let attempt = 0; attempt < 2; attempt += 1) {
        try {
          await streamSseWithAuth({ url: apiRef.current.runStreamUrl(runIdNow, frames), method: 'GET', token: tokenRef.current, signal: lease.signal, onEvent: (data) => {
            if (!lease.isCurrent()) return;
            const ev = parseEvent(data);
            if (!ev) return;
            frames += 1;

            if (ev.type === 'status' && ev.content?.state === 'warning') truncated = true;
            dispatch(ev);
          } });
        } catch (err) {
          if (err instanceof SseAbortError) {

            lease.ifCurrent(() => setMessages((m) => m.filter((x) => !(x.id === assistantId && !x.content))));
            return;
          }
          const unauthorized = err instanceof SseError && (err.status === 401 || err.status === 403);
          lease.ifCurrent(() => addNotice(unauthorized ? '(未认证或无权限，请重新登录)' : '(流式中断，请重试)'));
          return;
        }
        if (lease.signal.aborted || ended.current || truncated) return;
      }
    } finally {

      lease.ifCurrent(() => {
        lease.setRunId(null);
        setStreaming(false);
        void refreshSessions();
      });
    }
  }, [makeOnEvent, addNotice, refreshSessions]);

  const select = useCallback(async (id: string) => {
    setActiveId(id);
    setRunFailed(false);

    setConflict(null);

    sub.close();
    const lease = sub.open();

    setStreaming(false);

    setTools([]);
    if (!(await loadHistory(id))) return;
    setReady(true);

    const state = await apiRef.current.sessionRun(id).catch((err: unknown) => {
      if ((err as { status?: number } | null)?.status !== 404 && lease.isCurrent()) {
        addNotice('(无法确认回答状态，请刷新)');
      }
      return null;
    });
    if (!lease.isCurrent() || !state) return;
    if (state.status === 'failed') {

      lease.ifCurrent(() => setRunFailed(true));
      return;
    }
    if (state.status !== 'running' || !state.run_id) return;

    void replayRun(state.run_id, lease);
  }, [loadHistory, replayRun, addNotice, sub]);
  const create = useCallback(async () => {
    setReady(false);
    const s = await apiRef.current.createSession();
    await refreshSessions();
    const id = String((s as { session_id?: unknown })?.session_id ?? (s as { id?: unknown })?.id ?? '');
    await select(id);
  }, [refreshSessions, select]);

  useEffect(() => {
    if (!enabled) return;
    if (apiRef.current.health) apiRef.current.health().then((h) => setHealth(typeof h === 'string' ? h : String((h as { status?: unknown })?.status ?? 'n/a'))).catch(() => setHealth('unavailable'));

    void (async () => {
      const list = await refreshSessions();
      if (list.length > 0) await select(String(list[0].id));
      else await create();
    })().catch(() => {});
  }, [enabled, refreshSessions, select, create]);
  const remove = useCallback(async (id: string) => {
    await apiRef.current.deleteSession(id).catch(() => {});
    if (id === activeId) {
      historyRequest.current += 1;
      setActiveId(null);
      setMessages([]);

      const list = await refreshSessions();
      if (list.length > 0) await select(String(list[0].id));
      else await create();
    } else {
      refreshSessions();
    }
  }, [activeId, refreshSessions, select, create]);

  const send = useCallback(async (text: string) => {
    if (!ready || !text.trim() || streaming) return;
    setConflict(null);
    let sessionId = activeId;

    if (!sessionId) {
      const s = await apiRef.current.createSession();
      sessionId = String((s as { session_id?: unknown })?.session_id ?? (s as { id?: unknown })?.id ?? '');
      if (sessionId) { setActiveId(sessionId); refreshSessions(); }
    }
    const userMsg: ChatMsg = { id: nextId(), role: 'user', content: text };
    setMessages((m) => [...m, userMsg]);
    const assistantId = nextId();
    setMessages((m) => [...m, { id: assistantId, role: 'assistant', content: '' }]);
    setTools([]);

    setRunFailed(false);
    setStreaming(true);
    const lease = sub.open();
    const { onEvent } = makeOnEvent(assistantId, lease);
    try {
      await streamSseWithAuth({ url: apiRef.current.streamUrl, body: apiRef.current.streamBody(text, sessionId || undefined), token, signal: lease.signal, onEvent });
    } catch (err) {
      const rejected = asRunConflict(err);
      if (rejected) {

        setMessages((m) => m.filter((x) => x.id !== userMsg.id && x.id !== assistantId));
        setConflict({ ...rejected, text });
      }

      else if (!(err instanceof SseAbortError)) {
        const unauthorized = err instanceof SseError && (err.status === 401 || err.status === 403);
        const notice = unauthorized ? '(未认证或无权限，请重新登录)' : '(流式中断，请重试)';
        setMessages((m) => m.map((x) => (x.id === assistantId && !x.content ? { ...x, content: notice } : x)));
      }
    }

    finally {
      lease.ifCurrent(() => { lease.setRunId(null); setStreaming(false); });
      void refreshSessions();
    }
  }, [token, activeId, streaming, ready, refreshSessions, makeOnEvent, sub]);

  const stop = useCallback(async () => {
    const id = sub.current()?.getRunId() ?? null;
    if (id) {
      try { await apiRef.current.stopRun(id); }
      catch (err) { console.warn('[useAgentChat] 停 run 失败，仍断开本地连接', id, err); }
    }
    sub.close();
  }, [sub]);

  const resolveConflict = useCallback(async (choice: ConflictChoice) => {
    if (resolving.current) return;
    const current = conflict;
    if (!current) return;
    resolving.current = true;
    try {
      if (choice !== 'interrupt' || !current.activeRunId) { setConflict(null); return; }

      if (current.error) setConflict({ ...current, error: undefined });
      try { await apiRef.current.stopRun(current.activeRunId); }
      catch (err) {

        console.warn('[useAgentChat] 停活跃 run 失败，保留冲突面板', current.activeRunId, err);
        setConflict({ ...current, error: STOP_FAILED });
        return;
      }
      setConflict(null);

      void send(current.text);
    } finally {
      resolving.current = false;
    }
  }, [conflict, send]);

  return { messages, sessions, activeId, health, streaming, ready, tools, conflict, notice, runFailed, send, stop, select, create, remove, resolveConflict };
}
