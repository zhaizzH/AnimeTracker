# 02 · JobQueue 落地并迁移 RAG_INDEX

父任务：[11-02-job-queue](../11-02-job-queue/prd.md)
Blocked by: 01（状态机契约）

## Goal

新建 `jobs/queue.py`，把 indexer 的 job SQL 交出去；`RAG_INDEX` 是第一个迁移的 type。

## 接口

```python
policy = policy_for("RAG_INDEX")            # JobPolicy：状态字 / 终态 / 租约列 / 谓词差异
queue = JobQueue(session, now=...)
queue.reclaim_expired(policy, scope={"index_version": v})
rows = queue.claim(policy, limit=n, scope={"index_version": v})   # list[ClaimedRow]
lease = queue.lease(policy, job_id=id, lease_updated_at=ts)
lease.touch() / .complete() / .fail(code=, message=) / .retry(attempts=, code=, message=)
```

`JobPolicy` 的字段就是「各 type 真正不同的地方」：`claimed_status`、`claimed_statuses`（兼容读取）、
`exhausted_status`、`lease_column`、`lease_seconds`、`max_attempts`、`null_retry_claimable`、
`scoped_by_index_version`。

## 本 ticket 落实的三处已批准变化

1. 认领状态字 `RUNNING → CLAIMED`；`claimed_statuses=("CLAIMED","RUNNING")` 保证旧行仍可被回收与写终态。
2. 次数耗尽写 `ABANDONED`（原来停在 `FAILED` + `NULL`）；`FAILED` 从此只表示「还有配额」。
3. 终态写入统一带围栏（`status IN (...)` + `lease_column`），返回 `bool`。

## 验收

- [x] `jobs/queue.py` 落地；`IndexJobRepository` 的 claim / renew_lease / mark_indexed / mark_retry / mark_failed 全部委托
- [x] `MAX_ATTEMPTS` / `RUNNING_LEASE_SECONDS` 改为从 policy 派生，同一组数字只有一份
- [x] 死代码 `_updated` 删除
- [x] `uv run pytest tests/` 946 passed，`ruff check .` 通过

## 实施记录

- **抓到一个真实 bug**：`claim` 拼 SELECT 时用了 `:job_type` 绑定名，却只传了 scope 参数，漏了 `job_type` —— 桩 session 不会报错，真库会直接缺参。已修（`_scope_where` 的产物一并传入）。
- **抓到一条假绿断言**：耗尽用例原本只断言 `params["exhausted"] == "ABANDONED"`，把 SQL 改回写死 `FAILED` 仍然全绿（参数还在，只是没被引用）。补了 `"status=:exhausted" in sql` 后，该变异杀掉两条用例。
- 三处测试更新都属于「断言了实现形状」的适配，语义不变：`type='RAG_INDEX'` 文本 → `params["job_type"]`；`next_retry_at` → `retry_at`；认领状态字 RUNNING → CLAIMED。
