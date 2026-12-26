"""Read-only YouTube channel readiness watcher.

Channel readiness is evidence from the authenticated channels.list read, not a
video upload. This legacy entrypoint never publishes or retries queued jobs.
All actual upload attempts must use the normal durable owner-review workflow.
"""
from __future__ import annotations

import json
import logging
import re
import time

try:
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
except ImportError:  # fail closed cleanly without Google dependencies
    Credentials = None
    build = None

try:
    from app.config import get_settings
except ImportError:  # fail closed cleanly without app dependencies
    get_settings = None

log = logging.getLogger("vyralx.watcher")
_CHANNEL_ID = re.compile(r"UC[A-Za-z0-9_-]{22}\Z")


def check_channel_ready() -> bool:
    """Observe whether the authenticated account has a channel, without writes.

    Missing/denied credentials, quota errors, malformed responses and empty
    channel lists are unavailable/false, not evidence of channel readiness.
    No upload, metadata mutation or new permission request is a fallback.
    """
    if Credentials is None or build is None or get_settings is None:
        log.warning("Channel readiness unavailable (missing dependency)")
        return False
    try:
        settings = get_settings()
        token_file = settings.data_dir / "credentials" / "token.json"
        if not token_file.is_file() or token_file.stat().st_size > 65_536:
            return False
        with token_file.open(encoding="utf-8") as f:
            tdata = json.load(f)
        if not isinstance(tdata, dict) or not (tdata.get("token") or tdata.get("refresh_token")):
            return False

        creds = Credentials(
            token=tdata.get("token"),
            refresh_token=tdata.get("refresh_token"),
            token_uri=tdata.get("token_uri", "https://oauth2.googleapis.com/token"),
            client_id=tdata.get("client_id"),
            client_secret=tdata.get("client_secret"),
            scopes=tdata.get("scopes"),
        )
        yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
        response = yt.channels().list(part="id", mine=True, maxResults=1).execute()
        if not isinstance(response, dict) or not isinstance(response.get("items"), list):
            return False
        return any(
            isinstance(item, dict) and isinstance(item.get("id"), str)
            and _CHANNEL_ID.fullmatch(item["id"]) is not None
            for item in response["items"]
        )
    except Exception as exc:
        # Do not emit raw OAuth/provider errors; they may contain private data.
        log.warning("Channel readiness unavailable (%s)", type(exc).__name__)
        return False


def flush_pending_uploads() -> dict:
    """Retired automatic retry path: leave durable jobs completely unchanged.

    A failed/queued job or ready channel is not exact owner approval of media,
    metadata or privacy. The normal owner-review path must decide whether a
    job is eligible. Do not load DB rows, mutate state or call an upload API.
    """
    log.info("Automatic retry held; use normal owner-reviewed publish workflow")
    return {
        "status": "held",
        "reason": "normal_owner_review_required",
        "upload_attempts": 0,
        "metadata_write_attempts": 0,
        "queue_changed": False,
    }


def watch_and_publish_loop(poll_interval: int = 15, *, max_checks: int = 20) -> bool:
    """Compatibility entrypoint: bounded readiness observations only.

    The historical name is retained for callers, but ready does not authorize
    publish, replay, or changes to any existing queued/failed job.
    """
    if type(poll_interval) is not int or type(max_checks) is not int:
        raise ValueError("poll_interval and max_checks must be integers")
    if not 15 <= poll_interval <= 300 or not 1 <= max_checks <= 60:
        raise ValueError("poll interval or check budget outside supported bounds")
    for index in range(max_checks):
        if check_channel_ready():
            log.info("Channel exists; queued jobs unchanged, owner review required")
            return True
        if index + 1 < max_checks:
            time.sleep(poll_interval)
    log.info("Channel readiness not established within bounded checks")
    return False


if __name__ == "__main__":
    raise SystemExit(0 if watch_and_publish_loop() else 1)
