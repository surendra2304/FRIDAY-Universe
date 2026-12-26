"""Synthetic worker approval boundaries; no media processing or remote publishing."""
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import create_engine, update
from sqlalchemy.orm import sessionmaker
from sqlalchemy.sql.dml import Update

from app import worker
from app.database import Base
from app.models import Asset, PublishJob, RenderJob, Source


@pytest.fixture
def isolated_worker(tmp_path, monkeypatch):
    engine = create_engine(f"sqlite:///{tmp_path / 'worker.sqlite'}")
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine)
    cleared = []
    monkeypatch.setattr(worker, "SessionLocal", factory)
    monkeypatch.setattr(worker, "_heartbeat", lambda *a, **kw: None)
    monkeypatch.setattr(worker, "clear_upload_success_checkpoint", lambda i: cleared.append(("success", i)))
    monkeypatch.setattr(worker, "clear_upload_session_checkpoint", lambda i: cleared.append(("session", i)))
    monkeypatch.setattr(worker, "load_upload_success_checkpoint", lambda *a: None)
    monkeypatch.setattr(worker, "load_upload_session_checkpoint", lambda *a: None)
    monkeypatch.setattr(worker, "upload_session_checkpoint_exists", lambda *a: False)

    def forbidden(*a, **kw):
        pytest.fail("Remote operation must not be invoked")

    monkeypatch.setattr(worker, "upload_video", forbidden)
    monkeypatch.setattr(worker, "set_thumbnail", forbidden)
    monkeypatch.setattr(worker, "post_peer_json", forbidden)
    monkeypatch.setattr(worker, "record_media_file", forbidden)
    yield factory, cleared
    engine.dispose()


def _job(factory, status, approved=True, video_id="", updated_at=None):
    now = datetime.now(timezone.utc)
    with factory() as db:
        job = PublishJob(
            asset_id=100, render_job_id=100, title="Synthetic review", status=status,
            attempts=4, approved_at=now if approved else None,
            updated_at=updated_at or now - timedelta(minutes=2), youtube_video_id=video_id,
            error="prior receipt",
        )
        db.add(job)
        db.commit()
        return job.id


@pytest.mark.parametrize("status,approved,video_id,want", [
    ("queued", False, "", False),
    ("resumable", False, "", False),
    ("queued", True, "known-provider-id", False),
    ("queued", True, "", True),
    ("resumable", True, "", True),
])
def test_claim_requires_actual_approval_and_preserves_receipts(isolated_worker, status, approved, video_id, want):
    factory, cleared = isolated_worker
    ident = _job(factory, status, approved, video_id)
    with factory() as db:
        assert worker.claim_publish_job(db) == (ident if want else None)
        db.refresh(db.get(PublishJob, ident))
        row = db.get(PublishJob, ident)
        assert row.status == ("uploading" if want else status)
        assert row.attempts == (5 if want and status == "queued" else 4)
        if not want:
            assert row.error == "prior receipt"
    assert cleared == ([("success", ident), ("session", ident)] if want and status == "queued" else [])


@pytest.mark.parametrize("kind,status", [
    ("revoke", "queued"), ("reapprove", "queued"),
    ("change_status", "queued"), ("renew_cooldown", "resumable"),
])
def test_claim_cas_rejects_changed_approval_or_eligibility(isolated_worker, kind, status):
    factory, cleared = isolated_worker
    ident = _job(factory, status)
    mutation = {
        "revoke": {"approved_at": None},
        "reapprove": {"approved_at": datetime.now(timezone.utc) + timedelta(seconds=10)},
        "change_status": {"status": "resumable"},
        "renew_cooldown": {"updated_at": datetime.now(timezone.utc)},
    }[kind]
    with factory() as db:
        class RaceSession:
            def execute(self, statement, *a, **kw):
                if isinstance(statement, Update):
                    db.execute(update(PublishJob).where(PublishJob.id == ident).values(**mutation))
                return db.execute(statement, *a, **kw)

            def commit(self):
                db.commit()

        assert worker.claim_publish_job(RaceSession()) is None
        row = db.get(PublishJob, ident)
        assert row.status != "uploading" and row.attempts == 4
        assert row.error == "prior receipt"
    assert cleared == []


@pytest.mark.parametrize("status,approved,expected", [
    ("queued", True, "queued"), ("pending_approval", False, "pending_approval"),
    ("uploaded", True, "uploaded"), ("uploading", False, "uncertain"),
])
def test_direct_worker_entry_refuses_unclaimed_or_unapproved_rows(isolated_worker, status, approved, expected):
    factory, cleared = isolated_worker
    ident = _job(factory, status, approved)
    worker.process_publish_job(ident)
    with factory() as db:
        row = db.get(PublishJob, ident)
        assert row.status == expected and row.attempts == 4
        if status != "uploading":
            assert row.error == "prior receipt"
    assert cleared == []


def test_recovery_keeps_confirmed_receipt_but_never_resumes_unapproved(isolated_worker, monkeypatch):
    factory, cleared = isolated_worker
    unapproved = _job(factory, "uploading", False)
    confirmed = _job(factory, "uploading", False)
    monkeypatch.setattr(worker, "load_upload_success_checkpoint",
                        lambda ident, attempt: "confirmed-provider-id" if ident == confirmed else None)

    def forbidden_session(*a):
        pytest.fail("Unapproved recovery must not read/resume provider session")

    monkeypatch.setattr(worker, "load_upload_session_checkpoint", forbidden_session)
    counts = worker.recover_interrupted_jobs()
    assert counts["uploads_uncertain"] == 1 and counts["uploads_recovered"] == 1
    assert counts["uploads_resumable"] == 0
    with factory() as db:
        bad = db.get(PublishJob, unapproved)
        good = db.get(PublishJob, confirmed)
        assert bad.status == "uncertain" and bad.attempts == 4
        assert good.status == "uploaded" and good.youtube_video_id == "confirmed-provider-id"
    assert cleared == [("success", confirmed), ("session", confirmed)]


def test_approval_revoked_during_local_checks_never_calls_upload(isolated_worker, tmp_path, monkeypatch):
    factory, cleared = isolated_worker
    dummy = tmp_path / "synthetic.bin"
    dummy.write_bytes(b"fixture")
    with factory() as db:
        source = Source(title="Synthetic fixture", platform="manual", rights_verified=True,
                        license_name="CC BY 4.0", permission_reference="https://example.org/license")
        db.add(source)
        db.flush()
        asset = Asset(source_id=source.id, title="Synthetic fixture", file_path=str(dummy), rights_verified=True)
        db.add(asset)
        db.flush()
        render = RenderJob(asset_id=asset.id, preset="shorts", status="completed", output_path=str(dummy))
        db.add(render)
        db.flush()
        job = PublishJob(asset_id=asset.id, render_job_id=render.id, title="Synthetic",
                         status="uploading", approved_at=datetime.now(timezone.utc), attempts=1)
        db.add(job)
        db.commit()
        ident = job.id
    calls = []

    def revoke_during_probe(_path):
        calls.append("probe")
        with factory() as other:
            other.execute(update(PublishJob).where(PublishJob.id == ident).values(approved_at=None))
            other.commit()
        return {"duration_seconds": 0, "audio_stream_count": 0}

    monkeypatch.setattr(worker, "probe_media", revoke_during_probe)
    monkeypatch.setattr(worker.settings, "sentinel_required_for_publish", False)
    worker.process_publish_job(ident)
    assert calls == ["probe"]
    with factory() as db:
        saved = db.get(PublishJob, ident)
        assert saved.status == "uploading" and saved.approved_at is None
        assert saved.attempts == 1 and saved.youtube_video_id == ""
        assert saved.completed_at is None
    assert cleared == []
