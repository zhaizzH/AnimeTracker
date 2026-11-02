import { describe, expect, it, vi } from 'vitest';
import { createRunSubscription } from './runSubscription';

describe('RunSubscription · 世代', () => {
  it('open 会 abort 上一条订阅，旧 lease 不再在位', () => {
    const sub = createRunSubscription();
    const first = sub.open();
    sub.open();

    expect(first.signal.aborted).toBe(true);
    expect(first.isCurrent()).toBe(false);
  });

  it('ifCurrent 对旧 lease 不执行回调，并返回 false', () => {
    const sub = createRunSubscription();
    const first = sub.open();
    sub.open();

    const fn = vi.fn();
    expect(first.ifCurrent(fn)).toBe(false);
    expect(fn).not.toHaveBeenCalled();
  });

  it('当前 lease 的 ifCurrent 执行并返回 true', () => {
    const sub = createRunSubscription();
    const lease = sub.open();

    const fn = vi.fn();
    expect(lease.ifCurrent(fn)).toBe(true);
    expect(fn).toHaveBeenCalledTimes(1);
  });
});

describe('RunSubscription · close', () => {
  it('close 幂等：重复调用不抛错', () => {
    const sub = createRunSubscription();
    sub.open();

    expect(() => {
      sub.close();
      sub.close();
    }).not.toThrow();
    expect(sub.current()).toBeNull();
  });

  it('close 会 abort 当前订阅', () => {
    const sub = createRunSubscription();
    const lease = sub.open();
    sub.close();

    expect(lease.signal.aborted).toBe(true);
    expect(lease.isCurrent()).toBe(false);
  });

  it('close 之后重新 open 能拿到可用 lease', () => {
    const sub = createRunSubscription();
    sub.open();
    sub.close();

    const lease = sub.open();
    expect(lease.isCurrent()).toBe(true);
    expect(lease.signal.aborted).toBe(false);
  });
});

describe('RunSubscription · run 身份', () => {
  it('run 身份随新订阅清空', () => {
    const sub = createRunSubscription();
    sub.open().setRunId('run-1');
    const next = sub.open();

    expect(next.getRunId()).toBeNull();
  });

  it('旧 lease 写 run 身份不生效（迟到帧不能改身份）', () => {
    const sub = createRunSubscription();
    const first = sub.open();
    const second = sub.open();
    second.setRunId('run-2');
    first.setRunId('run-1');

    expect(sub.current()?.getRunId()).toBe('run-2');
  });

  it('旧 lease 读不到 run 身份', () => {
    const sub = createRunSubscription();
    const first = sub.open();
    first.setRunId('run-1');
    sub.open();

    expect(first.getRunId()).toBeNull();
  });

  it('close 清空 run 身份', () => {
    const sub = createRunSubscription();
    const lease = sub.open();
    lease.setRunId('run-1');
    sub.close();

    expect(lease.getRunId()).toBeNull();
  });
});
