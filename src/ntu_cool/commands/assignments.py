from __future__ import annotations

import json
import sys
from typing import Any

import click

from ntu_cool.client import CanvasClient
from ntu_cool.commands._common import load_starred
from ntu_cool.errors import CourseAmbiguousError, CourseNotFoundError
from ntu_cool.matcher import match_course
from ntu_cool.session import SessionStore


def _normalize(a: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": a.get("id"),
        "name": a.get("name", ""),
        "due": a.get("due_at"),
        "unlock_at": a.get("unlock_at"),
        "lock_at": a.get("lock_at"),
        "published": a.get("published"),
        "url": a.get("html_url", ""),
        "points_possible": a.get("points_possible"),
    }


def run(name: str, as_json: bool) -> None:
    client = CanvasClient(SessionStore().load())
    courses = load_starred(client)

    try:
        matched = match_course(name, courses)
    except CourseAmbiguousError as exc:
        click.echo(json.dumps({"candidates": exc.candidates}, ensure_ascii=False, indent=2))
        sys.exit(4)
    except CourseNotFoundError:
        click.echo(f"找不到符合 {name!r} 的課程。", err=True)
        sys.exit(5)

    course_id = matched["id"]
    raw = client.get_paginated(
        f"/courses/{course_id}/assignments",
        params={"per_page": 100, "order_by": "due_at"},
    )
    items = [_normalize(a) for a in raw]

    if as_json:
        click.echo(json.dumps(items, ensure_ascii=False, indent=2))
        return

    click.echo(f"[{matched.get('course_code', '')}] {matched.get('name', '')} — {len(items)} assignments")
    for a in items:
        state = "published" if a["published"] else "draft"
        click.echo(f"  • {a['name']} — due {a['due']} [{state}]")
