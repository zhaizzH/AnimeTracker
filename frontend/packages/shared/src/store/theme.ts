import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export type ThemeMode = 'light' | 'dark';

interface ThemeState {
  mode: ThemeMode;

  followSystem: boolean;
  setMode: (mode: ThemeMode) => void;
  toggleFollowSystem: () => void;
}

export const useThemeStore = create<ThemeState>()(persist(
  (set) => ({
    mode: 'light',
    followSystem: true,
    setMode: (mode) => set({ mode, followSystem: false }),
    toggleFollowSystem: () => set((s) => ({ followSystem: !s.followSystem })),
  }),
  { name: 'animetracker-theme' },
));

export function resolveMode(mode: ThemeMode, followSystem: boolean): ThemeMode {
  if (followSystem && typeof window !== 'undefined' && window.matchMedia) {
    return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }
  return mode;
}
