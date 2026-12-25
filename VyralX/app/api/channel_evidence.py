"""Read-only channel statistics and historical upload ledger; never refresh OAuth."""
from __future__ import annotations

import re
from threading import BoundedSemaphore
from datetime import datetime, timezone

import httpx
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import case, distinct, func, select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db
from app.models import PublishJob, VideoMetric
from app.security import require_api_key

router = APIRouter(prefix="/api/analytics", dependencies=[Depends(require_api_key)])
API_ROOT = "https://www.googleapis.com/youtube/v3/"
MAX_TRACKED_IDS = 50
_CHANNEL_GATE = BoundedSemaphore(1)
CHANNEL_ID = re.compile(r"UC[A-Za-z0-9_-]{22}")
VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _empty(reason: str, basis: str | None = None) -> dict:
    return {
        "status": "unavailable", "reason": reason, "source": "youtube_data_api_v3",
        "channel_basis": basis, "owner_identity_verified": False, "checked_at": None,
        "public_video_count": None, "channel_view_count": None, "subscriber_count": None,
        "subscriber_count_hidden": None,
    }


class _Unavailable(Exception):
    pass


def _items(client: httpx.Client, endpoint: str, params: dict) -> list:
    # Credentials stay in the server-side header, never in URL or result.
    response = client.get(API_ROOT + endpoint, params=params)
    if response.status_code == 404:
        raise _Unavailable("provider_not_found")
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict) or not isinstance(payload.get("items"), list):
        raise _Unavailable("invalid_provider_response")
    return payload["items"]


def _counter(stats: dict, name: str) -> int:
    value = stats.get(name)
    if not isinstance(value, str) or not value.isascii() or not value.isdigit() or len(value) > 20:
        raise _Unavailable("invalid_provider_response")
    return int(value)


def _channel_from_tracked(client: httpx.Client, ids: list[str]) -> str:
    if not ids:
        raise _Unavailable("no_tracked_source_channel")
    if len(ids) > MAX_TRACKED_IDS:
        raise _Unavailable("tracked_scope_exceeds_limit")
    if any(not isinstance(vid, str) or not VIDEO_ID.fullmatch(vid) for vid in ids):
        raise _Unavailable("invalid_tracked_ids")
    items = _items(client, "videos", {
        "part": "snippet", "id": ",".join(ids), "fields": "items(id,snippet/channelId)",
    })
    if any(not isinstance(i, dict) or not isinstance(i.get("snippet"), dict)
           or not isinstance(i.get("id"), str) for i in items):
        raise _Unavailable("invalid_provider_response")
    returned_ids = [i["id"] for i in items]
    if len(returned_ids) != len(ids) or set(returned_ids) != set(ids):
        raise _Unavailable("tracked_channel_evidence_incomplete")
    channels = [i["snippet"].get("channelId") for i in items]
    if any(not isinstance(cid, str) or not CHANNEL_ID.fullmatch(cid) for cid in channels):
        raise _Unavailable("invalid_provider_response")
    if len(set(channels)) != 1:
        raise _Unavailable("mixed_tracked_channels")
    return channels[0]


def _read_channel(db: Session) -> dict:
    settings = get_settings()
    if not settings.youtube_data_api_key:
        return _empty("data_api_key_unconfigured")
    configured = settings.youtube_channel_id
    if not isinstance(configured, str):
        return _empty("invalid_configured_channel", "configured_channel")
    basis = "configured_channel" if configured else "tracked_video_channel"
    if configured and not CHANNEL_ID.fullmatch(configured):
        return _empty("invalid_configured_channel", basis)
    try:
        with httpx.Client(timeout=httpx.Timeout(4.0, connect=2.0), follow_redirects=False,
                          headers={"X-Goog-Api-Key": settings.youtube_data_api_key}) as client:
            channel = configured
            if not channel:
                ids = list(db.scalars(select(VideoMetric.youtube_video_id).distinct()
                                      .limit(MAX_TRACKED_IDS + 1)))
                channel = _channel_from_tracked(client, ids)
            items = _items(client, "channels", {
                "part": "statistics", "id": channel,
                "fields": "items(id,statistics(videoCount,viewCount,subscriberCount,hiddenSubscriberCount))",
            })
            if not items:
                raise _Unavailable("provider_not_found")
            if (len(items) != 1 or not isinstance(items[0], dict)
                    or items[0].get("id") != channel or not isinstance(items[0].get("statistics"), dict)):
                raise _Unavailable("invalid_provider_response")
            stats = items[0]["statistics"]
            hidden = stats.get("hiddenSubscriberCount")
            if not isinstance(hidden, bool):
                raise _Unavailable("invalid_provider_response")
            return {
                "status": "ok", "reason": None, "source": "youtube_data_api_v3",
                "channel_basis": basis, "owner_identity_verified": False, "checked_at": _now(),
                "public_video_count": _counter(stats, "videoCount"),
                "channel_view_count": _counter(stats, "viewCount"),
                "subscriber_count": None if hidden else _counter(stats, "subscriberCount"),
                "subscriber_count_hidden": hidden,
            }
    except _Unavailable as exc:
        return _empty(str(exc), basis)
    except httpx.TimeoutException:
        return _empty("provider_timeout", basis)
    except httpx.HTTPStatusError:
        return _empty("provider_http_error", basis)
    except httpx.RequestError:
        return _empty("provider_transport_error", basis)
    except (ValueError, TypeError):
        return _empty("invalid_provider_response", basis)
    except Exception:
        return _empty("channel_evidence_unavailable", basis)


@router.get("/channel-current")
def current_channel_stats(request: Request, db: Session = Depends(get_db)):
    """Current public Data API counters; not evidence of OAuth ownership or Shorts."""
    if request.query_params:
        raise HTTPException(400, "No query parameters accepted")
    if not _CHANNEL_GATE.acquire(blocking=False):
        return _empty("channel_read_busy")
    try:
        return _read_channel(db)
    finally:
        _CHANNEL_GATE.release()


@router.get("/publish-ledger")
def publish_ledger(request: Request, db: Session = Depends(get_db)):
    """Historical stored ledger aggregate, never a claim about current uploads."""
    if request.query_params:
        raise HTTPException(400, "No query parameters accepted")
    uploaded = (PublishJob.status == "uploaded")
    try:
        total, uploaded_count, unique_ids, public_count, latest = db.execute(
            select(
                func.count(PublishJob.id),
                func.count(case((uploaded, PublishJob.id))),
                func.count(distinct(case((uploaded & (PublishJob.youtube_video_id != ""), PublishJob.youtube_video_id)))),
                func.count(case((uploaded & (PublishJob.privacy_status == "public"), PublishJob.id))),
                func.max(case((uploaded, PublishJob.completed_at))),
            )
        ).one()
    except Exception:
        raise HTTPException(503, "Stored upload ledger unavailable") from None
    now = datetime.now(timezone.utc)
    if (any(type(n) is not int or n < 0 for n in (total, uploaded_count, unique_ids, public_count))
            or not public_count <= uploaded_count <= total or unique_ids > uploaded_count
            or (latest is not None and (uploaded_count == 0 or not isinstance(latest, datetime)
                or latest.tzinfo is None or latest.utcoffset() is None or latest > now))):
        raise HTTPException(503, "Stored upload ledger unavailable")
    return {
        "source": "stored_publish_jobs", "checked_at": now.isoformat(),
        "total_jobs": total, "uploaded_jobs": uploaded_count,
        "distinct_uploaded_video_ids": unique_ids, "uploaded_public_jobs": public_count,
        "latest_upload_completed_at": latest.astimezone(timezone.utc).isoformat() if latest is not None else None,
        "current_channel_count_verified": False,
    }
