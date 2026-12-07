
from __future__ import annotations

import pytest

from jobs.importer.storage import ObjectStorage
from jobs.importer.quality import canonical_cover_object_path

class _FakeMinio:

    def bucket_exists(self, bucket):
        return True

def _storage(**environment):
    return ObjectStorage(minio_client=_FakeMinio(), environment=environment)

class _MinioView:

    def __init__(self, endpoint="127.0.0.1:9000", bucket="anime-tracker", public_base_url=""):
        self.endpoint = endpoint
        self._bucket = bucket
        self.public_base_url = public_base_url

def test_public_url_uses_public_base_url_without_bucket():
    storage = _storage(MINIO_ENDPOINT="127.0.0.1:9000", MINIO_PUBLIC_BASE_URL="http://host/media/")
    assert storage._public_url("covers/244.jpg") == "http://host/media/covers/244.jpg"

def test_public_url_supports_root_relative_prefix():
    storage = _storage(MINIO_ENDPOINT="127.0.0.1:9000", MINIO_PUBLIC_BASE_URL="/media")
    assert storage._public_url("covers/244.jpg") == "/media/covers/244.jpg"

def test_public_url_falls_back_to_endpoint_when_unset():
    storage = _storage(MINIO_ENDPOINT="127.0.0.1:9000")
    assert storage._public_url("covers/244.jpg") == "http://127.0.0.1:9000/anime-tracker/covers/244.jpg"

def test_generated_public_url_round_trips_through_quality():
    storage = _storage(MINIO_ENDPOINT="127.0.0.1:9000", MINIO_PUBLIC_BASE_URL="http://host/media")
    url = storage._public_url("covers/244.jpg")
    view = _MinioView(public_base_url=storage.public_base_url)
    assert canonical_cover_object_path(url, view) == "covers/244.jpg"

def test_relative_public_url_round_trips_through_quality():
    storage = _storage(MINIO_ENDPOINT="127.0.0.1:9000", MINIO_PUBLIC_BASE_URL="/media")
    url = storage._public_url("covers/244.jpg")
    assert url == "/media/covers/244.jpg"
    view = _MinioView(public_base_url=storage.public_base_url)
    assert canonical_cover_object_path(url, view) == "covers/244.jpg"

def test_quality_still_reads_legacy_endpoint_urls():
    url = "http://127.0.0.1:9000/anime-tracker/covers/244.jpg"
    assert canonical_cover_object_path(url, _MinioView()) == "covers/244.jpg"

def test_quality_reads_legacy_urls_with_relative_prefix_configured():
    url = "http://127.0.0.1:9000/anime-tracker/covers/244.jpg"
    assert canonical_cover_object_path(url, _MinioView(public_base_url="/media")) == "covers/244.jpg"

@pytest.mark.parametrize(
    "image",
    [
        None,
        "",
        "/media/covers/244.jpg",
        "http://host/media/avatars/1.png",
        "http://host/media/covers/../../secret",
        "http://evil.test/media/covers/244.jpg",
    ],
)
def test_quality_rejects_non_cover_or_foreign_urls(image):
    assert canonical_cover_object_path(image, _MinioView(public_base_url="http://host/media")) is None
