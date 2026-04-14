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


def _normalize(f: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": f.get("id"),
        "name": f.get("display_name") or f.get("filename", ""),
        "size": f.get("size", 0),
        "updated_at": f.get("updated_at"),
        "folder_id": f.get("folder_id"),
        "content_type": f.get("content-type") or f.get("content_type", ""),
        "url": f.get("url", ""),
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
        f"/courses/{course_id}/files",
        params={"per_page": 100, "sort": "updated_at", "order": "desc"},
    )
    files = [_normalize(f) for f in raw]

    if as_json:
        click.echo(json.dumps(files, ensure_ascii=False, indent=2))
        return

    click.echo(f"[{matched.get('course_code', '')}] {matched.get('name', '')} — {len(files)} files")
    for f in files:
        size_kb = (f["size"] or 0) / 1024
        click.echo(f"  • {f['name']} ({size_kb:.1f} KB, {f['updated_at']})")
