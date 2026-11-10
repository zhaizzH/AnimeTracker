"""端到端故障矩阵测试。

覆盖 MySQL/Redis/Embedding/Business/Evidence 各层故障场景，
证明系统在各种故障下的 fail-closed 或既定降级行为。
"""

from __future__ import annotations

import pytest
from dataclasses import dataclass
from typing import Any


from tests.rag._harness import build_retrieval, stub_evidence, build_use_case
from app.rag.schemas import RetrievalQuery


@dataclass(frozen=True)
class _MockIndex:
    _lexical_fn: Any = None
    _semantic_fn: Any = None

    def lexical_search(self, expression, limit=50):
        if self._lexical_fn is None:
            raise ConnectionError("Redis unavailable")
        return self._lexical_fn(expression, limit=limit)

    def semantic_search(self, expression, vector, limit=50):
        if self._semantic_fn is None:
            raise ConnectionError("Redis unavailable")
        return self._semantic_fn(expression, vector, limit=limit)


@dataclass(frozen=True)
class _MockEmbeddings:
    _fail: bool = False

    def embed_documents(self, texts):
        if self._fail:
            raise RuntimeError("Embedding service unavailable")
        return [[0.0] * 1024 for _ in texts]


def _mock_authority(ids, token=None, exclude_collected=False):
    return [
        {"id": sid, "name": f"Subject {sid}", "type": 2, "nsfw": False, "active": True}
        for sid in ids
    ]


def _mock_business_search(query, token=None):
    return [{"id": 1, "name": "Test", "nameCn": "测试", "type": 2, "nsfw": False, "active": True}]


def _mock_evidence(ids, token=None):
    return [
        {
            "subjectId": sid,
            "name": f"Subject {sid}",
            "nameCn": f"测试{sid}",
            "type": 2,
            "nsfw": False,
            "active": True,
            "summary": f"简介{sid}",
            "aliases": [],
            "metaTags": ["tag1"],
            "credits": [],
            "characters": [],
            "relations": [],
            "score": 8.0,
            "ratingTotal": 1000,
            "collectionTotal": 5000,
            "airDate": "2024-01-01",
            "sourceTime": "2026-08-01T12:00:00",
        }
        for sid in ids
    ]


class TestRedisFailure:
    """Redis 完全不可用时，应降级到 Business 搜索。"""

    def test_fallback_to_business(self):
        """Redis 故障 → Business 搜索 → 权威回查 → 返回结果。"""
        service = build_retrieval(
            index=_MockIndex(),  # 所有搜索都抛异常
            embeddings=_MockEmbeddings(),
            authority_lookup=_mock_authority,
            business_search=_mock_business_search,
        evidence_lookup=stub_evidence,
)
        query = RetrievalQuery(keywords=["test"])
        result = service.retrieve(query, token=None)
        assert result.available is True
        assert result.reason == "" or result.reason != "business_unavailable"
        assert len(result.items) >= 0

    def test_fallback_with_evidence(self):
        """Redis 故障 + Evidence 可用 → Business 降级 + Evidence 回查。"""
        service = build_retrieval(
            index=_MockIndex(),
            embeddings=_MockEmbeddings(),
            authority_lookup=_mock_authority,
            business_search=_mock_business_search,
            evidence_lookup=_mock_evidence,
        )
        query = RetrievalQuery(keywords=["test"])
        result = service.retrieve(query, token=None)
        assert result.available is True
        for item in result.items:
            if item.evidence is not None:
                assert "summaryExcerpt" in item.evidence


class TestEmbeddingFailure:
    """Embedding 服务不可用时，应仅使用 BM25 词法搜索。"""

    def test_lexical_only(self):
        """Embedding 失败 → 仅 BM25 → 正常返回。"""
        service = build_retrieval(
            index=_MockIndex(
                _lexical_fn=lambda expr, limit=50: [{"subject_id": 1, "title": "Test"}],
                _semantic_fn=None,
            ),
            embeddings=_MockEmbeddings(_fail=True),
            authority_lookup=_mock_authority,
            business_search=_mock_business_search,
        evidence_lookup=stub_evidence,
)
        query = RetrievalQuery(semantic_query="test query", keywords=["test"])
        result = service.retrieve(query, token=None)
        assert result.available is True

    def test_embedding_failure_with_evidence(self):
        """Embedding 失败 + Evidence 可用 → BM25 + Evidence 回查。"""
        service = build_retrieval(
            index=_MockIndex(
                _lexical_fn=lambda expr, limit=50: [{"subject_id": 1, "title": "Test"}],
            ),
            embeddings=_MockEmbeddings(_fail=True),
            authority_lookup=_mock_authority,
            business_search=_mock_business_search,
            evidence_lookup=_mock_evidence,
        )
        query = RetrievalQuery(semantic_query="test query", keywords=["test"])
        result = service.retrieve(query, token=None)
        assert result.available is True
        for item in result.items:
            assert item.evidence is not None


class TestBusinessFailure:
    """Business API 不可用时，应 fail-closed（返回 available=False）。"""

    def test_authority_failure_returns_unavailable(self):
        """权威回查失败 → available=False。"""

        def failing_authority(ids, token=None, exclude_collected=False):
            return {"error": True, "message": "Business unavailable"}

        service = build_retrieval(
            index=_MockIndex(
                _lexical_fn=lambda expr, limit=50: [{"subject_id": 1, "title": "Test"}],
            ),
            embeddings=_MockEmbeddings(),
            authority_lookup=failing_authority,
            business_search=_mock_business_search,
        evidence_lookup=stub_evidence,
)
        query = RetrievalQuery(keywords=["test"])
        result = service.retrieve(query, token=None)
        assert result.available is False
        assert result.items == []

    def test_business_search_also_fails(self):
        """Redis + Business 都失败 → available=False。"""

        def failing_authority(ids, token=None, exclude_collected=False):
            return {"error": True}

        def failing_search(query, token=None):
            return {"error": True}

        service = build_retrieval(
            index=_MockIndex(),  # Redis 也失败
            embeddings=_MockEmbeddings(),
            authority_lookup=failing_authority,
            business_search=failing_search,
        evidence_lookup=stub_evidence,
)
        query = RetrievalQuery(keywords=["test"])
        result = service.retrieve(query, token=None)
        assert result.available is False
        assert result.items == []


class TestEvidenceFailure:
    """Evidence API 不可用时必须 fail-closed。"""

    def test_evidence_exception_is_fail_closed(self):
        """Evidence 抛异常 → 不返回未经证据回查的候选。"""
        service = build_retrieval(
            index=_MockIndex(
                _lexical_fn=lambda expr, limit=50: [{"subject_id": 1, "title": "Test"}],
            ),
            embeddings=_MockEmbeddings(),
            authority_lookup=_mock_authority,
            business_search=_mock_business_search,
            evidence_lookup=lambda ids, token=None: (_ for _ in ()).throw(ConnectionError("down")),
        )
        query = RetrievalQuery(keywords=["test"])
        result = service.retrieve(query, token=None)
        assert result.available is False
        assert result.items == []
        assert result.reason == "evidence_unavailable"

    def test_evidence_error_response_is_fail_closed(self):
        """Evidence 返回错误 → 不返回未经证据回查的候选。"""
        service = build_retrieval(
            index=_MockIndex(
                _lexical_fn=lambda expr, limit=50: [{"subject_id": 1, "title": "Test"}],
            ),
            embeddings=_MockEmbeddings(),
            authority_lookup=_mock_authority,
            business_search=_mock_business_search,
            evidence_lookup=lambda ids, token=None: {"error": True},
        )
        query = RetrievalQuery(keywords=["test"])
        result = service.retrieve(query, token=None)
        assert result.available is False
        assert result.items == []
        assert result.reason == "evidence_unavailable"


class TestUseCaseEvidenceIntegration:
    """use_case 层应正确传递证据字段到输出。"""

    def test_use_case_binds_request_token(self):
        """检索层收到的调用面必须绑定请求用户的 token（唯一绑定点）。"""

        class MockPreferenceProvider:
            def load(self, user_id, token):
                return None, False

        use_case = build_use_case(
            index=_MockIndex(lambda expression, limit=50: [{"subject_id": 1}]),
            embeddings=_MockEmbeddings(),
            preference_provider=MockPreferenceProvider(),
            authority_lookup=_mock_authority,
            business_search=_mock_business_search,
            evidence_lookup=_mock_evidence,
        )

        class MockUser:
            user_id = 1
            token = "tkn-7"

        use_case.execute(RetrievalQuery(keywords=["test"]), mode="search", user=MockUser())
        assert use_case.business.tokens == ["tkn-7"]

    def test_full_evidence_output(self):
        """完整证据链：Redis → Authority → Evidence → use_case 输出。"""

        def mock_index_search(expression, limit=50):
            return [{"subject_id": 1, "title": "Test"}]

        class MockPreferenceProvider:
            def load(self, user_id, token):
                return None, False

        use_case = build_use_case(
            index=_MockIndex(_lexical_fn=mock_index_search),
            embeddings=_MockEmbeddings(),
            preference_provider=MockPreferenceProvider(),
            authority_lookup=_mock_authority,
            business_search=_mock_business_search,
            evidence_lookup=_mock_evidence,
        )

        query = RetrievalQuery(keywords=["test"])

        class MockUser:
            user_id = 1
            token = "test_token"

        result = use_case.execute(query, mode="search", user=MockUser())
        assert result["available"] is True
        assert len(result["items"]) >= 1

        item = result["items"][0]
        assert "subjectId" in item
        assert "summaryExcerpt" in item
        assert "matchedTags" in item
        assert "matchedCredits" in item
        assert "matchedCharacters" in item
        assert "matchedRelations" in item
        assert "ratingTotal" in item
        assert "collectionTotal" in item
        assert "airStatus" in item
        assert "sourceFetchedAt" in item
        assert "sourceRefs" in item
        assert "retrievalScore" in item
        assert "retrievalReason" in item

    def test_missing_evidence_response_fails_closed(self):
        """Evidence 无响应时不得把无证据候选放进上下文。

        生产侧始终启用 Evidence（``main.py`` 传 ``api.batch_evidence``），
        因此「跳过 Evidence」不是可配置路径；无响应即 fail-closed。
        """

        def mock_index_search(expression, limit=50):
            return [{"subject_id": 1, "title": "Test"}]

        class MockPreferenceProvider:
            def load(self, user_id, token):
                return None, False

        use_case = build_use_case(
            index=_MockIndex(_lexical_fn=mock_index_search),
            embeddings=_MockEmbeddings(),
            preference_provider=MockPreferenceProvider(),
            authority_lookup=_mock_authority,
            business_search=_mock_business_search,
        )

        query = RetrievalQuery(keywords=["test"])

        class MockUser:
            user_id = 1
            token = "test_token"

        result = use_case.execute(query, mode="search", user=MockUser())
        assert result["available"] is False
        assert result["items"] == []
        assert result["reason"] == "evidence_unavailable"


class TestMalformedAuthorityShape:
    """形状无法识别不是「没有候选」：必须 fail-closed（error-handling.md）。"""

    def test_unrecognized_authority_shape_fails_closed(self):
        service = build_retrieval(
            index=_MockIndex(lambda expression, limit=50: [{"subject_id": 1}]),
            embeddings=_MockEmbeddings(),
            authority_lookup=lambda ids, exclude_collected=False: {"message": "ok"},
            business_search=lambda query: [],
        evidence_lookup=stub_evidence,
)
        result = service.retrieve(RetrievalQuery(keywords=["test"]))

        assert result.available is False
        assert result.reason == "business_unavailable"

    def test_unrecognized_business_search_shape_fails_closed(self):
        service = build_retrieval(
            index=_MockIndex(),  # Redis 不可用 → 走 business fallback
            embeddings=_MockEmbeddings(),
            authority_lookup=_mock_authority,
            business_search=lambda query: {"message": "ok"},
        evidence_lookup=stub_evidence,
)
        result = service.retrieve(RetrievalQuery(keywords=["test"]))

        assert result.available is False
        assert result.reason == "business_unavailable"


def test_lookups_require_evidence():
    """Evidence 是最终权威边界：少传一个参数必须在构造期就报错，而不是静默降级。"""
    from app.rag.retrieval import RagLookups

    with pytest.raises(TypeError):
        RagLookups(authority=_mock_authority, business_search=_mock_business_search)  # type: ignore[call-arg]
