"""Render completion must point at the verified artifact of that attempt."""

import json
from contextlib import nullcontext
from pathlib import Path
import shutil
import subprocess
from types import SimpleNamespace

import pytest

from app import worker


def _make_mp4(path):
    ffmpeg = shutil.which("ffmpeg")
    ffprobe = shutil.which("ffprobe")
    if not ffmpeg or not ffprobe:
        pytest.skip("FFmpeg and FFprobe are required for the artifact fixture")
    subprocess.run(
        [ffmpeg, "-v", "error", "-f", "lavfi", "-i", "color=c=blue:s=64x64:d=1",
         "-pix_fmt", "yuv420p", "-c:v", "mpeg4", str(path)],
        check=True, capture_output=True, timeout=15,
    )
    return ffprobe


def _fixture(tmp_path, monkeypatch, mode, montage):
    fixture = tmp_path / "synthetic.mp4"
    ffprobe = _make_mp4(fixture)
    options = {"signal_analysis": {"previous_attempt": True}}
    if montage:
        options["montage_asset_ids"] = [1]
    job = SimpleNamespace(id=7, asset_id=1, attempts=2, preset="portrait", status="running",
                          output_path="", options_json=json.dumps(options))
    asset = SimpleNamespace(id=1, source_id=1, file_path=str(fixture), rights_verified=True)
    db = SimpleNamespace(get=lambda model, key: job if model is worker.RenderJob else asset,
                         commit=lambda: None)
    settings = SimpleNamespace(render_dir=tmp_path, data_dir=tmp_path, ffprobe_bin=ffprobe,
                               ffmpeg_bin="ffmpeg", render_max_cpu_threads=1,
                               render_max_memory_mb=512, render_audio_loudness_target_lufs=-14)
    monkeypatch.setattr(worker, "settings", settings)
    # The real probe uses its own settings source.
    monkeypatch.setitem(worker.probe_media.__globals__, "get_settings", lambda: settings)
    monkeypatch.setattr(worker, "SessionLocal", lambda: nullcontext(db))
    monkeypatch.setattr(worker, "source_is_publishable", lambda _source: True)
    monkeypatch.setattr(worker, "_heartbeat", lambda *args: None)
    monkeypatch.setattr(worker, "analyze_media_signals", lambda *args, **kw: {"fresh": True})
    recorded = []
    monkeypatch.setattr(worker, "record_media_file", lambda kind, path, **kw: recorded.append(Path(path)))
    earlier = tmp_path / "previous-attempt.mp4"
    earlier.write_bytes(fixture.read_bytes())

    def renderer(_source, output, *_args, **_kw):
        if mode == "old":
            return str(earlier)
        output.write_bytes(fixture.read_bytes() if mode == "valid" else b"not an MP4")
        return str(output)

    monkeypatch.setattr(worker, "render_video", renderer)
    monkeypatch.setattr(worker, "render_montage", renderer)
    return job, recorded, earlier


def test_retry_records_only_new_verified_render(tmp_path, monkeypatch):
    job, recorded, earlier = _fixture(tmp_path, monkeypatch, "valid", False)
    worker.process_render_job(job.id)
    assert job.status == "completed"
    assert recorded == [Path(job.output_path)]
    assert "attempt-2" in recorded[0].name
    assert recorded[0].read_bytes() == earlier.read_bytes()
    assert json.loads(job.options_json)["signal_analysis"] == {"fresh": True}


@pytest.mark.parametrize("mode,montage", [("corrupt", False), ("corrupt", True), ("old", False)])
def test_invalid_or_previous_artifacts_never_become_completed(tmp_path, monkeypatch, mode, montage):
    job, recorded, earlier = _fixture(tmp_path, monkeypatch, mode, montage)
    worker.process_render_job(job.id)
    assert job.status == "failed"
    assert job.output_path == ""
    assert not recorded
    assert earlier.is_file()
