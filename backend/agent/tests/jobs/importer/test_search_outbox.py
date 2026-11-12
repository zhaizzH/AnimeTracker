"""Importer -> SEARCH_INDEX outbox 契约测试。"""

from __future__ import annotations

from app.entities.enums import EntityKind
from app.rag.multi_profile import (
    CharacterProfileSource,
    PersonProfileSource,
    build_character_profile,
    build_person_profile,
)
from app.rag.schemas import SubjectProfileSource
from jobs.importer.normalize import CharacterSummary, PersonSummary, normalize_subject
from jobs.importer.repository import ImportBundle, ImportRepository
from jobs.importer.storage import CoverResult
from tests.jobs._sql_stub import StubResult, StubSession


class _StubProfileQuery:
    """替代 SubjectProfileQuery：本用例只关心 outbox 入队，不关心 SQL。"""

    def __init__(self, source):
        self._source = source

    def read(self, subject_id, *, indexable_only=False):
        from app.rag.profile_source import SubjectIndexMeta, SubjectProfileRow

        return SubjectProfileRow(
            subject_id=int(subject_id),
            source=self._source,
            meta=SubjectIndexMeta(
                year=None, quarter=None, score=None, rating_total=None,
                collection_total=None, air_status="unknown", type=2, nsfw=False,
            ),
        )


EPISODE_ROW = {
    "id": 1001,
    "bangumi_ep_id": 10001,
    "subject_id": 101,
    "sort": 1,
    "name": "Episode 1",
    "name_cn": "第一话",
    "description": "episode summary",
    "airdate": "2024-01-01",
    "subject_title": "Test Anime",
}


def _Session(existing: dict | None = None):
    """已存在行由 `existing` 给出；其余语句按写语句处理（rowcount=1）。"""
    return StubSession(
        default=StubResult(rowcount=1),
        responses={
            "SELECT id, content_hash, status FROM job": StubResult(
                rows=[existing] if existing is not None else []
            ),
        },
    )


def _BundleSession(existing: dict | None = None):
    return _Session(existing).add_response(
        "FROM episode e JOIN subject s", StubResult(rows=[EPISODE_ROW])
    )


def _profile():
    return build_person_profile(
        PersonProfileSource(name="导演", summary="简介"),
        "text-embedding-v4",
        1024,
    )


def test_search_outbox_insert_is_idempotent_and_keeps_profile_metadata():
    session = _Session()
    repo = ImportRepository(session)
    profile = _profile()

    assert repo._upsert_search_index_job(EntityKind.PERSON, 7, "v1", profile) == "PENDING"

    sql, values = next(call for call in session.calls if "INSERT INTO job" in call[0])
    assert "payload_json" in sql
    assert values["kind"] == "PERSON"
    assert values["entity_id"] == 7
    assert values["content_hash"] == profile.content_hash
    assert profile.schema_version in values["payload"]


def test_search_outbox_completed_same_hash_does_not_reset_task():
    profile = _profile()
    session = _Session({"id": 11, "content_hash": profile.content_hash, "status": "COMPLETED"})
    repo = ImportRepository(session)

    assert repo._upsert_search_index_job(EntityKind.PERSON, 7, "v1", profile) == "UNCHANGED"
    assert not any("INSERT INTO job" in sql for sql, _ in session.calls)
    assert not any("UPDATE job" in sql for sql, _ in session.calls)


def test_search_outbox_failed_same_hash_is_requeued():
    profile = _profile()
    session = _Session({"id": 11, "content_hash": profile.content_hash, "status": "FAILED"})
    repo = ImportRepository(session)

    assert repo._upsert_search_index_job(EntityKind.PERSON, 7, "v1", profile) == "PENDING"
    update = next(values for sql, values in session.calls if "UPDATE job" in sql)
    assert update["content_hash"] == profile.content_hash
    assert profile.schema_version in update["payload"]


def test_incomplete_entity_responses_publish_no_person_or_character_tasks():
    session = _Session()
    repo = ImportRepository(session)
    jobs: list[tuple[EntityKind, int]] = []
    repo._person_profile = lambda local_id, source: _profile()  # type: ignore[method-assign]
    repo._character_profile = lambda local_id, source: build_character_profile(  # type: ignore[method-assign]
        CharacterProfileSource(name=source.name), "text-embedding-v4", 1024
    )
    repo._upsert_search_index_job = lambda kind, entity_id, version, profile: jobs.append(  # type: ignore[method-assign]
        (kind, entity_id)
    )

    repo._enqueue_entity_search_jobs(
        1,
        "v1",
        persons=(PersonSummary(10, "P", "PERSON"),),
        characters=(CharacterSummary(20, "C", "CHARACTER"),),
        actor_summaries=(),
        person_ids={10: 100},
        character_ids={20: 200},
        persons_complete=False,
        characters_complete=False,
    )

    assert jobs == []
    assert session.calls == []


def test_write_bundle_publishes_legacy_and_generic_outboxes_for_complete_entities(monkeypatch):
    subject = normalize_subject(
        {
            "id": 1,
            "type": 2,
            "nsfw": False,
            "name": "Test Anime",
            "summary": "summary",
            "tags": [],
            "meta_tags": [],
            "infobox": [],
        },
        [{"id": 10, "name": "Director", "type": 1, "relation": "导演"}],
        [
            {
                "id": 20,
                "name": "Hero",
                "type": 1,
                "relation": "主角",
                "actors": [{"id": 30, "name": "Actor", "type": 1}],
            }
        ],
    )
    assert subject is not None
    session = _BundleSession()
    repo = ImportRepository(session)
    monkeypatch.setattr(repo, "_upsert_subject", lambda subject, cover: 101)
    monkeypatch.setattr(repo, "_upsert_aliases", lambda *args: None)
    monkeypatch.setattr(repo, "_replace_free_tags", lambda *args: None)
    monkeypatch.setattr(repo, "_upsert_meta_tags", lambda *args: None)
    monkeypatch.setattr(repo, "_upsert_persons", lambda people, import_record_id=None: {
        person.bangumi_id: person.bangumi_id + 100 for person in people
    })
    monkeypatch.setattr(repo, "_upsert_subject_person_credits", lambda *args, **kwargs: None)
    monkeypatch.setattr(repo, "_upsert_characters", lambda chars, import_record_id=None: {
        character.bangumi_id: character.bangumi_id + 200 for character in chars
    })
    monkeypatch.setattr(repo, "_upsert_subject_characters", lambda *args: None)
    monkeypatch.setattr(repo, "_upsert_character_actors", lambda *args: None)
    monkeypatch.setattr(repo, "_replace_episodes", lambda *args: None)
    monkeypatch.setattr("jobs.importer.repository.upsert_relations", lambda *args: None)
    monkeypatch.setattr(
        repo,
        "_profile_query",
        _StubProfileQuery(SubjectProfileSource(title="Test Anime")),
    )
    monkeypatch.setattr(repo, "_upsert_index_job", lambda *args: "PENDING")
    person_profile = _profile()
    character_profile = build_character_profile(
        CharacterProfileSource(name="Hero"), "text-embedding-v4", 1024
    )
    monkeypatch.setattr(repo, "_person_profile", lambda local_id, source: person_profile)
    monkeypatch.setattr(repo, "_character_profile", lambda local_id, source: character_profile)
    jobs: list[tuple[EntityKind, int, str]] = []
    monkeypatch.setattr(
        repo,
        "_upsert_search_index_job",
        lambda kind, entity_id, version, profile: jobs.append((kind, entity_id, profile.schema_version)) or "PENDING",
    )

    result = repo.write_bundle(
        ImportBundle(
            subject=subject,
            cover=CoverResult("", "", None, "MISSING", subject.source_fetched_at),
            episodes=({"id": 10001},),
            persons=subject.persons,
            characters=subject.characters,
        ),
        "v1",
    )

    assert result.subject_id == 101
    assert jobs == [
        (EntityKind.SUBJECT, 101, "subject-profile-v1"),
        (EntityKind.PERSON, 110, "person-profile-v1"),
        (EntityKind.PERSON, 130, "person-profile-v1"),
        (EntityKind.CHARACTER, 220, "character-profile-v1"),
        (EntityKind.EPISODE, 1001, "episode-profile-v1"),
    ]


def test_legacy_queue_switch_stops_registering_rag_index(monkeypatch):
    """RAG_LEGACY_QUEUE_ENABLED=false 后导入只登记 SEARCH_INDEX，旧 RAG_INDEX 不再新增。

    退役判据见 backend/agent/README.md「旧索引链路退役计划」。把开关删掉、
    或把条件写反，本用例都会红。
    """
    monkeypatch.setenv("RAG_LEGACY_QUEUE_ENABLED", "false")
    subject = normalize_subject(
        {
            "id": 2,
            "type": 2,
            "nsfw": False,
            "name": "Switch Test",
            "summary": "summary",
            "tags": [],
            "meta_tags": [],
            "infobox": [],
        },
        [],
        [],
    )
    assert subject is not None
    repo = ImportRepository(_BundleSession())
    monkeypatch.setattr(repo, "_upsert_subject", lambda subject, cover: 202)
    monkeypatch.setattr(repo, "_upsert_aliases", lambda *args: None)
    monkeypatch.setattr(repo, "_replace_free_tags", lambda *args: None)
    monkeypatch.setattr(repo, "_upsert_meta_tags", lambda *args: None)
    monkeypatch.setattr(repo, "_upsert_persons", lambda *args, **kwargs: {})
    monkeypatch.setattr(repo, "_upsert_subject_person_credits", lambda *args, **kwargs: None)
    monkeypatch.setattr(repo, "_upsert_characters", lambda *args, **kwargs: {})
    monkeypatch.setattr(repo, "_upsert_subject_characters", lambda *args: None)
    monkeypatch.setattr(repo, "_upsert_character_actors", lambda *args: None)
    monkeypatch.setattr(repo, "_replace_episodes", lambda *args: None)
    monkeypatch.setattr("jobs.importer.repository.upsert_relations", lambda *args: None)
    monkeypatch.setattr(
        repo,
        "_profile_query",
        _StubProfileQuery(SubjectProfileSource(title="Switch Test")),
    )
    legacy_calls: list[tuple] = []
    monkeypatch.setattr(repo, "_upsert_index_job", lambda *args: legacy_calls.append(args) or "PENDING")
    search_calls: list[EntityKind] = []
    monkeypatch.setattr(
        repo,
        "_upsert_search_index_job",
        lambda kind, *args: search_calls.append(kind) or "PENDING",
    )

    result = repo.write_bundle(
        ImportBundle(
            subject=subject,
            cover=CoverResult("", "", None, "MISSING", subject.source_fetched_at),
            episodes=(),
        ),
        "v1",
    )

    assert result.subject_id == 202
    assert legacy_calls == []
    assert search_calls == [EntityKind.SUBJECT]
