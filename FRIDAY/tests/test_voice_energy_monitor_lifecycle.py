"""Native RTC lifecycle and content-free audio-hop evidence.

No provider, remote room, private records, or network access is needed.
"""
import asyncio
import logging
import struct
from types import SimpleNamespace

import pytest
from livekit import rtc
from livekit.rtc._ffi_client import FfiClient
from friday.voice import livekit_worker as worker


def _subscriber_ids():
    # Exact native SDK fixture: capture only local FFI subscription identities.
    return {id(item[0]) for item in FfiClient.instance.queue._subscribers}


async def _wait_until(predicate, timeout=1.0):
    deadline = asyncio.get_running_loop().time() + timeout
    while not predicate():
        assert asyncio.get_running_loop().time() < deadline, "fixture did not start"
        await asyncio.sleep(.01)


async def _native_cancel_once(force_close_failure=False):
    source = rtc.AudioSource(24000, 1)
    track = rtc.LocalAudioTrack.create_audio_track("offline-energy-fixture", source)
    before = _subscriber_ids()
    task = asyncio.create_task(worker._monitor_input_energy(track, worker._new_input_watch()))
    try:
        await _wait_until(lambda: bool(_subscriber_ids() - before))
        assert len(_subscriber_ids() - before) == 1
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)
        assert _subscriber_ids() == before, "native FFI queue outlived monitor cancellation"
        assert not list(track._audio_streams), "track retained closed monitor stream"
    finally:
        if not task.done():
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
        # Keep a failing old-revision baseline from leaking into other tests.
        for stream in list(track._audio_streams):
            if force_close_failure:
                # Native fallback itself is under test; avoid masking the result.
                await worker._release_native_energy_monitor(stream)
            else:
                await asyncio.wait_for(stream.aclose(), 2)
        await source.aclose()


def test_native_energy_monitor_cancel_releases_ffi_before_next_job():
    # Separate event loops emulate the THREAD executor's successive jobs.
    # The original worker leaves its native queue attached after cancellation.
    asyncio.run(_native_cancel_once())
    asyncio.run(_native_cancel_once())


def test_native_energy_monitor_failed_close_detaches_own_queue(monkeypatch):
    original = rtc.AudioStream.aclose

    async def broken_close(self):
        raise RuntimeError("fixture native close failed before disposal")

    monkeypatch.setattr(rtc.AudioStream, "aclose", broken_close)
    try:
        asyncio.run(_native_cancel_once(force_close_failure=True))
    finally:
        monkeypatch.setattr(rtc.AudioStream, "aclose", original)


def test_unsubscribe_shutdown_race_waits_once_and_disables_new_monitors(monkeypatch):
    async def go():
        started = []
        closing = []
        closed = []
        gate = asyncio.Event()

        async def monitor(track, watch):
            started.append(track)
            try:
                await asyncio.Future()
            finally:
                closing.append(track)
                await gate.wait()
                closed.append(track)

        monkeypatch.setattr(worker, "_monitor_input_energy", monitor)
        monitors = worker._InputEnergyMonitors({})
        monitors.start("same-track", "first")
        await _wait_until(lambda: started == ["first"])
        monitors.stop("same-track")
        await _wait_until(lambda: closing == ["first"])
        # A replacement track can arrive while old native closure settles.
        monitors.start("same-track", "second")
        await _wait_until(lambda: started == ["first", "second"])
        waiter = asyncio.create_task(monitors.close())
        await _wait_until(lambda: closing == ["first", "second"])
        # A participant-left callback can be cancelled while the actual SDK
        # job shutdown callback still needs to await the same native closures.
        waiter.cancel()
        await asyncio.gather(waiter, return_exceptions=True)
        assert closed == []
        monitors.start("late-track", "must-not-start")
        gate.set()
        await asyncio.wait_for(monitors.close(), timeout=1)
        await monitors.close()
        assert started == ["first", "second"]
        assert len(closed) == 2 and set(closed) == {"first", "second"}
        assert not monitors._active and not monitors._retiring

    asyncio.run(go())


def test_content_free_energy_counts_distinguish_silence_and_successful_sends(caplog):
    class FakeGenAI:
        def __init__(self):
            self.fail = False

        async def send_realtime_input(self, *, audio):
            if self.fail:
                raise RuntimeError("fixture wire failure")
            return "sent"

    class FakePlugin:
        def __init__(self):
            self._active_session = FakeGenAI()
            self.queued = []

        def push_audio(self, frame):
            return frame

        def _send_client_event(self, event):
            self.queued.append(event)

    async def go():
        counters = worker._new_frame_counters("fixture")
        plugin = FakePlugin()
        assert worker._wrap_plugin_session(plugin, counters)
        silence = SimpleNamespace(data=struct.pack("<80h", *([0] * 80)))
        above = SimpleNamespace(data=struct.pack("<80h", *([-1000, 1000] * 40)))
        unknown = SimpleNamespace(data=b"x")
        for audio in (silence, above, unknown):
            plugin._send_client_event(SimpleNamespace(audio=audio))
            assert await plugin._active_session.send_realtime_input(audio=audio) == "sent"
        plugin._send_client_event(SimpleNamespace(audio=above))
        plugin._active_session.fail = True
        with pytest.raises(RuntimeError):
            await plugin._active_session.send_realtime_input(audio=above)
        assert counters["plugin_send_audio_events"] == 4
        assert counters["plugin_sent_audio_events"] == 3
        assert counters["plugin_queued_energy_events"] == 2
        assert counters["plugin_sent_energy_events"] == 1
        assert counters["plugin_queued_unknown_energy_events"] == 1
        assert counters["plugin_sent_unknown_energy_events"] == 1
        assert counters["plugin_shed_silence_events"] == 0
        session = object()
        worker._register_frame_counters(session, counters)
        worker._journal_frame_counters(session, "fixture", drop=True)

    with caplog.at_level(logging.INFO, logger="friday.voice"):
        asyncio.run(go())
    assert "plugin_queued_energy_events=2" in caplog.text
    assert "plugin_sent_energy_events=1" in caplog.text
    assert "fixture wire failure" not in caplog.text
    assert "data=" not in caplog.text
