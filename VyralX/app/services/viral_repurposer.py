"""Find popular, short-length leads. Discovery never downloads or uploads media."""
from __future__ import annotations

from pathlib import Path
import re
from urllib.parse import parse_qs, urlsplit

from app.services.media_digest import stream_sha256
from app.services.discovery import discover_youtube_videos


POPULAR_QUERIES = ("viral shorts", "satisfying shorts", "technology shorts", "science shorts")
_VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}\Z")
_DURATION = re.compile(r"PT(?:(\d+)M)?(?:(\d+(?:\.\d+)?)S)?\Z")


def youtube_video_id(source_url: str) -> str | None:
    try:
        url = urlsplit(source_url)
    except ValueError:
        return None
    if url.scheme != "https" or not url.netloc:
        return None
    if url.netloc in {"youtube.com", "www.youtube.com", "m.youtube.com"}:
        if url.path == "/watch":
            values = parse_qs(url.query).get("v", [])
            value = values[0] if len(values) == 1 else ""
        elif url.path.startswith("/shorts/"):
            value = url.path.removeprefix("/shorts/").rstrip("/")
        else:
            return None
    elif url.netloc == "youtu.be":
        value = url.path.strip("/")
    else:
        return None
    return value if _VIDEO_ID.fullmatch(value) else None


def search_top_viral_shorts(max_results_per_query: int = 5, *, query: str | None = None) -> list[dict]:
    """Rank short-length public metadata by views, without claiming format or rights."""
    candidates = {}
    for term in (query,) if query else POPULAR_QUERIES:
        for result in discover_youtube_videos(term, max_results=max_results_per_query, order="viewCount"):
            identifier = str(result.get("video_id") or "")
            duration = _DURATION.fullmatch(str(result.get("duration") or ""))
            if not _VIDEO_ID.fullmatch(identifier) or duration is None:
                continue
            seconds = int(duration[1] or 0) * 60 + float(duration[2] or 0)
            if not 0 < seconds < 60:
                continue
            views = int(result.get("view_count") or 0)
            if views <= 0 or views <= candidates.get(identifier, {}).get("view_count", 0):
                continue
            candidates[identifier] = {
                "video_id": identifier, "url": f"https://www.youtube.com/shorts/{identifier}",
                "title": result.get("title", ""), "channel_title": result.get("channel_title", ""),
                "view_count": views, "duration_seconds": seconds,
                "rights_verified": False, "format_verified": False, "discovery_only": True,
            }
    return sorted(candidates.values(), key=lambda item: (-item["view_count"], item["video_id"]))


def remix_file_matches_review(path: str | Path, options: dict) -> bool:
    """Bind approval and upload to the bytes measured by the render worker."""
    if not options.get("remix_source_video_id"):
        return True
    expected = options.get("remix_render_sha256")
    if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
        return False
    try:
        with Path(path).open("rb") as stream:
            return stream_sha256(stream) == expected
    except OSError:
        return False


def is_public_destination(privacy_status: str, scheduled_at: object = None) -> bool:
    """YouTube publishAt is submitted as private but destination is public."""
    return str(privacy_status or "").lower() == "public" or bool(scheduled_at)


def require_public_excerpt_music(options: dict) -> None:
    """Fail before approval when a public excerpt lacks the required library track."""
    mode = str(options.get("edit_mode") or "").lower()
    if not (options.get("source_video_id") or options.get("remix_source_video_id")
            or mode in {"framed", "commentary", "subtitle_only"}):
        return
    series = str(options.get("series") or "").strip().upper()
    category = str(options.get("bgm_category") or "").strip().upper()
    if options.get("bgm_real_track") is not True or not series or category != series:
        raise ValueError("Public source excerpts require a category-matched library music track; "
                         "a synthesized preview bed is not eligible")
