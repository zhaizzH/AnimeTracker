import { useCallback, useSyncExternalStore } from 'react';
import { useNavigate } from 'react-router-dom';

let pendingAgentNavigation = false;

export function markAgentNavigation(): void {
  pendingAgentNavigation = true;
}

export function consumeAgentNavigation(): boolean {
  const marked = pendingAgentNavigation;
  pendingAgentNavigation = false;
  return marked;
}

let navHint: string | null = null;
const listeners = new Set<() => void>();

export function showNavHint(label: string): void {
  navHint = label;
  listeners.forEach((listener) => listener());
}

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

export function useNavHint(): string | null {
  return useSyncExternalStore(subscribe, getSnapshot, getSnapshot);
}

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
