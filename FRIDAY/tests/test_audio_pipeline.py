"""Unit tests for real-time audio pipeline, buffers, diagnostics, queues, and device error recovery."""

import asyncio
import struct
from types import SimpleNamespace
from unittest import mock

import pytest
import friday.voice.audio_io as audio_io

from friday.voice.audio_io import (
    MicrophoneStream,
    MockMicrophoneStream,
    MockSpeakerStream,
    SpeakerStream,
    check_device_availability,
    compute_pcm_rms,
    get_audio_diagnostics,
    normalize_audio_device,
)


def test_audio_diagnostics_structure():
    """Verify audio device diagnostics returns structured hardware information."""
    diag = get_audio_diagnostics()
    assert "driver_available" in diag
    assert isinstance(diag["driver_available"], bool)
    assert "devices" in diag
    assert isinstance(diag["devices"], list)


def test_audio_diagnostics_when_native_backend_is_unavailable(monkeypatch):
    monkeypatch.setattr(audio_io, "sd", None)
    monkeypatch.setattr(audio_io, "_AUDIO_BACKEND_ERROR", "audio backend unavailable: OSError")

    diag = audio_io.get_audio_diagnostics()
    available, error = audio_io.check_device_availability("input")

    assert diag["driver_available"] is False
    assert diag["error"] == "audio backend unavailable: OSError"
    assert available is False
    assert error == "audio backend unavailable: OSError"


def test_check_device_availability():
    """Verify check_device_availability handles input and output queries cleanly."""
    in_ok, in_err = check_device_availability("input")
    out_ok, out_err = check_device_availability("output")
    assert isinstance(in_ok, bool)
    assert isinstance(out_ok, bool)

    # Invalid query
    inv_ok, inv_err = check_device_availability("invalid_type")
    assert inv_ok is False
    assert "Unknown device type" in inv_err


def test_normalize_audio_device_from_env_values():
    """Verify configured device selectors can be indexes or names."""
    assert normalize_audio_device(None) is None
    assert normalize_audio_device("") is None
    assert normalize_audio_device("  ") is None
    assert normalize_audio_device("2") == 2
    assert normalize_audio_device(3) == 3
    assert normalize_audio_device("Microphone Array") == "Microphone Array"


def test_microphone_stream_chunk_sizing():
    """Verify microphone calculates block size correctly based on duration ms."""
    mic = MicrophoneStream(sample_rate=16000, chunk_duration_ms=100)
    assert mic.sample_rate == 16000
    assert mic.channels == 1
    assert mic.block_size == 1600  # 16000 * 0.1s = 1600 samples

    mic2 = MicrophoneStream(sample_rate=16000, chunk_duration_ms=25)
    assert mic2.block_size == 400  # 16000 * 0.025s = 400 samples


def test_speaker_stream_buffering_and_purge():
    """Verify speaker stream enqueues chunks and purges queue immediately on interruption."""
    spk = SpeakerStream(sample_rate=24000, prebuffer_ms=0)
    spk._active = True

    chunk_a = b"\x01\x02" * 100
    chunk_b = b"\x03\x04" * 100

    spk.play_chunk(chunk_a)
    spk.play_chunk(chunk_b)
    assert spk.queue_size == 2
    assert spk.played_chunks == 2

    # Barge-in interruption
    spk.stop()
    assert spk.queue_size == 0


def test_speaker_stream_flush_releases_short_prebuffered_response():
    """Verify short responses below the jitter threshold are playable at turn completion."""
    spk = SpeakerStream(sample_rate=24000, prebuffer_ms=100)
    spk._active = True

    short_chunk = b"\x01\x02" * 100
    spk.play_chunk(short_chunk)

    assert spk.played_chunks == 0
    assert spk.queue_size == 1

    spk.flush()

    assert spk.played_chunks == 1
    assert spk.queue_size == 1


def _fixture_speaker(monkeypatch, **kwargs):
    """Start the actual SpeakerStream with a fake PortAudio callback sink."""
    callbacks = []
    def output_stream(**options):
        callbacks.append(options["callback"])
        return SimpleNamespace(start=lambda: None, stop=lambda: None, close=lambda: None)
    monkeypatch.setattr(audio_io, "sd", SimpleNamespace(RawOutputStream=output_stream))
    spk = SpeakerStream(**kwargs)
    spk.start()
    assert spk.is_active
    def play(frames):
        data = bytearray(frames * 2 * spk.channels)
        callbacks[0](data, frames, None, None)
        return bytes(data)
    return spk, play


def test_speaker_stream_overflow_protection(monkeypatch):
    """A backed-up packet queue must preserve opening, middle and tail PCM."""
    spk, play = _fixture_speaker(monkeypatch, sample_rate=1000, max_buffer_chunks=2, prebuffer_ms=0)
    a, b, c, d = (bytes([n, 0]) * 2 for n in range(1, 5))
    for chunk in (a, b, c):
        assert spk.play_chunk(chunk) is True
    assert spk.overflow_count == 1
    assert play(3) == a + b[:2]  # partial remainder, queued tail follows
    assert spk.play_chunk(d) is True  # never overtake the older coalesced tail
    assert play(5) == b[2:] + c + d
    assert spk.queue_size == 0
    assert spk._pending_bytes == 0


def test_speaker_jitter_flush_preserves_order_under_pressure(monkeypatch):
    spk, play = _fixture_speaker(monkeypatch, sample_rate=1000, max_buffer_chunks=1, prebuffer_ms=2)
    a, b, c = b"\x01\x00"*2, b"\x02\x00"*2, b"\x03\x00"
    assert spk.play_chunk(a)
    assert spk.play_chunk(b)  # full packet slots, combined tail
    assert spk.play_chunk(c)  # short final PCM held in jitter prebuffer
    spk.flush()
    assert play(5) == a+b+c
    assert spk.queue_size == 0


def test_speaker_hard_cap_interrupts_without_splicing_and_recovers(monkeypatch):
    spk, play = _fixture_speaker(monkeypatch, sample_rate=1000, max_buffer_chunks=1,
                                 prebuffer_ms=0, max_buffer_seconds=0.005)
    mic = MicrophoneStream()
    spk.set_echo_mute_target(mic)
    assert spk.play_chunk(b"\x01\x00"*3)
    assert mic.is_muted
    assert spk.play_chunk(b"\x02\x00"*2)
    assert spk.play_chunk(b"\x03\x00") is False
    assert spk.overflow_abort_count == 1
    assert spk.queue_size == 0 and spk._pending_bytes == 0
    assert not mic.is_muted
    assert "interrupted" in spk.error
    assert spk.play_chunk(b"\x04\x00") is False  # no suffix from failed turn
    assert play(4) == bytes(8)
    spk.flush()  # new turn boundary
    assert spk.play_chunk(b"\x05\x00"*2)
    assert play(2) == b"\x05\x00"*2
    assert spk.error is None


def test_barge_in_purges_coalesced_tail_and_partial_frame(monkeypatch):
    spk, play = _fixture_speaker(monkeypatch, sample_rate=1000, max_buffer_chunks=1, prebuffer_ms=0)
    for n in (1, 2, 3):
        assert spk.play_chunk(bytes([n, 0])*3)
    assert play(1) == b"\x01\x00"
    spk.stop()
    assert spk.queue_size == 0 and spk._pending_bytes == 0
    assert play(4) == bytes(8)
    assert spk.play_chunk(b"\x06\x00"*2)
    assert play(2) == b"\x06\x00"*2


@pytest.mark.anyio
async def test_mock_microphone_stream_async_iter():
    """Verify MockMicrophoneStream yields predefined PCM chunks asynchronously."""
    chunks = [b"chunk_1", b"chunk_2", b"chunk_3"]
    mock_mic = MockMicrophoneStream(sample_rate=16000, chunks=chunks)
    mock_mic.start()

    collected = []
    async for c in mock_mic.iter_chunks():
        collected.append(c)

    assert collected == chunks
    mock_mic.stop()
    assert not mock_mic.is_active


def test_mock_speaker_stream_playback_and_interruption():
    """Verify MockSpeakerStream stores chunks and clears on interruption."""
    mock_spk = MockSpeakerStream(sample_rate=24000)
    mock_spk.start()

    mock_spk.play_chunk(b"audio_part_1")
    mock_spk.play_chunk(b"audio_part_2")
    assert len(mock_spk.played_chunks) == 2
    assert mock_spk.queue_size == 2

    mock_spk.stop()
    assert len(mock_spk.played_chunks) == 0
    assert mock_spk.interrupted_count == 1
    mock_spk.close()
    assert not mock_spk.is_active


def test_mock_stream_simulated_errors():
    """Verify mock audio streams properly simulate initialization and device errors."""
    mock_mic = MockMicrophoneStream(simulate_error="Permission Denied: Microphone Access")
    mock_mic.start()
    assert not mock_mic.is_active
    assert mock_mic.error == "Permission Denied: Microphone Access"

    mock_spk = MockSpeakerStream(simulate_error="Audio device busy (exclusive mode)")
    mock_spk.start()
    assert not mock_spk.is_active
    assert mock_spk.error == "Audio device busy (exclusive mode)"


def test_microphone_device_failure_handling(monkeypatch):
    """Verify MicrophoneStream gracefully records error state on device failure."""
    backend = SimpleNamespace(RawInputStream=mock.Mock(side_effect=RuntimeError("Device Busy")))
    monkeypatch.setattr(audio_io, "sd", backend)
    mic = MicrophoneStream(sample_rate=16000)
    mic.start()
    assert not mic.is_active
    assert mic.error is not None
    assert "Device Busy" in mic.error


def test_speaker_device_failure_handling(monkeypatch):
    """Verify SpeakerStream gracefully records error state on device failure."""
    backend = SimpleNamespace(RawOutputStream=mock.Mock(side_effect=RuntimeError("Device Disconnected")))
    monkeypatch.setattr(audio_io, "sd", backend)
    spk = SpeakerStream(sample_rate=24000, prebuffer_ms=0)
    spk.start()
    assert not spk.is_active
    assert spk.error is not None
    assert "Device Disconnected" in spk.error


@pytest.mark.anyio
async def test_concurrent_mic_and_speaker_pipeline():
    """Verify simultaneous non-blocking microphone capture and speaker streaming."""
    mic = MockMicrophoneStream(sample_rate=16000, chunks=[b"in_1", b"in_2"])
    spk = MockSpeakerStream(sample_rate=24000)

    mic.start()
    spk.start()

    async def mic_reader():
        chunks = []
        async for c in mic.iter_chunks():
            chunks.append(c)
        return chunks

    async def spk_player():
        for i in range(3):
            spk.play_chunk(f"out_{i}".encode())
            await asyncio.sleep(0.01)

    mic_res, _ = await asyncio.gather(mic_reader(), spk_player())
    assert mic_res == [b"in_1", b"in_2"]
    assert len(spk.played_chunks) == 3


def test_compute_pcm_rms_accuracy():
    """Verify RMS energy calculation handles silence, noise, and clipping."""
    assert compute_pcm_rms(b"") == 0.0
    silence = b"\x00\x00" * 400
    assert compute_pcm_rms(silence) == 0.0

    loud = struct.pack("<400h", *[5000] * 400)
    assert 4990 < compute_pcm_rms(loud) < 5010
