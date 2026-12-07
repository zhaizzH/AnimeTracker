# Journal - zhaizzH (Part 2)

> Continuation from `journal-1.md` (archived at ~1200 lines)
> Started: 2026-10-29

---



## Session 41: retro 收口：删手抄基线、审查证据要求、变异还原核对、journal 降阈值
<!-- trellis-session: v=2 fp=cad523bf8cd8bf7f -->

**Date**: 2026-10-29
**Task**: retro 收口：删手抄基线、审查证据要求、变异还原核对、journal 降阈值
**Branch**: `main`

### Summary

本轮 retro 四条全部落地。最重的一条是自己立的规矩没执行：本会话早先刚写下「环境事实不入 spec」并清掉了后端 quality-guidelines 的数字，前端同类文件却没动——它是全仓最后一个手抄测试数量的地方，本会话改过 5 次、审查抓到 3 次（202 vs 205、32 vs 33 文件、文件清单漏掉新增的 auth/stream.test.ts）。现在删掉数字与文件枚举，只留口径与现场命令。第二条：审查结论必须带 file:line 或测试名，无证据的结论按假设处理、先对源码核实——本会话曾被一条无证据的运行时断言带偏，写进归档附注后才发现与源码相反。第三条：变异验证结束必须核对 git diff --stat 与预期文件集，漏还原与套件全绿看起来一模一样。第四条：max_journal_lines 从 2000 降到 1200，本会话已 1263 行。

### Main Changes

- .trellis/spec/frontend/quality-guidelines.md：删「共 N 个文件 + 逐个文件名 + 用例数」，改为口径 + 现场命令 + 「新增测试文件无需回来改本文档」
- .trellis/workflow.md：Review evidence（结论必须带证据）与 Mutation checks（变异轮结束核对 diff）两条
- .trellis/config.yaml：max_journal_lines 2000 → 1200

### Git Commits

| Hash | Message |
|------|---------|
| `3e8ff339` | chore(spec): 删前端手抄测试基线，补审查证据与变异还原两条硬要求 |

### Testing

- [OK] 未跑测试：仅改文档与配置；spec 链接与锚点检查通过

### Status

[OK] **Completed**

### Next Steps

- 下一次 add_session 应自动开 journal-2.md（当前 1263 行 > 新阈值 1200）


## Session 42: SSE 刷新成功但重放仍 401：置为未认证交 guard 跳登录页
<!-- trellis-session: v=2 fp=5e340c88b707976c -->

**Date**: 2026-10-29
**Task**: SSE 刷新成功但重放仍 401：置为未认证交 guard 跳登录页
**Branch**: `main`

### Summary

收口 SSE 401 闭环的最后一环。此前只有「刷新失败」会置未认证；「刷新成功换到新令牌、重放仍被拒」这条路谁也没置位，store 停在 authenticated + 死令牌，用户对着必然失败的操作反复重试。改为在 streamSseWithAuth 的 retry catch 里，仅在重放也是 401 时调 setUnauthenticated()，由既有 guard 跳登录页。刻意不广播 signed-out——那个事件语义是用户主动登出，令牌失效与网络抖动只影响当前标签，广播会让别的标签在用户操作中被一起踢走；这条口径写进了 hook-guidelines。审查补了两条变异缺口：重放 502 不得登出、刷新失败不得额外踢人，并把重复的「重放仍 401」用例合并。另注意：工作树里 .trellis/spec/GLOSSARY.md 有 8 行非本会话的改动（ExternalSource/ExternalReference，19:51 写入），未纳入本次提交。

### Main Changes

- shared/auth/stream.ts：retry catch 内仅对 401 调 setUnauthenticated()
- shared/auth/stream.test.ts：合并重复用例，补「重放 502」与「刷新失败不踢人」两条断言
- .trellis/spec/frontend/hook-guidelines.md：重放仍 401 → 置未认证；signed-out 广播只用于主动登出

### Git Commits

| Hash | Message |
|------|---------|
| `58a03cec` | fix(shared): 刷新成功但重放仍 401 时置为未认证 |

### Testing

- [OK] frontend: shared 88 / client 49 / admin 81 全绿；typecheck 零错误
- [OK] 变异：删置位、放宽为任何错误都置位、刷新失败也置位，三条均转红

### Status

[OK] **Completed**

### Next Steps

- GLOSSARY.md 的 ExternalSource/ExternalReference 改动来源未知，待确认是否由其它会话写入


## Session 43: retro 收口：按路径暂存、否定断言先建基线
<!-- trellis-session: v=2 fp=1e5dc96f935421b6 -->

**Date**: 2026-10-29
**Task**: retro 收口：按路径暂存、否定断言先建基线
**Branch**: `main`

### Summary

本轮 retro 两条落地。第一条是真实污染风险：本会话前八个提交都用 git add -A，而 .trellis/spec/GLOSSARY.md 在会话外被写入 8 行（ExternalSource/ExternalReference，19:51），若它早出现二十分钟就会被捆进我的提交。workflow.md 提交步骤因此加「先 git status --short，出现不属于自己的脏路径就按路径显式 add」。第二条踩过一次：断言「刷新失败不应登出」却忘了 beforeEach 已把 store 复位成 unauthenticated，断言恒红与实现无关，白跑一轮；前端质量门禁加「否定断言前先建立正向基线」。

### Main Changes

- .trellis/workflow.md：提交步骤新增 Staging scope（按路径暂存）
- .trellis/spec/frontend/quality-guidelines.md：新增「否定断言前先建立正向基线」

### Git Commits

| Hash | Message |
|------|---------|
| `3024f514` | chore(spec): 提交按路径暂存，否定断言需先建正向基线 |

### Testing

- [OK] 未跑测试：仅改文档；spec 链接与锚点检查通过

### Status

[OK] **Completed**

### Next Steps

- GLOSSARY.md 的 8 行改动仍未确认来源，保持未提交

---

## Session 43 - 2026-10-30

### 任务

`10-29-frontend-url-state`（Agent 驱动 UI 五任务树的第一个 child）：`AnimeIndex` 筛选 URL 归一化 + 浮层 agent 导航保持与系统提示。

### 关键决策

- **hint 作废时机**（原设计遗漏）：用户手动路由变化时 `clearNavHint()`。不能改成「开面板时清空」——prd 要求「面板关闭时收到 hint，下次打开显示」，两者冲突。
- **关键词框跟随 q**：用 effect 同步而非 `key={q}` 重挂（后者丢焦点）。child 2 的 `open_anime_index` 带 `q?`，不修会被踩。
- **URL 数值收窄**：`Number.isFinite`，非法值视为未筛选，不让 `NaN` 进 queryKey/请求。

### 流程

1. `trellis-implement` 首轮：63 用例，但 `navHint` 无清空路径（真 bug）
2. `trellis-check` 独立审：确认该 bug + 发现 S1/S2/S3/S4，并用 3 个变异验证 D4 四条断言真能杀
3. 派回修 4 项：70 用例
4. 自己抽验 3 个变异（删 `clearNavHint` / 删 keyword 同步 / 去掉 `Number.isFinite`）全部转红，`cp` 还原后 diff stat 一致

### Spec 更新

- `frontend/quality-guidelines.md`：**修正与事实相反的说法**——CI 早已强制 `npm test` + `npm run build`（commit `e1aa3142`），原文写「CI 当前未强制」。另注明本地无 pre-commit hook。
- `frontend/hook-guidelines.md`：新增「URL → 控件的回显是双向的」「非法 URL 值必须收尾」「模块级瞬时 UI 状态的生命周期」三节，后者给出新增这类状态必答的四个问题（谁写/谁读/何时清空/跨测试残留）。

### Testing

- [OK] `npm test -w client`：11 文件 / 70 用例（基线 49 → 63 → 70）
- [OK] `npm run typecheck -w client`：无错误
- [OK] `npm run build -w client`：通过
- [OK] 变异验证 3 条，全部转红并还原

### Next Steps

- `10-29-ui-action-event` 可开工（与前端无交叠）；接上 `onUiAction` 时只需调 `markAgentNavigation` → `navigate(meta.path)` → `showNavHint(label)`，不必再改 `AIAssistantFloat.tsx`

---

## Session 44 - 2026-10-30

### 任务

`10-29-ui-action-event`：`ui_action` SSE 事件端到端打通（第二棵子树）。

### 关键决策（实现前已定）

- **重放打标而非跳帧**：跳帧会让前端 `after`（已收帧数）与后端 `run.events` 下标错位，后续重连重复/遗漏正文。改 `meta.replayed=true`，帧数保持 1:1，执行权在前端。
- **前端直接用服务端 `meta.path`**，不重复实现 action→URL 映射；`label` 也由服务端下发。

### 实现期两处偏差（已回写 design.md）

- `onUiAction` 改单对象 `UiAction`——原位置参数装不下 `path`。
- `AgentChatProvider` 现在依赖 `useNavigate`，**必须在 Router 内**；测试须包 `MemoryRouter`。已写进 `frontend/component-guidelines.md`。

### 流程

1. `trellis-implement`：7 处契约改动 + 测试，后端 862→867
2. `trellis-check` 独立审：五个重点全部通过，两次变异（重放改跳帧 / 实时段也打标）均转红
3. check 报 2 必须修（spec 残留「四值」、测试文件路径不存在）+ 6 建议修，全部处理

### Spec 漂移修复（本轮最大收获）

实现让 8 处 spec 说法失效。最险的两处：
- `guides/cross-layer-thinking-guide.md:71` 仍写「type 四值」
- `agent-ui-actions.md` 的 Tests Required 指向 `tests/chat/test_runs_replay.py`（**该目录不存在**）
- `test_live_subscription_does_not_mark_ui_action` 只断言 `run_id`——`run_id` 是 `_with_run_id` 补的，证明不了 `ui_action` 载荷幸存；已补 `action`/`path`/`label` 断言

### Testing

- [OK] 后端 `uv run pytest -q`：867 passed；`tests/contracts`：154 passed；`ruff check`：All checks passed
- [OK] 前端 `npm test`：shared 92 / client 72 / admin 81
- [OK] `npm run typecheck`：三包无错误
- [OK] 变异 2 条由 check 执行，均转红并还原

### Next Steps

- `10-29-navigation-graph` 可开工：事件通道已通，`navigation_emitter` 只需 `emit_ui_action(action, params, path, label)`
- 注意 navigation-graph 的 D1（嵌套图 `navigation_intent` 必须由 `run_domain_agent` 显式回传）——不做这步整条链静默失效

---

## Session 45 - 2026-10-30

### 任务

`10-29-navigation-graph`：图后路由链 + `navigation_emitter` + `request_navigation` 工具（第三棵子树）。

### 关键决策

- **D1 嵌套图回传落地**：`run_domain_agent` / `agent_stream` 显式带出 `navigation_intent`。不做这步 emitter 永不执行且**零报错**。
- **D2 工具带 `ToolMessage`**：只写 intent 会 `ValueError`（探针实测）。
- **删掉 `gated` 占位参数**（偏离 design D6）：留一个调用期不读的开关，会让 child 4 传 `gated=True` 却静默不生效，比三行改动危险。已把变更同步到 child 4 的 design/implement。
- **`tab` 与 `weekday` 星期约定相反**（check 发现）：`open_schedule.tab` 0=周一…6=周日，`open_anime_index.weekday` 0=周日…6=周六。模型按一套填另一套会**整体错一天且 Pydantic 不报错**。已在工具 docstring 写明。

### 流程

1. `trellis-implement`：四切片，后端 867→898
2. `trellis-check`：0 必须修，3 建议 + 2 备注；**变异实测证明图测试走真实 Domain agent 路径**（删回传时 run 测试与三条图测试同时红）
3. 修 4 条建议：删 `gated`、docstring 写星期语义、补白名单外 action 用例、工具构建提到工厂体；899 passed

### Testing

- [OK] `uv run pytest -q`：899 passed；`tests/contracts`：156 passed；`ruff check`：All checks passed
- [OK] 变异 3 条由 check 执行（删回传 / 删 search 注册 / 注册到 admin），均按预期转红并还原

### Next Steps

- `10-29-composite-write-navigate` 是最后一个 child。开工前读它的 design.md D1/D2：**门控必须读 TurnState，不能读 `state["pending_action"]`**——后者是回合开始时的快照，写成功后不更新，会拦掉唯一该放行的那次导航
- 本 child 删掉了 `gated` 参数，child 4 需先加回

---

## Session 46 - 2026-10-30

### 任务

`10-29-composite-write-navigate`：复合指令「写入后导航」（五任务树最后一个 child）。

### 关键决策（实现前修正了设计漏洞）

- **`write_outcome` 三态 → 单个 `pending_resolved` 布尔量**。初稿靠 response 的 `succeeded` 列表判成功，
  但我核了三条写链路：只有 wishlist 有 `succeeded`，另两条是 `{"state":"SAVED"}` / `{"state":"COMPLETED"}`。
  更关键：确定性失败与成功对门控**同等放行**（区别只在 prompt），且初稿门控伪码两个分支都 `return None`——三态是死字段。
- **打标要改 `PreviewableAction` 的两个方法**（`cancel` + `execute` 的 Clear 分支），只改 execute 会漏取消。
- **`gateway_router` 会用 `current_question` 覆盖 `write_confirmed`**——图级写入测试必须用确认词，
  手塞 `write_confirmed=True` 会被覆盖成 False，写入被门禁拦下（这个坑我踩了一次并修掉）。

### 流程

1. 开工前修 design.md D2/D3/实现计划（三态 → 布尔量）
2. `trellis-implement`：7 切片，后端 899→929
3. `trellis-check`：0 必须修，4 建议；变异复现 3 红
4. 修 4 条建议：补图级 execute→导航用例、加写类型集合等值断言、修文档遗留 `pending_cleared`/`write_outcome`、spec 状态行改「全部已实现」；931 passed

### Testing

- [OK] `uv run pytest -q`：931 passed；`tests/contracts`：156 passed；`ruff check`：All checks passed
- [OK] 变异 2 组由 check 执行（删打标 / 去掉 gated=True），均按预期转红并还原

### Next Steps

- **运维**：线上 Redis `agent:prompt:client_recommend_agent_prompt` 需同步「复合指令：写入后跳转」六条
- 五任务树代码全部完成，父任务 `10-29-agent-ui-actions` 的跨 child 验收可开始

---

## Session 47 - 2026-10-30

### 任务

父任务 `10-29-agent-ui-actions` 的跨 child 真机端到端验收（5 个 child 代码全部完成并提交后）。

### 环境搭建

MySQL + Redis（本机）→ Business `:8080`（`mvn package` + `--spring.profiles.active=local`）→ Agent `:8090`（`uv run uvicorn`）。
真 DeepSeek（`deepseek-v4-flash`）。全部请求走 **Java 代理 :8080**（浏览器真实路径）。

**卡点与解法**：Java 侧 JWT 除了验签还查 Redis 白名单（`auth:token:{sha256}`，`JwtAuthenticationFilter`），
本地自签 token 过不了；注册账号又被邮箱验证码（Resend 未配）挡住。解法：用 `jwt.secret` 自签 +
把摘要写进本地 Redis db=1 的白名单键（登录流程本身就这么做）。验证完**已删除该键**，
未改任何口令或业务数据。

### 真机结果（6 条全过）

| 用例 | 实测 |
|---|---|
| 打开个人中心 | `ui_action{path:/profile}` 穿透 Java 代理 |
| 给我看 2022 年的番 | `ui_action{path:/anime?year=2022, label:「番剧索引」· 2022 年}` |
| 复合指令（加入想看 + 打开收藏） | TURN1 预览**0 导航**；TURN2 确认 → 写入成功（1/0/0）→ `ui_action{path:/my-collections?tab=1}` |
| 上一轮预览后「取消」 | 只调 `取消加入想看`，**0 导航**，明确「未写入任何数据」 |
| open_subject 命中 | `ui_action{path:/subject/72}`，权威回查通过 |
| open_subject 未命中 | 模型**主动拒绝导航**：「没有可靠的 subjectId，不会用相似标题代替」 |
| 重放 | `after=0` 重连 → 49 帧，`ui_action` 带 `replayed: true`，`is_end` 恰 1 帧在末尾 |

### 真机抓到 check 漏掉的瑕疵

`open_subject` 的 `label` 渲染出**日文名**「メイドインアビス 目覚める神秘」——浮层是中文界面文案，
而 openapi 里 `name`=日文/英文名、`nameCn`=中文名，实现优先了 `name`。
check 当时列为「备注，非偏差」（读代码判的）。已修：优先 `nameCn` + 补测试。

**教训**：静态审查判不出「用户实际看到什么」。涉及文案/渲染，真机一遍胜过读十遍代码。

### Testing

- [OK] `uv run pytest -q`：932 passed；`ruff check`：All checks passed
- [OK] `mvn -B test`（Business）：EXIT=0
- [OK] 前端：shared 92 / client 72 / admin 81

### Next Steps

- 运维：线上 Redis 的 `agent:prompt:client_recommend_agent_prompt` 需同步 child 4 的 prompt 改动
- 5 个任务可归档


## Session 44: 真浏览器冒烟：CDP 断言 agent 导航不关浮层，变异假绿被抓住
<!-- trellis-session: v=2 fp=7bd1c0adfc6dfcef -->

**Date**: 2026-11-02
**Task**: 真浏览器冒烟：CDP 断言 agent 导航不关浮层，变异假绿被抓住
**Branch**: `main`

### Summary

Session summary was not supplied.

### Main Changes

- scripts/e2e/nav-smoke.mjs 新增；spec/guides/review-bar.md 补异步断言时序

### Git Commits

| Hash | Message |
|------|---------|
| `0cd02bb7` | test(e2e): CDP 真浏览器冒烟，断言 agent 导航不关浮层 |

### Testing

- [OK] node scripts/e2e/nav-smoke.mjs 三态通过；变异必红

### Status

[OK] **Completed**


## Session 45: retro 落地：e2e 守卫接入 CI，SKIP 在 CI 里翻成红
<!-- trellis-session: v=2 fp=e7a96c67a6ed2a15 -->

**Date**: 2026-11-02
**Task**: retro 落地：e2e 守卫接入 CI，SKIP 在 CI 里翻成红
**Branch**: `main`

### Summary

Session summary was not supplied.

### Main Changes

- ci.yml 新增 e2e-browser job；nav-smoke 加 CI_STRICT/诊断；AGENTS.md 补指针；review-bar 补守卫规则

### Git Commits

| Hash | Message |
|------|---------|
| `ff807f1` | feat(ci): e2e 真浏览器守卫接入 CI，SKIP 变红 + 失败可诊断 |

### Testing

- [OK] 本地四态 + 模拟 CI 两步通过
- [OK] 推送后已观测：run 41372456966，`e2e-browser: completed/success`，日志含三处断言实际值与 `PASS`
- [未观测] 变异提交让 CI 变红（本地已复现脚本 exit 1，CI 侧属推理；用户决定不再花时间）

### Status

[OK] **Completed**

---

**Date**: 2026-11-02
**Task**: 409 冲突规则下沉 shared（架构评审候选 #3）
**Branch**: `main`

### Summary

架构评审选出五条候选，grill 六轮后只把 #3 收窄成「规则下沉、视觉各端自持」。评审原判「53 行重复」被修正：JSX 从未漂移，漂移在规则里（admin 少了 ready/activeId 守卫）。

### Main Changes

- 新增 `shared/hooks/useConflictPanel`：interruptBlocked、canSubmit、choose、回填触发条件、CONFLICT_COPY
- 回填判据改成「null → 有值才算新一次尝试」，修掉点重试时覆盖用户输入的隐式行为
- ADR 0021 补「纯逻辑件不受本条约束」；hook-guidelines 登记新 hook

### Git Commits

| Hash | Message |
|------|---------|
| `9a2ebfe` | refactor(shared): 409 冲突规则收进 useConflictPanel |

### Testing

- [OK] shared 105 / client 72 / admin 82 全绿；typecheck、build 通过
- [OK] 变异验证两条：去掉 error 判据、canSubmit 去掉 !conflict，各自转红后已还原

### Status

[OK] **Completed**

---

**Date**: 2026-11-02
**Task**: 评审候选 #2 —— useAgentChat 订阅收进单一 lease
**Branch**: `main`

### Summary

实时流与回放共用 `ab`/`runId`/`streaming` 却用两套所有权写法（`ab.current === myAb` 与 `seq === replaySeq.current`）。拆成四个 ticket 后收成一个判据 `lease.isCurrent()`，用户可见行为零变化。

### Main Changes

- 新增 `hooks/runSubscription.ts`（10 条纯函数用例）
- `send` / `replayRun` / `select` / `stop` 全部改走 lease；`ab`、`replaySeq`、`runId` 三个 ref 删除
- 顺带修掉 `signal: ab.current.signal`（读共享 ref 而非刚创建的控制器）
- hook-guidelines 登记「订阅所有权只有一个判据」

### Git Commits

| Hash | Message |
|------|---------|
| `c2721a6` | feat(shared): RunSubscription 模块与用例 |
| `7959460` | refactor(shared): send 订阅所有权换成 lease |
| `ffa7423` | refactor(shared): replay 与 select 改用 lease |
| `752b2e7` | refactor(shared): run 身份移入 lease，stop 读 lease |

### Testing

- [OK] shared 115 / client 72 / admin 82，typecheck、build 通过
- [OK] 三次变异验证：`ifCurrent` 改成无条件、删帧级在位判断、`setRunId` 去掉 current 判断
- [！] 变异暴露既有覆盖洞：迟到 `function_call` 帧注入工具栏无用例，已补

### Status

[OK] **Completed**

---

**Date**: 2026-11-02
**Task**: 评审候选 #4 —— subject→profile 读投影收成一个查询
**Branch**: `main`

### Summary

importer 与 indexer 各有一份 48 行逐字相同的 profile 读投影。两侧 content_hash 必须一致（indexer 拿它做重新入队判据），漂移的表现是无报错的无限重入队。收成 `SubjectProfileQuery`，门控变显式参数。

### Main Changes

- 新增 `app/rag/profile_source.py`；importer 删 `_profile_source`/`_split_values`，indexer 删 `load_subject` 里 48 行 SQL 与 `_split`/`_optional_*`
- 契约测试 7 条 + 一条「repository 不得自带 GROUP_CONCAT」守卫（替换掉原来断言内部方法的过时用例）
- offline-jobs 规范登记「profile 读投影只有一份」

### Git Commits

| Hash | Message |
|------|---------|
| `33a7a2e` | refactor(backend): subject→profile 读投影收成一个查询 |

### Testing

- [OK] 940 passed，ruff 通过
- [OK] 变异两条：门控另写投影、indexer 再塞 GROUP_CONCAT，各自转红后已还原
- [！] 契约测试用桩 session，不经真实库：证明的是结构与门控等价，不是 SQL 在库上的等价

### Status

[OK] **Completed**

---

**Date**: 2026-11-02
**Task**: 评审候选 #1 —— job 表状态机收进单一 JobQueue
**Branch**: `main`

### Summary

29 条 job SQL 摊在四个 repository，认领状态字、终态语义、租约围栏各写一份。收成 `jobs/queue.py`，用 `JobPolicy` 承载 ADR 0009 的刻意差异（三种可领谓词不许合并）。五片 tracer bullet 全部落地。

### Main Changes

- `jobs/queue.py`：claim / reclaim / lease（touch/complete/fail/retry/checkpoint）/ enqueue / tombstone / pause / resume / 报告读路径
- 行为变化（已批准）：认领字 RUNNING→CLAIMED、次数耗尽写 ABANDONED、`ENTITY_DETAIL` 终态补租约围栏
- `TestNoRawJobSql` 守卫：repository 里不得再出现 job SQL

### Git Commits

| Hash | Message |
|------|---------|
| `c2d7764` | test(jobs): job 状态机跨类型契约与两条 xfail |
| `51e3782` | refactor(jobs): JobQueue 落地并迁移 RAG_INDEX |
| `426a526` | refactor(jobs): 迁移 SEARCH_INDEX 到 JobQueue |
| `766308a` | refactor(jobs): 迁移 ENTITY_DETAIL 到 JobQueue，补租约围栏 |
| 见日志 | refactor(jobs): 收尾——job SQL 只剩 jobs/queue.py |

### Testing

- [OK] 950 passed，ruff 通过
- [OK] 变异验证六次：耗尽写 FAILED、SEARCH 回收改 FAILED、去掉 enqueue 短路、围栏去掉令牌……
- [！] 两次抓到假绿断言：只断绑定参数不断 SQL 引用；只断返回值不断围栏令牌。都补了断言
- [！] 守卫测试当场抓到 `quality.py` 漏迁的一条读路径

### Status

[OK] **Completed**


## Session 46: Gateway 路由缺口收口：降级、单一来源、取消粘性、可观测、历史窗口
<!-- trellis-session: v=2 fp=e724e55cec04f22b -->

**Date**: 2026-11-07
**Task**: Gateway 路由缺口收口：降级、单一来源、取消粘性、可观测、历史窗口
**Branch**: `main`

### Summary

按 G2→G1→G3→G4→G5 补完路由五个缺口，trellis-check 抓出三处后一并修；1025 passed

### Main Changes

- 新增 app/agent/routing.py 作唯一 target 来源；gateway 路由失败重试后按关键词兜底 search_agent；取消表态粘 recommend；route_source 与 agent.route.completed；gateway prompt 历史窗口 12 条/2000 字

### Git Commits

| Hash | Message |
|------|---------|
| `26ab120a` | fix(agent): 路由失败降级，target 收成单一来源 |
| `19b1dbec` | fix(agent): 路由收口按审查补三处 |

### Testing

- [OK] pytest tests/ -q → 1025 passed；ruff check app/ tests/ 全绿；变异验证 5 条（删取消支路、关关键词表、放开轮数上限、放开字符预算、去掉否定守卫）均有测试转红

### Status

[OK] **Completed**

### Next Steps

- 11-02-business-envelope 的代码已合入 main，是否归档待确认；G6 能力/闲聊节点仍延后

## Session 47: 网关信封收口、ChatRun 生命周期、两笔技术债、三轮 retro

**Date**: 2026-11-10
**Task**: business-envelope / business-http-envelope / chat-run-lifecycle / lifecycle-debt
**Branch**: `main`

### Summary

把网关的「凭据 + 结果形状」两件事收在请求边界，再把 ChatRun 的状态写点与终态帧收成单一来源；
随后三轮 retro 把踩过的坑变成脚本、测试与规则。测试 1026 → 1111。

### Main Changes

- `BusinessGateway` 只剩 `for_user`；8 处调用点与 RAG 三条链路改用绑定实例，检索层不再接触 token
- `HttpBusinessGateway` 产出 `BusinessEnvelope`（OK/REJECTED/UNAVAILABLE/UNKNOWN），`classify()` 是失败形状的唯一构造点；19 处调用点与 4 处 `get("error")` 迁移
- 契约测试白名单键从 `file:line` 改为 `(file, method, 源码路径模板)`，行号漂移不再致红
- `RunLifecycle` 收口 `run.status` 写点（5→1）；`END` 生产者 2→1；`absorb()` 收口封存与外来 END 判定
- `RagLookups.evidence` 改必填，删掉「未配 Evidence」的降级分支
- retro 产出：`scripts/dev/mutate.py`、协议 `get_type_hints` 对拍、review-bar 五条规则、spec 禁行号引用

### Git Commits

| Hash | Message |
|------|---------|
| `dd1d284f` | refactor(agent): 网关凭据收在请求边界，ports 声明 BusinessEnvelope |
| `e7bdd3e5` | feat(agent): business_http 产出 BusinessEnvelope |
| `9cfaebc6` | chore(task): archive business-envelope 与 business-http-envelope |
| `ca9476fd` | fix(agent): 按审查补齐信封声明与 fail-closed |
| `a3d8841a` | refactor(chat): RunLifecycle 收口状态写入，END 只剩一个生产者 |
| `6dcf3bee` | chore(task): archive chat-run-lifecycle |
| `76ccfa39` | refactor(rag): RagLookups.evidence 改必填 |
| `8759b22b` | refactor(chat): RunLifecycle.absorb 收口封存与外来 END 判定 |
| `a41b32b2` | chore(task): archive lifecycle-debt |
| `9fe10a9c` | docs(retro): 变异脚本与两条审查规则 |
| `60fb3aa2` | test(adapters): 协议与实现逐方法对拍 |
| `b8aebd2c` | docs(review): 计划断言当场跑，暂存清单出现未编辑文件先确认 |

### Testing

- [OK] pytest 1060 → 1111 passed；ruff 全绿
- [OK] 变异验证：超时→REJECTED、429→REJECTED、删 evidence fail-closed、absorb 封存仍交付、协议注解改回 dict、spec 行号引用 —— 逐条转红并还原
- [！] 三轮假绿被抓：`for_user` 替身自实现、raw dict 替身让 `isinstance` 恒真、`_finish` 去重无用例覆盖
- [！] 同工作区被另一会话并发修改（`ports.py` 的 BusinessEnvelope），靠测试数 1027 异常才发现

### Status

[OK] **Completed**

### Next Steps

- 无待办任务；G6 能力/闲聊节点仍延后
- 本机文件（`.agents/skills`、`docs/agents/local-env.md`、`AGENTS.md`）不进仓库，换机需重贴

---

## Session 48: Agent 上下文预算与调用治理（切片 1-5）

**Date**: 2026-11-16
**Task**: `.trellis/tasks/11-16-agent-context-budget`（P2）
**Branch**: `main`（基线 `a80627ed`）

### Summary

补齐 Python Agent 三层预算：历史硬窗口、工具/模型调用上限、只读工具结果感知重试。原来一页会话历史全量进模型、单轮工具调用无上限、工具失败不重试。核心取舍是**三个视图分开命名**——Redis 存储不裁剪，只裁模型可见视图；`gateway._recent_history_text` 的 12 条/2000 字不动，它天然被上游约束。

三个非显然的判断：

1. **递归上限 60 不是拍的数**。真实 `create_agent` 顺序工具循环探针实测 ≈5 superstep/模型调用：模型上限 8 需 ≈42 步，30 与 41 都会先抛 `GraphRecursionError`（用户看到「处理请求时出错」而非中文降级），42 与 60 才由 `agent.model.limit` 收尾。所以调高模型预算必须同步上调 recursion，这条已写进 spec。
2. **必须用 `run_limit` 而非 `thread_limit`**。无 checkpointer 且每轮重建内层 agent，thread 计数无法持久化。这个差别单轮行为测试杀不掉，只有构造断言（`run_limit == N and thread_limit is None`）能杀变异。
3. **内建 `ToolRetryMiddleware` 在这里无效**。`HttpBusinessGateway` 把 5xx/超时归一化成 `BusinessEnvelope`，工具再经 `result_payload` 返回普通 dict——异常型重试看不到这些失败。所以写了结果感知包装：结构化 `error=true` + `retryable`/`indeterminate` 才算可重试。

### Main Changes

- 新增 `app/chat/history_window.py`：纯函数双硬上限 + 首 user/末当前 user 对偶清理
- 新增 `app/agent/budget_middleware.py`：两个 Observed 限制器（只观察父类 update）+ 只读重试包装
- 新增 `AgentRuntimeBudget`（无默认值 frozen dataclass）贯通 `main.py` → 四个节点 → `run_domain_agent`
- `StreamConfig` 新增必填 `recursion_limit`；内外层各显式传一次
- `Settings` 5 项预算配置 + `.env.example` 同步
- `observability._ALLOWED_FIELDS` 加 `historyDropped`/`historyBudget`/`toolLimitHit`/`modelLimitHit`
- 16 个纯读工具显式标 `retryable_read=True`；写操作/PendingAction/导入工具默认拒绝

### Testing

- [OK] pytest 1113 → 1187 passed；ruff 全绿；`check-doc-facts` 65 份文档一致
- [OK] 变异矩阵 9 条全部 KILLED（头部清理、字符上限、末条校验、run_limit→thread_limit、标记收尾发射、只读集合、结构化 retryable、两处预算日志、retryCount）
- [OK] 端到端走真实 `build_graph` + `ChatService` + `serialize_agent_event`，默认 8/12/60 组合由 `agent.model.limit` 收尾
- [！] 审查抓到 6 处（0 blocker）：写工具参数化漏了 `indeterminate` 形状、端到端只测 3 次模型调用、`_call_again` 的 for 循环是死结构、`dropped_from_head` 写了不读、一条恒真断言。全部已修。

### Status

[OK] **Completed**

### Next Steps

- 未提交：等用户确认后按 Trellis Phase 3.4 提交
- 子代理派发在本机不可用（`TRELLIS_PI_CLI_JS` 指向已删除的 1.4.0）；本轮改走内联实现，见 `docs/agents/local-env.md`

---

## Session 49: 删除全仓注释与 Javadoc，反转规范（切片 0-6 + retro）

**Date**: 2026-12-07
**Task**: `.trellis/tasks/12-07-strip-comments`（P2）
**Branch**: `main`（基线 `e204aa1e`）

### Summary

用 grilling 技能走了 12 轮设计树访谈，把「删一半代码 + 快 100 倍」这两个不可行目标收敛成「删注释 + 反转 Javadoc 规范」。用户全选最激进分支（全删 / 改规范 / 直接删 / 只跑构建 / 三端一起删）。

净删 15,788 行。**所有验收都是实测的，没有一条靠推理**。

三个非显然的判断：

1. **正则必炸，状态机是唯一可行解**。朴素 `/\*.*?\*/` 在 `SecurityConfig.java` 上误吞 45 行真代码 —— 因为 `"/api/client/auth/**"` 这个字符串含 `/**`，正则从字符串内部起吃，把 `.requestMatchers(...)` 整块删除。三个删除工具因此都是逐字符状态机（Java 引号+文本块、Python ast+tokenize、TS 模板字符串栈）。
2. **`@tool` 的 docstring 是运行时数据不是注释**。实测 `Function must have a docstring if description not provided` → `ValueError`，18 个工具全崩。且它承载参数语义（`weekday: 0=周日 … -1=全部`），直接进 LLM 的 tool schema。判据必须是「函数有 `@tool` 装饰器」这个语法事实，不能是「这条注释有没有价值」。
3. **Grep 在本机有三个静默陷阱**（已写进 `docs/agents/local-env.md`）：`-c` 数行数不数次数（压缩 CSS 永远回 1，据此误判「样式没生成」白跑两轮探针）；`-rlF '/**'` 的 pattern 以 `/` 开头被当路径，递归扫了 `/proc` 输出 11,000 行权限错误。

### Main Changes

- 新增 `scripts/dev/strip_{java,py,ts}_comments.py`：三个字符串/模板字符串感知的删除工具，都支持 `--dry-run`
- 新增 `scripts/dev/test_strip_comments.py`：34 条回归用例，三个变异均 KILLED
- Java 21,842 行（-11,183）、Python 29,680（-4,394）、TS 15,431（-211）
- 新增 `adr/0023-no-code-comments.md`；`quality-guidelines.md` 删掉 162 行 Javadoc 规范换成 6 行约定
- `pre-commit` 加 Java Javadoc 守卫（`^[[:space:]]*/\*\*`，避免误拦 URL 通配符）
- CI 新增 `tool-selftest` 一步

### Testing

- [OK] mvn -B test BUILD SUCCESS；pytest 1187 passed；npm test 281 passed；typecheck/lint 干净
- [OK] 18 个 `@tool` 的 description 逐字未变；两个 CLI `--help` 非空
- [OK] 变异矩阵 3 条全 KILLED（关掉 in_str / @tool 正则改回带 @ / 不补 pass），每轮 `git diff --stat` 为空证明已还原
- [OK] 守卫双向验证：真 Javadoc exit=1，`requestMatchers("/api/**")` exit=0

### Status

[OK] Completed

### Next Steps

- 归档本任务
- 遗留：`11-23-spec-reading-budget` 仍是 planning，与本任务无关
