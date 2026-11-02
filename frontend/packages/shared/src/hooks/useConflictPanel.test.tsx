import { act, renderHook } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import { useConflictPanel } from './useConflictPanel';
import type { SendConflict } from './useAgentChat';

/** 后端字段缺失时 capabilities 为 null（「不知道」），空数组才是「明确不允许」。 */
const conflict = (over: Partial<SendConflict> = {}): SendConflict => ({
  activeRunId: 'run-1',
  status: 'running',
  capabilities: ['interrupt'],
  text: '把这部番标成看过',
  ...over,
});

type Args = Parameters<typeof useConflictPanel>[0];

function setup(over: Partial<Args> = {}) {
  const args: Args = {
    conflict: null,
    resolveConflict: vi.fn(),
    canSend: true,
    onRefill: vi.fn(),
    onClearInput: vi.fn(),
    ...over,
  };
  const { result, rerender } = renderHook((props: Args) => useConflictPanel(props), { initialProps: args });
  const update = (next: Partial<Args>) => {
    const merged = { ...args, ...next };
    rerender(merged);
    return merged;
  };
  return { args, result, update };
}

describe('useConflictPanel · interruptBlocked', () => {
  it('capabilities 为 null 时是「不知道」，不禁用', () => {
    const { result } = setup({ conflict: conflict({ capabilities: null }) });
    expect(result.current.interruptBlocked).toBe(false);
  });

  it('capabilities 明确含 interrupt 时不禁用', () => {
    const { result } = setup({ conflict: conflict({ capabilities: ['interrupt'] }) });
    expect(result.current.interruptBlocked).toBe(false);
  });

  it('capabilities 是空数组时明确不允许，禁用', () => {
    const { result } = setup({ conflict: conflict({ capabilities: [] }) });
    expect(result.current.interruptBlocked).toBe(true);
  });
});

describe('useConflictPanel · canSubmit', () => {
  it('canSend 为 false 时即便有文本也不能提交', () => {
    const { result } = setup({ canSend: false });
    expect(result.current.canSubmit(true)).toBe(false);
  });

  it('没有文本时不能提交', () => {
    const { result } = setup();
    expect(result.current.canSubmit(false)).toBe(false);
  });

  it('canSend 且有文本时可以提交', () => {
    const { result } = setup();
    expect(result.current.canSubmit(true)).toBe(true);
  });

  it('冲突面板未处理完时不能提交（否则会连环 409）', () => {
    const { result } = setup({ conflict: conflict() });
    expect(result.current.canSubmit(true)).toBe(false);
  });
});

describe('useConflictPanel · choose', () => {
  it('interrupt 清空输入框（原文已重发）并交出选择', () => {
    const { args, result } = setup();
    act(() => result.current.choose('interrupt'));
    expect(args.onClearInput).toHaveBeenCalledTimes(1);
    expect(args.resolveConflict).toHaveBeenCalledWith('interrupt');
  });

  it('wait 与 cancel 不清空输入框（原文要留给用户）', () => {
    const { args, result } = setup();
    act(() => result.current.choose('wait'));
    act(() => result.current.choose('cancel'));
    expect(args.onClearInput).not.toHaveBeenCalled();
    expect(args.resolveConflict).toHaveBeenNthCalledWith(1, 'wait');
    expect(args.resolveConflict).toHaveBeenNthCalledWith(2, 'cancel');
  });
});

describe('useConflictPanel · 原文回填', () => {
  it('新一次冲突出现时把原文交回输入框', () => {
    const { args, update } = setup();
    update({ conflict: conflict() });
    expect(args.onRefill).toHaveBeenCalledTimes(1);
    expect(args.onRefill).toHaveBeenCalledWith('把这部番标成看过');
  });

  it('同一次冲突里出现 error（停 run 失败）不再回填，避免覆盖用户正在编辑的内容', () => {
    const { args, update } = setup();
    update({ conflict: conflict() });
    update({ conflict: conflict({ error: '无法打断当前回答，请稍后重试' }) });
    expect(args.onRefill).toHaveBeenCalledTimes(1);
  });

  it('原文已重发后再次冲突（新回合）会再回填一次', () => {
    const { args, update } = setup();
    update({ conflict: conflict() });
    update({ conflict: null });
    update({ conflict: conflict() });
    expect(args.onRefill).toHaveBeenCalledTimes(2);  });

  it('带着 error 首次出现的冲突不回填', () => {
    const { args, update } = setup();
    update({ conflict: conflict({ error: '无法打断当前回答，请稍后重试' }) });
    expect(args.onRefill).not.toHaveBeenCalled();
  });
});
