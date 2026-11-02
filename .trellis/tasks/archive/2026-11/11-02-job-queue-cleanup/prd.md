# 05 · 收尾与守卫

父任务：[11-02-job-queue](../11-02-job-queue/prd.md)
Blocked by: 04

## Goal

把最后两处 job SQL（importer 的两条入队路径、quality 的权威 hash 读取）也交给 `JobQueue`，
然后上守卫测试，让第五份状态机无法再长出来。

## 做了什么

- `JobQueue.enqueue` 的返回值扩成三种语义：`COMPLETED`（同 hash 已索引完成）、`UNCHANGED`（同 hash 且待办/被认领，不重置）、`PENDING`（新建或 hash 变化）。importer 与 search repository 各自把三种映射回自己的词汇表。
- `JobQueue.enqueue_detail(..., preserve_status=True)`：导入侧保护已完成/已放弃/正被认领的行，回填侧只刷新 payload —— 两条路径此前是两份 SQL，语义确实不同，现在是一份 SQL 加一个显式开关。
- `JobQueue.content_hashes(...)`：`importer/quality.py` 的权威 hash 比对改走队列。
- `TestNoRawJobSql`：`jobs/**/*.py`（除 `queue.py`）里出现 `FROM job` / `UPDATE job` / `INSERT INTO job` 即失败。

## 验收

- [x] 四个 repository 与 quality.py 的 job SQL 计数全部为 0
- [x] `uv run pytest tests/` 950 passed，`ruff check .` 通过
- [x] 守卫测试先红后绿：它当场抓到 `jobs/importer/quality.py` 还剩一条 `FROM job`
- [x] offline-jobs 规范登记「状态机只有一份」与围栏约定

## 实施记录

- 守卫测试是这一片真正的产出：它在我以为「已经迁完」的时候抓出了 `quality.py` 里漏掉的一条读路径。
- 参数名从 `:hash` 改成 `:content_hash`，与调用方既有断言一致，避免为了重构改写更多测试。
