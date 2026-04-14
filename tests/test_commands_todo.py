import json
from datetime import datetime, timedelta, timezone

import responses
from click.testing import CliRunner

from ntu_cool.cli import cli
from ntu_cool.session import Session, SessionStore


def _future(hours: int) -> str:
    return (datetime.now(timezone.utc) + timedelta(hours=hours)).isoformat()


@responses.activate
def test_todo_merges_and_dedupes(monkeypatch):
    session = Session(user_id="b12345678", cookies={"canvas_session": "abc"})
    monkeypatch.setattr(SessionStore, "load", lambda self: session)

    responses.get(
        "https://cool.ntu.edu.tw/api/v1/users/self/favorites/courses",
        json=[{"id": 1, "name": "webapp", "course_code": "CSIE5432"}],
    )
    responses.get(
        "https://cool.ntu.edu.tw/api/v1/users/self/todo",
        json=[
            {
                "type": "submitting",
                "assignment": {
                    "id": 100,
                    "name": "HW3",
                    "due_at": _future(24),
                    "html_url": "https://cool.ntu.edu.tw/a/100",
                    "course_id": 1,
                },
            }
        ],
    )
    responses.get(
        "https://cool.ntu.edu.tw/api/v1/users/self/upcoming_events",
        json=[],
    )
    responses.get(
        "https://cool.ntu.edu.tw/api/v1/courses/1/assignments",
        json=[
            {
                "id": 100,  # duplicate of the todo above — must dedupe
                "name": "HW3",
                "due_at": _future(24),
                "html_url": "https://cool.ntu.edu.tw/a/100",
            }
        ],
    )

    result = CliRunner().invoke(cli, ["todo", "--days", "3", "--json"])
    assert result.exit_code == 0
    items = json.loads(result.output)
    assert len(items) == 1
    assert items[0]["title"] == "HW3"
    assert items[0]["course_code"] == "CSIE5432"


@responses.activate
def test_todo_sorted_by_due(monkeypatch):
    session = Session(user_id="b12345678", cookies={"canvas_session": "abc"})
    monkeypatch.setattr(SessionStore, "load", lambda self: session)

    responses.get(
        "https://cool.ntu.edu.tw/api/v1/users/self/favorites/courses",
        json=[{"id": 1, "name": "x", "course_code": "X"}],
    )
    responses.get(
        "https://cool.ntu.edu.tw/api/v1/users/self/todo",
        json=[
            {
                "type": "submitting",
                "assignment": {
                    "id": 1,
                    "name": "Later",
                    "due_at": _future(48),
                    "html_url": "u",
                    "course_id": 1,
                },
            },
            {
                "type": "submitting",
                "assignment": {
                    "id": 2,
                    "name": "Sooner",
                    "due_at": _future(1),
                    "html_url": "u",
                    "course_id": 1,
                },
            },
        ],
    )
    responses.get(
        "https://cool.ntu.edu.tw/api/v1/users/self/upcoming_events",
        json=[],
    )
    responses.get(
        "https://cool.ntu.edu.tw/api/v1/courses/1/assignments",
        json=[],
    )

    result = CliRunner().invoke(cli, ["todo", "--json"])
    items = json.loads(result.output)
    assert [i["title"] for i in items] == ["Sooner", "Later"]
