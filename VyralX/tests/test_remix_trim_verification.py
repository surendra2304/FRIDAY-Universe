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

    damaged = tmp_path / "damaged.mp4"
    contents = bytearray(ok.read_bytes())
    # Preserve the container's stream metadata and timestamps but damage
    # its encoded samples. A metadata probe alone still accepts this file.
    tag = contents.index(b"mdat")
    size = int.from_bytes(contents[tag - 4:tag], "big")
    start, end = tag + 4, tag - 4 + size
    assert end <= len(contents) and end > start
    start += (end - start) // 2
    contents[start:end] = bytes(end - start)
    damaged.write_bytes(contents)
    meta = worker.probe_media(damaged)
    assert meta["duration_seconds"] > 1 and (meta["width"], meta["height"]) == (90, 160)
    with pytest.raises(ValueError, match="unable to decode"):
        worker._verify_rendered_video(str(damaged), damaged, dict(options))

    # The soundtrack can make a truncated video look full-length at the
    # container level. Its presence must not mask missing source footage.
    for name, video_seconds in (("balanced-mux", 1), ("audio-tail", 0.4)):
        muxed = tmp_path / f"{name}.mp4"
        subprocess.run(
            [ffmpeg, "-hide_banner", "-loglevel", "error",
             "-f", "lavfi", "-i", f"color=c=black:s=90x160:r=25:d={video_seconds}",
             "-f", "lavfi", "-i", "sine=frequency=440:duration=1",
             "-c:v", "mpeg4", "-c:a", "aac", str(muxed)],
            check=True,
        )
        assert 0.99 <= worker.probe_media(muxed)["duration_seconds"] <= 1.02
        if name == "balanced-mux":
            assert worker._verify_rendered_video(str(muxed), muxed, dict(options))["audio_stream_count"] == 1
        else:
            with pytest.raises(ValueError, match="video stream does not cover the requested trim"):
                worker._verify_rendered_video(str(muxed), muxed, dict(options))

    rotated = tmp_path / "rotated-landscape.mp4"
    rotation_command = subprocess.run(
        [ffmpeg, "-hide_banner", "-loglevel", "error", "-display_rotation:v:0", "90",
         "-i", str(ok), "-c", "copy", str(rotated)],
        capture_output=True,
    )
    if rotation_command.returncode:
        subprocess.run(
            [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(ok),
             "-c", "copy", "-metadata:s:v:0", "rotate=90", str(rotated)],
            check=True,
        )
    assert worker.probe_media(rotated)["width"] < worker.probe_media(rotated)["height"]
    with pytest.raises(ValueError, match="not portrait"):
        worker._verify_rendered_video(str(rotated), rotated, dict(options))

    stretched = tmp_path / "stretched-landscape.mp4"
    subprocess.run(
        [ffmpeg, "-hide_banner", "-loglevel", "error", "-f", "lavfi",
         "-i", "color=c=black:s=90x160:r=25:d=1", "-vf", "setsar=2/1",
         "-c:v", "mpeg4", str(stretched)],
        check=True,
    )
    assert worker.probe_media(stretched)["width"] < worker.probe_media(stretched)["height"]
    with pytest.raises(ValueError, match="not portrait"):
        worker._verify_rendered_video(str(stretched), stretched, dict(options))


def test_remix_requires_soundtrack_to_cover_footage(tmp_path):
    from app import worker

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not shutil.which("ffprobe"):
        pytest.skip("FFmpeg and FFprobe required")
    options = {
        "remix_source_video_id": "fixture", "trim_start_seconds": 0,
        "trim_end_seconds": 1, "remix_bgm_source": "cleared_library",
    }
    for name, audio_seconds in (("complete", 1), ("truncated", 0.25), ("absent", None)):
        path = tmp_path / f"{name}.mp4"
        audio = [] if audio_seconds is None else [
            "-f", "lavfi", "-i", f"sine=frequency=440:duration={audio_seconds}", "-c:a", "aac",
        ]
        subprocess.run(
            [ffmpeg, "-hide_banner", "-loglevel", "error", "-f", "lavfi",
             "-i", "color=c=black:s=90x160:r=25:d=1", *audio, "-c:v", "mpeg4", str(path)],
            check=True,
        )
        assert 0.99 <= worker.probe_media(path)["duration_seconds"] <= 1.02
        if name == "complete":
            assert worker._verify_rendered_video(str(path), path, dict(options))["audio_stream_count"] == 1
        else:
            with pytest.raises(ValueError, match="audio stream does not cover the requested trim"):
                worker._verify_rendered_video(str(path), path, dict(options))
