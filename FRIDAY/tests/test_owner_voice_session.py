"""Owner voice binding regressions, entirely offline (no LiveKit server or provider)."""
from __future__ import annotations

import json
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient
from friday.voice.owner_session import (
    VoiceOwnerSessionRegistry, VoiceOwnerDenied, make_voice_bridge_assertion,
    verify_owner_session_metadata, owner_voice_binding,
)

KEY = "synthetic-voice-key-0123456789-abcd"
OWNER = "synthetic-owner-key-0123456789-abcd"
NOW = 1_800_000_000
MESSAGE = "what is the balance of my paper wallet"


def issue(registry, now=None):
    args = {"now": now} if now is not None else {}
    return registry.issue(KEY, owner_key_verified=True, **args)


def assertion(session, *, message=MESSAGE, participant_sid="PA_fixture", now=None, operation="chat"):
    args = {"now": now} if now is not None else {}
    return make_voice_bridge_assertion(
        KEY, session["metadata"], room=session["room"], identity=session["identity"],
        participant_sid=participant_sid, message=message, operation=operation, **args,
    )


class TestOwnerVoiceSession(unittest.TestCase):
    def test_missing_wrong_room_identity_expiry_and_forged_signature(self):
        registry = VoiceOwnerSessionRegistry()
        with self.assertRaises(VoiceOwnerDenied):
            registry.issue(KEY, owner_key_verified=False, now=NOW)
        session = issue(registry, NOW)
        self.assertTrue(registry.is_private_room(session["room"]))
        self.assertEqual(session["room"].removeprefix("friday-"), session["identity"].removeprefix("owner-"))
        for metadata, room, identity, now in [
            ("", session["room"], session["identity"], NOW),
            (session["metadata"], "friday-wrong", session["identity"], NOW),
            (session["metadata"], session["room"], "owner-forged", NOW),
            (session["metadata"], session["room"], session["identity"], NOW + 300),
            (session["metadata"].replace("friday-owner-room-v1.", "forged."), session["room"], session["identity"], NOW),
        ]:
            with self.subTest(room=room, identity=identity, now=now), self.assertRaises(VoiceOwnerDenied):
                verify_owner_session_metadata(KEY, metadata, room=room, identity=identity, now=now)

    def test_turn_exact_message_single_use_and_sid_binding(self):
        registry = VoiceOwnerSessionRegistry()
        session = issue(registry, NOW)
        proof = assertion(session, now=NOW)
        with self.assertRaises(VoiceOwnerDenied):
            registry.consume(KEY, proof, message="open another app", now=NOW)
        accepted = registry.consume(KEY, proof, message=MESSAGE, now=NOW)
        self.assertEqual(accepted.identity, session["identity"])
        self.assertEqual(accepted.participant_sid, "PA_fixture")
        with self.assertRaises(VoiceOwnerDenied):
            registry.consume(KEY, proof, message=MESSAGE, now=NOW)
        with self.assertRaises(VoiceOwnerDenied):
            registry.consume(KEY, assertion(session, participant_sid="PA_replacement", now=NOW), message=MESSAGE, now=NOW)
        second = registry.consume(KEY, assertion(session, now=NOW), message=MESSAGE, now=NOW)
        self.assertEqual(second.session_id, accepted.session_id)

    def test_expired_turn_revoked_room_and_cross_purpose_proof(self):
        registry = VoiceOwnerSessionRegistry()
        session = issue(registry, NOW)
        proof = assertion(session, now=NOW)
        with self.assertRaises(VoiceOwnerDenied):
            registry.consume(KEY, proof, message=MESSAGE, now=NOW + 16)
        revoke = assertion(session, message="revoke voice owner session", operation="revoke", now=NOW)
        with self.assertRaises(VoiceOwnerDenied):
            registry.consume(KEY, revoke, message="revoke voice owner session", operation="chat", now=NOW)
        bound = registry.consume(KEY, revoke, message="revoke voice owner session", operation="revoke", now=NOW)
        self.assertTrue(registry.revoke(bound.session_id))
        with self.assertRaises(VoiceOwnerDenied):
            registry.consume(KEY, assertion(session, now=NOW), message=MESSAGE, now=NOW)
        self.assertTrue(registry.is_private_room(session["room"]))

    def test_valid_signature_without_issuer_session_never_grants_authority(self):
        session = issue(VoiceOwnerSessionRegistry(), NOW)
        with self.assertRaises(VoiceOwnerDenied):
            VoiceOwnerSessionRegistry().consume(KEY, assertion(session, now=NOW), message=MESSAGE, now=NOW)

    def test_wrong_signing_key_and_tampered_proof_denied(self):
        registry = VoiceOwnerSessionRegistry()
        session = issue(registry, NOW)
        proof = assertion(session, now=NOW)
        for key, signed in [(KEY + "-wrong", proof), (KEY, proof[:-1] + ("a" if proof[-1] != "a" else "b"))]:
            with self.assertRaises(VoiceOwnerDenied):
                registry.consume(key, signed, message=MESSAGE, now=NOW)


class TestActualVoiceHTTP(unittest.TestCase):
    def test_actual_endpoint_missing_replay_revocation_and_authorized_binding(self):
        from friday.api import server
        from friday.voice import owner_session
        registry = VoiceOwnerSessionRegistry()
        session = issue(registry)
        control = server._require_control_access
        server.app.dependency_overrides[control] = lambda: None
        calls = []
        async def read(message, request):
            calls.append(owner_voice_binding.get())
            return {"reply": "fixture", "metadata": {"success": True, "action_authorized": False}}
        try:
            with patch.object(owner_session, "voice_owner_sessions", registry), \
                 patch.object(server, "_voice_owner_signing_key", return_value=KEY), \
                 patch.object(server, "_execute_signed_voice_read", side_effect=read), \
                 patch.object(server, "chat_endpoint", side_effect=AssertionError("signed read must not dispatch generic chat")):
                client = TestClient(server.app, client=("127.0.0.1", 50000), headers={"origin": "http://127.0.0.1:10000"})
                # A caller-supplied owner-looking identity is never authorization.
                response = client.post("/api/voice/chat", headers={"x-friday-voice-identity": "owner"}, json={"message": MESSAGE})
                self.assertEqual(response.status_code, 401)
                self.assertEqual(calls, [])
                denied_device = client.post("/api/voice/chat", json={"message": "open YouTube on my laptop"})
                self.assertEqual(denied_device.status_code, 401)
                forged = client.post("/api/voice/chat", headers={"x-friday-voice-proof": "owner-forged"}, json={"message": MESSAGE})
                self.assertEqual(forged.status_code, 401)
                import time
                old = int(time.time()) - 600
                expired = issue(registry, old)
                expired_proof = assertion(expired, now=old)
                expired_response = client.post("/api/voice/chat", headers={"x-friday-voice-proof": expired_proof}, json={"message": MESSAGE})
                self.assertEqual(expired_response.status_code, 401)
                proof = assertion(session)
                wrong = client.post("/api/voice/chat", headers={"x-friday-voice-proof": proof}, json={"message": "different"})
                self.assertEqual(wrong.status_code, 401)
                good = client.post("/api/voice/chat", headers={"x-friday-voice-proof": proof}, json={"message": MESSAGE})
                self.assertEqual(good.status_code, 200)
                self.assertEqual(len(calls), 1)
                self.assertEqual(calls[0].room, session["room"])
                self.assertEqual(calls[0].participant_sid, "PA_fixture")
                replay = client.post("/api/voice/chat", headers={"x-friday-voice-proof": proof}, json={"message": MESSAGE})
                self.assertEqual(replay.status_code, 401)
                revoke = assertion(session, message="revoke voice owner session", operation="revoke")
                response = client.post("/api/voice/session/revoke", headers={"x-friday-voice-proof": revoke})
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.json()["revoked"])
                after = client.post("/api/voice/chat", headers={"x-friday-voice-proof": assertion(session)}, json={"message": MESSAGE})
                self.assertEqual(after.status_code, 401)
                self.assertEqual(len(calls), 1)
                self.assertIsNone(owner_voice_binding.get())
        finally:
            server.app.dependency_overrides.pop(control, None)

    def test_explicit_key_only_tokens_are_private_and_metadata_immutable(self):
        import sys
        from friday.api import server
        from friday.voice import owner_session
        registry = VoiceOwnerSessionRegistry()
        built = []
        class Builder:
            def __init__(self, *args): self.metadata = None; built.append(self)
            def with_identity(self, x): self.identity = x; return self
            def with_name(self, x): return self
            def with_ttl(self, x): self.ttl = x; return self
            def with_grants(self, x): self.grants = x; return self
            def with_metadata(self, x): self.metadata = x; return self
            def with_room_config(self, x): return self
            def to_jwt(self): return "synthetic-token"
        fake_api = SimpleNamespace(
            AccessToken=Builder, VideoGrants=lambda **kw: kw,
            RoomConfiguration=lambda **kw: kw, RoomAgentDispatch=lambda **kw: kw,
        )
        fake_livekit = SimpleNamespace(api=fake_api)
        env = {"LIVEKIT_API_KEY": "synthetic", "LIVEKIT_API_SECRET": "synthetic",
               "LIVEKIT_URL": "wss://fixture.invalid", "FRIDAY_VOICE_BRIDGE_SIGNING_KEY": KEY,
               "FRIDAY_OWNER_VOICE_ISSUANCE_ENABLED": "1"}
        with patch.dict(sys.modules, {"livekit": fake_livekit}), patch.dict("os.environ", env), \
             patch.object(owner_session, "voice_owner_sessions", registry), \
             patch.object(server, "_control_secret", return_value=OWNER), \
             patch.object(server, "_control_secret_is_usable", return_value=True), \
             patch.object(server, "_origin_allowed", return_value=True):
            client = TestClient(server.app, client=("127.0.0.1", 50000), headers={"origin": "http://127.0.0.1:10000"})
            anonymous = client.get("/api/livekit/token?room=friday&identity=owner-forged")
            self.assertEqual(anonymous.status_code, 200)
            self.assertEqual(anonymous.json()["owner_binding_status"], "anonymous")
            self.assertIsNone(built[-1].metadata)
            legacy = client.get("/api/livekit/token?room=friday&identity=owner-forged", headers={"x-friday-control-token": "legacy"})
            self.assertEqual(legacy.json()["owner_binding_status"], "anonymous")
            owned = client.get("/api/livekit/token?room=friday&identity=owner-forged", headers={"x-friday-api-key": OWNER})
            self.assertEqual(owned.status_code, 200)
            data = owned.json()
            self.assertEqual(data["owner_binding_status"], "issued")
            self.assertIn("no-store", owned.headers["cache-control"])
            self.assertNotEqual(data["room"], "friday")
            self.assertNotEqual(data["identity"], "owner-forged")
            self.assertFalse(built[-1].grants["can_update_own_metadata"])
            verify_owner_session_metadata(KEY, built[-1].metadata, room=data["room"], identity=data["identity"])
            bad_room = client.get("/api/livekit/token", params={"room": data["room"], "identity": data["identity"]})
            self.assertEqual(bad_room.status_code, 403)
            denied = client.delete("/api/livekit/owner-session/" + data["owner_session_id"])
            self.assertEqual(denied.status_code, 401)
            revoked = client.delete("/api/livekit/owner-session/" + data["owner_session_id"], headers={"x-friday-api-key": OWNER})
            self.assertTrue(revoked.json()["revoked"])

    def test_verified_voice_clarifies_unnamed_request_and_reads_named_telugu(self):
        import httpx
        from friday.api import server
        from friday.agent import specialist_result_reads
        from friday.voice import owner_session
        registry = VoiceOwnerSessionRegistry()
        session = issue(registry)
        calls = []
        real = httpx.AsyncClient
        def handler(req):
            calls.append((req.method, req.url.path))
            return httpx.Response(404, json={})
        model_calls = []
        class Model:
            def generate(self, messages, tools):
                assert tools == []
                model_calls.append(messages)
                assert owner_voice_binding.get() is not None
                return SimpleNamespace(content=json.dumps({"disposition":"read","operations":[
                    {"capability_id":"stratex.demo_snapshot","arguments":{}}]}), tool_calls=[])
        control = server._require_control_access
        server.app.dependency_overrides[control] = lambda: None
        try:
            with patch.object(owner_session, "voice_owner_sessions", registry), \
                 patch.object(server, "_voice_owner_signing_key", return_value=KEY), \
                 patch.object(server, "_begin_conversation_entry", AsyncMock(return_value=SimpleNamespace(id="fixture"))), \
                 patch.object(server, "_finalize_conversation_entry", AsyncMock()), \
                 patch.object(server, "agent", SimpleNamespace(llm=Model())), \
                 patch.object(server, "fleet_client", SimpleNamespace(stratex_url="https://stratex.invalid", stratex_key="fixture")), \
                 patch.object(specialist_result_reads.httpx, "AsyncClient", side_effect=lambda **kw: real(transport=httpx.MockTransport(handler), **kw)):
                client = TestClient(server.app, client=("127.0.0.1", 50000), headers={"origin": "http://127.0.0.1:10000"})
                ambiguous = client.post("/api/voice/chat", headers={"x-friday-voice-proof": assertion(session)}, json={"message": MESSAGE})
                self.assertEqual(ambiguous.status_code, 200, ambiguous.text)
                self.assertEqual(ambiguous.json()["metadata"]["semantic_disposition"], "clarify")
                self.assertEqual(calls, [])
                self.assertEqual(model_calls, [])
                named = "స్ట్రాటెక్స్ డెమో బ్యాలెన్స్ ఎంత?"
                response = client.post("/api/voice/chat", headers={"x-friday-voice-proof": assertion(session, message=named)}, json={"message": named})
            self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual(len(model_calls), 1)
            self.assertEqual(calls, [("GET", "/v1/friday/supervision/demo-snapshot")])
            self.assertEqual(response.json()["metadata"]["semantic_disposition"], "read")
            self.assertFalse(response.json()["metadata"]["action_authorized"])
            self.assertIn("HTTP 404", response.json()["reply"])
            self.assertIsNone(owner_voice_binding.get())
        finally:
            server.app.dependency_overrides.pop(control, None)

    def test_signed_voice_session_does_not_bypass_exact_private_history_key(self):
        from friday.api import server
        from friday.voice import owner_session
        registry = VoiceOwnerSessionRegistry()
        session = issue(registry)
        control = server._require_control_access
        server.app.dependency_overrides[control] = lambda: None
        message = "What was my immediately previous message in this chat? Quote it exactly."
        try:
            with patch.object(owner_session, "voice_owner_sessions", registry), \
                 patch.object(server, "_voice_owner_signing_key", return_value=KEY), \
                 patch.object(server, "_control_secret", return_value=OWNER), \
                 patch.object(server, "_control_secret_is_usable", return_value=True), \
                 patch.object(server, "_origin_allowed", return_value=True), \
                 patch.object(server, "_begin_conversation_entry", side_effect=AssertionError("history key absent; no dispatch")):
                response = TestClient(server.app, client=("127.0.0.1", 50000), headers={"origin": "http://127.0.0.1:10000"}).post("/api/voice/chat", headers={
                    "x-friday-voice-proof": assertion(session, message=message)}, json={"message": message})
            self.assertEqual(response.status_code, 401)
            self.assertIsNone(owner_voice_binding.get())
        finally:
            server.app.dependency_overrides.pop(control, None)

    def test_dedicated_proof_works_under_hardened_loopback_without_generic_authority(self):
        from friday.api import server
        from friday.voice import owner_session
        registry = VoiceOwnerSessionRegistry()
        session = issue(registry)
        seen = []
        async def read(message, request):
            seen.append(owner_voice_binding.get())
            return {"reply": "fixture", "metadata": {"success": True, "action_authorized": False}}
        local = {"client": ("127.0.0.1", 50000), "headers": {"origin": "http://127.0.0.1:10000"}}
        with patch.object(owner_session, "voice_owner_sessions", registry), \
             patch.object(server, "_voice_owner_signing_key", return_value=KEY), \
             patch.object(server, "_control_secret", return_value=OWNER), \
             patch.object(server, "_live_settings", return_value=SimpleNamespace(require_api_key_on_loopback=True)), \
             patch.object(server, "_origin_allowed", return_value=True), \
             patch.object(server, "_execute_signed_voice_read", side_effect=read), \
                 patch.object(server, "chat_endpoint", side_effect=AssertionError("signed read must not dispatch generic chat")):
            client = TestClient(server.app, **local)
            proof = assertion(session)
            for headers in (
                {"x-friday-voice-proof": proof, "origin": "https://untrusted.invalid"},
                {"x-friday-voice-proof": proof, "x-friday-control-token": "legacy"},
                {"x-friday-voice-proof": proof, "x-friday-owner-read-token": "read"},
                {"x-friday-voice-proof": proof, "x-friday-api-key": OWNER},
                {"x-friday-voice-proof": proof, "authorization": "Bearer " + OWNER},
            ):
                response = client.post("/api/voice/chat", headers=headers, json={"message": MESSAGE})
                self.assertEqual(response.status_code, 403)
            remote = TestClient(server.app, client=("192.0.2.1", 50000), headers=local["headers"])
            response = remote.post("/api/voice/chat", headers={"x-friday-voice-proof": proof},
                                   json={"message": MESSAGE})
            self.assertEqual(response.status_code, 403)
            self.assertEqual(seen, [])
            missing = client.post("/api/voice/chat", json={"message": MESSAGE})
            self.assertEqual(missing.status_code, 401)
            wrong = client.post("/api/voice/chat", headers={"x-friday-voice-proof": proof},
                                  json={"message": "different"})
            self.assertEqual(wrong.status_code, 401)
            good = client.post("/api/voice/chat", headers={"x-friday-voice-proof": proof},
                                 json={"message": MESSAGE})
            self.assertEqual(good.status_code, 200)
            self.assertEqual(len(seen), 1)
            self.assertEqual(seen[0].participant_sid, "PA_fixture")
            replay = client.post("/api/voice/chat", headers={"x-friday-voice-proof": proof},
                                   json={"message": MESSAGE})
            self.assertEqual(replay.status_code, 401)
            # A signed voice proof is not generic control or browser owner evidence.
            generic = client.post("/api/chat", headers={"x-friday-voice-proof": assertion(session)},
                                  json={"message": MESSAGE})
            self.assertEqual(generic.status_code, 401)
            revoke = assertion(session, message="revoke voice owner session", operation="revoke")
            rr = client.post("/api/voice/session/revoke", headers={"x-friday-voice-proof": revoke})
            self.assertEqual(rr.status_code, 200)
            self.assertTrue(rr.json()["revoked"])
            denied = client.post("/api/voice/chat", headers={"x-friday-voice-proof": assertion(session)},
                                 json={"message": MESSAGE})
            self.assertEqual(denied.status_code, 401)
            self.assertEqual(len(seen), 1)
            self.assertIsNone(owner_voice_binding.get())

    def test_default_off_api_rejects_preexisting_signed_turn_even_with_key_configured(self):
        from friday.api import server
        from friday.voice import owner_session
        registry = VoiceOwnerSessionRegistry()
        session = issue(registry)
        with patch.dict("os.environ", {"FRIDAY_OWNER_VOICE_ISSUANCE_ENABLED": "0",
                                       "FRIDAY_VOICE_BRIDGE_SIGNING_KEY": KEY}), \
             patch.object(owner_session, "voice_owner_sessions", registry), \
             patch.object(server, "_control_secret", return_value=OWNER), \
             patch.object(server, "chat_endpoint", side_effect=AssertionError("default-off must not dispatch")):
            client = TestClient(server.app, client=("127.0.0.1", 50000),
                                headers={"origin": "http://127.0.0.1:10000"})
            response = client.post("/api/voice/chat", headers={"x-friday-voice-proof": assertion(session)},
                                   json={"message": MESSAGE})
            self.assertEqual(response.status_code, 401)
            self.assertIsNone(owner_voice_binding.get())


if __name__ == "__main__":
    unittest.main()
