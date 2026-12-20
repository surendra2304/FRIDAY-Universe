"""Compare two approved uploads using attributed Studio data, never public views."""
from datetime import datetime, timezone
import hashlib
import hmac
import json
import math
from pathlib import Path
from tempfile import NamedTemporaryFile

from sqlalchemy import select

from app.config import get_settings
from app.models import PublishJob, RenderJob
from app.services.youtube import _file_sha256, cover_digest, owner_signature


def _verified_upload(db, job):
    settings = get_settings()
    render = db.get(RenderJob, job.render_job_id)
    if (not job.owner_signature or job.attempts < 1 or not render
            or render.asset_id != job.asset_id or render.status != "completed"):
        return False
    try:
        path = Path(render.output_path).resolve()
        if settings.render_dir.resolve() not in path.parents or not path.is_file():
            return False
        expected = owner_signature(
            settings, job.id, job.attempts, _file_sha256(path), job.title,
            job.description, json.loads(job.tags_json or "[]"), job.privacy_status,
            job.category_id or settings.youtube_category_id, job.scheduled_at, cover_digest(settings, job),
        )
        return hmac.compare_digest(job.owner_signature, expected)
    except (OSError, ValueError, TypeError, RuntimeError):
        return False


def _utc(value):
    if not isinstance(value, str):
        raise ValueError("Timestamp required")
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.utcoffset() is None:
        raise ValueError("Include a timezone")
    return stamp.astimezone(timezone.utc)


def _observation(row):
    published = _utc(row.get("published_at"))
    end = _utc(row.get("window_end"))
    if end <= published or end > datetime.now(timezone.utc):
        raise ValueError("Invalid cumulative window")
    impressions, clicks = row.get("impressions"), row.get("clicks")
    for value in (impressions, clicks):
        if value is not None and (type(value) is not int or value < 0):
            raise ValueError("Counts must be nonnegative integers or null")
    if impressions is not None and clicks is not None and clicks > impressions:
        raise ValueError("Clicks exceed impressions")
    seconds = row.get("average_watch_seconds")
    if seconds is not None and (
        type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds < 0
    ):
        raise ValueError("Invalid average watch duration")
    ctr = clicks / impressions if impressions and clicks is not None else None
    return {
        "published_at": published.isoformat(), "window_end": end.isoformat(),
        "age_seconds": (end - published).total_seconds(),
        "impressions": impressions, "clicks": clicks, "ctr": ctr,
        "average_watch_seconds": seconds,
        "impressions_available": bool(impressions),
    }


def compare_uploads(db, rows):
    """One cumulative interval per video, with duplicate rows allowed on replay."""
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError("Expected an array of observations")
    observations = {}
    for row in rows:
        video = row.get("youtube_video_id")
        if not isinstance(video, str) or not video.strip():
            raise ValueError("Missing YouTube ID")
        observation = _observation(row)
        if observations.setdefault(video, observation) != observation:
            raise ValueError("Conflicting observations for one video")
    if len(observations) != 2:
        raise ValueError("Supply exactly two distinct videos")
    a, b = sorted(observations)
    left, right = observations[a], observations[b]
    if left["age_seconds"] != right["age_seconds"]:
        raise ValueError("Compare videos at the same age")
    jobs = db.scalars(select(PublishJob).where(
        PublishJob.status == "uploaded", PublishJob.approved_at.is_not(None),
        PublishJob.youtube_video_id.in_([a, b]),
    )).all()
    if len(jobs) != 2 or {job.youtube_video_id for job in jobs} != {a, b}:
        raise ValueError("Require one approved upload per video")
    for job in jobs:
        if not _verified_upload(db, job):
            raise ValueError("Owner signature cannot be verified against the retained upload")
        observations[job.youtube_video_id]["publish_job_id"] = job.id
    report = {"observations": observations, "proposal": None, "status": "insufficient_data"}
    if any(r["ctr"] is None or r["average_watch_seconds"] is None for r in (left, right)):
        return report
    if left["ctr"] == right["ctr"]:
        return dict(report, status="equal_ctr")
    high, low = (a, b) if left["ctr"] > right["ctr"] else (b, a)
    if observations[high]["average_watch_seconds"] < observations[low]["average_watch_seconds"]:
        return dict(report, status="watch_duration_tradeoff")
    return dict(report, status="hypothesis_only", proposal=(
        f"Test a thumbnail using the composition of {high} against the current style of {low} "
        "on the same video. Keep its title fixed and compare CTR and average watch duration."
    ))


def save_review(db, source: Path, output: Path):
    """Replace one local report atomically. Never append rows to the channel metrics."""
    if source.resolve() == output.resolve():
        raise ValueError("Use a separate report path")
    raw = source.read_bytes()
    report = compare_uploads(db, json.loads(raw))
    report["source_sha256"] = hashlib.sha256(raw).hexdigest()
    body = json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n"
    handle = NamedTemporaryFile(mode="w", dir=output.parent, delete=False)
    temp = Path(handle.name)
    try:
        with handle:
            handle.write(body)
        temp.replace(output)
    finally:
        temp.unlink(missing_ok=True)
    return report
