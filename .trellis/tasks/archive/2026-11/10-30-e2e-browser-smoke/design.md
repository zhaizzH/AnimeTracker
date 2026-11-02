# design：CDP 真浏览器冒烟

## 被测行为（唯一对象）

`frontend/client/src/components/AIAssistantFloat.tsx` 的 `location.key` effect：

```ts
useEffect(() => {
  if (consumeAgentNavigation()) return;   // ← agent 导航：保留面板与提示
  setOpen(false);
  clearNavHint();
}, [location.key]);
```

jsdom 测不到这一条，因为 jsdom 不做真实 history 跳转，`location.key` 不随 pushState 变化。
真浏览器里 `createBrowserRouter` 走 `history.pushState`，`location.key` 必变，effect 必跑——
面板活不活取决于是不是「agent 发起的这次跳转」。

## D1 用 Node 内置 WebSocket，不用 `ws`

脚本放 `scripts/e2e/nav-smoke.mjs`（仓库根），`ws` 只存在于 `frontend/node_modules`，
Node 的模块解析不会跨到那里。绕法（`createRequire` 指去 frontend、拼绝对路径）都比直接用内置实现更难读。

Node ≥ 22 有全局 `WebSocket`，本机 v24.22.1 实测 `typeof WebSocket === 'function'`。
PRD 里写 `ws` 是手段不是目的；AC 只要求「不新增 npm 依赖」，内置实现满足且更强（零解析）。
运行时若无 `WebSocket` → 打印 `SKIP` 退出 0（与「服务不在」同档），不假装通过。

## D2 Chrome 由脚本拉起，默认 headless=new

`spawn(chrome, ['--remote-debugging-port=0', `--user-data-dir=${tmp}`, '--headless=new', ...])`。
`--remote-debugging-port=0` 让 Chrome 自选端口并写进 `<user-data-dir>/DevToolsActivePort`
（第 1 行端口、第 2 行 `devtools/browser/<id>` 路径），再 `GET /json/version` 拿
`webSocketDebuggerUrl`。退出时 kill 进程 + 删临时目录。

默认 headless：与「CI 无 Chrome」同源问题，headed 在有窗口管理器时会抢焦点。
`--headed` 只留作人工看戏开关，不算验收路径。

Chrome 路径解析顺序：`$CHROME_PATH` → win32 默认路径 →
`google-chrome` / `chromium` / `chrome`。一处都找不到 → `SKIP` 退出 0。

## D3 网络全部在 CDP `Fetch` 域合成

`Fetch.enable({ patterns: [{ urlPattern: '*/api/client/*' }] })`，在 `Fetch.requestPaused`
里按 pathname 分流 `Fetch.fulfillRequest`（body 需 base64）：

| 请求 | 合成响应 |
|---|---|
| `GET /client/auth/refresh` | `{code:200,data:{token:"e2e-token",user:{id:5,nickname:"E2E",...}}}` |
| `GET /client/auth/me` | `{code:200,data:<同一 user>}` |
| `GET /client/agent/health` | `{code:200,data:"ok"}` |
| `GET /client/agent/sessions` | `{code:200,data:[]}` |
| `POST /client/agent/sessions` | `{code:200,data:{session_id:"e2e-session"}}` |
| `GET /client/agent/sessions/e2e-session/history` | `{code:200,data:[]}` |
| `GET /client/agent/sessions/e2e-session/run` | `404` |
| `POST /client/agent/stream` | `text/event-stream`，见下 |
| 其它 `/api/client/*` | `{code:200,data:null}` |

`user` 必须非空：`ClientLayout` 的 `{user && <AIAssistantFloat />}` 决定了没有 user 连浮层按钮都不渲染。
`refresh` 合成即可，不需要 cookie、不需要真实账号——`withCredentials` 那套在这里不参与。

### `POST /client/agent/stream` 的预置帧

```
data: {"type":"answer","content":{"text":"正在打开个人中心"}}

data: {"type":"ui_action","meta":{"action":"navigate","params":{},"path":"/profile","label":"个人中心"}}

data: {"is_end":true}

```

帧顺序即 `useAgentChat.dispatch` 的输入顺序。`ui_action` 之后走的是**生产代码全程**：
`onUiAction` → `markAgentNavigation()` → `navigate('/profile')` → `showNavHint('个人中心')`。
被替换掉的只有服务端（LLM + LangGraph + Java 透传），那一段已有 2026-10-30 真机验收覆盖。

`is_end` 帧让 `streaming` 收尾；没有它，`send` 的 finally 仍会跑（body 关闭即结束），
但保留它更贴近真实协议。

## D4 交互用 JS 点击 + `Input.insertText`

点浮层按钮：`Runtime.evaluate` 里 `document.getElementById('agent-float-trigger').click()`。
React 18 的事件委托挂在 root，原生 click 冒泡即可触发 onClick，不需要坐标。

输入：先 `focus()`，再 CDP `Input.insertText` 写「打开个人中心」——它派发真实 `input` 事件，
React 受控组件能收到；直接改 `input.value` 会被 React 的 value tracker 判定为无变化。

发送：点「发送」按钮（`AgentConversation` 里的 `<Button>`，按文案定位）。

## D5 断言与失败文案

三处断言各自独立，失败时信息必须指名是哪个现象，否则变异验证时读不出「是浮层被关掉」：

| 断言 | 失败文案 |
|---|---|
| `location.pathname === '/profile'` | `FAIL 没有跳页：pathname=<实际值>` |
| `#agent-float-panel` 仍存在 | `FAIL 浮层被关掉：跳转到 /profile 后 #agent-float-panel 消失` |
| `document.body.textContent` 含 `⚡ 已跳转到` | `FAIL 没有提示文案：期望包含 ⚡ 已跳转到，实际=<>` |

通过时打印三处实际值（pathname / 面板是否在 / 命中的提示整行），不用一句「OK」。

## D6 变异判据（写进 implement.md，人工跑一次）

把 `AIAssistantFloat.tsx` 的 `if (consumeAgentNavigation()) return;` 一行注释掉，
dev server 的 HMR 会热更新，重跑脚本必须退出 1 且文案是「浮层被关掉」。
还原用 `git checkout -- <file>`，事后 `git diff --stat` 必须为空。

不会红说明脚本测的不是这段代码（比如拦截没生效、页面根本没跳到 /profile）。

## 非目标复述

- 不接 CI（runner 无 Chrome）；`SKIP` + 退出 0 是当前唯一 CI 友好形态
- 不启 Business/Agent/LLM，不做 `--live` 模式
- 不改生产代码、不动 `package.json`
