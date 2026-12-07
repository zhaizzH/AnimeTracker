export interface StreamOptions {
  url: string;

  body?: unknown;

  method?: 'POST' | 'GET';
  token: string | null;
  signal?: AbortSignal;
  onEvent: (data: string) => void;
}

export class SseError extends Error {
  status?: number;
  contentType?: string | null;

  body?: unknown;

  constructor(
    message: string,
    options: { status?: number; contentType?: string | null; body?: unknown } = {},
  ) {
    super(message);
    this.name = 'SseError';
    this.status = options.status;
    this.contentType = options.contentType;
    this.body = options.body;
  }
}

export class SseAbortError extends Error {
  constructor() {
    super('SSE 流已取消');
    this.name = 'SseAbortError';
  }
}

function frameToData(frame: string): string {
  const lines = frame.split(/\r?\n/);
  const dataLines = lines.filter((line) => line.startsWith('data:'));
  if (dataLines.length === 0) return frame.trim();
  return dataLines.map((line) => line.slice(5).replace(/^ /, '')).join('\n');
}

function parseBody(text: string): unknown {
  if (!text) return undefined;
  try {
    return JSON.parse(text);
  } catch {
    return undefined;
  }
}

export async function streamSse({ url, body, method = 'POST', token, signal, onEvent }: StreamOptions): Promise<void> {
  try {

    const isGet = method === 'GET';
    const res = await fetch(url, {
      method,
      headers: {
        ...(isGet ? {} : { 'Content-Type': 'application/json' }),
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      ...(isGet ? {} : { body: JSON.stringify(body) }),
      signal,
    });

    if (!res.ok) {

      const detail = await res.text().catch(() => '');
      throw new SseError(`Agent 流式请求失败（${res.status}）${detail ? `：${detail.slice(0, 200)}` : ''}`, {
        status: res.status,
        contentType: res.headers.get('content-type'),
        body: parseBody(detail),
      });
    }

    const contentType = res.headers.get('content-type');
    if (!contentType?.includes('text/event-stream')) {

      throw new SseError(`Agent 流式响应不是 event-stream（Content-Type: ${contentType ?? '缺失'}）`, {
        status: res.status,
        contentType,
      });
    }

    if (!res.body) throw new SseError('Agent 流式响应缺少响应体', { status: res.status, contentType });

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buf = '';

    const drain = (flushTail: boolean) => {
      let idx: number;
      while ((idx = buf.search(/\r?\n\r?\n/)) >= 0) {
        const frame = buf.slice(0, idx);
        buf = buf.slice(idx + buf.slice(idx).match(/^\r?\n\r?\n/)![0].length);
        const data = frameToData(frame);
        if (data) onEvent(data);
      }
      if (flushTail && buf.trim()) {

        const data = frameToData(buf);
        buf = '';
        if (data) onEvent(data);
      }
    };

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buf += decoder.decode(value, { stream: true });
      drain(false);
    }
    buf += decoder.decode();
    drain(true);
  } catch (err) {

    if (signal?.aborted) throw new SseAbortError();
    if (err instanceof SseError) throw err;
    throw new SseError(err instanceof Error ? err.message : String(err));
  }
}
