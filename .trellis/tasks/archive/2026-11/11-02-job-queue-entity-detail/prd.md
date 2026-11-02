# 04 · 迁移 ENTITY_DETAIL

父任务：[11-02-job-queue](../11-02-job-queue/prd.md)
Blocked by: 03

## Goal

回填任务的 16 条 job SQL 全部交给 `JobQueue`，并补上本类一直缺的租约围栏。

## 队列新增

- `enqueue_detail`：`ON DUPLICATE KEY UPDATE` 的幂等入队
- `pause` / `resume`：`next_retry_at` 远未来 / `NULL`（本 type 的 NULL 就是「立即可领」）
- `status_counts` / `failure_reasons` / `entity_of`：报告与完成后的实体回写所需读路径
- `Lease.checkpoint(payload)`：断点写入也带围栏
- `JobPolicy` 新增 `ENTITY_DETAIL`：`null_retry_claimable=True`、`scoped_by_index_version=False`

## 行为变化（已批准）

`mark_completed` / `mark_failed` / `save_checkpoint` 现在都带租约围栏，返回 `bool`。
租约已丢时**不再改实体状态**——此前过期 worker 迟到完成会把 `person`/`character` 标成
`COMPLETE`，覆盖掉重新认领它的 worker 的结果。

`DetailJob` 增加 `claimed_at` 字段承载租约令牌；worker 四处调用把 `job.claimed_at` 传下去。

## 验收

- [x] `jobs/backfill/repository.py` 里 `FROM job` / `UPDATE job` / `INTO job` 计数为 0
- [x] `uv run pytest tests/` 949 passed，`ruff check .` 通过
- [x] 围栏 xfail 转正为 `test_entity_detail_complete_rejects_stale_lease`
- [x] 变异验证：把围栏里的租约令牌去掉 → 该用例转红

## 实施记录

- **围栏用例第一版是假绿**：只断 `result is False`，而桩 session 对所有 UPDATE 都返回 rowcount=0，所以「SQL 里根本没有围栏」也照样通过。补了「`lease_updated_at` 必须出现在写入参数里」之后，变异才被杀。
- 测试桩 `_Result` 补了 `first()`（队列用 `.mappings().first()`）；`type='ENTITY_DETAIL'` 文本断言改成 `params["job_type"]`。
