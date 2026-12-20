from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from app.schemas import PublishApprovalRequest
from app.services import youtube as yt


@pytest.fixture
def review(monkeypatch):
    settings = SimpleNamespace(youtube_owner_key="k" * 40, api_key="a" * 40,
                               youtube_upload_enabled=True, youtube_category_id="28")
    monkeypatch.setattr(yt, "get_settings", lambda: settings)
    monkeypatch.setattr(yt, "_active_approval", lambda *_: True)
    credentials = Mock(side_effect=AssertionError("mock OAuth boundary"))
    monkeypatch.setattr(yt, "youtube_credentials", credentials)
    monkeypatch.setattr(yt, "load_upload_session_checkpoint", lambda *_: None)
    monkeypatch.setattr(yt, "upload_session_checkpoint_exists", lambda *_: False)
    job = SimpleNamespace(id=7, attempts=0, title="reviewed", description="text", tags_json="[]",
                          privacy_status="private", category_id="", scheduled_at="")
    render = SimpleNamespace(output_path=__file__)
    args = dict(file_path=__file__, title=job.title, description=job.description, tags=[],
                privacy_status="private", category_id="28", publish_job_id=7, upload_attempt=1,
                approval=yt.sign_review(settings, job, render))
    return settings, credentials, args


@pytest.mark.parametrize("value", [1, "yes", "true", None, [], {}])
def test_confirmation_requires_boolean(value):
    with pytest.raises(ValidationError):
        PublishApprovalRequest(confirm_review=value)


@pytest.mark.parametrize("key", ["", " ", "short", "a" * 40, "x" * 40])
def test_missing_shared_or_rotated_key(review, key):
    settings, credentials, args = review
    settings.youtube_owner_key = key
    with pytest.raises(PermissionError):
        yt.upload_video(**args)
    credentials.assert_not_called()


def test_only_approved_upload_reaches_mock_oauth(review):
    _, credentials, args = review
    with pytest.raises(AssertionError, match="mock OAuth"):
        yt.upload_video(**args)
    credentials.assert_called_once()


def test_parallel_bypass_attempts(review):
    _, credentials, args = review
    changes = [
        dict(approval=None), dict(approval="0" * 64), dict(upload_attempt=2),
        dict(publish_job_id=8), dict(title="changed"), dict(tags=["new"]),
        dict(description="changed"), dict(category_id="24"), dict(privacy_status="public"),
        dict(privacy_status="unlisted"), dict(scheduled_at="2099-01-01T00:00:00Z"),
        dict(file_path=str(Path(yt.__file__))), dict(publish_job_id=None, upload_attempt=None),
    ]

    def deny(change):
        with pytest.raises(PermissionError):
            yt.upload_video(**(args | change))

    with ThreadPoolExecutor(max_workers=16) as pool:
        list(pool.map(deny, changes * 100))
    credentials.assert_not_called()


def test_replay_after_completion(review, monkeypatch):
    _, credentials, args = review
    monkeypatch.setattr(yt, "_active_approval", lambda *_: False)
    with pytest.raises(PermissionError, match="no longer active"):
        yt.upload_video(**args)
    credentials.assert_not_called()


def test_render_changes_during_transfer_cannot_change_approved_bytes(tmp_path):
    video = tmp_path / "reviewed.mp4"
    original = b"a" * (1024 * 1024 + 1)
    video.write_bytes(original)
    digest = yt._file_sha256(video)
    with yt._approved_snapshot(video, digest, len(original)) as transfer:
        video.write_bytes(b"b" * len(original))
        assert transfer.read() == original
        transfer.seek(100)
        assert transfer.read() == original[100:]
    assert transfer.closed
    with pytest.raises(PermissionError):
        with yt._approved_snapshot(video, digest, len(original)):
            pytest.fail("Unapproved replacement reached transport")


def test_schedule_and_attempt_are_bound_before_oauth(review):
    settings, credentials, args = review
    schedule = "2099-01-01T08:00:00Z"
    signature = yt.owner_signature(
        settings, 7, 1, yt._file_sha256(Path(__file__)), args["title"], args["description"],
        [], "private", "28", schedule,
    )
    signed = dict(args, scheduled_at=schedule, approval=signature)
    for changes in (dict(scheduled_at="2099-01-01T08:01:00Z"),
                    dict(scheduled_at=""), dict(upload_attempt=2)):
        with pytest.raises(PermissionError):
            yt.upload_video(**{**signed, **changes})
    for changes in (dict(scheduled_at="2001-01-01T08:00:00Z"),
                    dict(scheduled_at="2099-01-01T08:00:00"), dict(privacy_status="public")):
        with pytest.raises(ValueError):
            yt.upload_video(**{**signed, **changes})
    credentials.assert_not_called()
    with pytest.raises(AssertionError, match="mock OAuth boundary"):
        yt.upload_video(**signed)
    credentials.assert_called_once()


def test_failed_retry_drops_signature_and_requires_review():
    from datetime import datetime, timezone
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from app.main import retry_publish_job
    from app.models import PublishJob

    engine = create_engine("sqlite://")
    PublishJob.__table__.create(engine)
    with Session(engine) as db:
        job = PublishJob(asset_id=1, render_job_id=2, title="Scheduled", status="failed",
                         owner_signature="x"*64, approved_at=datetime.now(timezone.utc),
                         scheduled_at="2099-01-01T08:00:00Z")
        db.add(job)
        db.commit()
        retry_publish_job(job.id, db)
        db.refresh(job)
        assert job.status == "pending_approval"
        assert job.approved_at is None
        assert job.owner_signature is None
        assert job.scheduled_at == "2099-01-01T08:00:00Z"


def test_queue_preview_keeps_review_time_separate_from_suggestions(monkeypatch):
    from app.services import drip_scheduler as drip

    rows = [SimpleNamespace(id=i, status=status, scheduled_at=when, render_job_id=5, title="Preview")
            for i, (status, when) in enumerate([
                ("pending_approval", "2099-01-01T14:30:00+05:30"),
                ("failed", ""), ("queued", "2099-01-03T08:00:00Z"),
                ("pending_approval", "bad date")])]
    rows[2].approved_at = True
    rows[2].owner_signature = "test"
    db = Mock()
    db.query.return_value.filter.return_value.order_by.return_value.all.return_value = rows
    from contextlib import nullcontext
    monkeypatch.setattr(drip, "SessionLocal", lambda: nullcontext(db))
    slots = drip.get_queued_publication_schedule()
    assert slots[0]["scheduled_slot_utc"] is None
    assert slots[0]["requested_slot_utc"] == "2099-01-01T09:00:00+00:00"
    assert slots[1]["scheduled_slot_utc"] is None
    assert slots[1]["suggested_slot_utc"]
    assert slots[2]["scheduled_slot_utc"] == "2099-01-03T08:00:00+00:00"
    assert slots[3]["invalid_schedule"]
    assert slots[3]["suggested_slot_utc"] is None
    db.commit.assert_not_called()


def test_review_binds_cover_bytes_before_oauth(review, tmp_path, monkeypatch):
    from PIL import Image
    settings, credentials, args = review
    settings.render_dir = tmp_path
    path = tmp_path / "review.png"
    Image.new("RGB", (24, 24), "blue").save(path)
    job = SimpleNamespace(id=7, attempts=0, title="reviewed", description="text",
                          tags_json="[]", privacy_status="private", category_id="",
                          scheduled_at="", thumbnail_path=str(path))
    render = SimpleNamespace(output_path=__file__)
    digest = yt._file_sha256(path)
    signed = yt.sign_review(settings, job, render, cover_sha256=digest)
    assert signed != args["approval"]
    Image.new("RGB", (24, 24), "red").save(path)
    with pytest.raises(ValueError):
        yt.sign_review(settings, job, render, cover_sha256=digest)
    for other in ("", yt._file_sha256(path)):
        with pytest.raises(PermissionError):
            yt.upload_video(**(args | dict(approval=signed, cover_sha256=other)))
    service = Mock()
    monkeypatch.setattr(yt, "youtube_service", service)
    with pytest.raises(PermissionError):
        yt.set_thumbnail("abcdefghijk", str(path), expected_sha256=digest)
    service.assert_not_called()
    credentials.assert_not_called()
