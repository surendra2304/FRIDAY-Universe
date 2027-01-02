"""Synthetic full session ownership and close failures; no hardware or provider."""
import asyncio
from types import SimpleNamespace as N

import pytest

from friday.voice import gemini_live_session as lane


@pytest.mark.parametrize("mode,want_mic,want_spk,want_fail", [
    ("mic_status", True, False, True),
    ("mic_throw", True, False, True),
    ("spk_status", True, True, True),
    ("spk_throw", True, True, True),
    ("client_failure", False, False, True),
    ("pre_stopped", False, False, False),
    ("normal_stop", True, True, False),
    ("cancelled", True, True, False),
    ("cleanup_failure", True, True, True),
    ("spk_stop_failure", True, True, True),
    ("spk_close_fallback", True, True, False),
    ("spk_throw_cleanup", True, True, True),
])
def test_session_devices_are_retired_on_every_exit(monkeypatch, mode, want_mic, want_spk, want_fail):
    calls = []

    class Connect:
        async def __aenter__(self):
            calls.append("connect")
            return object()

        async def __aexit__(self, *args):
            calls.append("disconnect")

    def client(**kwargs):
        calls.append("client")
        if mode == "client_failure":
            raise RuntimeError("client creation")
        return N(aio=N(live=N(connect=lambda **kw: Connect())))

    class Mic:
        is_active = False
        error = None

        def start(self, **kwargs):
            calls.append("mic_start")
            self.is_active = True
            if mode == "mic_status":
                self.error = "failed"
            if mode == "mic_throw":
                raise RuntimeError("mic failure")

        async def stop_async(self):
            calls.append("mic_stop_async")
            if mode in {"cleanup_failure", "spk_throw_cleanup"}:
                raise RuntimeError("synthetic cleanup failure")
            self.is_active = False

        def stop(self):
            calls.append("mic_stop")
            if mode in {"cleanup_failure", "spk_throw_cleanup"}:
                raise RuntimeError("synthetic cleanup failure")
            self.is_active = False

    class Spk:
        is_active = False
        error = None

        def start(self):
            calls.append("spk_start")
            self.is_active = True
            if mode == "spk_status":
                self.error = "failed"
            if mode in {"spk_throw", "spk_throw_cleanup"}:
                raise RuntimeError("spk failure")

        def stop(self):
            calls.append("spk_stop")
            if mode == "spk_stop_failure":
                raise RuntimeError("synthetic stop failure")
            self.is_active = False

        async def close_async(self):
            calls.append("spk_close_async")
            if mode == "spk_close_fallback":
                raise RuntimeError("synthetic close failure")

        def close(self):
            calls.append("spk_close")

    async def scenario():
        session = lane.GeminiLiveVoiceSession(
            api_key="synthetic-not-a-real-key", credential_pool=None,
            model="gemini-test-live", max_retries=0, reconnect_delay=0,
        )
        monkeypatch.setattr(lane.genai, "Client", client)
        monkeypatch.setattr(session, "_build_live_config", lambda: {})

        async def held_loop(*args):
            await asyncio.Event().wait()

        monkeypatch.setattr(session, "_audio_sender_loop", held_loop)
        monkeypatch.setattr(session, "_audio_receiver_loop", held_loop)
        mic, spk = Mic(), Spk()
        stop = asyncio.Event()
        if mode == "pre_stopped":
            stop.set()
        task = asyncio.create_task(session.run_live_loop(mic, spk, stop_event=stop))
        if mode in {"normal_stop", "cancelled", "cleanup_failure", "spk_stop_failure", "spk_close_fallback"}:
            await asyncio.wait_for(session._connected_event.wait(), timeout=2)
            if mode == "cancelled":
                task.cancel()
            else:
                stop.set()
        if mode == "cancelled":
            with pytest.raises(asyncio.CancelledError):
                await asyncio.wait_for(task, timeout=2)
            assert task.cancelled()
        elif want_fail:
            with pytest.raises(Exception) as exc:
                await asyncio.wait_for(task, timeout=2)
            if mode == "spk_throw_cleanup":
                assert str(exc.value) == "spk failure"
            if mode in {"cleanup_failure", "spk_stop_failure"}:
                assert isinstance(exc.value, lane.VoiceError)
        else:
            await asyncio.wait_for(task, timeout=2)
        assert ("mic_start" in calls) is want_mic
        assert ("mic_stop_async" in calls) is want_mic
        assert ("spk_start" in calls) is want_spk
        assert ("spk_close_async" in calls) is want_spk
        if mode == "pre_stopped":
            assert not calls
        if mode in {"cleanup_failure", "spk_throw_cleanup"}:
            assert "mic_stop" in calls
        if mode == "spk_close_fallback":
            assert "spk_close" in calls
        assert not session.is_active
        assert session._session is None
        assert not session._connected_event.is_set()
        assert session.state == (lane.LiveSessionState.FAILED if want_fail else lane.LiveSessionState.STOPPED)

    asyncio.run(scenario())
