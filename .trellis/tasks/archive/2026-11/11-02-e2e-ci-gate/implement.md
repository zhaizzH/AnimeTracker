# implement：e2e 接入 CI + 失败可诊断

## 产物

- 改 `scripts/e2e/nav-smoke.mjs`：`CI_STRICT`、`CHROME_NO_SANDBOX`、诊断缓冲
- 改 `.github/workflows/ci.yml`：新增 `e2e-browser` job
- 不改 `package.json`、不改生产代码

## 步骤

1. [x] `skip()` 支持严格模式
   - `const STRICT = process.env.CI_STRICT === '1'`
   - 严格时打印 `FAIL <reason>（CI_STRICT=1，跳过视为失败）` 并返回 1

2. [x] `launchChrome()` 支持 `CHROME_NO_SANDBOX=1`
   - 追加 `--no-sandbox` `--disable-dev-shm-usage`
   - 顺手补 `/usr/bin/google-chrome-stable` 到候选路径（Ubuntu 的 .deb 装的就是它）

3. [x] 诊断缓冲
   - `consoleLines`：`cdp.on('Runtime.consoleAPICalled')` + `cdp.on('Log.entryAdded')`，保留最后 30 条
   - `requestLines`：拦截器里 `push(`${method} ${pathname} -> ${status}`)`
   - 需要 `Log.enable`

4. [x] `report(failures)` 增加诊断输出
   - 有 failures 时打印 `--- 页面 console（最后 N 条）---` 与 `--- 合成请求 ---`
   - 通过时不打印

5. [x] `.github/workflows/ci.yml` 新增 job `e2e-browser`（见 design D1/D4）
   - 文件是 CRLF，追加时保持 CRLF，避免整文件 diff

## 验证

```bash
# 本地：默认行为不变
node scripts/e2e/nav-smoke.mjs            # 服务起着 → PASS / 0

# 严格模式（服务停掉）
PID=$(netstat -ano | grep :5173 | grep LISTENING | awk '{print $NF}' | head -1); taskkill //PID $PID //F
CI_STRICT=1 node scripts/e2e/nav-smoke.mjs   # → exit 1
node scripts/e2e/nav-smoke.mjs               # → SKIP / 0

# 诊断落地（强制失败）
#   把断言期望改成 '/profile-x' → 输出含页面 console 与合成请求清单
#   改回后 git diff --stat 应只有本任务的两个目标文件

# CI（推分支后）
gh run watch   # 或看 Actions 页面
```

## 验证结果（本地已完成 / CI 待推送）

本地实测：

```
正常            → PASS / 0，三处实际值 + 合成请求 13 条
强制失败        → exit 1，并 dump 页面 console 5 条 + 合成请求清单 13 条
停服务默认      → SKIP / 0
停服务 STRICT=1 → FAIL / 1
模拟 CI 两步    → start-server 步骤 exit 0；CI_STRICT=1 CHROME_NO_SANDBOX=1 跑 e2e → PASS / 0
```

**未验证**：GitHub runner 上的真实执行（`npm ci`、Chrome 在 runner 里的沙箱行为）。
需要推送后才能确认；在那之前这一条按「未验证」对待，不算通过。

## 验收判据

- [ ] CI job 绿，日志含三处断言实际值
- [ ] 推变异提交 → job 红且含「浮层被关掉」；revert 后复绿
- [ ] 强制失败时输出含页面 console 与合成请求清单
- [ ] 本地停服务 → SKIP/0；`CI_STRICT=1` 下 → FAIL/1
- [ ] `git diff --stat` 只含 `scripts/e2e/nav-smoke.mjs` 与 `.github/workflows/ci.yml`
