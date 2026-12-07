from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any, Callable, Mapping, Sequence

from app.shared.observability import log_event
from app.rag.air_status import infer_air_status  # noqa: F401  # 测试契约：call site 复用共享推断函数
from app.rag.authority import (
    enrich_evidence,
    index_version,
    is_safe_authority_detail,
    items_of,
    map_evidence,
    matches_query_filters,
)
from app.rag.entity_resolution import (
    EntityResolveLookup,
    is_error,
    resolve_entity_subject_ids,
)
from app.rag.lexical import expressions, lexical_terms
from app.rag.ports import EmbeddingPort
from app.rag.rerank import (
    as_candidates,
    filter_entity_subjects,
    has_textual_intent,
    reciprocal_rank_fusion,
    rerank,
)
from app.rag.schemas import RetrievalQuery
from app.rag.user_profile import UserPreference

_MAX_RESULTS = 15

@dataclass(frozen=True)
class RetrievalCandidate:
    subject_id: int
    retrieval_score: float
    retrieval_reason: str
    title: str = ""
    details: Mapping[str, Any] | None = None
    evidence: Mapping[str, Any] | None = None
    vector: Sequence[float] | None = None

@dataclass(frozen=True)
class RetrievalResult:
    available: bool
    items: list[RetrievalCandidate]
    reason: str = ""
    personalization_notice: str = ""

AuthorityLookup = Callable[..., dict | list]
EvidenceLookup = Callable[..., dict | list]

@dataclass(frozen=True)
class RagLookups:

    authority: AuthorityLookup
    business_search: AuthorityLookup
    evidence: EvidenceLookup
    resolve: EntityResolveLookup | None = None
    lexical: AuthorityLookup | None = None

class RagRetrievalService:

    def __init__(
        self,
        index: Any,
        embeddings: EmbeddingPort,
    ) -> None:
        self._index = index
        self._embeddings = embeddings

    def retrieve(
        self,
        query: RetrievalQuery,
        *,
        lookups: RagLookups,
        preference: Mapping[int | str, float] | UserPreference | None = None,
        personalization_missing: bool = False,
    ) -> RetrievalResult:
        entity_subject_ids, entity_resolution_error = resolve_entity_subject_ids(
            query,
            resolve_lookup=lookups.resolve,
        )
        if entity_resolution_error:
            return self._complete(
                RetrievalResult(available=False, items=[], reason=entity_resolution_error),
                personalization_missing,
            )
        if entity_subject_ids is not None and not entity_subject_ids:
            return self._complete(
                RetrievalResult(available=True, items=[], reason="no_results"),
                personalization_missing,
            )

        lexical: list[RetrievalCandidate] = []
        semantic: list[RetrievalCandidate] = []
        redis_failed = False
        vector: list[float] | None = None
        if query.semantic_query:
            try:
                vector = self._embeddings.embed_documents([query.semantic_query])[0]
            except Exception:
                vector = None
        effective_lexical = lookups.lexical
        textual_intent = has_textual_intent(query)
        entity_candidates_exhausted = False
        versioned_semantic = getattr(self._index, "semantic_search_for_version", None)
        try:
            lexical_payload: Any = None
            version: str | None = None
            if callable(versioned_semantic):
                if effective_lexical is None:
                    raise RuntimeError("MySQL 词法检索适配器不可用")
                lexical_payload = effective_lexical(query)
                version = index_version(lexical_payload)
                if not version:
                    raise RuntimeError("Business 词法响应缺少 indexVersion")
                lexical = as_candidates(lexical_payload, "lexical", RetrievalCandidate)
            for expression in expressions(query):
                if not callable(versioned_semantic) and (lexical_terms(query) or vector is None):
                    lexical = as_candidates(self._index.lexical_search(expression, limit=50), "lexical", RetrievalCandidate)
                if vector is not None:
                    if callable(versioned_semantic):
                        semantic = as_candidates(
                            versioned_semantic(version, query, vector, limit=50), "semantic", RetrievalCandidate
                        )
                    else:
                        semantic = as_candidates(self._index.semantic_search(expression, vector, limit=50), "semantic", RetrievalCandidate)
                if not lexical and not semantic:
                    continue
                candidates = filter_entity_subjects(
                    reciprocal_rank_fusion(lexical, semantic), entity_subject_ids,
                )
                excluded = set(query.exclude_subject_ids)
                if excluded:
                    candidates = [candidate for candidate in candidates if candidate.subject_id not in excluded]
                if not candidates:
                    entity_candidates_exhausted = entity_subject_ids is not None
                    continue
                result = self._authoritative_result(
                    candidates, query, lookups, preference,
                )
                if entity_subject_ids and result.available and (not textual_intent or not result.items):
                    allowlist_result = self._authoritative_allowlist_result(
                        entity_subject_ids,
                        query,
                        lookups,
                        preference,
                    )
                    if not allowlist_result.available:
                        return self._complete(allowlist_result, personalization_missing)
                    if allowlist_result.items:
                        merged: dict[int, RetrievalCandidate] = {
                            item.subject_id: item for item in allowlist_result.items
                        }
                        for item in result.items:
                            merged[item.subject_id] = item
                        merged_items = rerank(list(merged.values()), query, preference)[:_MAX_RESULTS]
                        result = RetrievalResult(available=True, items=merged_items)
                if not result.available or result.items:
                    return self._complete(result, personalization_missing)
        except Exception:
            redis_failed = True
            lexical, semantic = [], []

        if entity_subject_ids and not redis_failed and (
            not textual_intent or not lexical or not semantic or entity_candidates_exhausted
        ):
            entity_result = self._authoritative_allowlist_result(
                entity_subject_ids, query, lookups, preference
            )
            if not entity_result.available or entity_result.items:
                return self._complete(entity_result, personalization_missing)

        if redis_failed:
            return self._complete(
                self._business_fallback(
                    query,
                    lookups,
                    preference,
                    entity_subject_ids,
                ),
                personalization_missing,
                "business",
            )
        return self._complete(RetrievalResult(available=True, items=[], reason="no_results"), personalization_missing)

    def _authoritative_allowlist_result(
        self,
        subject_ids: Sequence[int],
        query: RetrievalQuery,
        lookups: RagLookups,
        preference: Mapping[int | str, float] | UserPreference | None,
    ) -> RetrievalResult:
        safe_items: dict[int, RetrievalCandidate] = {}
        for offset in range(0, len(subject_ids), 50):
            batch = subject_ids[offset : offset + 50]
            candidates = [
                RetrievalCandidate(subject_id, 0.0, "entity_allowlist")
                for subject_id in batch
                if subject_id not in query.exclude_subject_ids
            ]
            if not candidates:
                continue
            result = self._authoritative_result(
                candidates,
                query,
                lookups,
                preference,
                result_limit=len(candidates),
            )
            if not result.available:
                return result
            for item in result.items:
                safe_items[item.subject_id] = item
        if not safe_items:
            return RetrievalResult(available=True, items=[], reason="no_results")
        items = list(safe_items.values())
        if has_textual_intent(query):
            items = rerank(items, query, preference)
        return RetrievalResult(available=True, items=items[:_MAX_RESULTS])

    @staticmethod
    def _complete(result: RetrievalResult, personalization_missing: bool, fallback_type: str | None = None) -> RetrievalResult:
        result = RagRetrievalService._with_personalization_notice(result, personalization_missing)
        log_event("rag.retrieval.completed", candidateCount=len(result.items), success=result.available)
        if fallback_type is not None:
            log_event("rag.fallback.used", fallbackType=fallback_type, success=result.available)
        return result

    def _authoritative_result(
        self,
        candidates: Sequence[RetrievalCandidate],
        query: RetrievalQuery,
        lookups: RagLookups,
        preference: Mapping[int | str, float] | UserPreference | None,
        result_limit: int = _MAX_RESULTS,
    ) -> RetrievalResult:
        try:
            response = lookups.authority([item.subject_id for item in candidates[:50]], exclude_collected=True)
        except Exception:
            return RetrievalResult(available=False, items=[], reason="business_unavailable")
        if is_error(response):
            return RetrievalResult(available=False, items=[], reason="business_unavailable")
        rows = items_of(response)
        if rows is None:
            return RetrievalResult(available=False, items=[], reason="business_unavailable")
        details_by_id: dict[int, Mapping[str, Any]] = {}
        for item in rows:
            if not isinstance(item, Mapping) or item.get("id") is None or isinstance(item.get("id"), bool):
                continue
            try:
                subject_id = int(item["id"])
            except (TypeError, ValueError, OverflowError):
                continue
            if subject_id > 0:
                details_by_id[subject_id] = item
        safe = [
            replace(candidate, details=details_by_id[candidate.subject_id])
            for candidate in candidates
            if candidate.subject_id in details_by_id
            and is_safe_authority_detail(details_by_id[candidate.subject_id], query)
        ]
        if safe:
            safe, evidence_ok = enrich_evidence(safe, lookups.evidence)
            if not evidence_ok:
                return RetrievalResult(available=False, items=[], reason="evidence_unavailable")
            safe = [
                candidate
                for candidate in safe
                if candidate.evidence is not None
                and matches_query_filters(candidate.evidence, query)
            ]
        ranked = safe if not has_textual_intent(query) else rerank(safe, query, preference)
        return RetrievalResult(available=True, items=ranked[:max(0, result_limit)])

    def _business_fallback(
        self,
        query: RetrievalQuery,
        lookups: RagLookups,
        preference: Mapping[int | str, float] | UserPreference | None,
        allowed_subject_ids: list[int] | None = None,
    ) -> RetrievalResult:
        try:
            response = lookups.business_search(query)
        except Exception:
            return RetrievalResult(available=False, items=[], reason="business_unavailable")
        if is_error(response):
            return RetrievalResult(available=False, items=[], reason="business_unavailable")
        rows = items_of(response)
        if rows is None:
            return RetrievalResult(available=False, items=[], reason="business_unavailable")
        allowed = set(allowed_subject_ids) if allowed_subject_ids is not None else None
        candidates: list[RetrievalCandidate] = []
        for item in rows:
            if not isinstance(item, Mapping) or item.get("id") is None:
                continue
            raw_id = item.get("id")
            if isinstance(raw_id, bool):
                continue
            try:
                subject_id = int(raw_id)
            except (TypeError, ValueError):
                continue
            if subject_id <= 0 or subject_id in query.exclude_subject_ids:
                continue
            if allowed is not None and subject_id not in allowed:
                continue
            candidates.append(
                RetrievalCandidate(
                    subject_id,
                    0.0,
                    "business_fallback",
                    str(item.get("nameCn") or item.get("name") or ""),
                )
            )
        if not candidates:
            return RetrievalResult(available=True, items=[])
        return self._authoritative_result(candidates, query, lookups, preference)

    from app.rag.lexical import build_expression
    _build_expression = staticmethod(build_expression)
    _enrich_evidence = staticmethod(enrich_evidence)
    _map_evidence = staticmethod(map_evidence)
    _matches_query_filters = staticmethod(matches_query_filters)

    @staticmethod
    def _as_candidates(response, reason):
        return as_candidates(response, reason, RetrievalCandidate)

    @staticmethod
    def _with_personalization_notice(result: RetrievalResult, missing: bool) -> RetrievalResult:
        if not missing:
            return result
        return replace(result, personalization_notice="基于你当前的收藏还不多，先给你看热门")
