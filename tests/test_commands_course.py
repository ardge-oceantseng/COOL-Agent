import json

import responses
from click.testing import CliRunner

from ntu_cool.cli import cli
from ntu_cool.session import Session, SessionStore


def _mock_starred():
    responses.get(
        "https://cool.ntu.edu.tw/api/v1/users/self/favorites/courses",
        json=[
            {"id": 1, "name": "Introduction to Web Programming", "course_code": "CSIE5432"},
            {"id": 2, "name": "資料庫系統", "course_code": "CSIE1234"},
        ],
    )


@responses.activate
def test_course_match_prints_announcements(monkeypatch):
    session = Session(user_id="b", cookies={"canvas_session": "abc"})
    monkeypatch.setattr(SessionStore, "load", lambda self: session)

    _mock_starred()
    responses.get(
        "https://cool.ntu.edu.tw/api/v1/courses/1/discussion_topics",
        json=[
            {"id": 9, "title": "HW3 released", "posted_at": "2026-04-10T10:00:00Z",
             "html_url": "https://cool.ntu.edu.tw/a/9"}
        ],
    )
    responses.get(
        "https://cool.ntu.edu.tw/api/v1/conversations",
        json=[],
    )
    responses.get(
        "https://cool.ntu.edu.tw/api/v1/courses/1/assignments",
        json=[],
    )

    result = CliRunner().invoke(cli, ["course", "webapp", "--json"])
    assert result.exit_code == 0
    payload = json.loads(result.output)
    assert payload["course"]["course_code"] == "CSIE5432"
    assert payload["announcements"][0]["title"] == "HW3 released"


@responses.activate
def test_course_ambiguous_exits_4(monkeypatch):
    session = Session(user_id="b", cookies={"canvas_session": "abc"})
    monkeypatch.setattr(SessionStore, "load", lambda self: session)

    responses.get(
        "https://cool.ntu.edu.tw/api/v1/users/self/favorites/courses",
        json=[
            {"id": 1, "name": "Web Programming I", "course_code": "CSIE5432"},
            {"id": 2, "name": "Web Programming II", "course_code": "CSIE5433"},
        ],
    )

    result = CliRunner().invoke(cli, ["course", "web"])
    assert result.exit_code == 4
    payload = json.loads(result.output)
    assert len(payload["candidates"]) == 2


@responses.activate
def test_course_not_found_exits_5(monkeypatch):
    session = Session(user_id="b", cookies={"canvas_session": "abc"})
    monkeypatch.setattr(SessionStore, "load", lambda self: session)

    _mock_starred()

    result = CliRunner().invoke(cli, ["course", "quantum"])
    assert result.exit_code == 5
