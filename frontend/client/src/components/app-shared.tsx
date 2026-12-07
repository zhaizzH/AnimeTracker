import { createContext, useContext, type ReactNode } from 'react';
import { BarChart3Icon, CalendarDaysIcon, LayoutGridIcon, MessageSquareIcon, UserIcon } from 'lucide-react';

export type NavItem = {
  title: string;
  path?: string;
  icon?: ReactNode;
};

export const publicNavItems: NavItem[] = [
  { title: '首页', path: '/', icon: <LayoutGridIcon /> },
  { title: '每周日程', path: '/schedule', icon: <CalendarDaysIcon /> },
  { title: '番剧索引', path: '/anime', icon: <BarChart3Icon /> },
];

export const memberNavItems: NavItem[] = [
  { title: '我的追番', path: '/my-collections', icon: <LayoutGridIcon /> },
  { title: 'AI 助手', path: '/agent', icon: <MessageSquareIcon /> },
  { title: '个人中心', path: '/profile', icon: <UserIcon /> },
];

export function isNavItemActive(pathname: string, path?: string): boolean {
  if (!path) return false;
  const normalize = (p: string) => (p.length > 1 ? p.replace(/\/+$/, '') : p);
  const current = normalize(pathname);
  const target = normalize(path);
  if (target === '/') return current === '/';
  return current === target || current.startsWith(`${target}/`);
}

export const AppPathContext = createContext<string>('');
export const useAppPath = () => useContext(AppPathContext);

export type ShellUser = { username?: string; nickname?: string | null } | null;
export const ShellUserContext = createContext<ShellUser>(null);
export const useShellUser = () => useContext(ShellUserContext);
