import '@testing-library/jest-dom/vitest';
import { cleanup } from '@testing-library/react';
import { afterEach } from 'vitest';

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

if (typeof Element !== 'undefined') {
  const proto = Element.prototype as unknown as Record<string, unknown>;
  proto.hasPointerCapture ??= () => false;
  proto.setPointerCapture ??= () => {};
  proto.releasePointerCapture ??= () => {};
  proto.scrollIntoView ??= () => {};
}

if (typeof globalThis.ResizeObserver === 'undefined') {
  globalThis.ResizeObserver = class {
    observe() {}
    unobserve() {}
    disconnect() {}
  } as unknown as typeof ResizeObserver;
}
