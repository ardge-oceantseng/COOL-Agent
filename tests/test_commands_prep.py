import json
from datetime import datetime, timedelta, timezone

import responses
from click.testing import CliRunner

from ntu_cool.cli import cli
from ntu_cool.session import Session, SessionStore


def _next_monday() -> datetime:
    today = datetime.now(timezone.utc)
    return today - timedelta(days=today.weekday()) + timedelta(weeks=1)


def _next_week(days: int) -> str:
    # Anchored to next week's Monday so the date deterministically lands
    # inside the default prep --week 1 window regardless of today's weekday.
    return (_next_monday() + timedelta(days=days)).isoformat()


@responses.activate
def test_prep_dumps_syllabus_modules_assignments(monkeypatch):
    session = Session(user_id="b", cookies={"canvas_session": "abc"})
    monkeypatch.setattr(SessionStore, "load", lambda self: session)

    responses.get(
        "https://cool.ntu.edu.tw/api/v1/users/self/favorites/courses",
        json=[{"id": 1, "name": "Introduction to Web Programming", "course_code": "CSIE5432"}],
    )
    responses.get(
        "https://cool.ntu.edu.tw/api/v1/courses/1",
        json={
            "id": 1,
            "name": "Introduction to Web Programming",
            "syllabus_body": "<p>Week 1: HTML</p><p>Week 2: CSS</p>",
        },
    )
    responses.get(
        "https://cool.ntu.edu.tw/api/v1/courses/1/modules",
        json=[{"id": 10, "name": "Week 2", "items": [{"title": "CSS Reading"}]}],
    )
    responses.get(
        "https://cool.ntu.edu.tw/api/v1/courses/1/assignments",
        json=[
            {
                "id": 1,
                "name": "HW3",
                "due_at": _next_week(3),
                "html_url": "https://cool.ntu.edu.tw/a/1",
            },
            {
                "id": 2,
                "name": "HW4 (next next week)",
                "due_at": _next_week(14),
                "html_url": "https://cool.ntu.edu.tw/a/2",
            },
        ],
    )

    result = CliRunner().invoke(cli, ["prep", "webapp", "--json"])
    assert result.exit_code == 0
    payload = json.loads(result.output)
    assert "Week 1" in payload["syllabus_markdown"]
    assert payload["modules"][0]["name"] == "Week 2"
    assert len(payload["assignments_due_in_window"]) == 1
    assert payload["assignments_due_in_window"][0]["name"] == "HW3"
