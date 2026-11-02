"""通用 SEARCH_INDEX 任务仓储实现（统一 job 表）。

支持 SUBJECT/EPISODE/PERSON/CHARACTER 多实体类型的索引任务管理。
type='SEARCH_INDEX'；embedding 元组与 profile_version 存 payload_json。
"""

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
    """认领后的任务快照，包含 lease 标记。"""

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
    """job 表（type=SEARCH_INDEX）的 MySQL 实现。

    遵循 claim/lease/complete/fail/tombstone 生命周期。
    """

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
        # job 状态机只有一份（jobs/queue.py）；本类只做搜索索引特有的投影。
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
        """幂等写入索引任务；hash 未变返回 COMPLETED（不重复入队）。"""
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
        # 本类对外只有两种结果：已完成（不重复入队）与待办。
        return JobStatus.COMPLETED if result == "COMPLETED" else JobStatus.PENDING

    def claim_batch(
        self, batch_size: int, *, index_version: str, lease_seconds: int | None = None
    ) -> list[ClaimedJob]:
        """认领一批待索引任务，处理过期 lease 恢复。"""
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
        """标记索引完成。`claimed_at=None` 是旧调用方语义：只按状态围栏。"""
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
        """标记失败并设置退避重试；超过最大次数则 ABANDONED。"""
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
        """实体被删除时产生 tombstone 工作，消费者据此从索引中移除。"""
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
        """返回指定版本的待处理任务数量。"""
        with self._session.begin():
            return self._queue.count_pending(self._policy, scope={"index_version": index_version})

    def tombstone_batch(self, index_version: str, limit: int = 10) -> list[ClaimedJob]:
        """认领 tombstone 任务用于从索引中删除文档。"""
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
    """移除控制字符和敏感凭据。"""
    result = re.sub(r"[\x00-\x1f\x7f]", " ", message)
    result = re.sub(r"(?i)\bauthorization\s*:\s*bearer\s+[^\s,;]+", "Authorization: Bearer ***", result)
    result = re.sub(r"(?i)\b(?:password|passwd|pwd|token|api[_-]?key)\s*[:=]\s*[^\s,;]+", "***", result)
    result = re.sub(r"//[^@/\s]*:[^@/\s]+@", "//***:***@", result)
    return result
