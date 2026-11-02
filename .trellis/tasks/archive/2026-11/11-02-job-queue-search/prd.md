# 03 · 迁移 SEARCH_INDEX

父任务：[11-02-job-queue](../11-02-job-queue/prd.md)
Blocked by: 02（JobQueue 已落地）

## Goal

`SEARCH_INDEX` 的 job SQL 全部交给 `JobQueue`：enqueue、claim、complete、failed、tombstone、pending_count、tombstone_batch。

## 本 ticket 补进队列的能力

- `enqueue(policy, ...) -> "COMPLETED" | "PENDING"`：承接原来三条幂等分支（同 hash 且已完成 → 短路；同 hash 且待办/被认领 → 不重置；hash 变化 → 重置）
- `tombstone(policy, ...)`：`ON DUPLICATE KEY UPDATE` 的删除标记，不复用 `FAILED`（ADR 0009 约束）
- `claim_tombstones(...)`：认领上限 50，与索引认领的 10 不同（既有约定）
- `count_pending(...)`、`attempts_of(...)`：读路径也收进队列，repository 里不再出现 `FROM job`
- `JobPolicy.reclaim_retry_status`：`RAG_INDEX` 回收后写 `FAILED`，`SEARCH_INDEX` 写 `PENDING`（历史差异，现在显式）
- `Lease` 支持空租约令牌：旧调用方不传 `claimed_at` 时只按状态围栏（保留既有语义）

## 验收

- [x] `jobs/indexer/search_repository.py` 里 `FROM job` / `UPDATE job` / `INTO job` 计数为 0
- [x] `uv run pytest tests/` 948 passed，`ruff check .` 通过
- [x] 变异验证两条：SEARCH 回收改回写 `FAILED` → 契约用例红；去掉 enqueue 的 COMPLETED 短路 → `test_same_hash_completed_returns_completed` 红
- [x] 新增契约用例「回收后回落状态按 type 不同」，补上原来只断言作用域、没断言回落状态的缺口

## 实施记录

- 测试适配都属于「断言了 SQL 形状」：`SELECT id, entity_kind` → `next_retry_at <= :now`（fakes 按片段匹配）；`status='CLAIMED'` → `status=:claimed_status`；`type='SEARCH_INDEX'` 文本 → `params["job_type"]`。
- 删除死代码 `_updated`、`_datetime_seconds`（后者的唯一剩余调用点改成内联）。
- `Lease.retry` 增加 `max_attempts` 参数：数据库行的 `max_attempts` 优先于 policy，保留「逐行可调」的既有能力。
