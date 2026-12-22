"""One bounded, rights-first cycle from official discovery to render review.

The operator-maintained manifest is an independent approval boundary. Discovery
never creates that file, downloads media or treats a search license as proof.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import tempfile
import threading
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, Field, StrictBool, model_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Asset, RenderJob, Source
from app.schemas import CaptionSegment
from app.services.media_digest import stream_sha256
from app.services.probe import probe_media
from app.services.rights import source_is_publishable
from app.services.shorts_queue import ExistingShortRemixRequest, enqueue_existing_short_remix
from app.services.viral_bgm import select_cleared_remix_track
from app.services.viral_repurposer import youtube_video_id
from app.services.youtube_api_discovery import discover_reuse_leads

MANIFEST_NAME = "approved-remix-sources.json"
MAX_MANIFEST_BYTES = 1_000_000
MOODS = Literal["ambient_explainer", "high_energy", "suspense_mystery",
                "uplifting_cinematic", "cyber_futuristic"]


class ReviewBlocked(ValueError):
    """A safe, user-readable blocker, not a substitute asset."""


def _https_reference(value: str) -> bool:
    try:
        url = urlsplit(value)
        return (url.scheme == "https" and bool(url.hostname)
                and not url.username and not url.password and not url.fragment)
    except ValueError:
        return False


class ApprovedRemix(BaseModel):
    model_config = ConfigDict(extra="forbid")
    video_id: str = Field(pattern=r"^[A-Za-z0-9_-]{11}$")
    asset_id: int = Field(gt=0, strict=True)
    source_id: int = Field(gt=0, strict=True)
    source_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    review_reference: str = Field(min_length=12, max_length=500)
    reviewed_at: datetime
    exact_origin_url: str = Field(max_length=2048)
    authorized_download_reference: str = Field(min_length=12, max_length=2048)
    source_permission_reference: str = Field(min_length=12, max_length=2048)
    audio_permission_reference: str = Field(min_length=12, max_length=2048)
    audiovisual_reuse_approved: StrictBool
    exact_download_approved: StrictBool
    source_audio: Literal["cleared", "no_audio"]
    branding_absent: StrictBool
    conflicting_captions_absent: StrictBool
    hook_description: str = Field(min_length=12, max_length=500)
    payoff_description: str = Field(min_length=12, max_length=500)
    hook_at_seconds: float = Field(ge=0, le=3, allow_inf_nan=False)
    payoff_at_seconds: float = Field(gt=0, allow_inf_nan=False)
    trim_start_seconds: float = Field(ge=0, allow_inf_nan=False)
    trim_end_seconds: float = Field(gt=0, allow_inf_nan=False)
    subtitle_segments: list[CaptionSegment] = Field(default_factory=list, max_length=100)
    bgm_mood: MOODS
    music_file: str = Field(min_length=1, max_length=200)
    music_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    music_evidence_url: str = Field(min_length=12, max_length=2048)

    @model_validator(mode="after")
    def _approved(self):
        if youtube_video_id(self.exact_origin_url) != self.video_id:
            raise ValueError("Review must identify this exact source page")
        refs = (self.authorized_download_reference, self.source_permission_reference,
                self.audio_permission_reference, self.music_evidence_url)
        if not all(_https_reference(ref) for ref in refs):
            raise ValueError("Explicit HTTPS download, visual, audio and music evidence is required")
        if not all((self.audiovisual_reuse_approved, self.exact_download_approved,
                    self.branding_absent, self.conflicting_captions_absent)):
            raise ValueError("Review has not approved all required reuse and quality checks")
        if any(len(" ".join(v.split())) < 12 for v in
               (self.review_reference, self.hook_description, self.payoff_description)):
            raise ValueError("Concrete review, hook and payoff descriptions are required")
        if self.reviewed_at.tzinfo is None:
            raise ValueError("Review timestamp must include timezone")
        length = self.trim_end_seconds - self.trim_start_seconds
        if not 15 <= length < 60 or not length * 0.5 <= self.payoff_at_seconds <= length:
            raise ValueError("Select a 15–<60 second clip with a reviewed ending payoff")
        if Path(self.music_file).name != self.music_file:
            raise ValueError("Music must name an approved library file")
        return self

    def digest(self) -> str:
        return hashlib.sha256(json.dumps(self.model_dump(mode="json"), sort_keys=True,
                                         separators=(",", ":")).encode()).hexdigest()

    def queue_metadata(self) -> dict:
        return {"video_id": self.video_id, "asset_id": self.asset_id,
                "source_id": self.source_id, "source_sha256": self.source_sha256,
                "review_sha256": self.digest(), "music_file": self.music_file,
                "music_sha256": self.music_sha256, "music_evidence_url": self.music_evidence_url}


def load_reviews(settings) -> dict[str, ApprovedRemix]:
    path = Path(settings.data_dir) / MANIFEST_NAME
    try:
        if path.is_symlink() or not 0 < path.stat().st_size <= MAX_MANIFEST_BYTES:
            raise ReviewBlocked("Approved-source manifest is missing, unsafe or oversized")
        raw = path.read_bytes()
        if len(raw) > MAX_MANIFEST_BYTES:
            raise ReviewBlocked("Approved-source manifest exceeds its size limit")
        def unique(pairs):
            result = {}
            for k, v in pairs:
                if k in result:
                    raise ValueError("Duplicate manifest object key")
                result[k] = v
            return result
        records = json.loads(raw, object_pairs_hook=unique)
        if not isinstance(records, list) or len(records) > 500:
            raise ValueError("Manifest must be a bounded list")
        approvals = {}
        assets = set()
        for entry in records:
            approval = ApprovedRemix.model_validate(entry)
            if approval.video_id in approvals or approval.asset_id in assets:
                raise ValueError("Duplicate reviewed video or asset")
            approvals[approval.video_id] = approval
            assets.add(approval.asset_id)
        return approvals
    except FileNotFoundError:
        raise ReviewBlocked("No independently approved source manifest; manual rights and quality review required") from None
    except ReviewBlocked:
        raise
    except (OSError, TypeError, ValueError):
        raise ReviewBlocked("Approved-source manifest is malformed or unverifiable; review required") from None


def _file_digest(path: Path, settings) -> str:
    try:
        if not path.is_file() or not 0 < path.stat().st_size <= settings.max_upload_mb * 1024 * 1024:
            raise ReviewBlocked("Approved media is missing or outside size limit")
        with path.open("rb") as stream:
            return stream_sha256(stream)
    except OSError:
        raise ReviewBlocked("Approved media cannot be read") from None


def require_review_eligible(review: ApprovedRemix, source, asset, settings, *, lead=None,
                            now=None) -> dict:
    now = now or datetime.now(timezone.utc)
    age = now - review.reviewed_at.astimezone(timezone.utc)
    if not timedelta(0) <= age <= timedelta(days=30):
        raise ReviewBlocked("Independent rights and quality review is stale or future-dated")
    if (asset is None or source is None or asset.id != review.asset_id
            or source.id != review.source_id or asset.source_id != source.id
            or not asset.rights_verified or not source_is_publishable(source)
            or youtube_video_id(source.source_url) != review.video_id
            or source.permission_reference != review.source_permission_reference):
        raise ReviewBlocked("Registered source identity or verified permission no longer matches the review")
    try:
        path = Path(asset.file_path).resolve(strict=True)
    except OSError:
        raise ReviewBlocked("Approved asset file is missing") from None
    if Path(settings.media_dir).resolve() not in path.parents:
        raise ReviewBlocked("Approved asset must be inside the media library")
    if _file_digest(path, settings) != review.source_sha256:
        raise ReviewBlocked("Approved source bytes changed; review the exact new file")
    try:
        meta = probe_media(path)
    except Exception:
        raise ReviewBlocked("Approved source cannot be probed") from None
    duration = meta["duration_seconds"]
    if (not meta["display_is_portrait"] or not 15 <= duration < 60
            or review.trim_end_seconds > duration + 0.05
            or (meta["audio_stream_count"] == 0) != (review.source_audio == "no_audio")):
        raise ReviewBlocked("Actual video shape, duration, trim or source audio does not match review")
    if lead is not None and (
        lead.get("youtube_video_id") != review.video_id
        or abs(lead["duration_seconds"] - duration) > 1.5
        or str(lead["channel"]).casefold() != str(source.creator).casefold()
    ):
        raise ReviewBlocked("Official discovery metadata conflicts with approved exact recording")
    track = select_cleared_remix_track(review.bgm_mood, settings)
    if not track or (track["file"], track["sha256"], track["evidence_url"]) != (
        review.music_file, review.music_sha256, review.music_evidence_url
    ):
        raise ReviewBlocked("Approved exact, cleared background track is unavailable; no substitute")
    if _file_digest(track["path"], settings) != review.music_sha256:
        raise ReviewBlocked("Approved background track bytes changed")
    return track


def require_current_workflow_review(options, source, asset, settings):
    record = options.get("remix_vetted_review")
    if not isinstance(record, dict):
        raise ReviewBlocked("Queued job has no valid independent review")
    review = load_reviews(settings).get(options.get("remix_source_video_id"))
    if review is None or review.queue_metadata() != record:
        raise ReviewBlocked("Queued independent review was removed or changed")
    # Do not allow queued options to silently diverge from the reviewed trim/captions.
    if (options.get("trim_start_seconds") != review.trim_start_seconds
        or options.get("trim_end_seconds") != review.trim_end_seconds
        or options.get("subtitle_segments") != [c.model_dump(mode="json") for c in review.subtitle_segments]
        or options.get("bgm_mood") != review.bgm_mood
        or options.get("remix_source_sha256") != review.source_sha256
        or options.get("remix_preview_only") is not True):
        raise ReviewBlocked("Queued edit no longer matches approved workflow review")
    require_review_eligible(review, source, asset, settings)


@contextmanager
def _workflow_lock(settings, name=".approved-remix-workflow.lock"):
    # One cycle on the shared local data volume at a time. Fail closed if locking
    # is unsupported; direct manual queue intake and existing worker stay separate.
    try:
        import fcntl
        path = Path(settings.data_dir) / name
        fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    except (OSError, ImportError, AttributeError):
        raise ReviewBlocked("Workflow lock unavailable; no automatic queueing") from None
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise ReviewBlocked("Another approved-source workflow cycle is running") from None
        yield
    finally:
        os.close(fd)


def _prior_job(db: Session, video_id: str):
    # The canonical ID is validated before this query. An exact parsed field,
    # not substring matching, identifies prior review jobs.
    rows = db.scalars(select(RenderJob).where(
        RenderJob.options_json.contains(video_id)).limit(501)).all()
    if len(rows) > 500:
        raise ReviewBlocked("History lookup exceeds safe inspection bound; review manually")
    for row in rows:
        try:
            options = json.loads(row.options_json)
        except (TypeError, ValueError):
            continue
        if isinstance(options, dict) and options.get("remix_source_video_id") == video_id:
            return row
    return None


def run_workflow_cycle(db: Session, settings, *, service=None, now=None) -> dict:
    """One official discovery pass, at most one new render, never a publish job."""
    now = now or datetime.now(timezone.utc)
    try:
        with _workflow_lock(settings):
            reviews = load_reviews(settings)
            if not reviews:
                raise ReviewBlocked("No independently approved source records")
            if service is None:
                try:
                    from app.services.youtube import youtube_service
                    service = youtube_service()
                except Exception:
                    raise ReviewBlocked("Official YouTube API unavailable") from None
            leads = discover_reuse_leads(service, max_candidates=40,
                                         min_views=max(100_000, settings.viral_min_source_views), now=now)
            if not leads:
                raise ReviewBlocked("No current eligible official leads or API unavailable")
            decisions = []
            for lead in leads:
                video_id = lead["youtube_video_id"]
                review = reviews.get(video_id)
                try:
                    if review is None:
                        raise ReviewBlocked("No independent source/audio rights and quality approval")
                    if _prior_job(db, video_id):
                        raise ReviewBlocked("Previously queued; automatic duplicate prohibited")
                    asset = db.get(Asset, review.asset_id)
                    source = db.get(Source, review.source_id)
                    require_review_eligible(review, source, asset, settings, lead=lead, now=now)
                    payload = ExistingShortRemixRequest(
                        video_id=video_id, asset_id=review.asset_id,
                        trim_start_seconds=review.trim_start_seconds,
                        trim_end_seconds=review.trim_end_seconds,
                        subtitle_segments=review.subtitle_segments, bgm_mood=review.bgm_mood)
                    queued = enqueue_existing_short_remix(payload, db, settings, vetted_review=review.queue_metadata())
                except ReviewBlocked as exc:
                    decisions.append({"video_id": video_id, "reason": str(exc)})
                    continue
                except HTTPException as exc:
                    db.rollback()
                    decisions.append({"video_id": video_id, "reason": str(exc.detail)})
                    continue
                return {**queued, "status": "queued_for_review", "video_id": video_id,
                        "queued": True, "decisions": decisions}
            return {"status": "blocked", "queued": False, "reason": "No lead matched a valid reviewed source",
                    "decisions": decisions}
    except ReviewBlocked as exc:
        return {"status": "blocked", "queued": False, "reason": str(exc)}


_scheduled_thread = None
_schedule_guard = threading.Lock()
log = logging.getLogger(__name__)


def maybe_schedule_vetted_workflow(settings, session_factory, *, now=None, thread_factory=threading.Thread) -> bool:
    """Start a bounded opt-in cycle without blocking the existing queue worker.

    Persist the last attempted cycle on the shared data volume so restarts and
    concurrent workers cannot run the expensive search repeatedly.
    """
    global _scheduled_thread
    if not getattr(settings, "vetted_remix_workflow_enabled", False):
        return False
    now = now or datetime.now(timezone.utc)
    with _schedule_guard:
        if _scheduled_thread is not None and _scheduled_thread.is_alive():
            return False
        try:
            with _workflow_lock(settings, ".approved-remix-workflow-schedule.lock"):
                if not load_reviews(settings):
                    return False
                marker = Path(settings.data_dir) / ".approved-remix-workflow-last.json"
                if marker.is_symlink():
                    return False
                if marker.exists():
                    if marker.stat().st_size > 512:
                        return False
                    previous = datetime.fromisoformat(json.loads(marker.read_text())["last_started_at"])
                    interval = max(21600, settings.vetted_remix_workflow_interval_seconds)
                    if previous.tzinfo is None or (now - previous).total_seconds() < interval:
                        return False
                with tempfile.NamedTemporaryFile(dir=marker.parent, mode="w", delete=False) as tmp:
                    temp_path = Path(tmp.name)
                    json.dump({"last_started_at": now.isoformat()}, tmp)
                try:
                    os.replace(temp_path, marker)
                finally:
                    temp_path.unlink(missing_ok=True)
        except (ReviewBlocked, OSError, KeyError, TypeError, ValueError):
            return False

        def cycle():
            try:
                with session_factory() as db:
                    result = run_workflow_cycle(db, settings)
                log.info("Vetted remix workflow status=%s reason=%s", result["status"], result.get("reason", ""))
            except Exception:
                log.exception("Vetted remix workflow failed; no substitute or publication attempted")

        _scheduled_thread = thread_factory(target=cycle, name="vetted-remix-workflow", daemon=True)
        _scheduled_thread.start()
        return True


if __name__ == "__main__":
    from app.config import get_settings
    from app.database import SessionLocal
    with SessionLocal() as session:
        print(json.dumps(run_workflow_cycle(session, get_settings()), ensure_ascii=False))
