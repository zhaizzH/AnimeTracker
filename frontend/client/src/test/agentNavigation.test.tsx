import { act, renderHook } from '@testing-library/react';
import { MemoryRouter, useLocation } from 'react-router-dom';
import { beforeEach, describe, expect, it } from 'vitest';
import type { ReactNode } from 'react';
import {
  clearNavHint,
  consumeAgentNavigation,
  useAgentNavigation,
  useNavHint,
} from '@/components/agentNavigation';

const wrapper = ({ children }: { children: ReactNode }) => (
  <MemoryRouter initialEntries={['/']}>{children}</MemoryRouter>
);

function useHarness() {
  const navigateAsAgent = useAgentNavigation();
  const { pathname } = useLocation();
  const hint = useNavHint();
  return { navigateAsAgent, pathname, hint };
}

// 模块级单例：清掉上一条用例的标记与提示，否则否定断言读到的是残留值
beforeEach(() => {
  consumeAgentNavigation();
  clearNavHint();
});

describe('useAgentNavigation', () => {
  it('一次调用完成标记、跳转与提示', () => {
    const { result } = renderHook(useHarness, { wrapper });

    act(() => result.current.navigateAsAgent('/schedule', '日程'));

    expect(result.current.pathname).toBe('/schedule');
    expect(result.current.hint).toBe('日程');
    // 标记是一次性的，且必须真的立过：立没立只有消费一次才知道
    expect(consumeAgentNavigation()).toBe(true);
    expect(consumeAgentNavigation()).toBe(false);
  });

  it('没有 label 时只跳转，不产生提示', () => {
    const { result } = renderHook(useHarness, { wrapper });

    act(() => result.current.navigateAsAgent('/anime'));

    expect(result.current.pathname).toBe('/anime');
    expect(result.current.hint).toBeNull();
    expect(consumeAgentNavigation()).toBe(true);
  });
});
