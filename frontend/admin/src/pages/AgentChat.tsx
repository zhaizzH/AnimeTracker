import { useCallback, useEffect, useRef, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import { adminAgentApi, CONFLICT_COPY, useAgentChat, useConflictPanel, type ChatMsg } from '@shared';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { toastWarning } from '@/lib/toast';

function ThinkingCollapse({ text, streaming }: { text: string; streaming: boolean }) {
  const [open, setOpen] = useState(true);
  // 回答完成后自动收起；流式期间保持展开（保留 antd Collapse 版行为）
  useEffect(() => { if (!streaming) setOpen(false); }, [streaming]);
  return (
    <div className="mb-2">
      <button
        type="button"
        aria-expanded={open}
        className="text-xs text-muted-foreground underline-offset-2 hover:underline"
        onClick={() => setOpen((o) => !o)}
      >
        思考过程
      </button>
      {open && (
        <p className="mt-1 whitespace-pre-wrap text-xs text-muted-foreground">{text}</p>
      )}
    </div>
  );
}

export default function AgentChat() {
  const api = {
    listSessions: adminAgentApi.chatSessions,
    createSession: adminAgentApi.chatCreateSession,
    history: adminAgentApi.chatHistory,
    deleteSession: adminAgentApi.chatDeleteSession,
    streamBody: adminAgentApi.chatStreamBody,
    streamUrl: '/api/admin/agent/chat/stream',
    sessionRun: adminAgentApi.chatSessionRun,
    stopRun: adminAgentApi.chatStopRun,
    runStreamUrl: adminAgentApi.chatRunStreamUrl,
  };
  const { messages, sessions, activeId, ready, streaming, send, stop, select, create, remove, conflict, notice, runFailed, resolveConflict } = useAgentChat(api);
  const [input, setInput] = useState('');
  const scrollRef = useRef<HTMLDivElement>(null);
  // 一次性提示（流中断 / 内容过期 / 状态未知）弹 toast：它们是事件，不该写进会话历史。
  useEffect(() => {
    if (notice) toastWarning(notice.text);
  }, [notice]);

  useEffect(() => {
    const el = scrollRef.current;
    if (el) el.scrollTop = el.scrollHeight;
  }, [messages]);

  const onChoose = useCallback((choice: 'interrupt' | 'wait' | 'cancel') => void resolveConflict(choice), [resolveConflict]);
  const clearInput = useCallback(() => setInput(''), []);
  // 409 的三条规则（禁用判据 / 原文回填 / 守卫）都由 shared 拥有；本页只管接线与外观。
  const { interruptBlocked, canSubmit, choose } = useConflictPanel({
    conflict,
    resolveConflict: onChoose,
    canSend: ready && !!activeId && !streaming,
    onRefill: setInput,
    onClearInput: clearInput,
  });

  const submit = () => {
    if (!canSubmit(input.trim().length > 0)) return;
    send(input);
    setInput('');
  };

  const renderItem = (m: ChatMsg) => (
    <div key={m.id} className={m.role === 'user' ? 'mb-3 text-right' : 'mb-3 text-left'}>
      {m.thinking && <ThinkingCollapse text={m.thinking} streaming={streaming} />}
      <div
        className={`inline-block max-w-[80%] rounded-lg px-3 py-2 text-left ${
          m.role === 'user' ? 'bg-primary/10' : 'bg-muted'
        }`}
      >
        <ReactMarkdown>{m.content}</ReactMarkdown>
      </div>
    </div>
  );

  return (
    <div className="flex h-[calc(100vh-120px)]">
      <aside className="flex w-[240px] shrink-0 flex-col border-r">
        <Button className="m-3" onClick={create}>新建会话</Button>
        <ul className="flex-1 overflow-auto">
          {sessions.map((s: Record<string, unknown>) => {
            const id = String(s.id);
            return (
              <li
                key={id}
                className={`flex items-center gap-2 px-3 py-2 text-sm ${id === activeId ? 'bg-muted' : ''}`}
              >
                <button
                  type="button"
                  onClick={() => select(id)}
                  className="flex-1 truncate text-left hover:underline"
                >
                  {String((s as { title?: unknown }).title ?? (s as { id?: unknown }).id)}
                </button>
                {activeId === id && (
                  <Button
                    size="sm"
                    variant="destructive"
                    onClick={() => remove(id)}
                  >
                    删
                  </Button>
                )}
              </li>
            );
          })}
        </ul>
      </aside>

      <section className="flex min-w-0 flex-1 flex-col p-4">
        {runFailed && (
          <p role="status" className="mb-2 rounded-lg border bg-muted/60 px-3 py-2 text-xs text-muted-foreground">
            上次回答未完成，完整回答见历史
          </p>
        )}
        <div ref={scrollRef} className="mb-3 flex-1 overflow-auto" aria-live="polite">
          {messages.map(renderItem)}
        </div>
        {conflict && (
          <div role="group" aria-label="会话已有回答在生成" className="mb-3 flex flex-wrap items-center gap-2 rounded-lg border bg-muted/50 p-2 text-sm">
            <span className="text-muted-foreground">{CONFLICT_COPY.title}</span>
            {/* title 必须挂在外层 span：disabled 的 button 在 Chrome/Safari 不派发 hover，提示看不到。 */}
            <span title={interruptBlocked ? CONFLICT_COPY.interruptBlockedTitle : undefined}>
              <Button
                type="button"
                size="sm"
                disabled={!conflict.activeRunId || interruptBlocked}
                onClick={() => choose('interrupt')}
              >
                {CONFLICT_COPY.interrupt}
              </Button>
            </span>
            <Button type="button" size="sm" variant="outline" onClick={() => choose('wait')}>{CONFLICT_COPY.wait}</Button>
            <Button type="button" size="sm" variant="ghost" onClick={() => choose('cancel')}>{CONFLICT_COPY.cancel}</Button>
            {conflict.error && <p role="alert" className="basis-full text-destructive">{conflict.error}</p>}
          </div>
        )}
        <div className="flex w-full gap-2">
          <Input
            placeholder="输入消息…"
            aria-label="输入消息"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => { if (e.key === 'Enter' && !e.nativeEvent.isComposing) { e.preventDefault(); submit(); } }}
            disabled={!ready || !activeId || streaming}
          />
          <Button
            variant={streaming ? 'destructive' : 'default'}
            disabled={!streaming && !input.trim()}
            onClick={streaming ? stop : submit}
          >
            {streaming ? '停止' : '发送'}
          </Button>
        </div>
      </section>
    </div>
  );
}
