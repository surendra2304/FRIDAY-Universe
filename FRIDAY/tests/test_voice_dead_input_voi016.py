"""TASK-VOI-016 — the deaf window + the dead-input watchdog trigger.

FRD-005 re-run #10d (2026-11-17; diagnosis in
~/workspace/voice-session-diag, issue #35 comment 6944904999) failed
in a class the VOI-003/004 watchdog cannot see:

- VOI-014's greeting settle-hold kept sess.start() behind the
  greeting's stretched playback: join -> session able to hear took
  21.1 s, and the delegation utterance played 0.3 s before RoomIO
  linked was dropped by construction. A human caller's first
  sentence dies identically — no transcript, no turn, no error.
- Gemini then received NO audio in six consecutive sessions (1008
  'client inactivity' every ~122 s): the input established broken
  under a load peak is never rebuilt (plugin reconnects replace
  only the websocket), and the watchdog's triggers all need a
  transcript or an unrecoverable/classified error.

These tests pin the fix:

- the ready path starts the session WITHOUT awaiting the greeting
  settlement (the hold is gone from the entrypoint);
- the greeting line is gated on the session-listening event,
  bounded — it fires after the gate call, and the gate opens from
  _start / the listening state transition;
- ``_frame_rms`` / the energy monitor: loud owner-track frames
  stamp the watch, silent ones do not, and a broken stream
  constructor ends the monitor quietly;
- ``_dead_input_verdict``: fires on energy + zero transcripts +
  an old-enough session in front of the owner — and NOT on a
  silent room, a working STT, a young session, or twice for the
  same session;
- ``_note_inactivity_close`` / ``_is_inactivity_close``: each
  error record counts once, only the 1008-inactivity signature
  counts, and the watchdog treats the Kth consecutive close as
  session death (source shape).
"""

import asyncio
import inspect
import sys
import time
from array import array
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from friday.voice import livekit_worker as w  # noqa: E402


def _pcm(amplitude: int, n: int = 480) -> bytes:
    return array("h", [amplitude] * n).tobytes()


def _watch(**overrides):
    watch = w._new_input_watch()
    watch.update(overrides)
    return watch


# ---------------------------------------------------------------------------
# _frame_rms
# ---------------------------------------------------------------------------


def test_frame_rms_silence_is_zero():
    assert w._frame_rms(_pcm(0)) == 0.0
    assert w._frame_rms(b"") == 0.0
    assert w._frame_rms(None) == 0.0
    assert w._frame_rms(b"\x01") == 0.0  # sub-sample input


def test_frame_rms_constant_amplitude_is_exact():
    assert w._frame_rms(_pcm(1000)) == 1000.0
    assert w._frame_rms(_pcm(-1000)) == 1000.0


def test_frame_rms_odd_length_truncates_cleanly():
    data = _pcm(500, 10) + b"\xff"
    assert w._frame_rms(data) == 500.0


# ---------------------------------------------------------------------------
# The energy monitor (fake rtc): loud frames stamp, silence does not
# ---------------------------------------------------------------------------


class _FakeStream:
    def __init__(self, frames):
        self._frames = frames

    def __aiter__(self):
        return self._gen()

    async def _gen(self):
        for data in self._frames:
            yield SimpleNamespace(frame=SimpleNamespace(data=data))


def _fake_rtc(frames=None, boom=False):
    def _audio_stream(track, **_kw):
        if boom:
            raise RuntimeError("stream refused")
        return _FakeStream(frames or [])

    return SimpleNamespace(
        AudioStream=_audio_stream,
        TrackKind=SimpleNamespace(KIND_AUDIO=1),
    )


def test_monitor_stamps_energy_for_loud_frames(monkeypatch):
    monkeypatch.setattr(w, "_rtc", _fake_rtc([_pcm(0), _pcm(1500), _pcm(0)]))
    watch = _watch()
    asyncio.run(w._monitor_input_energy(object(), watch))
    assert watch["last_energy_ts"] is not None


def test_monitor_ignores_silence_and_below_floor(monkeypatch):
    # Amplitude 100 -> RMS 100, below the 200 floor: a muted or
    # empty track must never read as "the owner is speaking".
    monkeypatch.setattr(w, "_rtc", _fake_rtc([_pcm(0), _pcm(100)]))
    watch = _watch()
    asyncio.run(w._monitor_input_energy(object(), watch))
    assert watch["last_energy_ts"] is None


def test_monitor_survives_a_refused_stream(monkeypatch):
    monkeypatch.setattr(w, "_rtc", _fake_rtc(boom=True))
    watch = _watch()
    asyncio.run(w._monitor_input_energy(object(), watch))  # no raise
    assert watch["last_energy_ts"] is None


def test_monitor_without_rtc_is_a_noop(monkeypatch):
    monkeypatch.setattr(w, "_rtc", None)
    watch = _watch()
    asyncio.run(w._monitor_input_energy(object(), watch))
    assert watch["last_energy_ts"] is None


# ---------------------------------------------------------------------------
# _is_inactivity_close / _note_inactivity_close
# ---------------------------------------------------------------------------

# The #10d close, in the shape _error_event_details records it
# (repr of the plugin's error model + the inner websocket error).
_INACTIVITY_TEXT = (
    "RealtimeModelError(type='realtime_model_error') | "
    "WebSocketClosedError: received 1008 (session closed due to "
    "client inactivity); then sent 1008 (session closed due to "
    "client inactivity)"
)


def test_inactivity_signature_matches_the_10d_close():
    assert w._is_inactivity_close(_INACTIVITY_TEXT) is True


def test_inactivity_signature_rejects_other_errors():
    assert w._is_inactivity_close("TimeoutError: timed out during opening handshake") is False
    # A 1008 that is not the inactivity timer must not count.
    assert w._is_inactivity_close("received 1008 (policy violation)") is False
    assert w._is_inactivity_close("") is False
    assert w._is_inactivity_close(None) is False


def test_note_inactivity_close_counts_each_record_once():
    watch = _watch()
    err = {"ts": 100.0, "text": _INACTIVITY_TEXT, "recoverable": True}
    # The watchdog polls the same record every 5 s — it counts once.
    assert w._note_inactivity_close(watch, err) == 1
    assert w._note_inactivity_close(watch, err) == 1
    assert w._note_inactivity_close(watch, err) == 1
    # A NEW record (the plugin's retry closed again) is the second
    # consecutive close.
    err2 = {"ts": 222.0, "text": _INACTIVITY_TEXT, "recoverable": True}
    assert w._note_inactivity_close(watch, err2) == 2


def test_note_inactivity_close_ignores_other_errors():
    watch = _watch()
    err = {"ts": 100.0, "text": "APIConnectionError: failed to connect",
           "recoverable": None}
    assert w._note_inactivity_close(watch, err) == 0
    # ...but the record is still marked counted, so the next poll
    # does not recount it either way.
    assert w._note_inactivity_close(watch, err) == 0
    assert w._note_inactivity_close(watch, None) == 0


# ---------------------------------------------------------------------------
# _dead_input_verdict
# ---------------------------------------------------------------------------


def test_dead_input_fires_on_energy_without_transcripts():
    # Session started at 100, owner spoke (energy) at 110, still no
    # transcript of any kind at 130 (age 30 >= the 25 s threshold).
    watch = _watch(session_started_ts=100.0, last_energy_ts=110.0)
    assert w._dead_input_verdict(
        watch, 130.0, owner_present=True, session_live=True
    ) is True


def test_dead_input_never_fires_when_frames_flowed():
    # TASK-VOI-023, the re-run #14 false positive: the watchdog
    # declared the input dead while the session's own frame
    # counters printed 1,045 forwarded frames. The firing setup
    # below (energy arrived, zero transcripts, past the
    # threshold) must stand down when the counters show frames
    # crossing the forward — the failure then sits downstream
    # of the input, and a rebuild cannot be its cure.
    watch = _watch(session_started_ts=100.0, last_energy_ts=110.0)
    counters = w._new_frame_counters("session build 1")
    counters["activity_push_audio"] = 1045
    counters["plugin_push_audio"] = 1045
    counters["plugin_send_audio_events"] = 1044
    assert w._dead_input_verdict(
        watch, 130.0, owner_present=True, session_live=True,
        frames_flowed=w._frames_flowed(counters),
    ) is False


def test_dead_input_still_fires_when_counters_are_zero():
    # TASK-VOI-023: the counters criterion changes nothing when
    # no frame crossed any hop — the #10d signature (energy
    # arriving, counters 0/0/0, no transcripts) still fires.
    # Unregistered counters (None) likewise leave the verdict
    # on its energy-only criteria.
    watch = _watch(session_started_ts=100.0, last_energy_ts=110.0)
    counters = w._new_frame_counters("session build 1")
    assert w._dead_input_verdict(
        watch, 130.0, owner_present=True, session_live=True,
        frames_flowed=w._frames_flowed(counters),
    ) is True
    assert w._dead_input_verdict(
        watch, 130.0, owner_present=True, session_live=True,
        frames_flowed=w._frames_flowed(None),
    ) is True


def test_dead_input_never_fires_in_a_silent_room():
    # No energy at all: the owner simply has not spoken yet. This
    # is the false-positive the energy condition exists to prevent.
    watch = _watch(session_started_ts=100.0)
    assert w._dead_input_verdict(
        watch, 1000.0, owner_present=True, session_live=True
    ) is False


def test_dead_input_ignores_energy_from_a_previous_session():
    # Energy at 90 belongs to the session the ladder already
    # replaced; the new session (started 100) has heard nothing.
    watch = _watch(session_started_ts=100.0, last_energy_ts=90.0)
    assert w._dead_input_verdict(
        watch, 1000.0, owner_present=True, session_live=True
    ) is False


def test_dead_input_never_fires_when_transcripts_flow():
    # An interim transcript in this session's life is proof the
    # forward works — even if no turn has completed yet.
    watch = _watch(
        session_started_ts=100.0, last_energy_ts=110.0,
        last_transcript_ts=112.0,
    )
    assert w._dead_input_verdict(
        watch, 1000.0, owner_present=True, session_live=True
    ) is False


def test_dead_input_waits_for_the_threshold():
    watch = _watch(session_started_ts=100.0, last_energy_ts=105.0)
    assert w._dead_input_verdict(
        watch, 124.9, owner_present=True, session_live=True
    ) is False
    assert w._dead_input_verdict(
        watch, 125.0, owner_present=True, session_live=True
    ) is True


def test_dead_input_requires_owner_and_a_live_session():
    watch = _watch(session_started_ts=100.0, last_energy_ts=110.0)
    assert w._dead_input_verdict(
        watch, 1000.0, owner_present=False, session_live=True
    ) is False
    assert w._dead_input_verdict(
        watch, 1000.0, owner_present=True, session_live=False
    ) is False


def test_dead_input_fires_once_per_session_start():
    watch = _watch(
        session_started_ts=100.0, last_energy_ts=110.0,
        fired_for_session=100.0,
    )
    assert w._dead_input_verdict(
        watch, 1000.0, owner_present=True, session_live=True
    ) is False
    # The rebuild's fresh start stamp re-arms it.
    watch["session_started_ts"] = 2000.0
    watch["last_energy_ts"] = 2010.0
    assert w._dead_input_verdict(
        watch, 2030.0, owner_present=True, session_live=True
    ) is True


def test_input_watch_is_per_job():
    a = w._new_input_watch()
    b = w._new_input_watch()
    a["inactivity_closes"] = 2
    assert b["inactivity_closes"] == 0


# ---------------------------------------------------------------------------
# _await_session_listening — the greeting gate's bounded wait
# ---------------------------------------------------------------------------


def test_listening_gate_opens_when_already_listening():
    async def main():
        event = asyncio.Event()
        event.set()
        started = time.time()
        heard = await w._await_session_listening(event, timeout_s=5.0)
        return heard, time.time() - started

    heard, elapsed = asyncio.run(main())
    assert heard is True
    assert elapsed < 1.0


def test_listening_gate_opens_when_listening_lands_during_the_wait():
    async def main():
        event = asyncio.Event()

        async def setter():
            await asyncio.sleep(0.1)
            event.set()

        task = asyncio.ensure_future(setter())
        heard = await w._await_session_listening(event, timeout_s=5.0)
        await task
        return heard

    assert asyncio.run(main()) is True


def test_listening_gate_expires_at_the_cap_and_the_line_plays_anyway():
    async def main():
        event = asyncio.Event()
        started = time.time()
        heard = await w._await_session_listening(event, timeout_s=0.2)
        return heard, time.time() - started

    heard, elapsed = asyncio.run(main())
    assert heard is False  # caller plays the line regardless
    assert elapsed < 2.0  # bounded — never a new settle-hold


def test_listening_gate_without_an_event_is_closed():
    assert asyncio.run(w._await_session_listening(None, timeout_s=0.1)) is False


# ---------------------------------------------------------------------------
# Entrypoint source shape: gate ordering, gate setters, watchdog wiring
# ---------------------------------------------------------------------------


def _entry_src() -> str:
    return inspect.getsource(w.entrypoint)


def test_early_probe_waits_at_the_gate_and_plays_no_audio():
    # TASK-P18-02: the early def is a readiness probe, not a line
    # player — the greeting is generated by the post-start path, so
    # the probe must await the listening gate, journal it, and play
    # nothing. The greeting is attempted by _greet_when_ready.
    src = _entry_src()
    probe_at = src.index("async def _probe_greeting_ready")
    launch_at = src.index('early_greeting["task"] = asyncio.ensure_future(')
    probe_src = src[probe_at:launch_at]
    gate_at = probe_src.index("_await_session_listening(")
    assert gate_at > 0
    assert 'greet_timing["gate_heard"] = bool(_gate_heard)' in probe_src
    assert "_play_fixed_line" not in probe_src
    assert 'greeting_state["attempted"] = True' not in probe_src
    assert 'greeting_state["played"] = True' not in probe_src


def test_gate_opens_from_start_and_from_the_listening_transition():
    src = _entry_src()
    # _start (sess.start() returned) and the agent_state handler.
    assert src.count("session_listening.set()") >= 2
    assert 'input_watch["session_started_ts"] = time.time()' in src


def test_watchdog_carries_the_dead_input_trigger():
    src = _entry_src()
    watch_at = src.index("async def _watch_turns")
    deliver_at = src.index("async def _deliver_memory_when_ready")
    watch_src = src[watch_at:deliver_at]
    assert "_note_inactivity_close(input_watch, err)" in watch_src
    assert "_INACTIVITY_CLOSE_LIMIT" in watch_src
    assert "_dead_input_verdict(" in watch_src
    # TASK-VOI-023: the trigger consults the live session's own
    # frame counters — flowing frames veto the dead-input call.
    assert "frames_flowed=_frames_flowed(" in watch_src
    assert "_frame_counters_for(live.get(\"session\"))" in watch_src
    # The trigger runs the EXISTING ladder — no second recovery path.
    assert "await _recover(pending_text)" in watch_src
    assert 'input_watch["fired_for_session"]' in watch_src


def test_owner_tracks_get_the_energy_monitor():
    src = _entry_src()
    assert "_monitor_input_energy(track, input_watch)" in src
    assert 'ctx.room.on("track_unsubscribed", _on_track_unsubscribed)' in src


def test_transcribed_handler_records_proof_of_life():
    src = _entry_src()
    assert "_current_voice_transcript(" in src
    assert 'input_watch["inactivity_closes"] = 0' in src


def _inactivity_event():
    return SimpleNamespace(error=SimpleNamespace(
        recoverable=True, error=RuntimeError(_INACTIVITY_TEXT),
        type="realtime_model_error",
    ))


def test_two_distinct_sdk_inactivity_events_mark_status_and_rebuild_before_poll():
    sess = object()
    live = {"session": sess, "closing": False, "recovering": False}
    watch = w._new_input_watch()
    statuses = []
    publish = lambda state, detail: statuses.append((state, detail))
    assert w._current_voice_error(live, sess, _inactivity_event(), watch, publish, now=100.0)
    assert statuses[-1][0] == "recovering"
    assert watch["inactivity_closes"] == 1
    assert not w._voice_session_failure_requires_rebuild(live, watch)
    # SDK emits multiple events for the same close. They are not multiple
    # provider reconnects and must not prematurely spend another session.
    assert w._current_voice_error(live, sess, _inactivity_event(), watch, publish, now=100.01)
    assert watch["inactivity_closes"] == 1
    assert w._current_voice_error(live, sess, _inactivity_event(), watch, publish, now=222.0)
    assert watch["inactivity_closes"] == 2
    assert w._voice_session_failure_requires_rebuild(live, watch)
    # A later watchdog poll sees the same record, without recounting it.
    assert w._note_inactivity_close(watch, live["session_error"]) == 2
    assert all("client inactivity" not in detail for _, detail in statuses)


def test_stale_or_empty_transcript_cannot_restore_ready_but_current_real_input_can():
    sess, old = object(), object()
    live = {"session":sess, "closing":False, "recovering":False}
    watch, statuses = w._new_input_watch(), []
    publish = lambda state, detail: statuses.append((state, detail))
    assert w._current_voice_error(live, sess, _inactivity_event(), watch, publish, now=100.0)
    assert not w._current_voice_error(live, old, _inactivity_event(), watch, publish, now=101.0)
    assert not w._current_voice_transcript(live, old, watch, "synthetic old", True, publish, now=102.0)
    assert w._current_voice_transcript(live, sess, watch, " ", True, publish, now=103.0)
    assert statuses[-1][0] == "recovering"
    assert watch["last_transcript_ts"] is None and watch["inactivity_closes"] == 1
    assert w._current_voice_transcript(live, sess, watch, "FRIDAY నమస్కారం", True, publish, now=104.0)
    assert statuses[-1] == ("ready", "Input transcription resumed; spoken reply not yet verified")
    assert live["session_error"] is None and watch["inactivity_closes"] == 0


def test_unrecoverable_sdk_error_is_degraded_and_immediately_rebuildable():
    sess = object()
    live = {"session":sess,"closing":False}
    watch, statuses = w._new_input_watch(), []
    ev = SimpleNamespace(error=SimpleNamespace(
        recoverable=False, error=RuntimeError("synthetic private token not for diagnostics"),
        type="realtime_model_error",
    ))
    assert w._current_voice_error(live,sess,ev,watch,lambda a,b:statuses.append((a,b)),now=100.0)
    assert statuses[-1] == ("degraded", "Voice provider session failed; recovery pending")
    assert w._voice_session_failure_requires_rebuild(live,watch)


def test_real_sdk_room_io_options_and_close_boundary_without_provider():
    observed = []
    room, agent = object(), object()
    class Session:
        async def start(self, model_agent, **options):
            observed.append((model_agent, options))
        async def aclose(self):
            observed.append("closed")
    sess = Session()
    asyncio.run(w._link_voice_room_io(sess, agent, room))
    actual_agent, options = observed[0]
    assert actual_agent is agent and options["room"] is room and options["record"] is False
    inp, out = options["room_input_options"], options["room_output_options"]
    assert isinstance(inp, w.RoomInputOptions) and isinstance(out, w.RoomOutputOptions)
    assert inp.audio_sample_rate == 24000 and inp.pre_connect_audio is True
    assert inp.pre_connect_audio_timeout == 3.0
    assert out.transcription_enabled is True and out.audio_sample_rate == 24000
    assert asyncio.run(w._close_voice_room_session(sess))
    assert observed[-1] == "closed"
    class Broken:
        async def aclose(self):
            raise RuntimeError("synthetic failure")
    assert not asyncio.run(w._close_voice_room_session(Broken()))
    class Hung:
        async def aclose(self):
            await asyncio.sleep(5)
    assert not asyncio.run(w._close_voice_room_session(Hung(), timeout_s=0.01))


def test_initial_ready_is_after_room_io_and_rebuild_refuses_duplicate_session():
    src = _entry_src()
    start = src.index("await _start(session, agent)")
    ready = src.index('_session_status("ready", "RoomIO started;')
    assert start < ready
    assert '"job-received", provider_name, "Model built; linking RoomIO"' in src
    assert 'if not await _close_quietly(old, "recovery ladder"):' in src
    assert "previous RoomIO did not close; no duplicate session built" in src
    assert "closed = await _close_session_when_empty()" in src
