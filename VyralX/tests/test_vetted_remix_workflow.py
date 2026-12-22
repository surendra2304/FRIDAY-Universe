"""Official metadata stubs + actual local asset/queue/worker render.

The footage and music are self-generated test tones and test-pattern images,
not a viral video, creator permission, or public publish operation.
"""
import hashlib
import json
import shutil
import subprocess
from datetime import datetime, timezone

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app.config import get_settings
from app.database import Base
from app.models import Asset, PublishJob, RenderJob, Source
from app.services import audio_mixer, probe, renderer, youtube
from app.services.vetted_remix_workflow import MANIFEST_NAME, run_workflow_cycle
from tests.test_youtube_reuse_leads import FakeYouTube, _video


@pytest.fixture
def lab(tmp_path, monkeypatch):
    from app import main, worker
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not shutil.which("ffprobe"):
        pytest.skip("FFmpeg and FFprobe required")
    data, media, renders, music = [tmp_path / n for n in ("data", "media", "renders", "music")]
    for folder in (data, media, renders, music):
        folder.mkdir()
    settings = get_settings().model_copy(update=dict(
        data_dir=data, media_dir=media, render_dir=renders, ffmpeg_bin=ffmpeg,
        ffprobe_bin=shutil.which("ffprobe"), max_upload_mb=64, max_render_seconds=120,
        render_max_cpu_threads=2, render_max_memory_mb=4096,
        viral_bgm_library_dir=str(music), viral_bgm_catalog_path=str(music / "catalog.json"),
        viral_min_source_views=100000,
    ))
    engine = create_engine(f"sqlite:///{tmp_path / 'workflow.db'}")
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    monkeypatch.setattr(main, "settings", settings)
    monkeypatch.setattr(worker, "settings", settings)
    monkeypatch.setattr(worker, "SessionLocal", sessions)
    monkeypatch.setattr(renderer, "get_settings", lambda: settings)
    monkeypatch.setattr(probe, "get_settings", lambda: settings)
    monkeypatch.setattr(audio_mixer, "get_settings", lambda: settings)
    # Preserve portrait proportions, but use a small preset to keep real CI fast.
    monkeypatch.setitem(renderer.PRESETS, "shorts", (180, 320))
    video, track = media / "owned-synthetic-fixture.mp4", music / "synthetic-bed.wav"
    subprocess.run([ffmpeg, "-v", "error", "-y", "-f", "lavfi", "-i",
                    "testsrc2=s=90x160:r=25:d=16",
                    "-f", "lavfi", "-i", "sine=frequency=440:duration=16",
                    "-c:v", "mpeg4", "-c:a", "aac", str(video)], check=True)
    subprocess.run([ffmpeg, "-v", "error", "-y", "-f", "lavfi", "-i",
                    "sine=frequency=900:duration=18", str(track)], check=True)
    digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
    evidence = "https://example.test/synthetic-fixture-only"
    (music / "catalog.json").write_text(json.dumps({"tracks":[{
        "file":track.name, "title":"Owned synthetic test tone", "artist":"Test fixture",
        "moods":["ambient_explainer"], "remix_permission":{
            "edit_and_channel_upload":True, "credit_required":False,
            "sha256":digest(track), "evidence_url":evidence,
        },
    }]}))
    with sessions() as db:
        src = Source(title="Owned synthetic fixture", platform="youtube", creator="Fixture Creator",
                     source_url="https://www.youtube.com/watch?v=abcdefghijk",
                     license_name="Owned test fixture only", permission_reference=evidence,
                     rights_verified=True)
        db.add(src); db.flush()
        asset = Asset(title=src.title, source_id=src.id, file_path=str(video),
                      duration_seconds=16, width=90, height=160, rights_verified=True)
        db.add(asset); db.flush()
        review = dict(video_id="abcdefghijk", asset_id=asset.id, source_id=src.id,
            source_sha256=digest(video), review_reference="Explicit synthetic fixture review only",
            reviewed_at=datetime.now(timezone.utc).isoformat(), exact_origin_url=src.source_url,
            authorized_download_reference=evidence, source_permission_reference=evidence,
            audio_permission_reference=evidence, audiovisual_reuse_approved=True,
            exact_download_approved=True, source_audio="cleared", branding_absent=True,
            conflicting_captions_absent=True, hook_description="Moving test pattern at beginning",
            payoff_description="Test pattern persists to final frame", hook_at_seconds=0,
            payoff_at_seconds=15, trim_start_seconds=0, trim_end_seconds=16,
            subtitle_segments=[dict(start_seconds=0.2,end_seconds=2.0,text="OWNED TEST FIXTURE")],
            bgm_mood="ambient_explainer", music_file=track.name, music_sha256=digest(track),
            music_evidence_url=evidence)
        db.commit()
    manifest = data / MANIFEST_NAME
    manifest.write_text(json.dumps([review]))
    api = FakeYouTube([
        _video("bcdefghijkl", age_days=1, duration="PT16S", views=700000, channel="Other Creator"),
        _video("abcdefghijk", age_days=2,duration="PT16S",views=500000,channel="Fixture Creator"),
    ])
    monkeypatch.setattr(youtube, "youtube_service", lambda: api)
    yield sessions, settings, manifest, review, video, track, api
    engine.dispose()


def test_actual_intake_and_worker_render_then_duplicate_is_held(lab, monkeypatch):
    # Server5 runs Python 3.10, which has no hashlib.file_digest.
    monkeypatch.delattr(hashlib, "file_digest", raising=False)
    from app import main, worker
    sessions, settings, _, review, _, track, api = lab
    with sessions() as db:
        result = main.run_approved_short_remix_workflow(db)
        assert result["status"] == "queued_for_review" and result["queued"]
        assert result["video_id"] == review["video_id"] and result["review_required"]
        assert result["decisions"] == [{"video_id":"bcdefghijkl",
            "reason":"No independent source/audio rights and quality approval"}]
        assert not result["uploaded"]
        job = db.get(RenderJob, result["job_id"])
        opts = json.loads(job.options_json)
        assert opts["remix_source_sha256"] == review["source_sha256"]
        assert opts["remix_preview_only"] is True
        assert worker.claim_render_job(db) == job.id
        job_id = job.id
    worker.process_render_job(job_id)
    with sessions() as db:
        job = db.get(RenderJob, job_id)
        assert job.status == "completed", job.error
        options = json.loads(job.options_json)
        assert options["remix_bgm_source"] == "cleared_library"
        assert options["remix_bgm_track"]["sha256"] == review["music_sha256"]
        assert options["remix_caption_style"] == "animated_depth"
        assert options["remix_render_sha256"]
        assert options["vetted_remix_signal_review"] == {"passed": True, "reason": "decoded_signal_review_passed"}
        assert probe.probe_media(job.output_path)["audio_stream_count"] == 1
        subprocess.run([settings.ffmpeg_bin, "-v", "error", "-xerror", "-i", job.output_path,
                        "-f", "null", "-"], check=True)
        repeated = main.run_approved_short_remix_workflow(db)
        assert not repeated["queued"]
        assert any("duplicate prohibited" in row["reason"] for row in repeated["decisions"])
        assert len(db.scalars(select(RenderJob)).all()) == 1
        assert db.scalars(select(PublishJob)).all() == []
        # Approval-time checks must use the same portable exact-byte digest.
        from app.services.viral_bgm import require_current_remix_music_clearance
        from app.services.viral_repurposer import remix_file_matches_review
        from pathlib import Path
        assert remix_file_matches_review(job.output_path, options)
        require_current_remix_music_clearance(options, settings)
        Path(job.output_path).write_bytes(Path(job.output_path).read_bytes() + b"tampered")
        assert not remix_file_matches_review(job.output_path, options)
        track.write_bytes(track.read_bytes() + b"tampered")
        with pytest.raises(ValueError, match="music clearance or file changed"):
            require_current_remix_music_clearance(options, settings)
    assert all(params["videoLicense"] == "creativeCommon"
               for name, params in api.calls if name == "search")


@pytest.mark.parametrize("failure", ["missing_review", "branding", "source_changed", "music_changed",
                                     "audio_permission", "future_review", "unreviewed_media"])
def test_fail_closed_without_a_valid_reviewed_asset(lab, failure):
    sessions, settings, manifest, review, video, track, api = lab
    if failure == "missing_review":
        manifest.unlink()
    elif failure == "branding":
        review["branding_absent"] = False
    elif failure == "source_changed":
        video.write_bytes(video.read_bytes() + b"changed")
    elif failure == "music_changed":
        track.write_bytes(track.read_bytes() + b"changed")
    elif failure == "audio_permission":
        review["audio_permission_reference"] = ""
    elif failure == "future_review":
        review["reviewed_at"] = "2099-01-01T00:00:00Z"
    elif failure == "unreviewed_media":
        review["asset_id"] += 1000
    if manifest.exists():
        manifest.write_text(json.dumps([review]))
    with sessions() as db:
        out = run_workflow_cycle(db, settings, service=api)
        assert not out["queued"] and out["status"] == "blocked"
        assert db.scalars(select(RenderJob)).all() == []
        assert db.scalars(select(PublishJob)).all() == []


@pytest.mark.parametrize("change", ["review_revoked", "music_changed", "source_changed", "queue_tamper"])
def test_worker_rechecks_approval_and_bytes_before_render(lab, change, monkeypatch):
    monkeypatch.delattr(hashlib, "file_digest", raising=False)
    from app import worker
    sessions, settings, manifest, review, video, track, api = lab
    with sessions() as db:
        out = run_workflow_cycle(db, settings, service=api)
        assert out["queued"], out
        job_id = out["job_id"]
        if change == "queue_tamper":
            job = db.get(RenderJob, job_id)
            options = json.loads(job.options_json); options["trim_end_seconds"] = 15
            job.options_json = json.dumps(options); db.commit()
        assert worker.claim_render_job(db) == job_id
    if change == "review_revoked":
        manifest.unlink()
    elif change == "music_changed":
        track.write_bytes(track.read_bytes() + b"changed after queue")
    elif change == "source_changed":
        video.write_bytes(video.read_bytes() + b"changed after queue")
    worker.process_render_job(job_id)
    with sessions() as db:
        job = db.get(RenderJob, job_id)
        assert job.status == "failed" and not job.output_path
        assert db.scalars(select(PublishJob)).all() == []


def test_opt_in_scheduler_rate_limits_and_requires_independent_manifest(lab, monkeypatch):
    from datetime import timedelta
    from app.services import vetted_remix_workflow as workflow
    sessions, settings, manifest, review, _, _, api = lab
    monkeypatch.setattr(workflow, "_scheduled_thread", None)
    starts = []
    class Thread:
        def __init__(self, **kwargs):
            self.target = kwargs["target"]
        def is_alive(self):
            return False
        def start(self):
            starts.append(True)
            # Synchronously exercise the real cycle using fake official metadata
            # and the approved synthetic local fixture, no network or upload.
            self.target()
    now = datetime.now(timezone.utc)
    assert not workflow.maybe_schedule_vetted_workflow(settings, sessions, now=now, thread_factory=Thread)
    cfg = settings.model_copy(update={"vetted_remix_workflow_enabled": True})
    assert workflow.maybe_schedule_vetted_workflow(cfg, sessions, now=now, thread_factory=Thread)
    monkeypatch.setattr(workflow, "_scheduled_thread", None)  # simulate restart
    assert not workflow.maybe_schedule_vetted_workflow(cfg, sessions, now=now+timedelta(minutes=10), thread_factory=Thread)
    manifest.unlink()
    assert not workflow.maybe_schedule_vetted_workflow(cfg, sessions, now=now+timedelta(hours=7), thread_factory=Thread)
    assert starts == [True]
    with sessions() as db:
        jobs = db.scalars(select(RenderJob)).all()
        assert len(jobs) == 1 and jobs[0].status == "queued"
        assert db.scalars(select(PublishJob)).all() == []


def test_official_lead_research_remains_nonrenderable_without_review(lab):
    from app import main
    sessions, settings, manifest, *_ = lab
    manifest.unlink()
    result = main.discover_official_remix_leads()
    assert result["status"] == "leads_only" and result["count"] == 2
    assert all(not lead["rights_verified"] and not lead["renderable"]
               and lead["media_url"] is None for lead in result["items"])
    with sessions() as db:
        assert db.scalars(select(RenderJob)).all() == []
        assert db.scalars(select(PublishJob)).all() == []


def test_vetted_music_staging_failure_never_falls_back_to_synth(lab, monkeypatch):
    from app import worker
    sessions, settings, manifest, review, _, _, api = lab
    with sessions() as db:
        out = run_workflow_cycle(db, settings, service=api)
        assert out["queued"], out
        job_id = out["job_id"]
        assert worker.claim_render_job(db) == job_id
    fallback = []
    def fail_bed(*args):
        raise RuntimeError("missing explicitly approved soundtrack")
    monkeypatch.setattr(worker, "render_cleared_remix_bed", fail_bed)
    monkeypatch.setattr(worker, "synthesize_ambient_pad_bgm", lambda *args, **kw: fallback.append(True))
    worker.process_render_job(job_id)
    with sessions() as db:
        job = db.get(RenderJob, job_id)
        assert job.status == "failed" and "no substitute" in job.error
        assert not job.output_path and not fallback
        assert db.scalars(select(PublishJob)).all() == []


@pytest.mark.parametrize("defect", ["black", "silent", "scan_unavailable"])
def test_vetted_worker_holds_unusable_decoded_media(lab, monkeypatch, defect):
    """Rights-approved inputs alone cannot certify a defective completed render."""
    from app import worker
    sessions, settings, _, _, _, _, api = lab
    with sessions() as db:
        out = run_workflow_cycle(db, settings, service=api)
        assert out["queued"]
        job_id = out["job_id"]
        assert worker.claim_render_job(db) == job_id
    if defect == "scan_unavailable":
        monkeypatch.setattr(worker, "analyze_media_signals", lambda *a, **k: {"status":"unavailable"})
    else:
        def defective_render(input_path, output, preset, **kwargs):
            # Create a valid, decodable container and full-duration streams, but
            # strip either the visual content or audible mix. This is not an
            # original video fallback: it is a synthetic adverse test renderer.
            video = ("color=black:s=90x160:r=25:d=16" if defect == "black"
                     else "testsrc2=s=90x160:r=25:d=16")
            audio = ("anullsrc=r=48000:cl=mono" if defect == "silent"
                     else "sine=frequency=440:sample_rate=48000:duration=16")
            subprocess.run([settings.ffmpeg_bin, "-v", "error", "-y",
                            "-f", "lavfi", "-i", video, "-f", "lavfi", "-i", audio,
                            "-t", "16", "-af", "volume=2", "-c:v", "mpeg4",
                            "-c:a", "aac", str(output)], check=True)
            return str(output)
        monkeypatch.setattr(worker, "render_video", defective_render)
    worker.process_render_job(job_id)
    with sessions() as db:
        job = db.get(RenderJob, job_id)
        assert job.status == "failed" and not job.output_path
        assert "failed decoded signal QA" in job.error
        if defect == "black":
            assert "black_frames_detected" in job.error
        elif defect == "scan_unavailable":
            assert "signal_measurement_unavailable" in job.error
        assert db.scalars(select(PublishJob)).all() == []
        assert not list(settings.render_dir.glob("*.mp4"))


@pytest.mark.parametrize("cue,reason", [
    (dict(start_seconds=.2,end_seconds=.21,text="Blink"), "too brief"),
    (dict(start_seconds=.2,end_seconds=3,text=" ".join(["readable"]*13)), "row budget"),
    (dict(start_seconds=.2,end_seconds=2,text="Review {unsafe} markup"), "unsafe markup"),
])
def test_unreadable_reviewed_caption_does_not_spend_render_slot(lab,cue,reason):
    sessions, settings, manifest, review, _, _, api = lab
    review["subtitle_segments"]=[cue]
    manifest.write_text(json.dumps([review]))
    with sessions() as db:
        outcome=run_workflow_cycle(db, settings, service=api)
        assert not outcome["queued"] and outcome["status"]=="blocked"
        assert any(reason in decision["reason"] for decision in outcome["decisions"])
        assert db.scalars(select(RenderJob)).all()==[]
        assert db.scalars(select(PublishJob)).all()==[]
