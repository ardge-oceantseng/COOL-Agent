import pytest


@pytest.fixture(autouse=True)
def _isolate_home(tmp_path, monkeypatch):
    """Redirect $HOME so JsonCache writes under tmp_path.

    JsonCache defaults to ~/.ntu-cool/cache/; without this fixture, tests that
    share a cache key (e.g. the starred course list) leak state into each
    other and pollute the user's real home directory.
    """
    monkeypatch.setenv("HOME", str(tmp_path))
