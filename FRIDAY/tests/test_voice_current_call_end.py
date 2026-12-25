"""Current-call hangup: current turn, current room, no arbitrary room action."""
from types import SimpleNamespace

import pytest

from friday.voice.call_control import CurrentCallEnd, make_end_current_call_tool


class Job:
    def __init__(self):
        self.room = SimpleNamespace(name="friday-12345678", remote_participants={
            "owner-12345678": SimpleNamespace(identity="owner-12345678"),
        })
        self.deleted = 0
        self.fail = False

    async def delete_room(self):
        self.deleted += 1
        if self.fail:
            raise RuntimeError("fixture")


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
    return job, session, state, controller


@pytest.mark.asyncio
@pytest.mark.parametrize("utterance", ["That's all, see you later.", "Please disconnect us now.", "ఇక వెళ్తాను, కాల్ ముగించు."])
async def test_semantic_tool_current_request_farewell_then_delete_once(fixture, utterance):
    job, session, state, ctl = fixture
    state["turn"] = (utterance, 1, 50.0, session)
    ctx = Context(session)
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
    ctx = Context(session, lambda: state.update(turn=("Wait, one more thing", 2, 50.5, session)))
    assert "changed" in await ctl.end(ctx, original)
    assert job.deleted == 0


@pytest.mark.asyncio
async def test_failed_delete_is_not_success_or_automatically_retried(fixture):
    job, session, state, ctl = fixture
    job.fail = True
    request = state["turn"][0]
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
    assert await ctl.end(ctx, request) == "Current voice room was closed."
    assert ctx.played == job.deleted == 1


@pytest.mark.asyncio
async def test_legacy_unbound_final_cannot_authorize_current_session(fixture):
    job, session, state, ctl = fixture
    request = state["turn"][0]
    state["turn"] = (request, 1, 50.0)
    assert "Call not ended" in await ctl.end(Context(session), request)
    assert job.deleted == 0
