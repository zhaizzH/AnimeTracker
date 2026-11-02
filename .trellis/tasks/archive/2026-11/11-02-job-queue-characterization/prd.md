# 01 · 状态机契约与 xfail

父任务：[11-02-job-queue](../11-02-job-queue/prd.md)

## Goal

不动生产代码，把三种 type **今天**的 job 状态机语义集中钉在一处，作为后续迁移的安全网；把两处已批准的行为变化写成 `xfail(strict=True)`。

## 先做的审计（省掉重复劳动）

三种 type 的细粒度行为**已有覆盖**，不重写：

- `tests/jobs/indexer/test_rag_job_failure_semantics.py`：claim 谓词拒绝 `NULL`、`mark_failed` 写终态、退避、耗尽写 `NULL`、租约回收改期
- `tests/jobs/indexer/test_search_repository.py`：enqueue 三种幂等分支、claim、complete、failed→`ABANDONED`、tombstone、type 作用域隔离
- `tests/jobs/backfill/test_backfill.py`：claim 保留 `NULL` 可领、pause/resume、complete、failed 退避

所以本 ticket 只补两件缺失的东西：

1. **跨类型对照表**——同一件事在三种 type 上取值不同（状态字、`NULL` 可领性）。今天散在三个文件里，迁移时没人能一眼看出哪些差异是刻意的。
2. **两处已批准的行为变化**写成 `xfail(strict=True)`，迁移到位的 ticket 必须把它翻成普通用例。

## 验收

- [x] `tests/jobs/test_job_state_machine_contract.py`：5 passed + 2 xfailed
- [x] 对照断言：`RAG_INDEX` 认领写 `RUNNING`；`SEARCH_INDEX` 与 `ENTITY_DETAIL` 写 `CLAIMED`
- [x] ADR 0009 的刻意差异：`ENTITY_DETAIL` 的 claim 含 `next_retry_at IS NULL`，`RAG_INDEX` 不含
- [x] xfail 两条：RAG 耗尽应写 `ABANDONED`；`ENTITY_DETAIL` 迟到完成应返回 `False`
- [x] `uv run pytest tests/` 全绿，`ruff check .` 通过

## 实施记录

- `xfail(strict=True)` 的作用：迁移后若仍未改，用例**意外通过**会直接判失败，逼人翻正而不是让它静默变绿。
- 顺带发现：`backfill.mark_failed`（`jobs/backfill/repository.py:191-230`）同样**没有租约围栏**，比 `mark_completed` 更弱（连 `status='CLAIMED'` 都不判）。这条并入 04 的修法。
