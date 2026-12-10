"""Recorded recovery audio must not strand a voice job on a stalled sink."""
import asyncio
from types import SimpleNamespace

import pytest

from friday.voice import livekit_worker as worker


@pytest.mark.asyncio
@pytest.mark.parametrize("blocked_at", ["publish", "frame", "drain"])
async def test_failed_playout_releases_the_voice_track_and_source(monkeypatch, blocked_at):
    entered = asyncio.Event()
    events = []

    async def stall(stage):
        if stage == blocked_at:
            entered.set()
            await asyncio.Future()

    class Source:
        def __init__(self, *_):
            pass

        async def capture_frame(self, _frame):
            await stall("frame")

        async def wait_for_playout(self):
            await stall("drain")

        async def aclose(self):
            events.append("closed")

    class Participant:
        async def publish_track(self, _track, _options):
            await stall("publish")

        async def unpublish_track(self, sid):
            events.append(f"unpublished:{sid}")

    fake_rtc = SimpleNamespace(
        AudioSource=Source,
        LocalAudioTrack=SimpleNamespace(create_audio_track=lambda *_: SimpleNamespace(sid="owned-track")),
        TrackPublishOptions=lambda **opts: opts,
        TrackSource=SimpleNamespace(SOURCE_MICROPHONE=1),
        AudioFrame=lambda **frame: frame,
    )
    monkeypatch.setattr(worker, "_rtc", fake_rtc)
    monkeypatch.setattr(worker, "_read_fixed_line", lambda _name: (b"\x00\x00" * 480, 24000, 0.02))
    monkeypatch.setattr(worker, "_FIXED_LINE_PLAYBACK_SLACK_S", 0.03, raising=False)
    room = SimpleNamespace(local_participant=Participant())
    assert await asyncio.wait_for(worker._play_fixed_line(room, "fixture"), timeout=0.4) is False
    assert entered.is_set()
    assert events == ["unpublished:owned-track", "closed"]


@pytest.mark.asyncio
@pytest.mark.parametrize("line", ["greeting", "voice_unavailable"])
async def test_real_sdk_drains_shipped_wav_at_its_normal_pace(line):
    # This uses the real SDK AudioSource and recording bytes, but does not
    # claim the room-boundary double represents remote WebRTC delivery.
    import os
    from array import array
    from time import monotonic

    if os.environ.get("FRIDAY_TEST_NATIVE_PLAYOUT") != "1":
        pytest.skip("opt in to real, wall-clock SDK audio playout")
    if worker._rtc is None:
        pytest.fail("real LiveKit SDK is required for the opted-in check")

    class RoomBoundary:
        def __init__(self):
            self.local_participant = self
            self.events = []

        async def publish_track(self, track, options):
            self.events.append(("published", track.name, options.source))

        async def unpublish_track(self, _sid):
            self.events.append(("unpublished",))

    room = RoomBoundary()
    raw, _, duration = worker._read_fixed_line(line)
    samples = array("h", raw)
    assert sum(x*x for x in samples) / len(samples) > 100**2
    started = monotonic()
    assert await worker._play_fixed_line(room, line) is True
    elapsed = monotonic() - started
    assert duration * 0.85 <= elapsed <= duration + worker._FIXED_LINE_PLAYBACK_SLACK_S
    assert room.events == [
        ("published", f"friday-{line}", worker._rtc.TrackSource.SOURCE_MICROPHONE),
        ("unpublished",),
    ]
