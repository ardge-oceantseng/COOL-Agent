from unittest.mock import patch

import responses
from click.testing import CliRunner

from ntu_cool.cli import cli
from ntu_cool.session import Session, SessionStore


def test_reset_calls_clear(monkeypatch, tmp_path):
    monkeypatch.setenv("HOME", str(tmp_path))
    with patch.object(SessionStore, "clear") as mock_clear:
        result = CliRunner().invoke(cli, ["reset"])
        assert result.exit_code == 0
        assert mock_clear.called


@responses.activate
def test_whoami_prints_user(monkeypatch):
    session = Session(user_id="b12345678", cookies={"canvas_session": "abc"})
    monkeypatch.setattr(SessionStore, "load", lambda self: session)

    responses.get(
        "https://cool.ntu.edu.tw/api/v1/users/self",
        json={"id": 42, "name": "Hsuan", "primary_email": "b12345678@ntu.edu.tw"},
    )

    result = CliRunner().invoke(cli, ["whoami"])
    assert result.exit_code == 0
    assert "Hsuan" in result.output
    assert "b12345678@ntu.edu.tw" in result.output
