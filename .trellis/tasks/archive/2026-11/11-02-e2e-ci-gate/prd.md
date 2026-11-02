# e2e 接入 CI：守卫真正跑起来，失败时可诊断

## Goal

刚入库的 `scripts/e2e/nav-smoke.mjs` 目前在 CI 里**永远静默通过**：脚本设计成「没 Chrome / 服务不在
→ SKIP 且 exit 0」，而 `.github/workflows/ci.yml` 三个 job 都不碰它。这条守卫存在但不生效。

两件事一起做：让它真的在 CI 跑，以及跑挂了能看懂为什么。

## Background（2026-11-02 retro 结论）

- GitHub 的 `ubuntu-latest` 镜像**自带 Google Chrome**（runner-images 的 `google-chrome.sh` 安装器），
  且 `findChrome()` 已列 `/usr/bin/google-chrome`，脚本本身不需要改路径逻辑就能在 CI 跑。
- 本次做变异验证时，脚本先给出**假绿**（passive effect 未 flush 就读快照）。当时脚本不转发任何页面侧信息，
  只能靠推理时序定位。下次 CI 红了同样会盲。
- e2e 脚本的 SKIP 语义在 CI 里是危险的：服务没起来、Chrome 缺失都会 exit 0，
  等于 CI 绿灯而守卫根本没跑。

## Requirements

1. `.github/workflows/ci.yml` 新增独立 job（不与现有 `frontend` job 合并，失败归因清楚）：
   起 `npm run dev:client` → 等 `:5173` 可访问 → 跑 `node scripts/e2e/nav-smoke.mjs`
2. **CI 里 SKIP 必须变红**：新增开关（环境变量），开启后「服务未起 / 没 Chrome」按失败处理
3. 失败时打印页面侧证据：
   - 页面 console（`Log.entryAdded` / `Runtime.consoleAPICalled`）
   - 实际发生的 `/api/client/*` 合成的请求清单（method + path + 状态码）
4. 本地行为不变：默认仍是 SKIP → exit 0
5. 不新增 runtime 依赖（CI 里等待端口用 `curl` 循环，不引 `wait-on`）

## Acceptance Criteria

- [x] CI 里 `node scripts/e2e/nav-smoke.mjs` 真实执行并通过（job 日志能看到三处断言实际值）
      —— 2026-11-02 已观测：run 41372456966，`e2e-browser: completed/success`，
      日志含 `pathname = /profile` / `#agent-float-panel 存在 = true` / `⚡ 已跳转到「个人中心」` / `合成请求 = 13 条`
- [ ] 把 `AIAssistantFloat.tsx:20` 的 `consumeAgentNavigation()` 分支注释掉并推送 → CI 该 job **红**，
      且日志含「浮层被关掉」
      —— **未观测**。本地已复现（脚本 exit 1 且文案含「浮层被关掉」），
      「CI 里这个 job 会因此变红」属推理。按用户决定不再花时间观测，不当成「通过」。
- [x] 把脚本改成断言必定失败（临时），失败日志里能看到页面 console 与合成请求清单——证明诊断信息确实落地
- [x] 不开开关时，本地停掉 `:5173` 跑脚本 → 仍是 SKIP / exit 0
- [x] 开关打开且服务未起 → exit 1
- [x] `package.json` 无 diff

## Out of Scope

- 不做反向路径断言（手动导航时浮层应关闭）——另一条需求
- 不改 `AIAssistantFloat.tsx` 等生产代码
- 不接 Playwright / 不引浏览器驱动（CDP + 内置 WebSocket 已够）

## Notes

- CI 里 Chrome 通常需要 `--no-sandbox`；先用开关显式打开，跑通了再决定是否默认
- 起 dev server 的进程在 job 结束时随 runner 回收，不需要显式 kill
