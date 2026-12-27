"""Offline tests for the actual RTC-bound worker transport, using synthetic metadata."""
import asyncio
import json
from types import SimpleNamespace

import httpx

from friday.voice.owner_session import VoiceOwnerSessionRegistry, VoiceOwnerDenied
from friday.voice.owner_voice_reader import OwnerVoiceReader

KEY = "synthetic-voice-key-0123456789-abcd"
NOW = 1_800_000_000
MESSAGE = "what is the balance of my paper wallet"
ANSWER = "Fixture: stored demo snapshot; not live market data."


def fixture(handler):
    registry = VoiceOwnerSessionRegistry()
    issued = registry.issue(KEY, owner_key_verified=True, now=NOW)
    peer = SimpleNamespace(identity=issued["identity"], sid="PA_fixture", metadata=issued["metadata"])
    room = SimpleNamespace(name=issued["room"], remote_participants={peer.identity: peer})
    session, wall, mono = object(), [NOW], [100.]
    closed = []
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler), follow_redirects=False)
    reader = OwnerVoiceReader(room, lambda: session, lambda: closed.append(True),
                              key=KEY, client=client, wall_clock=lambda: wall[0],
                              monotonic=lambda: mono[0])
    return reader, registry, peer, room, session, wall, mono, closed, client


def test_actual_transport_exact_signed_body_once_and_read_evidence():
    async def go():
        calls = []
        async def handler(req):
            assert req.url.path == "/api/voice/chat" and req.url.host == "127.0.0.1"
            assert "x-friday-api-key" not in req.headers
            body = json.loads(req.content)
            calls.append(registry.consume(KEY, req.headers["x-friday-voice-proof"],
                                          message=body["message"], now=NOW))
            return httpx.Response(200, json={"reply": ANSWER, "metadata": {
                "semantic_disposition": "read", "read_only": True, "action_authorized": False}})
        reader, registry, peer, room, session, wall, mono, closed, client = fixture(handler)
        try:
            assert "not verified" in await reader.execute(MESSAGE, session)
            reader.capture_final(MESSAGE, 1, session)
            assert "not verified" in await reader.execute("model rewrite", session)
            assert await reader.execute(MESSAGE, session) == ANSWER
            assert calls[0].participant_sid == peer.sid
            assert "not verified" in await reader.execute(MESSAGE, session)
            assert len(calls) == 1
            reader.capture_final(MESSAGE, 2, session)
            assert await reader.execute(MESSAGE, session) == ANSWER
            assert len(calls) == 2
        finally:
            reader.close()
            await client.aclose()
    asyncio.run(go())


def test_room_prefix_metadata_wrong_sid_multiple_participants_and_expiry_fail_closed():
    async def go(case):
        def handler(req):
            raise AssertionError("unverified sender dispatched")
        reader, registry, peer, room, session, wall, mono, closed, client = fixture(handler)
        try:
            if case == "metadata":
                peer.metadata = "{}"
            elif case == "room":
                room.name = "friday-fake"
            elif case == "identity":
                peer.identity = "owner-forged"
            elif case == "multiple":
                room.remote_participants["owner-other"] = object()
            elif case == "expired":
                wall[0] += 300
            elif case == "wrong-session":
                reader.capture_final(MESSAGE, 1, object())
                assert "not verified" in await reader.execute(MESSAGE, session)
                return
            elif case == "sid":
                reader.capture_final(MESSAGE, 1, session)
                peer.sid = "PA_replacement"
                assert "not verified" in await reader.execute(MESSAGE, session)
                return
            reader.capture_final(MESSAGE, 1, session)
            assert "not verified" in await reader.execute(MESSAGE, session)
        finally:
            reader.close()
            await client.aclose()
    for case in ("metadata", "room", "identity", "multiple", "expired", "wrong-session", "sid"):
        asyncio.run(go(case))


def test_room_membership_change_cancels_and_never_returns_late_private_answer():
    async def go():
        entered, released = asyncio.Event(), asyncio.Event()
        async def handler(req):
            entered.set()
            try:
                await released.wait()
            except asyncio.CancelledError:
                # An uncooperative transport's late return must still be denied.
                pass
            return httpx.Response(200, json={"reply": ANSWER, "metadata": {
                "semantic_disposition": "read", "read_only": True, "action_authorized": False}})
        reader, registry, peer, room, session, wall, mono, closed, client = fixture(handler)
        try:
            reader.capture_final(MESSAGE, 1, session)
            task = asyncio.create_task(reader.execute(MESSAGE, session))
            await entered.wait()
            room.remote_participants["new"] = object()
            reader.membership_changed()
            released.set()
            assert "not verified" in await task
            assert closed == [True]
            room.remote_participants.pop("new")
            reader.capture_final(MESSAGE, 2, session)
            assert "not verified" in await reader.execute(MESSAGE, session)
        finally:
            reader.close()
            await client.aclose()
    asyncio.run(go())


def test_no_action_legacy_route_redirect_retry_or_private_untyped_response():
    async def go(status, metadata):
        count = []
        def handler(req):
            count.append(req.url.path)
            return httpx.Response(status, json={"reply": ANSWER, "metadata": metadata},
                                  headers={"location":"http://other.invalid/api/chat"})
        reader, registry, peer, room, session, wall, mono, closed, client = fixture(handler)
        try:
            reader.capture_final(MESSAGE, 1, session)
            assert ANSWER != await reader.execute(MESSAGE, session)
            assert ANSWER != await reader.execute(MESSAGE, session)
            assert count == ["/api/voice/chat"]
        finally:
            reader.close()
            await client.aclose()
    for status, metadata in [(307, {}), (401, {}), (200, {"action_authorized":True}),
                             (200, {"read_only":True, "semantic_disposition":"action"})]:
        asyncio.run(go(status, metadata))


def test_new_final_and_expiry_cancel_without_reusing_old_result():
    async def go(expire):
        entered, released = asyncio.Event(), asyncio.Event()
        async def handler(req):
            entered.set()
            try:
                await released.wait()
            except asyncio.CancelledError:
                pass
            return httpx.Response(200, json={"reply": ANSWER, "metadata": {
                "semantic_disposition": "read", "read_only": True, "action_authorized": False}})
        reader, registry, peer, room, session, wall, mono, closed, client = fixture(handler)
        try:
            reader.capture_final(MESSAGE, 1, session)
            task = asyncio.create_task(reader.execute(MESSAGE, session))
            await entered.wait()
            if expire:
                wall[0] += 300
                await asyncio.sleep(0.25)
            else:
                reader.capture_final("different final", 2, session)
            released.set()
            assert ANSWER != await task
            if expire:
                assert closed == [True]
            else:
                assert closed == []
        finally:
            reader.close()
            await client.aclose()
    for expire in (True, False):
        asyncio.run(go(expire))


def test_real_sdk_tool_registration_without_provider():
    from friday.voice.owner_voice_reader import make_owner_read_tool
    assert make_owner_read_tool(object()) is not None


def test_explicit_empty_key_quarantine_even_with_valid_synthetic_metadata(monkeypatch):
    async def go():
        def handler(req):
            raise AssertionError("default-off private tool dispatched")
        original, registry, peer, room, session, wall, mono, closed, client = fixture(handler)
        # A configured key must not implicitly turn a quarantined worker on.
        monkeypatch.setenv("FRIDAY_VOICE_BRIDGE_SIGNING_KEY", KEY)
        reader = OwnerVoiceReader(room, lambda: session, lambda: closed.append(True),
                                  key="", client=client, wall_clock=lambda: wall[0],
                                  monotonic=lambda: mono[0])
        try:
            reader.capture_final(MESSAGE, 1, session)
            assert "not verified" in await reader.execute(MESSAGE, session)
            assert reader.bound is None and reader.final is None and not closed
        finally:
            reader.close()
            original.close()
            await client.aclose()
    asyncio.run(go())


def test_current_private_end_revoke_exact_room_operation_only_once():
    async def go():
        calls=[]
        def handler(req):
            assert req.url.path=="/api/voice/session/revoke"
            binding=registry.consume(KEY,req.headers["x-friday-voice-proof"],
                message="revoke voice owner session",operation="revoke",now=NOW)
            calls.append(binding)
            return httpx.Response(200,json={"revoked":registry.revoke(binding.session_id)})
        reader,registry,peer,room,session,wall,mono,closed,client=fixture(handler)
        try:
            reader.capture_final("bye",1,session)
            assert await reader.revoke_current_end(session) is True
            assert len(calls)==1 and calls[0].participant_sid==peer.sid
            # Once the caller's binding changes, do not attempt another revoke.
            peer.sid="PA_replacement"
            assert await reader.revoke_current_end(session) is False
            assert len(calls)==1
        finally:
            reader.close()
            await client.aclose()
    asyncio.run(go())


def test_public_or_unverified_private_end_does_not_make_revoke_request():
    async def go():
        def handler(req):raise AssertionError("unauthorized revoke")
        reader,registry,peer,room,session,wall,mono,closed,client=fixture(handler)
        try:
            assert await reader.revoke_current_end(session) is False
            peer.metadata="{}"
            reader.capture_final("bye",1,session)
            assert await reader.revoke_current_end(session) is False
            reader.room_name="friday-public"
            assert await reader.revoke_current_end(session) is None
        finally:
            reader.close()
            await client.aclose()
    asyncio.run(go())


def test_verified_current_signed_read_marker_no_result_text(caplog):
    from friday.voice.acceptance_metadata import signed_read_receipt_kind
    caplog.set_level("INFO")
    async def go():
        def handler(req):
            return httpx.Response(200,json={"reply":"PRIVATE FIXTURE 123456789","metadata":{
               "semantic_disposition":"read","read_only":True,"action_authorized":False,
               "success":True,"plan_validated":True,"confirmed_read_count":1,
               "agent_results":{"stratex.stored_aggregate":{
                    "confirmed":True,"partial_evidence":False,"method":"LOCAL_READ",
                    "source_receipt_verified":True,"request_attempted":False,"http_receipts":[],
                    "read_endpoints":["stratex.sealed_receipt_slot"],"automatic_retry":False,
               }}}})
        reader, registry, peer, room, session, wall, mono, closed, client = fixture(handler)
        try:
            reader.capture_final(MESSAGE,1,session)
            assert await reader.execute(MESSAGE,session)=="PRIVATE FIXTURE 123456789"
        finally:
            reader.close()
            await client.aclose()
    asyncio.run(go())
    messages=[r.getMessage() for r in caplog.records if r.getMessage().startswith("VOICE_ACCEPTANCE_WORKER")]
    assert messages==["VOICE_ACCEPTANCE_WORKER signed_result_delivered_to_current_session=stratex_stored_aggregate_confirmed"]
    assert all("PRIVATE" not in m and "123456789" not in m for m in messages)


def test_public_room_private_requests_get_safe_website_handoff_without_dispatch():
    async def go():
        calls = []
        def handler(req):
            calls.append(req.method)
            raise AssertionError("unverified public caller reached private endpoint")
        peer = SimpleNamespace(identity="public-fixture", sid="PA_public", metadata="{}")
        room = SimpleNamespace(name="friday-public-fixture", remote_participants={peer.identity: peer})
        session = object()
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler), follow_redirects=False) as client:
            reader = OwnerVoiceReader(room, lambda: session, lambda: None,
                                      key=KEY, client=client, wall_clock=lambda: NOW)
            try:
                for seq, request in enumerate(("Read my stored research summary",
                                               "Find my private project memories",
                                               "Show my recorded specialist task status"), 1):
                    reader.capture_final(request, seq, session)
                    response = await reader.execute(request, session)
                    assert "not verified" in response
                    assert "Start private line" in response
                    assert "owner-key field" in response
                    assert "Never say your key aloud or send it in chat" in response
                    assert KEY not in response and request not in response
                    assert reader.bound is None and reader.used_seq == 0
                assert calls == []
            finally:
                reader.close()
    asyncio.run(go())


def _native_transcript_handler(reader, session, room):
    """Run the exact installed worker callback body with no RTC/provider."""
    import ast
    import logging
    import time
    from pathlib import Path

    source = (Path(__file__).resolve().parents[1] / "src/friday/voice/livekit_worker.py").read_text()
    tree = ast.parse(source)
    callback = next(n for n in ast.walk(tree)
                    if isinstance(n, ast.FunctionDef) and n.name == "_on_user_transcribed")
    callback.decorator_list = []
    wrapper = ast.parse("def bind():\n    user_transcript_publish_tail = None\n    return _on_user_transcribed\n")
    wrapper.body[0].body.insert(1, callback)
    namespace = dict(
        asyncio=asyncio, time=time, logger=logging.getLogger(__name__),
        sess=session, owner_reader=reader, live={"session": session}, turn={},
        input_watch={}, greeting_state={}, finalized_control_items={},
        ctx=SimpleNamespace(room=room), fragment_watch={},
        _correct_fleet_terms=lambda text: text,
        _fragment_user_final=lambda *args: [],
    )
    async def publish(*args):
        return None
    namespace["_publish_user_transcript_in_order"] = publish
    exec(compile(ast.fix_missing_locations(wrapper), "exact-worker-transcript-handler", "exec"), namespace)
    return namespace["bind"](), namespace

def _event(text, item, *, final):
    return SimpleNamespace(transcript=text, item_id=item, is_final=final)

def test_new_native_interim_retires_unconsumed_signed_read_and_recovers():
    async def go():
        calls = []
        def handler(req):
            body = json.loads(req.content)
            registry.consume(KEY, req.headers["x-friday-voice-proof"], message=body["message"], now=NOW)
            calls.append(body["message"])
            return httpx.Response(200, json={"reply": ANSWER, "metadata": {
                "semantic_disposition": "read", "read_only": True, "action_authorized": False}})
        reader, registry, peer, room, session, _, _, closed, client = fixture(handler)
        try:
            callback, namespace = _native_transcript_handler(reader, session, room)
            callback(_event(MESSAGE, "item-1", final=True))
            assert reader.final is not None
            callback(_event("wait", "item-2", final=False))
            assert "not verified" in await reader.execute(MESSAGE, session)
            assert calls == [] and closed == [] and not reader.invalidated
            newer = "Read my current stored inference catalogue"
            callback(_event(newer, "item-2", final=True))
            assert await reader.execute(newer, session) == ANSWER
            assert calls == [newer] and closed == []
        finally:
            reader.close()
            await client.aclose()
    asyncio.run(go())


def test_new_native_interim_denies_uncooperative_inflight_old_result():
    async def go():
        entered, released = asyncio.Event(), asyncio.Event()
        calls = []
        async def handler(req):
            body = json.loads(req.content)
            registry.consume(KEY, req.headers["x-friday-voice-proof"], message=body["message"], now=NOW)
            calls.append(body["message"])
            if len(calls) == 1:
                entered.set()
                try:
                    await released.wait()
                except asyncio.CancelledError:
                    pass
            return httpx.Response(200, json={"reply": ANSWER, "metadata": {
                "semantic_disposition": "read", "read_only": True, "action_authorized": False}})
        reader, registry, peer, room, session, _, _, closed, client = fixture(handler)
        try:
            callback, namespace = _native_transcript_handler(reader, session, room)
            callback(_event(MESSAGE, "item-1", final=True))
            task = asyncio.create_task(reader.execute(MESSAGE, session))
            await entered.wait()
            callback(_event("wait", "item-2", final=False))
            released.set()
            assert "not verified" in await task
            assert closed == [] and not reader.invalidated
            newer = "Read my current stored inference catalogue"
            callback(_event(newer, "item-2", final=True))
            assert await reader.execute(newer, session) == ANSWER
            assert calls == [MESSAGE, newer]
        finally:
            reader.close()
            await client.aclose()
    asyncio.run(go())


def test_late_interim_for_finalized_item_and_empty_interim_do_not_retire():
    async def go():
        calls = []
        def handler(req):
            body = json.loads(req.content)
            registry.consume(KEY, req.headers["x-friday-voice-proof"], message=body["message"], now=NOW)
            calls.append(body["message"])
            return httpx.Response(200, json={"reply": ANSWER, "metadata": {
                "semantic_disposition": "read", "read_only": True, "action_authorized": False}})
        reader, registry, peer, room, session, _, _, closed, client = fixture(handler)
        try:
            callback, namespace = _native_transcript_handler(reader, session, room)
            callback(_event(MESSAGE, "item-1", final=True))
            callback(_event("late", "item-1", final=False))
            callback(_event("   ", "item-2", final=False))
            assert await reader.execute(MESSAGE, session) == ANSWER
            assert calls == [MESSAGE] and closed == []
        finally:
            reader.close()
            await client.aclose()
    asyncio.run(go())


def test_replayed_old_final_after_new_interim_never_signs_unconsumed_or_consumed():
    async def go(consume_old):
        calls = []
        def handler(req):
            msg = json.loads(req.content)["message"]
            registry.consume(KEY, req.headers["x-friday-voice-proof"], message=msg, now=NOW)
            calls.append(msg)
            return httpx.Response(200, json={"reply": ANSWER, "metadata": {
                "semantic_disposition": "read", "read_only": True, "action_authorized": False}})
        reader, registry, peer, room, session, _, _, closed, client = fixture(handler)
        try:
            cb, ns = _native_transcript_handler(reader, session, room)
            cb(_event(MESSAGE, "old", final=True))
            if consume_old:
                assert await reader.execute(MESSAGE, session) == ANSWER
            cb(_event("wait", "new", final=False))
            cb(_event(" ", "new", final=False))
            cb(_event(MESSAGE, "old", final=True))
            assert "not verified" in await reader.execute(MESSAGE, session)
            assert len(calls) == int(consume_old)
            newer = "Read the stored inference catalogue"
            cb(_event(newer, "new", final=True))
            assert await reader.execute(newer, session) == ANSWER
            assert calls[-1] == newer and closed == []
        finally:
            reader.close()
            await client.aclose()
    for consume_old in (False, True):
        asyncio.run(go(consume_old))


def test_conflicting_stale_final_does_not_retire_newer_valid_turn():
    async def go():
        calls = []
        def handler(req):
            msg = json.loads(req.content)["message"]
            registry.consume(KEY, req.headers["x-friday-voice-proof"], message=msg, now=NOW)
            calls.append(msg)
            return httpx.Response(200, json={"reply": ANSWER, "metadata": {
                "semantic_disposition": "read", "read_only": True, "action_authorized": False}})
        reader, registry, peer, room, session, _, _, closed, client = fixture(handler)
        try:
            cb, ns = _native_transcript_handler(reader, session, room)
            cb(_event(MESSAGE, "old", final=True))
            cb(_event("wait", "new", final=False))
            newer = "Read the stored inference catalogue"
            cb(_event(newer, "new", final=True))
            current_control = ns["turn"]["last_control_turn"]
            cb(_event("Read different stored data", "old", final=True))
            assert ns["turn"]["last_control_turn"] == current_control
            assert "not verified" in await reader.execute("Read different stored data", session)
            assert await reader.execute(newer, session) == ANSWER
            assert calls == [newer] and closed == []
        finally:
            reader.close()
            await client.aclose()
    asyncio.run(go())


def test_conflicting_current_final_retires_matching_authority_only():
    async def go():
        calls = []
        def handler(req):
            calls.append(req.method)
            raise AssertionError("conflicting finalized item dispatched")
        reader, registry, peer, room, session, _, _, closed, client = fixture(handler)
        try:
            cb, ns = _native_transcript_handler(reader, session, room)
            cb(_event(MESSAGE, "same", final=True))
            cb(_event("conflicting final", "same", final=True))
            assert "last_control_turn" not in ns["turn"]
            assert "not verified" in await reader.execute(MESSAGE, session)
            assert "not verified" in await reader.execute("conflicting final", session)
            assert calls == [] and closed == []
        finally:
            reader.close()
            await client.aclose()
    asyncio.run(go())


def test_missing_sdk_item_id_cannot_authorize_signed_read():
    async def go():
        calls = []
        def handler(req):
            msg = json.loads(req.content)["message"]
            registry.consume(KEY, req.headers["x-friday-voice-proof"], message=msg, now=NOW)
            calls.append(msg)
            return httpx.Response(200, json={"reply": ANSWER, "metadata": {
                "semantic_disposition": "read", "read_only": True, "action_authorized": False}})
        reader, registry, peer, room, session, _, _, closed, client = fixture(handler)
        try:
            cb, ns = _native_transcript_handler(reader, session, room)
            for item in (None, "", " ", "x" * 257):
                cb(_event(MESSAGE, item, final=True))
                assert "not verified" in await reader.execute(MESSAGE, session)
            assert calls == [] and ns["turn"]["user_final_seq"] == 4
            cb(_event(MESSAGE, "valid", final=True))
            assert await reader.execute(MESSAGE, session) == ANSWER
            assert calls == [MESSAGE] and closed == []
        finally:
            reader.close()
            await client.aclose()
    asyncio.run(go())


def test_bounded_sdk_item_ledger_fails_closed_instead_of_evicting_old_ids():
    async def go():
        calls = []
        def handler(req):
            calls.append(req.method)
            return httpx.Response(200, json={"reply": ANSWER, "metadata": {
                "semantic_disposition": "read", "read_only": True, "action_authorized": False}})
        reader, registry, peer, room, session, _, _, closed, client = fixture(handler)
        try:
            cb, ns = _native_transcript_handler(reader, session, room)
            for i in range(128):
                cb(_event(MESSAGE, f"item-{i}", final=True))
            cb(_event("wait", "overflow", final=False))
            cb(_event(MESSAGE, "overflow", final=True))
            assert "not verified" in await reader.execute(MESSAGE, session)
            cb(_event(MESSAGE, "item-0", final=True))
            assert "not verified" in await reader.execute(MESSAGE, session)
            assert len(reader._sdk_finals) == 128 and reader._sdk_finals_exhausted
            assert ns["turn"]["user_final_seq"] == 130
            assert ns["turn"]["pending_text"] == MESSAGE
            assert ns["greeting_state"]["user_spoke"] is True
            assert calls == [] and closed == [] and not reader.invalidated
        finally:
            reader.close()
            await client.aclose()
    asyncio.run(go())


def test_sdk_item_reuse_on_rebuilt_session_never_grants_old_authority():
    async def go():
        calls = []
        def handler(req):
            msg = json.loads(req.content)["message"]
            registry.consume(KEY, req.headers["x-friday-voice-proof"], message=msg, now=NOW)
            calls.append(msg)
            return httpx.Response(200, json={"reply": ANSWER, "metadata": {
                "semantic_disposition": "read", "read_only": True, "action_authorized": False}})
        reader, registry, peer, room, session, _, _, closed, client = fixture(handler)
        try:
            first, ns = _native_transcript_handler(reader, session, room)
            first(_event(MESSAGE, "reused-item", final=True))
            replacement = object()
            reader.get_session = lambda: replacement
            ns["live"]["session"] = replacement
            second, ns2 = _native_transcript_handler(reader, replacement, room)
            ns2["turn"]["user_final_seq"] = ns["turn"]["user_final_seq"]
            second(_event(MESSAGE, "reused-item", final=True))
            assert "not verified" in await reader.execute(MESSAGE, replacement)
            newer = "Read the stored inference catalogue"
            second(_event(newer, "fresh-item", final=True))
            assert await reader.execute(newer, replacement) == ANSWER
            assert calls == [newer] and closed == []
        finally:
            reader.close()
            await client.aclose()
    asyncio.run(go())


def test_first_invalid_stable_item_is_tombstoned_before_late_valid_replay():
    async def go(invalid):
        calls = []
        def handler(req):
            msg = json.loads(req.content)["message"]
            registry.consume(KEY, req.headers["x-friday-voice-proof"], message=msg, now=NOW)
            calls.append(msg)
            return httpx.Response(200, json={"reply": ANSWER, "metadata": {
                "semantic_disposition": "read", "read_only": True, "action_authorized": False}})
        reader, registry, peer, room, session, _, _, closed, client = fixture(handler)
        try:
            cb, ns = _native_transcript_handler(reader, session, room)
            cb(_event(invalid, "invalid-first", final=True))
            cb(_event("wait", "new-item", final=False))
            cb(_event(MESSAGE, "invalid-first", final=True))
            assert "not verified" in await reader.execute(MESSAGE, session)
            assert calls == [] and ns["turn"]["user_final_seq"] == 2
            assert ns["turn"]["pending_text"] == MESSAGE
            newer = "Read the stored inference catalogue"
            cb(_event(newer, "new-item", final=True))
            assert await reader.execute(newer, session) == ANSWER
            assert calls == [newer] and closed == []
        finally:
            reader.close()
            await client.aclose()
    for invalid in ("", "  ", "x" * 6001):
        asyncio.run(go(invalid))


def test_late_invalid_known_item_conflict_preserves_newer_read_and_control():
    async def go(invalid):
        calls = []
        def handler(req):
            msg = json.loads(req.content)["message"]
            registry.consume(KEY, req.headers["x-friday-voice-proof"], message=msg, now=NOW)
            calls.append(msg)
            return httpx.Response(200, json={"reply": ANSWER, "metadata": {
                "semantic_disposition": "read", "read_only": True, "action_authorized": False}})
        reader, registry, peer, room, session, _, _, closed, client = fixture(handler)
        try:
            cb, ns = _native_transcript_handler(reader, session, room)
            cb(_event(MESSAGE, "old", final=True))
            cb(_event("wait", "new", final=False))
            newer = "Read the stored inference catalogue"
            cb(_event(newer, "new", final=True))
            current_control = ns["turn"]["last_control_turn"]
            cb(_event(invalid, "old", final=True))
            assert ns["turn"]["last_control_turn"] == current_control
            assert await reader.execute(newer, session) == ANSWER
            assert calls == [newer] and closed == []
        finally:
            reader.close()
            await client.aclose()
    for invalid in ("", "  ", "x" * 6001):
        asyncio.run(go(invalid))


def test_invalid_first_item_tombstone_survives_rebuilt_session():
    async def go(invalid):
        calls = []
        def handler(req):
            msg = json.loads(req.content)["message"]
            registry.consume(KEY, req.headers["x-friday-voice-proof"], message=msg, now=NOW)
            calls.append(msg)
            return httpx.Response(200, json={"reply": ANSWER, "metadata": {
                "semantic_disposition": "read", "read_only": True, "action_authorized": False}})
        reader, registry, peer, room, session, _, _, closed, client = fixture(handler)
        try:
            first, ns = _native_transcript_handler(reader, session, room)
            first(_event(invalid, "invalid-reused", final=True))
            replacement = object()
            reader.get_session = lambda: replacement
            ns["live"]["session"] = replacement
            second, ns2 = _native_transcript_handler(reader, replacement, room)
            ns2["turn"]["user_final_seq"] = ns["turn"]["user_final_seq"]
            second(_event(MESSAGE, "invalid-reused", final=True))
            assert "not verified" in await reader.execute(MESSAGE, replacement)
            assert calls == []
            second(_event(MESSAGE, "fresh", final=True))
            assert await reader.execute(MESSAGE, replacement) == ANSWER
            assert calls == [MESSAGE] and closed == []
        finally:
            reader.close()
            await client.aclose()
    for invalid in ("", "x" * 6001):
        asyncio.run(go(invalid))


def test_invalid_first_tombstones_count_toward_cap_and_native_turns_continue():
    async def go():
        calls = []
        def handler(req):
            msg = json.loads(req.content)["message"]
            registry.consume(KEY, req.headers["x-friday-voice-proof"], message=msg, now=NOW)
            calls.append(msg)
            return httpx.Response(200, json={"reply": ANSWER, "metadata": {
                "semantic_disposition": "read", "read_only": True, "action_authorized": False}})
        reader, registry, peer, room, session, _, _, closed, client = fixture(handler)
        try:
            cb, ns = _native_transcript_handler(reader, session, room)
            for i in range(127):
                cb(_event("", f"invalid-{i}", final=True))
            cb(_event(MESSAGE, "valid-128", final=True))
            assert await reader.execute(MESSAGE, session) == ANSWER
            cb(_event(" ", "invalid-129", final=True))
            cb(_event(MESSAGE, "invalid-0", final=True))
            cb(_event(MESSAGE, "fresh-130", final=True))
            assert "not verified" in await reader.execute(MESSAGE, session)
            assert len(reader._sdk_finals) == 128 and reader._sdk_finals_exhausted
            assert calls == [MESSAGE] and ns["turn"]["user_final_seq"] == 131
            assert ns["turn"]["pending_text"] == MESSAGE and ns["greeting_state"]["user_spoke"]
            assert closed == [] and not reader.invalidated
        finally:
            reader.close()
            await client.aclose()
    asyncio.run(go())


def _memora_owner_search_receipt():
    return {
        "semantic_disposition": "read", "read_only": True, "action_authorized": False,
        "plan_validated": True, "success": True, "confirmed_read_count": 1,
        "agent_results": {"memora.owner_search": {
            "confirmed": True, "partial_evidence": False, "request_attempted": True,
            "read_endpoints": ["/v1/memories/owner-search"], "automatic_retry": False,
            "http_receipts": [{"method": "GET", "endpoint": "/v1/memories/owner-search",
                               "http_status": 200}],
        }},
    }


def _capture_worker_marker():
    import contextlib
    import logging

    @contextlib.contextmanager
    def capture():
        markers = []
        class Handler(logging.Handler):
            def emit(self, record):
                message = record.getMessage()
                if message.startswith("VOICE_ACCEPTANCE_WORKER"):
                    markers.append(message)
        logger = logging.getLogger("friday.voice.owner_voice_reader")
        old_level = logger.level
        handler = Handler()
        logger.setLevel(logging.INFO)
        logger.addHandler(handler)
        try:
            yield markers
        finally:
            logger.removeHandler(handler)
            logger.setLevel(old_level)
    return capture()


def test_memora_typed_receipt_matrix_and_reader_allowlist():
    import copy
    from friday.voice.acceptance_metadata import signed_read_receipt_kind
    result = lambda m: m["agent_results"]["memora.owner_search"]
    receipt = lambda m: result(m)["http_receipts"][0]
    cases = [
        (lambda m: None, True),
        (lambda m: receipt(m).update(http_status=401), False),
        (lambda m: receipt(m).update(http_status=True), False),
        (lambda m: receipt(m).update(http_status="200"), False),
        (lambda m: result(m).update(partial_evidence=True), False),
        (lambda m: receipt(m).update(endpoint="/v1/models"), False),
        (lambda m: receipt(m).update(method="POST"), False),
        (lambda m: result(m).update(read_endpoints=["/v1/models"]), False),
        (lambda m: result(m).update(method="POST"), False),
        (lambda m: result(m).update(read_endpoint="/v1/models"), False),
        (lambda m: result(m)["http_receipts"].append(copy.deepcopy(receipt(m))), False),
        (lambda m: m["agent_results"].update({"inference.catalogue": copy.deepcopy(result(m))}), False),
        (lambda m: m["agent_results"].update({"foreign.owner_search": m["agent_results"].pop("memora.owner_search")}), False),
        (lambda m: m.update(plan_validated=False), False),
        (lambda m: m.update(confirmed_read_count=True), False),
        (lambda m: m.update(action_authorized=True), False),
        (lambda m: result(m).update(request_attempted=False), False),
        (lambda m: result(m).update(automatic_retry=True), False),
        (lambda m: result(m).update(confirmed=False), False),
        (lambda m: m.pop("success"), False),
    ]
    async def go():
        for edit, positive in cases:
            metadata = _memora_owner_search_receipt()
            edit(metadata)
            expected = "memora_owner_search_confirmed" if positive else "read_not_confirmed"
            assert signed_read_receipt_kind(metadata) == expected
            def handler(req):
                message = json.loads(req.content)["message"]
                registry.consume(KEY, req.headers["x-friday-voice-proof"], message=message, now=NOW)
                return httpx.Response(200, json={"reply": "PRIVATE_FIXTURE_987654321",
                                                "metadata": metadata})
            reader, registry, peer, room, session, _, _, closed, client = fixture(handler)
            try:
                with _capture_worker_marker() as markers:
                    reader.capture_final(MESSAGE, 1, session)
                    await reader.execute(MESSAGE, session)
                    positives = [m for m in markers if m.endswith("=memora_owner_search_confirmed")]
                    assert bool(positives) is positive
                    assert all("PRIVATE_FIXTURE_987654321" not in m and "owner-search" not in m
                               for m in markers)
            finally:
                reader.close()
                await client.aclose()
    asyncio.run(go())


def test_memora_current_native_final_marker_once_replay_never_dispatches():
    async def go():
        calls = []
        def handler(req):
            message = json.loads(req.content)["message"]
            registry.consume(KEY, req.headers["x-friday-voice-proof"], message=message, now=NOW)
            calls.append(message)
            return httpx.Response(200, json={"reply": "PRIVATE_FIXTURE_987654321",
                                            "metadata": _memora_owner_search_receipt()})
        reader, registry, peer, room, session, _, _, closed, client = fixture(handler)
        try:
            cb, ns = _native_transcript_handler(reader, session, room)
            with _capture_worker_marker() as markers:
                cb(_event("Recall my synthetic stored note", "item-one", final=True))
                assert await reader.execute("Recall my synthetic stored note", session) == "PRIVATE_FIXTURE_987654321"
                cb(_event("Recall my synthetic stored note", "item-one", final=True))
                assert "not verified" in await reader.execute("Recall my synthetic stored note", session)
                assert markers == ["VOICE_ACCEPTANCE_WORKER signed_result_delivered_to_current_session=memora_owner_search_confirmed"]
                assert calls == ["Recall my synthetic stored note"] and closed == []
        finally:
            reader.close()
            await client.aclose()
    asyncio.run(go())


def test_memora_stale_inflight_native_final_never_logs_positive_and_new_recovers():
    async def go():
        entered, released = asyncio.Event(), asyncio.Event()
        calls = []
        async def handler(req):
            message = json.loads(req.content)["message"]
            registry.consume(KEY, req.headers["x-friday-voice-proof"], message=message, now=NOW)
            calls.append(message)
            if len(calls) == 1:
                entered.set()
                try:
                    await released.wait()
                except asyncio.CancelledError:
                    pass
            return httpx.Response(200, json={"reply": "PRIVATE_FIXTURE_987654321",
                                            "metadata": _memora_owner_search_receipt()})
        reader, registry, peer, room, session, _, _, closed, client = fixture(handler)
        try:
            cb, ns = _native_transcript_handler(reader, session, room)
            with _capture_worker_marker() as markers:
                old = "Recall my synthetic stored note"
                cb(_event(old, "old", final=True))
                task = asyncio.create_task(reader.execute(old, session))
                await entered.wait()
                cb(_event("wait", "next", final=False))
                released.set()
                assert "not verified" in await task
                assert markers == []
                cb(_event(old, "old", final=True))
                assert "not verified" in await reader.execute(old, session)
                newer = "Recall my different synthetic note"
                cb(_event(newer, "next", final=True))
                assert await reader.execute(newer, session) == "PRIVATE_FIXTURE_987654321"
                assert calls == [old, newer] and closed == []
                assert markers == ["VOICE_ACCEPTANCE_WORKER signed_result_delivered_to_current_session=memora_owner_search_confirmed"]
        finally:
            reader.close()
            await client.aclose()
    asyncio.run(go())


def test_memora_foreign_http_evidence_or_401_never_logs_positive():
    async def go(status, foreign):
        def handler(req):
            message = json.loads(req.content)["message"]
            registry.consume(KEY, req.headers["x-friday-voice-proof"], message=message, now=NOW)
            meta = _memora_owner_search_receipt()
            if foreign:
                meta["agent_results"]["memora.owner_search"]["http_receipts"][0]["endpoint"] = "/v1/models"
            return httpx.Response(status, json={"reply": "PRIVATE_FIXTURE_987654321", "metadata": meta})
        reader, registry, peer, room, session, _, _, closed, client = fixture(handler)
        try:
            cb, ns = _native_transcript_handler(reader, session, room)
            with _capture_worker_marker() as markers:
                cb(_event(MESSAGE, "one", final=True))
                await reader.execute(MESSAGE, session)
                assert not any(m.endswith("=memora_owner_search_confirmed") for m in markers)
                assert all("PRIVATE_FIXTURE_987654321" not in m for m in markers)
        finally:
            reader.close()
            await client.aclose()
    asyncio.run(go(401, False))
    asyncio.run(go(200, True))
