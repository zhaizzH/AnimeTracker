
from __future__ import annotations

from app.rag.profile import build_subject_profile
from app.rag.profile_source import SubjectProfileQuery, split_values
from tests.jobs._sql_stub import StubResult, StubSession

ROW = {
    "subject_id": 42,
    "title": "测试番",
    "summary": "简介",
    "aliases": "别名甲\n别名乙",
    "meta_tags": "官方标签",
    "credits": "导演：某人\n脚本：另一个人",
    "relations": "续作：测试番 2",
    "year": 2022,
    "quarter": 2,
    "score": 8.6,
    "rating_total": 100,
    "collection_total": 200,
    "air_status": "finished",
    "type": 2,
    "nsfw": 0,
}

def _Session(row=ROW, trusted=("可信标签",)):
    return StubSession(
        default=StubResult(rows=[row] if row is not None else []),
        responses={
            "subject_tag current_tag": StubResult(scalars=list(trusted)),
        },
    )

MIN_COUNT = 100

def _query(session: _Session) -> SubjectProfileQuery:
    return SubjectProfileQuery(session, trusted_tag_min_count=MIN_COUNT)

class TestProfileProjectionIsGateIndependent:
    def test_gate_does_not_change_content_hash(self):
        importer_row = _query(_Session()).read(42)
        indexer_row = _query(_Session()).read(42, indexable_only=True)

        model, dimensions = "text-embedding-v4", 1024
        importer_hash = build_subject_profile(importer_row.source, model, dimensions).content_hash
        indexer_hash = build_subject_profile(indexer_row.source, model, dimensions).content_hash

        assert importer_hash == indexer_hash

    def test_gate_only_appends_predicate(self):
        session = _Session()
        query = _query(session)
        query.read(42)
        query.read(42, indexable_only=True)

        base_sql = session.calls[0][0]
        gated_sql = session.calls[2][0]

        assert gated_sql != base_sql
        assert gated_sql.startswith(base_sql), "门控版本必须以基础 SQL 开头，不得另写一份投影"
        assert gated_sql[len(base_sql):] == " AND s.type=2 AND s.nsfw=0"

class TestProjectionShape:
    def test_source_maps_every_profile_field(self):
        row = _query(_Session()).read(42)

        assert row.subject_id == 42
        assert row.source.title == "测试番"
        assert row.source.summary == "简介"
        assert row.source.aliases == ("别名甲", "别名乙")
        assert row.source.meta_tags == ("官方标签",)
        assert row.source.credits == ("导演：某人", "脚本：另一个人")
        assert row.source.relations == ("续作：测试番 2",)
        assert row.source.trusted_tags == ("可信标签",)

    def test_meta_carries_index_only_columns(self):
        row = _query(_Session()).read(42)

        assert row.meta.year == 2022
        assert row.meta.quarter == 2
        assert row.meta.score == 8.6
        assert row.meta.rating_total == 100
        assert row.meta.collection_total == 200
        assert row.meta.air_status == "finished"
        assert row.meta.type == 2
        assert row.meta.nsfw is False

    def test_missing_subject_returns_none(self):
        assert _query(_Session(row=None)).read(42) is None
        assert _query(_Session(row=None)).read(42, indexable_only=True) is None

class TestSplitValues:
    def test_splits_on_newline_and_drops_empty(self):
        assert split_values("甲\n\n乙\n") == ("甲", "乙")

    def test_null_becomes_empty_tuple(self):
        assert split_values(None) == ()
        assert split_values("") == ()
