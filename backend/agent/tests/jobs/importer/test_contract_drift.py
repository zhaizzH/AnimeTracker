
from __future__ import annotations

from datetime import datetime, timezone

from jobs.importer.normalize import normalize_subject
from jobs.importer.repository import ImportRepository
from jobs.importer.storage import CoverResult
from tests.jobs._sql_stub import StubResult, StubSession

def _Session(existing_id=None, profile_row=None, trusted_tags=None):
    return StubSession(
        default=StubResult(rowcount=1, lastrowid=42),
        responses={
            "SELECT id FROM subject": StubResult(scalar=existing_id),
            "subject_tag current_tag": StubResult(scalars=list(trusted_tags or [])),
            "GROUP_CONCAT": StubResult(rows=[profile_row or {}]),
        },
    )

def _raw_subject_with_eps():
    return {
        "id": 123,
        "type": 2,
        "nsfw": False,
        "name": "Test Anime",
        "name_cn": "测试动画",
        "eps": 24,
        "volumes": 8,
        "rating": {"score": 8.0, "rank": 100, "total": 1000, "count": {}},
        "collection": {"wish": 10, "collect": 20, "doing": 30, "on_hold": 5, "dropped": 2},
    }

def _cover():
    return CoverResult("cover.jpg", "source.jpg", None, "STORED", datetime.now(timezone.utc))

class TestEpsVolumesDrift:

    def test_normalize_should_extract_eps(self):
        raw = _raw_subject_with_eps()
        subject = normalize_subject(raw, [])
        assert subject is not None
        assert hasattr(subject, "eps"), "NormalizedSubject 缺少 eps 字段"
        assert subject.eps == 24

    def test_normalize_should_extract_volumes(self):
        raw = _raw_subject_with_eps()
        subject = normalize_subject(raw, [])
        assert subject is not None
        assert hasattr(subject, "volumes"), "NormalizedSubject 缺少 volumes 字段"
        assert subject.volumes == 8

    def test_repository_should_write_eps(self):
        session = _Session(existing_id=7)
        repo = ImportRepository(session)
        subject = normalize_subject(_raw_subject_with_eps(), [])
        repo._upsert_subject(subject, _cover())
        sql, values = session.calls[-1]
        assert "eps" in sql, "UPDATE subject SQL 缺少 eps 字段"
        assert values.get("eps") == 24

class TestCreditTypeDrift:

    def test_credit_type_should_be_person_or_organization(self):
        session = _Session(existing_id=7)
        repo = ImportRepository(session)
        persons = [
            {"relation": "导演", "person": {"id": 1, "name": "Test Director", "type": 1}},
        ]
        subject = normalize_subject(_raw_subject_with_eps(), persons)
        repo._upsert_subject_person_credits(42, subject, {})
        insert_calls = [(sql, vals) for sql, vals in session.calls if "INSERT INTO subject_person_credit" in sql]
        assert insert_calls, "应当有 INSERT INTO subject_person_credit 调用"
        sql, values = insert_calls[0]
        assert "'MAIN'" not in sql, "credit_type 不应当固定为 MAIN"
        assert "credit_type" in sql
        assert values.get("credit_type") in ("PERSON", "ORGANIZATION"), \
            "credit_type 应当为 PERSON 或 ORGANIZATION"
        assert values.get("person_id") is None, "未解析行 person_id 应为 NULL"
        assert values.get("name"), "未解析行应存占位名"

    def test_resolved_organization_credit_keeps_organization_type(self):
        session = _Session(existing_id=7)
        repo = ImportRepository(session)
        persons = [
            {"relation": "制作", "person": {"id": 5, "name": "Company X", "type": 2}},
        ]
        subject = normalize_subject(_raw_subject_with_eps(), persons)
        repo._upsert_subject_person_credits(42, subject, {5: 55})

        insert_calls = [(sql, vals) for sql, vals in session.calls if "INSERT INTO subject_person_credit" in sql]
        assert insert_calls, "应当有 INSERT INTO subject_person_credit 调用"
        _, values = insert_calls[0]
        assert values.get("person_id") == 55, "已解析行应写 person FK"
        assert values.get("name") is None, "已解析行 name 应为 NULL"
        assert values.get("credit_type") == "ORGANIZATION", \
            "已解析的 ORGANIZATION credit 不得被写成 PERSON"

class TestAiringStatusDrift:

    def test_indexer_should_produce_airing_status(self):
        from jobs.indexer.repository import IndexJobRepository, IndexJob

        session = _Session()
        repo = IndexJobRepository(session)
        job = IndexJob(id=1, subject_id=42, index_version="v1", content_hash="abc", attempts=1, status="RUNNING")
        try:
            repo.load_subject(job)
        except Exception:
            pass
        load_sql = session.calls[0][0] if session.calls else ""
        assert "airing" in load_sql.lower(), "indexer load_subject SQL 应当包含 'airing' 状态判定"
        assert "episode" in load_sql.lower(), "airing 判定应当基于 episode 表"

class TestStaleReplaceSetDrift:

    def test_aliases_should_deactivate_removed(self):
        session = _Session(existing_id=7)
        repo = ImportRepository(session)
        raw = _raw_subject_with_eps()
        raw["infobox"] = []
        subject = normalize_subject(raw, [])
        repo._upsert_aliases(42, subject)
        alias_calls = [c for c in session.calls if "subject_alias" in c[0]]
        has_deactivate = any("source_active" in c[0] or "deactivate" in c[0].lower() for c in alias_calls)
        assert has_deactivate, "别名 upsert 应当包含失效逻辑"

    def test_meta_tags_should_deactivate_removed(self):
        session = _Session(existing_id=7)
        repo = ImportRepository(session)
        raw = _raw_subject_with_eps()
        raw["meta_tags"] = []
        subject = normalize_subject(raw, [])
        repo._upsert_meta_tags(42, subject)
        tag_calls = [c for c in session.calls if "subject_meta_tag" in c[0]]
        has_deactivate = any("source_active" in c[0] or "deactivate" in c[0].lower() for c in tag_calls)
        assert has_deactivate, "meta tag upsert 应当包含失效逻辑"

    def test_credits_should_deactivate_removed(self):
        session = _Session(existing_id=7)
        repo = ImportRepository(session)
        subject = normalize_subject(_raw_subject_with_eps(), [])
        repo._upsert_subject_person_credits(42, subject, {})
        credit_calls = [c for c in session.calls if "subject_person_credit" in c[0]]
        has_deactivate = any("source_active" in c[0] or "deactivate" in c[0].lower() for c in credit_calls)
        assert has_deactivate, "主创 upsert 应当包含失效逻辑"

class TestProfileHashConsistency:

    def test_profile_hash_should_be_deterministic(self):
        from app.rag.profile import build_subject_profile
        from app.rag.schemas import SubjectProfileSource

        source = SubjectProfileSource(
            title="Test",
            aliases=("别名1", "别名2"),
            summary="测试简介",
            meta_tags=("标签1",),
            trusted_tags=("可信标签",),
            credits=("导演：Test",),
            relations=("续作：Test 2",),
        )
        profile1 = build_subject_profile(source, "text-embedding-v4", 1024)
        profile2 = build_subject_profile(source, "text-embedding-v4", 1024)
        assert profile1.content_hash == profile2.content_hash, \
            "相同输入应当产生相同的 content_hash"

    def test_profile_projection_lives_in_one_module(self):
        import pathlib

        from app.rag.profile_source import SubjectProfileQuery

        root = pathlib.Path(__file__).resolve().parents[3]
        for module in ("jobs/importer/repository.py", "jobs/indexer/repository.py"):
            source = (root / module).read_text(encoding="utf-8")
            assert "GROUP_CONCAT" not in source, f"{module} 不应再自带 profile 投影 SQL"
            assert "SubjectProfileQuery" in source, f"{module} 应复用 app.rag.profile_source"

        assert SubjectProfileQuery.__module__ == "app.rag.profile_source"
