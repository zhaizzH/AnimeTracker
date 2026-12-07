
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Callable

from sqlalchemy import text

DEFAULT_MAX_ATTEMPTS = 5
DEFAULT_LEASE_SECONDS = 15 * 60

@dataclass(frozen=True)
class JobPolicy:

    job_type: str
    claimed_status: str = "CLAIMED"
    claimed_statuses: tuple[str, ...] = ("CLAIMED", "RUNNING")
    exhausted_status: str = "ABANDONED"
    reclaim_retry_status: str = "FAILED"
    lease_column: str = "updated_at"
    lease_seconds: int = DEFAULT_LEASE_SECONDS
    max_attempts: int = DEFAULT_MAX_ATTEMPTS
    lease_expired_message: str = "worker lease expired"
    null_retry_claimable: bool = False
    scoped_by_index_version: bool = True

POLICIES: dict[str, JobPolicy] = {
    "RAG_INDEX": JobPolicy(
        job_type="RAG_INDEX",
        lease_expired_message="index worker lease expired",
    ),
    "ENTITY_DETAIL": JobPolicy(
        job_type="ENTITY_DETAIL",
        lease_expired_message="backfill worker lease expired",
        null_retry_claimable=True,
        scoped_by_index_version=False,
    ),
    "SEARCH_INDEX": JobPolicy(
        job_type="SEARCH_INDEX",
        lease_expired_message="search index worker lease expired",
        lease_column="claimed_at",
        reclaim_retry_status="PENDING",
    ),
}

def policy_for(job_type: str) -> JobPolicy:
    try:
        return POLICIES[job_type]
    except KeyError:  # pragma: no cover - 迁移期保护
        raise KeyError(f"未登记的 job type: {job_type}（先补 JobPolicy）") from None

@dataclass(frozen=True)
class ClaimedRow:

    job_id: int
    attempts: int
    lease_updated_at: datetime
    row: dict[str, Any]

class JobQueue:

    def __init__(self, session: Any, *, now: Callable[[], datetime] = datetime.now) -> None:
        self._session = session
        self._now = now

    def reclaim_expired(
        self,
        policy: JobPolicy,
        *,
        scope: dict[str, Any] | None = None,
        lease_seconds: int | None = None,
    ) -> int:
        now = self._now().replace(microsecond=0)
        sql, params = self._reclaim_sql(
            policy, now=now, scope=scope or {}, lease_seconds=lease_seconds
        )
        result = self._session.execute(text(sql), params)
        return int(getattr(result, "rowcount", 0) or 0)

    def _reclaim_sql(
        self,
        policy: JobPolicy,
        *,
        now: datetime,
        scope: dict[str, Any],
        lease_seconds: int | None = None,
    ) -> tuple[str, dict]:
        statuses = ", ".join(f"'{status}'" for status in policy.claimed_statuses)
        where, params = self._scope_where(policy, scope)
        sql = (
            "UPDATE job SET "
            "status=CASE WHEN attempts >= :max_attempts THEN :exhausted ELSE :reclaim_status END, "
            "last_error_code='LEASE_EXPIRED', last_error_message=:message, "
            "next_retry_at=CASE WHEN attempts >= :max_attempts THEN NULL ELSE :now END, "
            f"updated_at=:now WHERE {where} AND status IN ({statuses}) "
            f"AND {policy.lease_column} <= :lease_before"
        )
        params.update(
            {
                "max_attempts": policy.max_attempts,
                "exhausted": policy.exhausted_status,
                "reclaim_status": policy.reclaim_retry_status,
                "message": policy.lease_expired_message,
                "now": now,
                "lease_before": now - timedelta(seconds=lease_seconds or policy.lease_seconds),
            }
        )
        return sql, params

    def claim(self, policy: JobPolicy, *, limit: int, scope: dict[str, Any] | None = None) -> list[ClaimedRow]:
        if limit < 1:
            return []
        now = self._now().replace(microsecond=0)
        _, scope_params = self._scope_where(policy, scope or {})
        rows = self._session.execute(
            text(self._claim_select_sql(policy, scope or {})),
            {**scope_params, "now": now, "limit": min(limit, 10)},
        ).mappings().all()

        claimed: list[ClaimedRow] = []
        for row in rows:
            job_id = int(row["id"])
            attempts = int(row["attempts"]) + 1
            self._session.execute(
                text(
                    "UPDATE job SET status=:claimed_status, attempts=:attempts, "
                    "claimed_at=:now, next_retry_at=NULL, updated_at=:now WHERE id=:id"
                ),
                {
                    "claimed_status": policy.claimed_status,
                    "id": job_id,
                    "attempts": attempts,
                    "now": now,
                },
            )
            claimed.append(
                ClaimedRow(job_id=job_id, attempts=attempts, lease_updated_at=now, row=dict(row))
            )
        return claimed

    def _claim_select_sql(self, policy: JobPolicy, scope: dict[str, Any]) -> str:
        where, _ = self._scope_where(policy, scope)
        retry_due = "next_retry_at <= :now"
        if policy.null_retry_claimable:
            retry_due = "(next_retry_at IS NULL OR next_retry_at <= :now)"
        return (
            "SELECT * FROM job WHERE "
            f"{where} AND attempts < max_attempts "
            f"AND (status='PENDING' OR (status='FAILED' AND {retry_due})) "
            "ORDER BY id LIMIT :limit FOR UPDATE SKIP LOCKED"
        )

    def _scope_where(self, policy: JobPolicy, scope: dict[str, Any]) -> tuple[str, dict]:
        where = "type=:job_type"
        params: dict[str, Any] = {"job_type": policy.job_type}
        if policy.scoped_by_index_version:
            where += " AND index_version=:index_version"
            params["index_version"] = scope.get("index_version", "")
        return where, params

    def enqueue(
        self,
        policy: JobPolicy,
        *,
        entity_kind: str,
        entity_id: int,
        index_version: str,
        content_hash: str,
        payload: str,
    ) -> str:
        now = self._now().replace(microsecond=0)
        existing = self._session.execute(
            text(
                "SELECT id, content_hash, status FROM job "
                "WHERE type=:job_type AND entity_kind=:kind AND entity_id=:entity_id "
                "AND index_version=:version"
            ),
            {
                "job_type": policy.job_type,
                "kind": entity_kind,
                "entity_id": entity_id,
                "version": index_version,
            },
        ).mappings().first()

        if existing is not None:
            same_hash = str(existing["content_hash"]) == content_hash
            status = str(existing["status"])
            if same_hash and status == "COMPLETED":
                return "COMPLETED"
            if same_hash and status in ("PENDING", *policy.claimed_statuses):
                return "UNCHANGED"
            self._session.execute(
                text(
                    "UPDATE job SET content_hash=:content_hash, payload_json=:payload, "
                    "status='PENDING', attempts=0, last_error_code=NULL, last_error_message=NULL, "
                    "next_retry_at=NULL, claimed_at=NULL, finished_at=NULL, updated_at=:now "
                    "WHERE id=:id"
                ),
                {"id": int(existing["id"]), "content_hash": content_hash, "payload": payload, "now": now},
            )
            return "PENDING"

        self._session.execute(
            text(
                "INSERT INTO job "
                "(type, entity_kind, entity_id, index_version, content_hash, payload_json, "
                "status, attempts, max_attempts, created_at, updated_at) "
                "VALUES (:job_type, :kind, :entity_id, :version, :content_hash, :payload, "
                "'PENDING', 0, :max_attempts, :now, :now)"
            ),
            {
                "job_type": policy.job_type,
                "kind": entity_kind,
                "entity_id": entity_id,
                "version": index_version,
                "content_hash": content_hash,
                "payload": payload,
                "max_attempts": policy.max_attempts,
                "now": now,
            },
        )
        return "PENDING"

    def tombstone(
        self,
        policy: JobPolicy,
        *,
        entity_kind: str,
        entity_id: int,
        index_version: str,
    ) -> None:
        now = self._now().replace(microsecond=0)
        self._session.execute(
            text(
                "INSERT INTO job "
                "(type, entity_kind, entity_id, index_version, content_hash, payload_json, "
                "status, attempts, max_attempts, created_at, updated_at) "
                "VALUES (:job_type, :kind, :entity_id, :version, '', '{}', "
                "'TOMBSTONE', 0, :max_attempts, :now, :now) "
                "ON DUPLICATE KEY UPDATE status='TOMBSTONE', content_hash='', "
                "updated_at=:now, last_error_code=NULL, last_error_message=NULL"
            ),
            {
                "job_type": policy.job_type,
                "kind": entity_kind,
                "entity_id": entity_id,
                "version": index_version,
                "max_attempts": policy.max_attempts,
                "now": now,
            },
        )

    def claim_tombstones(
        self, policy: JobPolicy, *, limit: int, scope: dict[str, Any] | None = None
    ) -> list[ClaimedRow]:
        if limit < 1:
            return []
        now = self._now().replace(microsecond=0)
        _, scope_params = self._scope_where(policy, scope or {})
        rows = self._session.execute(
            text(
                "SELECT * FROM job WHERE type=:job_type AND index_version=:index_version "
                "AND status='TOMBSTONE' ORDER BY id LIMIT :limit FOR UPDATE SKIP LOCKED"
            ),
            {**scope_params, "limit": min(limit, 50)},
        ).mappings().all()

        claimed: list[ClaimedRow] = []
        for row in rows:
            job_id = int(row["id"])
            attempts = int(row["attempts"]) + 1
            self._session.execute(
                text(
                    "UPDATE job SET status=:claimed_status, attempts=attempts + 1, "
                    "claimed_at=:now, updated_at=:now WHERE id=:id AND status='TOMBSTONE'"
                ),
                {"claimed_status": policy.claimed_status, "id": job_id, "now": now},
            )
            claimed.append(
                ClaimedRow(job_id=job_id, attempts=attempts, lease_updated_at=now, row=dict(row))
            )
        return claimed

    def enqueue_detail(
        self,
        policy: JobPolicy,
        *,
        entity_kind: str,
        entity_id: int,
        payload: str,
        preserve_status: bool = False,
    ) -> None:
        now = self._now().replace(microsecond=0)
        on_duplicate = "ON DUPLICATE KEY UPDATE payload_json=:payload, updated_at=:now"
        if preserve_status:
            on_duplicate = (
                "ON DUPLICATE KEY UPDATE payload_json=:payload, "
                "status=CASE WHEN status IN ('COMPLETED', 'ABANDONED', 'CLAIMED', 'RUNNING') "
                "THEN status ELSE 'PENDING' END, updated_at=:now"
            )
        self._session.execute(
            text(
                "INSERT INTO job "
                "(type, entity_kind, entity_id, index_version, content_hash, status, attempts, "
                "payload_json, created_at, updated_at) "
                "VALUES (:job_type, :entity_kind, :entity_id, '', '', 'PENDING', 0, :payload, :now, :now) "
                + on_duplicate
            ),
            {
                "job_type": policy.job_type,
                "entity_kind": entity_kind,
                "entity_id": entity_id,
                "payload": payload,
                "now": now,
            },
        )

    def pause(self, policy: JobPolicy, *, entity_kind: str | None = None) -> int:
        now = self._now().replace(microsecond=0)
        where = "type=:job_type AND status IN ('PENDING', 'FAILED')"
        params: dict[str, Any] = {"job_type": policy.job_type, "far": now + timedelta(days=365), "now": now}
        if entity_kind is not None:
            where += " AND entity_kind=:kind"
            params["kind"] = entity_kind
        result = self._session.execute(
            text(f"UPDATE job SET next_retry_at=:far, updated_at=:now WHERE {where}"), params
        )
        return int(getattr(result, "rowcount", 0) or 0)

    def resume(self, policy: JobPolicy, *, entity_kind: str | None = None) -> int:
        now = self._now().replace(microsecond=0)
        where = "type=:job_type AND status IN ('PENDING', 'FAILED') AND next_retry_at > :now"
        params: dict[str, Any] = {"job_type": policy.job_type, "now": now}
        if entity_kind is not None:
            where += " AND entity_kind=:kind"
            params["kind"] = entity_kind
        result = self._session.execute(
            text(f"UPDATE job SET next_retry_at=NULL, updated_at=:now WHERE {where}"), params
        )
        return int(getattr(result, "rowcount", 0) or 0)

    def content_hashes(
        self, policy: JobPolicy, *, scope: dict[str, Any] | None = None, entity_kind: str | None = None
    ) -> dict[int, str]:
        where, params = self._scope_where(policy, scope or {})
        if entity_kind is not None:
            where += " AND entity_kind=:entity_kind"
            params["entity_kind"] = entity_kind
        rows = self._session.execute(
            text(f"SELECT entity_id, content_hash FROM job WHERE {where}"), params
        ).mappings().all()
        return {int(row["entity_id"]): str(row.get("content_hash") or "") for row in rows}

    def status_counts(self, policy: JobPolicy) -> dict[str, int]:
        rows = self._session.execute(
            text("SELECT status, COUNT(*) AS cnt FROM job WHERE type=:job_type GROUP BY status"),
            {"job_type": policy.job_type},
        ).mappings().all()
        return {str(row["status"]): int(row["cnt"]) for row in rows}

    def failure_reasons(self, policy: JobPolicy, *, limit: int = 20) -> list[tuple[str, int]]:
        rows = self._session.execute(
            text(
                "SELECT last_error_code, COUNT(*) AS cnt FROM job "
                "WHERE type=:job_type AND status IN ('FAILED', 'ABANDONED') "
                "AND last_error_code IS NOT NULL GROUP BY last_error_code ORDER BY cnt DESC LIMIT :limit"
            ),
            {"job_type": policy.job_type, "limit": limit},
        ).mappings().all()
        return [(str(row["last_error_code"]), int(row["cnt"])) for row in rows]

    def entity_of(self, policy: JobPolicy, job_id: int) -> tuple[str, int] | None:
        row = self._session.execute(
            text("SELECT entity_kind, entity_id FROM job WHERE id=:id AND type=:job_type"),
            {"id": job_id, "job_type": policy.job_type},
        ).mappings().first()
        if row is None:
            return None
        return str(row["entity_kind"]), int(row["entity_id"])

    def attempts_of(self, policy: JobPolicy, job_id: int) -> tuple[int, int] | None:
        row = self._session.execute(
            text(
                "SELECT attempts, max_attempts FROM job WHERE id=:id AND type=:job_type "
                "AND status IN ('CLAIMED', 'RUNNING')"
            ),
            {"id": job_id, "job_type": policy.job_type},
        ).mappings().first()
        if row is None:
            return None
        return int(row["attempts"]), int(row.get("max_attempts", policy.max_attempts))

    def count_pending(self, policy: JobPolicy, *, scope: dict[str, Any] | None = None) -> int:
        where, params = self._scope_where(policy, scope or {})
        row = self._session.execute(
            text(
                f"SELECT COUNT(*) AS cnt FROM job WHERE {where} "
                "AND status IN ('PENDING', 'FAILED')"
            ),
            params,
        ).mappings().first()
        return int(row["cnt"]) if row else 0

    def lease(self, policy: JobPolicy, *, job_id: int, lease_updated_at: datetime | None) -> Lease:
        return Lease(queue=self, policy=policy, job_id=job_id, lease_updated_at=lease_updated_at)

@dataclass
class Lease:

    queue: JobQueue
    policy: JobPolicy
    job_id: int
    lease_updated_at: datetime | None

    def _fence(self) -> tuple[str, dict]:
        statuses = ", ".join(f"'{status}'" for status in self.policy.claimed_statuses)
        params = {"id": self.job_id, "job_type": self.policy.job_type}
        if self.lease_updated_at is None:
            return f"AND type=:job_type AND status IN ({statuses})", params
        params["lease_updated_at"] = self.lease_updated_at
        return (
            f"AND type=:job_type AND status IN ({statuses}) AND {self.policy.lease_column}=:lease_updated_at",
            params,
        )

    def _execute(self, assignments: str, extra: dict) -> bool:
        fence_sql, params = self._fence()
        params.update(extra)
        result = self.queue._session.execute(
            text(f"UPDATE job SET {assignments} WHERE id=:id {fence_sql}"),
            params,
        )
        return bool(getattr(result, "rowcount", 0))

    def touch(self) -> datetime | None:
        now = self.queue._now().replace(microsecond=0)
        if not self._execute("updated_at=:now", {"now": now}):
            return None
        self.lease_updated_at = now
        return now

    def complete(self, *, clear_errors: bool = True) -> bool:
        now = self.queue._now().replace(microsecond=0)
        clears = "last_error_code=NULL, last_error_message=NULL, " if clear_errors else ""
        return self._execute(
            f"status='COMPLETED', finished_at=:now, next_retry_at=NULL, {clears}updated_at=:now",
            {"now": now},
        )

    def checkpoint(self, payload: str) -> bool:
        now = self.queue._now().replace(microsecond=0)
        return self._execute(
            "payload_json=JSON_SET(COALESCE(payload_json, JSON_OBJECT()), "
            "'$.checkpoint_json', CAST(:checkpoint AS JSON)), updated_at=:now",
            {"checkpoint": payload, "now": now},
        )

    def fail(self, *, code: str, message: str) -> bool:
        now = self.queue._now().replace(microsecond=0)
        return self._execute(
            "status='FAILED', last_error_code=:code, last_error_message=:message, "
            "next_retry_at=NULL, updated_at=:now",
            {"code": code, "message": message, "now": now},
        )

    def retry(
        self,
        *,
        attempts: int,
        code: str,
        message: str,
        retry_seconds: int | None = None,
        max_attempts: int | None = None,
    ) -> bool:
        now = self.queue._now().replace(microsecond=0)
        limit = max_attempts if max_attempts is not None else self.policy.max_attempts
        if attempts >= limit:
            return self._execute(
                "status=:exhausted, last_error_code=:code, last_error_message=:message, "
                "next_retry_at=NULL, updated_at=:now",
                {"exhausted": self.policy.exhausted_status, "code": code, "message": message, "now": now},
            )
        retry_at = now + timedelta(seconds=retry_seconds or min(3600, 2**attempts * 30))
        return self._execute(
            "status='FAILED', last_error_code=:code, last_error_message=:message, "
            "next_retry_at=:retry_at, updated_at=:now",
            {"code": code, "message": message, "retry_at": retry_at, "now": now},
        )
