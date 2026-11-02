#!/usr/bin/env node
/**
 * 真浏览器冒烟：agent 发起导航后，页面真的跳了、浮层仍开着、提示文案出现。
 *
 * 为什么不能用 jsdom 那套（frontend/client/src/test/agent.float.test.tsx）：
 * MemoryRouter 不做真实 history 跳转，`location.key` 不随 pushState 变化，
 * 于是「AIAssistantFloat 的 location.key effect 把面板关掉」这类真浏览器行为测不出来。
 *
 * 服务端（LLM / Business / Agent）在这里全部由 CDP `Fetch` 域合成，见 design.md D3：
 * 被测的是客户端链路（SSE ui_action → markAgentNavigation → navigate → 面板不关）。
 *
 * 退出码：通过 0、断言失败 1、跳过（无 Chrome / 服务未起 / Node 太旧）0。
 * 用法：node scripts/e2e/nav-smoke.mjs [--headed]
 */
import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const BASE = 'http://localhost:5173';
const HEADED = process.argv.includes('--headed');
const USER = {
  id: 5,
  username: 'e2e',
  nickname: 'E2E',
  email: 'e2e@example.com',
  role: 'USER',
  avatar: null,
  emailVerified: true,
  createdAt: '2026-01-01T00:00:00',
};
const TOKEN = 'e2e-token';
const SESSION_ID = 'e2e-session';

// 预置的 agent 回复：ui_action 之后全部走生产代码（AgentChat.tsx onUiAction）。
const STREAM_BODY =
  'data: {"type":"answer","content":{"text":"正在打开个人中心"}}\n\n' +
  'data: {"type":"ui_action","meta":{"action":"navigate","params":{},"path":"/profile","label":"个人中心"}}\n\n' +
  'data: {"is_end":true}\n\n';

const log = (msg) => process.stdout.write(`${msg}\n`);
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

// CI 里「跳过」等于守卫没跑却绿灯，必须变红。本地保持 SKIP/0，别让人被环境挡住。
const STRICT = process.env.CI_STRICT === '1';

/** 跳过不是通过：文案必须显眼，否则环境没齐时脚本看着像绿了。 */
function skip(reason) {
  if (STRICT) {
    log(`FAIL ${reason}（CI_STRICT=1，跳过视为失败）`);
    return 1;
  }
  log(`SKIP ${reason}`);
  return 0;
}

// 失败时才打印的证据缓冲。成功时保持输出干净。
const consoleLines = [];
const requestLines = [];
const CONSOLE_LIMIT = 30;

function textOf(arg) {
  if (!arg) return '';
  if (arg.value !== undefined) return String(arg.value);
  if (arg.description) return arg.description;
  return arg.type ?? '';
}

// ── Chrome ─────────────────────────────────────────────────────────────

function findChrome() {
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

async function launchChrome(exe) {
  const userDataDir = mkdtempSync(join(tmpdir(), 'nav-smoke-'));
  const args = [
    '--remote-debugging-port=0',
    `--user-data-dir=${userDataDir}`,
    '--no-first-run',
    '--no-default-browser-check',
    '--disable-extensions',
    '--disable-background-networking',
    // GitHub runner 上 headless Chrome 常因 namespace 限制起不来；本地保持沙箱。
    ...(process.env.CHROME_NO_SANDBOX === '1' ? ['--no-sandbox', '--disable-dev-shm-usage'] : []),
    ...(HEADED ? [] : ['--headless=new']),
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

class Cdp {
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

function makePage(cdp, sessionId) {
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

// ── 合成 `/api/client/*`（design D3）─────────────────────────────────────

const json = (data, code = 200) => JSON.stringify({ code, message: code === 200 ? 'ok' : 'no run', data });

/** @returns {[number, string, string]} [status, contentType, body] */
function synthesize(method, pathname) {
  if (pathname === '/api/client/auth/refresh') return [200, 'application/json', json({ token: TOKEN, user: USER })];
  if (pathname === '/api/client/auth/me') return [200, 'application/json', json(USER)];
  if (pathname === '/api/client/agent/health') return [200, 'application/json', json('ok')];
  if (pathname === '/api/client/agent/stream') return [200, 'text/event-stream', STREAM_BODY];
  if (pathname === '/api/client/agent/sessions') {
    return [200, 'application/json', json(method === 'POST' ? { session_id: SESSION_ID } : [])];
  }
  if (pathname === `/api/client/agent/sessions/${SESSION_ID}/history`) return [200, 'application/json', json([])];
  if (pathname === `/api/client/agent/sessions/${SESSION_ID}/run`) return [404, 'application/json', json(null, 404)];
  // 其它 client 端点（收藏统计等）不参与断言，给个空成功体避免把页面困在错误态。
  return [200, 'application/json', json(null)];
}

// ── 主流程 ──────────────────────────────────────────────────────────────

async function main() {
  if (typeof WebSocket !== 'function') return skip(`Node ${process.version} 没有全局 WebSocket（需要 ≥22）`);
  const chrome = findChrome();
  if (!chrome) return skip('没有找到 Chrome（可设 CHROME_PATH）');

  try {
    await fetch(`${BASE}/`, { signal: AbortSignal.timeout(1500) });
  } catch {
    return skip(`${BASE} 未启动 → 先跑 cd frontend && npm run dev:client`);
  }

  const { wsUrl, cleanup } = await launchChrome(chrome);
  const cdp = await Cdp.connect(wsUrl);
  try {
    const { targetId } = await cdp.send('Target.createTarget', { url: 'about:blank' });
    const { sessionId } = await cdp.send('Target.attachToTarget', { targetId, flatten: true });
    const page = makePage(cdp, sessionId);

    await cdp.send('Page.enable', {}, sessionId);
    await cdp.send('Runtime.enable', {}, sessionId);
    await cdp.send('Log.enable', {}, sessionId);

    const pushConsole = (line) => {
      consoleLines.push(line);
      if (consoleLines.length > CONSOLE_LIMIT) consoleLines.shift();
    };
    cdp.on('Runtime.consoleAPICalled', ({ type, args }) => {
      pushConsole(`[console.${type}] ${args.map(textOf).join(' ')}`);
    });
    cdp.on('Log.entryAdded', ({ entry }) => {
      if (entry?.text) pushConsole(`[${entry.level}] ${entry.text}`);
    });

    let intercepted = 0;
    cdp.on('Fetch.requestPaused', async ({ requestId, request }) => {
      const pathname = new URL(request.url).pathname;
      if (!pathname.startsWith('/api/client/')) {
        await cdp.send('Fetch.continueRequest', { requestId }, sessionId).catch(() => {});
        return;
      }
      intercepted += 1;
      const [status, contentType, body] = synthesize(request.method, pathname);
      requestLines.push(`${request.method} ${pathname} -> ${status}`);
      await cdp.send('Fetch.fulfillRequest', {
        requestId,
        responseCode: status,
        responseHeaders: [
          { name: 'Content-Type', value: `${contentType}; charset=utf-8` },
          { name: 'Cache-Control', value: 'no-store' },
        ],
        body: Buffer.from(body, 'utf8').toString('base64'),
      }, sessionId).catch(() => {});
    });
    await cdp.send('Fetch.enable', { patterns: [{ urlPattern: '*/api/client/*' }] }, sessionId);

    await cdp.send('Page.navigate', { url: `${BASE}/anime` }, sessionId);

    const failures = [];
    // AuthGate 卡在「正在恢复登录状态」= /client/auth/refresh 没被合成，优先提示这条。
    if (!(await page.waitFor("!!document.querySelector('#agent-float-trigger')", 30000))) {
      const gate = await page.evaluate("document.querySelector('.auth-gate__title')?.textContent ?? ''");
      failures.push(
        `FAIL 浮层按钮没出现（拦截 ${intercepted} 次请求，AuthGate=${gate || '无'}）：`
        + '若停在「正在恢复登录状态」，说明 /api/client/auth/refresh 没被合成',
      );
      return report(failures);
    }

    await page.evaluate("document.getElementById('agent-float-trigger').click()");
    if (!(await page.waitFor("!!document.querySelector('#agent-float-panel')", 10000))) {
      failures.push('FAIL 浮层没打开：点击 #agent-float-trigger 后 10s 内没有 #agent-float-panel');
      return report(failures);
    }

    const inputReady = await page.waitFor(
      "(() => { const el = document.querySelector('input[aria-label=\"发送给 AI 助手的消息\"]'); return !!el && !el.disabled; })()",
      15000,
    );
    if (!inputReady) {
      failures.push('FAIL 输入框一直 disabled：useAgentChat 的 sessions/history 链路没走通（ready && activeId 未成立）');
      return report(failures);
    }

    await page.evaluate("document.querySelector('input[aria-label=\"发送给 AI 助手的消息\"]').focus()");
    await cdp.send('Input.insertText', { text: '打开个人中心' }, sessionId);
    const sent = await page.evaluate(
      "(() => { const b = [...document.querySelectorAll('button')].find((x) => x.textContent.trim() === '发送'); if (!b || b.disabled) return false; b.click(); return true; })()",
    );
    if (!sent) {
      failures.push('FAIL 发送按钮不可点：消息没发出去，后续断言无意义');
      return report(failures);
    }

    // 第一条不 return：三处都观测到再一起报，否则只看到「没跳页」就以为浮层是对的。
    const navigated = await page.waitFor("location.pathname === '/profile'", 15000);
    // navigate() 只改 history；AIAssistantFloat 的 location.key effect 是 passive effect，
    // 要在 React 提交后才跑。此处不等待就读快照会读到「effect 还没跑」的旧值——实测变异版本
    // （去掉 consumeAgentNavigation 分支）就因此假绿。等提示落地再静置一拍，快照才是稳态。
    await page.waitFor("document.body.textContent.includes('⚡ 已跳转到')", 5000);
    await sleep(500);
    const actual = await page.evaluate(
      "({ pathname: location.pathname, panel: !!document.querySelector('#agent-float-panel'), hint: document.body.textContent.includes('⚡ 已跳转到') })",
    );
    if (!navigated || actual.pathname !== '/profile') failures.push(`FAIL 没有跳页：pathname=${actual.pathname}`);
    if (!actual.panel) failures.push('FAIL 浮层被关掉：跳转到 /profile 后 #agent-float-panel 消失');
    if (!actual.hint) failures.push('FAIL 没有提示文案：期望包含 ⚡ 已跳转到，实际不包含');

    if (failures.length === 0) {
      log(`  pathname      = ${actual.pathname}`);
      log(`  #agent-float-panel 存在 = ${actual.panel}`);
      log('  提示文案       = ⚡ 已跳转到「个人中心」');
      log(`  合成请求       = ${intercepted} 条`);
      return report(failures);
    }
    return report(failures);
  } finally {
    cdp.close();
    await cleanup();
  }
}

function report(failures) {
  if (failures.length === 0) {
    log('PASS 三处断言全部成立');
    return 0;
  }
  for (const line of failures) log(line);
  log(`--- 页面 console（最后 ${consoleLines.length} 条）---`);
  if (consoleLines.length === 0) log('  （空：页面没有输出，或拦截前就退出了）');
  for (const line of consoleLines) log(`  ${line}`);
  log(`--- 合成请求（${requestLines.length} 条）---`);
  if (requestLines.length === 0) log('  （空：/api/client/* 一条都没被拦截）');
  for (const line of requestLines) log(`  ${line}`);
  return 1;
}

main()
  .then((code) => process.exit(code))
  .catch((err) => {
    log(`FAIL 脚本异常：${err instanceof Error ? err.message : String(err)}`);
    process.exit(1);
  });
