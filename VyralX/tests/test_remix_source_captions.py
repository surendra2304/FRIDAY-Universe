"""Remix auto captions come from the selected source audio only."""

import shutil
import subprocess
import wave
from types import SimpleNamespace as Row

import pytest

from app.services import remix_captions, source_analysis


def test_word_timings_split_at_silence_and_clamp_to_trim():
    segment = Row(words=[
        Row(word="First", start=0.0, end=0.22),
        Row(word="line", start=0.22, end=0.44),
        Row(word="Second", start=1.0, end=1.25),
        Row(word=" line", start=1.25, end=1.93),
        Row(word="outside", start=1.95, end=2.12),
        Row(word="broken", start=float("nan"), end=2.0),
    ])
    assert remix_captions._caption_cues([segment], 1.8) == [
        {"start_seconds": 0.0, "end_seconds": 0.44, "text": "First line", "words": [
            {"text": "First", "start_seconds": 0.0, "end_seconds": 0.22},
            {"text": "line", "start_seconds": 0.22, "end_seconds": 0.44},
        ]},
        {"start_seconds": 1.0, "end_seconds": 1.8, "text": "Second line", "words": [
            {"text": "Second", "start_seconds": 1.0, "end_seconds": 1.25},
            {"text": "line", "start_seconds": 1.25, "end_seconds": 1.8},
        ]},
    ]


@pytest.mark.parametrize("speech", [True, False])
def test_real_ffmpeg_extracts_only_the_selected_audio_for_captioning(tmp_path, monkeypatch, speech):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        pytest.skip("ffmpeg required")
    source = tmp_path / "source.wav"
    subprocess.run(
        [ffmpeg, "-v", "error", "-f", "lavfi", "-i", "sine=frequency=300:duration=4", str(source)],
        check=True, timeout=15,
    )
    monkeypatch.setattr(remix_captions, "get_settings", lambda: Row(
        media_dir=tmp_path, data_dir=tmp_path, ffmpeg_bin=ffmpeg, viral_whisper_model="base",
    ))
    inspected = []

    class Recognizer:
        def transcribe(self, path, **kwargs):
            assert kwargs["word_timestamps"] and kwargs["vad_filter"]
            with wave.open(path, "rb") as wav:
                inspected.append((wav.getframerate(), wav.getnchannels(), wav.getnframes()))
            words = [Row(word="original", start=0.1, end=0.4),
                     Row(word="speech", start=0.4, end=0.8)] if speech else []
            return [Row(words=words)], None

    monkeypatch.setattr(source_analysis, "_whisper", lambda _name: Recognizer())
    if speech:
        assert remix_captions.transcribe_remix_trim(source, 1.1, 1.5) == [
            {"start_seconds": 0.1, "end_seconds": 0.8, "text": "original speech", "words": [
                {"text": "original", "start_seconds": 0.1, "end_seconds": 0.4},
                {"text": "speech", "start_seconds": 0.4, "end_seconds": 0.8},
            ]},
        ]
    else:
        with pytest.raises(ValueError, match="No clear speech"):
            remix_captions.transcribe_remix_trim(source, 1.1, 1.5)
    assert inspected == [(16000, 1, 24000)]
    assert not list(tmp_path.glob("remix-asr-*"))
