import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, act } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import Home from '@/pages/Home';

vi.mock('@shared', async (importOriginal) => {
  const actual = await importOriginal<typeof import('@shared')>();
  return {
    ...actual,
    subjectsApi: {
      ...actual.subjectsApi,
      list: vi.fn().mockResolvedValue({ content: [], total: 0 }),
      schedule: vi.fn().mockResolvedValue({
        content: [1, 2, 3].map((i) => ({
          id: String(i), name: `anime${i}`, nameCn: null, image: '',
          score: 8, eps: 12, airWeekday: 4, collectionTotal: 100,
        })),
        total: 3, page: 1, size: 50,
      }),
    },
    useBootstrapAuth: () => {},
    useThemeStore: () => 'light',
    resolveMode: () => 'light',
  };
});

const activeTitle = () =>
  document.querySelector('[data-testid="hero-slide"][data-active="true"] [data-testid="hero-title"]')?.textContent;

const advance = async (ms: number) => {
  await act(async () => { await vi.advanceTimersByTimeAsync(ms); });
};

describe('Home hero 自动轮播', () => {
  beforeEach(() => { vi.useFakeTimers(); });
  afterEach(() => { vi.useRealTimers(); });

  it('按 1→2→3 连续切换（假计时）', async () => {
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    await act(async () => {
      render(<QueryClientProvider client={qc}><MemoryRouter><Home /></MemoryRouter></QueryClientProvider>);
    });
    await advance(100);
    expect(activeTitle()).toBe('anime1');
    await advance(5500);
    expect(activeTitle()).toBe('anime2');
    await advance(5000);
    expect(activeTitle()).toBe('anime3');
  }, 20000);
});
