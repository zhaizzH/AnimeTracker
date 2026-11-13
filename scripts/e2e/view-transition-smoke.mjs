#!/usr/bin/env node
/**
 * 真浏览器冒烟：列表封面 → 详情封面的视图过渡真的发生了，且降级路径真的不发过渡。
 *
 * 为什么不能用 jsdom 那套（frontend/client/src/test/subject-card-transition.test.tsx）：
 * jsdom 没有 document.startViewTransition，测试里只能打桩；真实浏览器里"路由库有没有真的把
 * 导航塞进 startViewTransition"、"过渡有没有产生伪元素动画"只有真引擎能证。
 *
 * 服务端全部由 CDP Fetch 域合成（与 nav-smoke.mjs 同一手法），被测的是客户端链路：
 * hover 预取 → 缓存命中判定 → 挂 view-transition-name → navigate({viewTransition, flushSync})。
 *
 * 注意 --headless=new 默认报 prefers-reduced-motion: reduce，会命中降级路径。
 * 因此两条场景都显式用 Emulation.setEmulatedMedia 指定该特性，不靠环境默认值。
 *
 * 退出码：通过 0、断言失败 1、跳过（无 Chrome / 服务未起 / Node 太旧 / 引擎无该 API）0。
 * 用法：node scripts/e2e/view-transition-smoke.mjs [--headed]
 */
import { Cdp, findChrome, launchChrome, openPage, sleep, textOf } from './_cdp.mjs';

const BASE = 'http://localhost:5173';
const HEADED = process.argv.includes('--headed');
const USER = {
  id: 5, username: 'e2e', nickname: 'E2E', email: 'e2e@example.com',
  role: 'USER', avatar: null, emailVerified: true, createdAt: '2026-01-01T00:00:00',
};
const TOKEN = 'e2e-token';
const SUBJECT_ID = '42';
const COVER_NAME_CN = '孤独摇滚！';
// 内联 SVG 当封面：冒烟不需要真图，也不给外部网络留依赖。
const COVER = `data:image/svg+xml,${encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="30" height="40"><rect width="30" height="40" fill="#888"/></svg>')}`;
const SUBJECT = {
  id: SUBJECT_ID, name: 'Bocchi the Rock!', nameCn: COVER_NAME_CN, image: COVER,
  score: 8.3, rank: 3, eps: 12, airDate: '2024-01-07', type: 1, airWeekday: 5, collectionTotal: 100,
};
const DETAIL = {
  ...SUBJECT, bangumiId: 1, nsfw: false, tags: [], relations: [],
  summary: '简介', createdAt: '2024-01-01T00:00:00', updatedAt: '2024-01-01T00:00:00',
};

const log = (msg) => process.stdout.write(`${msg}\n`);

const consoleLines = [];
const requestLines = [];
const CONSOLE_LIMIT = 30;

// ── 合成 `/api/client/*` ────────────────────────────────────────────────

const json = (data, code = 200) => JSON.stringify({ code, message: code === 200 ? 'ok' : 'no run', data });

/** @returns {[number, string, string]} [status, contentType, body] */
function synthesize(method, pathname) {
  if (pathname === '/api/client/auth/refresh') return [200, 'application/json', json({ token: TOKEN, user: USER })];
  if (pathname === '/api/client/auth/me') return [200, 'application/json', json(USER)];
  if (pathname === '/api/client/tags') return [200, 'application/json', json([])];
  if (pathname === '/api/client/subjects/years') return [200, 'application/json', json([2024])];
  if (pathname === '/api/client/subjects/search') {
    return [200, 'application/json', json({ content: [SUBJECT], total: 1, page: 1, size: 24 })];
  }
  if (pathname === `/api/client/subjects/${SUBJECT_ID}`) return [200, 'application/json', json(DETAIL)];
  if (pathname === `/api/client/subjects/${SUBJECT_ID}/episodes`) return [200, 'application/json', json([])];
  // 其它 client 端点不参与断言，给个空成功体避免把页面困在错误态。
  return [200, 'application/json', json(null)];
}

// 插桩 startViewTransition：只记调用次数，行为仍由原生实现决定。
// 伪元素动画在 update 回调结算后才有，所以另起一个 rAF 采样器覆盖整个过渡窗口。
const SPY = `(() => {
  const orig = document.startViewTransition;
  if (typeof orig !== 'function') return 'no-api';
  window.__vt = { calls: 0, seen: 0, until: 0 };
  document.startViewTransition = function (cb) {
    window.__vt.calls += 1;
    window.__vt.until = performance.now() + 2000;
    const sample = () => {
      const pseudo = document.getAnimations().filter((a) => (a.effect?.pseudoElement ?? '').startsWith('::view-transition'));
      window.__vt.seen = Math.max(window.__vt.seen, pseudo.length);
      if (performance.now() < window.__vt.until) requestAnimationFrame(sample);
    };
    requestAnimationFrame(sample);
    return orig.call(document, cb);
  };
  return 'ok';
})()`;

// ── 主流程 ──────────────────────────────────────────────────────────────

async function main() {
  if (typeof WebSocket !== 'function') return skipResult(`Node ${process.version} 没有全局 WebSocket（需要 ≥22）`);
  const chrome = findChrome();
  if (!chrome) return skipResult('没有找到 Chrome（可设 CHROME_PATH）');

  try {
    await fetch(`${BASE}/`, { signal: AbortSignal.timeout(1500) });
  } catch {
    return skipResult(`${BASE} 未启动 → 先跑 cd frontend && npm run dev:client`);
  }

  const { wsUrl, cleanup } = await launchChrome(chrome, { headed: HEADED });
  const cdp = await Cdp.connect(wsUrl);
  try {
    const { sessionId, page } = await openPage(cdp);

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

    let prefetches = 0;
    cdp.on('Fetch.requestPaused', async ({ requestId, request }) => {
      const pathname = new URL(request.url).pathname;
      if (!pathname.startsWith('/api/client/')) {
        await cdp.send('Fetch.continueRequest', { requestId }, sessionId).catch(() => {});
        return;
      }
      if (pathname === `/api/client/subjects/${SUBJECT_ID}`) prefetches += 1;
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

    const setReducedMotion = (reduce) => cdp.send('Emulation.setEmulatedMedia', {
      features: [{ name: 'prefers-reduced-motion', value: reduce ? 'reduce' : 'no-preference' }],
    }, sessionId);

    await setReducedMotion(false);
    await cdp.send('Page.navigate', { url: `${BASE}/anime` }, sessionId);

    const failures = [];
    const CARD = `a[href="/subject/${SUBJECT_ID}"]`;
    if (!(await page.waitFor(`!!document.querySelector('${CARD}')`, 30000))) {
      failures.push(`FAIL 列表卡片没出现：/anime 30s 内没有 ${CARD}（AuthGate 或 search 合成失败）`);
      return report(failures);
    }

    const spy = await page.evaluate(SPY);
    if (spy === 'no-api') return skipResult('这个 Chrome 没有 document.startViewTransition（需要 Chrome ≥111）');

    /** 卡片中心坐标：hover 与 click 打在同一点。 */
    const cardBox = () => page.evaluate(`(() => {
      const r = document.querySelector('${CARD}').getBoundingClientRect();
      return { x: Math.round(r.left + r.width / 2), y: Math.round(r.top + r.height / 2) };
    })()`);
    const mouseAt = async (type) => {
      const box = await cardBox();
      return cdp.send('Input.dispatchMouseEvent', { type, x: box.x, y: box.y, button: 'left', clickCount: 1 }, sessionId);
    };
    const waitPrefetch = async (timeoutMs) => {
      const deadline = Date.now() + timeoutMs;
      while (Date.now() < deadline) {
        if (prefetches > 0) return true;
        await sleep(100);
      }
      return false;
    };

    // ── 场景 1：hover 预取 → 缓存命中 → 点击应发过渡 ──────────────────
    await mouseAt('mouseMoved');
    if (!(await waitPrefetch(15000))) {
      failures.push(`FAIL hover 没有预取详情：15s 内没看到 /api/client/subjects/${SUBJECT_ID} 请求`);
      return report(failures);
    }
    // 请求已被合成，等一拍让 promise 结算进 React Query 缓存
    await sleep(300);
    const nameBeforeClick = await page.evaluate(`document.querySelector('${CARD} img').style.viewTransitionName`);
    if (nameBeforeClick !== '') failures.push(`FAIL 点击前不该有过渡名：实际 "${nameBeforeClick}"`);

    await mouseAt('mousePressed');
    await mouseAt('mouseReleased');

    if (!(await page.waitFor(`location.pathname === '/subject/${SUBJECT_ID}'`, 10000))) {
      failures.push(`FAIL 点击没有跳到详情：pathname=${await page.evaluate('location.pathname')}`);
      return report(failures);
    }
    const coverNamed = await page.waitFor(
      `document.querySelector('img[alt="${COVER_NAME_CN}"]')?.style.viewTransitionName === 'cover'`,
      5000,
    );
    if (!coverNamed) {
      const actual = await page.evaluate(`document.querySelector('img[alt="${COVER_NAME_CN}"]')?.style.viewTransitionName ?? 'no-img'`);
      failures.push(`FAIL 详情封面没挂过渡名：实际 ${JSON.stringify(actual)}`);
    }
    await sleep(600); // 让 rAF 采样器跑完过渡窗口
    const afterTransition = await page.evaluate('({ calls: window.__vt.calls, seen: window.__vt.seen })');
    if (afterTransition.calls < 1) failures.push('FAIL 没有调用 startViewTransition：hover 预取成功却仍走了普通导航');
    if (afterTransition.seen < 1) failures.push('FAIL 过渡里没有伪元素动画：调用发生了但 ::view-transition 动画数为 0');

    // ── 场景 2：系统要求减少动效 → 不该发过渡 ─────────────────────────
    await page.evaluate('history.back()');
    if (!(await page.waitFor(`!!document.querySelector('${CARD}')`, 10000))) {
      failures.push('FAIL 后退没回到列表');
      return report(failures);
    }
    await setReducedMotion(true);
    const callsBefore = await page.evaluate('window.__vt.calls');
    await mouseAt('mouseMoved');
    await waitPrefetch(5000);
    await sleep(300);
    await mouseAt('mousePressed');
    await mouseAt('mouseReleased');
    await page.waitFor(`location.pathname === '/subject/${SUBJECT_ID}'`, 10000);
    const callsAfterReduced = await page.evaluate('window.__vt.calls');
    if (callsAfterReduced !== callsBefore) {
      failures.push(`FAIL 减少动效时仍发了过渡：调用次数 ${callsBefore} → ${callsAfterReduced}`);
    }
    await setReducedMotion(false);

    if (failures.length === 0) {
      log(`  过渡调用     = ${afterTransition.calls} 次，::view-transition 动画 ${afterTransition.seen} 条`);
      log(`  详情封面名   = cover`);
      log(`  减少动效     = 调用次数保持 ${callsBefore}`);
      log(`  合成请求     = ${requestLines.length} 条`);
    }
    return report(failures);
  } finally {
    cdp.close();
    await cleanup();
  }
}

function skipResult(reason) {
  log(`SKIP ${reason}`);
  return 0;
}

function report(failures) {
  if (failures.length === 0) {
    log('PASS 过渡发生 + 减少动效降级生效');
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
