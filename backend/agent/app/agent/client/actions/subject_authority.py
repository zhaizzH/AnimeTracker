
from __future__ import annotations

from typing import Any

from app.agent.client.actions.candidate_matcher import (  # noqa: SLF001 — 跨模块复用私有辅助，避免重复实现
    _safe_subject_id,
    dedup_ids,
)
from app.adapters.business_envelope import classify
from app.adapters.business_envelope import items as envelope_items
from app.adapters.business_envelope import is_error
from app.agent.ports import BusinessApi

def _batch_items(response: Any) -> list[Any] | None:
    return envelope_items(response)

def _is_safe_batch_item(item: Any) -> bool:
    if not isinstance(item, dict):
        return False
    try:
        if int(item.get("type") or 0) != 2:
            return False
    except (TypeError, ValueError):
        return False
    return item.get("nsfw") is False and item.get("active") is True

def filter_authoritative(
    subject_ids: list[int],
    api: BusinessApi,
) -> tuple[dict[int, dict] | None, dict | None]:
    ids = dedup_ids(subject_ids)
    if not ids:
        return {}, None
    try:
        response = api.batch_subjects(ids, exclude_collected=False)
    except Exception:  # noqa: BLE001 - 网络/适配器异常按基础设施错误处理
        return None, {"error": True, "message": "校验番剧失败，请稍后再试"}
    if is_error(response):
        envelope = classify(response)
        return None, {
            "error": True,
            "code": envelope.code,
            "message": envelope.message or "校验番剧失败",
        }
    rows = _batch_items(response)
    if rows is None:
        return None, {"error": True, "message": "校验番剧失败，请稍后再试"}
    details: dict[int, dict] = {}
    for item in rows:
        subject_id = _safe_subject_id(item.get("id")) if isinstance(item, dict) else None
        if subject_id is not None and subject_id not in details:
            details[subject_id] = item
    valid: dict[int, dict] = {}
    for subject_id in ids:
        item = details.get(subject_id)
        if item is not None and _is_safe_batch_item(item):
            valid[subject_id] = item
    return valid, None

def _display_name(detail: dict | None, fallback: str = "") -> str:
    if isinstance(detail, dict):
        name = detail.get("nameCn") or detail.get("name")
        if isinstance(name, str) and name.strip():
            return name.strip()
    return fallback or ""
