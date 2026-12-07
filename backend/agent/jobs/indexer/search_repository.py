
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import os
import re
from typing import Any, Callable

from sqlalchemy import text

from jobs.queue import JobQueue, policy_for

from app.entities.enums import EntityKind, JobStatus
from jobs.job_payload import decode as _decode_payload, encode as _encode_payload

MAX_ATTEMPTS = 5
RUNNING_LEASE_SECONDS = 15 * 60
DEFAULT_LEASE_SECONDS = int(os.getenv("SEARCH_INDEX_LEASE_SECONDS", "300"))

@dataclass(frozen=True)
class ClaimedJob:

    id: int
    entity_kind: EntityKind
    entity_id: int
    index_version: str
    profile_version: str
    content_hash: str
    embedding_provider: str
    embedding_model: str
    embedding_dimensions: int
    attempts: int
    status: JobStatus
    claimed_at: datetime | None = None

class SearchIndexJobRepositoryImpl:

    def __init__(
        self,
        session,
        *,
        now: Callable[[], datetime] = datetime.now,
        lease_session_factory: Callable[[], Any] | None = None,
    ):
        self._session = session
        self._now = now
        self._lease_session_factory = lease_session_factory
        self._queue = JobQueue(session, now=now)
        self._policy = policy_for("SEARCH_INDEX")

    def enqueue(
        self,
        entity_kind: EntityKind,
        entity_id: int,
        index_version: str,
        content_hash: str,
        *,
        embedding_model: str = "text-embedding-v4",
        embedding_dimensions: int = 1024,
        profile_version: str = "v1",
    ) -> JobStatus:
        if not index_version:
            raise ValueError("index_version 不能为空")
        if not content_hash:
            raise ValueError("content_hash 不能为空")
        payload = _encode_payload({
            "embedding_provider": "dashscope",
            "embedding_model": embedding_model,
            "embedding_dimensions": embedding_dimensions,
            "profile_version": profile_version,
        })
        with self._session.begin():
            result = self._queue.enqueue(
                self._policy,
                entity_kind=str(entity_kind),
                entity_id=entity_id,
                index_version=index_version,
                content_hash=content_hash,
                payload=payload,
            )
        return JobStatus.COMPLETED if result == "COMPLETED" else JobStatus.PENDING

    def claim_batch(
        self, batch_size: int, *, index_version: str, lease_seconds: int | None = None
    ) -> list[ClaimedJob]:
        if batch_size < 1:
            return []
        scope = {"index_version": index_version}
        with self._session.begin():
            self._queue.reclaim_expired(self._policy, scope=scope, lease_seconds=lease_seconds)
            rows = self._queue.claim(self._policy, limit=batch_size, scope=scope)
        return [
            _claimed_job(claimed.row, claimed.attempts, claimed.lease_updated_at or self._now())
            for claimed in rows
        ]

    def mark_completed(self, job_id: int, *, claimed_at: datetime | None = None) -> bool:
        with self._session.begin():
            return self._queue.lease(self._policy, job_id=job_id, lease_updated_at=claimed_at).complete()

    def mark_failed(
        self,
        job_id: int,
        *,
        error_code: str,
        error_message: str,
        retry_seconds: int = 0,
        claimed_at: datetime | None = None,
    ) -> bool:
        with self._session.begin():
            attempts_left = self._queue.attempts_of(self._policy, job_id)
            if attempts_left is None:
                return False
            attempts, max_attempts = attempts_left
            return self._queue.lease(self._policy, job_id=job_id, lease_updated_at=claimed_at).retry(
                attempts=attempts,
                code=error_code[:64],
                message=_sanitize_message(error_message)[:512],
                retry_seconds=retry_seconds or None,
                max_attempts=max_attempts,
            )

    def mark_tombstone(self, entity_kind: EntityKind, entity_id: int, index_version: str) -> None:
        with self._session.begin():
            self._queue.tombstone(
                self._policy,
                entity_kind=str(entity_kind),
                entity_id=entity_id,
                index_version=index_version,
            )

    def deactivate_search_document(self, job: ClaimedJob) -> None:
        now = self._now().replace(microsecond=0)
        with self._session.begin():
            self._session.execute(
                text(
                    "UPDATE search_document SET source_active=0, updated_at=:now "
                    "WHERE entity_kind=:kind AND entity_id=:entity_id AND index_version=:index_version"
                ),
                {"kind": job.entity_kind.value, "entity_id": job.entity_id, "index_version": job.index_version, "now": now},
            )

    def pending_count(self, index_version: str) -> int:
        with self._session.begin():
            return self._queue.count_pending(self._policy, scope={"index_version": index_version})

    def tombstone_batch(self, index_version: str, limit: int = 10) -> list[ClaimedJob]:
        if limit < 1:
            return []
        with self._session.begin():
            rows = self._queue.claim_tombstones(
                self._policy, limit=limit, scope={"index_version": index_version}
            )
        return [
            _claimed_job(claimed.row, claimed.attempts, claimed.lease_updated_at or self._now())
            for claimed in rows
        ]

def _claimed_job(row, attempts: int, now: datetime) -> ClaimedJob:
    payload = _decode_payload(row["payload_json"]) if "payload_json" in row else {}
    return ClaimedJob(
        id=int(row["id"]),
        entity_kind=EntityKind(str(row["entity_kind"])),
        entity_id=int(row["entity_id"]),
        index_version=str(row["index_version"]),
        profile_version=str(payload.get("profile_version") or ""),
        content_hash=str(row["content_hash"]),
        embedding_provider=str(payload.get("embedding_provider") or "dashscope"),
        embedding_model=str(payload.get("embedding_model") or ""),
        embedding_dimensions=int(payload.get("embedding_dimensions") or 0),
        attempts=attempts,
        status=JobStatus.CLAIMED,
        claimed_at=now,
    )

def _sanitize_message(message: str) -> str:
    result = re.sub(r"[\x00-\x1f\x7f]", " ", message)
    result = re.sub(r"(?i)\bauthorization\s*:\s*bearer\s+[^\s,;]+", "Authorization: Bearer ***", result)
    result = re.sub(r"(?i)\b(?:password|passwd|pwd|token|api[_-]?key)\s*[:=]\s*[^\s,;]+", "***", result)
    result = re.sub(r"//[^@/\s]*:[^@/\s]+@", "//***:***@", result)
    return result
