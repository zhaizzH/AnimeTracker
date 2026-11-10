"""RAG 检索的测试夹具：把「服务 + 已绑定 lookups」绑成一个对象。

生产侧的 token 绑定发生在请求边界（``BusinessGateway.for_user``），检索层拿到的是
不带 token 的调用面。测试沿用旧的构造参数名，``retrieve(...)`` 仍接受并忽略
``token=``，因此既有断言不需要改写。
"""

from __future__ import annotations

from typing import Any

from app.adapters.business_http import HttpBusinessGateway
from app.rag.retrieval import RagLookups, RagRetrievalService
from app.rag.use_case import RetrieveSubjectsUseCase


def stub_evidence(ids):
    """最小合法 Evidence 响应：只满足安全边界，不携带任何富字段。"""
    return [
        {"subjectId": subject_id, "type": 2, "nsfw": False, "active": True}
        for subject_id in ids
    ]


class RetrievalHarness:
    def __init__(
        self,
        index: Any,
        embeddings: Any,
        *,
        authority_lookup: Any,
        business_search: Any,
        evidence_lookup: Any,
        resolve_evidence_lookup: Any = None,
        lexical_search: Any = None,
    ) -> None:
        self.service = RagRetrievalService(index, embeddings)
        self.lookups = RagLookups(
            authority=authority_lookup,
            business_search=business_search,
            evidence=evidence_lookup,
            resolve=resolve_evidence_lookup,
            lexical=lexical_search,
        )

    def retrieve(self, query, *, token: str | None = None, **kwargs):
        return self.service.retrieve(query, lookups=self.lookups, **kwargs)


def build_retrieval(
    index: Any,
    embeddings: Any,
    *,
    authority_lookup: Any,
    business_search: Any,
    evidence_lookup: Any,
    resolve_evidence_lookup: Any = None,
    lexical_search: Any = None,
) -> RetrievalHarness:
    return RetrievalHarness(
        index,
        embeddings,
        authority_lookup=authority_lookup,
        business_search=business_search,
        evidence_lookup=evidence_lookup,
        resolve_evidence_lookup=resolve_evidence_lookup,
        lexical_search=lexical_search,
    )


class _StubGateway(HttpBusinessGateway):
    """只拦领域方法的网关替身：``for_user`` 用真实实现，绑定逻辑仍在被测范围内。"""

    def __init__(self, *, authority_lookup, business_search, evidence_lookup=None) -> None:
        super().__init__("http://test")
        self._authority = authority_lookup
        self._business_search = business_search
        self._evidence = evidence_lookup
        self.tokens: list[str | None] = []

    def for_user(self, token):
        self.tokens.append(token)
        return super().for_user(token)

    def batch_subjects(self, ids, *, token=None, exclude_collected=False):
        return self._authority(list(ids), exclude_collected=exclude_collected)

    def batch_evidence(self, ids, *, token=None):
        return self._evidence(list(ids)) if self._evidence is not None else None


def build_use_case(
    *,
    index: Any,
    embeddings: Any,
    preference_provider: Any,
    authority_lookup: Any,
    business_search: Any,
    evidence_lookup: Any = None,
) -> RetrieveSubjectsUseCase:
    """``RetrieveSubjectsUseCase`` 的夹具：网关替身 + 每个 mode 的检索函数。"""
    gateway = _StubGateway(
        authority_lookup=authority_lookup,
        business_search=business_search,
        evidence_lookup=evidence_lookup,
    )
    search = lambda api: (lambda query: business_search(query))  # noqa: E731
    return RetrieveSubjectsUseCase(
        retrieval=RagRetrievalService(index, embeddings),
        preference_provider=preference_provider,
        business=gateway,
        business_search_builders={
            "search": search,
            "discover": search,
            "recommend": search,
        },
        lexical_builder=lambda api: (lambda query: {"items": []}),
    )
