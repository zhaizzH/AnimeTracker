from datetime import datetime, timezone

import pytest

from jobs.importer.quality import build_quality_report
from tests.jobs._sql_stub import StubResult, StubSession


SUBJECT_ROWS = [
    {"id": 1, "type": 2, "nsfw": 0, "image": None, "image_source_url": None,
     "image_storage_status": None, "eps": None, "source_fetched_at": None, "import_status": 1},
    {"id": 2, "type": 2, "nsfw": 0, "image": None, "image_source_url": None,
     "image_storage_status": None, "eps": None, "source_fetched_at": None, "import_status": 1},
]


def _Db():
    """质量报告用到的读路径按片段路由；未知 SQL 由 StubSession 直接报错。"""
    return StubSession(
        default=StubResult(rowcount=1),
        responses={
            "SELECT SHA2": StubResult(scalar="database-fingerprint"),
            "SELECT id, bangumi_id": StubResult(rows=SUBJECT_ROWS),
            "SELECT subject_id, COUNT(*) AS episode_count": StubResult(rows=[]),
            "FROM subject_relation WHERE": StubResult(rows=[]),
            "FROM episode WHERE airdate": StubResult(rows=[]),
            "FROM subject_tag": StubResult(rows=[]),
            "FROM job": StubResult(rows=[{"entity_id": 1, "content_hash": "hash-1"},
                                         {"entity_id": 2, "content_hash": "hash-2"}]),
        },
    )


class _Minio:
    def list_objects(self):
        return []


class _SampleOnlyIndex:
    def content_hashes(self, _index_version):
        # 模拟 Redis VRANGE 的有界采样：两个向量之一即可作为哈希证据，
        # 但不得用于界定目录覆盖率。
        return {1: "hash-1"}

    def cardinality(self, _index_version):
        return 2


class _NoCardinalityIndex:
    def content_hashes(self, _index_version):
        return {1: "hash-1"}


def _build(redis_index):
    return build_quality_report(
        _Db(),
        _Minio(),
        datetime(2026, 9, 6, tzinfo=timezone.utc),
        index_version="v1",
        redis_index=redis_index,
    )


def test_quality_coverage_uses_vector_cardinality_not_bounded_hash_sample():
    report = _build(_SampleOnlyIndex())

    assert report.coverage == pytest.approx(1.0)
    assert report.catalog_count == 2
    assert report.vector_cardinality == 2
    assert report.content_hash_samples == (
        {"subjectId": 1, "expected": "hash-1", "observed": "hash-1"},
    )
    assert report.as_dict()["coverageCatalogCount"] == 2
    assert report.as_dict()["vectorCardinality"] == 2


def test_quality_fails_closed_when_vector_cardinality_is_unavailable():
    with pytest.raises(RuntimeError, match="cardinality"):
        _build(_NoCardinalityIndex())
