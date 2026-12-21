"""Fetch public performance counters and synthesize audience intelligence feedback."""
from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import PublishJob, VideoMetric, VideoMetricRefresh, utcnow
from app.services.peers import configured_peers, post_peer_json

log = logging.getLogger("vyralx.youtube_analytics")

# The scheduled sync runs every five hours. Allow one hour of delay.
MAX_METRIC_AGE = timedelta(hours=6)

VIDEOS_URL = "https://www.googleapis.com/youtube/v3/videos"


def youtube_counts(stats):
    """Missing or hidden counters are unknown. Only explicit zeroes count as zero."""
    if not isinstance(stats, dict):
        return None
    values = []
    for key in ("viewCount", "likeCount", "commentCount"):
        raw = str(stats.get(key))
        if not (raw.isascii() and raw.isdecimal() and len(raw) <= 20):
            return None
        values.append(int(raw))
    return tuple(values)


def fetch_video_metrics(video_ids: list[str], *, include_visibility=False) -> list[dict]:
    """Fetch public statistics from YouTube Data API v3."""
    settings = get_settings()
    if not settings.youtube_data_api_key:
        raise RuntimeError("Set YOUTUBE_DATA_API_KEY before refreshing YouTube metrics")
    ids = list(dict.fromkeys(value.strip() for value in video_ids if value and value.strip()))
    if not ids:
        return []
    results: list[dict] = []
    try:
        with httpx.Client(timeout=20) as client:
            for offset in range(0, len(ids), 50):
                response = client.get(
                    VIDEOS_URL,
                    params={
                        "key": settings.youtube_data_api_key,
                        "part": "statistics,snippet,status",
                        "id": ",".join(ids[offset:offset + 50]),
                    },
                )
                response.raise_for_status()
                items = response.json().get("items", [])
                for item in items:
                    stats = item.get("statistics", {})
                    counts = youtube_counts(stats)
                    if counts is None:
                        privacy = (item.get("status") or {}).get("privacyStatus")
                        if include_visibility and privacy in ("private", "unlisted"):
                            results.append({"youtube_video_id": item.get("id"), "privacy": privacy})
                        continue
                    views, likes, comments = counts
                    results.append({
                        "youtube_video_id": item.get("id", ""),
                        "privacy": (item.get("status") or {}).get("privacyStatus", "unknown"),
                        "title": item.get("snippet", {}).get("title", ""),
                        "view_count": views,
                        "like_count": likes,
                        "comment_count": comments,
                        "engagement_rate": calculate_engagement_rate(views, likes, comments),
                        "performance_tier": classify_performance_tier(views, likes, comments),
                    })
    except httpx.HTTPStatusError as exc:
        raise RuntimeError(f"YouTube Data API returned HTTP {exc.response.status_code}") from None
    except httpx.RequestError as exc:
        raise RuntimeError(f"YouTube metrics request failed ({type(exc).__name__})") from None
    except ValueError:
        raise RuntimeError("YouTube Data API returned invalid JSON") from None
    return results


def calculate_engagement_rate(view_count: int, like_count: int, comment_count: int) -> float:
    """Calculate engagement rate percentage (likes + comments) / views with zero-safety."""
    views = max(0, int(view_count))
    if views == 0:
        return 0.0
    interactions = max(0, int(like_count)) + max(0, int(comment_count))
    rate = (interactions / views) * 100.0
    return round(min(100.0, rate), 2)


def classify_performance_tier(view_count: int, like_count: int, comment_count: int) -> str:
    """Categorize video into performance cohorts based on views and engagement."""
    views = max(0, int(view_count))
    engagement = calculate_engagement_rate(views, like_count, comment_count)

    if views >= 10000 or (views >= 2000 and engagement >= 10.0):
        return "breakout"
    if views >= 2000 or engagement >= 6.0:
        return "strong"
    if views >= 500 or engagement >= 3.0:
        return "healthy"
    return "underperforming"


def extract_top_performing_topics(metrics_records: list[dict[str, Any]], threshold_engagement: float = 4.0) -> list[str]:
    """Identify titles/topics that achieved high audience engagement."""
    high_performers = [
        str(r.get("title", "")).strip()
        for r in metrics_records
        if float(r.get("engagement_rate", 0)) >= threshold_engagement and r.get("title")
    ]
    return sorted(dict.fromkeys(high_performers))


def _coverage(refresh: VideoMetricRefresh | None, public: int) -> dict[str, Any]:
    requested = refresh.requested if refresh else 0
    return {
        "requested": requested,
        "fresh_public": public,
        "unavailable_or_nonpublic": requested - public,
        "fetched_at": refresh.fetched_at if refresh else None,
    }


def current_public_metrics(db: Session) -> tuple[list[VideoMetric], dict[str, Any]]:
    """Never fall back to an older successful batch when the latest is empty."""
    refresh = db.scalar(select(VideoMetricRefresh).order_by(VideoMetricRefresh.id.desc()).limit(1))
    stale = refresh is not None and utcnow() - refresh.fetched_at > MAX_METRIC_AGE
    metrics = []
    if refresh is not None and not stale:
        metrics = db.scalars(
            select(VideoMetric)
            .where(VideoMetric.public_refresh_id == refresh.id)
            .order_by(VideoMetric.view_count.desc(), VideoMetric.id.desc())
        ).all()
    return metrics, {**_coverage(refresh, len(metrics)), "stale": stale}


def sync_video_metrics_batch(db: Session, video_ids: list[str]) -> dict[str, Any]:
    """Commit coverage and one cumulative observation per verified public ID together."""
    ids = list(dict.fromkeys(v.strip() for v in video_ids if v and v.strip()))
    requested = set(ids)
    public = {}
    for item in fetch_video_metrics(ids):
        vid = item.get("youtube_video_id")
        if vid not in requested or item.get("privacy") != "public":
            continue
        counts = (item.get(k) for k in ("view_count", "like_count", "comment_count"))
        if all(type(v) is int and v >= 0 for v in counts):
            public[vid] = item

    refresh = VideoMetricRefresh(requested=len(ids), fetched_at=utcnow())
    db.add(refresh)
    db.flush()
    # Batch both lookups. The most recent job and snapshot win for legacy duplicates.
    job_ids = {}
    existing = {}
    if public:
        job_ids = dict(db.execute(
            select(PublishJob.youtube_video_id, PublishJob.id)
            .where(PublishJob.status == "uploaded", PublishJob.youtube_video_id.in_(list(public)))
            .order_by(PublishJob.id)
        ).all())
        existing = {
            row.youtube_video_id: row
            for row in db.scalars(
                select(VideoMetric).where(VideoMetric.youtube_video_id.in_(list(public)))
                .order_by(VideoMetric.fetched_at, VideoMetric.id)
            )
        }

    metrics = []
    for vid, item in public.items():
        job_id = job_ids.get(vid, 0)  # Channel playlist uploads may have no publish job.
        row = existing.get(vid)
        if row is None:
            row = VideoMetric(youtube_video_id=vid)
            db.add(row)
        row.publish_job_id = job_id
        row.view_count = item["view_count"]
        row.like_count = item["like_count"]
        row.comment_count = item["comment_count"]
        row.fetched_at = refresh.fetched_at
        row.public_refresh_id = refresh.id
        metrics.append({**item, "publish_job_id": job_id})

    coverage = _coverage(refresh, len(metrics))
    db.commit()
    return {
        "status": "synced",
        "synced_count": len(metrics),
        "metrics": metrics,
        "coverage": coverage,
    }


def record_feedback_to_memora(
    project_id: int,
    youtube_video_id: str,
    title: str,
    stats: dict[str, Any],
) -> dict[str, Any]:
    """Dispatch video performance learning memory to Memora for continuous agent improvement."""
    if "memora" not in configured_peers():
        return {"status": "skipped", "reason": "memora_peer_not_configured"}

    try:
        views = int(stats.get("view_count", 0))
        likes = int(stats.get("like_count", 0))
        comments = int(stats.get("comment_count", 0))
        rate = calculate_engagement_rate(views, likes, comments)
        tier = classify_performance_tier(views, likes, comments)

        memory_payload = {
            "source_agent": "vyralx",
            "category": "audience_performance",
            "title": f"Video Performance: {title[:80]}",
            "content": (
                f"Video ID: {youtube_video_id}\n"
                f"Project ID: {project_id}\n"
                f"Title: {title}\n"
                f"Performance Tier: {tier}\n"
                f"Views: {views:,} | Likes: {likes:,} | Comments: {comments:,}\n"
                f"Engagement Rate: {rate}%\n"
            ),
            "metadata": {
                "project_id": project_id,
                "youtube_video_id": youtube_video_id,
                "tier": tier,
                "engagement_rate": rate,
                "views": views,
            },
        }
        res = post_peer_json("memora", "/v1/memories", memory_payload, timeout_seconds=5.0)
        log.info("Performance feedback memory stored in Memora for project_id=%s tier=%s", project_id, tier)
        return {"status": "recorded", "memory_id": res.get("id"), "tier": tier}
    except Exception as exc:
        log.warning("Failed to record feedback memory to Memora: %s", exc)
        return {"status": "failed", "error": str(exc)}
