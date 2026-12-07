import { useCallback, useEffect, useRef } from 'react';
import type { ConflictChoice, SendConflict } from './useAgentChat';

export interface ConflictPanelArgs {
  conflict: SendConflict | null;
  resolveConflict: (choice: ConflictChoice) => void;
  canSend: boolean;
  onRefill: (text: string) => void;
  onClearInput?: () => void;
}

export interface ConflictPanel {
  interruptBlocked: boolean;
  canSubmit: (hasText: boolean) => boolean;
  choose: (choice: ConflictChoice) => void;
}

export const CONFLICT_COPY = {
  title: '这个会话还有一条回答正在生成',
  interrupt: '停止并发送',
  wait: '等待',
  cancel: '取消',
  interruptBlockedTitle: '当前无法打断',
} as const;

export function useConflictPanel({
  conflict,
  resolveConflict,
  canSend,
  onRefill,
  onClearInput,
}: ConflictPanelArgs): ConflictPanel {

  const seen = useRef<SendConflict | null>(null);
  useEffect(() => {
    const previous = seen.current;
    seen.current = conflict;
    if (previous !== null || !conflict || conflict.error) return;
    onRefill(conflict.text);
  }, [conflict, onRefill]);

  const interruptBlocked = conflict?.capabilities?.includes('interrupt') === false;

  const canSubmit = useCallback(
    (hasText: boolean) => canSend && hasText && !conflict,
    [canSend, conflict],
  );

  const choose = useCallback(
    (choice: ConflictChoice) => {
      if (choice === 'interrupt') onClearInput?.();
      resolveConflict(choice);
    },
    [onClearInput, resolveConflict],
  );
  return { interruptBlocked, canSubmit, choose };
}
