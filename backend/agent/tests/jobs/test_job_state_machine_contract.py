"""`job` 表状态机的跨类型契约（特征测试）。

目的：在把四个 repository 的 job SQL 收进 `JobQueue` 之前，把三种 type **今天**的语义
集中钉在一处。前三条记录现状（重构必须原样保留），后两条是已批准的行为变化，
写成 `xfail(strict=True)`：迁移到位的那个 ticket 必须把它翻成普通用例，
而不是让它悄悄变绿。

ADR 0009：三种可领谓词**故意不同**（`ENTITY_DETAIL` 保留 `next_retry_at IS NULL`）。
本文件不试图统一它们。
"""

from __future__ import annotations

from datetime import datetime


from jobs.backfill.repository import EntityDetailJobRepository
from jobs.indexer.repository import IndexJobRepository
from jobs.indexer.search_repository import SearchIndexJobRepositoryImpl

_NOW = datetime(2026, 11, 2, 12, 0, 0)


class _Result:
    def __init__(self, rowcount: int = 1, rows=None):
        self.rowcount = rowcount
        self._rows = rows or []

    def mappings(self):
        return self

    def all(self):
        return self._rows

    def one(self):
        return self._rows[0]


class _Session:
    """记录所有 SQL；claim 语句返回预置行，其余 UPDATE 返回可控 rowcount。"""

    def __init__(self, claim_rows=None, update_rowcount=1, single_row=None):
        self.calls: list[tuple[str, dict]] = []
        self._claim_rows = claim_rows or []
        self._update_rowcount = update_rowcount
        self._single_row = single_row

    def begin(self):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, stmt, params=None):
        sql = str(stmt.text) if hasattr(stmt, "text") else str(stmt)
        self.calls.append((sql, dict(params or {})))
        if "FOR UPDATE SKIP LOCKED" in sql:
            return _Result(rowcount=len(self._claim_rows), rows=self._claim_rows)
        if "SELECT attempts, max_attempts FROM job" in sql or "SELECT entity_kind, entity_id FROM job" in sql:
            return _Result(rows=[self._single_row or {}])
        return _Result(rowcount=self._update_rowcount)

    def close(self):
        pass

    def claim_sql(self) -> str:
        return next(sql for sql, _ in self.calls if "FOR UPDATE SKIP LOCKED" in sql)

    def writes(self) -> list[tuple[str, dict]]:
        return [(sql, params) for sql, params in self.calls if sql.lstrip().upper().startswith("UPDATE JOB")]


def _param(session: _Session, key: str):
    for sql, params in session.writes():
        if key in params:
            return params[key]
    raise AssertionError(f"没有任何 job 写入带参数 {key}")


class TestLeasedStatusWord:
    """三种 type 今天用不同的状态字表示「被认领」。JobQueue 迁移时必须先兼容再统一。"""

    def test_rag_index_claims_as_claimed(self):
        """2026-11-02 起统一为 CLAIMED（旧行仍可能是 RUNNING，靠 claimed_statuses 兼容读取）。"""
        session = _Session(claim_rows=[
            {"id": 1, "entity_id": 42, "index_version": "v1", "content_hash": "h", "attempts": 0},
        ])
        IndexJobRepository(session, now=lambda: _NOW).claim_batch("v1", 5)

        claim_write = next(params for _, params in session.writes() if "claimed_status" in params)
        assert claim_write["claimed_status"] == "CLAIMED"

    def test_search_index_claims_as_claimed(self):
        session = _Session(claim_rows=[
            {"id": 1, "entity_kind": "SUBJECT", "entity_id": 42,
             "index_version": "v1", "content_hash": "h", "payload_json": None, "attempts": 0},
        ])
        SearchIndexJobRepositoryImpl(session, now=lambda: _NOW).claim_batch(5, index_version="v1")

        assert "'CLAIMED'" in session.writes()[0][0]

    def test_entity_detail_claims_as_claimed(self):
        session = _Session(claim_rows=[
            {"id": 1, "entity_kind": "PERSON", "entity_id": 7, "status": "PENDING",
             "attempts": 0, "max_attempts": 5, "payload_json": None},
        ])
        EntityDetailJobRepository(session, now=lambda: _NOW).claim_batch(5)

        assert "'CLAIMED'" in session.writes()[0][0]


class TestReclaimRetryStatus:
    """租约过期回收后回落到哪个状态，三种 type 历史上就不一致，必须显式钉住。"""

    def _reclaim_params(self, session, repo_call):
        repo_call()
        sql, params = next((s, p) for s, p in session.calls if "LEASE_EXPIRED" in s)
        assert "status=CASE" in sql and ":reclaim_status" in sql
        return params

    def test_rag_index_reclaims_to_failed(self):
        session = _Session()
        params = self._reclaim_params(
            session, lambda: IndexJobRepository(session, now=lambda: _NOW).claim_batch("v1", 5)
        )
        assert params["reclaim_status"] == "FAILED"

    def test_search_index_reclaims_to_pending(self):
        session = _Session()
        params = self._reclaim_params(
            session,
            lambda: SearchIndexJobRepositoryImpl(session, now=lambda: _NOW).claim_batch(
                5, index_version="v1"
            ),
        )
        assert params["reclaim_status"] == "PENDING"


class TestEntityDetailKeepsNullClaimable:
    """ADR 0009 点名的刻意差异：backfill 用 `next_retry_at=NULL` 表示「解除暂停、立即可领」。"""

    def test_claim_predicate_treats_null_as_claimable(self):
        session = _Session()
        EntityDetailJobRepository(session, now=lambda: _NOW).claim_batch(5)

        assert "next_retry_at IS NULL" in session.claim_sql()

    def test_rag_index_does_not_treat_null_as_claimable(self):
        session = _Session()
        IndexJobRepository(session, now=lambda: _NOW).claim_batch("v1", 5)

        assert "next_retry_at IS NULL" not in session.claim_sql()


def test_rag_exhausted_is_abandoned():
    """`FAILED` 只表示「还有重试配额」；耗尽后必须是 ABANDONED。"""
    session = _Session(update_rowcount=1)
    IndexJobRepository(session, now=lambda: _NOW).mark_retry(
        1, attempts=5, error=RuntimeError("boom"), lease_updated_at=_NOW,
    )

    sql, params = session.writes()[0]
    # 钉住 SQL 真的用了这个参数：只断 params 会被「SQL 仍写 FAILED」骗过。
    assert "status=:exhausted" in sql
    assert params["exhausted"] == "ABANDONED"


def test_entity_detail_complete_rejects_stale_lease():
    """迟到的 worker 不得把已回收的任务标成完成（2026-11-02 起有围栏）。"""
    # UPDATE 影响 0 行 = 租约已被回收；此时不得再改实体状态。
    session = _Session(update_rowcount=0, single_row={"entity_kind": "PERSON", "entity_id": 7})
    result = EntityDetailJobRepository(session, now=lambda: _NOW).mark_completed(
        1, source_hash="h", lease_updated_at=_NOW
    )

    assert result is False
    # 只断返回值会被「SQL 里根本没有围栏」骗过：必须同时钉住租约令牌进了 WHERE。
    fenced = [params for _, params in session.writes() if "lease_updated_at" in params]
    assert fenced, "终态写入必须带租约令牌"
    assert all(p["lease_updated_at"] == _NOW for p in fenced)


class TestNoRawJobSql:
    """`job` 表的状态机只允许存在于 `jobs/queue.py`。

    第五个 repository 再长出一份状态机，就会重新出现「认领字不同、终态不同、
    有的有围栏有的没有」的分歧。这条守卫让那次提交直接变红。
    """

    FORBIDDEN = ("FROM job", "UPDATE job", "INSERT INTO job")

    def test_repositories_do_not_own_job_sql(self):
        import pathlib

        root = pathlib.Path(__file__).resolve().parents[2]
        offenders = []
        for path in sorted((root / "jobs").rglob("*.py")):
            if path.name == "queue.py":
                continue
            source = path.read_text(encoding="utf-8")
            hits = [fragment for fragment in self.FORBIDDEN if fragment in source]
            if hits:
                offenders.append(f"{path.relative_to(root)}: {hits}")

        assert not offenders, "job 表的 SQL 只能写在 jobs/queue.py：" + "; ".join(offenders)
