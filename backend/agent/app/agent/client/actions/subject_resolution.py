
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Annotated, Any

from langchain_core.tools import tool
from langgraph.prebuilt import InjectedState

from app.adapters.business_envelope import is_error
from app.adapters.business_envelope import items as envelope_items
from app.adapters.business_envelope import result_payload
from app.agent.client.actions.title_normalizer import normalize_title  # noqa: F401 — re-export 兼容
from app.agent.client.actions.candidate_matcher import (  # noqa: F401 — re-export 兼容
    dedup_ids,
    select_candidate,
    unique_exact_match_ids,
    _safe_subject_id,
)
from app.agent.client.actions.subject_authority import (  # noqa: F401 — re-export 兼容
    filter_authoritative,
    _display_name,
)
from app.agent.client.actions.wishlist import build_wishlist_preview
from app.agent.client.actions.collection_state import require_user as _require_user
from app.agent.client.actions.write_guard import is_expired as _is_expired
from app.agent.middleware import tool_call_status
from app.agent.ports import BusinessApi, BusinessGateway
from app.chat.pending_action import (
    SubjectResolutionCandidate,
    SubjectResolutionPendingAction,
)
from app.chat.pending_events import emit_pending_action_clear, emit_pending_action_set
from app.chat.user import UserInfo
from app.rag.schemas import RetrievalQuery
from app.rag.use_case import RetrieveSubjectsUseCase

_RESOLUTION_TTL_SECONDS = 600
_MAX_RESOLUTION_CANDIDATES = 10
_SEARCH_SIZE = 15
_RAG_QUERY_MAX_LEN = 200

def _candidates_from_rows(
    rows: list[dict],
    id_key: str,
    source: str,
    match_type: str,
    only_ids: list[int] | None = None,
) -> list[dict]:
    wanted = set(only_ids) if only_ids is not None else None
    candidates: list[dict] = []
    seen: set[int] = set()
    for row in rows:
        subject_id = _safe_subject_id(row.get(id_key))
        if subject_id is None or subject_id in seen:
            continue
        if wanted is not None and subject_id not in wanted:
            continue
        seen.add(subject_id)
        candidates.append(
            {
                "subjectId": subject_id,
                "name": str(row.get("nameCn") or row.get("name") or row.get("title") or ""),
                "matchSource": source,
                "matchType": match_type,
            }
        )
    return candidates

def _business_lookup(title: str, api: BusinessApi) -> dict:
    try:
        response = api.search_subjects(title, size=_SEARCH_SIZE)
    except Exception:  # noqa: BLE001 - 基础设施错误不得伪装成无结果，也不回退 RAG
        return {"error": {"error": True, "message": "搜索番剧失败，请稍后再试"}}
    if is_error(response):
        error = result_payload(response)
        return {
            "error": {
                "error": True,
                "code": error.get("code"),
                "message": error.get("message", "搜索番剧失败"),
            }
        }
    rows = _search_rows(response)
    matched_ids, exact_unique = unique_exact_match_ids(title, rows, "id")
    if exact_unique:
        return {
            "error": None,
            "candidates": _candidates_from_rows(rows, "id", "BUSINESS", "EXACT", matched_ids),
            "exact_unique": True,
            "empty": False,
        }
    if matched_ids:
        return {
            "error": None,
            "candidates": _candidates_from_rows(rows, "id", "BUSINESS", "CANDIDATE", matched_ids),
            "exact_unique": False,
            "empty": False,
        }
    if rows:
        return {
            "error": None,
            "candidates": _candidates_from_rows(rows, "id", "BUSINESS", "CANDIDATE"),
            "exact_unique": False,
            "empty": False,
        }
    return {"error": None, "candidates": [], "exact_unique": False, "empty": True}

def _rag_lookup(title: str, user: UserInfo, retrieval: RetrieveSubjectsUseCase) -> dict:
    try:
        query = RetrievalQuery(semantic_query=title[:_RAG_QUERY_MAX_LEN])
    except Exception:  # noqa: BLE001 - 标题含非法控制字符或过长
        return {"error": {"error": True, "message": "标题包含非法字符或过长"}}
    try:
        result = retrieval.execute(query, mode="search", user=user)
    except Exception:  # noqa: BLE001 - RAG 异常按不可用处理，不伪装成无结果
        return {"error": {"error": True, "message": "名称解析暂时不可用，请稍后再试或直接提供番剧ID"}}
    if not isinstance(result, dict) or not result.get("available"):
        return {"error": {"error": True, "message": "名称解析暂时不可用，请稍后再试或直接提供番剧ID"}}
    items = result.get("items")
    rows = [item for item in items if isinstance(item, dict)] if isinstance(items, list) else []
    matched_ids, exact_unique = unique_exact_match_ids(title, rows, "subjectId")
    if exact_unique:
        return {
            "error": None,
            "candidates": _candidates_from_rows(rows, "subjectId", "RAG", "EXACT", matched_ids),
            "exact_unique": True,
            "empty": False,
        }
    if matched_ids:
        return {
            "error": None,
            "candidates": _candidates_from_rows(rows, "subjectId", "RAG", "CANDIDATE", matched_ids),
            "exact_unique": False,
            "empty": False,
        }
    if rows:
        return {
            "error": None,
            "candidates": _candidates_from_rows(rows, "subjectId", "RAG", "CANDIDATE"),
            "exact_unique": False,
            "empty": False,
        }
    return {"error": None, "candidates": [], "exact_unique": False, "empty": True}

def build_resolution_action(
    user: UserInfo,
    query: str,
    survivors: list[dict],
    collection_type: int | None = None,
) -> SubjectResolutionPendingAction:
    return SubjectResolutionPendingAction(
        type="SUBJECT_RESOLUTION",
        user_id=user.user_id,
        expires_at=datetime.now(timezone.utc) + timedelta(seconds=_RESOLUTION_TTL_SECONDS),
        query=query,
        collection_type=collection_type,
        candidates=[
            SubjectResolutionCandidate(
                subject_id=c["subjectId"],
                subject_name=c["name"],
                match_source=c["matchSource"],
                match_type=c["matchType"],
            )
            for c in survivors
        ],
    )

def resolve_candidates(
    title: str,
    subject_id: int | None,
    user: UserInfo,
    business: BusinessGateway,
    retrieval: RetrieveSubjectsUseCase,
) -> dict:
    explicit_id = _safe_subject_id(subject_id)
    api = business.for_user(user.token)
    if explicit_id is not None:
        candidates = [{"subjectId": explicit_id, "name": "", "matchSource": "EXPLICIT", "matchType": "EXACT"}]
        exact_unique = True
        query = str(explicit_id)
    else:
        query = (title or "").strip()
        if not query:
            return {"kind": "no_match", "reason": "empty_query"}
        stage = _business_lookup(query, api)
        if stage["error"] is not None:
            return {"kind": "error", "response": stage["error"]}
        candidates, exact_unique = stage["candidates"], stage["exact_unique"]
        if stage["empty"]:
            stage = _rag_lookup(query, user, retrieval)
            if stage["error"] is not None:
                return {"kind": "error", "response": stage["error"]}
            candidates, exact_unique = stage["candidates"], stage["exact_unique"]

    ids = dedup_ids([c["subjectId"] for c in candidates])
    if not ids:
        return {"kind": "no_match", "reason": "no_results"}

    valid, batch_error = filter_authoritative(ids, api)
    if batch_error is not None:
        return {"kind": "error", "response": batch_error}

    survivors: list[dict] = []
    seen: set[int] = set()
    for candidate in candidates:
        sid = candidate["subjectId"]
        if sid in seen or sid not in valid:
            continue
        seen.add(sid)
        enriched = dict(candidate)
        enriched["name"] = _display_name(valid[sid], candidate.get("name", ""))
        survivors.append(enriched)
    survivors = survivors[:_MAX_RESOLUTION_CANDIDATES]

    if not survivors:
        return {"kind": "no_match", "reason": "no_valid_subject"}
    return {"kind": "ok", "survivors": survivors, "exact_unique": exact_unique, "query": query}

def finalize_resolution(outcome: dict, user: UserInfo, *, preview_one, collection_type: int | None) -> dict:
    if outcome["kind"] == "error":
        return outcome["response"]
    if outcome["kind"] == "no_match":
        return {"resolved": False, "reason": outcome["reason"], "message": "没有找到匹配项"}

    survivors, exact_unique, query = outcome["survivors"], outcome["exact_unique"], outcome["query"]
    if len(survivors) == 1 and exact_unique:
        preview = preview_one(survivors[0], user)
        if isinstance(preview, dict) and preview.get("error"):
            return preview
        return {"resolved": True, "matchType": "EXACT", "preview": preview}

    emit_pending_action_set(build_resolution_action(user, query, survivors, collection_type))
    return {
        "resolved": False,
        "reason": "multiple_candidates",
        "needsSelection": True,
        "message": "找到多个可能的番剧，请让用户选择",
        "candidates": [
            {
                "index": i + 1,
                "subjectId": c["subjectId"],
                "subjectName": c["name"],
                "matchSource": c["matchSource"],
            }
            for i, c in enumerate(survivors)
        ],
    }

def _search_rows(response: Any) -> list[dict]:
    return [row for row in (envelope_items(response) or []) if isinstance(row, dict)]

def _selection_message(code: str | None) -> str:
    if code == "ambiguous_name":
        return "候选名称不唯一，请按序号选择"
    return "选择无效，请按候选序号或唯一名称选择"

def build_subject_resolution_tools(business: BusinessGateway, retrieval: RetrieveSubjectsUseCase):
    @tool
    @tool_call_status(display_name="解析番剧标题")
    def resolve_subject_by_title(
            title: str = "",
            subject_id: int | None = None,
            user: Annotated[UserInfo | None, InjectedState("user")] = None) -> dict:
        """按单个番剧标题安全解析并预览加入「想看」。

        - 用户明确给出番剧ID时传 subject_id（跳过名称搜索，仍做权威校验）。
        - 只有标题时传 title（原始标题，勿改写为「第2季」等语义变体）。
        返回 preview 表示已进入既有加入想看预览，仍需用户明确确认；
        返回 needsSelection 时必须向用户展示候选并等待其选择，不得自行选中。"""
        err = _require_user(user)
        if err:
            return err
        emit_pending_action_clear()
        outcome = resolve_candidates(title, subject_id, user, business, retrieval)
        return finalize_resolution(
            outcome,
            user,
            preview_one=lambda only, u: build_wishlist_preview(
                [{"subjectId": only["subjectId"], "subjectName": only["name"]}], u, business
            ),
            collection_type=None,
        )

    @tool
    @tool_call_status(display_name="选择候选番剧")
    def select_resolved_subject(
            choice: int | str,
            pending: Annotated[SubjectResolutionPendingAction | None, InjectedState("pending_action")] = None,
            user: Annotated[UserInfo | None, InjectedState("user")] = None) -> dict:
        """从系统展示的候选中选择一部番剧，再进入加入想看预览。

        choice: 候选序号（从 1 开始）或唯一候选名称；不接受自造 subjectId。
        选择只作用于系统注入的 SUBJECT_RESOLUTION 状态，并会重新做权威校验。"""
        err = _require_user(user)
        if err:
            return err
        if pending is None or getattr(pending, "type", None) != "SUBJECT_RESOLUTION":
            return {"error": True, "message": "没有待选择的番剧候选"}
        if pending.user_id != user.user_id:
            emit_pending_action_clear()
            return {"error": True, "message": "候选状态不属于当前用户"}
        if _is_expired(pending.expires_at):
            emit_pending_action_clear()
            return {"error": True, "message": "候选已过期，请重新发起请求"}

        candidate, code = select_candidate(choice, pending.candidates)
        if candidate is None:
            return {"error": True, "reason": code, "message": _selection_message(code)}

        valid, batch_error = filter_authoritative([candidate.subject_id], business.for_user(user.token))
        if batch_error is not None:
            return batch_error
        if candidate.subject_id not in valid:
            emit_pending_action_clear()
            return {"error": True, "message": "该候选已不可用，请重新发起请求"}

        name = _display_name(valid[candidate.subject_id], candidate.subject_name)
        selected = {"subjectId": candidate.subject_id, "subjectName": name}
        target_type = getattr(pending, "collection_type", None)
        if target_type is None:
            preview = build_wishlist_preview(
                [{"subjectId": candidate.subject_id, "subjectName": name}], user, business
            )
            if preview.get("error"):
                return preview
            if not preview.get("pendingItems"):
                emit_pending_action_clear()
            return {"resolved": True, "selected": selected, "preview": preview}

        from app.agent.client.actions.collection_type import build_collection_type_preview

        preview = build_collection_type_preview(candidate.subject_id, name, target_type, user, business)
        if isinstance(preview, dict) and preview.get("error"):
            return preview
        if preview.get("action") == "NOOP":
            emit_pending_action_clear()
        return {"resolved": True, "selected": selected, "preview": preview}

    return [resolve_subject_by_title, select_resolved_subject]
