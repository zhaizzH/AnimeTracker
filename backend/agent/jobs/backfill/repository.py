
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Callable

from sqlalchemy import text

from jobs.queue import JobQueue, policy_for

from app.entities.enums import EntityKind, JobStatus
from jobs.job_payload import decode as _decode_payload, encode as _encode_payload

MAX_ATTEMPTS = 5
LEASE_SECONDS = 10 * 60

@dataclass(frozen=True)
class DetailJob:

    id: int
    entity_kind: EntityKind
    entity_id: int
    source_id: int
    status: JobStatus
    attempts: int
    max_attempts: int
    checkpoint_json: str | None = None
    claimed_at: datetime | None = None

@dataclass(frozen=True)
class BackfillReport:

    total_jobs: int
    completed: int
    pending: int
    failed: int
    abandoned: int
    coverage_pct: float
    failure_reasons: dict[str, int]
    stale_entities: int = 0
    stale_by_kind: dict[str, int] = field(default_factory=dict)

    def as_dict(self) -> dict[str, object]:
        return {
            "totalJobs": self.total_jobs,
            "completed": self.completed,
            "pending": self.pending,
            "failed": self.failed,
            "abandoned": self.abandoned,
            "coveragePct": self.coverage_pct,
            "failureReasons": dict(self.failure_reasons),
            "staleEntities": self.stale_entities,
            "staleByKind": dict(self.stale_by_kind),
        }

class EntityDetailJobRepository:

    def __init__(
        self,
        session,
        *,
        now: Callable[[], datetime] = datetime.now,
        lease_seconds: int = LEASE_SECONDS,
    ):
        self._session = session
        self._now = now
        self._lease_seconds = lease_seconds
        self._queue = JobQueue(session, now=now)
        self._policy = policy_for("ENTITY_DETAIL")

    def enqueue(self, entity_kind: EntityKind, entity_id: int, source_id: int) -> None:
        self._queue.enqueue_detail(
            self._policy,
            entity_kind=str(entity_kind),
            entity_id=entity_id,
            payload=_encode_payload({"source_id": source_id}),
        )

    def claim_batch(self, batch_size: int = 5) -> list[DetailJob]:
        if batch_size < 1:
            return []
        with self._session.begin():
            self._queue.reclaim_expired(self._policy, lease_seconds=self._lease_seconds)
            rows = self._queue.claim(self._policy, limit=min(batch_size, 20))
        jobs: list[DetailJob] = []
        for claimed in rows:
            payload = _decode_payload(claimed.row.get("payload_json"))
            checkpoint = payload.get("checkpoint_json")
            jobs.append(
                DetailJob(
                    id=claimed.job_id,
                    entity_kind=EntityKind(str(claimed.row["entity_kind"])),
                    entity_id=int(claimed.row["entity_id"]),
                    source_id=int(payload.get("source_id") or 0),
                    status=JobStatus.CLAIMED,
                    attempts=claimed.attempts,
                    max_attempts=int(claimed.row["max_attempts"]),
                    checkpoint_json=checkpoint if isinstance(checkpoint, str) else (
                        json.dumps(checkpoint, ensure_ascii=False) if checkpoint else None
                    ),
                    claimed_at=claimed.lease_updated_at,
                )
            )
        return jobs

    def mark_completed(
        self, job_id: int, *, source_hash: str, lease_updated_at: datetime | None = None
    ) -> bool:
        with self._session.begin():
            lease = self._queue.lease(self._policy, job_id=job_id, lease_updated_at=lease_updated_at)
            if not lease.checkpoint(json.dumps({"source_hash": source_hash})):
                return False
            if not lease.complete():
                return False
        entity = self._queue.entity_of(self._policy, job_id)
        if entity is None:
            return False
        kind, entity_id = entity
        if kind not in ("PERSON", "CHARACTER"):
            raise ValueError(f"不支持的 entity_kind: {kind}")
        table = "person" if kind == "PERSON" else "character"
        now = _dt(self._now())
        self._session.execute(
            text(f"UPDATE `{table}` SET detail_status='COMPLETE', source_fetched_at=:now, updated_at=:now WHERE id=:id"),
            {"id": entity_id, "now": now},
        )
        return True

    def mark_failed(
        self,
        job_id: int,
        *,
        error_code: str,
        error_message: str,
        lease_updated_at: datetime | None = None,
    ) -> bool:
        with self._session.begin():
            attempts_left = self._queue.attempts_of(self._policy, job_id)
            if attempts_left is None:
                return False
            attempts, max_attempts = attempts_left
            return self._queue.lease(
                self._policy, job_id=job_id, lease_updated_at=lease_updated_at
            ).retry(
                attempts=attempts,
                code=error_code[:64],
                message=_sanitize(error_message)[:512],
                retry_seconds=min(3600, 2**attempts * 60),
                max_attempts=max_attempts,
            )

    def save_checkpoint(
        self, job_id: int, checkpoint: dict, *, lease_updated_at: datetime | None = None
    ) -> bool:
        with self._session.begin():
            return self._queue.lease(
                self._policy, job_id=job_id, lease_updated_at=lease_updated_at
            ).checkpoint(json.dumps(checkpoint))

    def pause(self, entity_kind: EntityKind | None = None) -> int:
        return self._queue.pause(
            self._policy, entity_kind=str(entity_kind) if entity_kind is not None else None
        )

    def resume(self, entity_kind: EntityKind | None = None) -> int:
        return self._queue.resume(
            self._policy, entity_kind=str(entity_kind) if entity_kind is not None else None
        )

    def generate_report(self) -> BackfillReport:
        counts = self._queue.status_counts(self._policy)
        total = sum(counts.values())
        completed = counts.get("COMPLETED", 0)
        failure_reasons = dict(self._queue.failure_reasons(self._policy))
        stale_rows = self._session.execute(
            text(
                "SELECT 'PERSON' AS entity_kind, COUNT(*) AS cnt FROM person "
                "WHERE source_active=1 AND detail_status <> 'COMPLETE' "
                "UNION ALL "
                "SELECT 'CHARACTER' AS entity_kind, COUNT(*) AS cnt FROM `character` "
                "WHERE source_active=1 AND detail_status <> 'COMPLETE'"
            ),
        ).mappings().all()
        stale_by_kind = {str(r["entity_kind"]): int(r["cnt"]) for r in stale_rows}
        return BackfillReport(
            total_jobs=total,
            completed=completed,
            pending=counts.get("PENDING", 0),
            failed=counts.get("FAILED", 0),
            abandoned=counts.get("ABANDONED", 0),
            coverage_pct=(completed / total * 100) if total > 0 else 0.0,
            failure_reasons=failure_reasons,
            stale_entities=sum(stale_by_kind.values()),
            stale_by_kind=stale_by_kind,
        )

def compute_source_hash(data: dict) -> str:
    canonical = json.dumps(data, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

def _dt(value: datetime) -> datetime:
    return value.replace(microsecond=0)

def _sanitize(message: str) -> str:
    message = re.sub(r"[\x00-\x1f\x7f]", " ", message)
    message = re.sub(r"(?i)\bauthorization\s*:\s*bearer\s+[^\s,;]+", "Authorization: Bearer ***", message)
    message = re.sub(r"(?i)\b(?:password|passwd|pwd|token|api[_-]?key)\s*[:=]\s*[^\s,;]+", "***", message)
    return message
