import time

import pytest
import responses

from ntu_cool.client import CanvasClient
from ntu_cool.errors import SessionExpiredError
from ntu_cool.session import Session


@pytest.fixture
def session():
    return Session(user_id="b12345678", cookies={"canvas_session": "abc"})


@responses.activate
def test_get_returns_parsed_json(session):
    responses.get(
        "https://cool.ntu.edu.tw/api/v1/users/self",
        json={"id": 42, "name": "Hsuan"},
    )

    client = CanvasClient(session, min_interval_ms=0)
    result = client.get("/users/self")

    assert result == {"id": 42, "name": "Hsuan"}


@responses.activate
def test_401_raises_session_expired(session):
    responses.get(
        "https://cool.ntu.edu.tw/api/v1/users/self",
        status=401,
        json={"errors": [{"message": "Invalid access token."}]},
    )

    client = CanvasClient(session, min_interval_ms=0)
    with pytest.raises(SessionExpiredError):
        client.get("/users/self")


@responses.activate
def test_rate_limit_enforced(session):
    responses.get("https://cool.ntu.edu.tw/api/v1/a", json={})
    responses.get("https://cool.ntu.edu.tw/api/v1/b", json={})

    client = CanvasClient(session, min_interval_ms=50)
    start = time.monotonic()
    client.get("/a")
    client.get("/b")
    elapsed_ms = (time.monotonic() - start) * 1000

    assert elapsed_ms >= 50


@responses.activate
def test_cookie_header_injected(session):
    responses.get(
        "https://cool.ntu.edu.tw/api/v1/users/self",
        json={"id": 42},
    )

    client = CanvasClient(session, min_interval_ms=0)
    client.get("/users/self")

    sent = responses.calls[0].request
    assert "canvas_session=abc" in sent.headers.get("Cookie", "")
