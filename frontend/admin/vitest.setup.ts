import '@testing-library/jest-dom/vitest';
import { cleanup } from '@testing-library/react';
import { afterEach } from 'vitest';

// React 告警在绿测里会积灰：每条用例结束时，把本用例内出现的 React 告警变成失败。
// 只放行 radix Select 在 jsdom 下的 act 告警：上游在 effect 里回写 item 注册表，
// 断言不受影响；该调用不带组件名，只能按格式串放行。其他 Warning 一律失败。
const KNOWN_REACT_WARNINGS = [
  /^Warning: An update to %s inside a test was not wrapped in act/,
];

const pendingWarnings: string[] = [];
const originalConsoleError = console.error;
console.error = (...args: unknown[]) => {
  const message = args.map((arg) => String(arg)).join(' ');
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

// jsdom 未实现 PointerEvent API，radix-ui 的 Select/Switch 会直接调用它们。
// 只补 radix 实际用到的最小集合，避免引入额外 polyfill 依赖。
if (typeof Element !== 'undefined') {
  const proto = Element.prototype as unknown as Record<string, unknown>;
  proto.hasPointerCapture ??= () => false;
  proto.setPointerCapture ??= () => {};
  proto.releasePointerCapture ??= () => {};
  proto.scrollIntoView ??= () => {};
}

// radix 的 Select/RadioGroup 尺寸测量依赖 ResizeObserver。
if (typeof globalThis.ResizeObserver === 'undefined') {
  globalThis.ResizeObserver = class {
    observe() {}
    unobserve() {}
    disconnect() {}
  } as unknown as typeof ResizeObserver;
}
