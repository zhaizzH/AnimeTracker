from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import os
import re
from typing import Any, Callable

from sqlalchemy import text
from sqlalchemy.orm.exc import NoResultFound

from app.rag.profile_source import SubjectProfileQuery
from jobs.queue import JobQueue, policy_for


# 由 jobs/queue.py 的策略派生，避免同一组数字存在两份。
_POLICY = policy_for("RAG_INDEX")
MAX_ATTEMPTS = _POLICY.max_attempts
RUNNING_LEASE_SECONDS = _POLICY.lease_seconds


@dataclass(frozen=True)
class IndexJob:
    id: int
    subject_id: int
    index_version: str
    content_hash: str
    attempts: int
    status: str
    lease_updated_at: datetime | None = None


@dataclass(frozen=True)
class IndexSubject:
    subject_id: int
    title: str
    summary: str
    aliases: tuple[str, ...]
    meta_tags: tuple[str, ...]
    trusted_tags: tuple[str, ...]
    credits: tuple[str, ...]
    relations: tuple[str, ...]
    year: int | None
    quarter: int | None
    score: float | None
    rating_total: int | None
    collection_total: int | None
    air_status: str
    type: int
    nsfw: bool


class IndexJobRepository:
    """MySQL 是索引进度的权威来源，Redis 从不反向决定任务状态。"""

    def __init__(
        self,
        session,
        *,
        now: Callable[[], datetime] = datetime.now,
        trusted_tag_min_count: int | None = None,
        lease_session_factory: Callable[[], Any] | None = None,
    ):
        self._session = session
        self._now = now
        self._lease_session_factory = lease_session_factory
        self._trusted_tag_min_count = trusted_tag_min_count if trusted_tag_min_count is not None else int(
            os.getenv("RAG_TRUSTED_TAG_MIN_COUNT", "100")
        )
        # 读投影只有一份（app.rag.profile_source）：与 importer 共用，否则 content_hash 会漂移。
        self._profile_query = SubjectProfileQuery(session, trusted_tag_min_count=self._trusted_tag_min_count)
        # job 状态机只有一份（jobs/queue.py）；本类只做索引特有的投影。
        self._queue = JobQueue(session, now=self._now)
        self._policy = _POLICY

    def claim_batch(self, index_version: str, limit: int) -> list[IndexJob]:
        if not index_version:
            raise ValueError("index_version 不能为空")
        if limit < 1:
            return []
        scope = {"index_version": index_version}
        with self._session.begin():
            self._queue.reclaim_expired(self._policy, scope=scope)
            rows = self._queue.claim(self._policy, limit=limit, scope=scope)
        return [
            IndexJob(
                claimed.job_id,
                int(claimed.row["entity_id"]),
                str(claimed.row["index_version"]),
                str(claimed.row["content_hash"]),
                claimed.attempts,
                self._policy.claimed_status,
                claimed.lease_updated_at,
            )
            for claimed in rows
        ]

    def load_subject(self, job: IndexJob) -> IndexSubject:
        """索引只面向可检索条目：type/nsfw 门控在这里显式声明，不再藏在 SQL 尾巴里。"""
        with self._session.begin():
            row = self._profile_query.read(job.subject_id, indexable_only=True)
        if row is None:
            # 保持既有失败语义：调用方按「实体已不存在/不可索引」处理，不重试。
            raise NoResultFound(f"subject {job.subject_id} 不可索引或不存在")
        source = row.source
        meta = row.meta
        return IndexSubject(
            subject_id=row.subject_id,
            title=source.title,
            summary=source.summary,
            aliases=source.aliases,
            meta_tags=source.meta_tags,
            trusted_tags=source.trusted_tags,
            credits=source.credits,
            relations=source.relations,
            year=meta.year,
            quarter=meta.quarter,
            score=meta.score,
            rating_total=meta.rating_total,
            collection_total=meta.collection_total,
            air_status=meta.air_status,
            type=meta.type,
            nsfw=meta.nsfw,
        )

    def upsert_search_document(self, job: IndexJob, subject: IndexSubject, profile: Any) -> None:
        """在写入 Vector Set 之前先持久化 MySQL 词法影子。

        该投影可重建，且永远不会成为权威来源；
        把它放在同一个 worker 事务边界内，
        可让失败的 Redis 写入可重试，且不丢失词法部分。
        """
        now = _datetime_seconds(self._now())
        aliases = "\n".join(subject.aliases)
        lexical_text = "\n".join((profile.text, subject.summary, *subject.meta_tags, *subject.credits, *subject.relations))
        with self._session.begin():
            self._session.execute(
                text(
                    "INSERT INTO search_document "
                    "(entity_kind, entity_id, index_version, profile_version, title, aliases, lexical_text, "
                    "content_hash, source_active, source_fetched_at, created_at, updated_at) "
                    "VALUES ('SUBJECT', :entity_id, :index_version, :profile_version, :title, :aliases, :lexical_text, "
                    ":content_hash, 1, :now, :now, :now) "
                    "ON DUPLICATE KEY UPDATE profile_version=VALUES(profile_version), title=VALUES(title), "
                    "aliases=VALUES(aliases), lexical_text=VALUES(lexical_text), content_hash=VALUES(content_hash), "
                    "source_active=1, source_fetched_at=VALUES(source_fetched_at), updated_at=VALUES(updated_at)"
                ),
                {
                    "entity_id": subject.subject_id,
                    "index_version": job.index_version,
                    "profile_version": profile.schema_version,
                    "title": subject.title[:255],
                    "aliases": aliases,
                    "lexical_text": lexical_text,
                    "content_hash": job.content_hash,
                    "now": now,
                },
            )

    @property
    def supports_lease_heartbeat(self) -> bool:
        return self._lease_session_factory is not None

    def renew_lease(self, job_id: int, *, lease_updated_at: datetime | None) -> datetime | None:
        """在独立短事务中续租；未匹配说明所有权已被回收。"""
        if lease_updated_at is None:
            return None
        session = self._lease_session_factory() if self._lease_session_factory is not None else self._session
        try:
            with session.begin():
                lease = JobQueue(session, now=self._now).lease(
                    self._policy, job_id=job_id, lease_updated_at=lease_updated_at
                )
                return lease.touch()
        finally:
            if self._lease_session_factory is not None:
                session.close()

    def mark_indexed(self, job_id: int, *, lease_updated_at: datetime | None) -> bool:
        if lease_updated_at is None:
            return False
        with self._session.begin():
            return self._queue.lease(self._policy, job_id=job_id, lease_updated_at=lease_updated_at).complete()

    def mark_retry(self, job_id: int, *, attempts: int, error: Exception, lease_updated_at: datetime | None) -> bool:
        if lease_updated_at is None:
            return False
        code, message = _error_details(error)
        with self._session.begin():
            return self._queue.lease(self._policy, job_id=job_id, lease_updated_at=lease_updated_at).retry(
                attempts=attempts, code=code, message=message
            )

    def mark_failed(self, job_id: int, *, error: Exception, lease_updated_at: datetime | None) -> bool:
        if lease_updated_at is None:
            return False
        code, message = _error_details(error)
        with self._session.begin():
            return self._queue.lease(self._policy, job_id=job_id, lease_updated_at=lease_updated_at).fail(
                code=code, message=message
            )

def _error_details(error: Exception) -> tuple[str, str]:
    message = re.sub(r"[\x00-\x1f\x7f]", " ", str(error))
    message = re.sub(r"(?i)\bauthorization\s*:\s*bearer\s+[^\s,;]+", "Authorization: Bearer ***", message)
    message = re.sub(r"(?i)\bbearer\s+[^\s,;]+", "Bearer ***", message)
    message = re.sub(r"(?i)\b(?:password|passwd|pwd|token|api[_-]?key)\s*[:=]\s*[^\s,;]+", "***", message)
    message = re.sub(r"//[^@/\s]*:[^@/\s]+@", "//***:***@", message)
    return type(error).__name__[:64], f"{type(error).__name__}: {message}"[:512]


def _datetime_seconds(value: datetime) -> datetime:
    return value.replace(microsecond=0)


