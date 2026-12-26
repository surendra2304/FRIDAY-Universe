"""Synthetic ASGI regressions: private history/export never trust keyless legacy sessions."""
from fastapi.testclient import TestClient
import pytest
from friday.api import server

KEY = "synthetic-owner-history-key"
HISTORY = "/api/v1/conversation/history"
EXPORT = "/api/v1/conversation/export"


@pytest.fixture
def private_client(monkeypatch):
    monkeypatch.setattr(server, "_control_secret", lambda: KEY)
    entries = list(server._conversation_history)
    server._conversation_history.clear()
    server._conversation_history.append(server.ConversationEntry(
        id="fixture-only", timestamp="2026-12-01T10:00:00+00:00",
        user_input="synthetic private history fixture",
        friday_reply="synthetic reply", input_type="text", status="success",
        agents_involved=["friday"], metadata={"fixture": True},
    ))
    calls = []
    async def hydrate():
        calls.append("hydrate")
    monkeypatch.setattr(server, "_ensure_history_hydrated", hydrate)
    try:
        yield TestClient(server.app, raise_server_exceptions=False), calls
    finally:
        server._conversation_history.clear()
        server._conversation_history.extend(entries)


@pytest.mark.parametrize("path", [HISTORY, EXPORT, EXPORT+"?format=markdown"])
def test_denied_before_hydration_even_locally(private_client, path):
    client, calls = private_client
    token, _ = server._mint_control_token(KEY)
    cases = [
        {}, {"Origin":"http://testserver"}, {"X-Forwarded-For":"127.0.0.1"},
        {"X-FRIDAY-API-Key":"bad"}, {"Authorization":"Bearer bad"},
        {"X-FRIDAY-Control-Token":token}, {"Cookie":"friday_control_token="+token},
        {"X-FRIDAY-Control-Token":"fcs1.0.invalid"},
    ]
    for headers in cases:
        res = client.get(path, headers=headers)
        assert res.status_code == 401, (headers.keys(), res.status_code)
        assert "synthetic private history fixture" not in res.text
        assert "no-store" in res.headers.get("cache-control", "")
    assert not calls


def test_origin_bad_and_unconfigured_do_not_read(private_client, monkeypatch):
    client, calls = private_client
    assert client.get(HISTORY, headers={"Origin":"https://foreign.invalid","X-FRIDAY-API-Key":KEY}).status_code == 403
    monkeypatch.setattr(server, "_control_secret", lambda: "")
    assert client.get(EXPORT, headers={"X-FRIDAY-API-Key":KEY}).status_code == 503
    assert not calls


def test_owner_key_can_restore_export_and_rotation(private_client, monkeypatch):
    client, calls = private_client
    h = {"X-FRIDAY-API-Key":KEY}
    r = client.get(HISTORY, headers=h)
    assert r.status_code == 200, r.text
    assert r.json()["entries"][0]["id"] == "fixture-only"
    assert "no-store" in r.headers["cache-control"]
    r = client.get(EXPORT, headers={"Authorization":"Bearer "+KEY})
    assert r.status_code == 200
    assert r.json()["entries"][0]["id"] == "fixture-only"
    assert "no-store" in r.headers["cache-control"] and "attachment" in r.headers["content-disposition"]
    r = client.get(EXPORT+"?format=markdown", headers=h)
    assert r.status_code == 200 and "synthetic private history fixture" in r.text
    assert "no-store" in r.headers["cache-control"]
    assert len(calls) == 3
    server._conversation_history.clear()
    r = client.get(EXPORT+"?format=markdown", headers=h)
    assert r.status_code == 200 and "Total Entries: 0" in r.text
    monkeypatch.setattr(server, "_control_secret", lambda: "rotated-synthetic-owner-key")
    assert client.get(HISTORY, headers=h).status_code == 401
    assert len(calls) == 4
