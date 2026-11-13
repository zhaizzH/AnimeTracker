import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import type { ReactNode } from 'react';
import { SubjectCard } from '@shared';
import type { SubjectListItem } from '@shared';
import { SubjectGrid } from '@/components/SubjectGrid';
import SubjectDetail from '@/pages/SubjectDetail';

const detail = vi.hoisted(() => vi.fn().mockResolvedValue({}));
const episodes = vi.hoisted(() => vi.fn().mockResolvedValue([]));
vi.mock('@shared', async (importOriginal) => {
  const actual = await importOriginal<typeof import('@shared')>();
  return { ...actual, subjectsApi: { ...actual.subjectsApi, detail, episodes } };
});

const subject: SubjectListItem = {
  id: '42', name: 'Bocchi', nameCn: '波奇', image: 'https://img.test/42.jpg',
  score: 8.3, rank: 3, eps: 12, airDate: '2024-01-07', type: 1, airWeekday: 5, collectionTotal: 100,
};

const restores: Array<() => void> = [];
/** 登记桩的还原动作，统一在 afterEach 跑：用例中途抛错也不会把桩残留给下一条。 */
function onCleanup(fn: () => void) {
  restores.push(fn);
  return fn;
}

afterEach(() => {
  while (restores.length > 0) restores.pop()!();
  cleanup();
});

/** 装上 jsdom 缺的 startViewTransition，返回卸载函数。 */
function stubViewTransition() {
  const startViewTransition = vi.fn((cb: () => void) => {
    cb();
    return { finished: Promise.resolve(), ready: Promise.resolve(), updateCallbackDone: Promise.resolve(), skipTransition() {} };
  });
  Object.defineProperty(document, 'startViewTransition', { configurable: true, writable: true, value: startViewTransition });
  return onCleanup(() => { delete (document as { startViewTransition?: unknown }).startViewTransition; });
}

/** 覆盖 matchMedia，返回还原函数。 */
function stubReducedMotion(reduce: boolean) {
  const original = window.matchMedia;
  window.matchMedia = ((query: string) => ({ matches: reduce && query.includes('reduce'), media: query, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {}, onchange: null, dispatchEvent: () => false })) as typeof window.matchMedia;
  return onCleanup(() => { window.matchMedia = original; });
}

function DetailProbe() {
  return <p>详情页</p>;
}

function renderGrid(ui: ReactNode, qc = new QueryClient({ defaultOptions: { queries: { retry: false } } })) {
  const utils = render(
    <QueryClientProvider client={qc}>
      <MemoryRouter initialEntries={['/anime']}>
        <Routes>
          <Route path="/anime" element={ui} />
          <Route path="/subject/:id" element={<DetailProbe />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  );
  return { qc, ...utils };
}

/** 卡片封面：卡片里唯一的 img。导航后节点已卸载，但引用仍可读内联样式。 */
const cover = () => screen.getByRole('img') as HTMLImageElement;

// 「导航是否真的进了 startViewTransition」不在 jsdom 验：那要复现数据路由的内部时序，
// 测的是路由库实现而不是本项目行为。它由 scripts/e2e/view-transition-smoke.mjs 在真引擎里断言。

describe('SubjectCard 视图过渡', () => {
  it('没有过渡条件时，点击卡片照常跳到详情', async () => {
    const u = userEvent.setup();
    renderGrid(<SubjectGrid items={[subject]} />);

    await u.click(screen.getByText('波奇'));

    expect(await screen.findByText('详情页')).toBeTruthy();
  });

  it('浏览器支持且详情已缓存时，跳转前给封面挂 view-transition-name', async () => {
    stubViewTransition();
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    qc.setQueryData(['subject', subject.id], { ...subject, bangumiId: 1, nsfw: false, tags: [], relations: [], createdAt: '', updatedAt: '' });
    const u = userEvent.setup();
    renderGrid(<SubjectGrid items={[subject]} />, qc);
    const img = cover();

    await u.click(screen.getByText('波奇'));

    expect(img.style.viewTransitionName).toBe('cover');
    expect(await screen.findByText('详情页')).toBeTruthy();
  });

  it('详情不在缓存时不做过渡：flushSync 会把骨架屏渲进动画', async () => {
    stubViewTransition();
    // 预取已在路上但还没回来——这正是要守的那个竞态
    detail.mockImplementation(() => new Promise(() => {}));
    const u = userEvent.setup();
    renderGrid(<SubjectGrid items={[subject]} />);
    const img = cover();

    await u.click(screen.getByText('波奇'));

    expect(img.style.viewTransitionName).toBe('');
    expect(await screen.findByText('详情页')).toBeTruthy();
    detail.mockResolvedValue({});
  });

  it('系统要求减少动效时不做过渡', async () => {
    stubViewTransition();
    stubReducedMotion(true);
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    qc.setQueryData(['subject', subject.id], { ...subject, bangumiId: 1, nsfw: false, tags: [], relations: [], createdAt: '', updatedAt: '' });
    const u = userEvent.setup();
    renderGrid(<SubjectGrid items={[subject]} />, qc);
    const img = cover();

    await u.click(screen.getByText('波奇'));

    expect(img.style.viewTransitionName).toBe('');
  });

  it('Ctrl+点击不被接管，留给浏览器开新标签页', async () => {
    stubViewTransition();
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    qc.setQueryData(['subject', subject.id], { ...subject, bangumiId: 1, nsfw: false, tags: [], relations: [], createdAt: '', updatedAt: '' });
    const u = userEvent.setup();
    renderGrid(<SubjectGrid items={[subject]} />, qc);
    const img = cover();
    // 记下链接自己的默认行为有没有被拦下来；顺手 preventDefault 阻止 jsdom 真的去导航
    let prevented: boolean | null = null;
    const spy = (event: Event) => { prevented ??= event.defaultPrevented; event.preventDefault(); };
    document.addEventListener('click', spy);

    await u.keyboard('{Control>}');
    await u.click(screen.getByText('波奇'));
    await u.keyboard('{/Control}');

    document.removeEventListener('click', spy);
    expect(prevented).toBe(false);
    expect(img.style.viewTransitionName).toBe('');
  });

  it('hover 时预取详情数据', async () => {
    const u = userEvent.setup();
    renderGrid(<SubjectGrid items={[subject]} />);

    await u.hover(screen.getByText('波奇'));

    await waitFor(() => expect(detail).toHaveBeenCalledWith(subject.id));
  });

  it('没有 transition 策略时，点击卡片照常跳到详情', async () => {
    const u = userEvent.setup();
    renderGrid(<SubjectCard subject={subject} />);

    await u.click(screen.getByText('波奇'));

    expect(await screen.findByText('详情页')).toBeTruthy();
  });

  it('卡片没有封面图时照样能点进详情（只是不发过渡）', async () => {
    const u = userEvent.setup();
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    qc.setQueryData(['subject', subject.id], { ...subject, bangumiId: 1, nsfw: false, tags: [], relations: [], createdAt: '', updatedAt: '' });
    renderGrid(<SubjectGrid items={[{ ...subject, image: null }]} />, qc);

    await u.click(screen.getByText('波奇'));

    expect(await screen.findByText('详情页')).toBeTruthy();
  });

  it('详情页封面常驻同一个过渡名，与列表侧配对', async () => {    detail.mockResolvedValue({
      ...subject, bangumiId: 1, nsfw: false, tags: [], relations: [], summary: '简介',
      createdAt: '2024-01-01T00:00:00', updatedAt: '2024-01-01T00:00:00',
    });
    const qc = new QueryClient({ defaultOptions: { queries: { retry: false } } });
    render(
      <QueryClientProvider client={qc}>
        <MemoryRouter initialEntries={['/subject/42']}>
          <Routes>
            <Route path="/subject/:id" element={<SubjectDetail />} />
          </Routes>
        </MemoryRouter>
      </QueryClientProvider>,
    );

    const coverImg = await screen.findByAltText('波奇');
    expect((coverImg as HTMLImageElement).style.viewTransitionName).toBe('cover');
  });
});
