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


def _announcement(a: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": a.get("id"),
        "title": a.get("title", ""),
        "posted_at": a.get("posted_at") or a.get("created_at"),
        "url": a.get("html_url", ""),
    }


def _unread_for_course(conversations: list[dict[str, Any]], course_id: int) -> int:
    token = f"course_{course_id}"
    return sum(1 for c in conversations if token in (c.get("context_code") or ""))


def run(name: str, as_json: bool, limit: int = 5) -> None:
    client = CanvasClient(SessionStore().load())
    courses = load_starred(client)

    try:
        matched = match_course(name, courses)
    except CourseAmbiguousError as exc:
        click.echo(json.dumps({"candidates": exc.candidates}, ensure_ascii=False, indent=2))
        sys.exit(4)
    except CourseNotFoundError:
        available = ", ".join(c.get("course_code", "") for c in courses)
        click.echo(f"找不到符合 {name!r} 的課程。可用：{available}", err=True)
        sys.exit(5)

    course_id = matched["id"]
    announcements = [
        _announcement(a)
        for a in client.get(
            f"/courses/{course_id}/discussion_topics",
            params={"only_announcements": "true", "per_page": limit},
        )
    ]
    conversations = client.get("/conversations", params={"scope": "unread"})
    unread = _unread_for_course(conversations, course_id)
    upcoming = client.get(
        f"/courses/{course_id}/assignments",
        params={"bucket": "upcoming"},
    )

    payload = {
        "course": {
            "id": matched["id"],
            "name": matched.get("name", ""),
            "course_code": matched.get("course_code", ""),
            "url": f"https://cool.ntu.edu.tw/courses/{matched['id']}",
        },
        "announcements": announcements,
        "unread_inbox": unread,
        "upcoming_assignments": [
            {
                "id": a["id"],
                "name": a.get("name", ""),
                "due": a.get("due_at"),
                "url": a.get("html_url", ""),
            }
            for a in upcoming
        ],
    }

    if as_json:
        click.echo(json.dumps(payload, ensure_ascii=False, indent=2))
        return

    c = payload["course"]
    click.echo(f"[{c['course_code']}] {c['name']}")
    click.echo(f"未讀訊息：{unread}")
    click.echo("最近公告：")
    for a in announcements:
        click.echo(f"  • {a['title']} ({a['posted_at']})")
    click.echo("即將到期：")
    for a in payload["upcoming_assignments"]:
        click.echo(f"  • {a['name']} — due {a['due']}")
