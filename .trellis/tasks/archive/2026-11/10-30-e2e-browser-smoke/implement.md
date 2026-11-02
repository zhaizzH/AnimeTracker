# implement：CDP 真浏览器冒烟

## 产物

- 新增 `scripts/e2e/nav-smoke.mjs`（唯一新增文件，约 300 行）
- 不改 `frontend/**`、不改 `package.json`

## 步骤（全部完成）

1. [x] 建 `scripts/e2e/nav-smoke.mjs` 骨架
   - 退出码约定：`PASS=0`、`FAIL=1`、`SKIP=0`；`skip(reason)` 统一打印 `SKIP <reason>` 后返回 0

2. [x] `findChrome()`：`$CHROME_PATH` → win32 默认路径 → macOS/Linux 常见路径
   - 找不到 → `skip('没有找到 Chrome（可设 CHROME_PATH）')`

3. [x] 服务探测：`fetch('http://localhost:5173/', {signal: AbortSignal.timeout(1500)})`
   - 失败 → `skip('http://localhost:5173 未启动 → 先跑 cd frontend && npm run dev:client')`

4. [x] `launchChrome()`：临时 user-data-dir、`--remote-debugging-port=0`、`--headless=new`
   - 轮询读 `<tmp>/DevToolsActivePort`（最多 10s）→ 端口 → `GET /json/version` → `webSocketDebuggerUrl`
   - `cleanup()`：kill 后等 exit 事件（≤3s），再 `rmSync({maxRetries:10})`——
     Windows 上 kill 后立刻删 profile 会 EBUSY，实测残留了 3 个临时目录，加了等待+重试才归零

5. [x] `Cdp` 小客户端：内置 `WebSocket`，`send/on/close`，事件按 session 透传

6. [x] `Target.createTarget` + `Target.attachToTarget({flatten:true})` → sessionId
   - 该 session 上 `Page.enable`、`Runtime.enable`、`Fetch.enable({patterns:[{urlPattern:'*/api/client/*'}]})`

7. [x] 拦截器 `Fetch.requestPaused` → 按 design D3 表格 `fulfillRequest`（body base64）
   - 非 `/api/client/` 前缀一律 `continueRequest`

8. [x] `Page.navigate({url: BASE + '/anime'})` → 等 `#agent-float-trigger`（30s）
   - 超时文案会打印 `AuthGate` 当前标题，点名「停在正在恢复登录状态 = refresh 没被合成」

9. [x] 点浮层按钮（`element.click()`）→ 等 `#agent-float-panel` → 等输入框 `!disabled`

10. [x] `focus()` → `Input.insertText` 写「打开个人中心」→ 点「发送」

11. [x] 等 `location.pathname === '/profile'`（15s）；**不提前 return**，三处都取快照再一起报

12. [x] 三处断言 + 打印实际值（design D5）

13. [x] `finally` 清理：`cdp.close()` + `await cleanup()`

## 实现期发现的真问题：断言假绿

首版在 `pathname === '/profile'` 成立的瞬间读快照，**变异版本也通过了**。
原因：`navigate()` 只改 history；`AIAssistantFloat` 的 `location.key` effect 是 passive effect，
要等 React 提交后才跑，而断言先落地了。

修法：等 `⚡ 已跳转到` 出现（≤5s）再静置 500ms 才取快照。改完变异即红。
教训已写进 `.trellis/spec/guides/review-bar.md`。

## 验证结果

```bash
# 通过（服务已起）
node scripts/e2e/nav-smoke.mjs
#    pathname      = /profile
#    #agent-float-panel 存在 = true
#    提示文案       = ⚡ 已跳转到「个人中心」
#    合成请求       = 13 条
#    PASS 三处断言全部成立        exit=0

# 变异：注释 AIAssistantFloat.tsx:20 的 consumeAgentNavigation 分支
#    FAIL 浮层被关掉：跳转到 /profile 后 #agent-float-panel 消失
#    FAIL 没有提示文案：期望包含 ⚡ 已跳转到，实际不包含      exit=1
#    git checkout -- 还原后复跑 → PASS

# 服务未起
#    SKIP http://localhost:5173 未启动 → ...                exit=0

# 无依赖/无生产代码变更
git diff --stat -- package.json frontend/   # 空
git status --short                          # 只有 scripts/e2e/ 与任务目录
```

## 验收判据（已全部满足）

- 三处断言在服务起时全绿并打印实际值
- 变异后脚本失败，且失败文案指名「浮层被关掉」
- 服务未起 → exit 0 且打印 SKIP 原因
- `git status` 只有 `scripts/e2e/` 一个新目录
