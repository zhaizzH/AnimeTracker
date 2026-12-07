import { useAuthStore, type AuthStatus } from '../store/auth';
import { retryBootstrapAuth } from '../auth/coordinator';

export type { AuthStatus };

export function useAuthStatus(): { status: AuthStatus; retry: () => void } {
  const status = useAuthStore((state) => state.status);
  return { status, retry: () => void retryBootstrapAuth() };
}
