from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from typing import Any

import click
from markdownify import markdownify

from ntu_cool.client import CanvasClient
from ntu_cool.commands._common import load_starred
from ntu_cool.errors import CourseAmbiguousError, CourseNotFoundError
from ntu_cool.matcher import match_course
from ntu_cool.session import SessionStore


def _window(week_offset: int) -> tuple[datetime, datetime]:
    today = datetime.now(timezone.utc)
    monday = today - timedelta(days=today.weekday())
    start = monday + timedelta(weeks=week_offset)
    end = start + timedelta(days=7)
    return start, end


def _in_window(iso: str | None, start: datetime, end: datetime) -> bool:
    if not iso:
        return False
    due = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return start <= due < end


def run(name: str, week: int, as_json: bool) -> None:
    client = CanvasClient(SessionStore().load())
    courses = load_starred(client)

    try:
        matched = match_course(name, courses)
    except CourseAmbiguousError as exc:
        click.echo(json.dumps({"candidates": exc.candidates}, ensure_ascii=False, indent=2))
        raise SystemExit(4)
    except CourseNotFoundError:
        click.echo(f"找不到符合 {name!r} 的課程。", err=True)
        raise SystemExit(5)

    course_id = matched["id"]
    detail = client.get(f"/courses/{course_id}", params={"include[]": "syllabus_body"})
    syllabus_md = markdownify(detail.get("syllabus_body") or "").strip()

    modules = client.get(
        f"/courses/{course_id}/modules",
        params={"include[]": "items"},
    )
    assignments = client.get(
        f"/courses/{course_id}/assignments",
        params={"bucket": "upcoming"},
    )

    start, end = _window(week)
    in_range = [
        {
            "id": a["id"],
            "name": a.get("name", ""),
            "due": a.get("due_at"),
            "url": a.get("html_url", ""),
        }
        for a in assignments
        if _in_window(a.get("due_at"), start, end)
    ]

    payload: dict[str, Any] = {
        "course": {
            "id": course_id,
            "name": matched.get("name", ""),
            "course_code": matched.get("course_code", ""),
        },
        "week_window": {"start": start.isoformat(), "end": end.isoformat()},
        "syllabus_markdown": syllabus_md,
        "modules": [
            {"name": m.get("name", ""), "items": [i.get("title", "") for i in m.get("items", [])]}
            for m in modules
        ],
        "assignments_due_in_window": in_range,
    }

    if as_json:
        click.echo(json.dumps(payload, ensure_ascii=False, indent=2))
        return

    click.echo(f"== {payload['course']['course_code']} {payload['course']['name']} ==")
    click.echo(f"週區間：{payload['week_window']['start']} ~ {payload['week_window']['end']}")
    click.echo("Syllabus 節選：")
    click.echo(syllabus_md[:500])
    click.echo("本週到期作業：")
    for a in in_range:
        click.echo(f"  • {a['name']} — due {a['due']}")
