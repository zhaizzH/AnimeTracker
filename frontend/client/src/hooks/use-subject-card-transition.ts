import { useCallback, useMemo } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { subjectsApi, type SubjectCardTransition } from '@shared';

/**
 * 卡片 → 详情的过渡策略：hover 时预取详情 chunk 与数据，点击时用缓存命中与否决定是否做视图过渡。
 *
 * 为什么不用 `<Link prefetch>`：它走 PrefetchPageLinks → useFrameworkContext，只在
 * HydratedRouter（framework 模式）下存在；本项目是 createBrowserRouter + RouterProvider
 * （data 模式，没有 FrameworkContext），调用即抛错。
 */
export function useSubjectCardTransition(): SubjectCardTransition {
  const queryClient = useQueryClient();

  const prefetch = useCallback((id: string) => {
    // chunk 预取消掉 Suspense 骨架，数据预取消掉 isLoading 骨架；缺任一，过渡都会截到骨架。
    void import('@/pages/SubjectDetail');
    void queryClient.prefetchQuery({
      queryKey: ['subject', id],
      queryFn: () => subjectsApi.detail(id),
      staleTime: 30_000,
    });
  }, [queryClient]);

  // 数据不在缓存时不发过渡：flushSync 会把骨架屏渲染进过渡，动画反而更卡。
  const canAnimate = useCallback(
    (id: string) => queryClient.getQueryData(['subject', id]) !== undefined,
    [queryClient],
  );

  return useMemo(() => ({ prefetch, canAnimate }), [prefetch, canAnimate]);
}
