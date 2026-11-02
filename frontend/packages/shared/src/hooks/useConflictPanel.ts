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

/** 409 面板的用户可见文案：属于契约的一部分，改一次两端同时生效；布局与样式仍各端自持。 */
export const CONFLICT_COPY = {
  title: '这个会话还有一条回答正在生成',
  interrupt: '停止并发送',
  wait: '等待',
  cancel: '取消',
  interruptBlockedTitle: '当前无法打断',
} as const;

/**
 * 409「同一会话已有 run 在跑」的规则层。
 *
 * 只管判据与触发条件，不渲染任何东西：面板外观与布局各端自持（ADR 0021）。
 */
export function useConflictPanel({
  conflict,
  resolveConflict,
  canSend,
  onRefill,
  onClearInput,
}: ConflictPanelArgs): ConflictPanel {
  // 上一次看到的冲突。只在 null → 有值（新一次尝试）时回填；同一次冲突的后续更新
  // （停 run 失败写入 error、用户点重试清掉 error）都不是新尝试，不能覆盖输入框内容。
  const seen = useRef<SendConflict | null>(null);
  useEffect(() => {
    const previous = seen.current;
    seen.current = conflict;
    if (previous !== null || !conflict || conflict.error) return;
    onRefill(conflict.text);
  }, [conflict, onRefill]);

  // capabilities 缺失（null）是「不知道」，只有显式不含 interrupt 才禁用。
  const interruptBlocked = conflict?.capabilities?.includes('interrupt') === false;
  // 无会话（activeId 空）时不允许发：send() 会静默新建会话，输入框不该是隐式建会话的入口。
  const canSubmit = useCallback(
    (hasText: boolean) => canSend && hasText && !conflict,
    [canSend, conflict],
  );
  // 停止并发送 = 原文已重发，输入框要清空；等待/取消则把原文留给用户。
  const choose = useCallback(
    (choice: ConflictChoice) => {
      if (choice === 'interrupt') onClearInput?.();
      resolveConflict(choice);
    },
    [onClearInput, resolveConflict],
  );
  return { interruptBlocked, canSubmit, choose };
}
