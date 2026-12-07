
from __future__ import annotations

import fakeredis
import pytest

from jobs.importer import main as importer_main

_RECORD_ID = 7
_KEY = f"animetracker:import:{_RECORD_ID}:done"

@pytest.fixture
def redis_client(monkeypatch):
    client = fakeredis.FakeRedis(decode_responses=True)
    monkeypatch.setattr(importer_main, "_redis_client", client)
    return client

def test_incr_done_accumulates_per_record(redis_client):
    importer_main._incr_done(_RECORD_ID)
    importer_main._incr_done(_RECORD_ID)

    assert redis_client.get(_KEY) == "2"

def test_counters_are_isolated_by_record_id(redis_client):
    importer_main._incr_done(_RECORD_ID)
    importer_main._incr_done(99)

    assert redis_client.get(_KEY) == "1"
    assert redis_client.get("animetracker:import:99:done") == "1"

def test_read_and_clear_returns_total_then_deletes_key(redis_client):
    importer_main._incr_done(_RECORD_ID)
    importer_main._incr_done(_RECORD_ID)

    assert importer_main._read_and_clear_done(_RECORD_ID) == 2
    assert redis_client.get(_KEY) is None

def test_read_and_clear_without_key_returns_zero(redis_client):
    assert importer_main._read_and_clear_done(_RECORD_ID) == 0

def test_read_and_clear_returns_none_on_redis_failure(monkeypatch):

    class _Broken:
        def get(self, _key):
            raise RuntimeError("redis down")

        def delete(self, _key):
            raise RuntimeError("redis down")

    monkeypatch.setattr(importer_main, "_redis_client", _Broken())

    assert importer_main._read_and_clear_done(_RECORD_ID) is None

def test_incr_failure_does_not_break_import(monkeypatch):

    class _Broken:
        def incr(self, _key):
            raise RuntimeError("redis down")

    monkeypatch.setattr(importer_main, "_redis_client", _Broken())

    importer_main._incr_done(_RECORD_ID)

def test_stale_counter_from_killed_run_is_cleared_before_resume(redis_client):
    redis_client.set(_KEY, 500)

    importer_main._clear_done(_RECORD_ID)
    assert redis_client.get(_KEY) is None

    for _ in range(3):
        importer_main._incr_done(_RECORD_ID)

    assert importer_main._read_and_clear_done(_RECORD_ID) == 3
