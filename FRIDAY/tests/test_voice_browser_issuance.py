"""Browser voice issuance uses independent one-use credentials, never text/general control."""
from types import SimpleNamespace
from unittest.mock import patch
import sys

import pytest
from fastapi.testclient import TestClient

from friday.voice.voice_issuance import (
    VoiceIssuanceRegistry, VoiceIssuanceDenied, VOICE_ISSUE_AUDIENCE,
)
from friday.voice.owner_session import VoiceOwnerSessionRegistry, verify_owner_session_metadata

OWNER = "synthetic-owner-key-0123456789-abcd"
KEY = "synthetic-voice-signing-0123456789-abcd"
ORIGIN = "https://fixture.invalid"


def test_scope_session_binding_expiry_revoke_single_use():
    registry = VoiceIssuanceRegistry()
    with pytest.raises(VoiceIssuanceDenied):
        registry.issue(explicit_owner_verified=False, now=100)
    first = registry.issue(explicit_owner_verified=True, now=100)
    second = registry.issue(explicit_owner_verified=True, now=100)
    assert first["voice_control_session"] != second["voice_control_session"]
    for control, audience in [(second["voice_control_session"], VOICE_ISSUE_AUDIENCE),
                              (first["voice_control_session"], "/api/chat")]:
        with pytest.raises(VoiceIssuanceDenied):
            registry.consume(first["token"], control, audience=audience, now=101)
    registry.consume(first["token"], first["voice_control_session"], audience=VOICE_ISSUE_AUDIENCE, now=102)
    with pytest.raises(VoiceIssuanceDenied):
        registry.consume(first["token"], first["voice_control_session"], audience=VOICE_ISSUE_AUDIENCE, now=102)
    registry.revoke(second["token"], second["voice_control_session"], now=103)
    with pytest.raises(VoiceIssuanceDenied):
        registry.consume(second["token"], second["voice_control_session"], audience=VOICE_ISSUE_AUDIENCE, now=104)
    expired = registry.issue(explicit_owner_verified=True, now=100)
    with pytest.raises(VoiceIssuanceDenied):
        registry.consume(expired["token"], expired["voice_control_session"], audience=VOICE_ISSUE_AUDIENCE, now=130)


def test_actual_browser_endpoints_default_off_explicit_exchange_and_one_use():
    from friday.api import server
    from friday.voice import voice_issuance as tickets, owner_session
    ticket_registry = VoiceIssuanceRegistry()
    room_registry = VoiceOwnerSessionRegistry()
    built = []

    class Builder:
        def __init__(self, *args): self.metadata = None; built.append(self)
        def with_identity(self, x): self.identity = x; return self
        def with_name(self, x): return self
        def with_ttl(self, x): self.ttl = x; return self
        def with_grants(self, x): self.grants = x; return self
        def with_metadata(self, x): self.metadata = x; return self
        def with_room_config(self, x): return self
        def to_jwt(self): return "fixture-jwt"

    fake = SimpleNamespace(api=SimpleNamespace(
        AccessToken=Builder, VideoGrants=lambda **kw: kw,
        RoomConfiguration=lambda **kw: kw, RoomAgentDispatch=lambda **kw: kw))
    env = {"LIVEKIT_API_KEY": "fixture", "LIVEKIT_API_SECRET": "fixture",
           "LIVEKIT_URL": "wss://fixture.invalid", "FRIDAY_VOICE_BRIDGE_SIGNING_KEY": KEY,
           "FRIDAY_OWNER_VOICE_ISSUANCE_ENABLED": "0"}
    with patch.dict(sys.modules, {"livekit": fake}), patch.dict("os.environ", env), \
         patch.object(tickets, "voice_issuance", ticket_registry), \
         patch.object(owner_session, "voice_owner_sessions", room_registry), \
         patch.object(server, "_control_secret", return_value=OWNER), \
         patch.object(server, "_control_secret_is_usable", return_value=True), \
         patch.object(server, "_origin_allowed", return_value=True):
        client = TestClient(server.app, client=("127.0.0.1", 50000), headers={"origin": ORIGIN})
        explicit = {"x-friday-api-key": OWNER}
        assert client.post("/api/livekit/owner-issuance", headers=explicit).status_code == 503
        with patch.dict("os.environ", {"FRIDAY_OWNER_VOICE_ISSUANCE_ENABLED": "1"}):
            for headers in ({}, {"x-friday-control-token": "legacy"}, {"x-friday-owner-read-token": "text"}):
                assert client.post("/api/livekit/owner-issuance", headers=headers).status_code == 401
            anonymous = client.get("/api/livekit/token?room=friday-test&identity=owner-test")
            assert anonymous.status_code == 200 and anonymous.json()["owner_binding_status"] == "anonymous"
            assert built[-1].metadata is None
            first = client.post("/api/livekit/owner-issuance", headers=explicit)
            second = client.post("/api/livekit/owner-issuance", headers=explicit)
            assert first.status_code == second.status_code == 200
            assert "no-store" in first.headers["cache-control"]
            ticket = first.json()
            other = second.json()
            assert ticket["audience"] == VOICE_ISSUE_AUDIENCE
            assert ticket["voice_control_session"] != other["voice_control_session"]
            def headers(t, control=None):
                return {"x-friday-voice-issuance": t["token"],
                        "x-friday-voice-control-session": control or t["voice_control_session"]}
            wrong = client.post("/api/livekit/owner-token", headers=headers(ticket, other["voice_control_session"]))
            assert wrong.status_code == 401
            mixed = client.post("/api/livekit/owner-token", headers={**headers(ticket), "x-friday-owner-read-token": "text"})
            assert mixed.status_code == 403
            assert client.post("/api/livekit/owner-token", headers={"x-friday-api-key": OWNER}).status_code == 403
            good = client.post("/api/livekit/owner-token", headers=headers(ticket),
                               json={"room":"friday-forged","identity":"owner-forged"})
            assert good.status_code == 200
            room = good.json()
            assert room["owner_binding_status"] == "issued"
            assert room["room"] != "friday-forged" and room["identity"] != "owner-forged"
            assert built[-1].grants["can_update_own_metadata"] is False
            verify_owner_session_metadata(KEY, built[-1].metadata, room=room["room"], identity=room["identity"])
            assert client.post("/api/livekit/owner-token", headers=headers(ticket)).status_code == 401
            assert client.delete("/api/livekit/owner-issuance", headers=headers(other)).json()["revoked"] is True
            assert client.post("/api/livekit/owner-token", headers=headers(other)).status_code == 401
            expired = ticket_registry.issue(explicit_owner_verified=True, now=1)
            assert client.post("/api/livekit/owner-token", headers=headers(expired)).status_code == 401
            assert client.get("/api/livekit/token", params={"room":room["room"],"identity":room["identity"]}).status_code == 403
