
from __future__ import annotations

from jobs.importer.db import upsert_episodes
from tests.jobs._sql_stub import StubResult, StubSession

OVERLONG = "第0话 - 第12话, 第14话 - 第25话" * 3

def _FakeSession():
    return StubSession(
        default=StubResult(rowcount=1),
        responses={"SELECT": StubResult(scalar=None)},
    )

def _episode(duration):
    return {
        "id": 103233,
        "type": 3,
        "sort": 1,
        "name": "THE REAL FOLK BLUES",
        "name_cn": None,
        "duration": duration,
        "airdate": "1998-06-26",
        "desc": "",
    }

def _inserted_duration(session):
    for sqltext, params in session.calls:
        if "INSERT INTO episode" in sqltext:
            return params["duration"]
    raise AssertionError("未捕获到 INSERT INTO episode")

def test_overlong_duration_is_truncated_not_raised():
    session = _FakeSession()

    upsert_episodes(session, subject_id=42, episodes=[_episode(OVERLONG)])

    value = _inserted_duration(session)
    assert value is not None
    assert len(value) == 64, f"应截断到 64 字符，实际 {len(value)}"

def test_normal_duration_passes_through_unchanged():
    session = _FakeSession()

    upsert_episodes(session, subject_id=42, episodes=[_episode("00:24:43")])

    assert _inserted_duration(session) == "00:24:43"

def test_none_duration_stays_none():
    session = _FakeSession()

    upsert_episodes(session, subject_id=42, episodes=[_episode(None)])

    assert _inserted_duration(session) is None
