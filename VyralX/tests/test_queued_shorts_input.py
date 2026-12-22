"""A remix worker must use the exact existing asset queued by the API."""

import json
from pathlib import Path
from types import SimpleNamespace as Row


def test_remix_worker_stages_exact_queued_input_and_rejects_replacement(tmp_path, monkeypatch):
    from app import main, worker
    from app.services import shorts_queue

    source_file = tmp_path / "cleared.mp4"
    original = b"original approved fixture"
    replacement = b"unapproved replacement fixture"
    source_file.write_bytes(original)
    source = Row(id=3, source_url="https://www.youtube.com/shorts/abcdef01234")
    asset = Row(id=2, source_id=3, width=1080, height=1920, duration_seconds=30,
                file_path=str(source_file), rights_verified=True)
    job = None
    commits = []

    class DB:
        def get(self, kind, key):
            if kind is main.Asset:
                return asset
            if kind is main.Source:
                return source
            return job

        def add(self, item):
            nonlocal job
            job = item
            job.id = 7
            job.attempts = 1

        def commit(self):
            commits.append(job.status)

        def refresh(self, _):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *_):
            pass

    settings = Row(
        render_dir=tmp_path, data_dir=tmp_path, media_dir=tmp_path,
        max_upload_mb=1, max_render_seconds=59, render_max_cpu_threads=1,
        render_max_memory_mb=128, render_audio_loudness_target_lufs=-16,
    )
    db = DB()
    monkeypatch.setattr(main, "settings", settings)
    monkeypatch.setattr(worker, "settings", settings)
    monkeypatch.setattr(shorts_queue, "source_is_publishable", lambda source: True)
    monkeypatch.setattr(worker, "source_is_publishable", lambda source: True)
    monkeypatch.setattr(worker, "SessionLocal", lambda: db)
    monkeypatch.setattr(worker, "_heartbeat", lambda *_: None)
    monkeypatch.setattr(worker, "_enforce_source_excerpt_audio_policy", lambda *_: None)
    monkeypatch.setattr(worker, "write_remix_ass", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(worker, "synthesize_ambient_pad_bgm", lambda path, *_args, **_kwargs: path.write_bytes(b"music"))
    monkeypatch.setattr(worker, "_verify_rendered_video", lambda *_: {"audio_stream_count": 1})
    monkeypatch.setattr(worker, "record_media_file", lambda *_args, **_kwargs: None)

    used = []

    def render(path, output, *_args, **_kwargs):
        used.append(Path(path))
        source_file.write_bytes(replacement)
        assert Path(path).read_bytes() == original
        output.write_bytes(b"test render")
        return str(output)

    monkeypatch.setattr(worker, "render_video", render)
    cue = {"start_seconds": 0.0, "end_seconds": 1.0, "text": "Caption fixture"}
    request = main.ExistingShortRemixRequest(
        asset_id=2, video_id="abcdef01234", trim_start_seconds=0.0, trim_end_seconds=2.0,
        subtitle_segments=[cue],
    )
    queued = main.queue_existing_short_remix(request, db)
    assert queued["review_required"] is True
    options = json.loads(job.options_json)

    source_file.write_bytes(replacement)
    worker.process_render_job(job.id)
    assert job.status == "failed"
    assert not job.output_path
    assert used == []
    assert not list(tmp_path.glob("remix-input-*"))

    source_file.write_bytes(original)
    job.attempts = 2
    job.status = "queued"
    worker.process_render_job(job.id)
    assert job.status == "completed"
    assert job.output_path
    assert len(used) == 1 and used[0] != source_file
    assert not used[0].exists()
    assert json.loads(job.options_json)["remix_source_sha256"] == options["remix_source_sha256"]
