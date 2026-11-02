"""ENTITY_DETAIL 任务的 MySQL 仓储实现（统一 job 表）。

提供 claim/lease、重试退避、checkpoint、暂停/恢复和失败报告。
遵循 indexer repository 相同的 lease 模式：
- claim 使用 FOR UPDATE SKIP LOCKED 避免多 worker 竞争
- lease 通过 updated_at 时间戳实现超时回收
- 失败使用指数退避，超过 max_attempts 后标记 ABANDONED

差异元数据（source_id / checkpoint_json / source_hash）存 job.payload_json；
type='ENTITY_DETAIL'，index_version=''。
"""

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
LEASE_SECONDS = 10 * 60  # 10 分钟 lease


@dataclass(frozen=True)
class DetailJob:
    """一条待处理的详情回填任务。"""

    id: int
    entity_kind: EntityKind
    entity_id: int
    source_id: int
    status: JobStatus
    attempts: int
    max_attempts: int
    checkpoint_json: str | None = None
    # 认领时刻即本任务的租约令牌；终态写入用它做围栏。
    claimed_at: datetime | None = None


@dataclass(frozen=True)
class BackfillReport:
    """回填覆盖率与失败统计。"""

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
        """返回不含敏感错误正文的机器可读报告。"""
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
    """job 表（type=ENTITY_DETAIL）的读写边界。"""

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
        # job 状态机只有一份（jobs/queue.py）；回填特有的业务写入留在本类。
        self._queue = JobQueue(session, now=now)
        self._policy = policy_for("ENTITY_DETAIL")

    def enqueue(self, entity_kind: EntityKind, entity_id: int, source_id: int) -> None:
        """幂等入队：已存在则刷新 payload，不重复创建。"""
        self._queue.enqueue_detail(
            self._policy,
            entity_kind=str(entity_kind),
            entity_id=entity_id,
            payload=_encode_payload({"source_id": source_id}),
        )

    def claim_batch(self, batch_size: int = 5) -> list[DetailJob]:
        """认领一批待处理任务；过期租约先回收。

        可领谓词保留 `next_retry_at IS NULL`（ADR 0009：本 type 用它表示「解除暂停、立即可领」）。
        """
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
        """标记完成并更新实体状态。租约已丢时返回 False 且**不动实体**。

        围栏是本类此前缺的一环：过期 worker 迟到完成会把实体标成 COMPLETE，
        覆盖掉重新认领它的那一个 worker 的结果。
        """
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
        """标记失败并设置指数退避重试；超过最大次数则 ABANDONED。"""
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
        """保存回填断点（带租约围栏：被回收的 worker 不该续写断点）。"""
        with self._session.begin():
            return self._queue.lease(
                self._policy, job_id=job_id, lease_updated_at=lease_updated_at
            ).checkpoint(json.dumps(checkpoint))

    def pause(self, entity_kind: EntityKind | None = None) -> int:
        """暂停待办任务（next_retry_at 推到远未来；本 type 的 NULL 表示立即可领）。"""
        return self._queue.pause(
            self._policy, entity_kind=str(entity_kind) if entity_kind is not None else None
        )

    def resume(self, entity_kind: EntityKind | None = None) -> int:
        """恢复暂停的任务：把 next_retry_at 清成 NULL。"""
        return self._queue.resume(
            self._policy, entity_kind=str(entity_kind) if entity_kind is not None else None
        )

    def generate_report(self) -> BackfillReport:
        """生成回填覆盖率与失败原因报告。"""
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
    """计算来源数据的确定性哈希。"""
    canonical = json.dumps(data, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _dt(value: datetime) -> datetime:
    return value.replace(microsecond=0)


def _sanitize(message: str) -> str:
    """脱敏错误信息。"""
    message = re.sub(r"[\x00-\x1f\x7f]", " ", message)
    message = re.sub(r"(?i)\bauthorization\s*:\s*bearer\s+[^\s,;]+", "Authorization: Bearer ***", message)
    message = re.sub(r"(?i)\b(?:password|passwd|pwd|token|api[_-]?key)\s*[:=]\s*[^\s,;]+", "***", message)
    return message
