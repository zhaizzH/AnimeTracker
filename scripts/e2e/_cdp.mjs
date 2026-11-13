#!/usr/bin/env node
/**
 * 真浏览器冒烟的共用件：启动 Chrome、极简 CDP 客户端、页面工具。
 * 只放两个以上脚本都要用的东西；场景断言留在各自的 smoke 脚本里。
 *
 * 写新脚本前先知道的两件环境事实：
 * 1. `--headless=new` 的 Chrome 默认报 `prefers-reduced-motion: reduce`。任何以
 *    `matchMedia` 为守卫的特性（动效、过渡）在默认环境下会走降级分支。
 *    要验正向路径，必须用 `Emulation.setEmulatedMedia` 显式指定该特性，别信环境默认值。
 * 2. 服务端一律用 `Fetch` 域合成（见各脚本的 `synthesize()`）；被测的是客户端链路，
 *    不依赖真后端。合成体用 `no-store`，避免浏览器缓存把断言伪装成通过。
 */
import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

export const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

// CI 里「跳过」等于守卫没跑却绿灯，必须变红。本地保持 SKIP/0，别让人被环境挡住。
export const STRICT = process.env.CI_STRICT === '1';

/** 跳过不是通过：文案必须显眼，否则环境没齐时脚本看着像绿了。 */
export function skip(reason) {
  if (STRICT) {
    process.stdout.write(`FAIL ${reason}（CI_STRICT=1，跳过视为失败）\n`);
    return 1;
  }
  process.stdout.write(`SKIP ${reason}\n`);
  return 0;
}

export function textOf(arg) {
  if (!arg) return '';
  if (arg.value !== undefined) return String(arg.value);
  if (arg.description) return arg.description;
  return arg.type ?? '';
}

// ── Chrome ─────────────────────────────────────────────────────────────

export function findChrome() {
  const candidates = [
    process.env.CHROME_PATH,
    'C:/Program Files/Google/Chrome/Application/chrome.exe',
    'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome',
    '/usr/bin/google-chrome-stable',
    '/usr/bin/chromium',
    '/usr/bin/chromium-browser',
  ].filter(Boolean);
  return candidates.find((p) => existsSync(p)) ?? null;
}

export async function launchChrome(exe, { headed = false } = {}) {
  const userDataDir = mkdtempSync(join(tmpdir(), 'e2e-smoke-'));
  const args = [
    '--remote-debugging-port=0',
    `--user-data-dir=${userDataDir}`,
    '--no-first-run',
    '--no-default-browser-check',
    '--disable-extensions',
    '--disable-background-networking',
    // GitHub runner 上 headless Chrome 常因 namespace 限制起不来；本地保持沙箱。
    ...(process.env.CHROME_NO_SANDBOX === '1' ? ['--no-sandbox', '--disable-dev-shm-usage'] : []),
    ...(headed ? [] : ['--headless=new']),
    'about:blank',
  ];
  const proc = spawn(exe, args, { stdio: 'ignore' });
  proc.on('error', () => {});

  const portFile = join(userDataDir, 'DevToolsActivePort');
  let port = null;
  for (let i = 0; i < 100 && !port; i += 1) {
    if (existsSync(portFile)) port = readFileSync(portFile, 'utf8').split('\n')[0].trim() || null;
    if (!port) await sleep(100);
  }

  // Windows 上进程刚被 kill 时仍持有 profile 里的文件句柄，直接递归删会 EBUSY。
  // 先等退出事件（最多 3s），再带重试删。清理失败不改变退出码。
  const cleanup = async () => {
    if (proc.exitCode === null) {
      proc.kill();
      await Promise.race([new Promise((resolve) => proc.once('exit', resolve)), sleep(3000)]);
    }
    try { rmSync(userDataDir, { recursive: true, force: true, maxRetries: 10, retryDelay: 300 }); } catch { /* 句柄仍未释放，留给系统清理 */ }
  };
  if (!port) {
    await cleanup();
    throw new Error('Chrome 没有写出 DevToolsActivePort（启动失败或端口被占）');
  }

  const res = await fetch(`http://127.0.0.1:${port}/json/version`, { signal: AbortSignal.timeout(5000) });
  const { webSocketDebuggerUrl } = await res.json();
  return { wsUrl: webSocketDebuggerUrl, cleanup };
}

// ── 极简 CDP 客户端 ─────────────────────────────────────────────────────

export class Cdp {
  #ws;
  #id = 0;
  #pending = new Map();
  #handlers = new Map();

  static connect(wsUrl) {
    return new Promise((resolve, reject) => {
      const ws = new WebSocket(wsUrl);
      ws.addEventListener('open', () => resolve(new Cdp(ws)));
      ws.addEventListener('error', () => reject(new Error(`CDP 连接失败：${wsUrl}`)));
    });
  }

  constructor(ws) {
    this.#ws = ws;
    ws.addEventListener('message', (event) => {
      const msg = JSON.parse(typeof event.data === 'string' ? event.data : String(event.data));
      if (msg.id !== undefined) {
        const pending = this.#pending.get(msg.id);
        if (!pending) return;
        this.#pending.delete(msg.id);
        if (msg.error) pending.reject(new Error(`${pending.method}: ${msg.error.message}`));
        else pending.resolve(msg.result);
        return;
      }
      for (const handler of this.#handlers.get(msg.method) ?? []) handler(msg.params, msg.sessionId);
    });
  }

  send(method, params = {}, sessionId) {
    const id = ++this.#id;
    return new Promise((resolve, reject) => {
      this.#pending.set(id, { resolve, reject, method });
      this.#ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
    });
  }

  on(method, handler) {
    const list = this.#handlers.get(method) ?? [];
    list.push(handler);
    this.#handlers.set(method, list);
  }

  close() {
    try { this.#ws.close(); } catch { /* 已关闭 */ }
  }
}

// ── 页面工具 ────────────────────────────────────────────────────────────

export function makePage(cdp, sessionId) {
  const evaluate = async (expression) => {
    const { result, exceptionDetails } = await cdp.send(
      'Runtime.evaluate',
      { expression, returnByValue: true, awaitPromise: true },
      sessionId,
    );
    if (exceptionDetails) throw new Error(`页面脚本抛错：${exceptionDetails.text} ${exceptionDetails.exception?.description ?? ''}`);
    return result.value;
  };

  /** 轮询直到 predicate 为真；返回 false 表示超时（调用方决定怎么报）。 */
  const waitFor = async (predicate, timeoutMs, intervalMs = 100) => {
    const deadline = Date.now() + timeoutMs;
    while (Date.now() < deadline) {
      if (await evaluate(predicate).catch(() => false)) return true;
      await sleep(intervalMs);
    }
    return false;
  };

  return { evaluate, waitFor };
}

/** 建标签页、挂会话、开三个域；返回 page 与 sessionId。 */
export async function openPage(cdp) {
  const { targetId } = await cdp.send('Target.createTarget', { url: 'about:blank' });
  const { sessionId } = await cdp.send('Target.attachToTarget', { targetId, flatten: true });
  await cdp.send('Page.enable', {}, sessionId);
  await cdp.send('Runtime.enable', {}, sessionId);
  await cdp.send('Log.enable', {}, sessionId);
  return { sessionId, page: makePage(cdp, sessionId) };
}
