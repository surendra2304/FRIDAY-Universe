"""Shorts review accepts encoder rounding, not a different-length clip."""

import shutil
import re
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


def test_verified_remix_can_caption_staged_media_when_data_dir_is_separate(tmp_path, monkeypatch):
    import hashlib
    import json
    import sys
    from pathlib import Path
    from types import ModuleType, SimpleNamespace as Row
    from unittest.mock import patch

    from app import worker
    from app.services import remix_captions

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not shutil.which("ffprobe"):
        pytest.skip("FFmpeg and FFprobe required")
    data, media, renders = [tmp_path / name for name in ("data", "media", "renders")]
    for directory in (data, media, renders):
        directory.mkdir()
    settings = Row(data_dir=data, media_dir=media, render_dir=renders, ffmpeg_bin=ffmpeg,
                   ffprobe_bin=shutil.which("ffprobe"), max_upload_mb=1, render_max_cpu_threads=1,
                   render_max_memory_mb=128, render_audio_loudness_target_lufs=-16)
    source_file = media / "approved-local-fixture.mp4"
    subprocess.run([
        ffmpeg, "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", "color=s=90x160:d=1",
        "-f", "lavfi", "-i", "sine=frequency=440:duration=1", "-c:v", "mpeg4", "-c:a", "aac",
        str(source_file),
    ], check=True)
    source = Row(source_url="fixture")
    asset = Row(id=1, source_id=1, rights_verified=True, file_path=str(source_file))
    job = Row(id=1, asset_id=1, attempts=1, preset="short", output_path="", options_json="")
    calls = []

    class Session:
        def __enter__(self):
            return self

        def __exit__(self, *_):
            pass

        def get(self, model, _):
            return model

        def commit(self):
            pass

    def transcribe(path, **_kwargs):
        assert Path(path).stat().st_size > 44
        calls.append("recognizer")
        return iter([Row(words=[Row(word="fixture caption", start=0.1, end=0.8)])]), None

    def render(staged, output, _preset, **kwargs):
        assert Path(staged).parent.parent == media
        assert Path(staged).read_bytes() == source_file.read_bytes()
        content = kwargs["subtitle_file"].read_text()
        assert "RemixDepth" in content
        assert "fixture caption" in re.sub(r"\{[^}]*\}", "", content)
        calls.append("render")
        shutil.copyfile(staged, output)
        return str(output)

    def montage(staged, output, _preset, **kwargs):
        calls.append("montage")
        shutil.copyfile(staged[0], output)
        return str(output)

    fixture_asr = ModuleType("app.services.source_analysis")
    fixture_asr._whisper = lambda _name: Row(transcribe=transcribe)
    for name, value in {
        "settings": settings, "SessionLocal": Session,
        "RenderJob": job, "Asset": asset, "Source": source,
        "source_is_publishable": lambda record: record is source,
        "youtube_video_id": lambda url: url,
        "_enforce_source_excerpt_audio_policy": lambda _: None,
        "_heartbeat": lambda *_: None, "resolve_remix_music_mood": lambda *_: ("calm", "fixture"),
        "select_cleared_remix_track": lambda *_: None,
        "synthesize_ambient_pad_bgm": lambda path, *_args, **_kwargs: path.write_bytes(b"fixture"),
        "render_video": render, "render_montage": montage, "record_media_file": lambda *_a, **_kw: None,
    }.items():
        monkeypatch.setattr(worker, name, value, raising=False)
    monkeypatch.setattr(remix_captions, "get_settings", lambda: settings)

    # Invalid persisted job options must become a terminal render failure,
    # and cannot retain an old reviewable output path.
    for bad in ("{broken json", "[]", "null", "false", '"text"'):
        job.options_json = bad
        job.output_path = str(renders / "stale.mp4")
        worker.process_render_job(job.id)
        assert job.status == "failed" and "render options" in job.error
        assert not job.output_path and not calls
    # Persisted montage fields must not divert a single-source remix into
    # another renderer (which lacks the selected source hash/caption checks).
    for montage in ([1], [1, 2], "invalid"):
        job.options_json = json.dumps({
            "remix_source_video_id": "fixture", "montage_asset_ids": montage,
            "trim_start_seconds": 0, "trim_end_seconds": 1,
        })
        job.output_path = str(renders / "stale.mp4")
        worker.process_render_job(job.id)
        assert job.status == "failed" and "single-source remix" in job.error, job.error
        assert not job.output_path and not calls
    options = {"remix_source_video_id": "fixture", "remix_source_sha256": "0" * 64,
               "trim_start_seconds": 0, "trim_end_seconds": 1}
    job.options_json = json.dumps(options)
    with patch.dict(sys.modules, {"app.services.source_analysis": fixture_asr}):
        worker.process_render_job(job.id)
        assert job.status == "failed" and "source changed" in job.error
        assert not calls and not job.output_path
        options["remix_source_sha256"] = hashlib.sha256(source_file.read_bytes()).hexdigest()
        job.options_json = json.dumps(options)
        job.attempts += 1
        worker.process_render_job(job.id)
    assert job.status == "completed", job.error
    assert calls == ["recognizer", "render"]
    assert json.loads(job.options_json)["caption_source"] == "source_speech"
    assert Path(job.output_path).is_file()
    assert not list(media.glob(".remix-input-*"))
    assert not list(data.glob("remix-asr-*"))
    # Editor captions use trim-relative times, never the source's absolute clock.
    calls.clear()
    for start, end in ((1.2, 1.8), (0.5, 1.2)):
        options["subtitle_segments"] = [{"start_seconds": start, "end_seconds": end,
                                         "text": "fixture caption"}]
        job.options_json = json.dumps(options)
        job.attempts += 1
        worker.process_render_job(job.id)
        assert job.status == "failed" and "outside the selected trim" in job.error
        assert not calls and not job.output_path
    # Durable queued jobs must not reinterpret malformed trim values as numbers.
    for start, end in ((-1, 0), (False, 1), (0, True), ("0", "1"),
                       (float("nan"), 1), (0, float("inf")), (1, 0)):
        options["trim_start_seconds"], options["trim_end_seconds"] = start, end
        options["subtitle_segments"] = [{"start_seconds": 0.1, "end_seconds": 0.8,
                                         "text": "fixture caption"}]
        job.options_json = json.dumps(options)
        job.attempts += 1
        worker.process_render_job(job.id)
        assert job.status == "failed" and "valid trim" in job.error, job.error
        assert not calls and not job.output_path
    options["trim_start_seconds"], options["trim_end_seconds"] = 0, 1
    options["subtitle_segments"] = [{"start_seconds": 0.1, "end_seconds": 1,
                                     "text": "fixture caption"}]
    job.options_json = json.dumps(options)
    job.attempts += 1
    worker.process_render_job(job.id)
    assert job.status == "completed", job.error
    assert calls == ["render"]
    assert json.loads(job.options_json)["caption_source"] == "editor"


def test_remix_recognizer_metadata_never_becomes_caption_text():
    from types import SimpleNamespace as Row
    from app.services.remix_captions import _caption_cues

    malformed = [
        Row(word={"speech": "not a word"}, start=0.0, end=0.15),
        Row(word=42, start=0.15, end=0.3),
        Row(word="invalid time", start=False, end=0.5),
        Row(word="invalid time", start=0.5, end=True),
        Row(word="bad range", start=0.3, end=0.1),
    ]
    assert _caption_cues([Row(words=malformed)], 1.0) == []
    good = [Row(word="నమస్కారం", start=0.1, end=0.4),
            Row(word="hello", start=0.4, end=0.8)]
    assert _caption_cues([Row(words=malformed + good)], 1.0) == [
        {"start_seconds": 0.1, "end_seconds": 0.8, "text": "నమస్కారం hello", "words": [
            {"text": "నమస్కారం", "start_seconds": 0.1, "end_seconds": 0.4},
            {"text": "hello", "start_seconds": 0.4, "end_seconds": 0.8},
        ]},
    ]


def test_styled_caption_writer_rejects_metadata_and_renders_real_text(tmp_path):
    from app.services.captions import write_ass

    path = tmp_path / "styled.ass"
    for bad in (
        {"start_seconds": 0, "end_seconds": 1, "text": None},
        {"start_seconds": 0, "end_seconds": 1, "text": {"not": "speech"}},
        {"start_seconds": False, "end_seconds": 1, "text": "Hello"},
        {"start_seconds": 0, "end_seconds": True, "text": "Hello"},
    ):
        with pytest.raises(ValueError, match="caption"):
            write_ass([bad], path)
        assert not path.exists()
    write_ass([{"start_seconds": 0.1, "end_seconds": 0.8, "text": "CLEAR SPEECH"}], path)
    content = path.read_text()
    assert "Dialogue: 0,0:00:00.10,0:00:00.80,ViralWhite" in content
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        pytest.skip("FFmpeg required")
    args = [ffmpeg, "-v", "error", "-f", "lavfi", "-i", "color=black:s=360x640:r=10:d=1",
            "-vf", "ass=styled.ass", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    result = subprocess.run(args, cwd=tmp_path, check=True, capture_output=True, timeout=20)
    size = 360 * 640 * 3
    assert len(result.stdout) == 10 * size
    assert not any(result.stdout[:size])
    assert any(result.stdout[3 * size:4 * size])
    assert not any(result.stdout[-size:])


def test_srt_caption_writer_rejects_non_speech_and_preserves_valid_render(tmp_path):
    from app.services.captions import write_srt

    path = tmp_path / "plain.srt"
    for bad in (
        {"start_seconds": 0, "end_seconds": 1, "text": None},
        {"start_seconds": 0, "end_seconds": 1, "text": {"not": "speech"}},
        {"start_seconds": 0, "end_seconds": 1, "text": 42},
        {"start_seconds": False, "end_seconds": 1, "text": "Hello"},
        {"start_seconds": 0, "end_seconds": True, "text": "Hello"},
    ):
        with pytest.raises(ValueError, match="caption"):
            write_srt([bad], path)
        assert not path.exists()
    write_srt([{"start_seconds": 0.1, "end_seconds": 0.8, "text": "CLEAR SPEECH"}], path)
    assert "00:00:00,100 --> 00:00:00,800" in path.read_text()
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        pytest.skip("FFmpeg required")
    args = [ffmpeg, "-v", "error", "-f", "lavfi", "-i", "color=black:s=360x640:r=10:d=1",
            "-vf", "subtitles=plain.srt", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    result = subprocess.run(args, cwd=tmp_path, check=True, capture_output=True, timeout=20)
    size = 360 * 640 * 3
    assert len(result.stdout) == 10 * size
    assert not any(result.stdout[:size])
    assert any(result.stdout[3 * size:4 * size])
    assert not any(result.stdout[-size:])
