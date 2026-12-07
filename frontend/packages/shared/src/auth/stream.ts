import { refreshWithLock } from './coordinator';
import { useAuthStore } from '../store/auth';
import { SseError, streamSse, type StreamOptions } from '../sse';

export async function streamSseWithAuth(options: StreamOptions): Promise<void> {
  try {
    return await streamSse(options);
  } catch (err) {
    if (!(err instanceof SseError) || err.status !== 401) throw err;
    const refreshed = await refreshWithLock();
    if (!refreshed) throw err;

    try {
      return await streamSse({ ...options, token: useAuthStore.getState().token });
    } catch (retryErr) {

      if (retryErr instanceof SseError && retryErr.status === 401) {
        useAuthStore.getState().setUnauthenticated();
      }
      throw retryErr;
    }
  }
}
