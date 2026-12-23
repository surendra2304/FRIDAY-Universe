"""Assert retired speaker callbacks cannot touch current playback or mic state."""
from types import SimpleNamespace

import pytest

from friday.voice import audio_io


class FakeOutput:
    def __init__(self, callback, **kwargs):
        self.callback = callback

    def start(self):
        pass

    def stop(self):
        pass

    def close(self):
        pass

    def sample(self, status=None):
        output = bytearray(4)
        self.callback(output, 2, None, status)
        return bytes(output)


class FakeMic:
    def __init__(self):
        self.muted = False

    def set_muted(self, value):
        self.muted = value


@pytest.fixture
def speaker(monkeypatch):
    monkeypatch.setattr(audio_io, "sd", SimpleNamespace(RawOutputStream=FakeOutput))
    stream = audio_io.SpeakerStream(prebuffer_ms=0)
    mic = FakeMic()
    stream.set_echo_mute_target(mic)
    yield stream, mic
    stream.close()


@pytest.mark.asyncio
@pytest.mark.parametrize("async_close", [False, True])
async def test_retired_speaker_cannot_consume_new_audio_or_unmute(speaker, async_close):
    stream, mic = speaker
    stream.start()
    old = stream._stream
    stream.play_chunk(b"abcd")
    assert old.sample() == b"abcd"
    if async_close:
        await stream.close_async()
    else:
        stream.close()
    assert old.sample() == bytes(4)
    stream.start()
    fresh = stream._stream
    stream.play_chunk(b"efgh")
    before = (stream.played_bytes, stream.underflow_count)
    assert old.sample(SimpleNamespace(output_underflow=True)) == bytes(4)
    for _ in range(4):
        assert old.sample() == bytes(4)
    assert (stream.played_bytes, stream.underflow_count) == before
    assert mic.muted and stream.queue_size == 1
    assert fresh.sample() == b"efgh"
    fresh.sample()
    fresh.sample()
    assert mic.muted is False


def test_interrupt_purges_without_retiring_current_stream(speaker):
    stream, mic = speaker
    stream.start()
    device = stream._stream
    stream.play_chunk(b"abcdefgh")
    assert device.sample() == b"abcd"
    stream.stop()
    assert not mic.muted
    assert device.sample() == bytes(4)
    stream.play_chunk(b"ijkl")
    assert device.sample() == b"ijkl"
    stream.close()
    stream.play_chunk(b"mnop")
    stream.flush()
    assert stream.queue_size == 0
    assert device.sample() == bytes(4)
