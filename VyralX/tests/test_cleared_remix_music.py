"""Review renders use only the verified bytes of a matching music track."""

import hashlib
import json
import shutil
import subprocess
import wave
from pathlib import Path
from types import SimpleNamespace as Row

import pytest
from fastapi import HTTPException


def test_cleared_library_music_is_mixed_from_staged_bytes_or_falls_back(tmp_path, monkeypatch):
    from app import main, worker
    from app.services import viral_bgm

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        pytest.skip("requires FFmpeg for the real music encode")

    library = tmp_path / "bgm"
    library.mkdir()
    approved = library / "approved.wav"
    with wave.open(str(approved), "wb") as file:
        file.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
        file.writeframes(b"\0\0" * 8000)
    original = approved.read_bytes()
    expected = hashlib.sha256(original).hexdigest()
    (library / "bare.wav").write_bytes(original)
    (library / "catalog.json").write_text(json.dumps({"tracks": [
        {"file": "bare.wav", "moods": ["ambient_explainer"]},
        {"file": "approved.wav", "title": "Fixture music", "moods": ["ambient_explainer"],
         "remix_permission": {"edit_and_channel_upload": True, "credit_required": False,
                              "sha256": expected, "evidence_url": "https://example.test/fixture"}},
    ]}))
    settings = Row(
        render_dir=tmp_path, data_dir=tmp_path, media_dir=tmp_path,
        max_upload_mb=1, ffmpeg_bin=ffmpeg, render_max_cpu_threads=1,
        render_max_memory_mb=128, render_audio_loudness_target_lufs=-16,
    )
    assert viral_bgm.select_cleared_remix_track("high_energy", settings) is None
    assert viral_bgm.select_cleared_remix_track("ambient_explainer", settings)["path"] == approved

    source_file = tmp_path / "source.mp4"
    source_file.write_bytes(b"fixture video bytes")
    source = Row(source_url="https://www.youtube.com/shorts/abcdef01234")
    asset = Row(id=2, source_id=3, file_path=str(source_file), rights_verified=True)
    job = Row(id=7, asset_id=2, preset="shorts", status="queued", attempts=1,
              options_json=json.dumps({
                  "trim_start_seconds": 0, "trim_end_seconds": 2,
                  "remix_source_video_id": "abcdef01234",
                  "remix_source_sha256": hashlib.sha256(source_file.read_bytes()).hexdigest(),
                  "subtitle_segments": [{"start_seconds": 0, "end_seconds": 1, "text": "Fixture caption."}],
              }))

    class DB:
        def get(self, model, key):
            return {2: asset, 3: source, 7: job}[key]

        def commit(self):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *_):
            pass

    used = []
    real_bed = viral_bgm.render_cleared_remix_bed

    def encode(staged, output, seconds, config):
        assert staged != approved
        assert staged.read_bytes() == original
        approved.write_bytes(b"changed after staging")
        real_bed(staged, output, seconds, config)
        subprocess.run([ffmpeg, "-v", "error", "-i", str(output), "-f", "null", "-"], check=True)
        used.append("cleared")

    def synth(path, *_args, **_kwargs):
        path.write_bytes(b"synthetic fixture marker")
        used.append("preview")

    def render(_, output, *_args, **kwargs):
        assert Path(kwargs["bgm_path"]).stat().st_size > 0
        output.write_bytes(b"fixture output")
        return str(output)

    monkeypatch.setattr(worker, "settings", settings)
    monkeypatch.setattr(worker, "SessionLocal", DB)
    monkeypatch.setattr(worker, "source_is_publishable", lambda *_: True)
    monkeypatch.setattr(worker, "_heartbeat", lambda *_: None)
    monkeypatch.setattr(worker, "write_remix_ass", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(worker, "_verify_rendered_video", lambda *_: {"audio_stream_count": 1})
    monkeypatch.setattr(worker, "record_media_file", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(worker, "render_cleared_remix_bed", encode)
    monkeypatch.setattr(worker, "synthesize_ambient_pad_bgm", synth)
    monkeypatch.setattr(worker, "render_video", render)

    worker.process_render_job(job.id)
    assert job.status == "completed"
    options = json.loads(job.options_json)
    assert options["remix_bgm_source"] == "cleared_library"
    assert options["remix_bgm_track"]["sha256"] == expected
    assert "path" not in options["remix_bgm_track"]
    assert main._remix_music_review(job.options_json) == {
        "source": "cleared_library", "mood": "ambient_explainer",
        "track_title": "Fixture music", "review_only": True,
    }
    monkeypatch.setattr(main, "settings", settings)
    with pytest.raises(HTTPException, match="clearance or file changed"):
        main._preflight_public_publish(options, "private")
    approved.write_bytes(original)
    with pytest.raises(HTTPException, match="Review-only"):
        main._preflight_public_publish(options, "private")
    approved.write_bytes(b"changed after review")

    job.attempts += 1
    job.status = "queued"
    worker.process_render_job(job.id)
    assert job.status == "completed"
    fallback = json.loads(job.options_json)
    assert fallback["remix_bgm_source"] == "synth_preview"
    assert "remix_bgm_track" not in fallback
    assert main._remix_music_review(job.options_json)["source"] == "synth_preview"
    assert used == ["cleared", "preview"]
    assert not list(tmp_path.glob("remix-input-*"))


def test_duplicate_music_catalog_entries_cannot_clear_a_remix(tmp_path):
    from app.services import viral_bgm

    settings = Row(viral_bgm_library_dir=tmp_path)
    track = tmp_path / "listed.wav"
    track.write_bytes(b"fixture music bytes")
    entry = {
        "file": track.name,
        "moods": ["ambient"],
        "remix_permission": {
            "edit_and_channel_upload": True,
            "credit_required": False,
            "sha256": hashlib.sha256(track.read_bytes()).hexdigest(),
            "evidence_url": "https://example.test/clearance",
        },
    }
    revoked = {**entry, "remix_permission": {**entry["remix_permission"], "edit_and_channel_upload": False}}
    catalog = tmp_path / "catalog.json"
    catalog.write_text(json.dumps({"tracks": [entry]}))
    chosen = viral_bgm.select_cleared_remix_track("ambient", settings)
    assert chosen is not None
    options = {
        "remix_bgm_source": "cleared_library", "remix_bgm_mood": "ambient",
        "remix_bgm_track": {k: v for k, v in chosen.items() if k != "path"},
    }
    viral_bgm.require_current_remix_music_clearance(options, settings)

    for rows in ([entry, revoked], [revoked, entry], [entry, entry]):
        catalog.write_text(json.dumps({"tracks": rows}))
        assert viral_bgm.select_cleared_remix_track("ambient", settings) is None
        with pytest.raises(ValueError, match="clearance or file changed"):
            viral_bgm.require_current_remix_music_clearance(options, settings)

    catalog.write_text(json.dumps({"tracks": [entry]}))
    viral_bgm.require_current_remix_music_clearance(options, settings)
