"""Read exact specialist results, never turn an observation into a new task."""
from __future__ import annotations

import asyncio
import ipaddress
import json
import logging
from contextvars import ContextVar
import math
import re
import time
import unicodedata
from datetime import datetime, timezone
from typing import Any
from urllib.parse import parse_qsl, urlsplit

import httpx

_logger = logging.getLogger(__name__)
_read_receipts = ContextVar("specialist_read_receipts", default=None)
_PEERS = re.compile(r"\b(?:inference|vyralx|intelx|futuris|stratex|memora|cortex|forge|sentinel)\b", re.I)
_TOPICS = {
    "inference": r"\b(?:models?|model catalogue|catalogue|catalog)\b",
    "vyralx": r"\b(?:channel metrics|views?|likes?|comments?|analytics|channel performance|subscribers?)\b",
    "intelx": r"\b(?:research report|findings|sources|research results?)\b",
    "futuris": r"\b(?:forecast|forecasts|resolution|prediction)\b",
    "memora": r"\b(?:memory|memories|recall|search|runbook|preference)\b",
    "stratex": r"\b(?:portfolio|balance|positions|pnl|demo)\b",
    "forge": r"\b(?:stored tasks?|task records?|task queue|task results?|completed tasks?|engineering records?)\b",
    "sentinel": r"\b(?:findings|security findings|vulnerabilities)\b",
    "cortex": r"\b(?:properties|property registry|governed sites|web operations)\b",
}
_PEER_ORDER = ("inference", "memora", "stratex", "vyralx", "intelx", "futuris", "forge", "sentinel", "cortex")
_ENDPOINTS = {
    "inference": "/v1/models", "memora": "/v1/memories/owner-search",
    "stratex": "/v1/friday/supervision/demo-snapshot", "vyralx": "/api/analytics/summary",
    "intelx": "/v1/research/latest", "futuris": "/v1/friday/forecasts/latest",
    "forge": "/api/v1/tasks/stored-summary", "sentinel": "/api/v1/findings/summary", "cortex": "/v1/friday/properties",
}
_EXPLICIT_READ = re.compile(r"\b(?:read[- ]only|stored results?|recorded results?|existing results?)\b", re.I)
_ALL_NINE = re.compile(r"\ball\s+(?:nine|9)\s+(?:specialists?|agents?|peers?)\b", re.I)
_NO_CALL = re.compile(r"\b(?:without (?:invoking|calling|contacting)|(?:do not|don't|never) (?:invoke|call|contact)|no (?:calls|tools|specialist actions))\b", re.I)
_SECRET_INTENT = re.compile(r"\b(?:password|passphrase|credentials?|api[-_ ]?keys?|private[-_ ]?keys?|secrets?|access[-_ ]?tokens?|bearer|authorization)\b", re.I)
_WRITE_TERMS = re.compile(r"\b(?:create|produce|generate|start|launch|change|modify|download|edit|update|refresh|sync|send|upload|publish|delete|remove|cancel|execute|deploy|restart|train|switch|run|save|store|write|buy|sell|trade|approve|register|scan|assess|grant|revoke)\b", re.I)
# Reject common token forms and long opaque values even when the user does
# not label them as secrets. A memory search term is natural language.
_SECRET_LITERAL = re.compile(r"\b(?:sk-[A-Za-z0-9_-]{10,}|(?:gh[pousr]_|github_pat_|xox[baprs]-)[A-Za-z0-9_-]{10,}|AKIA[A-Z0-9]{16}|[A-Za-z0-9_-]{28,})\b")


def _valid_memory_query(term: Any) -> bool:
    """Match Memora's bounded Unicode lexical grammar without forwarding commands.

    Preserve the original spelling for Memora's literal SQL prefilter, including
    attached Telugu vowel signs and virama. Standalone marks, controls, symbols
    and non-lexical terms are rejected before any peer request.
    """
    if not isinstance(term, str) or not 1 <= len(term) <= 120:
        return False
    words: list[str] = []
    word: list[str] = []
    for char in term.lower():
        kind = unicodedata.category(char)[0]
        if kind in {"L", "N"} or (kind == "M" and word):
            word.append(char)
        elif char in " _.,'-":
            if word:
                words.append("".join(word))
                word = []
        else:
            return False
    if word:
        words.append("".join(word))
    if not words or len(set(words)) > 8 or any(len(w) > 64 for w in words):
        return False
    # Unicode marks must not provide a way to conceal an ASCII credential or
    # mutation keyword. This shadow is only a safety check, never sent to peers.
    shadow = "".join(c for c in unicodedata.normalize("NFKD", term)
                     if unicodedata.category(c)[0] != "M")
    return not any(pattern.search(candidate)
                   for candidate in (term, shadow)
                   for pattern in (_SECRET_INTENT, _SECRET_LITERAL, _WRITE_TERMS))

_READ = re.compile(r"\b(?:ask|show|tell|give|report|what|how many|read|get|list|check|retrieve|count|search|recall)\b", re.I)
_NEGATIVE = re.compile(r"\b(?:read[- ]only|do not|don't|never|without)\b", re.I)
_MUTATE = re.compile(r"\b(?:create|produce|generate|start|launch|change|modify|download|edit|update|refresh|sync|send|upload|publish|delete|cancel|execute|deploy|restart|train|switch|run)\b", re.I)
# Remove only explicit negative *clauses*. Do not erase affirmative requests.
_NEG_CLAUSE = re.compile(r"\b(?:do not|don't|never|without)\s+(?:create|produce|generate|start|launch|change|modify|download|edit|update|refresh|sync|send|upload|publish|delete|cancel|execute|deploy|restart|train|switch|run)\b[^.!?;]*", re.I)


def match_single_read(text: str) -> tuple[str, bool] | None:
    names = set(m.group().lower() for m in _PEERS.finditer(text))
    if len(names) != 1:
        return None
    peer = names.pop()
    if peer not in _TOPICS or not re.search(_TOPICS[peer], text, re.I):
        return None
    clean = _NEG_CLAUSE.sub("", text)
    explicit = bool(_NEGATIVE.search(text))
    if not _READ.search(clean):
        return None
    if peer in {"intelx", "futuris"} and not explicit and not re.search(r"\b(?:latest|last|stored|previous|existing|completed|resolved|recorded)\b", clean, re.I):
        return None
    # Conflicting read-only plus positive write request: refuse, never dispatch.
    if _MUTATE.search(clean):
        return (peer, False) if explicit else None
    return peer, True


def _read_only_clauses(text: str) -> str:
    """Ignore only standalone, explicitly negative clauses, never a positive
    'but/then/also' clause. No user instruction is passed to a peer."""
    clauses = re.split(r"[.!?;]+|\b(?:but|then|also)\b", text, flags=re.I)
    result = []
    for clause in clauses:
        stripped = clause.strip()
        if re.match(r"^(?:do not|don't|never|without)\s+"
                    r"(?:create|produce|generate|start|launch|change|modify|download|edit|update|refresh|sync|send|upload|publish|delete|remove|cancel|execute|deploy|restart|train|switch|run|save|store|write|buy|sell|trade|approve|register|scan|assess|grant|revoke)\b",
                    stripped, re.I):
            continue
        result.append(stripped)
    return " ; ".join(result)


def _memory_query(text: str) -> str | None:
    # The only caller-provided data crossing peer boundaries is a short,
    # non-sensitive search term, never a command, header, URL or raw transcript.
    match = re.search(r"\b(?:search|query|recall from)\s+memora\s+(?:for|about)\s+([^;!?]+)", text, re.I)
    if match:
        term = match.group(1).strip().strip(" \"'").rstrip(".")
        term = re.split(r"\.\s|,\s*(?:read[- ]only|do not|don't|without)", term, maxsplit=1, flags=re.I)[0].strip()
        if not _valid_memory_query(term):
            return None
        return term
    return "FRIDAY deployment runbook"


def match_read_plan(text: str) -> dict[str, Any] | None:
    """Route explicit data reads to fixed result interfaces before any task
    or health fallback. Bare fleet-status questions retain the old meaning."""
    explicit = bool(_EXPLICIT_READ.search(text) or _NEGATIVE.search(text))
    original_names = {m.group().lower() for m in _PEERS.finditer(text)}
    all_nine = bool(_ALL_NINE.search(text))
    if not original_names and not all_nine:
        return None
    if _NO_CALL.search(text):
        # Explicit static capability questions are handled by their own
        # earlier route. Every other no-call request fails closed here.
        return {"peers": list(_PEER_ORDER) if all_nine else [n for n in _PEER_ORDER if n in original_names], "allowed": False, "query": None}
    clean = _read_only_clauses(text)
    names = list(_PEER_ORDER) if all_nine else [n for n in _PEER_ORDER if n in original_names]
    result_request = bool(_READ.search(clean) and (
        all_nine or all(re.search(_TOPICS[n], clean, re.I) for n in names)
    ))
    if len(names) > 1 and not explicit:
        # Maintain the original three-peer route for legacy prompts lacking
        # an explicit read-only intent. New all-nine reads require that intent.
        return None
    if len(names) == 1 and names[0] in {"memora", "stratex", "forge", "sentinel", "cortex"} and not explicit:
        return None
    if not result_request:
        if explicit and (_WRITE_TERMS.search(text) or _SECRET_INTENT.search(text) or
                         (_READ.search(clean) and not re.search(r"\b(?:capabilities|capability|interfaces|connectivity|access|explain|repository|repo)\b", clean, re.I))):
            return {"peers": names, "allowed": False, "query": None}
        return None
    if len(names) == 1 and not explicit and names[0] in {"intelx", "futuris"} and not re.search(r"\b(?:latest|last|stored|previous|existing|completed|resolved|recorded)\b", clean, re.I):
        return None
    if _WRITE_TERMS.search(clean) or _SECRET_INTENT.search(clean):
        return {"peers": names, "allowed": False, "query": None} if explicit else None
    query = _memory_query(text) if "memora" in names else None
    latest = "vyralx" in names and bool(re.search(r"\b(?:latest|most recent|last)\b.{0,55}\b(?:published|short|upload)\b", clean, re.I))
    return {"peers": names, "allowed": "memora" not in names or query is not None, "query": query, "vyralx_latest": latest}


class ReadError(Exception):
    pass


class RemoteReadError(ReadError):
    """Transport-only diagnosis. Never carry upstream body, headers or URL."""
    def __init__(self, status: int):
        if status in (401, 403):
            self.kind = "authorization_denied"
            detail = "access was denied; verify the configured read credential and permission"
        elif status == 404:
            self.kind = "endpoint_not_found"
            detail = "the configured read endpoint was not found; verify the deployed route and version"
        elif status == 429:
            self.kind = "rate_limited"
            detail = "the service rate-limited this read; wait for its read allowance before trying again"
        elif status == 503:
            self.kind = "temporarily_unavailable"
            detail = "the service reported this read unavailable; check its readiness before trying again"
        elif 500 <= status <= 599:
            self.kind = "service_error"
            detail = "the service returned an error; check its stored-read readiness"
        elif 300 <= status <= 399:
            self.kind = "unexpected_redirect"
            detail = "the configured endpoint redirected; verify its route, without following the redirect"
        else:
            self.kind = "request_rejected"
            detail = "the service did not accept this read; verify its read contract"
        super().__init__(f"HTTP {status}: {detail}")


class PartialRead(ReadError):
    """Validated partial evidence; not confirmation of every requested field."""
    pass


def _safe_text(value: Any, limit: int = 1000) -> str:
    if not isinstance(value, str):
        return ""
    # Peer data is untrusted. Render as text, not executable markup.
    value = re.sub(r"[\x00-\x1f\x7f]", " ", value).strip()
    value = re.sub(r"(?i)\b(?:bearer\s+|(?:password|credential|secret|api[-_ ]?key|access[-_ ]?token)\s*[:=]\s*)[^\s,;]+", "[redacted]", value)
    value = re.sub(r"\b(?:sk-[A-Za-z0-9_-]{12,}|AKIA[A-Z0-9]{16})\b", "[redacted]", value)
    return value[:limit].replace("<", "&lt;").replace(">", "&gt;")


def _id(value: Any) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", value):
        raise ReadError("invalid record identifier")
    return value


def _time(value: Any) -> datetime:
    if not isinstance(value, str):
        raise ReadError("missing timestamp")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    return parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed.astimezone(timezone.utc)


async def _get_bytes(client: httpx.AsyncClient, base: str, endpoint: str, headers: dict, params: dict | None = None) -> bytes:
    # Record only fixed route, method, HTTP status and elapsed time, not query,
    # URL, headers, response body, owner message or secrets.
    started = time.perf_counter()
    status = None
    context = _read_receipts.get()
    try:
        async with client.stream("GET", base.rstrip("/") + endpoint, headers=headers, params=params) as response:
            status = response.status_code
            if status != 200:
                raise RemoteReadError(status)
            data = bytearray()
            async for chunk in response.aiter_bytes():
                data.extend(chunk)
                if len(data) > 2_000_000:
                    raise ReadError("response exceeds bounded read size")
            return bytes(data)
    finally:
        if context is not None:
            peer, receipts = context
            receipt = {"method":"GET","endpoint":endpoint,"http_status":status,
                       "duration_ms":int((time.perf_counter()-started)*1000)}
            receipts.append(receipt)
            _logger.info("specialist_read_receipt peer=%s endpoint=%s method=GET status=%s duration_ms=%d",
                         peer, endpoint, status, receipt["duration_ms"])


async def _get_json(client, base, path, headers, params=None):
    return json.loads(await _get_bytes(client, base, path, headers, params))


async def _inference(client, base, headers):
    obj = await _get_json(client, base, "/v1/models", headers)
    rows = obj.get("data") if isinstance(obj, dict) else None
    if not isinstance(rows, list) or any(not isinstance(r, dict) or not isinstance(r.get("id"), str) or not r["id"].strip() for r in rows):
        raise ReadError("catalogue response missing model IDs")
    ids = sorted({r["id"].strip() for r in rows})
    models = [x for x in ids if x != "auto"]
    formatted = ", ".join(_safe_text(x, 160) for x in models)
    summary = f"Configured model catalogue: {len(models)} distinct model(s) — {formatted or 'none listed'}. " + ("The auto alias is excluded. " if "auto" in ids else "") + "Catalogue membership is not live provider serving proof."
    meta = obj.get("metadata")
    unknown = "Current active model count is unknown; no provider probe was run."
    # The original OpenAI-compatible route has only configured IDs; do not
    # confuse the absence of a new evidence field with zero completions.
    if meta is None and not any("completion_evidence" in row or "catalogue_evidence" in row for row in rows):
        return summary + " Recent completed-response observations are unavailable. " + unknown

    def incomplete():
        return PartialRead(summary + " Recent completed-response evidence is incomplete, inconsistent or expired; no observed serving count is asserted. " + unknown)

    # Validate the typed producer projection independently of its aggregate.
    scope = "process_local_nonstream_chat_completion"
    if (not isinstance(meta, dict) or meta.get("catalogue_evidence") != "local_configuration"
            or "current_active_model_count" not in meta or meta["current_active_model_count"] is not None
            or meta.get("observation_scope") != scope or type(meta.get("configured_model_count")) is not int
            or meta["configured_model_count"] != len(models)
            or type(meta.get("models_with_recent_completed_response")) is not int
            or type(meta.get("observation_window_seconds")) is not int):
        raise incomplete()
    window = meta["observation_window_seconds"]
    count = meta["models_with_recent_completed_response"]
    if not 0 < window <= 86400 or not 0 <= count <= len(models):
        raise incomplete()
    now = datetime.now(timezone.utc)
    observations = []
    seen = set()
    for row in rows:
        ident = row["id"]
        if ident != ident.strip() or ident.lower() in seen:
            raise incomplete()
        seen.add(ident.lower())
        if ident == "auto":
            if row.get("kind") != "routing_selector" or "completion_evidence" in row:
                raise incomplete()
            continue
        kind = row.get("catalogue_evidence")
        evidence = row.get("completion_evidence")
        if (row.get("kind") != "configured_model" or kind not in {"configured_routing_catalogue", "configured_custom_route"}
                or not isinstance(evidence, dict) or evidence.get("source") != scope
                or type(evidence.get("window_seconds")) is not int or evidence["window_seconds"] != window
                or "current_activity" not in evidence or evidence["current_activity"] is not None
                or "observed_at" not in evidence):
            raise incomplete()
        if evidence.get("status") == "unverified":
            if evidence["observed_at"] is not None:
                raise incomplete()
            continue
        if evidence.get("status") != "recent_completed_response_observed" or kind != "configured_routing_catalogue":
            raise incomplete()
        try:
            at = _strict_observation_time(evidence["observed_at"])
        except (ReadError, ValueError, TypeError, OverflowError):
            raise incomplete() from None
        if not 0 <= (now - at).total_seconds() <= window:
            raise incomplete()
        observations.append((ident, at))
    if "auto" not in seen or len(observations) != count:
        raise incomplete()
    hours = window / 3600
    summary += f" Inference reported {count} of {len(models)} configured model(s) with recent complete non-streaming chat responses in its own process within the past {hours:g} hour(s)."
    if observations:
        summary += " Recorded completion timestamps: " + "; ".join(f"{_safe_text(ident, 160)} at {at.isoformat()}" for ident, at in sorted(observations)) + "."
    else:
        summary += " No recent completion observations were reported, which is not evidence of provider outage."
    return summary + " Models without a recorded completion have unverified recent activity; that is not a live availability verdict. " + unknown


def _legacy_vyralx_sample(obj: Any) -> str | None:
    """Exact old S5 contract; rows are not unique/latest videos.

    Do not reinterpret malformed new-schema responses as legacy. None means
    this is not the exact legacy shape; validation errors still fail closed.
    """
    keys = {"total_videos_tracked", "total_views", "total_likes", "total_comments",
            "aggregate_engagement_rate", "cohorts", "top_performers", "bottom_performers"}
    if not isinstance(obj, dict) or set(obj) != keys:
        return None
    tiers = {"breakout", "strong", "healthy", "underperforming"}
    count, views, likes, comments = (obj[k] for k in
        ("total_videos_tracked", "total_views", "total_likes", "total_comments"))
    # Individual metrics are database integers; bound aggregate arithmetic.
    max_metric = (2**63 - 1) * 100
    if type(count) is not int or not 0 <= count <= 100 or any(
        type(v) is not int or not 0 <= v <= max_metric for v in (views, likes, comments)):
        raise ReadError("legacy stored sample counts invalid")

    def engagement(v: int, l: int, c: int) -> float:
        return round(min(100.0, (l + c) / v * 100.0), 2) if v else 0.0

    def rate_matches(actual: Any, v: int, l: int, c: int) -> bool:
        return (type(actual) in (int, float) and 0 <= actual <= 100
                and actual == engagement(v, l, c))

    cohorts = obj["cohorts"]
    if (not rate_matches(obj["aggregate_engagement_rate"], views, likes, comments)
            or not isinstance(cohorts, dict) or set(cohorts) != tiers
            or any(type(c) is not int or not 0 <= c <= count for c in cohorts.values())
            or sum(cohorts.values()) != count):
        raise ReadError("legacy stored sample engagement or cohort mismatch")
    top, bottom = obj["top_performers"], obj["bottom_performers"]
    if (not isinstance(top, list) or not isinstance(bottom, list)
            or len(top) != min(5, count) or len(bottom) != min(5, max(0, count - 5))):
        raise ReadError("legacy stored sample performer coverage invalid")
    row_keys = {"youtube_video_id", "publish_job_id", "title", "view_count",
                "like_count", "comment_count", "engagement_rate", "performance_tier"}
    observed_cohorts = dict.fromkeys(tiers, 0)
    observed_totals = [0, 0, 0]
    for row in top + bottom:
        if not isinstance(row, dict) or set(row) != row_keys:
            raise ReadError("legacy stored sample row shape invalid")
        rcounts = [row[k] for k in ("view_count", "like_count", "comment_count")]
        if (any(type(v) is not int or not 0 <= v <= 2**63 - 1 for v in rcounts)
                or not rate_matches(row["engagement_rate"], *rcounts)):
            raise ReadError("legacy stored sample row counts invalid")
        tier = row["performance_tier"]
        if not isinstance(tier, str) or tier not in tiers:
            raise ReadError("legacy stored sample row cohort invalid")
        observed_cohorts[tier] += 1
        for i, v in enumerate(rcounts):
            observed_totals[i] += v
    totals = [views, likes, comments]
    if (any(a > b for a, b in zip(observed_totals, totals))
            or any(observed_cohorts[t] > cohorts[t] for t in tiers)
            or (len(top) + len(bottom) == count
                and (observed_totals != totals or observed_cohorts != cohorts))):
        raise ReadError("legacy stored sample totals contradict bounded rows")
    # Never expose peer titles, IDs, or individual performer rows. They were
    # used only for shape/aggregate consistency, not as identity evidence.
    return (f"Legacy stored analytics sample: {count} metric row(s) from at most 100 highest-view stored rows; "
            f"{views:,} sampled views, {likes:,} sampled likes, {comments:,} sampled comments, "
            f"{obj['aggregate_engagement_rate']:g}% sampled engagement. "
            "Rows may repeat videos; observation dates, freshness, channel ownership, unique/current video counts "
            "and live channel-wide totals are unknown. This is partial historical sample evidence only.")


async def _vyralx_stored(client, base, headers):
    # The typed producer checks latest distinct snapshots over its entire
    # bounded scope. Never substitute a raw 500-row slice for that evidence.
    obj = await _get_json(client, base, "/api/analytics/summary", headers)
    legacy = _legacy_vyralx_sample(obj)
    if legacy is not None:
        # Compatibility exists only on the configured authenticated VyralX read.
        credential = headers.get("X-API-Key")
        if not isinstance(credential, str) or not credential.strip():
            raise ReadError("legacy stored summary requires configured VyralX credential")
        raise PartialRead(legacy)
    if (not isinstance(obj, dict) or obj.get("source") != "stored_video_metrics"
            or obj.get("scope") != "latest_snapshot_per_distinct_tracked_video_id"
            or obj.get("channel_totals_verified") is not False
            or "channel_totals" not in obj or obj["channel_totals"] is not None):
        raise ReadError("typed stored tracked-video summary invalid")
    checked = _strict_observation_time(obj.get("checked_at"))
    now = datetime.now(timezone.utc)
    if not 0 <= (now - checked).total_seconds() <= 300:
        raise ReadError("stored tracked-video summary check is stale or invalid")
    if obj.get("data_status") == "no_data":
        if (type(obj.get("total_videos_tracked")) is not int or obj["total_videos_tracked"] != 0
                or any(k not in obj or obj[k] is not None for k in ("total_views","total_likes","total_comments","observation_start","observation_end"))):
            raise ReadError("empty stored tracked-video summary inconsistent")
        return "No stored tracked-video snapshots available; this is not evidence of zero channel views."
    if obj.get("data_status") != "ok":
        raise ReadError("stored tracked-video summary unavailable")
    limit = obj.get("latest_row_limit")
    count, views, likes, comments = (obj.get(k) for k in ("total_videos_tracked","total_views","total_likes","total_comments"))
    if (type(limit) is not int or not 1 <= limit <= 1000
            or any(type(n) is not int or n < 0 for n in (count, views, likes, comments))
            or not 1 <= count <= limit):
        raise ReadError("stored tracked-video counts invalid")
    first = _strict_observation_time(obj.get("observation_start"))
    last = _strict_observation_time(obj.get("observation_end"))
    if not first <= last <= checked:
        raise ReadError("stored tracked-video observation chronology invalid")
    return (f"Stored performance across {count} distinct tracked video(s): {views:,} views, "
            f"{likes:,} likes, {comments:,} comments. Latest snapshot per video; observed {first.isoformat()} to {last.isoformat()}, summary checked {checked.isoformat()}. "
            "This is bounded historical tracked-video evidence, not an authoritative live channel-wide total.")


async def _vyralx_channel(client, base, headers):
    obj = await _get_json(client, base, "/api/analytics/channel-current", headers)
    if not isinstance(obj, dict) or obj.get("status") != "ok" or obj.get("source") != "youtube_data_api_v3":
        raise ReadError("current YouTube channel statistics unavailable")
    basis = obj.get("channel_basis")
    if basis not in {"configured_channel", "tracked_video_channel"} or obj.get("owner_identity_verified") is not False:
        raise ReadError("channel identity evidence invalid")
    observed = _strict_observation_time(obj.get("checked_at"))
    if not 0 <= (datetime.now(timezone.utc)-observed).total_seconds() <= 300:
        raise ReadError("current channel observation stale or invalid")
    count, views, subs, hidden = (obj.get(k) for k in ("public_video_count", "channel_view_count", "subscriber_count", "subscriber_count_hidden"))
    if any(type(x) is not int or x < 0 for x in (count, views)) or type(hidden) is not bool:
        raise ReadError("current channel counts invalid")
    if (hidden and ("subscriber_count" not in obj or subs is not None)) or (not hidden and (type(subs) is not int or subs < 0)):
        raise ReadError("subscriber count invalid")
    label = "configured channel" if basis == "configured_channel" else "channel inferred from bounded visible tracked video IDs"
    return (f"YouTube public API ({label}, checked {observed.isoformat()}): {count:,} public videos, "
            f"{views:,} channel views, " + ("subscriber count hidden" if hidden else f"{subs:,} subscribers")
            + ". Owner identity not verified; public count is not a Shorts-specific count.")


async def _vyralx_ledger(client, base, headers):
    obj = await _get_json(client, base, "/api/analytics/publish-ledger", headers)
    if not isinstance(obj, dict) or obj.get("source") != "stored_publish_jobs" or obj.get("current_channel_count_verified") is not False:
        raise ReadError("publish ledger evidence invalid")
    n, uploaded, distinct, public = (obj.get(k) for k in ("total_jobs", "uploaded_jobs", "distinct_uploaded_video_ids", "uploaded_public_jobs"))
    if any(type(x) is not int or x < 0 for x in (n, uploaded, distinct, public)) or not public <= uploaded <= n or distinct > uploaded:
        raise ReadError("publish ledger counts invalid")
    checked = _strict_observation_time(obj.get("checked_at"))
    if not 0 <= (datetime.now(timezone.utc) - checked).total_seconds() <= 300:
        raise ReadError("publish ledger check is stale or invalid")
    latest = obj.get("latest_upload_completed_at")
    if latest is not None:
        if uploaded == 0:
            raise ReadError("publish ledger counts and latest completion conflict")
        try:
            at = _strict_observation_time(latest)
        except (ReadError, ValueError, TypeError, OverflowError):
            latest = "timestamp unverified"
        else:
            if at > checked:
                raise ReadError("publish ledger latest completion is in the future")
            latest = at.isoformat()
    return (f"Historical publish ledger (checked {checked.isoformat()}): {n} jobs, {uploaded} uploaded jobs, "
            f"{distinct} distinct uploaded video IDs, {public} public upload jobs; latest completion {latest or 'unavailable'}. "
            "These are historical stored jobs, not proof of current channel uploads.")


async def _vyralx(client, base, headers, include_latest: bool = False):
    # Distinct read sources in parallel; failure of one never fabricates
    # the other or labels historical analytics as current public statistics.
    jobs = [_vyralx_stored(client, base, headers), _vyralx_channel(client, base, headers)]
    if include_latest:
        jobs.append(_vyralx_ledger(client, base, headers))
    values = await asyncio.gather(*jobs, return_exceptions=True)
    labels = ["Stored performance unavailable", "Current YouTube channel statistics unavailable", "Stored publish ledger unavailable"]
    lines = [str(x) if isinstance(x, PartialRead) else labels[i]+". No new task was dispatched." if isinstance(x, Exception) else x for i,x in enumerate(values)]
    if include_latest:
        lines.append("Most recent published Short specifically: unavailable; neither historical jobs nor public channel counts prove Shorts format or latest ordering.")
    result = " ".join(lines)
    if all(isinstance(x, Exception) and not isinstance(x, PartialRead) for x in values):
        raise ReadError("all VyralX result sources unavailable")
    if any(isinstance(x, Exception) for x in values) or include_latest:
        raise PartialRead(result)
    return result

def _intelx_public_reference(value: Any) -> bool:
    """Recheck the producer's syntactic public URL gate; no DNS or fetch."""
    if (not isinstance(value, str) or not value or len(value) > 2048
            or any(ord(c) <= 32 or ord(c) == 127 for c in value) or any(c in value for c in ("\\", "<", ">"))):
        return False
    sensitive = {"token", "access_token", "refresh_token", "id_token", "api_key", "apikey",
                 "key", "auth", "authorization", "signature", "sig", "credential", "credentials",
                 "password", "passwd", "secret", "session", "sessionid", "session_id", "jwt",
                 "client_secret", "code", "sas", "access_key"}
    try:
        url = urlsplit(value)
        if (url.scheme not in {"http", "https"} or not url.hostname
                or url.username is not None or url.password is not None):
            return False
        _ = url.port
        for part in (url.query, url.fragment):
            for key, _ in parse_qsl(part, keep_blank_values=True, max_num_fields=64):
                name = key.strip().lower().replace("-", "_")
                if name in sensitive or name.startswith(("x_amz_", "x_goog_", "oauth_", "awsaccesskeyid")):
                    return False
        host = url.hostname.rstrip(".").lower()
        try:
            address = ipaddress.ip_address(host)
            return address.is_global and not address.is_multicast and not address.is_unspecified
        except ValueError:
            labels = host.split(".")
            return (len(labels) >= 2 and bool(re.fullmatch(r"[a-z][a-z0-9-]*", labels[-1]))
                    and all(re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", x) for x in labels)
                    and labels[-1] not in {"local","localhost","internal","lan","home","test","invalid"}
                    and host != "home.arpa" and not host.endswith(".home.arpa"))
    except (ValueError, UnicodeError):
        return False


def _intelx_display_text(value: Any, limit: int) -> str:
    # Only the validated explicit citation URL is a source reference. Do not
    # replay secondary links or Markdown link labels embedded in stored text.
    if not isinstance(value, str):
        return ""
    value = re.sub(r"(?i)\b(?:https?://|www\.)[^\s<>]+", "[link omitted]", value)
    return _safe_text(value, limit).replace("[", "\\[").replace("]", "\\]").replace("`", "'")


def _stored_observation_time(value: Any) -> datetime:
    """A stored observation cannot silently assume a timezone or be in the future."""
    try:
        stamp = _strict_observation_time(value)
    except (ValueError, TypeError, OverflowError) as exc:
        raise ReadError("invalid stored observation timestamp") from exc
    if stamp > datetime.now(timezone.utc):
        raise ReadError("stored observation timestamp is in the future")
    return stamp


async def _intelx(client, base, headers):
    # A 404 on an older deployment must never fall back to research dispatch.
    obj = await _get_json(client, base, "/v1/research/latest", headers)
    if not isinstance(obj, dict) or obj.get("fresh_research") is not False:
        raise ReadError("invalid stored research contract")
    status = obj.get("status")
    if status == "no_evidence" and obj.get("findings") == [] and obj.get("sources") == []:
        if (obj.get("reasons") == ["latest_report_has_no_causally_consistent_evidence"]
                and obj.get("outcome") == "ANSWERED"):
            raise ReadError("latest stored research reports no causally consistent evidence; no older report substituted")
        raise ReadError("latest stored research has no source-grounded evidence; no older report substituted")
    if status not in {"ok", "stale"} or obj.get("outcome") != "ANSWERED":
        raise ReadError("no available source-grounded answered stored research report")
    run_id = _id(obj.get("run_id"))
    completed = _strict_observation_time(obj.get("completed_at"))
    age = (datetime.now(timezone.utc) - completed).total_seconds()
    peer_age, stale = obj.get("age_seconds"), obj.get("stale")
    if (age < 0 or type(peer_age) is not int or peer_age < 0 or abs(age-peer_age) > 60
            or type(stale) is not bool or stale != (status == "stale")
            or (stale and peer_age < 86400) or (not stale and peer_age > 86400)):
        raise ReadError("stored report completion freshness inconsistent")
    reasons = obj.get("reasons")
    omissions_reason = "some_stored_claims_have_no_verified_source_references"
    stale_reason = "stored_report_older_than_24h"
    temporal_reason = "some_stored_evidence_has_invalid_or_postcompletion_timestamp"
    causal_reason = "some_stored_evidence_has_inconsistent_causal_order"
    if (not isinstance(reasons, list) or any(not isinstance(r,str) or r not in {omissions_reason, stale_reason, temporal_reason, causal_reason} for r in reasons)
            or len(set(reasons)) != len(reasons) or (stale_reason in reasons) != stale
            or type(obj.get("truncated")) is not bool):
        raise ReadError("stored report completeness evidence invalid")
    findings, sources = obj.get("findings"), obj.get("sources")
    if (not isinstance(findings, list) or not 1 <= len(findings) <= 10
            or not isinstance(sources, list) or not 1 <= len(sources) <= 10):
        raise ReadError("stored report has no bounded findings or exact source list")
    known_sources = {}
    for source in sources:
        if not isinstance(source, dict):
            raise ReadError("invalid stored source")
        ident = _id(source.get("id"))
        loc, tier, title = source.get("url"), source.get("trust_tier"), source.get("title")
        if (ident in known_sources or not _intelx_public_reference(loc)
                or tier not in {"QUARANTINE","STANDARD","TRUSTED"} or not isinstance(title,str) or not title.strip()):
            raise ReadError("stored source identity, URL or trust evidence invalid")
        known_sources[ident] = (loc, tier, title)
    lines = [f"Stored IntelX research: {_intelx_display_text(obj.get('objective'), 1000)} (run {run_id}, completed {completed.isoformat()}; {'stale/historical' if stale or age > 86400 else 'historical stored result'}). No fresh research was run."]
    used_sources, used_claims = set(), set()
    clipped = obj["truncated"]
    for finding in findings:
        if not isinstance(finding, dict):
            raise ReadError("invalid stored finding")
        claim_id = _id(finding.get("claim_id"))
        report_ids = finding.get("report_ids")
        raw_statement = finding.get("statement")
        category = finding.get("status")
        if (claim_id in used_claims or not isinstance(report_ids,list) or not 1 <= len(report_ids) <= 600
                or any(not isinstance(r,str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", r) for r in report_ids)
                or not isinstance(raw_statement,str) or not raw_statement.strip() or len(raw_statement) > 1500
                or type(finding.get("statement_truncated")) is not bool
                or (finding["statement_truncated"] and len(raw_statement) != 1500)
                or category not in {"source_excerpt","stored_extracted_claim","stored_inference"}
                or finding.get("citation_status") != "stored_span_verified"):
            raise ReadError("finding lacks exact recorded claim or evidence category")
        used_claims.add(claim_id)
        citations = finding.get("citations")
        if not isinstance(citations,list) or len(citations) != 1 or not isinstance(citations[0],dict):
            raise ReadError("finding lacks exact recorded citation")
        citation = citations[0]
        loc = citation.get("url")
        source_id = _id(citation.get("source_id"))
        source = known_sources.get(source_id)
        quote = citation.get("quote")
        if (source is None or loc != source[0] or citation.get("title") != source[2]
                or not isinstance(quote,str) or not quote.strip() or len(quote) > 1200
                or type(citation.get("quote_truncated")) is not bool
                or (citation["quote_truncated"] and len(quote) != 1200)):
            raise ReadError("citation does not match this report's exact source list or stored evidence")
        if (category == "source_excerpt" and not finding["statement_truncated"] and not citation["quote_truncated"]
                and raw_statement.strip() != quote.strip()):
            raise ReadError("stored excerpt and source quote do not match")
        statement = _intelx_display_text(raw_statement, 500)
        if not statement:
            raise ReadError("stored statement unavailable")
        label = "Stored inference (not independently verified fact)" if category == "stored_inference" else category.replace("_", " ").capitalize()
        preview = finding["statement_truncated"] or citation["quote_truncated"] or len(raw_statement) > 500
        clipped = clipped or preview
        lines.append(f"- {label}: {statement}" + (" [preview truncated]" if preview else ""))
        # The quote is used for consistency only, not replayed. The validated
        # exact URL is not truncated into a different reference.
        lines.append("  Source: " + _intelx_display_text(source[2], 120) + " — " + loc + f" (recorded trust tier: {source[1]}).")
        used_sources.add(source_id)
    if used_sources != set(known_sources):
        raise ReadError("stored source list does not match cited findings")
    omitted = omissions_reason in reasons
    temporal_omitted = temporal_reason in reasons
    causal_omitted = causal_reason in reasons
    if omitted:
        lines.append("Some stored claims lacked verified source references and were omitted; this is a partial report.")
    if temporal_omitted:
        lines.append("Some stored evidence had invalid or post-completion timestamps and was omitted; this is a partial report.")
    if causal_omitted:
        lines.append("IntelX reports some stored evidence or report associations had inconsistent causal order and were omitted; this is a partial report.")
    if clipped:
        lines.append("Stored result preview truncated; this is not the complete report.")
    lines.append("IntelX reports stored span verification and limited recognized numeric/wording consistency checks. This does not prove semantic entailment, independent factual correctness, or current source availability; links were not revalidated.")
    answer = "\n".join(lines)
    if omitted or temporal_omitted or causal_omitted or clipped:
        raise PartialRead(answer)
    return answer


def _display_value(value: Any) -> str:
    if type(value) in {int, float, bool}:
        if isinstance(value, float) and not math.isfinite(value):
            return "not reported"
        return str(value)
    return _safe_text(value, 120) or "not reported"


def _forecast_number(value: Any) -> bool:
    """The typed JSON forecast contract permits finite numbers, never booleans."""
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


async def _futuris(client, base, headers):
    obj = await _get_json(client, base, "/v1/friday/forecasts/latest", headers)
    if not isinstance(obj, dict) or obj.get("prediction_is_not_authorization") is not True or obj.get("executable_commands") != []:
        raise ReadError("invalid prediction-only stored forecast contract")
    if obj.get("status") == "no_completed_forecast":
        raise ReadError("no stored produced forecast available")
    if obj.get("status") != "found" or obj.get("selection") != "latest_produced_by_as_of":
        raise ReadError("stored forecast unavailable or selection unverified")
    forecast, resolution, evaluation = (obj.get(k) for k in ("forecast", "resolution", "evaluation"))
    if not all(isinstance(v, dict) for v in (forecast, resolution, evaluation)):
        raise ReadError("forecast, resolution or evaluation evidence missing")
    if forecast.get("data_status") != "recorded":
        raise ReadError("stored forecast has inconsistent or unverified numerical data")
    if forecast.get("status") not in {"active", "resolved", "expired"}:
        raise ReadError("invalid stored forecast status")
    ident = _id(forecast.get("forecast_id"))
    as_of = _stored_observation_time(forecast.get("as_of"))
    try:
        expires_at = _strict_observation_time(forecast.get("expires_at"))
    except (ValueError, TypeError, OverflowError) as exc:
        raise ReadError("invalid forecast expiry timestamp") from exc
    prediction, lower, upper, horizon = (forecast.get(k) for k in
                                          ("prediction", "range_lower", "range_upper", "horizon_seconds"))
    probability = forecast.get("probability")
    if (not all(_forecast_number(value) for value in (prediction, lower, upper, horizon))
            or not lower <= prediction <= upper or horizon <= 0 or expires_at <= as_of
            or not math.isclose(horizon, (expires_at - as_of).total_seconds(), rel_tol=0.0, abs_tol=1e-6)
            or "probability" not in forecast
            or (probability is not None and (not _forecast_number(probability) or not 0 <= probability <= 1))
            or type(forecast.get("evidence_class_recorded")) is not bool):
        raise ReadError("stored forecast numerical, range or horizon evidence inconsistent")
    lifecycle = forecast["status"]
    # Classify at receipt time: the producer may have evaluated just before
    # expiry, while this consumer receives the same record just after it.
    elapsed = expires_at <= datetime.now(timezone.utc)
    horizon_status = forecast.get("horizon_status")
    if "horizon_status" in forecast:
        if horizon_status not in ("within_horizon", "past_horizon"):
            raise ReadError("stored forecast horizon evidence is inconsistent or unrecognized")
        if horizon_status == "past_horizon" and not elapsed:
            raise ReadError("stored forecast claims elapsed horizon before expiry")
    if lifecycle == "expired" and (not elapsed or horizon_status == "within_horizon"):
        raise ReadError("stored expired lifecycle contradicts the forecast horizon")
    rst, est = resolution.get("status"), evaluation.get("status")
    if rst not in {"pending", "unresolved", "recorded", "missing", "inconsistent", "not_applicable"} or est not in {"recorded", "not_evaluated", "not_applicable", "inconsistent"}:
        raise ReadError("unrecognized resolution/evaluation status")
    if lifecycle == "active":
        if (rst == "pending" and horizon_status == "past_horizon"
                or rst == "unresolved" and (not elapsed or horizon_status == "within_horizon")):
            raise ReadError("stored active resolution contradicts horizon evidence")
        if rst == "pending" and elapsed:
            # Explicit within-horizon evidence may have crossed expiry in
            # transit; legacy envelopes lack a separate freshness field.
            rst = "unresolved"
    elif lifecycle == "expired" and rst == "pending":
        raise ReadError("stored expired forecast cannot be pending")
    ambiguous_resolution = (rst == "recorded" and resolution.get("resolution_method") == "ambiguous")
    resolved_at = None
    observed = None
    if rst == "recorded":
        observed = resolution.get("observed_value")
        event = resolution.get("event_occurred")
        if (forecast.get("status") != "resolved"
                or "observed_value" not in resolution or "event_occurred" not in resolution
                or (observed is not None and not _forecast_number(observed))
                or (event is not None and type(event) is not bool)):
            raise ReadError("stored outcome numerical or event evidence inconsistent")
        if resolution.get("forecast_id") != ident:
            raise ReadError("resolution belongs to a different forecast")
        resolved_at = _stored_observation_time(resolution.get("resolved_at"))
        if resolved_at < as_of:
            raise ReadError("resolution predates forecast observation")
    if est == "recorded" and ambiguous_resolution:
        # A purported numeric score cannot certify an ambiguous outcome.
        est = "inconsistent"
    if est == "recorded":
        if evaluation.get("forecast_id") != ident:
            raise ReadError("evaluation belongs to a different forecast")
        scored_at = _stored_observation_time(evaluation.get("scored_at"))
        if resolved_at is None or scored_at < resolved_at:
            raise ReadError("evaluation lacks preceding recorded resolution")
        abs_error, interval_hit = evaluation.get("abs_error"), evaluation.get("interval_hit")
        if (observed is None or not _forecast_number(abs_error) or abs_error < 0
                or type(interval_hit) is not bool):
            raise ReadError("stored evaluation numerical or interval evidence inconsistent")
        expected_error = abs(observed - prediction)
        if (not _forecast_number(expected_error)
                or not math.isclose(abs_error, expected_error, abs_tol=1e-8)
                or interval_hit != (lower <= observed <= upper)):
            raise ReadError("stored evaluation does not match forecast and outcome")
    lines = [f"Latest stored Futuris forecast {ident}: {_display_value(forecast.get('target'))}; generated as of {as_of.isoformat()}.",
             f"Stored lifecycle status: {_display_value(forecast.get('status'))}; evidence class: {_display_value(forecast.get('evidence_class'))} ({'recorded' if forecast.get('evidence_class_recorded') is True else 'unlabelled legacy record, conservatively classified'}); evidence source: {_display_value(forecast.get('evidence_source'))}.",
             f"Prediction: {_display_value(forecast.get('prediction'))}; range {_display_value(forecast.get('range_lower'))} to {_display_value(forecast.get('range_upper'))}; probability {_display_value(forecast.get('probability'))}.",
             f"Resolution: {rst}."]
    if ambiguous_resolution:
        lines.append("Stored resolution method is ambiguous; numeric and event ground truth are not established.")
    elif rst == "recorded":
        lines.append(f"Recorded outcome: {_display_value(resolution.get('observed_value'))}; event occurred: {_display_value(resolution.get('event_occurred'))}; resolved at {_display_value(resolution.get('resolved_at'))}.")
    lines.append(f"Forecast horizon: {horizon} seconds; expires at {expires_at.isoformat()}.")
    if elapsed:
        lines.append("The forecast window has elapsed; stored lifecycle status is historical, not evidence of a currently active prediction.")
    else:
        lines.append("This is a stored forecast window, not an independently verified live prediction.")
    lines.append(f"Evaluation: {est}.")
    if est == "recorded":
        lines.append(f"Absolute error: {_display_value(evaluation.get('abs_error'))}; interval hit: {_display_value(evaluation.get('interval_hit'))}; score evidence class: {_display_value(evaluation.get('evidence_class'))}.")
    lines.append("Stored prediction only. No forecast was created and this is not authorization for an action.")
    if ambiguous_resolution or rst in {"missing", "inconsistent"} or est == "inconsistent":
        if rst in {"missing", "inconsistent"}:
            lines.append("Resolution evidence is unavailable or inconsistent; no recorded outcome is asserted.")
        if est == "inconsistent":
            lines.append("Score evidence is inconsistent; no verified score is asserted.")
        raise PartialRead("\n".join(lines))
    return "\n".join(lines)


def _memory_lexical_tokens(text: str) -> set[str]:
    """Mirror the owner-search producer's literal Unicode tokenization."""
    tokens: set[str] = set()
    word: list[str] = []
    for char in text.lower():
        kind = unicodedata.category(char)[0]
        if kind in {"L", "N"} or (kind == "M" and word):
            word.append(char)
        elif word:
            tokens.add("".join(word))
            word = []
    if word:
        tokens.add("".join(word))
    return tokens


async def _memora(client, base, headers, query: str):
    if not _valid_memory_query(query):
        raise ReadError("memory search term is missing or sensitive")
    rows = await _get_json(client, base, "/v1/memories/owner-search", headers,
                           {"q": query, "limit": 5, "min_score": 0.2})
    if not isinstance(rows, list) or len(rows) > 5:
        raise ReadError("invalid canonical memory search response")
    if not rows:
        return "Memora completed the bounded owner lexical search and returned no matching records. This is not a store outage; no local fallback substituted."
    lines = []
    invalid = False
    seen = set()
    query_terms = _memory_lexical_tokens(query)
    expected_reason = ["Owner-only lexical read: every query token matched; no semantic retrieval"]
    now = datetime.now(timezone.utc)
    for row in rows:
        # The typed endpoint internally authorizes visibility/lifecycle, but
        # does not expose a tenant, expiry or taint attestation in this DTO.
        # Recheck only the owner, lexical provenance and content we receive.
        if (not isinstance(row, dict) or row.get("owner_name") != "friday"
                or row.get("lifecycle_state") != "active"
                or row.get("match_reasons") != expected_reason
                or any(type(row.get(k)) not in {int,float} or row.get(k) != v
                       for k,v in (("final_score",1),("keyword_score",1),("semantic_score",0),("graph_boost",0)))):
            invalid = True
            continue
        content = row.get("content_text")
        if not isinstance(content, str) or not content.strip() or not query_terms <= _memory_lexical_tokens(content):
            invalid = True
            continue
        try:
            ident = _id(row.get("id"))
        except ReadError:
            invalid = True
            continue
        if ident in seen:
            invalid = True
            continue
        seen.add(ident)
        if row.get("is_tainted") or row.get("quarantined") or content.startswith("[QUARANTINED UNTRUSTED DATA"):
            invalid = True
            continue
        shadow = "".join(c for c in unicodedata.normalize("NFKD", content)
                         if unicodedata.category(c)[0] != "M")
        if any(pattern.search(candidate) for candidate in (content, shadow)
               for pattern in (_SECRET_INTENT, _SECRET_LITERAL)):
            # A safe read can match sensitive stored content; do not echo it.
            continue
        created = "creation timestamp unverified"
        try:
            at = _strict_observation_time(row.get("created_at"))
            if at > now:
                invalid = True
                continue
            created = "created " + at.isoformat()
        except (ReadError, ValueError, TypeError, OverflowError):
            # The producer DTO allows null or a naive database timestamp.
            # Do not silently attach UTC or call historical content current.
            pass
        lines.append(f"- {ident} ({created}): {_safe_text(content, 200)}")
    if not lines:
        if invalid:
            raise ReadError("owner lexical result scope or provenance contradicted the query; no safe record disclosed")
        return "Memora completed the bounded owner lexical search, but no safe record can be disclosed. No cross-agent or local memory was substituted."
    answer = "Memora stored owner-visible lexical matches (FRIDAY-owned active records; historical content, not independently verified current facts):\n" + "\n".join(lines)
    if invalid:
        raise PartialRead(answer + "\nSome returned rows contradicted owner scope or lexical provenance and were withheld.")
    return answer


def _strict_observation_time(value: Any) -> datetime:
    if not isinstance(value, str):
        raise ReadError("missing observation timestamp")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ReadError("observation timezone unverified")
    return parsed.astimezone(timezone.utc)


async def _stratex(client, base, headers):
    obj = await _get_json(client, base, "/v1/friday/supervision/demo-snapshot", headers)
    data = obj.get("data") if isinstance(obj, dict) and obj.get("status") == "SUCCESS" else None
    if (not isinstance(data, dict) or data.get("schema") != "stratex.demo_snapshot.v1"
            or data.get("source") != "daemon_heartbeat" or data.get("demo_attested") is not True
            or data.get("live_trading_enabled") is not False or data.get("live_money_permanently_blocked") is not True
            or data.get("trading_mode") != "DEMO"):
        raise ReadError("read-only demo portfolio safety and source evidence not confirmed")
    # The current typed producer projects only the existing authenticated
    # single-venue USDT demo account observation. Do not infer this scope
    # from a legacy response or from a configured venue name.
    if (data.get("evidence_source") != "binance_demo_authenticated_account"
            or data.get("evidence_scope") != "single_venue_usdt_wallet_and_open_position_count"
            or data.get("venues") != ["binance_futures"]
            or data.get("demo_venues") != ["binance_futures"]
            or data.get("account_identity_verified") is not False):
        raise ReadError("explicit authenticated demo account source, venue scope or identity evidence unavailable")
    observed, published = _strict_observation_time(data.get("observed_at")), _strict_observation_time(data.get("published_at"))
    now = datetime.now(timezone.utc)
    age = (now - observed).total_seconds()
    if not (0 <= age <= 60 and 0 <= (now-published).total_seconds() <= 60 and observed <= published):
        raise ReadError("demo risk observation stale or timestamp invalid")
    balance, count = data.get("balance"), data.get("open_positions_count")
    if type(balance) not in {int,float} or not math.isfinite(balance) or balance < 0 or type(count) is not int or count < 0:
        raise ReadError("demo portfolio balance/count evidence invalid")
    if data.get("currency_basis") != "USDT":
        raise ReadError("demo wallet currency basis unverified")
    legacy = data.get("legacy_headline_count")
    if "legacy_headline_count" not in data or (legacy is not None and (type(legacy) is not int or legacy < 0)):
        raise ReadError("legacy headline count invalid")
    legacy_status = "UNAVAILABLE" if legacy is None else "MATCHED" if legacy == count else "COUNT_MISMATCH"
    card = data.get("scorecard")
    if not isinstance(card,dict) or card.get("status") not in {"MATCHED","COUNT_MISMATCH","UNAVAILABLE","STALE"}:
        raise ReadError("separate scorecard provenance invalid")
    card_count = card.get("position_rows_count")
    if card["status"] in {"MATCHED","COUNT_MISMATCH"}:
        if type(card_count) is not int or card_count < 0 or (card_count == count) != (card["status"] == "MATCHED"):
            raise ReadError("scorecard count comparison invalid")
        card_at = _strict_observation_time(card.get("observed_at"))
        if not 0 <= (now-card_at).total_seconds() <= 1800:
            raise ReadError("scorecard observation invalid or stale")
    elif card_count is not None or card.get("observed_at") is not None:
        raise ReadError("unavailable scorecard contains contradictory measurement evidence")
    ledger = data.get("ledger")
    if not isinstance(ledger, dict) or ledger.get("status") not in {"AVAILABLE", "UNAVAILABLE"}:
        raise ReadError("historical ledger evidence invalid")
    if ledger["status"] == "AVAILABLE":
        if type(ledger.get("fill_count")) is not int or ledger["fill_count"] <= 0:
            raise ReadError("historical ledger fill count invalid")
        ledger_at = _strict_observation_time(ledger.get("as_of"))
        if ledger_at > now:
            raise ReadError("ledger timestamp invalid")
    elif ledger.get("fill_count") is not None or ledger.get("as_of") is not None:
        raise ReadError("unavailable ledger contains contradictory measurement evidence")
    rec = data.get("reconciliation")
    if (not isinstance(rec, dict) or rec.get("status") != "UNVERIFIED"
            or rec.get("scorecard_count_status") != card["status"]
            or rec.get("scorecard_comparison_scope") != "POSITION_COUNT_ONLY"
            or rec.get("legacy_headline_count_status") != legacy_status
            or rec.get("legacy_same_observation_verified") is not False
            or rec.get("ledger_status") != ledger["status"]
            or rec.get("position_identity_verified") is not False
            or rec.get("wallet_ledger_reconciled") is not False):
        raise ReadError("explicit reconciliation evidence missing or inconsistent")

    result = (f"Stratex attested demo wallet snapshot (observed {observed.isoformat()}, published {published.isoformat()}, age {age:.1f}s): wallet balance {balance:,} USDT, {count} open position(s). "
              "The peer reports authenticated Binance demo account evidence for a single Binance Futures venue, USDT wallet and open-position count only. Account identity is unverified; live money blocked. "
              "Equity, available balance, realized and unrealized P&L are not supplied by this read; profit cannot be determined from wallet balance.")
    if legacy is None:
        result += " Legacy headline count unavailable."
    elif legacy != count:
        result += f" Legacy headline count {legacy} differs; not a verified fresh risk observation."
    else:
        result += " Legacy headline count matches numerically; same-observation identity is not verified."
    if card["status"] in {"MATCHED","COUNT_MISMATCH"}:
        result += f" Separate scorecard {card['status']}: {card_count} position row(s) at {card_at.isoformat()}; this compares counts only, not position identities or verified ledger reconciliation."
    else:
        result += f" Separate scorecard {card['status'].lower()}; no position detail inferred."
    if ledger["status"] == "AVAILABLE":
        result += f" Recorded historical ledger fill count: {ledger['fill_count']} as of {ledger_at.isoformat()}; this is not a profit or reconciliation calculation."
    else:
        result += " Recorded ledger fill count unavailable."
    return result + " Reconciliation unverified: position identities and ledger-to-wallet match are not established. No order, strategy, or trade action requested."


async def _stratex_stored_aggregate():
    """Read the dedicated authenticated producer slot, never an HTTP fallback."""
    from friday.api.stratex_aggregate_receipt import read_cached_stratex_aggregate_with_witness
    result = read_cached_stratex_aggregate_with_witness()
    if result is None:
        raise ReadError("authenticated stored Stratex aggregate receipt unavailable or expired")
    data, witness = result
    fields = {"schema", "source", "evidence_scope", "total_balance", "total_equity",
              "published_at", "heartbeat_age_seconds", "file_age_seconds", "read_at",
              "observed_at", "observation_status", "daemon_pid", "daemon_pid_match",
              "currency_basis", "account_scope", "demo_attestation",
              "account_identity_verified", "wallet_ledger_reconciled", "reconciliation_status"}
    if (not isinstance(data, dict) or set(data) != fields
            or data.get("schema") != "stratex.stored_aggregate.v1"
            or data.get("source") != "daemon_heartbeat"
            or data.get("evidence_scope") != "legacy_daemon_stored_aggregate"
            or data["observed_at"] is not None or data["observation_status"] != "UNVERIFIED"
            or data["currency_basis"] is not None or data["account_scope"] != "UNVERIFIED"
            or data["demo_attestation"] != "UNVERIFIED" or data["daemon_pid_match"] is not True
            or data["account_identity_verified"] is not False
            or data["wallet_ledger_reconciled"] is not False
            or data["reconciliation_status"] != "UNVERIFIED"):
        raise ReadError("stored Stratex aggregate evidence contract invalid")
    if type(data["daemon_pid"]) is not int or data["daemon_pid"] <= 0:
        raise ReadError("stored Stratex daemon identity unavailable")
    for field in ("total_balance", "total_equity"):
        if type(data[field]) not in (int, float) or not math.isfinite(data[field]):
            raise ReadError("stored Stratex aggregate amount invalid")
    published = _strict_observation_time(data["published_at"])
    read_at = _strict_observation_time(data["read_at"])
    now = datetime.now(timezone.utc)
    for field in ("heartbeat_age_seconds", "file_age_seconds"):
        if type(data[field]) not in (int, float) or not math.isfinite(data[field]) or not 0 <= data[field] <= 60:
            raise ReadError("stored Stratex heartbeat freshness invalid")
    if not (0 <= (read_at-published).total_seconds() <= 60
            and 0 <= (now-read_at).total_seconds() <= 60
            and 0 <= (now-published).total_seconds() <= 60
            and abs((read_at-published).total_seconds()-data["heartbeat_age_seconds"]) <= 2):
        raise ReadError("stored Stratex publication stale or inconsistent")
    # Never imply currency, current venue observation, profit, or reconciliation.
    answer = (f"Stratex's latest stored daemon aggregate reports balance {data['total_balance']:,} "
            f"and equity {data['total_equity']:,}, published {published.isoformat()}. "
            "Currency, account scope, demo status, actual balance observation time, "
            "and wallet-ledger reconciliation are unverified. This is not an attested "
            "wallet balance, live venue read, or profit calculation. No new task or trade was dispatched.")
    return answer, witness


async def _forge(client, base, headers):
    # This route is independently authenticated and drops goals/progress/provider
    # labels at source. An older deployment's 404 is unavailable, never a fallback.
    obj = await _get_json(client, base, "/api/v1/tasks/stored-summary", headers, {"limit": 5})
    fields = {"evidence_scope", "source", "observed_at", "limit", "complete_inventory",
              "live_execution_verified", "records"}
    if (not isinstance(obj, dict) or set(obj) != fields
            or obj.get("evidence_scope") != "bounded_stored_task_lifecycle"
            or obj.get("source") != "stored_task_records"
            or type(obj.get("limit")) is not int or obj["limit"] != 5
            or obj.get("complete_inventory") is not False
            or obj.get("live_execution_verified") is not False):
        raise ReadError("invalid bounded stored Forge summary contract")
    observed = _stored_observation_time(obj.get("observed_at"))
    rows = obj.get("records")
    if not isinstance(rows, list) or len(rows) > obj["limit"]:
        raise ReadError("invalid bounded stored Forge record count")
    prefix = (f"Forge bounded stored task records (up to five), summary observed {observed.isoformat()}; "
              "not a complete inventory or live execution proof. No new task was dispatched.")
    if not rows:
        return prefix + " No records were returned by this bounded read."
    lines = []
    partial = False
    states = {"PENDING", "READY", "RUNNING", "BLOCKED", "FAILED", "VERIFYING", "COMPLETED", "CANCELLED"}
    seen = set()
    row_fields = {"id", "state", "archived", "updated_at", "timestamp_status", "provider_degradation_status"}
    for row in rows:
        if not isinstance(row, dict) or set(row) != row_fields or row.get("archived") is not False:
            raise ReadError("invalid metadata-only stored Forge record")
        ident = _id(row.get("id"))
        state = row.get("state")
        if (not isinstance(state, str) or state not in states or ident in seen
                or ident.lower().startswith(("sk-", "ghp_", "github_pat_"))):
            raise ReadError("stored task state or identifier invalid")
        seen.add(ident)
        status, raw_at = row.get("timestamp_status"), row.get("updated_at")
        if status == "unverified" and raw_at is None:
            updated = "timestamp unverified"
            partial = True
        elif status == "recorded":
            at = _stored_observation_time(raw_at)
            if at > observed:
                raise ReadError("task update postdates summary observation")
            updated = at.isoformat()
            if (datetime.now(timezone.utc) - at).total_seconds() > 86400:
                updated += " (historical; older than 24h)"
        else:
            raise ReadError("stored task timestamp evidence inconsistent")
        degradation = row.get("provider_degradation_status")
        line = f"- Task {ident}: stored {state}, updated {updated}; live worker and progress unverified (stored state is not execution evidence)."
        if state == "COMPLETED":
            if degradation == "recorded":
                line += " Stored generation degradation recorded; completed lifecycle is not proof of artifact quality or successful real execution."
            elif degradation == "not_recorded":
                line += " No generation degradation was recorded; artifact quality and real execution are not independently verified."
            elif degradation == "unavailable":
                line += " Stored provider-degradation evidence unavailable; not a verified clean build."
                partial = True
            else:
                raise ReadError("stored completion degradation status invalid")
        elif degradation != "not_applicable":
            raise ReadError("stored non-completion degradation status inconsistent")
        lines.append(line)
    answer = prefix + "\n" + "\n".join(lines)
    if partial:
        raise PartialRead(answer)
    return answer


async def _sentinel(client, base, headers):
    obj = await _get_json(client, base, "/api/v1/findings/summary", headers, {"status":"open"})
    fields = {"status", "source", "assessment_run", "count", "task_id", "severity", "observed_at"}
    if (not isinstance(obj, dict) or set(obj) != fields
            or obj.get("status") != "open" or obj.get("source") not in {"oracle", "memory"}
            or obj.get("assessment_run") is not False or type(obj.get("count")) is not int or obj["count"] < 0
            or obj.get("task_id") is not None or obj.get("severity") is not None):
        raise ReadError("stored open-finding count evidence invalid")
    at = _stored_observation_time(obj.get("observed_at"))
    source = "Oracle stored records" if obj["source"] == "oracle" else "process-local memory (not durable)"
    return f"Sentinel {source}: {obj['count']} stored open finding(s), observed {at.isoformat()}. No assessment was run; a zero count is not proof there are no vulnerabilities."

async def _cortex(client, base, headers):
    obj = await _get_json(client, base, "/v1/friday/properties", headers)
    fields = {"evidence_scope", "registry_storage", "owner_identity_verified",
              "website_ownership_verified", "live_health_verified", "total_properties", "properties"}
    if (not isinstance(obj, dict) or set(obj) != fields
            or obj.get("evidence_scope") != "registry_only"
            or obj.get("registry_storage") != "process_local"
            or any(obj.get(field) is not False for field in (
                "owner_identity_verified", "website_ownership_verified", "live_health_verified"))):
        raise ReadError("process-local Cortex registry evidence scope unverified")
    rows = obj["properties"]
    if (not isinstance(rows, list) or type(obj.get("total_properties")) is not int
            or obj["total_properties"] != len(rows)):
        raise ReadError("governed property registry count not verified")
    prefix = (f"Cortex process-local registry returned {len(rows)} governed properties; "
              "not a durable or complete fleet inventory. Registry membership is not owner registration, "
              "website ownership, live website health or decision execution. No new task was dispatched.")
    if not rows:
        return prefix + " No registry entries were returned."
    labels = {"placeholder_seed": "placeholder seed, not owner registered",
              "configured_seed": "configured seed, not owner registered",
              "registered": "service registration, not ownership/live proof",
              "unverified": "registry provenance unverified"}
    seen = set()
    lines = []
    partial = False
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ReadError("invalid governed property")
        ident, provenance = row.get("property_id"), row.get("registry_source")
        if (not isinstance(ident, str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,128}", ident)
                or ident in seen):
            raise ReadError("invalid or duplicate governed property identifier")
        seen.add(ident)
        if (not isinstance(row.get("name"), str) or not row["name"].strip()
                or not isinstance(row.get("target_environment"), str)
                or not row["target_environment"].strip()
                or not isinstance(provenance, str) or provenance not in labels):
            raise ReadError("governed property metadata or provenance invalid")
        if provenance == "unverified":
            partial = True
        if index < 5:
            lines.append(f"- {ident}: {_safe_text(row['name'], 100)} ({_display_value(row['target_environment'])}; {labels[provenance]}).")
    answer = prefix + "\nFirst five entries below (if returned):\n" + "\n".join(lines)
    if partial:
        raise PartialRead(answer + "\nAt least one returned registry entry has unverified provenance.")
    return answer

async def _cortex_history(client, base, headers):
    # #4630 producer: authorized historical aggregates, never a live probe.
    obj = await _get_json(client, base, "/v1/friday/health_summary", headers)
    if (not isinstance(obj, dict) or obj.get("status") not in {"ok", "degraded"}
            or obj.get("uptime_indicator") != "unknown"
            or "active_incidents" not in obj or obj["active_incidents"] is not None):
        raise ReadError("historical summary scope unverified")
    roster = obj.get("active_agents")
    if (not isinstance(roster, list) or len(roster) != 4
            or any(not isinstance(row, dict) or row.get("status") != "unverified" for row in roster)
            or {(row.get("id"), row.get("domain")) for row in roster} != {
                ("agent_growth", "growth"), ("agent_sales", "sales"),
                ("agent_support", "support"), ("agent_reliability", "reliability")}):
        raise ReadError("historical summary roster scope unverified")
    checked = _strict_observation_time(obj.get("last_checked"))
    if checked > datetime.now(timezone.utc):
        raise ReadError("historical summary timestamp is future")
    fields = ("recent_errors_24h", "total_events_24h", "cognitive_loops_today")
    if any(field not in obj or (obj[field] is not None and
           (type(obj[field]) is not int or obj[field] < 0)) for field in fields):
        raise ReadError("historical counts invalid")
    errors, events, loops = (obj[field] for field in fields)
    if errors is not None and events is not None and errors > events:
        raise ReadError("historical counts contradict each other")
    complete = all(obj[field] is not None for field in fields)
    if (obj["status"] == "ok") != complete:
        raise ReadError("historical summary availability inconsistent")
    if all(obj[field] is None for field in fields):
        raise ReadError("historical counts unavailable")
    value = lambda v: str(v) if v is not None else "unavailable"
    answer = (f"Cortex historical summary checked {checked.isoformat()} in the peer-authorized tenant scope "
              "(tenant identity not independently verified). "
              f"Prior 24 hours: {value(errors)} recorded error/incident events, {value(events)} total events. "
              f"UTC day through that check: {value(loops)} recorded cognitive-loop audit entries. "
              "Current uptime, unresolved incident count, agent liveness and repair/decision execution are unknown. "
              "No live health probe or new task was executed.")
    if not complete:
        raise PartialRead(answer)
    return answer


async def reply_single_read(fleet: Any, peer: str, allowed: bool, *, query: str | None = None, include_latest: bool = False, cortex_history: bool = False, stratex_stored_aggregate: bool = False) -> dict[str, Any]:
    started = time.perf_counter()
    attempted = False
    partial = False
    failure_kind = None
    if not allowed or peer not in _ENDPOINTS:
        return {"reply": "The read-only request is ambiguous, sensitive or conflicts with a change request. No task was dispatched.", "metadata": {"success": False, "fast_path": True, "read_only": True, "agent_id": peer, "specialist_result_confirmed": False}}
    if peer == "stratex" and stratex_stored_aggregate:
        # Called only by the owner-authorized typed aggregate contract.
        # No network, fleet credential, legacy status, or verified-wallet fallback.
        witness = None
        try:
            answer, witness = await _stratex_stored_aggregate()
            confirmed = True
        except ReadError as exc:
            answer, confirmed = f"Stored result unavailable: {exc}. No new task was dispatched.", False
        except Exception as exc:
            answer, confirmed = f"Stored result unavailable ({type(exc).__name__}). No new task was dispatched.", False
        return {"reply": answer, "metadata": {
            "success": confirmed, "fast_path": True, "read_only": True, "agent_id": peer,
            "specialist_result_confirmed": confirmed, "partial_evidence": False,
            "read_endpoint": "stratex.sealed_receipt_slot", "read_endpoints": ["stratex.sealed_receipt_slot"],
            "method": "LOCAL_READ", "source_receipt_verified": confirmed, "request_attempted": False,
            "_sealed_receipt_witness": witness,
            "http_receipts": [], "duration_ms": int((time.perf_counter() - started) * 1000),
            "automatic_retry": False}}
    read_endpoint = ("/v1/friday/health_summary" if peer == "cortex" and cortex_history else _ENDPOINTS[peer])
    receipts = []
    token = _read_receipts.set((peer, receipts))
    try:
        base = getattr(fleet, peer + "_url")
        owner_keys = {"intelx": "intelx_owner_read_key", "futuris": "futuris_owner_read_key"}
        key = getattr(fleet, owner_keys[peer], "") if peer in owner_keys else getattr(fleet, peer + "_key")
        if peer in owner_keys and not key:
            raise ReadError(f"dedicated FRIDAY {peer.capitalize()} owner-read credential not configured")
        if not isinstance(base, str) or not base or urlsplit(base).scheme not in {"http", "https"} or urlsplit(base).username or urlsplit(base).password:
            raise ReadError("peer URL not configured")
        # Configured peer URLs only; never accept a caller URL, credentials,
        # agent selector or arbitrary request body.
        auth = {"inference": "X-INFERENCE-API-KEY", "vyralx": "X-API-Key", "intelx": "Authorization",
                "futuris": "X-API-Key", "memora": "Authorization", "stratex": "X-API-Key",
                "forge": "Authorization", "sentinel": "X-API-Key", "cortex": "X-Friday-Api-Key"}
        if hasattr(key, "get_secret_value"):
            key = key.get_secret_value()
        if peer == "forge" and (not isinstance(key, str) or len(key) < 32
                or not key.isascii() or key.strip() != key):
            raise ReadError("dedicated Forge service credential not configured")
        if peer == "sentinel" and (not isinstance(key, str) or len(key) < 32
                or not key.isascii() or key.strip() != key
                or any(ord(ch) < 33 or ord(ch) > 126 for ch in key)):
            raise ReadError("dedicated Sentinel service credential not configured")
        headers = {auth[peer]: ("Bearer " + key if peer in {"intelx", "memora", "forge"} else key)} if key else {}
        if peer == "memora":
            headers["X-Agent-Name"] = "friday"
        reader = {"inference": _inference, "vyralx": _vyralx, "intelx": _intelx, "futuris": _futuris,
                  "stratex": _stratex, "memora": _memora, "forge": _forge, "sentinel": _sentinel, "cortex": _cortex}[peer]
        if peer == "cortex" and cortex_history:
            reader = _cortex_history
        async with httpx.AsyncClient(timeout=httpx.Timeout(14.0, connect=4.0), trust_env=False, follow_redirects=False) as client:
            attempted = True
            operation = (reader(client, base, headers, query or "FRIDAY deployment runbook") if peer == "memora"
                         else reader(client, base, headers, include_latest=True) if peer == "vyralx" and include_latest
                         else reader(client, base, headers))
            answer = await asyncio.wait_for(operation, timeout=20)
        success = True
    except PartialRead as exc:
        answer, success, partial = str(exc), False, True
        failure_kind = "partial_evidence"
    except RemoteReadError as exc:
        answer, success = f"Stored result unavailable: {exc}. No new task was dispatched.", False
        failure_kind = exc.kind
    except (asyncio.TimeoutError, httpx.TimeoutException):
        answer, success = "Stored result unavailable: the read deadline elapsed; check service responsiveness before trying again. No new task was dispatched.", False
        failure_kind = "read_timeout"
    except httpx.TransportError:
        answer, success = "Stored result unavailable: the configured service could not be reached reliably; check its connection before trying again. No new task was dispatched.", False
        failure_kind = "transport_error"
    except ReadError as exc:
        answer, success = f"Stored result unavailable: {exc}. No new task was dispatched.", False
        failure_kind = "read_unverified"
    except (ValueError, TypeError, OverflowError):
        answer, success = "Stored result unavailable: the response could not be validated against the read contract. No new task was dispatched.", False
        failure_kind = "invalid_response"
    except Exception:
        answer, success = "Stored result unavailable: the read failed without a verified result. No new task was dispatched.", False
        failure_kind = "read_failed"
    finally:
        _read_receipts.reset(token)
    if peer == "vyralx" and include_latest and not success and not partial:
        answer += " Most recent published Short unavailable."
    return {"reply": answer, "metadata": {"success": success, "fast_path": True, "read_only": True, "agent_id": peer,
            "specialist_result_confirmed": success, "partial_evidence": partial, "read_endpoint": read_endpoint,
            "read_endpoints": ([_ENDPOINTS[peer], "/api/analytics/channel-current"] + (["/api/analytics/publish-ledger"] if include_latest else [])) if peer == "vyralx" else [read_endpoint], "method": "GET",
            "request_attempted": attempted, "read_failure_kind": failure_kind, "http_receipts": receipts, "duration_ms": int((time.perf_counter() - started) * 1000), "automatic_retry": False}}


async def reply_read_plan(fleet: Any, plan: dict[str, Any]) -> dict[str, Any]:
    peers = plan["peers"]
    async def read(peer: str) -> dict[str, Any]:
        if peer == "memora":
            return await reply_single_read(fleet, peer, plan["allowed"], query=plan["query"])
        if peer == "vyralx" and plan.get("vyralx_latest"):
            return await reply_single_read(fleet, peer, plan["allowed"], include_latest=True)
        return await reply_single_read(fleet, peer, plan["allowed"])
    if len(peers) == 1:
        return await read(peers[0])
    if not plan["allowed"]:
        return {"reply": "The read-only request is ambiguous, sensitive or conflicts with a change request. No task was dispatched.",
                "metadata": {"success": False, "fast_path": True, "read_only": True, "automatic_retry": False, "agent_results": {}}}
    # Every requested result is independent; no task receipt or fleet health
    # status may replace it. All nine can run in parallel within 25 seconds.
    tasks = {p: asyncio.create_task(read(p)) for p in peers}
    from friday.api.chat_budget import observe_background
    try:
        done, _ = await asyncio.wait(set(tasks.values()), timeout=25)
        results = {}
        lines = []
        for peer, task in tasks.items():
            if task in done and not task.cancelled():
                try:
                    result = task.result()
                except Exception:
                    result = {"reply": "Read unavailable. No new task was dispatched.", "metadata": {"success": False}}
            else:
                result = {"reply": "Read deadline exceeded. No new task was dispatched.", "metadata": {"success": False}}
            meta = result["metadata"]
            confirmed = meta.get("specialist_result_confirmed") is True
            results[peer] = {"confirmed": confirmed, "partial_evidence": meta.get("partial_evidence", False), "read_endpoints": meta.get("read_endpoints", []), "http_receipts": meta.get("http_receipts", []), "read_endpoint": _ENDPOINTS[peer], "method": "GET", "duration_ms": meta.get("duration_ms"), "request_attempted": meta.get("request_attempted", False), "automatic_retry": False}
            lines.append(f"**{peer}**: " + result["reply"])
        count = sum(item["confirmed"] for item in results.values())
        return {"reply": "\n".join(lines), "metadata": {"success": count == len(peers), "partial_success": 0 < count < len(peers),
                "fast_path": True, "read_only": True, "parallel_snapshot": True, "agent_results": results,
                "requested_peers": peers, "confirmed_read_count": count, "automatic_retry": False}}
    finally:
        for task in tasks.values():
            if not task.done():
                task.cancel()
                observe_background(task)


def match_static_interfaces(text: str) -> bool:
    # Owner asked only for an explanation from existing contracts, not probes.
    peers = {m.group().lower() for m in _PEERS.finditer(text)}
    return peers == {"forge", "sentinel", "cortex"} and bool(
        re.search(r"\b(?:responsible|responsibilities|role|roles|explain)\b", text, re.I)
        and re.search(r"\b(?:status|result|interfaces|read-only|read only)\b", text, re.I)
        and re.search(r"\b(?:without invoking|do not invoke|don't invoke|without calling|no calls|do not call)\b", text, re.I)
    )


def static_interfaces_reply() -> dict[str, Any]:
    # Documented client interfaces, not assertions of online state.
    return {"reply": (
        "**Forge — software engineering execution.** Read-only client interfaces: GET /api/v1/analytics/summary (aggregate task statistics), GET /api/v1/tasks/stored-summary (bounded metadata-only task records; dedicated Forge service credential). These do not build or deploy software.\n"
        "**Sentinel — security oversight and posture.** Read-only client interfaces: GET /api/v1/friday/posture (security posture), GET /api/v1/findings (recorded findings). These do not apply changes or grant approvals.\n"
        "**Cortex — decision and web-property oversight.** Read-only client interfaces: GET /v1/friday/health_summary (authorized historical event and audit counts; current uptime, incidents and liveness are unknown), GET /v1/friday/properties (governed property records). These do not execute decisions.\n"
        "This is a description of FRIDAY's existing client contracts in fleet_client.py; no peer was invoked and live connectivity or returned results are not verified."
    ), "metadata": {"success": True, "fast_path": True, "read_only": True, "static_contract_inventory": True, "live_connectivity_verified": False}}


def match_bilingual_greeting(text: str) -> bool:
    # An explicit response-only greeting must not enter a tool-bearing loop.
    return bool(re.fullmatch(
        r"\s*(?:friday,?\s+)?(?:reply|respond)\s+with\s+(?:a\s+)?brief\s+greeting\s+in\s+english\s+and\s+telugu[.!?]?\s*"
        r"(?:no\s+tools\s+or\s+specialist\s+actions\s+needed[.!?]?)?\s*",
        text, re.I,
    ))


def bilingual_greeting_reply() -> dict[str, Any]:
    return {"reply": "Hello! How are you?\nనమస్తే! మీరు ఎలా ఉన్నారు?",
            "metadata": {"success": True, "fast_path": True, "conversational": True,
                         "response_only_greeting": True, "tool_dispatch": False}}
