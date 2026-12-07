import { useEffect } from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import type { ReactNode } from 'react';
import { toastError } from '@/lib/toast';
import { useAuthStore } from '@shared';

const returnTo = (location: ReturnType<typeof useLocation>) => location.pathname + location.search + location.hash;

export function RequireAdmin({ children }: { children: ReactNode }) {
  const status = useAuthStore((state) => state.status);
  const role = useAuthStore((state) => state.user?.role);
  const location = useLocation();
  const denied = status === 'authenticated' && role !== 'ADMIN';

  useEffect(() => {
    if (denied) toastError('无管理权限');
  }, [denied]);

  if (status === 'unauthenticated' || denied) return <Navigate to="/login" replace state={{ from: returnTo(location) }} />;
  return <>{children}</>;
}
