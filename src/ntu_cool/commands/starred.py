from __future__ import annotations

import json
from typing import Any

import click

from ntu_cool.client import CanvasClient
from ntu_cool.session import SessionStore


def _normalize(raw: dict[str, Any]) -> dict[str, Any]:
    teachers = raw.get("teachers") or []
    return {
        "course_id": raw["id"],
        "name": raw.get("name", ""),
        "course_code": raw.get("course_code", ""),
        "term": (raw.get("term") or {}).get("name", ""),
        "teacher": teachers[0]["display_name"] if teachers else "",
    }


def run(as_json: bool) -> None:
    client = CanvasClient(SessionStore().load())
    raw_courses = client.get(
        "/users/self/favorites/courses",
        params={"include[]": ["term", "teachers"]},
    )
    courses = [_normalize(c) for c in raw_courses]

    if as_json:
        click.echo(json.dumps(courses, ensure_ascii=False, indent=2))
        return

    for c in courses:
        click.echo(f"[{c['course_code']}] {c['name']} — {c['teacher']} ({c['term']})")
