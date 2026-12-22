"""Publish-time checks for existing Shorts remixes; no external upload."""

import hashlib
import json
from datetime import datetime, timezone
from types import SimpleNamespace as Row

from fastapi import HTTPException
import pytest


def test_public_remix_preflight_runs_before_approval(tmp_path, monkeypatch):
    from app import main

    output = tmp_path / "review.mp4"
    output.write_bytes(b"exact reviewed fixture")
    options = {
        "edit_mode": "subtitle_only",
        "remix_source_video_id": "abcdef01234",
        "remix_render_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
    }
    asset = Row(id=1, source_id=2, rights_verified=True)
    source = Row(id=2)
    render = Row(id=3, asset_id=1, status="completed", output_path=str(output),
                 options_json=json.dumps(options))
    existing = Row(id=4, asset_id=1, render_job_id=3, status="pending_approval",
                   privacy_status="private", scheduled_at="2030-01-01T00:00:00Z",
                   description="Reviewed metadata")

    class DB:
        writes = 0

        def get(self, model, key):
            return {1: asset, 2: source, 3: render, 4: existing}[key]

        def add(self, job):
            self.writes += 1
            job.id = 5

        def commit(self):
            pass

        def refresh(self, job):
            pass

        def execute(self, statement):
            self.writes += 1
            return Row(rowcount=1)

    db = DB()
    monkeypatch.setattr(main, "settings", Row(youtube_default_privacy="public", youtube_upload_enabled=True))
    monkeypatch.setattr(main, "source_is_publishable", lambda source: True)
    monkeypatch.setattr(main, "verified_render_sources", lambda *args: [])
    monkeypatch.setattr(main, "find_repeat_use_blockers", lambda *args: [])
    monkeypatch.setattr(main, "append_stock_attribution", lambda description, *args: description)

    def queue(privacy, schedule=None):
        return main.queue_publish(Row(asset_id=1, render_job_id=3, confirm_rights=True,
            title="Reviewed remix", description="Reviewed metadata", tags=[],
            privacy_status=privacy, scheduled_at=schedule), db)

    def expect_music_block(call):
        try:
            call()
        except HTTPException as exc:
            assert exc.status_code == 409
            assert "category-matched library music" in exc.detail
        else:
            raise AssertionError("An ineligible public remix entered the approval workflow")

    expect_music_block(lambda: queue("public"))
    expect_music_block(lambda: queue(None))  # configured public default
    expect_music_block(lambda: queue("private", datetime(2030, 1, 1, tzinfo=timezone.utc)))
    expect_music_block(lambda: main.execute_publish(4, Row(confirm_review=True), db))
    assert db.writes == 0 and existing.status == "pending_approval"

    assert queue("private")["status"] == "pending_approval"
    options.update(series="TECH", bgm_real_track=True, bgm_category="SPORTS")
    render.options_json = json.dumps(options)
    expect_music_block(lambda: queue("public"))
    options["bgm_category"] = "TECH"
    render.options_json = json.dumps(options)
    assert queue("public")["status"] == "pending_approval"
    assert db.writes == 2


@pytest.mark.parametrize("preview_only", [False, True])
def test_scheduled_worker_jobs_reach_public_media_qa(tmp_path, monkeypatch, preview_only):
    from app import worker

    output = tmp_path / "review.mp4"
    output.write_bytes(b"exact reviewed fixture")
    asset = Row(id=1, source_id=2, rights_verified=True)
    render = Row(id=3, asset_id=1, status="completed", output_path=str(output),
                 options_json=json.dumps({"edit_mode": "subtitle_only",
                   "remix_source_video_id": "abcdef01234",
                   "remix_preview_only": preview_only,
                   "remix_render_sha256": hashlib.sha256(output.read_bytes()).hexdigest()}))
    job = Row(id=4, asset_id=1, render_job_id=3, privacy_status="private",
              scheduled_at="2030-01-01T00:00:00Z", description="Reviewed metadata")

    class DB:
        def get(self, model, key):
            return {1: asset, 2: Row(id=2), 3: render, 4: job}[key]

        def commit(self):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *_):
            pass

    calls = []

    actual_public_qa = worker._public_framed_render_qa

    def reached_public_qa(path, options, privacy):
        calls.append((path, privacy))
        return actual_public_qa(path, options, privacy)

    def no_upload(*args, **kwargs):
        calls.append("upload")
        raise AssertionError("No network or upload in this fixture")

    monkeypatch.setattr(worker, "SessionLocal", DB)
    monkeypatch.setattr(worker, "_heartbeat", lambda *_: None)
    monkeypatch.setattr(worker, "source_is_publishable", lambda source: True)
    monkeypatch.setattr(worker, "verified_render_sources", lambda *args: [])
    monkeypatch.setattr(worker, "find_repeat_use_blockers", lambda *args, **kwargs: [])
    monkeypatch.setattr(worker, "append_stock_attribution", lambda description, *args: description)
    monkeypatch.setattr(worker, "probe_media", lambda path: {})
    monkeypatch.setattr(worker, "_public_framed_render_qa", reached_public_qa)
    monkeypatch.setattr(worker, "upload_video", no_upload)
    worker.process_publish_job(job.id)
    if preview_only:
        assert calls == []
        assert job.status == "failed" and "cannot be published" in job.error
    else:
        assert calls == [(str(output), "public")]
        assert job.status == "failed" and "category-matched library music" in job.error
