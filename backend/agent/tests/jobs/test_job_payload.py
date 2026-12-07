
from __future__ import annotations

import pytest

from jobs.job_payload import decode, encode

class TestEncode:
    def test_none_encodes_to_empty_object(self):
        assert encode(None) == "{}"

    def test_empty_dict_encodes_to_empty_object(self):
        assert encode({}) == "{}"

    def test_roundtrip_preserves_values(self):
        payload = {"source_id": 100, "profile_version": "v1", "embedding_dimensions": 1024}
        assert decode(encode(payload)) == payload

    def test_non_ascii_is_not_escaped(self):
        assert "制作" in encode({"role": "制作"})

    def test_unserializable_value_falls_back_to_str(self):
        from datetime import datetime

        encoded = encode({"at": datetime(2026, 10, 4, 12, 0, 0)})
        assert decode(encoded)["at"].startswith("2026-10-04")

class TestDecode:
    def test_none_returns_empty_dict(self):
        assert decode(None) == {}

    def test_dict_passes_through(self):
        payload = {"source_id": 7}
        assert decode(payload) == payload

    def test_bytes_are_decoded(self):
        assert decode(b'{"source_id": 7}') == {"source_id": 7}

    def test_invalid_json_returns_empty_dict(self):
        assert decode("not json{") == {}

    def test_non_dict_json_returns_empty_dict(self):
        assert decode("[1, 2, 3]") == {}
        assert decode("42") == {}
        assert decode('"text"') == {}
        assert decode("null") == {}

    def test_binary_bytes_do_not_raise(self):
        assert decode(b"\xff\xfe") == {}

    def test_empty_string_returns_empty_dict(self):
        assert decode("") == {}

@pytest.mark.parametrize(
    "source_id_payload",
    [
        {"source_id": 0},
        {"source_id": 12345},
    ],
)
def test_missing_key_defaults_are_caller_side(source_id_payload):
    assert decode(encode(source_id_payload)) == source_id_payload
