"""Current-call hangup: current turn, current room, no arbitrary room action."""
from types import SimpleNamespace

import pytest
from livekit import api

from friday.voice.call_control import CurrentCallEnd, make_end_current_call_tool, is_clear_call_end


class Job:
    def __init__(self):
        self.room = SimpleNamespace(name="friday-12345678", remote_participants={
            "owner-12345678": SimpleNamespace(identity="owner-12345678",sid="PA_fixture"),
        })
        self.deleted = 0
        self.fail = False
        self.api = SimpleNamespace(room=SimpleNamespace(delete_room=self._verified_delete))

    async def delete_room(self):
        raise AssertionError("SDK wrapper swallows errors and must not be trusted")

    async def _verified_delete(self, request):
        assert isinstance(request, api.DeleteRoomRequest) and request.room == self.room.name
        self.deleted += 1
        if self.fail:
            raise RuntimeError("fixture")
        return api.DeleteRoomResponse()


class Context:
    def __init__(self, session, after=None):
        self.session = session
        self.played = 0
        self.after = after

    async def wait_for_playout(self):
        self.played += 1
        if self.after:
            self.after()


@pytest.fixture
def fixture():
    job, session = Job(), object()
    state = {"turn": ("That's all, see you later.", 1, 50.0, session), "session": session}
    controller = CurrentCallEnd(job, lambda: state["session"], lambda: state["turn"], clock=lambda: 51.0)
    assert controller.capture_final(session, state["turn"][0])
    return job, session, state, controller


@pytest.mark.asyncio
@pytest.mark.parametrize("utterance", ["That's all, see you later.", "Please disconnect us now.", "ఇక వెళ్తాను, కాల్ ముగించు."])
async def test_semantic_tool_current_request_farewell_then_delete_once(fixture, utterance):
    job, session, state, ctl = fixture
    state["turn"] = (utterance, 1, 50.0, session)
    ctx = Context(session)
    assert ctl.capture_final(session,utterance)
    assert await ctl.end(ctx, utterance) == "Current voice room was closed."
    assert ctx.played == job.deleted == 1
    assert ctl.closed
    assert "already ended" in await ctl.end(ctx, utterance)
    assert job.deleted == 1


@pytest.mark.asyncio
@pytest.mark.parametrize("case", ["stale_session", "other_room", "other_caller", "second_caller", "no_final", "old_turn", "partial_request", "quoted_mismatch", "negated_mismatch"])
async def test_unverified_turn_or_room_is_rejected(fixture, case):
    job, session, state, ctl = fixture
    request = state["turn"][0]
    if case == "stale_session": state["session"] = object()
    if case == "other_room": job.room = SimpleNamespace(name="other", remote_participants={})
    if case == "other_caller": job.room.remote_participants = {"other": SimpleNamespace(identity="owner-other")}
    if case == "second_caller": job.room.remote_participants["other"] = SimpleNamespace(identity="guest")
    if case == "no_final": state["turn"] = (request, 0, 50.0, session)
    if case == "old_turn": state["turn"] = (request, 1, 1.0, session)
    if case == "partial_request": request = "see you later."
    if case == "quoted_mismatch":
        state["turn"] = ('What does "end call" mean?', 1, 50.0, session)
        request = "end call"
    if case == "negated_mismatch":
        state["turn"] = ("Don't end the call yet.", 1, 50.0, session)
        request = "end the call"
    assert "Call not ended" in await ctl.end(Context(session), request)
    assert job.deleted == 0


@pytest.mark.asyncio
async def test_changed_turn_during_farewell_prevents_disconnect(fixture):
    job, session, state, ctl = fixture
    original = state["turn"][0]
    assert ctl.capture_final(session,original)
    ctx = Context(session, lambda: state.update(turn=("Wait, one more thing", 2, 50.5, session)))
    assert "changed" in await ctl.end(ctx, original)
    assert job.deleted == 0


@pytest.mark.asyncio
async def test_failed_delete_is_not_success_or_automatically_retried(fixture):
    job, session, state, ctl = fixture
    job.fail = True
    request = state["turn"][0]
    assert ctl.capture_final(session,request)
    assert "not confirmed" in await ctl.end(Context(session), request)
    assert not ctl.closed and ctl.uncertain
    assert "not confirmed" in await ctl.end(Context(session), request)
    assert job.deleted == 1


def test_real_sdk_tool_registration(fixture):
    _, _, _, controller = fixture
    tool = make_end_current_call_tool(controller)
    assert tool is not None


@pytest.mark.asyncio
async def test_rebuilt_session_cannot_reuse_recent_old_session_final(fixture):
    job, old_session, state, ctl = fixture
    request = state["turn"][0]
    new_session = object()
    state["session"] = new_session
    ctx = Context(new_session)
    # Exact old final still matches words and is recent, but was heard
    # by a different SDK session. It cannot authorize this session.
    assert "Call not ended" in await ctl.end(ctx, request)
    assert ctx.played == job.deleted == 0
    state["turn"] = (request, 2, 50.5, new_session)
    assert ctl.capture_final(new_session,request)
    assert await ctl.end(ctx, request) == "Current voice room was closed."
    assert ctx.played == job.deleted == 1


@pytest.mark.asyncio
async def test_legacy_unbound_final_cannot_authorize_current_session(fixture):
    job, session, state, ctl = fixture
    request = state["turn"][0]
    state["turn"] = (request, 1, 50.0)
    assert "Call not ended" in await ctl.end(Context(session), request)
    assert job.deleted == 0


@pytest.mark.parametrize("text",["Bye", "bye bye", "FRIDAY, end the call.", "Exit",
    "Could you please close this voice call?", "Please disconnect us now.",
    "ఇక వెళ్తాను, కాల్ ముగించు.", "కాల్ కట్ చేయి", "బై", "call end cheyyi", "ee call aapu",
    "FRIDAY, కాల్ end చేయి", "call కట్ చేయి"])
def test_complete_positive_call_end_variants(text):
    assert is_clear_call_end(text)


@pytest.mark.parametrize("text",["What does \"bye\" mean?", "Don't end the call yet.",
    "If I say bye, will you close?", "Exit the browser.", "Stop the music.",
    "Bye, and tell me the balance.", "Please wait.", "bye?", "I said bye yesterday",
    "కాల్ ముగించవద్దు", "కాల్ ముగించు అంటే ఏమిటి?", "call end cheyyaku",
    "bye ani chepte?", "Open Chrome and end the call", "end the call but first check balance"])
def test_exact_ambiguous_or_adverse_full_turn_cannot_close(text):
    assert not is_clear_call_end(text)


@pytest.mark.asyncio
async def test_provider_tool_before_final_then_local_final_teardown(fixture):
    job,session,state,ctl=fixture
    state["turn"]=("",0,0,None)
    assert "not verified" in await ctl.end(Context(session),"bye")
    state["turn"]=("bye",1,50.0,session)
    ctl.observe_final(session,"bye")
    ctl.observe_final(session,"bye")
    assert await ctl.scheduled == "Current voice room was closed."
    assert ctl.closed and job.deleted==1


@pytest.mark.asyncio
async def test_new_interim_or_rebuilt_session_cancels_local_final_end(fixture):
    job,session,state,ctl=fixture
    original=state["turn"][0]
    ctl.observe_final(session,original)
    state["turn"]=("",0,0,None)  # worker invalidates on next utterance interim
    assert "changed" in await ctl.scheduled or not ctl.closed
    assert job.deleted==0


@pytest.mark.asyncio
async def test_acknowledgement_must_be_actual_sdk_response(fixture):
    job,session,state,ctl=fixture
    async def swallowed(request):
        job.deleted+=1
        return None
    job.api.room.delete_room=swallowed
    utterance=state["turn"][0]
    assert ctl.capture_final(session,utterance)
    assert "not confirmed" in await ctl.end(Context(session),utterance)
    assert ctl.uncertain and not ctl.closed and job.deleted==1
    ctl.observe_final(session,utterance)
    assert ctl.scheduled is None


@pytest.mark.asyncio
async def test_private_room_current_binding_revoke_then_ack(fixture):
    job,session,state,_=fixture
    job.room.name="friday-owner-"+"a"*26
    peer="owner-owner-"+"a"*26
    job.room.remote_participants={peer:SimpleNamespace(identity=peer,sid="PA_fixture")}
    called=[]
    async def revoke(current):
        assert current is session and job.deleted==0
        called.append(True)
        return True
    ctl=CurrentCallEnd(job,lambda:session,lambda:state["turn"],clock=lambda:51.0,revoke_private=revoke)
    assert ctl.capture_final(session,state["turn"][0])
    assert await ctl.end(Context(session),state["turn"][0])=="Current voice room was closed."
    assert called==[True] and job.deleted==1


@pytest.mark.asyncio
async def test_private_revoke_uncertain_does_not_trap_user_in_call(fixture):
    job,session,state,_=fixture
    async def failed(_): return False
    ctl=CurrentCallEnd(job,lambda:session,lambda:state["turn"],clock=lambda:51.0,revoke_private=failed)
    assert ctl.capture_final(session,state["turn"][0])
    reply=await ctl.end(Context(session),state["turn"][0])
    assert "revocation was not confirmed" in reply and ctl.closed and job.deleted==1


@pytest.mark.asyncio
async def test_same_identity_replacement_sid_cannot_inherit_old_final(fixture):
    job,session,state,ctl=fixture
    request=state["turn"][0]
    assert ctl.capture_final(session,request)
    peer=next(iter(job.room.remote_participants.values()))
    peer.sid="PA_replacement"
    assert "not verified" in await ctl.end(Context(session),request)
    assert job.deleted==0


@pytest.mark.asyncio
async def test_sid_change_during_playout_prevents_actual_delete(fixture):
    job,session,state,ctl=fixture
    request=state["turn"][0]
    assert ctl.capture_final(session,request)
    peer=next(iter(job.room.remote_participants.values()))
    ctx=Context(session,lambda:setattr(peer,"sid","PA_replacement"))
    assert "changed" in await ctl.end(ctx,request)
    assert job.deleted==0


@pytest.mark.asyncio
@pytest.mark.parametrize("acknowledged",[True,False])
async def test_content_free_close_marker_requires_actual_sdk_ack(fixture,caplog,acknowledged):
    job,session,state,ctl=fixture
    caplog.set_level("INFO")
    utterance="FRIDAY, end the call."
    state["turn"]=(utterance,2,50.0,session)
    assert ctl.capture_final(session,utterance)
    job.fail=not acknowledged
    await ctl.end(Context(session),utterance)
    markers=[r.getMessage() for r in caplog.records if r.getMessage().startswith("VOICE_ACCEPTANCE_WORKER")]
    assert markers==(["VOICE_ACCEPTANCE_WORKER call_end=acknowledged private_revoke=not_applicable"] if acknowledged else ["VOICE_ACCEPTANCE_WORKER call_end=unconfirmed"])
    assert all(utterance not in marker and job.room.name not in marker for marker in markers)
