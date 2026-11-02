# 浮层导航顺序收进一个动词

父级来源：架构评审候选 #5（[archive/2026-11/11-02-architecture-review](../../archive/2026-11/11-02-architecture-review/prd.md)）

## Goal

「标记 → 跳转 → 提示」这条顺序现在横跨三个文件：`AgentChat.tsx:47-51` 生产、`agentNavigation.ts` 存标记与提示、`AIAssistantFloat.tsx:24-32` 在 `location.key` effect 里消费。写反了面板先关、提示看不见，只有注释和真机冒烟能发现。

收成 `useAgentNavigation()` 返回的单个动词：`navigateAsAgent(path, label?)`。顺序变成实现细节，新增导航调用方无法写错。

## 改动

- `agentNavigation.ts` 新增 `useAgentNavigation()`：内部持有 `useNavigate()`，依次 mark → navigate → 有 label 才 hint。
- `AgentChat.tsx` 的 `onUiAction` 改调它，删除自己的 `useNavigate` 与三步调用。
- `markAgentNavigation` / `showNavHint` 仍导出（浮层与测试要模拟「用户手动导航」与「提示渲染」）。

## 验收

- [x] `client/src/test/agent.float.test.tsx` 现有断言全绿（含「按 path 跳转并显示 label」与「非站内 path 一律丢弃」）
- [x] 新增直接用例：无 label → 不产生提示；有 label → 提示出现
- [x] `cd frontend && npm test && npm run typecheck`
- [x] 真机冒烟 `scripts/e2e/nav-smoke.mjs` 由 CI 跑（本地需起 Business + Agent，本次不跑）

## 非目标

- 不改浮层的关闭判定（`consumeAgentNavigation` 仍是唯一放行口）
- 不搬去 shared（依赖 client 的路由与浮层）

## 实施记录

- `useAgentNavigation()` 落地：调用方只调 `navigateAsAgent(path, label?)`，三步顺序成为实现细节。`AgentChat.tsx` 不再 import `useNavigate`。
- 新增 `client/src/test/agentNavigation.test.tsx` 两条：一次调用完成标记/跳转/提示；无 label 不产生提示。首版第二条因模块级单例残留而假红，补 `beforeEach` 清标记与提示后转绿。
- **变异没杀掉任何用例**：把 `markAgentNavigation()` 挪到 `navigate()` 之后，`agent.float.test.tsx` 12 条仍全绿。原因是 `navigate()` 的状态更新被 act 批量，浮层的 `location.key` effect 在两个调用都返回后才跑。
- 结论：这条顺序契约**本次未观测**，只有 `scripts/e2e/nav-smoke.mjs`（真浏览器）能区分，而它需要 Business + Agent 两个进程，本地没起、由 CI 跑。所以：不记作「已覆盖」，记作「未验证」；代码注释里写明了原因，避免下次有人拿 jsdom 绿灯当证据。
- 门禁：shared 115 / client 74 / admin 82，typecheck 无错。
