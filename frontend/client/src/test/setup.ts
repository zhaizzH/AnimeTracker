import '@testing-library/jest-dom/vitest';
import { cleanup } from '@testing-library/react';
import { afterEach } from 'vitest';

// React 告警在绿测里会积灰：每条用例结束时，把本用例内出现的 React 告警变成失败。
// 除明确列出的上游告警外，任何 Warning: 一律失败（包括 act / ref / DOM nesting）。
const KNOWN_REACT_WARNINGS: RegExp[] = [];

const pendingWarnings: string[] = [];
const originalConsoleError = console.error;
console.error = (...args: unknown[]) => {
  const message = typeof args[0] === 'string' ? args[0] : String(args[0] ?? '');
  if (message.startsWith('Warning:')) pendingWarnings.push(message.split('\n')[0]);
  originalConsoleError(...args);
};

afterEach(() => {
  cleanup();
  const unexpected = pendingWarnings
    .splice(0)
    .filter((warning) => !KNOWN_REACT_WARNINGS.some((pattern) => pattern.test(warning)));
  if (unexpected.length > 0) {
    throw new Error(`React 告警 ${unexpected.length} 条：\n${unexpected.join('\n')}`);
  }
});

// jsdom 未实现 matchMedia；主题解析（resolveMode）与主题桥依赖它。
if (typeof window !== 'undefined' && !window.matchMedia) {
  window.matchMedia = ((query: string) => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: () => undefined,
    removeListener: () => undefined,
    addEventListener: () => undefined,
    removeEventListener: () => undefined,
    dispatchEvent: () => false,
  })) as unknown as typeof window.matchMedia;
}

// jsdom 未实现 PointerEvent API，radix-ui 的 DropdownMenu/Tooltip 会直接调用它们。
// 只补 radix 实际用到的最小集合，避免引入额外 polyfill 依赖。
if (typeof Element !== 'undefined') {
  const proto = Element.prototype as unknown as Record<string, unknown>;
  proto.hasPointerCapture ??= () => false;
  proto.setPointerCapture ??= () => {};
  proto.releasePointerCapture ??= () => {};
  proto.scrollIntoView ??= () => {};
}

// radix 的尺寸测量依赖 ResizeObserver。
if (typeof globalThis.ResizeObserver === 'undefined') {
  globalThis.ResizeObserver = class {
    observe() {}
    unobserve() {}
    disconnect() {}
  } as unknown as typeof ResizeObserver;
}
