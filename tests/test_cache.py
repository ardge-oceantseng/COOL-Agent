import time
from pathlib import Path

import pytest

from ntu_cool.cache import JsonCache


@pytest.fixture
def cache(tmp_path: Path) -> JsonCache:
    return JsonCache(root=tmp_path)


def test_miss_returns_none(cache: JsonCache):
    assert cache.get("courses", ttl_s=60) is None


def test_set_then_get_hits(cache: JsonCache):
    cache.set("courses", [{"id": 1}])
    assert cache.get("courses", ttl_s=60) == [{"id": 1}]


def test_expired_entry_misses(cache: JsonCache):
    cache.set("courses", [{"id": 1}])
    time.sleep(0.05)
    assert cache.get("courses", ttl_s=0.01) is None


def test_clear_removes_entries(cache: JsonCache):
    cache.set("courses", [{"id": 1}])
    cache.clear()
    assert cache.get("courses", ttl_s=60) is None
