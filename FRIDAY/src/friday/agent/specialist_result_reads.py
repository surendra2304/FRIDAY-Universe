"""Read exact specialist results, never turn an observation into a new task."""
from __future__ import annotations

import asyncio
import json
import math
import re
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlsplit

import httpx

_PEERS = re.compile(r"\b(?:inference|vyralx|intelx|futuris|stratex|memora|cortex|forge|sentinel)\b", re.I)
_TOPICS = {
    "inference": r"\b(?:models?|model catalogue|catalogue|catalog)\b",
    "vyralx": r"\b(?:channel metrics|views?|likes?|comments?|analytics|channel performance|subscribers?)\b",
    "intelx": r"\b(?:research report|findings|sources|research results?)\b",
    "futuris": r"\b(?:forecast|forecasts|resolution|prediction)\b",
}
_READ = re.compile(r"\b(?:ask|show|tell|give|report|what|how many|read|get|list|check|retrieve|count)\b", re.I)
_NEGATIVE = re.compile(r"\b(?:read[- ]only|do not|don't|never|without)\b", re.I)
_MUTATE = re.compile(r"\b(?:create|produce|generate|start|launch|change|modify|update|refresh|sync|send|upload|publish|delete|cancel|execute|deploy|restart|train|switch|run)\b", re.I)
# Remove only explicit negative *clauses*. Do not erase affirmative requests.
_NEG_CLAUSE = re.compile(r"\b(?:do not|don't|never|without)\s+(?:create|produce|generate|start|launch|change|modify|update|refresh|sync|send|upload|publish|delete|cancel|execute|deploy|restart|train|switch|run)\b[^.!?;]*", re.I)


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


class ReadError(Exception):
    pass


def _safe_text(value: Any, limit: int = 1000) -> str:
    if not isinstance(value, str):
        return ""
    # Peer data is untrusted. Render as text, not executable markup.
    value = re.sub(r"[\x00-\x1f\x7f]", " ", value).strip()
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
    # Fixed endpoints only, no arbitrary URL or redirect or external source fetch.
    async with client.stream("GET", base.rstrip("/") + endpoint, headers=headers, params=params) as response:
        if response.status_code != 200:
            raise ReadError(f"HTTP {response.status_code}")
        data = bytearray()
        async for chunk in response.aiter_bytes():
            data.extend(chunk)
            if len(data) > 2_000_000:
                raise ReadError("response exceeds bounded read size")
        return bytes(data)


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
    return f"Configured model catalogue: {len(models)} distinct model(s) — {formatted or 'none listed'}. " + ("The auto alias is excluded. " if "auto" in ids else "") + "Catalogue membership is not live provider serving proof."


async def _vyralx(client, base, headers):
    rows = await _get_json(client, base, "/api/analytics", headers)
    if not isinstance(rows, list) or not rows:
        raise ReadError("no stored performance snapshots available; not evidence of zero channel views")
    latest = {}
    for row in rows:
        if not isinstance(row, dict):
            raise ReadError("invalid analytics row")
        video = _id(row.get("youtube_video_id"))
        at = _time(row.get("fetched_at"))
        nums = tuple(row.get(k) for k in ("view_count", "like_count", "comment_count"))
        if any(type(n) is not int or n < 0 for n in nums):
            raise ReadError("invalid performance counters")
        old = latest.get(video)
        if old and old[0] == at and old[1] != nums:
            raise ReadError("conflicting counters at same timestamp")
        if old is None or at > old[0]:
            latest[video] = (at, nums)
    totals = [sum(value[1][i] for value in latest.values()) for i in range(3)]
    first, last = min(v[0] for v in latest.values()), max(v[0] for v in latest.values())
    return (f"Stored performance across {len(latest)} distinct tracked video(s): {totals[0]:,} views, "
            f"{totals[1]:,} likes, {totals[2]:,} comments. Latest snapshot per video; observed {first.isoformat()} to {last.isoformat()}. "
            "The endpoint returns up to 500 stored rows; this is not an authoritative live channel-wide total. Subscriber count is not reported.")


async def _intelx(client, base, headers):
    # This dedicated stored-result contract is implemented by the IntelX lane.
    # A 404 on an older deployment must never fall back to research dispatch.
    obj = await _get_json(client, base, "/v1/research/latest", headers)
    if not isinstance(obj, dict) or obj.get("fresh_research") is not False:
        raise ReadError("invalid stored research contract")
    status = obj.get("status")
    if status not in {"ok", "stale"}:
        raise ReadError("no available source-grounded stored research report")
    run_id = _id(obj.get("run_id"))
    completed = _time(obj.get("completed_at"))
    findings, sources = obj.get("findings"), obj.get("sources")
    if not isinstance(findings, list) or not findings or not isinstance(sources, list):
        raise ReadError("stored report has no findings or exact source list")
    known_sources = {(s.get("id"), s.get("url")) for s in sources if isinstance(s, dict) and isinstance(s.get("id"), str) and isinstance(s.get("url"), str)}
    lines = [f"Stored IntelX research: {_safe_text(obj.get('objective'))} (run {run_id}, completed {completed.isoformat()}; {'stale/historical' if status == 'stale' else 'historical stored result'}). No fresh research was run."]
    actual_count = 0
    for finding in findings[:10]:
        if not isinstance(finding, dict):
            raise ReadError("invalid stored finding")
        statement = _safe_text(finding.get("statement"), 500)
        category = finding.get("status")
        if not statement or category not in {"source_excerpt", "stored_extracted_claim", "stored_inference"} or finding.get("citation_status") != "stored_span_verified":
            raise ReadError("finding lacks recorded evidence category")
        citations = finding.get("citations")
        if not isinstance(citations, list) or not citations:
            raise ReadError("finding lacks recorded citations")
        lines.append(f"- {category.replace('_', ' ').capitalize()}: {statement}")
        for citation in citations[:5]:
            if not isinstance(citation, dict):
                raise ReadError("invalid citation")
            loc = citation.get("url")
            if not isinstance(loc, str):
                raise ReadError("citation lacks a URL")
            if (citation.get("source_id"), loc) not in known_sources:
                raise ReadError("citation does not match this report's source list")
            parsed = urlsplit(loc)
            if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
                raise ReadError("invalid source URL")
            lines.append("  Source: " + _safe_text(citation.get("title"), 120) + " — " + _safe_text(loc, 500))
            actual_count += 1
    if not actual_count:
        raise ReadError("no verifiable citation references returned")
    if obj.get("truncated") or len(findings) > 10:
        lines.append("Stored result preview truncated.")
    lines.append("These are recorded source references, not independently revalidated links.")
    return "\n".join(lines)


def _display_value(value: Any) -> str:
    if type(value) in {int, float, bool}:
        if isinstance(value, float) and not math.isfinite(value):
            return "not reported"
        return str(value)
    return _safe_text(value, 120) or "not reported"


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
    as_of = _time(forecast.get("as_of"))
    rst, est = resolution.get("status"), evaluation.get("status")
    if rst not in {"pending", "unresolved", "recorded", "missing", "inconsistent", "not_applicable"} or est not in {"recorded", "not_evaluated", "not_applicable", "inconsistent"}:
        raise ReadError("unrecognized resolution/evaluation status")
    if rst == "recorded" and resolution.get("forecast_id") != ident:
        raise ReadError("resolution belongs to a different forecast")
    if est == "recorded" and evaluation.get("forecast_id") != ident:
        raise ReadError("evaluation belongs to a different forecast")
    lines = [f"Latest stored Futuris forecast {ident}: {_display_value(forecast.get('target'))}; generated as of {as_of.isoformat()}.",
             f"Status: {_display_value(forecast.get('status'))}; evidence class: {_display_value(forecast.get('evidence_class'))} ({'recorded' if forecast.get('evidence_class_recorded') is True else 'unlabelled legacy record, conservatively classified'}); evidence source: {_display_value(forecast.get('evidence_source'))}.",
             f"Prediction: {_display_value(forecast.get('prediction'))}; range {_display_value(forecast.get('range_lower'))} to {_display_value(forecast.get('range_upper'))}; probability {_display_value(forecast.get('probability'))}.",
             f"Resolution: {rst}."]
    if rst == "recorded":
        lines.append(f"Recorded outcome: {_display_value(resolution.get('observed_value'))}; event occurred: {_display_value(resolution.get('event_occurred'))}; resolved at {_display_value(resolution.get('resolved_at'))}.")
    lines.append(f"Evaluation: {est}.")
    if est == "recorded":
        lines.append(f"Absolute error: {_display_value(evaluation.get('abs_error'))}; interval hit: {_display_value(evaluation.get('interval_hit'))}; score evidence class: {_display_value(evaluation.get('evidence_class'))}.")
    lines.append("Stored prediction only. No forecast was created and this is not authorization for an action.")
    return "\n".join(lines)


async def reply_single_read(fleet: Any, peer: str, allowed: bool) -> dict[str, Any]:
    if not allowed:
        return {"reply": "Your read-only instruction conflicts with a request to change something. No task was dispatched.", "metadata": {"success": False, "fast_path": True, "read_only": True, "agent_id": peer}}
    try:
        base = getattr(fleet, peer + "_url")
        key = getattr(fleet, peer + "_key")
        if not base:
            raise ReadError("peer URL not configured")
        auth = {"inference": "X-INFERENCE-API-KEY", "vyralx": "X-API-Key", "intelx": "Authorization", "futuris": "X-API-Key"}
        headers = {auth[peer]: ("Bearer " + key if peer == "intelx" else key)} if key else {}
        reader = {"inference": _inference, "vyralx": _vyralx, "intelx": _intelx, "futuris": _futuris}[peer]
        async with httpx.AsyncClient(timeout=httpx.Timeout(8.0, connect=3.0), trust_env=False, follow_redirects=False) as client:
            answer = await asyncio.wait_for(reader(client, base, headers), timeout=20)
        success = True
    except ReadError as exc:
        answer, success = f"Stored result unavailable: {exc}. No new task was dispatched.", False
    except Exception as exc:
        answer, success = f"Stored result unavailable ({type(exc).__name__}). No new task was dispatched.", False
    return {"reply": answer, "metadata": {"success": success, "fast_path": True, "read_only": True, "agent_id": peer, "specialist_result_confirmed": success}}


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
        "**Forge — software engineering execution.** Read-only client interfaces: GET /api/v1/analytics/summary (aggregate task statistics), GET /api/v1/tasks (task records). These do not build or deploy software.\n"
        "**Sentinel — security oversight and posture.** Read-only client interfaces: GET /api/v1/friday/posture (security posture), GET /api/v1/findings (recorded findings). These do not apply changes or grant approvals.\n"
        "**Cortex — decision and web-property oversight.** Read-only client interfaces: GET /v1/friday/health_summary (service health report), GET /v1/friday/properties (governed property records). These do not execute decisions.\n"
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
