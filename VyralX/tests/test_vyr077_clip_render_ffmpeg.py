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
    assert proof["grant_sha256"] == result["approved_grant_sha256"]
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


import pytest


@pytest.mark.parametrize("mode", [
    "duplicate_owner_review", "duplicate_nested_review", "nonobject_row",
    "nonfinite_constant", "symlink_manifest", "fifo_manifest", "oversized_manifest",
])
def test_factory_rejects_ambiguous_owner_receipt_before_render(tmp_path, monkeypatch, mode):
    """Actual factory entrypoint, opaque fixture bytes, renderer never called."""
    import hashlib
    import json
    import os
    from types import SimpleNamespace
    from unittest.mock import Mock
    from app.services import approved_existing_source as gate

    data, media, renders = (tmp_path / folder for folder in ("data", "media", "renders"))
    for folder in (data, media, renders):
        folder.mkdir()
    source, bed = media / "clip.bin", media / "bed.bin"
    source.write_bytes(b"opaque source fixture")
    bed.write_bytes(b"opaque existing bed fixture")
    grant = dict(owner_reviewed=True, export_route="owner_uploaded_local_asset",
                 commercial_remix_authorized=True, source_audio_authorized=True,
                 license_name="owner-owned", permission_reference="synthetic local owner fixture")
    row = dict(grant, source_path=str(source), tone="fixture",
               sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
               existing_music_bed=dict(grant, file_path=str(bed),
                   sha256=hashlib.sha256(bed.read_bytes()).hexdigest()))
    manifest = data / "approved_factory_exports.json"
    text = json.dumps([row])
    manifest.write_text(text)
    settings = SimpleNamespace(data_dir=data, media_dir=media, render_dir=renders)
    monkeypatch.setattr(lp, "get_settings", lambda: settings)
    assert lp._approved_factory_pair(source, "fixture", settings) is not None
    if mode == "duplicate_owner_review":
        manifest.write_text(text.replace('{"owner_reviewed": true', '{"owner_reviewed": false, "owner_reviewed": true', 1))
    elif mode == "duplicate_nested_review":
        needle = '"existing_music_bed": {"owner_reviewed": true'
        assert needle in text
        manifest.write_text(text.replace(needle, '"existing_music_bed": {"owner_reviewed": false, "owner_reviewed": true', 1))
    elif mode == "nonobject_row":
        manifest.write_text(text[:-1] + ", 42]")
    elif mode == "nonfinite_constant":
        manifest.write_text(text[:-1] + ', {"extra": NaN}]')
    elif mode == "symlink_manifest":
        replacement = data / "other-manifest"
        manifest.rename(replacement)
        manifest.symlink_to(replacement)
    elif mode == "fifo_manifest":
        manifest.unlink()
        os.mkfifo(manifest)
    else:
        manifest.write_bytes(b" " * (gate._MAX_MANIFEST_BYTES + 1))
    earliest_render_boundary = Mock(side_effect=AssertionError("unsafe receipt reached render"))
    monkeypatch.setattr(lp, "_review_paths", earliest_render_boundary)
    plan = dict(status="planned", publish=False, source_path=str(source),
                bgm_tone="fixture", bgm_path=str(bed))
    with pytest.raises(lp.LivePathError, match="exact owner-authorized local export"):
        lp.execute_render_plan(plan, data_root=data)
    earliest_render_boundary.assert_not_called()
    assert list(renders.iterdir()) == []


def test_factory_receipt_exact_stable_bytes(tmp_path):
    import hashlib

    artifact = tmp_path / "opaque.bin"
    payload = b"opaque review fixture"
    artifact.write_bytes(payload)
    assert lp._file_receipt(artifact) == {
        "sha256": hashlib.sha256(payload).hexdigest(), "bytes": len(payload),
    }


def test_factory_receipt_rejects_same_size_changed_ctime(tmp_path, monkeypatch):
    import os
    from app.services import youtube

    artifact = tmp_path / "opaque.bin"
    artifact.write_bytes(b"a" * (2 * 1024 * 1024))
    original = artifact.stat()
    real_identity = youtube._render_identity
    calls = 0

    def mutate_after_initial_identity(source):
        nonlocal calls
        identity = real_identity(source)
        calls += 1
        if calls == 1:
            with artifact.open("r+b") as writer:
                writer.write(b"b" * 64)
            os.utime(artifact, ns=(original.st_atime_ns, original.st_mtime_ns))
            assert artifact.stat().st_size == original.st_size
            assert artifact.stat().st_mtime_ns == original.st_mtime_ns
            assert artifact.stat().st_ctime_ns != original.st_ctime_ns
        return identity

    monkeypatch.setattr(youtube, "_render_identity", mutate_after_initial_identity)
    # The shared safe-open context wraps filesystem errors while preserving
    # their cause. Check the actual identity-mismatch reason, not just denial.
    with pytest.raises(PermissionError, match="File path is unsafe or unreadable") as rejected:
        lp._file_receipt(artifact)
    assert isinstance(rejected.value.__cause__, PermissionError)
    assert str(rejected.value.__cause__) == "Render changed while hashing"
    assert calls == 2


@pytest.mark.parametrize("mode", ["leaf", "parent", "fifo"])
def test_factory_receipt_rejects_unsafe_path(tmp_path, mode):
    import os

    real = tmp_path / "real"
    real.mkdir()
    artifact = real / "opaque.bin"
    artifact.write_bytes(b"opaque review fixture")
    if mode == "leaf":
        path = tmp_path / "linked.bin"
        path.symlink_to(artifact)
    elif mode == "parent":
        parent = tmp_path / "linked"
        parent.symlink_to(real, target_is_directory=True)
        path = parent / artifact.name
    else:
        path = tmp_path / "fifo"
        os.mkfifo(path)
    with pytest.raises(PermissionError):
        lp._file_receipt(path)


def test_factory_review_commit_rejects_intermediate_parent_swap(tmp_path, monkeypatch):
    """Actual hard-link commit must never follow a replaced intermediate parent."""
    import os
    from pathlib import Path

    root, stage, outside = (tmp_path / n for n in ("renders", "stage", "outside"))
    root.mkdir()
    stage.mkdir()
    outside.mkdir()
    parent = root / "inside" / "nested"
    parent.mkdir(parents=True)
    (outside / "nested").mkdir()
    detached = root / "detached"
    staged = tuple(stage / n for n in ("clip.mp4", "clip.review.json"))
    for file in staged:
        file.write_bytes(b"opaque inert fixture")
    finals = tuple(parent / file.name for file in staged)
    real_open = os.open
    swapped = False

    def swap_before_destination_open(path, flags, *args, **kwargs):
        nonlocal swapped
        if not swapped and (path == "nested" or Path(path) == parent):
            swapped = True
            (root / "inside").rename(detached)
            (root / "inside").symlink_to(outside, target_is_directory=True)
        return real_open(path, flags, *args, **kwargs)

    monkeypatch.setattr(os, "open", swap_before_destination_open)
    monkeypatch.setattr(os, "supports_dir_fd", os.supports_dir_fd | {swap_before_destination_open})
    with pytest.raises((PermissionError, OSError, ValueError)):
        lp._commit_review_files(staged, finals, render_root=root)
    assert swapped
    assert not any((outside / "nested" / file.name).exists() for file in staged)
    assert not any((detached / "nested" / file.name).exists() for file in staged)


def test_factory_review_commit_creates_safe_nested_directory(tmp_path):
    root, stage = (tmp_path / n for n in ("renders", "stage"))
    root.mkdir()
    stage.mkdir()
    parent = root / "inside" / "nested"
    staged = tuple(stage / n for n in ("clip.mp4", "clip.review.json"))
    for file in staged:
        file.write_bytes(b"opaque inert fixture")
    finals = tuple(parent / file.name for file in staged)
    lp._commit_review_files(staged, finals, render_root=root)
    assert [file.read_bytes() for file in finals] == [b"opaque inert fixture"] * 2


def test_factory_verify_receipt_requires_stable_receipt_identity(tmp_path, monkeypatch):
    import hashlib
    import json
    import os
    from types import SimpleNamespace
    from app.services import youtube

    root = tmp_path / "renders"
    root.mkdir()
    monkeypatch.setattr(lp, "get_settings", lambda: SimpleNamespace(render_dir=root))
    receipt = root / "clip.review.json"
    data = {"version": 2, "grant_sha256": "a" * 64, "status": "pending_review",
            "published": False, "quality_verified": False}
    for key, extension in (("artifact", ".mp4"), ("subtitle_srt", ".srt"), ("subtitle_ass", ".ass")):
        payload = root / ("clip" + extension)
        payload.write_bytes(b"opaque inert fixture")
        data[key] = lp._file_receipt(payload)
    raw = json.dumps(data, sort_keys=True).encode()
    receipt.write_bytes(raw)
    expected = hashlib.sha256(raw).hexdigest()
    assert lp.verify_factory_review_artifact(receipt, expected_receipt_sha256=expected)["status"] == "pending_review"
    legacy = dict(data)
    legacy["version"] = 1
    legacy.pop("grant_sha256")
    old_bytes = json.dumps(legacy, sort_keys=True).encode()
    receipt.write_bytes(old_bytes)
    with pytest.raises(lp.LivePathError, match="unavailable or changed"):
        lp.verify_factory_review_artifact(receipt, expected_receipt_sha256=hashlib.sha256(old_bytes).hexdigest())
    receipt.write_bytes(raw)
    initial = receipt.stat()
    real_identity = youtube._render_identity
    mutated = False

    def mutate_after_receipt_identity(source):
        nonlocal mutated
        observed = real_identity(source)
        if not mutated and observed[:2] == (initial.st_dev, initial.st_ino):
            mutated = True
            receipt.write_bytes(raw)  # same exact bytes, new ctime
            os.utime(receipt, ns=(initial.st_atime_ns, initial.st_mtime_ns))
            assert receipt.stat().st_ctime_ns != initial.st_ctime_ns
        return observed

    monkeypatch.setattr(youtube, "_render_identity", mutate_after_receipt_identity)
    with pytest.raises(lp.LivePathError, match="unavailable or changed"):
        lp.verify_factory_review_artifact(receipt, expected_receipt_sha256=expected)
    assert mutated
