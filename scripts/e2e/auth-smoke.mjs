#!/usr/bin/env node
/**
 * 真浏览器主链路冒烟：未登录被守卫拦到 /login，登录成功后回到站点根。
 *
 * 与 nav-smoke 的分工：那边测 Agent 导航与浮层，这边测鉴权边界。
 * 服务端全部由 CDP Fetch 域合成，被测的是生产代码里的 RequireAuth / PublicOnly / authApi.login。
 *
 * 退出码：通过 0、断言失败 1、跳过（无 Chrome / 服务未起 / Node 太旧）0（CI_STRICT=1 时跳过变 1）。
 * 用法：node scripts/e2e/auth-smoke.mjs [--headed]
 */
import { Cdp, findChrome, launchChrome, openPage, skip, textOf } from './_cdp.mjs';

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

const log = (msg) => process.stdout.write(`${msg}\n`);
const json = (data, code = 200) => JSON.stringify({ code, message: code === 200 ? 'ok' : 'unauthorized', data });

const consoleLines = [];
const requestLines = [];
const CONSOLE_LIMIT = 30;

/** @returns {[number, string, string]} [status, contentType, body] */
function synthesize(method, pathname) {
  if (pathname === '/api/client/auth/refresh') {
    // 未登录：bootstrap 拿到 401 才会把状态置为 unauthenticated，守卫才会生效。
    return [401, 'application/json', json(null, 401)];
  }
  if (pathname === '/api/client/auth/login') return [200, 'application/json', json({ token: TOKEN, user: USER })];
  if (pathname === '/api/client/auth/me') return [200, 'application/json', json(USER)];
  if (pathname.startsWith('/api/client/subjects') || pathname.startsWith('/api/client/schedule')) {
    return [200, 'application/json', json({ items: [], total: 0, page: 1, size: 20 })];
  }
  return [200, 'application/json', json(null)];
}

async function main() {
  if (typeof WebSocket !== 'function') return skip(`Node ${process.version} 没有全局 WebSocket（需要 ≥22）`);
  const chrome = findChrome();
  if (!chrome) return skip('没有找到 Chrome（可设 CHROME_PATH）');

  try {
    await fetch(`${BASE}/`, { signal: AbortSignal.timeout(1500) });
  } catch {
    return skip(`${BASE} 未启动 → 先跑 cd frontend && npm run dev:client`);
  }

  const { wsUrl, cleanup } = await launchChrome(chrome, { headed: HEADED });
  const cdp = await Cdp.connect(wsUrl);
  try {
    const { sessionId, page } = await openPage(cdp);

    cdp.on('Runtime.consoleAPICalled', ({ type, args }) => {
      consoleLines.push(`[console.${type}] ${args.map(textOf).join(' ')}`);
      if (consoleLines.length > CONSOLE_LIMIT) consoleLines.shift();
    });
    cdp.on('Log.entryAdded', ({ entry }) => {
      if (entry?.text) consoleLines.push(`[${entry.level}] ${entry.text}`);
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

    const failures = [];

    // 1. 未登录访问受保护路由：React Router 的 Navigate 应把地址改成 /login。
    await cdp.send('Page.navigate', { url: `${BASE}/my-collections` }, sessionId);
    const guarded = await page.waitFor("location.pathname === '/login'", 30000);
    if (!guarded) {
      const actual = await page.evaluate('location.pathname');
      failures.push(`FAIL 未登录未被守卫拦住：期望 /login，实际 ${actual}`);
      return report(failures);
    }

    // 2. 登录表单提交：合成 200 后应 setAuthenticated 并 navigate 到站点根。
    const filled = await page.waitFor("!!document.querySelector('input[aria-label=\"用户名/邮箱\"]')", 15000);
    if (!filled) {
      failures.push('FAIL 登录表单没渲染：/login 页面在 15s 内没有用户名输入框');
      return report(failures);
    }
    await page.evaluate(`(() => {
      // React 受控输入：必须走原型上的原生 setter，再派 input，否则 React 的 value tracker 会把事件筛掉。
      const setValue = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
      const type = (label, value) => {
        const el = document.querySelector('input[aria-label="' + label + '"]');
        el.focus();
        setValue.call(el, value);
        el.dispatchEvent(new Event('input', { bubbles: true }));
      };
      type('用户名/邮箱', 'e2e');
      type('密码', 'secret123');
    })()`);

    const submitted = await page.evaluate(`(() => {
      const b = [...document.querySelectorAll('button')].find((x) => x.textContent.trim() === '登录' && x.type === 'submit');
      if (!b || b.disabled) return false;
      b.click();
      return true;
    })()`);
    if (!submitted) {
      failures.push('FAIL 登录按钮不可点：提交没发出，后续断言无意义');
      return report(failures);
    }

    const landed = await page.waitFor("location.pathname === '/'", 15000);
    // 登录成功 = 表单消失 + 地址到根。表单还在说明 setAuthenticated 之后又被弹回。
    const formGone = await page.waitFor("!document.querySelector('input[aria-label=\"用户名/邮箱\"]')", 10000);
    const actual = await page.evaluate('({ pathname: location.pathname, hasForm: !!document.querySelector("input[aria-label=\\"用户名/邮箱\\"]") })');
    if (!landed) failures.push(`FAIL 登录后没回站点根：pathname=${actual.pathname}`);
    if (!formGone) failures.push('FAIL 登录后仍停在登录表单：authApi.login 的结果没写进 store');

    if (failures.length === 0) {
      log('  pathname          = /');
      log('  登录表单已卸载     = true');
      log(`  合成请求           = ${intercepted} 条`);
    }
    return report(failures);
  } finally {
    cdp.close();
    await cleanup();
  }
}

function report(failures) {
  if (failures.length === 0) {
    log('PASS 守卫与登录两条断言成立');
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
