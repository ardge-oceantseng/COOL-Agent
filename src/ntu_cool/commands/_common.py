from __future__ import annotations

from ntu_cool.cache import JsonCache
from ntu_cool.client import CanvasClient

STARRED_CACHE_KEY = "starred_courses"
STARRED_TTL_S = 24 * 60 * 60


def load_starred(client: CanvasClient, cache: JsonCache | None = None) -> list[dict]:
    cache = cache or JsonCache()
    cached = cache.get(STARRED_CACHE_KEY, ttl_s=STARRED_TTL_S)
    if cached is not None:
        return cached
    data = client.get(
        "/users/self/favorites/courses",
        params={"include[]": ["term", "teachers"]},
    )
    cache.set(STARRED_CACHE_KEY, data)
    return data
