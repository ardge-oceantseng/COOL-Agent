from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from typing import Any

import click

from ntu_cool.client import CanvasClient
from ntu_cool.commands._common import load_starred
from ntu_cool.session import SessionStore


def _due_hours_from_now(iso: str | None) -> float | None:
    if not iso:
        return None
    due = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    delta = due - datetime.now(timezone.utc)
    return round(delta.total_seconds() / 3600, 1)


def _from_todo_item(item: dict[str, Any], course_index: dict[int, dict]) -> dict[str, Any] | None:
    a = item.get("assignment") or {}
    if not a:
        return None
    course = course_index.get(a.get("course_id"), {})
    return {
        "id": f"assignment-{a['id']}",
        "type": "assignment",
        "title": a.get("name", ""),
        "due": a.get("due_at"),
        "hours_left": _due_hours_from_now(a.get("due_at")),
        "course_code": course.get("course_code", ""),
        "course_name": course.get("name", ""),
        "url": a.get("html_url", ""),
    }


def _from_event(ev: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": f"event-{ev['id']}",
        "type": "event",
        "title": ev.get("title", ""),
        "due": ev.get("end_at") or ev.get("start_at"),
        "hours_left": _due_hours_from_now(ev.get("end_at") or ev.get("start_at")),
        "course_code": "",
        "course_name": ev.get("context_name", ""),
        "url": ev.get("html_url", ""),
    }


def _from_assignment(a: dict[str, Any], course: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": f"assignment-{a['id']}",
        "type": "assignment",
        "title": a.get("name", ""),
        "due": a.get("due_at"),
        "hours_left": _due_hours_from_now(a.get("due_at")),
        "course_code": course.get("course_code", ""),
        "course_name": course.get("name", ""),
        "url": a.get("html_url", ""),
    }


def run(days: int, as_json: bool) -> None:
    client = CanvasClient(SessionStore().load())
    courses = load_starred(client)
    course_index = {c["id"]: c for c in courses}

    cutoff = datetime.now(timezone.utc) + timedelta(days=days)

    merged: dict[str, dict[str, Any]] = {}

    for raw in client.get("/users/self/todo"):
        item = _from_todo_item(raw, course_index)
        if item:
            merged[item["id"]] = item

    events = client.get(
        "/users/self/upcoming_events",
        params={"end_date": cutoff.isoformat()},
    )
    for ev in events:
        item = _from_event(ev)
        merged.setdefault(item["id"], item)

    for course in courses:
        assignments = client.get(
            f"/courses/{course['id']}/assignments",
            params={"bucket": "upcoming"},
        )
        for a in assignments:
            item = _from_assignment(a, course)
            if not item["due"]:
                continue
            if _due_hours_from_now(item["due"]) is None:
                continue
            merged.setdefault(item["id"], item)

    items = [
        i
        for i in merged.values()
        if i["hours_left"] is not None and 0 <= i["hours_left"] <= days * 24
    ]
    items.sort(key=lambda i: i["due"] or "")

    if as_json:
        click.echo(json.dumps(items, ensure_ascii=False, indent=2))
        return

    if not items:
        click.echo(f"未來 {days} 天內沒有待辦事項。")
        return

    for i in items:
        hrs = f"{i['hours_left']:.1f}h" if i["hours_left"] is not None else "?"
        click.echo(f"[{i['course_code']}] {i['title']} — due {i['due']} ({hrs} 剩餘)")
