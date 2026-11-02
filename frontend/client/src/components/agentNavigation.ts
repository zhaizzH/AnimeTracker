import { useCallback, useSyncExternalStore } from 'react';
import { useNavigate } from 'react-router-dom';

// Agent 发起导航时浮层的两个开关。模块级而非 React context：
// 调用方是 hook 回调（非组件上下文），拿不到 context；也不引新状态库。
//
// 调用方只用 useAgentNavigation()：顺序（标记 → 跳转 → 提示）由那个 hook 拥有。
// 反了的话 AIAssistantFloat 的 location.key effect 会先跑，面板被关掉。

// 一次性标记：只为「紧接着的那一次路由变化」放行，用后立即复位。
// 不复位的话，用户之后手动点导航链接也会被误当成 agent 导航，面板不再关闭。
let pendingAgentNavigation = false;

export function markAgentNavigation(): void {
  pendingAgentNavigation = true;
}

/** 消费一次性标记：返回 true 表示本次路由变化由 agent 发起，并立即复位。 */
export function consumeAgentNavigation(): boolean {
  const marked = pendingAgentNavigation;
  pendingAgentNavigation = false;
  return marked;
}

// 系统提示是本地瞬时 UI 状态，不进 useAgentChat 的 messages（那是会话历史，
// 会持久化到后端）；刷新即消失，不补。面板关闭时也保留，下次打开显示。
// 只有一个槽位，连续两次导航只显示最后一次，天然不累积。
let navHint: string | null = null;
const listeners = new Set<() => void>();

export function showNavHint(label: string): void {
  navHint = label;
  listeners.forEach((listener) => listener());
}

/** 用户手动导航时作废提示：留着的话用户跳走后仍看到上一条「已跳转到」，属过期假信息。 */
export function clearNavHint(): void {
  if (navHint === null) return;
  navHint = null;
  listeners.forEach((listener) => listener());
}

function subscribe(listener: () => void): () => void {
  listeners.add(listener);
  return () => {
    listeners.delete(listener);
  };
}

function getSnapshot(): string | null {
  return navHint;
}

/** 订阅最近一条导航提示：面板关闭期间到达的提示会在下次打开时补显示。 */
export function useNavHint(): string | null {
  return useSyncExternalStore(subscribe, getSnapshot, getSnapshot);
}

/**
 * agent 发起站内跳转的唯一入口：标记 → 跳转 → 提示，顺序在这里内部化。
 *
 * 标记必须先于 navigate：浮层靠 `location.key` 的 effect 判断「这次路由变化要不要关面板」，
 * 标记晚到会被当成用户手动导航，面板先关掉。提示必须在 navigate 之后，否则旧快照先渲染一次。
 *
 * 这个顺序**无法用 jsdom 用例证伪**：`navigate()` 的状态更新被 act 批量，浮层的 effect 直到两个
 * 调用都返回之后才跑，把 mark 挪到 navigate 之后照样全绿（2026-11-02 实测）。能观测它的是
 * `scripts/e2e/nav-smoke.mjs`（真浏览器：跳页 + 浮层仍开 + 提示出现）。
 */
export function useAgentNavigation(): (path: string, label?: string) => void {
  const navigate = useNavigate();
  return useCallback(
    (path: string, label?: string) => {
      markAgentNavigation();
      navigate(path);
      if (label) showNavHint(label);
    },
    [navigate],
  );
}
