from datetime import datetime, timezone

from jobs.importer.normalize import normalize_subject
from jobs.importer.repository import ImportRepository
from jobs.importer.storage import CoverResult
from tests.jobs._sql_stub import StubResult, StubSession


def _Session(existing_id=None):
    """`SELECT id FROM subject` 决定走更新还是插入；其余语句按插入处理。"""
    return StubSession(
        default=StubResult(rowcount=1, lastrowid=42),
        responses={
            "SELECT id FROM subject": StubResult(scalar=existing_id),
        },
    )


def _normalized_subject():
    raw = {
        "id": 123,
        "type": 2,
        "nsfw": False,
        "name": "Test",
        "rating": {"score": 8.7, "rank": 321, "total": 456, "count": {}},
        "collection": {"wish": 11, "collect": 22, "doing": 33, "on_hold": 44, "dropped": 55},
    }
    return normalize_subject(raw, [])


def _cover():
    return CoverResult("cover.jpg", "source.jpg", None, "SOURCE_FALLBACK", datetime.now(timezone.utc))


def test_normalize_subject_preserves_score_rank_and_collected_total():
    subject = _normalized_subject()

    assert subject is not None
    assert subject.score == 8.7
    assert subject.rank == 321
    assert subject.collection_total == 22


def test_repository_updates_subject_metrics():
    session = _Session(existing_id=7)

    ImportRepository(session)._upsert_subject(_normalized_subject(), _cover())

    sql, values = session.calls[-1]
    assert "score=:score" in sql
    assert "`rank`=:rank" in sql
    assert "collection_total=:collection_total" in sql
    assert values["score"] == 8.7
    assert values["rank"] == 321
    assert values["collection_total"] == 22


def test_repository_inserts_subject_metrics():
    session = _Session()

    ImportRepository(session)._upsert_subject(_normalized_subject(), _cover())

    sql, values = session.calls[-1]
    assert "score" in sql
    assert "`rank`" in sql
    assert "collection_total" in sql
    assert values["score"] == 8.7
    assert values["rank"] == 321
    assert values["collection_total"] == 22
