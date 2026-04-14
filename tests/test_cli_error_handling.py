import responses
from click.testing import CliRunner

from ntu_cool.cli import cli
from ntu_cool.session import Session, SessionStore


@responses.activate
def test_session_expired_exits_2(monkeypatch):
    session = Session(user_id="b", cookies={"canvas_session": "stale"})
    monkeypatch.setattr(SessionStore, "load", lambda self: session)

    responses.get(
        "https://cool.ntu.edu.tw/api/v1/users/self/favorites/courses",
        status=401,
    )

    result = CliRunner().invoke(cli, ["starred"])
    assert result.exit_code == 2
    assert "ntu-cool setup" in result.output + (result.stderr_bytes or b"").decode()


def test_no_session_exits_2(monkeypatch):
    def raise_no_session(self):
        from ntu_cool.session import NoSessionError
        raise NoSessionError("no session")

    monkeypatch.setattr(SessionStore, "load", raise_no_session)
    result = CliRunner().invoke(cli, ["starred"])
    assert result.exit_code == 2
