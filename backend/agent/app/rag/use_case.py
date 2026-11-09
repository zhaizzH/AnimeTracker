from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Callable, Literal, Mapping

from app.agent.ports import BusinessApi, BusinessGateway
from app.rag.air_status import infer_air_status
from app.rag.retrieval import AuthorityLookup, RagLookups, RagRetrievalService, RetrievalCandidate
from app.rag.query_planner import plan_retrieval_query
from app.rag.schemas import RetrievalQuery


RetrievalMode = Literal["search", "discover", "recommend"]


@dataclass
class RetrieveSubjectsUseCase:
    retrieval: RagRetrievalService
    preference_provider: Any
    business: BusinessGateway
    #: mode → (已绑定凭据的 api → 检索函数)。键就是三个检索模式，不含 ``lexical``。
    business_search_builders: Mapping[RetrievalMode, Callable[[BusinessApi], AuthorityLookup]]
    #: 词法检索构造器；与 mode 无关，单独成字段（`RagLookups.lexical`）。
    lexical_builder: Callable[[BusinessApi], AuthorityLookup]

    def execute(self, query: RetrievalQuery, *, mode: RetrievalMode, user) -> dict:
        query = plan_retrieval_query(query)
        preference, missing = (None, False)
        if mode == "recommend":
            preference, missing = self.preference_provider.load(user.user_id, user.token)
        if mode == "recommend" and preference is not None:
            query = query.model_copy(update={"exclude_subject_ids": list(preference.exclude_subject_ids)})
        result = self.retrieval.retrieve(
            query,
            lookups=self._lookups(mode, user.token),
            preference=preference,
            personalization_missing=missing,
        )
        return {
            "available": result.available,
            "reason": result.reason,
            "personalizationNotice": result.personalization_notice,
            "items": [self._compact(item) for item in result.items],
        }

    def _lookups(self, mode: RetrievalMode, token: str | None) -> RagLookups:
        """在请求边界绑定一次凭据，检索层不再接触 token。"""
        api = self.business.for_user(token)
        return RagLookups(
            authority=api.batch_subjects,
            business_search=self.business_search_builders[mode](api),
            evidence=api.batch_evidence,
            resolve=api.resolve_evidence,
            lexical=self.lexical_builder(api),
        )

    @staticmethod
    def _compact(candidate: RetrievalCandidate) -> dict:
        details = candidate.details if isinstance(candidate.details, Mapping) else {}
        evidence = candidate.evidence if isinstance(candidate.evidence, Mapping) else {}
        title = str(details.get("nameCn") or details.get("name") or candidate.title)
        air_date = evidence.get("airDate") or details.get("airDate")
        air_status = infer_air_status(
            air_date,
            evidence.get("airStatus") or details.get("airStatus"),
        )
        source_time = evidence.get("sourceFetchedAt") or evidence.get("sourceTime")
        source_fetched_at = _parse_datetime(source_time)
        source_refs = _source_refs(candidate, evidence)
        return {
            "subjectId": candidate.subject_id,
            "title": title,
            "nameCn": evidence.get("nameCn") or details.get("nameCn"),
            "name": evidence.get("name") or details.get("name"),
            "aliases": evidence.get("aliases", []),
            "summaryExcerpt": evidence.get("summaryExcerpt", ""),
            "summarySource": evidence.get("summarySource", ""),
            "matchedTags": evidence.get("metaTags", []),
            "matchedCredits": evidence.get("credits", []),
            "matchedCharacters": evidence.get("characters", []),
            "matchedRelations": evidence.get("relations", []),
            "score": evidence.get("score") or details.get("score"),
            "ratingTotal": evidence.get("ratingTotal") if evidence.get("ratingTotal") is not None else details.get("ratingTotal"),
            "collectionTotal": evidence.get("collectionTotal") if evidence.get("collectionTotal") is not None else details.get("collectionTotal"),
            "airDate": air_date,
            "airStatus": air_status,
            "sourceFetchedAt": source_fetched_at.isoformat() if source_fetched_at else None,
            "retrievalScore": candidate.retrieval_score,
            "retrievalReason": candidate.retrieval_reason,
            "sourceRefs": source_refs,
        }


def _parse_datetime(value: Any) -> datetime | None:
    if value is None:
        return None
    try:
        return datetime.fromisoformat(str(value))
    except (TypeError, ValueError):
        return None


def _source_refs(candidate: RetrievalCandidate, evidence: Mapping[str, Any]) -> list[str]:
    """只输出 Business 提供的上游来源引用；无证据时保留旧兼容链接。"""
    source_url = evidence.get("sourceUrl") or evidence.get("sourceURL")
    if isinstance(source_url, str) and source_url.strip():
        return [source_url.strip()]
    source_id = evidence.get("sourceId") or evidence.get("bangumiId")
    try:
        if source_id is not None and int(source_id) > 0:
            return [f"https://bgm.tv/subject/{int(source_id)}"]
    except (TypeError, ValueError):
        pass
    if not evidence:
        return [f"https://bgm.tv/subject/{candidate.subject_id}"]
    return []
