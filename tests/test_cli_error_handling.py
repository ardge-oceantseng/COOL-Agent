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
    responses.get(
        "https://cool.ntu.edu.tw/api/v1/users/self",
        status=401,
    )

    result = CliRunner().invoke(cli, ["starred"])
    assert result.exit_code == 2
    assert "ntu-cool setup" in result.output + (result.stderr_bytes or b"").decode()


@responses.activate
def test_permission_denied_exits_8(monkeypatch):
    session = Session(user_id="b", cookies={"canvas_session": "valid"})
    monkeypatch.setattr(SessionStore, "load", lambda self: session)

    responses.get(
        "https://cool.ntu.edu.tw/api/v1/users/self/favorites/courses",
        json=[{"id": 1, "name": "x", "course_code": "X"}],
    )
    responses.get(
        "https://cool.ntu.edu.tw/api/v1/courses/1/files",
        status=401,
    )
    # Probe succeeds — session is valid, resource is just hidden.
    responses.get(
        "https://cool.ntu.edu.tw/api/v1/users/self",
        json={"id": 42, "name": "Hsuan"},
    )

    result = CliRunner().invoke(cli, ["files", "x"])
    assert result.exit_code == 8
    combined = result.output + (result.stderr_bytes or b"").decode()
    assert "Not authorized" in combined or "hides" in combined


def test_no_session_exits_2(monkeypatch):
    def raise_no_session(self):
        from ntu_cool.session import NoSessionError
        raise NoSessionError("no session")

    monkeypatch.setattr(SessionStore, "load", raise_no_session)
    result = CliRunner().invoke(cli, ["starred"])
    assert result.exit_code == 2
