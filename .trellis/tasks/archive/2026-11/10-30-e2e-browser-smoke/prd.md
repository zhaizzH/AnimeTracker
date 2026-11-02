# 前端真实浏览器冒烟：agent 导航跳页 + 浮层保持

## Goal

用 CDP 驱动真 Chrome，验证「agent 发起导航后，页面真的跳了、浮层仍开着、提示文案出现」。

**为什么不能只用现有测试**：`agent.float.test.tsx` 用 jsdom + `MemoryRouter`，覆盖的是逻辑分支；
jsdom 不做真实导航、不跑布局，测不出「`location.key` effect 把面板关掉」这类真浏览器行为——
而那正是本特性的卖点。2026-10-30 的六条真机验收覆盖了服务端全链，唯独这一条只能人工看。

## Background（2026-10-30 实测事实）

- 本机有 Chrome（`/c/Program Files/Google/Chrome/Application/chrome.exe`）与 `frontend/node_modules/ws`。
  原型阶段（`archive/2026-10/10-29-frontend-url-state/prototype/`）用 CDP + `ws` 手写驱动跑通过，可行。
- 仓库**没有** puppeteer / playwright，不要为此引入新依赖——`ws` 已够用（CDP 是 WebSocket + JSON）。
- 起服务的方式、以及「本地拿一个 Java 也认的 token」的完整做法，见本机 `docs/agents/local-env.md`。
- 前端 dev server：`cd frontend && npm run dev:client` → `:5173`。

## Requirements

- 新增 `scripts/e2e/nav-smoke.mjs`，零新依赖（Node 内置 `WebSocket` + `fetch`）
- 服务端（LLM / Business / Agent）在 CDP `Fetch` 域被合成：鉴权与 agent 回复都是预置响应，
  被测的是真浏览器里的客户端链路。合成表见 `design.md` D3
- 流程：
  1. 连 CDP（`--remote-debugging-port`，或复用已开的调试端口）
  2. 打开 `http://localhost:5173/anime`
  3. 注入登录态：CDP 合成 `POST /api/client/auth/refresh`（store 不挂 window，但鉴权走这条 cookie 端点）
  4. 打开浮层（点「打开 AI 助手」）
  5. 发一条「打开个人中心」
  6. **断言三件事**：`location.pathname === '/profile'`、`#agent-float-panel` 仍存在、出现 `⚡ 已跳转到`
- 服务不在时以退出码 0 跳过并打印原因（不阻塞 CI；CI 里没有 Chrome）
- 退出码：通过 0、断言失败 1、跳过 0

## Acceptance Criteria

- [x] `node scripts/e2e/nav-smoke.mjs` 在服务已起时**通过**，并打印三处断言的实际值
- [x] 把 `AIAssistantFloat` 的 `consumeAgentNavigation()` 分支去掉（变异），脚本**失败**且失败信息指名是「浮层被关掉」
- [x] 服务未起时以退出码 0 跳过，不报错
- [x] 不新增 npm 依赖（`package.json` 无 diff）
- [x] 不修改生产代码

## Out of Scope

- 不做 CI 接入（CI runner 无 Chrome；要接需先解决 headless 环境）
- 不覆盖写入链路（写入门控已有 933 条后端测试 + 2026-10-30 真机验收）
- 不做截图对比 / 视觉回归
- 不引入 puppeteer / playwright

## Notes

- **登录态不需要注入 store**（2026-10-30 已查证）：`useAuthStore` 确实没挂 `window`，但
  `bootstrapAuth()` 打的是 `POST /api/client/auth/refresh`（cookie 鉴权），合成这一条响应即完成登录，
  `ClientLayout` 的 `{user && <AIAssistantFloat />}` 才有东西可渲染。
- 用内置 `WebSocket` 而非 `ws`：脚本在仓库根，`ws` 只在 `frontend/node_modules`，解析不到。
  理由与取舍见 `design.md` D1。
