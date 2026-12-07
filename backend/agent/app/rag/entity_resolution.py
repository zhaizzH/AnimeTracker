from __future__ import annotations

from typing import Any, Callable, Mapping

from app.adapters.business_envelope import is_error as envelope_is_error
from app.adapters.business_envelope import items as envelope_items
from app.rag.schemas import RetrievalQuery

EntityResolveLookup = Callable[..., dict | list]

def is_error(response: Any) -> bool:
    return envelope_is_error(response)

def resolve_entity_subject_ids(
    query: RetrievalQuery,
    *,
    resolve_lookup: EntityResolveLookup | None,
) -> tuple[list[int] | None, str | None]:
    requested = [
        ("PERSON", query.person_ids),
        ("CHARACTER", query.character_ids),
        ("ACTOR", query.actor_ids),
        ("RELATION_SUBJECT", query.relation_subject_ids),
    ]
    if not any(ids for _, ids in requested):
        return None, None
    if resolve_lookup is None:
        return [], "entity_resolution_unavailable"

    allowed: list[int] | None = None
    for entity_type, entity_ids in requested:
        if not entity_ids:
            continue
        try:
            response = resolve_lookup(entity_type, list(entity_ids))
        except Exception:
            return [], "entity_resolution_unavailable"
        if is_error(response):
            return [], "entity_resolution_unavailable"
        resolved, valid = safe_resolved_subject_ids(response)
        if not valid:
            return [], "entity_resolution_unavailable"
        if allowed is None:
            allowed = resolved
        else:
            resolved_set = set(resolved)
            allowed = [subject_id for subject_id in allowed if subject_id in resolved_set]
        if not allowed:
            return [], None
    return allowed or [], None

def safe_resolved_subject_ids(response: Any) -> tuple[list[int], bool]:
    if isinstance(response, list):
        if response and isinstance(response[0], int):
            return [], False
        rows = response
    elif isinstance(response, Mapping):
        rows = envelope_items(response)
        if rows is None:
            return [], False
    else:
        return [], False
    subject_ids: list[int] = []
    seen: set[int] = set()
    for row in rows:
        if not isinstance(row, Mapping):
            return [], False
        raw_id = row.get("subjectId", row.get("subject_id", row.get("id")))
        if isinstance(raw_id, bool):
            return [], False
        try:
            subject_id = int(raw_id)
        except (TypeError, ValueError):
            return [], False
        if subject_id <= 0 or not is_safe_subject_response(row):
            return [], False
        if subject_id not in seen:
            seen.add(subject_id)
            subject_ids.append(subject_id)
    return subject_ids, True

def is_safe_subject_response(item: Mapping[str, Any]) -> bool:
    try:
        if int(item.get("type") or 0) != 2 or item.get("nsfw") is not False:
            return False
        if item.get("active") is not True:
            return False
        if "importStatus" in item and int(item.get("importStatus") or 0) != 1:
            return False
        if "import_status" in item and int(item.get("import_status") or 0) != 1:
            return False
    except (TypeError, ValueError):
        return False
    return True
