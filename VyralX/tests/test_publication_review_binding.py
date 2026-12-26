"""Native API/worker/transport regressions; no provider or production DB calls."""
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient
from app import main, worker
from app.database import SessionLocal
from app.models import Asset, PublishJob, RenderJob, Source, utcnow
from app.services import publication_review as review, youtube as yt


@pytest.fixture
def fixture(tmp_path, monkeypatch):
    data = tmp_path / "data"
    renders = tmp_path / "renders"
    data.mkdir()
    renders.mkdir()
    path = renders / "review.mp4"
    path.write_bytes(b"reviewed clip content A")
    monkeypatch.setattr(main.settings, "data_dir", data)
    monkeypatch.setattr(main.settings, "render_dir", renders)
    monkeypatch.setattr(main.settings, "youtube_upload_enabled", True)
    monkeypatch.setattr(main.settings, "sentinel_required_for_publish", False)
    monkeypatch.setattr(main.settings, "youtube_token_file", data / "private" / "token.json")
    monkeypatch.setattr(worker, "_heartbeat", Mock())
    monkeypatch.setattr(worker, "probe_media", lambda p: {"duration_seconds": 12, "audio_stream_count": 0})
    monkeypatch.setattr(worker, "analyze_media_signals", lambda *a, **k: {"status": "analyzed"})
    monkeypatch.setattr(worker, "record_media_file", Mock())
    monkeypatch.setattr("app.services.echo.dispatch_echo_notification", Mock())
    monkeypatch.setattr("app.services.datax.stream_datax_telemetry", Mock())
    network = Mock(return_value="synthetic_video_id")
    monkeypatch.setattr(worker, "upload_video", network)
    with SessionLocal() as db:
        source = Source(title="Verified clip", source_url="https://example.test/owner",
                        platform="manual", creator="Owner fixture",
                        license_name="Written reuse permission", permission_reference="fixture permission grant A",
                        rights_verified=True, status="licensed")
        db.add(source); db.flush()
        asset = Asset(source_id=source.id, title="Clip", file_path=str(path), rights_verified=True)
        db.add(asset); db.flush()
        render = RenderJob(asset_id=asset.id, preset="shorts", status="completed",
                           output_path=str(path), options_json="{}")
        db.add(render); db.commit()
        ids = source.id, asset.id, render.id
    c = TestClient(main.app)
    created = c.post("/api/publish", json=dict(asset_id=ids[1], render_job_id=ids[2],
                       title="Review fixture", confirm_rights=True, privacy_status="private"))
    assert created.status_code == 200, created.text
    job_id = created.json()["job_id"]
    def get_review():
        result = c.get(f"/api/publish/{job_id}/review")
        assert result.status_code == 200, result.text
        return result.json()
    def approve(descriptor):
        return c.post(f"/api/publish/{job_id}/execute",
                      json={"confirm_review": True, "review_sha256": descriptor["review_sha256"]})
    def claim():
        with SessionLocal() as db:
            assert worker.claim_publish_job(db) == job_id
    def saved():
        with SessionLocal() as db:
            row = db.get(PublishJob, job_id)
            return dict(status=row.status, error=row.error, approved_at=row.approved_at,
                        attempts=row.attempts, youtube_id=row.youtube_video_id)
    f = SimpleNamespace(path=path, client=c, job_id=job_id, ids=ids, get_review=get_review,
                        approve=approve, claim=claim, saved=saved, network=network, data=data)
    try:
        yield f
    finally:
        with SessionLocal() as db:
            db.query(PublishJob).filter(PublishJob.id == job_id).delete()
            db.query(RenderJob).filter(RenderJob.id == ids[2]).delete()
            db.query(Asset).filter(Asset.id == ids[1]).delete()
            db.query(Source).filter(Source.id == ids[0]).delete()
            db.commit()


def test_boolean_only_approval_does_not_queue(fixture):
    res=fixture.client.post(f"/api/publish/{fixture.job_id}/execute",json={"confirm_review":True})
    assert res.status_code == 409 and fixture.saved()["status"] == "pending_approval"
    assert not (fixture.data/"publish-review-receipts").exists()


def test_render_changes_between_review_and_approval(fixture):
    descriptor=fixture.get_review()
    fixture.path.write_bytes(b"reviewed clip content B")
    result=fixture.approve(descriptor)
    assert result.status_code == 409 and fixture.saved()["status"] == "pending_approval"


@pytest.mark.parametrize("mutation", ["media", "metadata", "grant", "receipt", "receipt_symlink", "symlink", "before_transport"])
def test_worker_denies_substitution_before_provider(fixture, monkeypatch, mutation):
    descriptor=fixture.get_review()
    assert fixture.approve(descriptor).status_code == 202
    fixture.claim()
    if mutation=="media": fixture.path.write_bytes(b"reviewed clip content B")
    elif mutation=="metadata":
        with SessionLocal() as db:
            job=db.get(PublishJob, fixture.job_id);job.title="Unreviewed title";db.commit()
    elif mutation=="grant":
        with SessionLocal() as db:
            source=db.get(Source,fixture.ids[0]);source.permission_reference="fixture permission grant B";db.commit()
    elif mutation=="receipt":
        path=next((fixture.data/"publish-review-receipts").iterdir());path.write_text("{}")
    elif mutation=="receipt_symlink":
        path=next((fixture.data/"publish-review-receipts").iterdir());original=path.with_suffix(".real");path.rename(original);path.symlink_to(original)
    elif mutation=="symlink":
        other=fixture.path.with_name("copy.mp4");fixture.path.rename(other);fixture.path.symlink_to(other)
    else:
        def change_file(*a, **k):
            fixture.path.write_bytes(b"reviewed clip content B")
            return {"status":"analyzed"}
        monkeypatch.setattr(worker,"analyze_media_signals",change_file)
    worker.process_publish_job(fixture.job_id)
    fixture.network.assert_not_called()
    assert fixture.saved()["status"]=="pending_approval",fixture.saved()
    assert fixture.saved()["approved_at"] is None


def test_exact_review_reaches_mock_transport_with_exact_sha(fixture,monkeypatch):
    descriptor=fixture.get_review()
    assert descriptor["file_sha256"]==hashlib.sha256(fixture.path.read_bytes()).hexdigest()
    assert fixture.approve(descriptor).status_code==202
    fixture.claim()
    seen=[]
    def probe(path):
        p=Path(path)
        seen.append(p)
        assert p != fixture.path and p.read_bytes()==fixture.path.read_bytes()
        return {"duration_seconds":12,"audio_stream_count":0}
    monkeypatch.setattr(worker,"probe_media",probe)
    worker.process_publish_job(fixture.job_id)
    assert fixture.saved()["status"]=="uploaded",fixture.saved()
    assert len(seen)==1 and not seen[0].exists()
    assert fixture.network.call_args.kwargs["expected_review_sha256"]==descriptor["file_sha256"]


def test_unreviewed_legacy_approval_cannot_publish(fixture):
    with SessionLocal() as db:
        job=db.get(PublishJob,fixture.job_id);job.status="queued";job.approved_at=utcnow();db.commit()
    fixture.claim();worker.process_publish_job(fixture.job_id)
    fixture.network.assert_not_called()
    assert fixture.saved()["status"]=="pending_approval"


def test_existing_session_and_invalidated_review_go_uncertain(fixture,monkeypatch):
    assert fixture.approve(fixture.get_review()).status_code==202
    fixture.claim();fixture.path.write_bytes(b"reviewed clip content B")
    monkeypatch.setattr(worker,"upload_session_checkpoint_exists",lambda job:True)
    worker.process_publish_job(fixture.job_id)
    fixture.network.assert_not_called()
    assert fixture.saved()["status"]=="uncertain"


def test_direct_adapter_without_owner_digest_stops_before_credentials(fixture,monkeypatch):
    effects=Mock(side_effect=AssertionError("credentials contacted"))
    monkeypatch.setattr(yt,"youtube_credentials",effects)
    with pytest.raises(review.ReviewBindingError,match="owner-reviewed"):
        yt.upload_video(str(fixture.path),title="Fixture",description="",tags=[],
                        privacy_status="private",category_id="22")
    effects.assert_not_called()


def test_adapter_same_size_substitution_stops_before_credentials(fixture,monkeypatch):
    descriptor=fixture.get_review()
    digest=descriptor["file_sha256"]
    assert fixture.approve(descriptor).status_code==202
    approved_at=fixture.saved()["approved_at"]
    fixture.path.write_bytes(b"reviewed clip content B")
    effects=Mock(side_effect=AssertionError("credentials contacted"))
    monkeypatch.setattr(yt,"youtube_credentials",effects)
    with pytest.raises(review.ReviewBindingError,match="do not match"):
        yt.upload_video(str(fixture.path),title="Review fixture",description="",tags=[],
                        privacy_status="private",category_id=descriptor["metadata"]["category_id"],
                        expected_review_sha256=digest,publish_job_id=fixture.job_id,upload_attempt=1,
                        approval_descriptor=descriptor,approval_timestamp=approved_at)
    effects.assert_not_called()


def test_adapter_upload_uses_sealed_reviewed_bytes_after_source_changes(fixture,monkeypatch):
    original=fixture.path.read_bytes()
    descriptor=fixture.get_review()
    digest=hashlib.sha256(original).hexdigest()
    assert fixture.approve(descriptor).status_code==202
    approved_at=fixture.saved()["approved_at"]
    monkeypatch.setattr(yt,"youtube_credentials",lambda:object())
    class Session:
        def __enter__(self): return self
        def __exit__(self,*a): pass
        def put(self,url,**kw):
            assert kw["data"]==original
            return SimpleNamespace(status_code=200,json=lambda:{"id":"synthetic-video"})
    monkeypatch.setattr(yt,"AuthorizedSession",lambda _:Session())
    def start(*a,**k):
        fixture.path.write_bytes(b"reviewed clip content B")
        return "fake-session"
    monkeypatch.setattr(yt,"_start_upload_session",start)
    assert yt.upload_video(str(fixture.path),title="Review fixture",description="",tags=[],
                           privacy_status="private",category_id=descriptor["metadata"]["category_id"],
                           expected_review_sha256=digest,publish_job_id=fixture.job_id,upload_attempt=1,
                           approval_descriptor=descriptor,approval_timestamp=approved_at)=="synthetic-video"

def test_real_silent_clip_review_and_quality_scan(fixture, monkeypatch):
    import os
    import shutil
    import subprocess
    from app.services.probe import probe_media
    from app.services.media_quality import analyze_media_signals
    actual = os.environ.get("VYRALX_REVIEW_MEDIA")
    if actual:
        shutil.copyfile(actual,fixture.path)
        assert hashlib.sha256(fixture.path.read_bytes()).hexdigest()==os.environ["VYRALX_REVIEW_MEDIA_SHA256"]
    else:
        if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
            pytest.skip("FFmpeg unavailable for silent-media integration fixture")
        subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","lavfi",
                        "-i","color=c=blue:s=180x320:r=15:d=3","-an","-c:v","libx264",
                        "-threads","1",str(fixture.path)],check=True,timeout=20)
    seen=[]
    def scan(path,**kwargs):
        result=analyze_media_signals(path,**kwargs)
        seen.append(result)
        assert result["status"]=="analyzed" and not result["black_intervals"]
        return result
    monkeypatch.setattr(worker,"probe_media",probe_media)
    monkeypatch.setattr(worker,"analyze_media_signals",scan)
    metadata=probe_media(fixture.path)
    assert metadata["audio_stream_count"]==0 and metadata["duration_seconds"]>0
    descriptor=fixture.get_review()
    downloaded=fixture.client.get(f"/api/render/{fixture.ids[2]}/download")
    assert downloaded.status_code==200
    assert hashlib.sha256(downloaded.content).hexdigest()==descriptor["file_sha256"]
    assert fixture.approve(descriptor).status_code==202
    fixture.claim();worker.process_publish_job(fixture.job_id)
    assert fixture.saved()["status"]=="uploaded",fixture.saved()
    assert len(seen)==1
    fixture.network.assert_called_once()


def test_thumbnail_bytes_are_reviewed_and_substitution_rejected(fixture):
    thumb=fixture.path.with_name("thumb.jpg")
    thumb.write_bytes(b"\xff\xd8test-thumbnail-A\xff\xd9")
    with SessionLocal() as db:
        job=db.get(PublishJob,fixture.job_id);job.thumbnail_path=str(thumb);db.commit()
    descriptor=fixture.get_review()
    digest=descriptor["metadata"]["thumbnail_sha256"]
    assert digest==hashlib.sha256(thumb.read_bytes()).hexdigest()
    route=f"/api/publish/{fixture.job_id}/review-thumbnail?sha256={digest}"
    assert fixture.client.get(route).content==thumb.read_bytes()
    thumb.write_bytes(b"\xff\xd8test-thumbnail-B\xff\xd9")
    assert fixture.client.get(route).status_code==409
    assert fixture.approve(descriptor).status_code==409
    fixture.network.assert_not_called()


def test_approval_receipt_storage_failure_rolls_back_queue(fixture,tmp_path):
    descriptor=fixture.get_review()
    outside=tmp_path/"not-receipt-storage"
    outside.mkdir()
    (fixture.data/"publish-review-receipts").symlink_to(outside,target_is_directory=True)
    response=fixture.approve(descriptor)
    assert response.status_code==503,response.text
    assert fixture.saved()["status"]=="pending_approval"
    assert fixture.saved()["approved_at"] is None and list(outside.iterdir())==[]


def test_worker_render_reference_changes_during_quality_scan(fixture,monkeypatch):
    assert fixture.approve(fixture.get_review()).status_code==202
    fixture.claim()
    alternate_id=[]
    def change_render(*a,**k):
        with SessionLocal() as db:
            alternate=RenderJob(asset_id=fixture.ids[1],preset="shorts",status="completed",
                                output_path=str(fixture.path),options_json="{}")
            db.add(alternate);db.flush();alternate_id.append(alternate.id)
            db.get(PublishJob,fixture.job_id).render_job_id=alternate.id;db.commit()
        return {"status":"analyzed"}
    monkeypatch.setattr(worker,"analyze_media_signals",change_render)
    try:
        worker.process_publish_job(fixture.job_id)
        fixture.network.assert_not_called()
        assert fixture.saved()["status"]=="pending_approval"
    finally:
        if alternate_id:
            with SessionLocal() as db:
                db.get(PublishJob,fixture.job_id).render_job_id=fixture.ids[2]
                db.query(RenderJob).filter(RenderJob.id==alternate_id[0]).delete()
                db.commit()



@pytest.mark.parametrize("mode",["digest_only","forged_descriptor","provider_metadata"])
def test_public_adapter_requires_exact_persisted_proof(fixture,monkeypatch,mode):
    descriptor=fixture.get_review()
    assert fixture.approve(descriptor).status_code==202
    approved_at=fixture.saved()["approved_at"]
    network=Mock(side_effect=AssertionError("unreviewed metadata reached provider credentials"))
    monkeypatch.setattr(yt,"youtube_credentials",network)
    digest=descriptor["file_sha256"]
    kwargs=dict(title="Review fixture",description="",tags=[],privacy_status="private",
                category_id=descriptor["metadata"]["category_id"],expected_review_sha256=digest,
                publish_job_id=fixture.job_id,upload_attempt=1,
                approval_descriptor=descriptor,approval_timestamp=approved_at)
    if mode=="digest_only":
        kwargs.pop("approval_descriptor")
    elif mode=="forged_descriptor":
        descriptor["file_sha256"]="a"*64
        kwargs["expected_review_sha256"]="a"*64
    else:
        kwargs["title"]="Unreviewed title"
    with pytest.raises(review.ReviewBindingError):
        yt.upload_video(str(fixture.path),**kwargs)
    network.assert_not_called()


def test_x12_malformed_descriptor_and_receipt_collision_typed(tmp_path):
    # Regression (PR #4913 NEEDS): malformed descriptor/receipt
    # collision paths tracebacked raw instead of typed
    # ReviewBindingError denial.
    from datetime import datetime, timezone
    settings = SimpleNamespace(data_dir=tmp_path)
    approved_at = datetime(2026, 12, 26, tzinfo=timezone.utc)
    # Descriptor without job_id (digest self-consistent).
    descriptor = {"title": "fixture"}
    descriptor["review_sha256"] = review._digest(descriptor)
    with pytest.raises(review.ReviewBindingError):
        review.record_approval(settings, descriptor, approved_at)
    with pytest.raises(review.ReviewBindingError):
        review.validate_approval(settings, descriptor, approved_at)
    # Non-datetime approved_at: _time typed, not AttributeError.
    descriptor = {"job_id": 7}
    descriptor["review_sha256"] = review._digest(descriptor)
    with pytest.raises(review.ReviewBindingError):
        review.record_approval(settings, descriptor, "2026-12-26")
    # Receipt collision: second record typed, not FileExistsError.
    review.record_approval(settings, descriptor, approved_at)
    review.validate_approval(settings, descriptor, approved_at)
    with pytest.raises(review.ReviewBindingError, match="already recorded"):
        review.record_approval(settings, descriptor, approved_at)
