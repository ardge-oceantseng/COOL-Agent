from __future__ import annotations

from typing import Any

from rapidfuzz import fuzz

from ntu_cool.errors import CourseAmbiguousError, CourseNotFoundError

_ALIASES = {
    "webapp": ["web programming"],
}

STRONG = 85
WEAK = 60


def _score(query: str, course: dict[str, Any]) -> int:
    haystacks = [course.get("name", ""), course.get("course_code", "")]
    expanded = [query, *_ALIASES.get(query.lower(), [])]
    best = 0
    for needle in expanded:
        for hay in haystacks:
            best = max(best, fuzz.partial_ratio(needle.lower(), hay.lower()))
    return int(best)


def match_course(query: str, courses: list[dict[str, Any]]) -> dict[str, Any]:
    scored = sorted(
        ((_score(query, c), c) for c in courses),
        key=lambda pair: pair[0],
        reverse=True,
    )
    if not scored or scored[0][0] < WEAK:
        raise CourseNotFoundError(f"no course matches {query!r}")

    strong = [c for score, c in scored if score >= STRONG]
    if len(strong) == 1:
        return strong[0]
    if len(strong) > 1:
        raise CourseAmbiguousError(strong)

    # Fallback: only one above WEAK
    weak_hits = [c for score, c in scored if score >= WEAK]
    if len(weak_hits) == 1:
        return weak_hits[0]
    raise CourseAmbiguousError(weak_hits)
