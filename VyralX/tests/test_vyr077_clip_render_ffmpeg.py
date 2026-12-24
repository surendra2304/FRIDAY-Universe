"""Real FFmpeg regression for nonzero-offset highlight captions."""

from app.services import shorts_live_path as lp


def test_nonzero_clip_start_renders_visible_relative_captions(tmp_path):
    import subprocess

    source = tmp_path / "synthetic.mkv"
    ass = tmp_path / "clip.ass"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                    "color=c=black:s=320x180:r=10:d=13", "-c:v", "ffv1", str(source)],
                   check=True, timeout=30)
    cues = lp.clip_subtitles([
        {"word": "leading", "start": 9.8, "end": 10.2},
        {"word": "middle", "start": 10.5, "end": 11.0},
        {"word": "trailing", "start": 11.8, "end": 12.5},
    ], 10.0, 12.0)
    lp.captions.write_ass(cues, ass)
    # Mirror the production renderer's input seek, output duration and
    # ASS filter ordering, using only a locally generated black fixture.
    pixels = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", "10",
                                     "-i", str(source), "-t", "2", "-vf",
                                     f"ass={ass}", "-pix_fmt", "rgb24",
                                     "-f", "rawvideo", "pipe:1"], timeout=30)
    assert len(pixels) == 20 * 320 * 180 * 3
    assert any(value > 30 for value in pixels), "captions absent after clip seek"



def test_real_approved_review_render_with_separate_configured_roots(tmp_path, monkeypatch):
    """Exact factory entry point and real FFmpeg; no music, network, or publish."""
    import hashlib
    import json
    import subprocess
    import wave
    from pathlib import Path
    from types import SimpleNamespace

    import pytest
    from app.services import renderer

    data, media, renders = (tmp_path / name for name in ("data", "media", "renders"))
    for folder in (data, media, renders):
        folder.mkdir()
    settings = SimpleNamespace(
        data_dir=data, media_dir=media, render_dir=renders,
        ffmpeg_bin="ffmpeg", max_render_seconds=120,
        render_max_cpu_threads=1, render_max_memory_mb=4096,
    )
    monkeypatch.setattr(lp, "get_settings", lambda: settings)
    monkeypatch.setattr(renderer, "get_settings", lambda: settings)

    # Only an original synthetic black visual and mathematical silence.
    # The zero-sample audio-file fixture exercises the existing-bed path;
    # it is neither original music nor externally sourced media.
    source, bed = media / "source.mkv", media / "silent.wav"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
         "color=c=black:s=320x180:r=10:d=4", "-c:v", "ffv1", str(source)],
        check=True, timeout=30,
    )
    with wave.open(str(bed), "wb") as stream:
        stream.setnchannels(1)
        stream.setsampwidth(2)
        stream.setframerate(16000)
        stream.writeframes(bytes(16000 * 2 * 4))

    def sha256(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()

    common = {
        "owner_reviewed": True,
        "export_route": "owner_uploaded_local_asset",
        "commercial_remix_authorized": True,
        "source_audio_authorized": True,
        "license_name": "owner-owned",
        "permission_reference": "synthetic local integration fixture",
    }
    (data / "approved_factory_exports.json").write_text(json.dumps([dict(
        common, source_path=str(source), tone="fixture", sha256=sha256(source),
        existing_music_bed=dict(common, file_path=str(bed), sha256=sha256(bed)),
    )]), encoding="utf-8")
    clip = {"publish": False, "privacy": "unlisted", "start": 1.0, "end": 3.0,
            "duration": 2.0, "hook": "fixture", "crop": {}}
    words = [{"word": "fixture", "start": 1.0, "end": 1.5},
             {"word": "caption", "start": 1.6, "end": 2.4}]
    plan = lp.build_clip_render_plan(clip, words, source_path=source,
                                     output_dir=renders / "trial", tone="fixture")
    result = lp.execute_render_plan(plan, data_root=data, cpu_threads=1, max_memory_mb=4096)
    output, receipt = Path(result["output"]), Path(result["review_receipt"])
    proof = lp.verify_factory_review_artifact(
        receipt, expected_receipt_sha256=result["review_receipt_sha256"],
    )
    assert proof["status"] == "pending_review"
    assert proof["quality_verified"] is False and proof["published"] is False
    assert result["artifact"]["sha256"] == sha256(output)
    assert not list(renders.glob(".vyralx-review-*"))

    probe = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format",
         "-of", "json", str(output)], timeout=30,
    ))
    video = next(stream for stream in probe["streams"] if stream["codec_type"] == "video")
    assert (video["width"], video["height"]) == (1080, 1920)
    assert 1.8 <= float(probe["format"]["duration"]) <= 2.2

    pixels = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-ss", "0.5", "-i", str(output),
         "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1"], timeout=30,
    )
    assert max(pixels) > 30, "the relative caption must be burned into the black fixture"
    samples = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(output), "-vn", "-f", "s16le",
         "-ac", "1", "-ar", "16000", "pipe:1"], timeout=30,
    )
    assert samples and not any(samples), "test audio must remain silent"

    output.write_bytes(b"changed after receipt")
    with pytest.raises(lp.LivePathError, match="unavailable or changed"):
        lp.verify_factory_review_artifact(
            receipt, expected_receipt_sha256=result["review_receipt_sha256"],
        )


def test_subtitle_scope_retains_private_stage_and_rejects_arbitrary_render_paths(tmp_path):
    import pytest
    from app.services.renderer import _subtitle_filter

    data, renders, outside = (tmp_path / name for name in ("data", "renders", "outside"))
    for folder in (data, renders, outside):
        folder.mkdir()
    private = renders / ".vyralx-review-actual"
    private.mkdir(mode=0o700)
    (private / "clip.srt").write_text("test srt")
    (private / "clip.ass").write_text("test ass")
    assert _subtitle_filter(private / "clip.srt", data, renders).startswith("ass=")
    ordinary = renders / "arbitrary.srt"
    ordinary.write_text("not approved staging")
    with pytest.raises(ValueError, match="data directory or private review staging"):
        _subtitle_filter(ordinary, data, renders)
    public = renders / ".vyralx-review-public"
    public.mkdir(mode=0o755)
    public.chmod(0o755)
    (public / "clip.srt").write_text("not a private stage")
    with pytest.raises(ValueError, match="data directory or private review staging"):
        _subtitle_filter(public / "clip.srt", data, renders)
    outside_file = outside / "external.ass"
    outside_file.write_text("outside")
    (private / "clip.ass").unlink()
    (private / "clip.ass").symlink_to(outside_file)
    assert _subtitle_filter(private / "clip.srt", data, renders).startswith("subtitles=")
    with pytest.raises(ValueError, match="data directory or private review staging"):
        _subtitle_filter(private / "clip.ass", data, renders)
    (data / "normal.srt").write_text("legacy approved data subtitle")
    assert _subtitle_filter(data / "normal.srt", data, renders).startswith("subtitles=")
