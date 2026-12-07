import { useCallback, useMemo } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { subjectsApi, type SubjectCardTransition } from '@shared';

export function useSubjectCardTransition(): SubjectCardTransition {
  const queryClient = useQueryClient();

  const prefetch = useCallback((id: string) => {

    void import('@/pages/SubjectDetail');
    void queryClient.prefetchQuery({
      queryKey: ['subject', id],
      queryFn: () => subjectsApi.detail(id),
      staleTime: 30_000,
    });
  }, [queryClient]);

  const canAnimate = useCallback(
    (id: string) => queryClient.getQueryData(['subject', id]) !== undefined,
    [queryClient],
  );

  return useMemo(() => ({ prefetch, canAnimate }), [prefetch, canAnimate]);
}
