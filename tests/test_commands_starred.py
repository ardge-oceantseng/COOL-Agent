import json

import responses
from click.testing import CliRunner

from ntu_cool.cli import cli
from ntu_cool.session import Session, SessionStore


@responses.activate
def test_starred_prints_json_with_flag(monkeypatch):
    session = Session(user_id="b12345678", cookies={"canvas_session": "abc"})
    monkeypatch.setattr(SessionStore, "load", lambda self: session)

    responses.get(
        "https://cool.ntu.edu.tw/api/v1/users/self/favorites/courses",
        json=[
            {
                "id": 42,
                "name": "資料庫系統",
                "course_code": "CSIE1234",
                "term": {"name": "2026 春"},
                "teachers": [{"display_name": "王老師"}],
            }
        ],
    )

    result = CliRunner().invoke(cli, ["starred", "--json"])
    assert result.exit_code == 0
    payload = json.loads(result.output)
    assert payload[0]["course_code"] == "CSIE1234"
    assert payload[0]["teacher"] == "王老師"


@responses.activate
def test_starred_human_output(monkeypatch):
    session = Session(user_id="b12345678", cookies={"canvas_session": "abc"})
    monkeypatch.setattr(SessionStore, "load", lambda self: session)

    responses.get(
        "https://cool.ntu.edu.tw/api/v1/users/self/favorites/courses",
        json=[
            {
                "id": 42,
                "name": "資料庫系統",
                "course_code": "CSIE1234",
                "term": {"name": "2026 春"},
                "teachers": [{"display_name": "王老師"}],
            }
        ],
    )

    result = CliRunner().invoke(cli, ["starred"])
    assert result.exit_code == 0
    assert "CSIE1234" in result.output
    assert "資料庫系統" in result.output
