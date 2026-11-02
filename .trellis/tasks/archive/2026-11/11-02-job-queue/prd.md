# job 表状态机收进单一 JobQueue

来源：架构评审候选 #1（[archive/2026-11/11-02-architecture-review](../../archive/2026-11/11-02-architecture-review/prd.md)）。ADR 0009 记录过「统一 job 表」的决策与其陷阱，必须先读。

## Problem Statement

`job` 表的状态机写在四个 repository 里，共 43 条 SQL 语句（`backfill` 16、`indexer/search` 16、`indexer` 9、`importer` 2）。同一套 `PENDING → 认领 → COMPLETED | FAILED(next_retry_at) | 终态` 被手写了四遍，且已经在三处产生非刻意的分歧：

| 维度 | `RAG_INDEX` | `SEARCH_INDEX` | `ENTITY_DETAIL` |
| --- | --- | --- | --- |
| 认领后的状态字 | `RUNNING` | `CLAIMED` | `CLAIMED` |
| 次数耗尽 | 停在 `FAILED`（靠 `attempts < max_attempts` 变相终止） | `ABANDONED` | `ABANDONED` |
| 终态写入的围栏 | `updated_at=:lease_updated_at` | `claimed_at` + `attempts` | **只判 `status='CLAIMED'`，无租约围栏** |
| 过期租约回收 | 3 份近似语句，错误码都写死 `LEASE_EXPIRED` | 同上 | 同上 |

`LEASE_EXPIRED` 回收语句抄了三份（`jobs/indexer/repository.py:74-81`、`jobs/indexer/search_repository.py:136-146`、`jobs/backfill/repository.py:118-124`），四份 claim 都自带 `FOR UPDATE SKIP LOCKED`。

**必须保留的差异**：ADR 0009 明确记载三种可领谓词故意不同 —— `RAG_INDEX`/`SEARCH_INDEX` 的可领分支不含 `next_retry_at IS NULL`，`ENTITY_DETAIL` 必须保留（backfill 用 `NULL` 表示「解除暂停、立即可领」，见 `jobs/backfill/repository.py:232-268`）。把它们「统一」正是 ADR 点名的坑：会造成无退避重试到耗尽，或暂停后永不恢复。

所以这次要消掉的是**fencing 与状态迁移的重复**，不是谓词差异。

## Solution

一个 `jobs/queue.py::JobQueue`：一套状态机 + 每 type 一份策略参数。

```python
class JobQueue:
    def enqueue(self, *, job_type, entity_kind, entity_id,
                index_version="", content_hash="", payload=None) -> EnqueueResult
    def claim(self, job_type, limit) -> list[Lease]

class Lease:                     # 一次认领的凭据
    job_id: int
    def touch(self) -> None       # 续租（长任务）
    def complete(self, *, source_hash: str | None = None) -> bool
    def fail(self, *, code: str, message: str, retryable: bool) -> bool
    def tombstone(self) -> bool
```

策略差异集中在模块内一张私有表里，每个 type 只声明真正不同的开关：认领状态字、次数耗尽后的终态、是否用 `next_retry_at=NULL` 表达「立即可领」。

**围栏统一**：所有终态写入都带租约围栏（`claimed_at`/`updated_at` 与认领时一致），`bool` 返回值表示「我是否仍拥有这个任务」。这让 `_mark_search_failure` 之类的调用方不必自己判。

`ENTITY_DETAIL` 的 `mark_completed` 当前**没有围栏**（`jobs/backfill/repository.py:167-185` 只判 `status='CLAIMED'`），迁移时补上——这是一处行为变化，见下方 Testing Decisions。

## User Stories

1. 作为维护者，我希望状态迁移只写一遍，这样加一个任务类型只是加一行策略，而不是复制四份 SQL。
2. 作为维护者，我希望「写入终态前必须证明我还持有租约」是所有人共享的围栏，这样被回收的 worker 不会覆盖别人的结果。
3. 作为维护者，我希望三种可领谓词的差异是显式参数而不是散落的 `WHERE` 尾巴，这样 ADR 0009 的陷阱靠类型表达而不是靠注释传承。
4. 作为维护者，我希望新增一条 job SQL 会被守卫测试拦下，这样第五个 repository 不会再长出第五份状态机。
5. 作为运维，我希望 `LEASE_EXPIRED` 的回收语义只有一处，改租约时长不必改三个文件。
6. 作为运维，我希望暂停/恢复（`ENTITY_DETAIL` 用 `next_retry_at=NULL`）在重构后仍然可用。
7. 作为用户，我希望索引与回填任务在重构前后行为一致：同样的重试次数、同样的退避、同样的终止条件。
8. 作为 agent，我希望重构分片落地，每一片都能独立跑绿灯，而不是一个跨四文件的原子大爆炸。

## Implementation Decisions

- 新模块 `backend/agent/jobs/queue.py`，不含 CLI、不含业务逻辑，只做状态机与围栏。
- 状态字：`CLAIMED` 作为统一认领态。`RAG_INDEX` 现在写 `RUNNING`，迁移时**保留读取兼容**（认领查询同时认 `RUNNING` 与 `CLAIMED`），待存量跑完后由单独的 ticket 收掉。
- 次数耗尽终态统一为 `ABANDONED`；`RAG_INDEX` 当前停在 `FAILED`，迁移时改为 `ABANDONED`，`FAILED` 仅表示「还有重试配额」。
- `enqueue` 承接现在的两条幂等路径：`_upsert_index_job`（SQL 判 `UNCHANGED`）与 `SearchIndexJobRepository.enqueue`（Python 判 + `ON DUPLICATE KEY UPDATE`），输出统一的 `EnqueueResult(status, content_hash)`。
- `TOMBSTONE`（`SEARCH_INDEX` 的删除标记）保留为独立迁移 `tombstone()`，不复用 `FAILED`（ADR 0009 约束）。
- 各 repository 保留自己的类与公开方法签名，内部改为委托 `JobQueue`；调用方（`jobs/*/main.py`）零改动。
- 暂停/恢复留在 backfill repository（它是 `ENTITY_DETAIL` 专属的业务动作），但读写 `next_retry_at` 的语义写进策略注释。
- 迁完后加守卫测试：`jobs/**/repository.py` 源码不得出现 `FROM job` / `UPDATE job` / `INSERT INTO job`。

## Testing Decisions

- 好测试：只从 `JobQueue` 的接口观察行为（认领、完成、失败、重试、耗尽、围栏拒绝），不读内部字段、不 grep SQL 语义。
- **先写特征测试（characterization）**：在动代码之前，把三个 type 的现有行为用测试钉住——认领顺序、`attempts` 递增时机、退避是否写入、耗尽后的状态、过期租约回收、暂停/恢复。这些测试跑在**现有实现**上先绿，作为重构的安全网。
- 行为变化的唯一一处：`ENTITY_DETAIL` 的 `complete()` 加上围栏。钉住它的用例是「过期 worker 迟到完成被拒绝」；这条在特征测试阶段写成 `xfail(strict=True)`，迁移完成后转正。
- 先例：`backend/agent/tests/jobs/` 下已有按 type 分的测试文件；沿用它们的桩 session 写法。
- 变异验证：把围栏条件从终态写入里删掉 → 「迟到完成被拒绝」必须转红。

## Out of Scope

- 不改 `job` 表结构（不动 DDL）。`RAG_INDEX` 的 `RUNNING → CLAIMED` 靠兼容读取过渡，不写迁移脚本。
- 不改三个 worker 的 CLI、报告格式或退出码
- 不改 importer 的 `_upsert_subject`/`_profile_source` 等业务写入（只把 `job` 的入队交给 `JobQueue`）
- 不合并 `RAG_INDEX` 与 `SEARCH_INDEX` 两种任务类型（ADR 0009 允许共存）
- 不动 `scheduler`

## Further Notes

这是四条候选里唯一动生产队列状态的，按 expand–contract 推进：先特征测试（不动代码）→ 一个 type 一片迁移 → 最后收掉遗留 SQL 并上守卫。

风险点：`RAG_INDEX` 的 `RUNNING` 与 `CLAIMED` 并存期间，回收语句必须同时覆盖两个状态字，否则存量任务会卡死。这一点在对应 ticket 的验收里单列。
