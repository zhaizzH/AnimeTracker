# design：e2e 接入 CI + 失败可诊断

## D1 独立 job，不并进现有 `frontend` job

`frontend` job 已经在跑 typecheck / test / build。并进去的话，e2e 失败和单测失败混在同一步日志里，
而 e2e 失败的原因域完全不同（浏览器、dev server、时序）。

新 job `e2e-browser`：

```yaml
e2e-browser:
  runs-on: ubuntu-latest
  steps:
    - checkout
    - setup-node 22 + cache(npm, frontend/package-lock.json)
    - npm ci（working-directory: frontend）
    - 起 dev server（后台）+ 等 :5173
    - node scripts/e2e/nav-smoke.mjs
      env: { CI_STRICT: '1', CHROME_NO_SANDBOX: '1' }
```

代价是 `npm ci` 再来一遍（约 1 分钟）。两个 job 并行，总时长不增加。

## D2 `CI_STRICT`：CI 里 SKIP 等于失败

脚本现在有三处 `skip()`：无 `WebSocket`、无 Chrome、`:5173` 未起。它们在本地是「环境没齐，别烦我」，
在 CI 里是「守卫没跑但绿灯」——后者是本次 retro 要消灭的东西。

`CI_STRICT=1` 时 `skip()` 打印 `FAIL ...（CI_STRICT=1，跳过视为失败）` 并返回 1。
开关是环境变量而非参数，避免 CI 命令行里漏写。

同样的原因：**e2e 的 SKIP 语义必须在进入 CI 的同时被收紧**，只接 CI 不收 SKIP = 接了个永远绿的假守卫。

## D3 失败时 dump 页面侧证据

两类缓冲，只在失败时打印（成功时保持输出干净）：

| 来源 | CDP 事件 | 内容 |
|---|---|---|
| 页面 console | `Runtime.consoleAPICalled` + `Log.entryAdded` | level + 首参文本，保留最后 30 条 |
| 合成请求 | 拦截器自身记录 | `METHOD path -> status`，保留全部（当前约 13 条） |

这两类正好覆盖本次踩过的两个盲区：页面内的 React 报错（console）、以及「拦截到底命中没有」
（同一个 path 合成两次、或某个 path 根本没被请求，看清单一眼就知道）。

**为什么不用 `Network.enable` 全量抓包**：`Fetch` 拦截器已经知道每一条被合成的请求，
再开 `Network` 是同一含义的第二份来源，还要处理响应体事件；导出清单足够。

## D4 等待 `:5173` 用 curl 循环，不引 `wait-on`

```yaml
- name: start dev server
  working-directory: frontend
  run: |
    npm run dev:client > /tmp/vite.log 2>&1 &
    for i in $(seq 1 60); do
      curl -sf http://localhost:5173/ > /dev/null && exit 0
      sleep 1
    done
    echo "dev server 未就绪"; tail -30 /tmp/vite.log; exit 1
```

超时后打印 `vite.log` 尾部——否则 CI 上「等不到 5173」只能看到空日志。
`wait-on` 是一个新依赖，换 8 行 bash 不值。

## D5 CI 里 Chrome 要 `--no-sandbox`

GitHub runner 上 headless Chrome 常因 namespace 限制起不来。`CHROME_NO_SANDBOX=1` 时追加
`--no-sandbox --disable-dev-shm-usage`。默认不开，本地保持沙箱。

不做「检测到 `process.env.CI` 就自动加」：隐式行为在本地复现 CI 问题时反而添乱，显式开关更好查。

## 验证策略（这是本任务自己也要过 review-bar 的地方）

| 判据 | 怎么验 |
|---|---|
| CI 真的跑起来了 | job 日志里有 `合成请求 = N 条` 与三处实际值 |
| 真能拦住回归 | 推一次变异提交（注释 `consumeAgentNavigation` 分支），看 job 红且文案含「浮层被关掉」；随后 revert |
| 诊断信息真的落地 | 本地强制失败（把断言期望值改错），看输出里有 console 与请求清单 |
| SKIP 仍对本地友好 | 停掉 `:5173` 跑一次 → exit 0 |
| CI_STRICT 生效 | `CI_STRICT=1` + 停掉 `:5173` → exit 1 |

变异与强制失败用完必须还原，事后 `git diff --stat` 为空——这条 workflow 与 review-bar 都写了。
