"""TASK-P18-05: the owner's side of the live transcript.

The page renders both sides of a talk session in real time. FRIDAY's
side rides the SDK's transcription forwarding
(RoomOutputOptions.transcription_enabled=True in _start); the
owner's side rides the room data channel because the SDK forwards
agent-side transcription only. These tests pin the data-channel
contract the page consumer (VoiceCall.tsx) depends on:

- ``_user_transcript_payload``: one JSON payload per turn carrying
  the utterance id, the text as-is (Telugu included), and the final
  flag — partials and their final share the id so the panel settles
  the dimmed partial in place.
- ``_publish_user_transcript``: publishes reliably on the
  friday.user_transcript topic, and a publish failure is swallowed
  (False) — the transcript surface must never disturb the call.
"""
import asyncio
import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from friday.voice import livekit_worker as w  # noqa: E402


def test_payload_shape_partial_and_final_share_id():
    partial = json.loads(w._user_transcript_payload(3, "check Strat", False, "room-a"))
    final = json.loads(w._user_transcript_payload(3, "check Stratex", True, "room-a"))
    assert partial == {"id": "u-room-a-3", "text": "check Strat", "final": False}
    assert final == {"id": "u-room-a-3", "text": "check Stratex", "final": True}


def test_same_utterance_sequence_in_different_calls_has_distinct_ids():
    first_call = json.loads(w._user_transcript_payload(0, "first call", True, "call-a"))
    second_call = json.loads(w._user_transcript_payload(0, "second call", True, "call-b"))
    assert first_call["id"] != second_call["id"]


def test_payload_keeps_telugu_as_is():
    payload = w._user_transcript_payload(0, "నమస్కారం ఫ్రైడే", True)
    assert json.loads(payload)["text"] == "నమస్కారం ఫ్రైడే"


def test_publish_reliable_on_topic():
    calls = []

    async def publish_data(data, reliable=False, topic=None):
        calls.append((data, reliable, topic))

    room = SimpleNamespace(
        name="room-a",
        local_participant=SimpleNamespace(publish_data=publish_data)
    )
    ok = asyncio.run(w._publish_user_transcript(room, 1, "hello", True))
    assert ok is True
    assert len(calls) == 1
    data, reliable, topic = calls[0]
    assert reliable is True
    assert topic == w.USER_TRANSCRIPT_TOPIC == "friday.user_transcript"
    assert json.loads(data) == {"id": "u-room-a-1", "text": "hello", "final": True}


def test_publish_failure_is_swallowed():
    async def publish_data(data, reliable=False, topic=None):
        raise RuntimeError("room gone")

    room = SimpleNamespace(
        local_participant=SimpleNamespace(publish_data=publish_data)
    )
    assert asyncio.run(w._publish_user_transcript(room, 2, "hi", False)) is False


def test_partial_and_final_publish_in_order_even_if_partial_is_slow():
    async def scenario():
        first_started = asyncio.Event()
        release_first = asyncio.Event()
        sent = []

        async def publish_data(data, reliable=False, topic=None):
            payload = json.loads(data)
            if not payload["final"]:
                first_started.set()
                await release_first.wait()
            sent.append(payload)

        room = SimpleNamespace(
            name="room-order",
            local_participant=SimpleNamespace(publish_data=publish_data),
        )
        partial = asyncio.create_task(
            w._publish_user_transcript_in_order(
                None, room, 0, "check Stratex", False
            )
        )
        await first_started.wait()
        final = asyncio.create_task(
            w._publish_user_transcript_in_order(
                partial, room, 0, "check Stratex now", True
            )
        )
        await asyncio.sleep(0)
        assert sent == []
        release_first.set()
        assert await partial is True
        assert await final is True
        assert [item["final"] for item in sent] == [False, True]
        assert sent[-1]["text"] == "check Stratex now"

    asyncio.run(scenario())


def test_livekit_reconnect_rebinds_media_transcripts_and_disconnect_handlers():
    voice_call = (
        Path(__file__).resolve().parents[1] / "ui" / "components" / "VoiceCall.tsx"
    ).read_text(encoding="utf-8")

    assert "if (roomRef.current === targetRoom) roomRef.current = null;" in voice_call
    assert "bindRoomMediaHandlers(fresh);" in voice_call
    assert "bindDisconnectHandler(fresh);" in voice_call
    assert "connectingRoomRef.current = fresh;" in voice_call
    assert "connectingRoom?.disconnect();" in voice_call
    assert voice_call.index(
        "if (intentionalEndRef.current || superseded()) {\n                await fresh.disconnect();"
    ) < voice_call.index("await fresh.localParticipant.setMicrophoneEnabled")
    for event in (
        "TrackSubscribed",
        "TranscriptionReceived",
        "DataReceived",
        "TrackUnsubscribed",
        "ActiveSpeakersChanged",
        "ConnectionQualityChanged",
    ):
        assert f"targetRoom.on(RoomEvent.{event}" in voice_call
