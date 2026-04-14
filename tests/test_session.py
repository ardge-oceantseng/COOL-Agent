from unittest.mock import patch

import pytest

from ntu_cool.session import SessionStore, NoSessionError


@pytest.fixture
def fake_keyring():
    storage: dict[tuple[str, str], str] = {}

    def set_password(service: str, username: str, password: str) -> None:
        storage[(service, username)] = password

    def get_password(service: str, username: str) -> str | None:
        return storage.get((service, username))

    def delete_password(service: str, username: str) -> None:
        storage.pop((service, username), None)

    with (
        patch("ntu_cool.session.keyring.set_password", side_effect=set_password),
        patch("ntu_cool.session.keyring.get_password", side_effect=get_password),
        patch("ntu_cool.session.keyring.delete_password", side_effect=delete_password),
    ):
        yield storage


def test_save_and_load_roundtrip(fake_keyring):
    store = SessionStore()
    cookies = {"canvas_session": "abc", "_csrf_token": "xyz"}
    store.save(user_id="b12345678", cookies=cookies)

    loaded = store.load()
    assert loaded.user_id == "b12345678"
    assert loaded.cookies == cookies


def test_load_without_saved_session_raises(fake_keyring):
    store = SessionStore()
    with pytest.raises(NoSessionError):
        store.load()


def test_clear_removes_session(fake_keyring):
    store = SessionStore()
    store.save(user_id="b12345678", cookies={"canvas_session": "abc"})
    store.clear()
    with pytest.raises(NoSessionError):
        store.load()
