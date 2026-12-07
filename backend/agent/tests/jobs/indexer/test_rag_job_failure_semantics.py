
from __future__ import annotations

from datetime import datetime

from jobs.indexer.repository import IndexJobRepository, MAX_ATTEMPTS
from tests.jobs._sql_stub import StubResult, StubSession

_NOW = datetime(2026, 9, 3, 12, 0, 0)

def _FakeSession(rows: list[dict] | None = None):
    claimed = list(rows or [])
    return StubSession(
        default=StubResult(rowcount=1),
        responses={"FOR UPDATE SKIP LOCKED": StubResult(rows=claimed, rowcount=len(claimed))},
    )

def _repo(session: _FakeSession) -> IndexJobRepository:
    return IndexJobRepository(session, now=lambda: _NOW)

def _claim_sql(session) -> str:
    return session.sql_containing("FOR UPDATE SKIP LOCKED")[0]

def _claim_params(session) -> dict:
    return session.sql_containing("FOR UPDATE SKIP LOCKED")[1]

class TestTerminalFailureIsNotReclaimable:
    def test_claim_predicate_rejects_null_next_retry_at(self):
        session = _FakeSession()
        _repo(session).claim_batch("v1", 10)

        sql = _claim_sql(session)
        assert "next_retry_at IS NULL" not in sql, (
            "claim 把 next_retry_at IS NULL 视为可领，会让 mark_failed 的终态任务无退避重试"
        )
        assert "next_retry_at <= :now" in sql

    def test_claim_is_scoped_to_rag_index_type(self):
        session = _FakeSession()
        _repo(session).claim_batch("v1", 10)

        assert _claim_params(session)["job_type"] == "RAG_INDEX"

    def test_mark_failed_writes_terminal_null_retry(self):
        session = _FakeSession()
        _repo(session).mark_failed(1, error=RuntimeError("boom"), lease_updated_at=_NOW)

        sql, _ = session.calls[-1]
        assert "status='FAILED'" in sql
        assert "next_retry_at=NULL" in sql, "mark_failed 必须写终态（NULL），否则会被立即重领"

class TestRetryBackoff:
    def test_mark_retry_schedules_future_retry(self):
        session = _FakeSession()
        _repo(session).mark_retry(1, attempts=1, error=RuntimeError("boom"), lease_updated_at=_NOW)

        _, values = session.calls[-1]
        assert values["retry_at"] is not None
        assert values["retry_at"] > _NOW, "可重试失败必须退避，不能立即到期"

    def test_mark_retry_exhausted_writes_terminal_null(self):
        session = _FakeSession()
        _repo(session).mark_retry(
            1, attempts=MAX_ATTEMPTS, error=RuntimeError("boom"), lease_updated_at=_NOW
        )

        sql, values = session.calls[-1]
        assert "retry_at" not in values, "退避耗尽后不得再排重试时间"
        assert "status=:exhausted" in sql
        assert values["exhausted"] == "ABANDONED", "耗尽后的终态是 ABANDONED，FAILED 只表示还有配额"

class TestLeaseRecovery:
    def test_recovered_rows_are_scheduled_due_not_null(self):
        session = _FakeSession()
        _repo(session).claim_batch("v1", 10)

        lease_sql, lease_params = session.sql_containing("LEASE_EXPIRED")
        assert "next_retry_at=CASE WHEN attempts >= :max_attempts THEN NULL ELSE :now END" in lease_sql
        assert lease_params["job_type"] == "RAG_INDEX"

class TestClaimReturnsDueJobs:
    def test_claimed_row_is_marked_claimed(self):
        session = _FakeSession(rows=[{
            "id": 7, "entity_id": 42, "index_version": "v1", "content_hash": "abc", "attempts": 0,
        }])
        jobs = _repo(session).claim_batch("v1", 10)

        assert len(jobs) == 1
        assert jobs[0].subject_id == 42
        assert jobs[0].attempts == 1
        assert jobs[0].status == "CLAIMED"
        claim_params = next(
            params for sql, params in session.calls if sql.startswith("UPDATE job SET status=:claimed_status")
        )
        assert claim_params["claimed_status"] == "CLAIMED"
