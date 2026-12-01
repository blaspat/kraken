"""Tests for optional trust of the Authentik forward-auth header."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("KRAKEN_NO_BG", "1")  # do not start the tracker-pool thread

import app as kraken  # noqa: E402

HEADER = "X-authentik-username"


def make_client():
    kraken.app.config["TESTING"] = True
    return kraken.app.test_client()


def test_flag_on_with_header_authenticates(monkeypatch):
    monkeypatch.setitem(kraken.CONFIG, "trust_auth_header", True)
    client = make_client()

    r = client.get("/", headers={HEADER: "alice"})
    assert r.status_code == 200
    with client.session_transaction() as s:
        assert s["authed"] is True
        assert s["user"] == "alice"

    r = client.get("/login", headers={HEADER: "alice"})
    assert r.status_code == 302
    assert r.headers["Location"] == "/"


def test_flag_on_without_header_still_redirects(monkeypatch):
    monkeypatch.setitem(kraken.CONFIG, "trust_auth_header", True)
    client = make_client()

    r = client.get("/")
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/login")

    r = client.get("/login")
    assert r.status_code == 200
    assert b"password" in r.data.lower()


def test_flag_on_with_empty_header_still_redirects(monkeypatch):
    monkeypatch.setitem(kraken.CONFIG, "trust_auth_header", True)
    client = make_client()

    r = client.get("/", headers={HEADER: "   "})
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/login")


def test_flag_absent_ignores_header(monkeypatch):
    monkeypatch.delitem(kraken.CONFIG, "trust_auth_header", raising=False)
    client = make_client()

    r = client.get("/", headers={HEADER: "alice"})
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/login")
    with client.session_transaction() as s:
        assert not s.get("authed")
        assert "user" not in s


def test_flag_false_ignores_header(monkeypatch):
    monkeypatch.setitem(kraken.CONFIG, "trust_auth_header", False)
    client = make_client()

    r = client.get("/", headers={HEADER: "alice"})
    assert r.status_code == 302
    assert r.headers["Location"].endswith("/login")
