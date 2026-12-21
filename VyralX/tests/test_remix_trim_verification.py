"""Shorts review accepts encoder rounding, not a different-length clip."""

import shutil
import subprocess

import pytest


def test_shorts_review_rejects_duration_drift_from_requested_trim(tmp_path, monkeypatch):
    from app import worker

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not shutil.which("ffprobe"):
        pytest.skip("FFmpeg and FFprobe required")
    monkeypatch.setattr(worker, "analyze_media_signals", lambda *args, **kwargs: {"fixture": True})

    def clip(name, duration, size="90x160"):
        path = tmp_path / name
        subprocess.run(
            [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi",
             "-i", f"color=c=black:s={size}:r=25", "-t", str(duration), "-c:v", "mpeg4", str(path)],
            check=True,
        )
        return path

    options = {
        "remix_source_video_id": "fixture", "trim_start_seconds": 3, "trim_end_seconds": 4,
    }
    ok = clip("near.mp4", 1.12)
    assert worker._verify_rendered_video(str(ok), ok, dict(options))["duration_seconds"] > 1
    for file in (clip("short.mp4", 0.60), clip("long.mp4", 1.80)):
        with pytest.raises(ValueError, match="does not match the requested trim"):
            worker._verify_rendered_video(str(file), file, dict(options))

    # Non-remix renders do not acquire the 60-second or trim restriction.
    assert worker._verify_rendered_video(str(file), file, {})["duration_seconds"] > 1

    # The review file itself must be portrait; source metadata is not enough.
    for size in ("160x90", "100x100"):
        wrong = clip(f"{size}.mp4", 1, size)
        with pytest.raises(ValueError, match="not portrait"):
            worker._verify_rendered_video(str(wrong), wrong, dict(options))
        assert worker._verify_rendered_video(str(wrong), wrong, {})["width"] >= 100
