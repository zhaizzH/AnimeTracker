# 架构评审：AnimeTracker 可加深的模块

## Goal

对 `backend/agent`、`backend/business`、`frontend` 做一次深模块评审：找出接口复杂度接近实现复杂度、或不变式无 owner 的模块，产出候选清单与已核实的证据。**本轮不实施重构。**

可视化报告：同目录 [`review.html`](./review.html)（Tailwind + Mermaid CDN，直接双击打开）。

## Requirements

- 候选必须带 `file:line` 证据，且证据在写结论前被复现过（读码 ≠ 观测，见 [guides/review-bar.md](../../spec/guides/review-bar.md)）。
- 与既有 ADR 冲突的候选必须显式标注，并区分「ADR 说的就是对的」与「ADR 该重开了」。
- 明确列出**不该做**的候选，避免下次评审重复提出。

## 结论：五个可加深候选

| # | 模块 | 核心证据 | 加深方式 | strength |
|---|---|---|---|---|
| 1 | `job` 表队列 | 29 条 `job` SQL 摊在 4 个 repository；`LEASE_EXPIRED` 回收语句抄 3 份；claim 路径 4 条；`app/entities/ports.py:79-140` 两个协议 0 引用 | 一个 `JobQueue`，`claim/complete/retry/abandon`；三种可领谓词作为按 `type` 的显式策略参数 | Strong（但受 ADR 0009 约束） |
| 2 | `frontend/packages/shared/src/hooks/useAgentChat.ts` | 395 行 8 件事 / 8 个 ref；实时流与回放共用 `ab`/`runId` 却用两套所有权写法（`ab.current === myAb` vs `seq === replaySeq.current`）；测试已按 5 个关注点分文件（989 行），`replay.test.tsx` 独自吞掉 3 件事 | 抽私有 `runSubscription`（`start/stop/ownedBy`）独占 `ab`/`runId`/`streaming`，hook 只留会话/历史/notice/冲突 | Strong |
| 3 | 409 冲突面板 | client 与 admin 18 行 JSX 逐字相同，两侧共约 53 行重复；已漂移（admin 少了 `ready`/`activeId` 守卫与「思考中…」占位） | 冲突面板 + `submit/choose/回填` 收进 `shared/components` | Strong |
| 4 | subject→profile 读模型 | `jobs/importer/repository.py:666-693` 与 `jobs/indexer/repository.py:121-169` 的 48 行 `GROUP_CONCAT` 子查询逐字相同；hash 不等 → `jobs/indexer/main.py:169-190` 重新入队，形成无报错面的循环 | 一个 `SubjectProfileQuery` 拥有读投影与 hash 稳定性；`type=2 AND nsfw=0` 变显式参数 | Strong |
| 5 | 浮层保持顺序 | `markAgentNavigation → navigate → showNavHint` 的次序横跨 `agentNavigation.ts`、`AgentChat.tsx:44-51`、`AIAssistantFloat.tsx:24-32`，只由注释和真机 CDP 冒烟保证 | 合成 `agentNavigate(path, label?)`，顺序变实现细节 | Strong |

另有两条 Worth exploring：

- `app/chat/runs.py`：`ChatRun` 8 个可变公开字段，`run.status` 有 5 个写点；终态 `END` 帧有两个生产者，`runs.py:326` 丢掉 `streaming.py:164` 产出的那个，规则只写在注释里。
- `app/agent/ports.py:20-58`：`BusinessGateway` 7 个方法全部返回 `dict | list | None`，导致信封键名在 `rag/authority.py:15-48`、`rag/entity_resolution.py:62-84`、`agent/client/actions/subject_resolution.py:298-308` 三处各自猜；`token` 作为每调用实参重复 8 次。

## 明确不采纳

**两端重复的 `ui/*` 原语**：17 个文件逐字节相同、78 个 import 站点，但 5 个原语在某一端已 0 引用（client 的 `card`/`breadcrumb`/`radio-group`/`switch`，admin 的 `badge`），说明副本从未同步。抽 shared 省的是没人付的同步税，却把两个独立 app 的样式定制绑在一起。ADR 0021 已裁决，删除测试不通过。

## 更正记录（2026-11-02）

初版报告把 #1 的重试谓词差异写成缺陷：「backfill 把 `next_retry_at IS NULL` 当可领，另外两处当终态，已跑出相反答案」。

**这条结论是错的。** ADR 0009 明确记载三种 claim 谓词**故意不同**：`ENTITY_DETAIL` 必须保留 `IS NULL`，因为 backfill 用 `next_retry_at=NULL` 表示「解除暂停、立即可领」（`jobs/backfill/repository.py:232-268` 的 `pause()`/`resume()` 就是这么实现的）；把它统一会造成「无退避重试到耗尽」或「暂停后永不恢复」。

#1 仍然成立的部分只是**代码重复**：三份租约回收语句、四条 claim 路径、两个 0 引用的协议。任何 `JobQueue` 设计都必须把谓词差异当参数而不是当 bug 修掉。教训已落 `guides/review-bar.md` 同类判据：与既有 ADR 冲突的结论，先读 ADR 再报。

## 验收标准

- [x] 每个候选带 `file:line`，关键证据经过复现：`LEASE_EXPIRED` 三处、`SKIP LOCKED` 四条、`entities/ports` 0 引用、`semantic_search_for_version` 只在 `getattr` 出现、`runs.py:326` 丢弃 END、两份 `GROUP_CONCAT` 逐字相同、admin `submit` 缺 `ready` 守卫、`?page=abc` → `NaN`（静态读，未跑）
- [x] 与 ADR 的冲突已标注（#1 → ADR 0009；#3 → ADR 0021 允许）
- [x] 列出不该做的候选及理由
- [x] 报告落盘到本目录

## 后续入口

挑定一个候选后，从 `/grill-with-docs` 进主流程（同窗口，不清上下文）：用它问清接口形状、接缝位置、哪些测试能留下。多会话体量（#1）走 `/to-spec → /to-tickets`，并按 Trellis 建子任务；单会话体量（#3、#5）直接 `/implement` + `/tdd`。
