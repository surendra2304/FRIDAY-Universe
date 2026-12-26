"""Pinned Gemini hybrid end-of-stream adapter, no network/provider session.

Only the installed SDK's external HTTP/WebSocket transport is replaced by a
fake. Real SDK model/session constructors, audio resampling/chunking, typed
client messages, sender queue and local VAD end decisions are exercised.
"""
import asyncio
import logging
import json
import math
import struct
from types import SimpleNamespace

import pytest
from google.genai import types
from google.genai.live import AsyncSession
from livekit import rtc
from livekit.agents import vad as lk_vad
from livekit.plugins.google.realtime import realtime_api as sdk
from friday.voice import gemini_hybrid_vad as h
from friday.voice import livekit_worker as worker


class FakeVADStream:
    def __init__(self, close_gate=None):
        self.frames = []
        self.events = asyncio.Queue()
        self.close_gate = close_gate
        self.closed = False
        self.close_count = 0

    def push_frame(self, frame):
        assert not self.closed
        # Metadata only; never retain audio buffers.
        self.frames.append((frame.sample_rate, frame.num_channels, frame.samples_per_channel))

    def push_event(self, event):
        self.events.put_nowait(event)

    def __aiter__(self):
        return self

    async def __anext__(self):
        event = await self.events.get()
        if event is None:
            raise StopAsyncIteration
        return event

    async def aclose(self):
        self.close_count += 1
        if self.close_gate is not None:
            await self.close_gate.wait()
        self.closed = True
        self.events.put_nowait(None)


class FakeVAD:
    def __init__(self, close_gate=None):
        self.streams = []
        self.close_gate = close_gate

    def stream(self):
        stream = FakeVADStream(self.close_gate)
        self.streams.append(stream)
        return stream


class Wire:
    def __init__(self, *, fail_end=False):
        self.events = []
        self.fail_end = fail_end
        self.closed = False

    async def send_realtime_input(self, **kwargs):
        assert len(kwargs) == 1 and not self.closed
        name, obj = next(iter(kwargs.items()))
        if name == "audio":
            assert obj.mime_type == "audio/pcm;rate=16000"
            assert len(obj.data) == 1600
            self.events.append("audio")
        elif name == "audio_stream_end":
            assert obj is True
            self.events.append("end")
            if self.fail_end:
                raise RuntimeError("fixture ambiguous marker send")
        else:
            self.events.append(name)

    async def send_client_content(self, **kwargs):
        self.events.append("client_content")

    async def send_tool_response(self, **kwargs):
        self.events.append("tool_response")

    async def close(self):
        self.closed = True


def kwargs():
    return {
        "api_key": "fixture-key-not-real",
        "model": "gemini-3.8-live",
        "vertexai": False,
        "realtime_input_config": types.RealtimeInputConfig(
            automatic_activity_detection=types.AutomaticActivityDetection(
                disabled=False, silence_duration_ms=1200,
            ),
            activity_handling=types.ActivityHandling.NO_INTERRUPTION,
        ),
        "input_audio_transcription": types.AudioTranscriptionConfig(
            language_codes=["en-IN", "te-IN"], mode="VERBATIM",
        ),
    }


async def wait_for(predicate, timeout=2.0):
    deadline = asyncio.get_running_loop().time() + timeout
    while not predicate():
        assert asyncio.get_running_loop().time() < deadline, "fixture did not settle"
        await asyncio.sleep(.005)


@pytest.fixture
def no_provider(monkeypatch):
    # Connection creation is the only substituted production boundary.
    async def never_connect(self):
        await asyncio.Future()

    monkeypatch.setattr(h.HybridRealtimeSession, "_main_task", never_connect)


def make_model(fake_vad=None):
    return h.HybridRealtimeModel(local_vad=fake_vad or FakeVAD(), **kwargs())


async def sender(session, wire):
    session._active_session = wire
    session._session_should_close.clear()
    task = asyncio.create_task(session._send_task(wire))
    await wait_for(lambda: session._hybrid_provider_session is wire
                   and session._hybrid_stream is not None)
    return task, session._hybrid_stream


def frames(session, n, energy, rate=16000):
    n_samples = rate // 20
    raw = struct.pack("<" + "h" * n_samples,
                      *([energy, -energy] * (n_samples // 2)))
    for _ in range(n):
        session.push_audio(rtc.AudioFrame(raw, rate, 1, n_samples))


def event(kind, idx, speech=.25, silence=0):
    return lk_vad.VADEvent(type=kind, samples_index=idx, timestamp=idx / 16000,
                           speech_duration=speech, silence_duration=silence)


async def speech_start(session, stream):
    frames(session, 5, 2200)
    start = event(lk_vad.VADEventType.START_OF_SPEECH,
                  session._wire_samples, speech=.2)
    stream.push_event(start)
    await wait_for(lambda: session._local_speaking)
    return start


async def speech_end(session, stream):
    frames(session, 25, 0)
    end = event(lk_vad.VADEventType.END_OF_SPEECH,
                session._wire_samples, speech=.25, silence=1.25)
    stream.push_event(end)
    await wait_for(lambda: not session._local_speaking)
    return end


async def finish(session, *tasks):
    for task in tasks:
        if not task.done():
            task.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)
    await session.aclose()


def test_default_worker_factory_and_explicit_pin_fallback(monkeypatch):
    baseline = object()
    monkeypatch.setattr(worker._lk_google.realtime, "RealtimeModel", lambda **kw: baseline)
    monkeypatch.delenv("FRIDAY_VOICE_HYBRID_VAD_ENABLED", raising=False)
    assert worker._new_configured_realtime_model(kwargs()) is baseline
    monkeypatch.setenv("FRIDAY_VOICE_HYBRID_VAD_ENABLED", "1")
    monkeypatch.setattr(worker, "_HYBRID_ADAPTER", h)
    candidate = object()
    monkeypatch.setattr(h, "HybridRealtimeModel", lambda **kw: candidate)
    assert worker._new_configured_realtime_model(kwargs()) is candidate

    def reject(**kw):
        raise h.HybridUnavailable("fixture unsupported pins")
    monkeypatch.setattr(h, "HybridRealtimeModel", reject)
    assert worker._new_configured_realtime_model(kwargs()) is baseline


def test_exact_pins_and_automatic_asr_required(no_provider, monkeypatch):
    h._require_pins()
    model = make_model()
    assert model.capabilities.turn_detection and model.capabilities.user_transcription
    config = kwargs()
    config["realtime_input_config"] = types.RealtimeInputConfig(
        automatic_activity_detection=types.AutomaticActivityDetection(disabled=True))
    with pytest.raises(h.HybridUnavailable):
        h.HybridRealtimeModel(local_vad=FakeVAD(), **config)
    config = kwargs()
    config["input_audio_transcription"] = None
    with pytest.raises(h.HybridUnavailable):
        h.HybridRealtimeModel(local_vad=FakeVAD(), **config)
    with pytest.raises(h.HybridUnavailable):
        model.session(turn_detection_disabled=True)


def test_ordered_pcm_and_one_eos_per_utterance_preserve_provider_auto(no_provider):
    async def go():
        model = make_model()
        session = model.session()
        config = session._build_connect_config()
        assert config.realtime_input_config.automatic_activity_detection.disabled is not True
        assert config.input_audio_transcription.language_codes == ["en-IN", "te-IN"]
        wire = Wire()
        task, stream = await sender(session, wire)
        try:
            await speech_start(session, stream)
            end = await speech_end(session, stream)
            await wait_for(lambda: wire.events.count("end") == 1)
            # Duplicate local END is ignored, later audio is allowed to resume.
            stream.push_event(end)
            await speech_start(session, stream)
            await speech_end(session, stream)
            await wait_for(lambda: wire.events.count("end") == 2)
            e1 = wire.events.index("end")
            e2 = wire.events.index("end", e1 + 1)
            assert wire.events[:e1] == ["audio"] * 30
            assert wire.events[e1 + 1:e2] == ["audio"] * 30
            assert set(stream.frames) == {(16000, 1, 800)}
            assert session._hybrid_counts["end_queued"] == 2
            assert session._hybrid_counts["end_send_returned"] == 2
            assert not any(x in wire.events for x in ("activity_start", "activity_end", "client_content"))
        finally:
            await finish(session, task)
        assert stream.closed and stream.close_count == 1

    asyncio.run(go())


def test_real_24k_resampling_and_silence_no_eos(no_provider):
    async def go():
        session = make_model().session()
        wire = Wire()
        task, stream = await sender(session, wire)
        try:
            # Real production input sample rate, real SDK resampler/chunker.
            frames(session, 20, 0, rate=24000)
            await wait_for(lambda: len(wire.events) >= 19)
            assert set(stream.frames) == {(16000, 1, 800)}
            assert "end" not in wire.events
            assert session._hybrid_counts["local_speech_start"] == 0
            assert session._last_energy_sample == -1
        finally:
            await finish(session, task)
    asyncio.run(go())


def test_stale_end_with_new_pcm_and_short_end_do_not_flush(no_provider):
    async def go():
        session = make_model().session()
        wire = Wire()
        task, stream = await sender(session, wire)
        try:
            await speech_start(session, stream)
            frames(session, 25, 0)
            old_idx = session._wire_samples
            frames(session, 8, 2200)  # newer energetic audio already queued
            stream.push_event(event(lk_vad.VADEventType.END_OF_SPEECH,
                                    old_idx, speech=.25, silence=1.25))
            await wait_for(lambda: session._hybrid_counts["end_rejected_stale"] == 1)
            await speech_start(session, stream)
            frames(session, 25, 0)
            stream.push_event(event(lk_vad.VADEventType.END_OF_SPEECH,
                                    session._wire_samples, speech=.05, silence=1.25))
            await wait_for(lambda: session._hybrid_counts["end_rejected_short_or_unsettled"] == 1)
            assert session._hybrid_counts["end_queued"] == 0
            assert "end" not in wire.events
        finally:
            await finish(session, task)
    asyncio.run(go())


def test_provider_metadata_interim_not_promoted_and_final_avoids_extra_flush(no_provider, caplog):
    async def go():
        session = make_model().session()
        events = []
        session.on("input_audio_transcription_completed", events.append)
        wire = Wire()
        task, stream = await sender(session, wire)
        try:
            await speech_start(session, stream)
            session._handle_server_content(types.LiveServerContent(
                interim_input_transcription=types.Transcription(
                    text="synthetic-interim-must-not-be-promoted", finished=True),
                waiting_for_input=True,
            ))
            assert session._hybrid_counts["provider_interim_nonempty"] == 1
            assert session._hybrid_counts["provider_interim_finished_flag"] == 1
            assert session._hybrid_counts["provider_waiting_for_input"] == 1
            assert session._hybrid_counts["provider_input_finished"] == 0
            assert events == []
            await speech_end(session, stream)
            await wait_for(lambda: wire.events.count("end") == 1)
            # A real input_transcription.finished is metadata that the provider
            # already concluded transcription, not a fabricated UI final.
            await speech_start(session, stream)
            session._handle_server_content(types.LiveServerContent(
                input_transcription=types.Transcription(text="synthetic-provider-input", finished=True),
                turn_complete=True,
            ))
            await speech_end(session, stream)
            await wait_for(lambda: session._hybrid_counts["end_rejected_provider_complete"] >= 1)
            assert wire.events.count("end") == 1
            assert session._hybrid_counts["provider_input_nonempty"] == 1
            assert session._hybrid_counts["provider_input_finished"] == 1
            assert session._hybrid_counts["provider_turn_complete"] == 1
            # No active model generation in this fixture: adapter must not
            # manufacture authoritative transcript events the base didn't emit.
            assert events == []
        finally:
            await finish(session, task)
        assert session._metadata_logged

    with caplog.at_level(logging.INFO):
        asyncio.run(go())
    assert "VOICE_GEMINI_HYBRID_METADATA" in caplog.text
    assert "synthetic-interim-must-not-be-promoted" not in caplog.text
    assert "synthetic-provider-input" not in caplog.text


def test_reconnect_rejects_old_epoch_and_keeps_chat_queue_semantics(no_provider):
    async def go():
        session = make_model().session()
        wire1 = Wire()
        task1, stream1 = await sender(session, wire1)
        old_epoch = session._hybrid_epoch
        await speech_start(session, stream1)
        task1.cancel()
        await asyncio.gather(task1, return_exceptions=True)
        assert stream1.closed
        wire2 = Wire()
        task2, stream2 = await sender(session, wire2)
        try:
            assert stream2 is not stream1 and session._hybrid_epoch != old_epoch
            assert session._wire_samples == 0
            session._send_client_event(h._OrderedStreamEnd(old_epoch, 1, 0, 800))
            await wait_for(lambda: session._hybrid_counts["end_rejected_epoch"] == 1)
            assert "end" not in wire2.events
            # Upstream ordered chat ctx messages still settle unsent item IDs.
            session._unsent_item_ids.add("fixture-item")
            session._send_client_event(sdk._ChatCtxContent(
                turns=[types.Content(role="user", parts=[types.Part(text="fixture")])],
                turn_complete=False, item_ids={"fixture-item"},
            ))
            await wait_for(lambda: "client_content" in wire2.events)
            assert "fixture-item" not in session._unsent_item_ids
            await speech_start(session, stream2)
            await speech_end(session, stream2)
            await wait_for(lambda: wire2.events.count("end") == 1)
        finally:
            await finish(session, task2)
        assert stream2.closed

    asyncio.run(go())


def test_ambiguous_eos_failure_never_replays_after_restart(no_provider):
    async def go():
        session = make_model().session()
        wire1 = Wire(fail_end=True)
        task1, stream1 = await sender(session, wire1)
        epoch = session._hybrid_epoch
        await speech_start(session, stream1)
        await speech_end(session, stream1)
        await asyncio.wait_for(task1, 2)
        assert stream1.closed
        assert session._hybrid_counts["end_attempted"] == 1
        assert session._hybrid_counts["end_send_returned"] == 0
        assert session._session_should_close.is_set()
        wire2 = Wire()
        task2, _ = await sender(session, wire2)
        try:
            session._send_client_event(h._OrderedStreamEnd(epoch, 1, 0, 800))
            await wait_for(lambda: session._hybrid_counts["end_rejected_epoch"] >= 1)
            assert "end" not in wire2.events
            assert session._hybrid_counts["end_attempted"] == 1
        finally:
            await finish(session, task2)
    asyncio.run(go())


def test_cancelled_sender_and_room_close_settle_owned_vad_once(no_provider):
    async def go():
        gate = asyncio.Event()
        fake = FakeVAD(close_gate=gate)
        session = make_model(fake).session()
        wire = Wire()
        task, stream = await sender(session, wire)
        await speech_start(session, stream)
        task.cancel()
        await wait_for(lambda: stream.close_count == 1)
        # A second SDK cancellation cannot cancel the shielded local teardown.
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)
        assert not stream.closed
        closer = asyncio.create_task(session.aclose())
        gate.set()
        await asyncio.wait_for(closer, 2)
        assert stream.closed and stream.close_count == 1
        assert not session._hybrid_cleanups
        assert session._hybrid_closed
        assert "end" not in wire.events
    asyncio.run(go())

def test_real_genai_websocket_serialization_orders_audio_end_and_next_audio(no_provider):
    class LocalSocket:
        def __init__(self):
            self.events = []
            self.closed = False

        async def send(self, payload):
            # Exact Google SDK converter output over a no-network websocket.
            body = json.loads(payload)
            message = body["realtime_input"]
            if "audio" in message:
                audio = message["audio"]
                assert audio.get("mimeType", audio.get("mime_type")) == "audio/pcm;rate=16000"
                assert audio["data"]  # do not retain encoded PCM
                self.events.append("audio")
            else:
                assert message == {"audioStreamEnd": True} or message == {"audio_stream_end": True}
                self.events.append("end")

        async def close(self):
            self.closed = True

    async def go():
        session = make_model().session()
        socket = LocalSocket()
        transport = AsyncSession(SimpleNamespace(vertexai=False), socket)
        task, stream = await sender(session, transport)
        try:
            await speech_start(session, stream)
            await speech_end(session, stream)
            await wait_for(lambda: socket.events.count("end") == 1)
            frames(session, 2, 2200)
            await wait_for(lambda: len(socket.events) == 33)
            assert socket.events == ["audio"] * 30 + ["end"] + ["audio"] * 2
        finally:
            await finish(session, task)
        assert socket.closed
    asyncio.run(go())


def test_packaged_silero_silence_and_low_tone_do_not_create_end_marker(no_provider):
    async def go():
        # Exercise actual pinned ONNX VAD using only local deterministic
        # silence and a low-frequency fan-like tone, no remote speech.
        model = h.HybridRealtimeModel(**kwargs())
        session = model.session()
        wire = Wire()
        task, stream = await sender(session, wire)
        try:
            frames(session, 30, 0)
            samples = [int(300 * math.sin(2 * math.pi * 60 * i / 16000))
                       for i in range(800)]
            tone = struct.pack("<800h", *samples)
            for _ in range(30):
                session.push_audio(rtc.AudioFrame(tone, 16000, 1, 800))
            frames(session, 30, 0)
            await wait_for(lambda: wire.events.count("audio") == 90)
            # Wait until the native model consumes its input channel, then
            # leave the event consumer time to settle.
            await asyncio.sleep(.75)
            assert session._hybrid_counts["local_speech_start"] == 0
            assert session._hybrid_counts["end_queued"] == 0
            assert "end" not in wire.events
        finally:
            await finish(session, task)
    asyncio.run(go())

def test_stock_native_sender_cannot_forward_typed_audio_stream_end(monkeypatch):
    async def never_connect(self):
        await asyncio.Future()

    monkeypatch.setattr(sdk.RealtimeSession, "_main_task", never_connect)

    async def go():
        model = sdk.RealtimeModel(**kwargs())
        session = model.session()
        wire = Wire()
        session._active_session = wire
        task = asyncio.create_task(session._send_task(wire))
        try:
            # Public Google SDK type already supports this, but the stock
            # LiveKit branch discards it. A subsequent valid audio frame proves
            # the sender consumed both queue entries.
            session._send_client_event(types.LiveClientRealtimeInput(audio_stream_end=True))
            session._send_client_event(types.LiveClientRealtimeInput(
                audio=types.Blob(data=b"\x00" * 1600, mime_type="audio/pcm;rate=16000")
            ))
            await wait_for(lambda: wire.events == ["audio"])
            assert "end" not in wire.events
        finally:
            await finish(session, task)
    asyncio.run(go())


def test_provider_complete_arriving_after_enqueue_prevents_duplicate_send(no_provider):
    class SlowWire(Wire):
        def __init__(self):
            super().__init__()
            self.pause = asyncio.Event()
            self.audio_started = asyncio.Event()

        async def send_realtime_input(self, **kwargs):
            if "audio" in kwargs and not self.audio_started.is_set():
                self.audio_started.set()
                await self.pause.wait()
            await super().send_realtime_input(**kwargs)

    async def go():
        session = make_model().session()
        wire = SlowWire()
        task, stream = await sender(session, wire)
        try:
            await speech_start(session, stream)
            await wait_for(lambda: wire.audio_started.is_set())
            await speech_end(session, stream)
            assert session._hybrid_counts["end_queued"] == 1
            session._handle_server_content(types.LiveServerContent(
                input_transcription=types.Transcription(text="fixture", finished=True)
            ))
            wire.pause.set()
            await wait_for(lambda: session._hybrid_counts["end_rejected_provider_complete"] == 1)
            assert "end" not in wire.events
            assert session._hybrid_counts["end_attempted"] == 0
        finally:
            wire.pause.set()
            await finish(session, task)
    asyncio.run(go())


def test_real_genai_receive_preserves_new_model_metadata_without_promoting_interim(no_provider):
    class LocalSocket:
        def __init__(self):
            self.messages = asyncio.Queue()
            self.closed = False

        async def recv(self, decode=False):
            return await self.messages.get()

        async def close(self):
            self.closed = True

    async def go():
        session = make_model().session()
        events = []
        session.on("input_audio_transcription_completed", events.append)
        socket = LocalSocket()
        transport = AsyncSession(SimpleNamespace(vertexai=False), socket)
        session._active_session = transport
        # Exact wire JSON -> installed Google converter -> installed plugin
        # receive loop -> metadata-only adapter. No synthetic final.
        socket.messages.put_nowait(json.dumps({"serverContent": {
            "interimInputTranscription": {"text": "fixture-interim", "finished": False},
            "waitingForInput": True,
        }}).encode())
        socket.messages.put_nowait(json.dumps({"serverContent": {
            "turnComplete": True, "turnCompleteReason": "NEED_MORE_INPUT",
            "interactionStatus": "IDLE",
        }}).encode())
        task = asyncio.create_task(session._recv_task(transport))
        try:
            await wait_for(lambda: session._hybrid_counts["provider_turn_complete"] == 1)
            assert session._hybrid_counts["provider_interim_nonempty"] == 1
            assert session._hybrid_counts["provider_waiting_for_input"] == 1
            assert session._hybrid_counts["provider_turn_reason_present"] == 1
            assert session._hybrid_counts["provider_interaction_status_present"] == 1
            assert session._hybrid_counts["provider_input_finished"] == 0
            assert events == []
        finally:
            await finish(session, task)
        assert socket.closed
    asyncio.run(go())

def test_replayed_start_end_pair_cannot_rearm_completed_turn(no_provider):
    async def go():
        session = make_model().session()
        wire = Wire()
        task, stream = await sender(session, wire)
        try:
            start = await speech_start(session, stream)
            end = await speech_end(session, stream)
            await wait_for(lambda: wire.events.count("end") == 1)
            # A stale pair (not just duplicate END) cannot synthesize a new
            # turn serial in an idle/otherwise current sender.
            stream.push_event(start)
            stream.push_event(end)
            await wait_for(lambda: session._hybrid_counts["stale_vad_event"] == 2)
            assert session._turn_serial == 1
            assert session._hybrid_counts["end_queued"] == 1
            # Legitimate immediately following speech with newer sample
            # indexes still passes and receives exactly one marker.
            next_start = await speech_start(session, stream)
            next_end = await speech_end(session, stream)
            await wait_for(lambda: wire.events.count("end") == 2)
            assert next_start.samples_index > end.samples_index
            assert next_end.samples_index > next_start.samples_index
            assert session._turn_serial == 2
            assert session._hybrid_counts["end_queued"] == 2
        finally:
            await finish(session, task)
    asyncio.run(go())


def test_native_go_away_retains_queue_but_old_pcm_never_crosses_epoch(no_provider):
    class SlowWire(Wire):
        def __init__(self):
            super().__init__()
            self.audio_started = asyncio.Event()
            self.gate = asyncio.Event()

        async def send_realtime_input(self, **kwargs):
            if "audio" in kwargs and not self.audio_started.is_set():
                self.audio_started.set()
                await self.gate.wait()
            await super().send_realtime_input(**kwargs)

    async def go():
        session = make_model().session()
        # Audio captured before initial WebSocket sender is valid onset and
        # is tagged epoch0, not discarded during first connection.
        frames(session, 3, 1800)
        wire1 = SlowWire()
        task1, stream1 = await sender(session, wire1)
        epoch1 = session._hybrid_epoch
        assert epoch1 == 1
        await wait_for(lambda: wire1.audio_started.is_set())
        # Deliver the initial queued onset, then block the sender on a later
        # audio event so upstream go_away can leave queued PCM behind.
        wire1.gate.set()
        await wait_for(lambda: wire1.events.count("audio") == 3)
        assert stream1.frames == []
        # Use a new blocking gate for a current-epoch in-flight send.
        wire1.audio_started.clear()
        wire1.gate.clear()
        frames(session, 4, 2500)
        await wait_for(lambda: wire1.audio_started.is_set())
        session._unsent_item_ids.add("ctx")
        session._send_client_event(sdk._ChatCtxContent(
            turns=[types.Content(role="user", parts=[types.Part(text="fixture")])],
            turn_complete=False, item_ids={"ctx"},
        ))
        q = session._msg_ch
        # This actual installed native handler sets close directly, unlike
        # _mark_restart_needed; queued stale PCM can survive to a new sender.
        session._handle_go_away(types.LiveServerGoAway(time_left="1s"))
        assert session._session_should_close.is_set() and session._msg_ch is q
        task1.cancel()
        await asyncio.gather(task1, return_exceptions=True)
        assert stream1.closed and not q.empty()
        # Audio captured while no current provider connection remains
        # tagged epoch1 and must not be relabeled epoch2.
        frames(session, 2, 2700)
        wire2 = Wire()
        task2, stream2 = await sender(session, wire2)
        try:
            assert session._hybrid_epoch == 2 and stream2 is not stream1
            await wait_for(lambda: "client_content" in wire2.events
                           and session._hybrid_counts["audio_rejected_epoch"] >= 5)
            # Chat/tool semantics preserved; no stale audio across the epoch.
            assert "ctx" not in session._unsent_item_ids
            assert "audio" not in wire2.events
            assert "end" not in wire2.events
            await speech_start(session, stream2)
            await speech_end(session, stream2)
            await wait_for(lambda: wire2.events.count("end") == 1)
            assert wire2.events == ["client_content"] + ["audio"] * 30 + ["end"]
        finally:
            await finish(session, task2)
        assert stream2.closed

    asyncio.run(go())
