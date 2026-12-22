"""Generate timed captions from the cleared source's selected audio, not narration."""
from __future__ import annotations

import math
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from app.config import get_settings


def _caption_cues(segments, duration: float) -> list[dict]:
    cues = []
    words: list[dict] = []
    start = end = 0
    limit = math.floor(duration * 100)

    def flush():
        nonlocal words
        if words:
            cues.append({"start_seconds": start / 100, "end_seconds": end / 100,
                         "text": " ".join(word["text"] for word in words), "words": words})
            words = []

    for segment in segments:
        for word in getattr(segment, "words", None) or ():
            raw_text = getattr(word, "word", None)
            if not isinstance(raw_text, str):
                continue
            text = " ".join(raw_text.split())
            if not text or not any(ch.isalnum() for ch in text):
                continue
            begin, finish = getattr(word, "start", None), getattr(word, "end", None)
            if (
                not isinstance(begin, (int, float)) or isinstance(begin, bool)
                or not isinstance(finish, (int, float)) or isinstance(finish, bool)
            ):
                continue
            if not math.isfinite(begin) or not math.isfinite(finish) or begin >= duration or finish <= 0:
                continue
            begin = max(0, min(limit, round(begin * 100)))
            finish = min(limit, round(finish * 100))
            if words and (len(words) >= 5 or begin - end >= 36 or finish - start > 210):
                flush()
            begin = max(begin, end)
            if finish <= begin:
                continue
            if not words:
                start = begin
            end = finish
            words.append({"text": text, "start_seconds": begin / 100, "end_seconds": finish / 100})
    flush()
    if len(cues) > 100:
        raise ValueError("Automatic captions are too dense; supply reviewed timed cues")
    return cues


def transcribe_remix_trim(source: str | Path, start: float, duration: float) -> list[dict]:
    if not math.isfinite(start) or not math.isfinite(duration) or start < 0 or not 0 < duration < 60:
        raise ValueError("Invalid remix audio trim")
    settings = get_settings()
    clip = Path(source).resolve()
    media_root = settings.media_dir.resolve()
    if media_root not in clip.parents or not clip.is_file():
        raise ValueError("Remix audio must come from the verified local media library")

    with TemporaryDirectory(prefix="remix-asr-", dir=settings.data_dir) as folder:
        audio = Path(folder) / "trim.wav"
        try:
            subprocess.run(
                [settings.ffmpeg_bin, "-v", "error", "-nostdin", "-ss", str(start), "-i", str(clip),
                 "-t", str(duration), "-map", "0:a:0", "-vn", "-ac", "1", "-ar", "16000",
                 "-c:a", "pcm_s16le", str(audio)],
                check=True, capture_output=True, timeout=20,
            )
        except (OSError, subprocess.SubprocessError):
            raise ValueError("Could not read speech from the selected trim; supply timed captions") from None
        try:
            from app.services.source_analysis import _whisper
            model_name = str(getattr(settings, "viral_whisper_model", "") or "base")
            model = _whisper(model_name)
            segments, _ = model.transcribe(
                str(audio), beam_size=1, vad_filter=True, word_timestamps=True,
                condition_on_previous_text=False,
            )
            cues = _caption_cues(segments, duration)
        except Exception:
            raise ValueError("Automatic captioning failed; supply reviewed timed captions") from None
    if not cues:
        raise ValueError("No clear speech in this trim; supply reviewed timed captions")
    return cues
