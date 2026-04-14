import json

import responses
from click.testing import CliRunner

from ntu_cool.cli import cli
from ntu_cool.session import Session, SessionStore


@responses.activate
def test_files_lists_course_files(monkeypatch):
    session = Session(user_id="b", cookies={"canvas_session": "abc"})
    monkeypatch.setattr(SessionStore, "load", lambda self: session)

    responses.get(
        "https://cool.ntu.edu.tw/api/v1/users/self/favorites/courses",
        json=[{"id": 1, "name": "Web APP", "course_code": "IM5068"}],
    )
    responses.get(
        "https://cool.ntu.edu.tw/api/v1/courses/1/files",
        json=[
            {
                "id": 10,
                "display_name": "HW4.pdf",
                "size": 2048,
                "updated_at": "2026-04-14T00:00:00Z",
                "url": "https://cool.ntu.edu.tw/files/10",
            }
        ],
    )

    result = CliRunner().invoke(cli, ["files", "webapp", "--json"])
    assert result.exit_code == 0
    payload = json.loads(result.output)
    assert payload[0]["name"] == "HW4.pdf"
    assert payload[0]["size"] == 2048
