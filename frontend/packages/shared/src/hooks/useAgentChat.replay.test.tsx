import { act, renderHook, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import { type AgentChatApi, useAgentChat } from './useAgentChat';
import { SseAbortError, SseError } from '../sse';

const notFound = () => Object.assign(new Error('404'), { status: 404 });

const streamSseMock = vi.hoisted(() => vi.fn());
vi.mock('../auth/stream', () => ({ streamSseWithAuth: streamSseMock }));

vi.mock('../sse', async () => {
  const actual = await vi.importActual<typeof import('../sse')>('../sse');
  return {
    ...actual,
    streamSse: () => { throw new Error('hook 不得直接调用 streamSse，必须走 streamSseWithAuth'); },
  };
});

type OnEvent = (data: string) => void;

const HISTORY = [
  { role: 'user', content: '你好' },
  { role: 'assistant', content: '历史正文' },
];

const createApi = (runStatus?: { run_id: string; status: string }): AgentChatApi => ({
  listSessions: vi.fn().mockResolvedValue([{ session_id: 'session-1' }, { session_id: 'session-2' }]),
  createSession: vi.fn().mockResolvedValue({ session_id: 'session-1' }),
  history: vi.fn().mockResolvedValue(HISTORY),
  deleteSession: vi.fn().mockResolvedValue(undefined),
  streamBody: vi.fn().mockReturnValue({}),
  streamUrl: '/agent/stream',
  sessionRun: runStatus ? vi.fn().mockResolvedValue(runStatus) : vi.fn().mockRejectedValue(notFound()),
  stopRun: vi.fn().mockResolvedValue(undefined),
  runStreamUrl: (id: string, after: number) => `/agent/runs/${id}/stream?after=${after}`,
  health: vi.fn().mockResolvedValue('ok'),
});

const answer = (text: string) => JSON.stringify({ type: 'answer', content: { text } });
const toolStart = (name: string) => JSON.stringify({ type: 'function_call', content: { name, state: 'start' } });
const end = () => JSON.stringify({ content: {}, is_end: true });

async function setup(api: AgentChatApi, options?: Parameters<typeof useAgentChat>[1]) {
  const fed: OnEvent[] = [];
  const ends: (() => void)[] = [];
  streamSseMock.mockImplementation((opts: { onEvent: OnEvent }) => {
    fed.push(opts.onEvent);
    return new Promise<void>((resolve) => { ends.push(() => resolve()); });
  });
  const { result, unmount } = renderHook(() => useAgentChat(api, options));
  await waitFor(() => expect(result.current.ready).toBe(true));
  const feed = (data: string, index = 0) => act(() => { fed[index](data); });

  const finish = (index = 0) => act(() => { ends[index](); });
  const assistants = () => result.current.messages.filter((m) => m.role === 'assistant');
  return { api, result, unmount, feed, finish, assistants, fed };
}

beforeEach(() => {
  streamSseMock.mockReset();
});

describe('useAgentChat 刷新/切会话回放', () => {
  it('status=running 时以 GET + after=0 订阅，新建气泡而不是复用历史气泡', async () => {
    const api = createApi({ run_id: 'run-1', status: 'running' });
    const { feed, assistants } = await setup(api);

    await waitFor(() => expect(streamSseMock).toHaveBeenCalledTimes(1));
    const opts = streamSseMock.mock.calls[0][0] as { url: string; method?: string; body?: unknown };
    expect(opts.url).toBe('/agent/runs/run-1/stream?after=0');
    expect(opts.method).toBe('GET');
    expect(opts.body).toBeUndefined();

    feed(answer('历史正文'));
    feed(answer('继续生成'));

    const list = assistants();
    expect(list).toHaveLength(2);
    expect(list[0].content).toBe('历史正文');
    expect(list[1].content).toBe('历史正文继续生成');
  });

  it('游标是已收到的事件帧数：长文本帧与短文本帧都只推进 1', async () => {
    const api = createApi({ run_id: 'run-1', status: 'running' });
    const { feed, finish } = await setup(api);

    await waitFor(() => expect(streamSseMock).toHaveBeenCalledTimes(1));
    feed(answer('很长'.repeat(500)));

    finish(0);
    await waitFor(() => expect(streamSseMock).toHaveBeenCalledTimes(2));
    expect((streamSseMock.mock.calls[1][0] as { url: string }).url).toBe('/agent/runs/run-1/stream?after=1');

    finish(1);
    await act(async () => { await Promise.resolve(); });
    expect(streamSseMock).toHaveBeenCalledTimes(2);
  });

  it('两帧增量后游标为 2：短帧与长帧各只推进 1', async () => {
    const api = createApi({ run_id: 'run-1', status: 'running' });
    const { feed, finish } = await setup(api);
    await waitFor(() => expect(streamSseMock).toHaveBeenCalledTimes(1));

    feed(answer('a'.repeat(1000)));
    feed(answer('b'));
    finish(0);
    await waitFor(() => expect(streamSseMock).toHaveBeenCalledTimes(2));
    expect((streamSseMock.mock.calls[1][0] as { url: string }).url).toBe('/agent/runs/run-1/stream?after=2');
  });

  it('带 replayed 标记的 ui_action 在回放中不执行，正文照旧累加', async () => {
    const onUiAction = vi.fn();
    const api = createApi({ run_id: 'run-1', status: 'running' });
    const { feed, assistants } = await setup(api, { onUiAction });

    await waitFor(() => expect(streamSseMock).toHaveBeenCalledTimes(1));

    feed(answer('正文'));
    feed(JSON.stringify({
      type: 'ui_action',
      content: {},
      meta: { action: 'open_anime_index', params: { year: 2022 }, path: '/anime?year=2022', replayed: true },
    }));
    feed(answer('继续'));

    expect(assistants().at(-1)?.content).toBe('正文继续');
    expect(onUiAction).not.toHaveBeenCalled();
  });

  it('回放与实时共用同一把 is_end 锁：结束后到达的帧不再累积', async () => {
    const api = createApi({ run_id: 'run-1', status: 'running' });
    const { feed, assistants } = await setup(api);

    await waitFor(() => expect(streamSseMock).toHaveBeenCalledTimes(1));
    feed(answer('前半'));
    feed(end());
    feed(answer('脏帧'));

    expect(assistants().at(-1)?.content).toBe('前半');
  });

  it('回放收到 status/warning 时提示实时内容已过期', async () => {
    const api = createApi({ run_id: 'run-1', status: 'running' });
    const { feed, result } = await setup(api);

    await waitFor(() => expect(streamSseMock).toHaveBeenCalledTimes(1));
    feed(JSON.stringify({ type: 'status', content: { state: 'warning', message: '缓冲已截断-独特标记' } }));

    expect(result.current.notice?.text).toContain('缓冲已截断-独特标记');
    expect(result.current.messages.some((m) => m.content.includes('缓冲已截断-独特标记'))).toBe(false);

    expect(streamSseMock).toHaveBeenCalledTimes(1);
  });

  it('status=failed 不订阅，读历史并提示上次回答未完成', async () => {
    const api = createApi({ run_id: 'run-1', status: 'failed' });
    const { result } = await setup(api);

    await waitFor(() => expect(result.current.runFailed).toBe(true));
    expect(streamSseMock).not.toHaveBeenCalled();

    expect(result.current.messages).toHaveLength(2);
  });

  it('切到没有 run 的会话后收掉「上次回答未完成」横幅', async () => {
    const api = createApi({ run_id: 'run-1', status: 'failed' });
    vi.mocked(api.sessionRun).mockImplementation((id: string) =>
      id === 'session-1' ? Promise.resolve({ run_id: 'run-1', status: 'failed' }) : Promise.reject(notFound()));
    const { result } = await setup(api);
    await waitFor(() => expect(result.current.runFailed).toBe(true));

    await act(async () => { await result.current.select('session-2'); });

    expect(result.current.runFailed).toBe(false);
  });

  it('发新消息时收起横幅：上一条 failed run 不再是最近一条', async () => {
    const api = createApi({ run_id: 'run-1', status: 'failed' });
    const { result, fed } = await setup(api);
    await waitFor(() => expect(result.current.runFailed).toBe(true));

    act(() => { void result.current.send('新问题'); });
    await waitFor(() => expect(fed.length).toBe(1));

    expect(result.current.runFailed).toBe(false);
  });

  it.each(['done', 'cancelled'])('status=%s 不订阅也不提示', async (status) => {
    const api = createApi({ run_id: 'run-1', status });
    const { result } = await setup(api);

    await waitFor(() => expect(result.current.ready).toBe(true));
    expect(api.sessionRun).toHaveBeenCalledWith('session-1');
    expect(streamSseMock).not.toHaveBeenCalled();
    expect(result.current.messages).toHaveLength(2);
  });

  it('切会话取消在途回放，旧 run 的帧不写进新会话', async () => {
    const api = createApi({ run_id: 'run-1', status: 'running' });

    vi.mocked(api.sessionRun).mockImplementation((id: string) =>
      id === 'session-1' ? Promise.resolve({ run_id: 'run-1', status: 'running' }) : Promise.reject(notFound()));
    const { result, fed } = await setup(api);
    await waitFor(() => expect(streamSseMock).toHaveBeenCalledTimes(1));
    const signal = (streamSseMock.mock.calls[0][0] as { signal?: AbortSignal }).signal!;

    await act(async () => { await result.current.select('session-2'); });

    expect(signal.aborted).toBe(true);

    act(() => { fed[0](answer('旧 run 的脏帧')); });
    expect(result.current.messages.map((m) => m.content)).toEqual(['你好', '历史正文']);
    expect(result.current.streaming).toBe(false);

    act(() => { fed[0](toolStart('search_subjects')); });
    expect(result.current.tools).toEqual([]);
  });

  it('回放中途主动停止会先 stopRun 再 abort', async () => {
    const api = createApi({ run_id: 'run-1', status: 'running' });
    const { result } = await setup(api);
    await waitFor(() => expect(streamSseMock).toHaveBeenCalledTimes(1));
    const signal = (streamSseMock.mock.calls[0][0] as { signal?: AbortSignal }).signal!;

    await act(async () => { await result.current.stop(); });

    expect(api.stopRun).toHaveBeenCalledWith('run-1');
    expect(signal.aborted).toBe(true);
  });

  it('回放中主动停止保留已生成正文，只收掉空气泡', async () => {
    const api = createApi({ run_id: 'run-1', status: 'running' });
    const fed: OnEvent[] = [];

    streamSseMock.mockImplementation((opts: { onEvent: OnEvent; signal?: AbortSignal }) => {
      fed.push(opts.onEvent);
      return new Promise<void>((_, reject) => {
        opts.signal?.addEventListener('abort', () => reject(new SseAbortError()));
      });
    });
    const { result } = renderHook(() => useAgentChat(api));
    await waitFor(() => expect(result.current.ready).toBe(true));
    await waitFor(() => expect(fed.length).toBe(1));

    act(() => { fed[0](answer('已经生成的半截答案')); });
    await act(async () => { await result.current.stop(); });

    const list = result.current.messages.filter((m) => m.role === 'assistant');
    expect(list).toHaveLength(2);
    expect(list[1].content).toBe('已经生成的半截答案');
  });

  it('旧 send 的 finally 不会清掉回放刚接管的 streaming 与 run_id', async () => {
    const api = createApi({ run_id: 'run-1', status: 'running' });

    vi.mocked(api.sessionRun).mockImplementation((id: string) =>
      id === 'session-2' ? Promise.resolve({ run_id: 'run-1', status: 'running' }) : Promise.reject(notFound()));
    const fed: OnEvent[] = [];
    const ends: (() => void)[] = [];
    streamSseMock.mockImplementation((opts: { onEvent: OnEvent }) => {
      fed.push(opts.onEvent);
      return new Promise<void>((resolve) => { ends.push(() => resolve()); });
    });
    const { result } = renderHook(() => useAgentChat(api));
    await waitFor(() => expect(result.current.ready).toBe(true));

    act(() => { void result.current.send('问题'); });
    await waitFor(() => expect(fed.length).toBe(1));
    await act(async () => { await result.current.select('session-2'); });
    await waitFor(() => expect(fed.length).toBe(2));

    await act(async () => { ends[0](); await Promise.resolve(); });

    expect(result.current.streaming).toBe(true);
    await act(async () => { await result.current.stop(); });
    expect(api.stopRun).toHaveBeenCalledWith('run-1');
  });

  it('回放被 abort 时不写中断文案、不留空气泡', async () => {
    const api = createApi({ run_id: 'run-1', status: 'running' });
    streamSseMock.mockImplementation(() => Promise.reject(new SseAbortError()));
    const { result } = renderHook(() => useAgentChat(api));
    await waitFor(() => expect(result.current.ready).toBe(true));

    await waitFor(() => expect(result.current.streaming).toBe(false));
    expect(result.current.messages.map((m) => m.content)).toEqual(['你好', '历史正文']);
  });

  it('并发刷新会话列表时，旧的慢响应不会覆盖新的结果', async () => {
    const api = createApi();
    let resolveSlow: (v: Record<string, unknown>[]) => void = () => {};
    let call = 0;

    vi.mocked(api.listSessions).mockImplementation(() => {
      call += 1;
      if (call === 1) return new Promise((resolve) => { resolveSlow = resolve as (v: Record<string, unknown>[]) => void; });
      return Promise.resolve([{ session_id: 'new' }]);
    });

    const { result } = renderHook(() => useAgentChat(api));

    await act(async () => { await result.current.remove('other'); });
    await waitFor(() => expect(result.current.sessions.map((s) => s.id)).toEqual(['new']));

    await act(async () => { resolveSlow([{ session_id: 'old' }]); await Promise.resolve(); });

    expect(result.current.sessions.map((s) => s.id)).toEqual(['new']);
  });

  it('回放订阅被 401 拒绝时给「未认证」提示，而不是通用中断文案', async () => {
    const api = createApi({ run_id: 'run-1', status: 'running' });
    streamSseMock.mockImplementation(() => Promise.reject(new SseError('401', { status: 401 })));
    const { result } = renderHook(() => useAgentChat(api));

    await waitFor(() => expect(result.current.notice?.text).toBe('(未认证或无权限，请重新登录)'));
  });
});
