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

import pytest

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

    def test_rag_index_claims_as_running(self):
        session = _Session(claim_rows=[
            {"id": 1, "subject_id": 42, "index_version": "v1", "content_hash": "h", "attempts": 0},
        ])
        IndexJobRepository(session, now=lambda: _NOW).claim_batch("v1", 5)

        assert "'RUNNING'" in session.writes()[0][0]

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


@pytest.mark.xfail(strict=True, reason="待 job-queue-rag：RAG_INDEX 次数耗尽应写 ABANDONED，而不是停在 FAILED")
def test_rag_exhausted_should_be_abandoned():
    session = _Session(rowcount=1)
    IndexJobRepository(session, now=lambda: _NOW).mark_retry(
        1, attempts=5, error=RuntimeError("boom"), lease_updated_at=_NOW,
    )

    assert "ABANDONED" in session.writes()[0][0]


@pytest.mark.xfail(strict=True, reason="待 job-queue-entity-detail：晚到的 worker 不应把已回收的任务标成完成")
def test_entity_detail_complete_should_reject_stale_lease():
    # UPDATE 影响 0 行 = 租约已被回收；此时不得再改实体状态。
    session = _Session(update_rowcount=0, single_row={"entity_kind": "PERSON", "entity_id": 7})
    result = EntityDetailJobRepository(session, now=lambda: _NOW).mark_completed(1, source_hash="h")

    assert result is False
