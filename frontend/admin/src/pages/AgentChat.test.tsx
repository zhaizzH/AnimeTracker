import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import AgentChat from './AgentChat';

type ChatState = {
  messages: { id: string; role: 'user' | 'assistant'; content: string; thinking?: string }[];
  sessions: Record<string, unknown>[];
  activeId: string | null;
  ready: boolean;
  streaming: boolean;
  conflict: { activeRunId: string | null; status: string | null; capabilities: string[] | null; text: string; error?: string } | null;
  notice: { text: string } | null;
  runFailed: boolean;
};

const chatState = vi.hoisted(() => ({
  current: null as ChatState | null,
}));
const send = vi.hoisted(() => vi.fn());
const stop = vi.hoisted(() => vi.fn());
const select = vi.hoisted(() => vi.fn());
const create = vi.hoisted(() => vi.fn());
const remove = vi.hoisted(() => vi.fn());
const resolveConflict = vi.hoisted(() => vi.fn().mockResolvedValue(undefined));
const toastWarning = vi.hoisted(() => vi.fn());
vi.mock('@/lib/toast', () => ({ toastWarning, toastError: vi.fn(), toastSuccess: vi.fn() }));

// 只换掉 useAgentChat 与 API 尽头：useConflictPanel 用真的——这条接缝要验的正是「规则真的连到了面板」。
vi.mock('@shared', async (importOriginal) => {
  const actual = await importOriginal<typeof import('@shared')>();
  return {
    ...actual,
    adminAgentApi: {
      chatSessions: vi.fn(), chatCreateSession: vi.fn(), chatHistory: vi.fn(),
      chatDeleteSession: vi.fn(), chatStreamBody: vi.fn(),
    },
    useAgentChat: () => ({ ...chatState.current, send, stop, select, create, remove, resolveConflict }),
  };
});

function renderChat(over: Partial<ChatState> = {}) {
  chatState.current = {
    messages: [], sessions: [], activeId: 'session-1', ready: true, streaming: false, conflict: null,
    notice: null, runFailed: false, ...over,
  };
  return render(<AgentChat />);
}

/** 后端 409 的原文：未发出的文本留在选择态里，由 UI 恢复进输入框。 */
const CONFLICT: ChatState['conflict'] = { activeRunId: 'run-active', status: 'running', capabilities: ['interrupt'], text: '被打断的问题' };

beforeEach(() => vi.clearAllMocks());
afterEach(cleanup);

describe('AgentChat', () => {
  it('notice 变成 toast，不写进消息区', () => {
    renderChat({ notice: { text: '部分实时内容已过期' } });

    expect(toastWarning).toHaveBeenCalledWith('部分实时内容已过期');
    expect(screen.queryByText('部分实时内容已过期')).toBeNull();
  });

  it('runFailed 渲染会话内横幅，且不弹 toast', () => {
    renderChat({ runFailed: true });

    expect(screen.getByRole('status').textContent).toContain('上次回答未完成');
    expect(toastWarning).not.toHaveBeenCalled();
  });

  it('消息区使用 aria-live=polite', () => {
    renderChat({ messages: [{ id: '1', role: 'user', content: '你好' }] });
    expect(document.querySelector('[aria-live="polite"]')).not.toBeNull();
  });

  it('输入为空时发送按钮禁用，输入后可发送', async () => {
    const u = userEvent.setup();
    renderChat();
    const btn = screen.getByRole('button', { name: '发送' });
    expect(btn).toBeDisabled();

    await u.type(screen.getByLabelText('输入消息'), 'hi');
    expect(btn).toBeEnabled();
    await u.click(btn);
    expect(send).toHaveBeenCalledWith('hi');
  });

  it('输入法组合中的 Enter 不发送，组合结束后的 Enter 才发送', async () => {
    const u = userEvent.setup();
    renderChat();
    const input = screen.getByLabelText('输入消息');
    await u.type(input, 'ni');

    // 中文输入法选词时的回车：isComposing 为 true，不能当作发送
    fireEvent.keyDown(input, { key: 'Enter', isComposing: true });
    expect(send).not.toHaveBeenCalled();

    fireEvent.keyDown(input, { key: 'Enter' });
    expect(send).toHaveBeenCalledWith('ni');
  });

  it('流式中禁用输入、显示停止按钮，点击调用 stop', async () => {
    const u = userEvent.setup();
    renderChat({ streaming: true });
    expect(screen.getByLabelText('输入消息')).toBeDisabled();
    const btn = screen.getByRole('button', { name: '停止' });
    await u.click(btn);
    expect(stop).toHaveBeenCalled();
  });

  it('流式期间思考过程展开，结束后自动收起', async () => {
    const { rerender } = renderChat({
      streaming: true,
      messages: [{ id: '1', role: 'assistant', content: '回答', thinking: '推理中' }],
    });
    expect(screen.getByText('推理中')).not.toBeNull();
    expect(screen.getByRole('button', { name: '思考过程' })).toHaveAttribute('aria-expanded', 'true');

    // 流式结束
    chatState.current = { ...chatState.current!, streaming: false };
    rerender(<AgentChat />);

    await waitFor(() => expect(screen.queryByText('推理中')).toBeNull());
    expect(screen.getByRole('button', { name: '思考过程' })).toHaveAttribute('aria-expanded', 'false');
  });

  it('会话列表点击切换，删除按钮 stopPropagation', async () => {
    const u = userEvent.setup();
    renderChat({
      activeId: '2',
      sessions: [{ id: 1, title: '会话一' }, { id: 2, title: '会话二' }],
    });

    await u.click(screen.getByText('会话一'));
    expect(select).toHaveBeenCalledWith('1');

    // 仅激活会话显示删除按钮；点击不应触发 select
    const del = screen.getByRole('button', { name: '删' });
    select.mockClear();
    await u.click(del);
    expect(remove).toHaveBeenCalledWith('2');
    expect(select).not.toHaveBeenCalled();
  });

  it('新建会话按钮调用 create', async () => {
    const u = userEvent.setup();
    renderChat();
    await u.click(screen.getByRole('button', { name: '新建会话' }));
    expect(create).toHaveBeenCalled();
  });

  it('409 冲突面板给出三个选项，并把未发出的文本放回输入框', async () => {
    renderChat({ conflict: CONFLICT });

    expect(screen.getByRole('group', { name: '会话已有回答在生成' })).not.toBeNull();
    expect(screen.getByRole('button', { name: '停止并发送' })).not.toBeNull();
    expect(screen.getByRole('button', { name: '等待' })).not.toBeNull();
    expect(screen.getByRole('button', { name: '取消' })).not.toBeNull();
    await waitFor(() => expect(screen.getByLabelText('输入消息')).toHaveValue('被打断的问题'));
  });

  it('缺 active_run_id 时「停止并发送」禁用，「等待」仍可点', () => {
    renderChat({ conflict: { activeRunId: null, status: 'running', capabilities: null, text: '被打断的问题' } });

    expect(screen.getByRole('button', { name: '停止并发送' })).toBeDisabled();
    expect(screen.getByRole('button', { name: '等待' })).not.toBeDisabled();
  });

  it('冲突中选停止并发送后清空输入框，选等待/取消则保留原文', async () => {
    const u = userEvent.setup();
    renderChat({ conflict: CONFLICT });
    const input = () => screen.getByLabelText('输入消息');
    await waitFor(() => expect(input()).toHaveValue('被打断的问题'));

    // 等待/取消：原文留在输入框（用户可能还要改）
    await u.click(screen.getByRole('button', { name: '等待' }));
    expect(resolveConflict).toHaveBeenLastCalledWith('wait');
    expect(input()).toHaveValue('被打断的问题');

    await u.click(screen.getByRole('button', { name: '取消' }));
    expect(resolveConflict).toHaveBeenLastCalledWith('cancel');
    expect(input()).toHaveValue('被打断的问题');

    // 停止并发送：原文已重发，输入框清空
    await u.click(screen.getByRole('button', { name: '停止并发送' }));
    expect(resolveConflict).toHaveBeenLastCalledWith('interrupt');
    await waitFor(() => expect(input()).toHaveValue(''));
  });

  it('没有会话时不发：避免静默新建会话', async () => {
    const u = userEvent.setup();
    renderChat({ activeId: null });
    await u.type(screen.getByLabelText('输入消息'), 'hi');
    expect(screen.getByRole('button', { name: '发送' })).toBeDisabled();
  });

  it('capabilities 显式为 [] 时禁用「停止并发送」并说明原因', () => {
    renderChat({ conflict: { ...CONFLICT!, capabilities: [] } });

    const btn = screen.getByRole('button', { name: '停止并发送' });
    expect(btn).toBeDisabled();
    // title 挂在外层 span：disabled 的 button 不派发 hover，提示要由 span 承载
    expect(btn.closest('span')).toHaveAttribute('title', '当前无法打断');
  });

  it('capabilities 缺失时按可用处理：缺失是「不知道」，不是「不允许」', () => {
    renderChat({ conflict: { ...CONFLICT!, capabilities: null } });

    expect(screen.getByRole('button', { name: '停止并发送' })).not.toBeDisabled();
  });

  it('停 run 失败的内联错误渲染在面板里，面板仍在', () => {
    renderChat({ conflict: { ...CONFLICT!, error: '无法打断当前回答，请稍后重试' } });

    expect(screen.getByRole('group', { name: '会话已有回答在生成' })).not.toBeNull();
    expect(screen.getByRole('alert').textContent).toContain('无法打断当前回答，请稍后重试');
  });
});
