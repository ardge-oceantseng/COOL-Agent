from ntu_cool.auth import extract_relevant_cookies


def test_extract_keeps_canvas_cookies():
    raw = [
        {"name": "canvas_session", "value": "abc", "domain": "cool.ntu.edu.tw"},
        {"name": "_csrf_token", "value": "xyz", "domain": "cool.ntu.edu.tw"},
        {"name": "log_session_id", "value": "l", "domain": "cool.ntu.edu.tw"},
        {"name": "_ga", "value": "drop", "domain": ".ntu.edu.tw"},
    ]
    out = extract_relevant_cookies(raw)
    assert "canvas_session" in out
    assert "log_session_id" in out
    assert "_ga" not in out


def test_extract_ignores_non_cool_domain():
    raw = [
        {"name": "canvas_session", "value": "x", "domain": "adfs.ntu.edu.tw"},
    ]
    assert extract_relevant_cookies(raw) == {}
