import { createContext, type ReactNode, useCallback, useContext, useEffect, useRef, useState } from 'react';
import { toast } from 'sonner';
import { ChevronRightIcon } from 'lucide-react';
import { agentApi, CONFLICT_COPY, type ChatMsg, type UiAction, useAgentChat, useConflictPanel } from '@shared';
import { useNavigate } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from '@/components/ui/collapsible';
import { cn } from '@/lib/utils';
import AgentMarkdown from './AgentMarkdown';
import { markAgentNavigation, showNavHint } from './agentNavigation';

const clientAgentApi = {
  listSessions: agentApi.listSessions,
  createSession: agentApi.createSession,
  history: agentApi.history,
  deleteSession: agentApi.deleteSession,
  streamBody: agentApi.streamBody,
  streamUrl: '/api/client/agent/stream',
  sessionRun: agentApi.sessionRun,
  stopRun: agentApi.stopRun,
  runStreamUrl: agentApi.runStreamUrl,
  health: agentApi.health,
};

type AgentChatState = ReturnType<typeof useAgentChat>;
interface AgentChatContextValue {
  activate: () => void;
  chat: AgentChatState;
}

const AgentChatContext = createContext<AgentChatContextValue | null>(null);

/**
 * 只接受站内绝对路径：`//` 与 `/\\` 都会被浏览器当成协议相对 URL 而跳去外站，`javascript:`
 * 等其它形式不以 `/` 开头。廉价兜底，不替代服务端的 action 白名单。
 */
const isInternalPath = (path: string) => /^\/(?![/\\])/.test(path);

export function AgentChatProvider({ children }: { children: ReactNode }) {
  const [enabled, setEnabled] = useState(false);
  const navigate = useNavigate();
  // 服务端下发 path，前端不重复实现 action→URL 映射（design D4）；非站内一律丢弃。
  // 顺序固定「标记 → navigate → 提示」，反了浮窗的 location.key effect 会先把面板关掉。
  const onUiAction = (action: UiAction) => {
    const path = action.path;
    if (!path || !isInternalPath(path)) return;
    markAgentNavigation();
    navigate(path);
    if (action.label) showNavHint(action.label);
  };
  const chat = useAgentChat(clientAgentApi, { enabled, onUiAction });
  const activate = useCallback(() => setEnabled(true), []);
  // 一次性提示在这里消费：provider 随布局常驻，而对话面板会随路由重挂载——
  // 把 effect 放在面板里，离开再回来会把同一条旧提示再弹一次。
  useEffect(() => {
    if (chat.notice) toast.warning(chat.notice.text);
  }, [chat.notice]);
  return <AgentChatContext.Provider value={{ activate, chat }}>{children}</AgentChatContext.Provider>;
}

export function useClientAgentChat() {
  const value = useContext(AgentChatContext);
  if (!value) throw new Error('useClientAgentChat must be used inside AgentChatProvider');
  return value;
}

function ThinkingCollapse({ text, streaming }: { text: string; streaming: boolean }) {
  const [open, setOpen] = useState(true);
  useEffect(() => {
    if (!streaming) setOpen(false);
  }, [streaming]);
  return (
    <Collapsible open={open} onOpenChange={setOpen} className="mb-1">
      <CollapsibleTrigger className="flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground">
        <ChevronRightIcon className={cn('size-3.5 transition-transform', open && 'rotate-90')} />
        思考过程
      </CollapsibleTrigger>
      <CollapsibleContent className="pt-1 text-xs whitespace-pre-wrap text-muted-foreground">{text}</CollapsibleContent>
    </Collapsible>
  );
}

export function AgentConversation() {
  const { activate, chat } = useClientAgentChat();
  const { messages, activeId, health, streaming, ready, send, stop, conflict, runFailed, resolveConflict } = chat;
  const [input, setInput] = useState('');
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    activate();
  }, [activate]);
  useEffect(() => {
    const el = scrollRef.current;
    if (el) el.scrollTop = el.scrollHeight;
  }, [messages]);

  const prevHealth = useRef(health);
  useEffect(() => {
    if (health === 'unavailable' && prevHealth.current !== 'unavailable') {
      toast.warning('AI 助手连接失败，请检查服务');
    }
    prevHealth.current = health;
  }, [health]);

  const onChoose = useCallback((choice: 'interrupt' | 'wait' | 'cancel') => void resolveConflict(choice), [resolveConflict]);
  const clearInput = useCallback(() => setInput(''), []);
  // 409 的三条规则（禁用判据 / 原文回填 / 守卫）都由 shared 拥有；本文件只管接线与外观。
  const { interruptBlocked, canSubmit, choose } = useConflictPanel({
    conflict,
    resolveConflict: onChoose,
    canSend: ready && !!activeId && !streaming,
    onRefill: setInput,
    onClearInput: clearInput,
  });

  const submit = () => {
    if (!canSubmit(input.trim().length > 0)) return;
    void send(input);
    setInput('');
  };

  const renderMessage = (message: ChatMsg) => (
    <div
      key={message.id}
      className={cn(
        'rounded-lg px-3 py-2 text-sm',
        message.role === 'user' ? 'ml-auto max-w-[85%] bg-primary text-primary-foreground' : 'mr-auto max-w-[95%] bg-muted',
      )}
    >
      {message.thinking && <ThinkingCollapse text={message.thinking} streaming={streaming} />}
      {message.role === 'assistant' && !message.content ? (
        <span className="text-muted-foreground">思考中…</span>
      ) : (
        <AgentMarkdown>{message.content}</AgentMarkdown>
      )}
    </div>
  );

  return (
    <section className="flex min-h-0 flex-1 flex-col" aria-label="AI 对话">
      {runFailed && (
        <p role="status" className="border-b bg-muted/60 px-3 py-2 text-xs text-muted-foreground">
          上次回答未完成，完整回答见历史
        </p>
      )}
      <div ref={scrollRef} className="flex min-h-0 flex-1 flex-col gap-2 overflow-y-auto p-3" aria-live="polite">
        {messages.length > 0 ? (
          messages.map(renderMessage)
        ) : (
          <p className="m-auto text-sm text-muted-foreground">{activeId ? '开始一段对话吧' : '正在连接 AI 助手…'}</p>
        )}
      </div>
      {conflict && (
        <div role="group" aria-label="会话已有回答在生成" className="flex flex-wrap items-center gap-2 border-t p-2 text-sm">
          <span className="text-muted-foreground">{CONFLICT_COPY.title}</span>
          {/* capabilities 缺失（null）是「不知道」，只有显式不含 interrupt 才禁用。 */}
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
      <div className="flex items-center gap-2 border-t p-2">
        <Input
          aria-label="发送给 AI 助手的消息"
          placeholder="输入消息…"
          value={input}
          disabled={!ready || !activeId}
          onChange={(event) => setInput(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === 'Enter' && !event.nativeEvent.isComposing) submit();
          }}
        />
        <Button
          type="button"
          variant={streaming ? 'destructive' : 'default'}
          disabled={!ready || !activeId}
          onClick={streaming ? stop : submit}
        >
          {streaming ? '停止' : '发送'}
        </Button>
      </div>
    </section>
  );
}
