
from __future__ import annotations

from datetime import datetime

from jobs.backfill.repository import EntityDetailJobRepository
from tests.jobs._sql_stub import StubResult, StubSession
from jobs.indexer.repository import IndexJobRepository
from jobs.indexer.search_repository import SearchIndexJobRepositoryImpl

_NOW = datetime(2026, 11, 2, 12, 0, 0)

def _Session(*, claim_rows=None, update_rowcount=1, single_row=None):
    rows = list(claim_rows or [])
    return StubSession(
        default=StubResult(rowcount=update_rowcount),
        responses={
            "FOR UPDATE SKIP LOCKED": StubResult(rows=rows, rowcount=len(rows)),
            "SELECT attempts, max_attempts": StubResult(
                rows=[single_row or {"attempts": 5, "max_attempts": 5}]
            ),
            "SELECT entity_kind, entity_id": StubResult(rows=[single_row or {}]),
            "LEASE_EXPIRED": StubResult(rowcount=update_rowcount),
        },
    )

class TestLeasedStatusWord:

    def test_rag_index_claims_as_claimed(self):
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

    def test_claim_predicate_treats_null_as_claimable(self):
        session = _Session()
        EntityDetailJobRepository(session, now=lambda: _NOW).claim_batch(5)

        assert "next_retry_at IS NULL" in session.sql_containing("FOR UPDATE SKIP LOCKED")[0]

    def test_rag_index_does_not_treat_null_as_claimable(self):
        session = _Session()
        IndexJobRepository(session, now=lambda: _NOW).claim_batch("v1", 5)

        assert "next_retry_at IS NULL" not in session.sql_containing("FOR UPDATE SKIP LOCKED")[0]

def test_rag_exhausted_is_abandoned():
    session = _Session(update_rowcount=1)
    IndexJobRepository(session, now=lambda: _NOW).mark_retry(
        1, attempts=5, error=RuntimeError("boom"), lease_updated_at=_NOW,
    )

    sql, params = session.writes()[0]
    assert "status=:exhausted" in sql
    assert params["exhausted"] == "ABANDONED"

def test_entity_detail_complete_rejects_stale_lease():
    session = _Session(update_rowcount=0, single_row={"entity_kind": "PERSON", "entity_id": 7})
    result = EntityDetailJobRepository(session, now=lambda: _NOW).mark_completed(
        1, source_hash="h", lease_updated_at=_NOW
    )

    assert result is False
    fenced = [params for _, params in session.writes() if "lease_updated_at" in params]
    assert fenced, "终态写入必须带租约令牌"
    assert all(p["lease_updated_at"] == _NOW for p in fenced)

class TestNoRawJobSql:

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
