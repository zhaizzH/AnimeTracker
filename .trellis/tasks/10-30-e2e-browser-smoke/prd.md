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

- 新增 `scripts/e2e/nav-smoke.mjs`，零新依赖（只用 `ws` + 内置 `fetch`）
- 流程：
  1. 连 CDP（`--remote-debugging-port`，或复用已开的调试端口）
  2. 打开 `http://localhost:5173/anime`
  3. 注入登录态（`useAuthStore` 的 token/user；若 store 未暴露到 window，退化为调用登录 API 后写 cookie/store）
  4. 打开浮层（点「打开 AI 助手」）
  5. 发一条「打开个人中心」
  6. **断言三件事**：`location.pathname === '/profile'`、`#agent-float-panel` 仍存在、出现 `⚡ 已跳转到`
- 服务不在时以退出码 0 跳过并打印原因（不阻塞 CI；CI 里没有 Chrome）
- 退出码：通过 0、断言失败 1、跳过 0

## Acceptance Criteria

- [ ] `node scripts/e2e/nav-smoke.mjs` 在服务已起时**通过**，并打印三处断言的实际值
- [ ] 把 `AIAssistantFloat` 的 `consumeAgentNavigation()` 分支去掉（变异），脚本**失败**且失败信息指名是「浮层被关掉」
- [ ] 服务未起时以退出码 0 跳过，不报错
- [ ] 不新增 npm 依赖（`package.json` 无 diff）
- [ ] 不修改生产代码

## Out of Scope

- 不做 CI 接入（CI runner 无 Chrome；要接需先解决 headless 环境）
- 不覆盖写入链路（写入门控已有 933 条后端测试 + 2026-10-30 真机验收）
- 不做截图对比 / 视觉回归
- 不引入 puppeteer / playwright

## Notes

- 登录态注入是**最大不确定点**：`useAuthStore` 是 zustand 内存 store，可能没挂到 `window`。
  若注入不可行，改用「先调 `/api/client/auth/login` 拿 token，再在页面加载前用 CDP
  `Page.addScriptToEvaluateOnNewDocument` 预置 store」——开工前先花 10 分钟探一次，别硬写。
- 拿可用账号的路子在 `docs/agents/local-env.md`（注册要邮箱验证码，已挡死）。
