"""Compose actual voice-session teardown with actual microphone ownership."""
import asyncio
from types import SimpleNamespace as N

import pytest

from friday.voice import audio_io, gemini_live_session as lane


def test_failed_session_cannot_feed_replacement_capture(monkeypatch):
    devices, calls = [], []

    class DelayedLoop:
        def __init__(self):
            self.jobs = []

        def is_closed(self):
            return False

        def call_soon_threadsafe(self, callback, *args):
            self.jobs.append((callback, args))

        def flush(self):
            jobs, self.jobs = self.jobs, []
            for callback, args in jobs:
                callback(*args)

    class RawInput:
        def __init__(self, **kwargs):
            self.callback = kwargs["callback"]
            self.closed = False
            devices.append(self)

        def start(self):
            pass

        def stop(self):
            pass

        def close(self):
            self.closed = True

        def emit(self, data):
            self.callback(data, len(data) // 2, None, None)

    monkeypatch.setattr(audio_io, "sd", N(RawInputStream=RawInput))
    monkeypatch.setattr(lane.genai, "Client", lambda **kwargs: N(
        aio=N(live=N(connect=lambda **kw: Connect())),
    ))

    class Connect:
        async def __aenter__(self):
            return object()

        async def __aexit__(self, *args):
            pass

    class Speaker:
        def __init__(self, fail):
            self.fail = fail
            self.is_active = False
            self.error = None

        def start(self):
            self.is_active = True
            if self.fail:
                # A real SDK callback queued on the failing session's epoch.
                devices[-1].emit(b"old queued")
                raise RuntimeError("synthetic speaker startup failure")

        def stop(self):
            calls.append(("stop", self.fail))
            self.is_active = False

        async def close_async(self):
            calls.append(("close", self.fail))

    async def scenario():
        mic = audio_io.MicrophoneStream(max_queue_size=8)
        old_loop, new_loop = DelayedLoop(), DelayedLoop()
        loop = [old_loop]
        actual_start = mic.start
        monkeypatch.setattr(mic, "start", lambda **kw: actual_start(loop[0]))
        first = lane.GeminiLiveVoiceSession(
            api_key="synthetic-not-a-key", credential_pool=None, model="gemini-test-live",
        )
        with pytest.raises(RuntimeError, match="synthetic speaker startup failure"):
            await first.run_live_loop(mic, Speaker(fail=True))
        old_device = devices[-1]
        assert old_device.closed and not mic.is_active and not first.is_active
        assert first.state == lane.LiveSessionState.FAILED
        assert calls == [("stop", True), ("close", True)]
        assert old_loop.jobs

        loop[0] = new_loop
        second = lane.GeminiLiveVoiceSession(
            api_key="synthetic-not-a-key", credential_pool=None, model="gemini-test-live",
        )
        monkeypatch.setattr(second, "_build_live_config", lambda: {})

        async def held_loop(*args):
            await asyncio.Event().wait()

        monkeypatch.setattr(second, "_audio_sender_loop", held_loop)
        monkeypatch.setattr(second, "_audio_receiver_loop", held_loop)
        stop = asyncio.Event()
        task = asyncio.create_task(second.run_live_loop(mic, Speaker(fail=False), stop_event=stop))
        try:
            await asyncio.wait_for(second._connected_event.wait(), timeout=2)
            new_device = devices[-1]
            assert new_device is not old_device and mic.is_active
            old_loop.flush()
            old_device.emit(b"old late")
            old_loop.flush()
            new_loop.flush()
            assert mic.queue_size == 0
            new_device.emit(b"fresh")
            new_loop.flush()
            assert await asyncio.wait_for(mic.read_chunk(), timeout=1) == b"fresh"
        finally:
            stop.set()
            await asyncio.wait_for(task, timeout=2)
        assert new_device.closed and not mic.is_active and not second.is_active
        assert second.state == lane.LiveSessionState.STOPPED
        assert calls == [("stop", True), ("close", True), ("stop", False), ("close", False)]

    asyncio.run(scenario())
