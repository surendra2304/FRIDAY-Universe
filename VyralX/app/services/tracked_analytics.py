"""Stored tracked-video analytics; never call a media or channel provider."""
import re
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import PublishJob, VideoMetric
from app.services.youtube_analytics import calculate_engagement_rate, classify_performance_tier

# Bound the number of latest rows materialised. If the bound is exceeded,
# fail closed rather than present a truncated scope as a complete total.
MAX_LATEST_ROWS = 1000
VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}")
MAX_STORED_COUNTER = 2**63 - 1


def _meta(now: datetime, *, status: str, reason: str | None = None) -> dict:
    return {
        "data_status": status,
        "reason": reason,
        "source": "stored_video_metrics",
        "scope": "latest_snapshot_per_distinct_tracked_video_id",
        "channel_totals_verified": False,
        "channel_totals": None,
        "checked_at": now.isoformat(),
        "observation_start": None,
        "observation_end": None,
        "latest_row_limit": MAX_LATEST_ROWS,
        "total_videos_tracked": 0 if status == "no_data" else None,
        "total_views": None,
        "total_likes": None,
        "total_comments": None,
        "aggregate_engagement_rate": None,
        "cohorts": None,
        "top_performers": [],
        "bottom_performers": [],
    }


def stored_summary(db: Session) -> dict:
    """Return all latest stored video counters, or explicit unavailability.

    Historical snapshots are not impressions: summing multiple readings
    of a lifetime counter double-counts the same video. Rank by the actual
    observation timestamp, not lifetime views or insertion ID. Retain ties
    so conflicting counters at a single observation cannot be silently
    selected. This is not a live channel-wide count.
    """
    now = datetime.now(timezone.utc)
    ranks = select(
        VideoMetric.id.label("metric_id"),
        func.dense_rank().over(
            partition_by=VideoMetric.youtube_video_id,
            order_by=VideoMetric.fetched_at.desc().nulls_last(),
        ).label("observation_rank"),
    ).subquery()
    rows = db.scalars(
        select(VideoMetric)
        .join(ranks, ranks.c.metric_id == VideoMetric.id)
        .where(ranks.c.observation_rank == 1)
        .order_by(VideoMetric.id.desc())
        .limit(MAX_LATEST_ROWS + 1)
    ).all()
    if len(rows) > MAX_LATEST_ROWS:
        return _meta(now, status="unavailable", reason="latest_row_limit_exceeded")
    if not rows:
        return _meta(now, status="no_data", reason="no_stored_video_snapshots")

    latest = {}
    ambiguous_title_links = set()
    for row in rows:
        video = row.youtube_video_id
        stamp = row.fetched_at
        counters = (row.view_count, row.like_count, row.comment_count)
        if (
            not isinstance(video, str) or not VIDEO_ID.fullmatch(video)
            or not isinstance(stamp, datetime) or stamp.tzinfo is None
            or stamp.utcoffset() is None or stamp > now
            or any(type(value) is not int or not 0 <= value <= MAX_STORED_COUNTER for value in counters)
        ):
            return _meta(now, status="unavailable", reason="invalid_stored_snapshot")
        old = latest.get(video)
        if old is not None:
            if (
                old.fetched_at != stamp
                or (old.view_count, old.like_count, old.comment_count) != counters
            ):
                return _meta(now, status="unavailable", reason="conflicting_latest_snapshots")
            if old.publish_job_id != row.publish_job_id:
                ambiguous_title_links.add(video)
            continue
        latest[video] = row

    # Sort by latest counter only. A historical peak is never selected.
    metrics = sorted(latest.values(), key=lambda m: (-m.view_count, m.youtube_video_id))
    views = sum(m.view_count for m in metrics)
    likes = sum(m.like_count for m in metrics)
    comments = sum(m.comment_count for m in metrics)
    cohorts = {"breakout": 0, "strong": 0, "healthy": 0, "underperforming": 0}
    for m in metrics:
        tier = classify_performance_tier(m.view_count, m.like_count, m.comment_count)
        cohorts[tier] = cohorts.get(tier, 0) + 1

    # A title is only a historical display label from the exact upload job
    # linked by this snapshot, not a later job that happens to share a video
    # ID. Project only these three fields over the bounded set of job IDs:
    # never hydrate private descriptions, paths, tags, or unrelated jobs.
    linked_ids = {
        m.publish_job_id for m in metrics
        if type(m.publish_job_id) is int and m.publish_job_id > 0
        and m.youtube_video_id not in ambiguous_title_links
    }
    titles = {}
    if linked_ids:
        titles = {
            (job_id, video): title
            for job_id, video, title in db.execute(
                select(PublishJob.id, PublishJob.youtube_video_id, PublishJob.title)
                .where(PublishJob.id.in_(linked_ids), PublishJob.status == "uploaded")
            ).all()
            if isinstance(title, str) and 0 < len(title.strip()) <= 100
            and len(title) <= 100 and not any(ord(ch) < 32 or ord(ch) == 127 for ch in title)
        }

    def performer(m: VideoMetric) -> dict:
        title = ""
        if (
            type(m.publish_job_id) is int and m.publish_job_id > 0
            and m.youtube_video_id not in ambiguous_title_links
        ):
            title = titles.get((m.publish_job_id, m.youtube_video_id), "")
        return {
            "youtube_video_id": m.youtube_video_id,
            "publish_job_id": m.publish_job_id,
            "title": title,
            "title_basis": "stored_linked_uploaded_job" if title else "unavailable",
            "view_count": m.view_count,
            "like_count": m.like_count,
            "comment_count": m.comment_count,
            "fetched_at": m.fetched_at.astimezone(timezone.utc).isoformat(),
            "engagement_rate": calculate_engagement_rate(m.view_count, m.like_count, m.comment_count),
            "performance_tier": classify_performance_tier(m.view_count, m.like_count, m.comment_count),
        }

    return {
        **_meta(now, status="ok"),
        "observation_start": min(m.fetched_at for m in metrics).astimezone(timezone.utc).isoformat(),
        "observation_end": max(m.fetched_at for m in metrics).astimezone(timezone.utc).isoformat(),
        "total_videos_tracked": len(metrics),
        "total_views": views,
        "total_likes": likes,
        "total_comments": comments,
        "aggregate_engagement_rate": calculate_engagement_rate(views, likes, comments),
        "cohorts": cohorts,
        "top_performers": [performer(m) for m in metrics[:5]],
        "bottom_performers": [performer(m) for m in reversed(metrics[5:][-5:])],
    }
