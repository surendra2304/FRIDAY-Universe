"""Exercise the actual SDK per-turn receiver and FRIDAY lifecycle without network/audio."""
import asyncio
from types import SimpleNamespace as N

import pytest
from google.genai.live import AsyncSession

from friday.voice import gemini_live_session as lane


def _content(text, complete=False, status=None):
    return N(
        input_transcription=None, output_transcription=N(text=text),
        model_turn=None, interrupted=False, turn_complete=complete,
        interaction_status=status,
    )


def _message(content=None, goaway=None):
    return N(server_content=content, go_away=goaway,
             session_resumption_update=None, tool_call=None, tool_call_cancellation=None)


@pytest.mark.parametrize("case", ["normal", "eof", "goaway", "receiver_error", "sender_error", "stop_backoff"])
def test_live_session_respects_sdk_turn_boundaries_and_retry_budget(monkeypatch, case):
    connections, disconnected, turns, boundaries = [], [], [], []
    cleanup = []

    class Wire:
        # Exact installed Google SDK receive implementation; only replace the
        # underlying socket receive with deterministic messages.
        receive = AsyncSession.receive

        def __init__(self, events):
            self.events = list(events)

        async def _receive(self):
            if self.events:
                item = self.events.pop(0)
                if isinstance(item, Exception):
                    raise item
                return item
            if case in {"normal", "sender_error"}:
                await asyncio.Event().wait()
            return None

    class Mic:
        is_active = True
        error = None
        is_muted = False

        def start(self, **kwargs):
            pass

        async def read_chunk(self):
            if case == "sender_error":
                raise RuntimeError("synthetic sender fault")
            await asyncio.Event().wait()

        async def stop_async(self):
            cleanup.append("mic")

        def stop(self):
            cleanup.append("mic_sync")

    class Speaker:
        is_active = True
        error = None
        is_playing = False
        queue_size = 0

        def start(self):
            pass

        def flush(self):
            pass

        def stop(self):
            cleanup.append("speaker_stop")

        async def close_async(self):
            cleanup.append("speaker_close")

        def close(self):
            cleanup.append("speaker_close_sync")

    async def scenario():
        stop, reconnecting = asyncio.Event(), asyncio.Event()

        class Connect:
            async def __aenter__(self):
                connections.append(True)
                # Independent hard guard for broken baseline: do not allow a
                # regression to hammer synthetic connections indefinitely.
                if len(connections) >= 4:
                    stop.set()
                if case == "normal":
                    events = [
                        _message(_content("first", True)),
                        _message(_content("second ", True, "IN_PROGRESS")),
                        _message(_content("done", False, "IDLE")),
                    ]
                elif case == "goaway":
                    events = [_message(goaway=object())]
                elif case == "receiver_error":
                    events = [RuntimeError("synthetic receiver fault")]
                else:
                    events = []
                return Wire(events)

            async def __aexit__(self, *args):
                disconnected.append(True)

        monkeypatch.setattr(lane.genai, "Client", lambda **kw: N(
            aio=N(live=N(connect=lambda **args: Connect())),
        ))

        def on_state(old, new):
            if new == lane.LiveSessionState.RECONNECTING:
                reconnecting.set()

        session = lane.GeminiLiveVoiceSession(
            api_key="synthetic-not-a-key", credential_pool=None,
            model="gemini-test-live", max_retries=2,
            reconnect_delay=10 if case == "stop_backoff" else 0.001,
            on_state_change=on_state,
        )
        monkeypatch.setattr(session, "_build_live_config", lambda: {})

        def turn_complete(user, answer):
            turns.append(answer)
            if len(turns) == 2:
                stop.set()

        task = asyncio.create_task(session.run_live_loop(
            Mic(), Speaker(), on_turn_complete=turn_complete, stop_event=stop,
            on_server_content=lambda content: boundaries.append(bool(content.turn_complete)),
        ))
        if case == "stop_backoff":
            try:
                await asyncio.wait_for(reconnecting.wait(), timeout=1)
            finally:
                stop.set()
            await asyncio.wait_for(task, timeout=1)
            assert len(connections) == 1
            assert session.state == lane.LiveSessionState.STOPPED
        elif case == "normal":
            await asyncio.wait_for(task, timeout=2)
            assert len(connections) == 1
            assert turns == ["first", "second done"]
            assert boundaries == [True, False, True]
            assert session.state == lane.LiveSessionState.STOPPED
        else:
            with pytest.raises(lane.LLMProviderError):
                await asyncio.wait_for(task, timeout=2)
            assert len(connections) == 3
            assert session.state == lane.LiveSessionState.FAILED
        assert len(disconnected) == len(connections)
        assert cleanup == ["mic", "speaker_stop", "speaker_close"]
        assert not session.is_active and session._session is None
        assert not session._connected_event.is_set()

    asyncio.run(scenario())
