"""Read exact specialist results, never turn an observation into a new task."""
from __future__ import annotations

import asyncio
import json
import math
import re
import time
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
    "memora": r"\b(?:memory|memories|recall|search|runbook|preference)\b",
    "stratex": r"\b(?:portfolio|balance|positions|pnl|demo)\b",
    "forge": r"\b(?:stored tasks?|task records?|task queue|task results?|completed tasks?|engineering records?)\b",
    "sentinel": r"\b(?:findings|security findings|vulnerabilities)\b",
    "cortex": r"\b(?:properties|property registry|governed sites|web operations)\b",
}
_PEER_ORDER = ("inference", "memora", "stratex", "vyralx", "intelx", "futuris", "forge", "sentinel", "cortex")
_ENDPOINTS = {
    "inference": "/v1/models", "memora": "/v1/memories/search",
    "stratex": "/v1/friday/supervision/status", "vyralx": "/api/analytics",
    "intelx": "/v1/research/latest", "futuris": "/v1/friday/forecasts/latest",
    "forge": "/api/v1/tasks", "sentinel": "/api/v1/findings", "cortex": "/v1/friday/properties",
}
_EXPLICIT_READ = re.compile(r"\b(?:read[- ]only|stored results?|recorded results?|existing results?)\b", re.I)
_ALL_NINE = re.compile(r"\ball\s+(?:nine|9)\s+(?:specialists?|agents?|peers?)\b", re.I)
_NO_CALL = re.compile(r"\b(?:without (?:invoking|calling|contacting)|(?:do not|don't|never) (?:invoke|call|contact)|no (?:calls|tools|specialist actions))\b", re.I)
_SECRET_INTENT = re.compile(r"\b(?:password|passphrase|credentials?|api[-_ ]?keys?|private[-_ ]?keys?|secrets?|access[-_ ]?tokens?|bearer|authorization)\b", re.I)
_WRITE_TERMS = re.compile(r"\b(?:create|produce|generate|start|launch|change|modify|download|edit|update|refresh|sync|send|upload|publish|delete|remove|cancel|execute|deploy|restart|train|switch|run|save|store|write|buy|sell|trade|approve|register|scan|assess|grant|revoke)\b", re.I)
_MEMORA_TERM = re.compile(r"^[\w .,'-]{1,120}$", re.UNICODE)
# Reject common token forms and long opaque values even when the user does
# not label them as secrets. A memory search term is natural language.
_SECRET_LITERAL = re.compile(r"\b(?:sk-[A-Za-z0-9_-]{10,}|(?:gh[pousr]_|github_pat_|xox[baprs]-)[A-Za-z0-9_-]{10,}|AKIA[A-Z0-9]{16}|[A-Za-z0-9_-]{28,})\b")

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
        if not _MEMORA_TERM.fullmatch(term) or _SECRET_INTENT.search(term) or _SECRET_LITERAL.search(term) or _WRITE_TERMS.search(term):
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


async def _vyralx(client, base, headers, include_latest: bool = False):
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
    answer = (f"Stored performance across {len(latest)} distinct tracked video(s): {totals[0]:,} views, "
            f"{totals[1]:,} likes, {totals[2]:,} comments. Latest snapshot per video; observed {first.isoformat()} to {last.isoformat()}. "
            "The endpoint returns up to 500 stored rows; this is not an authoritative live channel-wide total. The total YouTube channel video count, live channel-wide views, and subscriber count are not reported.")

    if include_latest:
        # The publish ledger contains completed uploads, but does not expose
        # a verified Shorts-format classification or channel-wide inventory.
        try:
            jobs = await _get_json(client, base, "/api/publish", headers)
            if not isinstance(jobs, list):
                raise ReadError("invalid publish ledger")
            uploaded = []
            for job in jobs:
                if not isinstance(job, dict):
                    raise ReadError("invalid publish job")
                if job.get("status") != "uploaded" or job.get("privacy_status") != "public":
                    continue
                ident = _id(job.get("youtube_video_id"))
                completed_at = _time(job.get("completed_at"))
                title = _safe_text(job.get("title"), 150)
                uploaded.append((completed_at, ident, title))
            if uploaded:
                stamp, ident, title = max(uploaded)
                answer += f" Latest recorded public upload among returned publish jobs: {title or ident} ({ident}, {stamp.isoformat()})."
            else:
                answer += " No recorded public uploaded job was returned."
        except Exception:
            answer += " The stored publish ledger could not be read."
        answer += " Most recent published Short specifically: unavailable; the stored publish ledger does not identify verified Shorts format or channel-wide ordering."
    return answer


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


async def _memora(client, base, headers, query: str):
    if not query or not _MEMORA_TERM.fullmatch(query) or _SECRET_INTENT.search(query) or _SECRET_LITERAL.search(query):
        raise ReadError("memory search term is missing or sensitive")
    rows = await _get_json(client, base, "/v1/memories/search", headers,
                           {"q": query, "limit": 5, "min_score": 0.2,
                            "include_superseded": "false", "include_archived": "false"})
    if not isinstance(rows, list) or len(rows) > 5:
        raise ReadError("invalid canonical memory search response")
    if not rows:
        return "Memora returned no matching shared memory records for this search. No local fallback substituted."
    lines = []
    for row in rows:
        if not isinstance(row, dict):
            raise ReadError("invalid canonical memory row")
        # Restrict this acceptance path to FRIDAY-owned active records even
        # if a peer also returned universal/cross-agent records.
        if str(row.get("owner_name", "")).lower() != "friday" or str(row.get("lifecycle_state", "")).lower() != "active":
            continue
        ident = _id(row.get("id"))
        content = row.get("content_text")
        if not isinstance(content, str) or not content.strip() or _SECRET_INTENT.search(content) or _SECRET_LITERAL.search(content):
            continue
        lines.append(f"- {ident}: {_safe_text(content, 200)}")
    if not lines:
        return "Memora answered but no safe FRIDAY-owned active record matched the bounded search; no cross-agent or local memory was substituted."
    return "Memora canonical shared-store matches, FRIDAY-owned active records only:\n" + "\n".join(lines)


async def _stratex(client, base, headers):
    obj = await _get_json(client, base, "/v1/friday/supervision/status", headers)
    data = obj.get("data") if isinstance(obj, dict) and obj.get("status") == "SUCCESS" else None
    if not isinstance(data, dict) or data.get("live_trading_enabled") is not False or data.get("live_money_permanently_blocked") is not True:
        raise ReadError("read-only demo portfolio safety flags not confirmed")
    mode = str(data.get("trading_mode", "")).upper()
    if mode not in {"PAPER", "DEMO", "TESTNET", "FUTURES"}:
        raise ReadError("demo portfolio mode not confirmed")
    observed = _time(data.get("timestamp"))
    age = (datetime.now(timezone.utc) - observed).total_seconds()
    if not 0 <= age <= 60:
        raise ReadError("demo portfolio snapshot is stale or timestamp invalid")
    balance, count, positions = data.get("balance"), data.get("position_count"), data.get("current_positions")
    if type(balance) not in {int, float} or not math.isfinite(balance) or type(count) is not int or count < 0 or not isinstance(positions, list) or len(positions) != count:
        raise ReadError("demo portfolio balance/position evidence invalid")
    result = f"Stratex peer demo snapshot ({mode}, observed {observed.isoformat()}, age {age:.1f}s): balance {balance:,.2f}, {count} open position(s). Live money blocked."
    card = data.get("ledger_scorecard")
    totals = card.get("totals") if isinstance(card, dict) else None
    if isinstance(totals, dict) and type(totals.get("trades")) is int and totals["trades"] >= 0:
        result += f" Recorded ledger trades: {totals['trades']}."
    return result + " No order, strategy, or trade action requested."


async def _forge(client, base, headers):
    rows = await _get_json(client, base, "/api/v1/tasks", headers, {"limit": 5, "include_archived": "false"})
    if not isinstance(rows, list) or len(rows) > 5:
        raise ReadError("invalid stored Forge task records")
    if not rows:
        return "Forge returned an empty stored task list; no new engineering task was created."
    lines = []
    for row in rows:
        if not isinstance(row, dict):
            raise ReadError("invalid stored task record")
        ident = _id(row.get("id"))
        state = row.get("state")
        if not isinstance(state, str) or not re.fullmatch(r"[A-Za-z_]{1,40}", state):
            raise ReadError("stored task state missing")
        # IDs/state/provenance are retained; raw code, workspace paths,
        # task prompts and artifacts are not echoed.
        lines.append(f"- Task {ident}: {state}, updated {_display_value(row.get('updated_at'))}.")
    return "Forge stored task records (up to five, no new task):\n" + "\n".join(lines)


async def _sentinel(client, base, headers):
    rows = await _get_json(client, base, "/api/v1/findings", headers, {"status": "open"})
    if not isinstance(rows, list):
        raise ReadError("invalid findings list; no finding count is confirmed")
    if not rows:
        return "Sentinel's stored open-finding query returned an explicit empty list. No assessment was run; this is not proof there are no vulnerabilities."
    lines = []
    for row in rows[:5]:
        if not isinstance(row, dict):
            raise ReadError("invalid stored finding")
        ident = _id(row.get("id"))
        severity = str(row.get("severity", "")).lower()
        if severity not in {"info", "low", "medium", "high", "critical"} or str(row.get("status", "")).lower() != "open" or not isinstance(row.get("evidence_refs"), list) or not row["evidence_refs"]:
            raise ReadError("finding severity/status not verified")
        lines.append(f"- Finding {ident}: {severity} (open; {len(row['evidence_refs'])} stored evidence reference(s)).")
    return f"Sentinel returned {len(rows)} stored open finding(s), first five IDs/severities below. No assessment was run.\n" + "\n".join(lines)


async def _cortex(client, base, headers):
    obj = await _get_json(client, base, "/v1/friday/properties", headers)
    rows = obj.get("properties") if isinstance(obj, dict) else None
    if not isinstance(rows, list) or type(obj.get("total_properties")) is not int or obj["total_properties"] != len(rows):
        raise ReadError("governed property registry count not verified")
    if not rows:
        return "Cortex returned an empty governed property registry. No website operation or new task was executed."
    lines = []
    for row in rows[:5]:
        if not isinstance(row, dict):
            raise ReadError("invalid governed property")
        ident = row.get("property_id")
        if not isinstance(ident, str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,128}", ident):
            raise ReadError("invalid governed property identifier")
        if not isinstance(row.get("name"), str) or not row["name"].strip():
            raise ReadError("governed property name missing")
        lines.append(f"- {ident}: {_safe_text(row['name'], 100)} ({_display_value(row.get('target_environment'))}).")
    return f"Cortex registry returned {len(rows)} governed properties (first five below). Registry membership is not live website health or decision execution.\n" + "\n".join(lines)


async def reply_single_read(fleet: Any, peer: str, allowed: bool, *, query: str | None = None, include_latest: bool = False) -> dict[str, Any]:
    started = time.perf_counter()
    attempted = False
    if not allowed or peer not in _ENDPOINTS:
        return {"reply": "The read-only request is ambiguous, sensitive or conflicts with a change request. No task was dispatched.", "metadata": {"success": False, "fast_path": True, "read_only": True, "agent_id": peer, "specialist_result_confirmed": False}}
    try:
        base = getattr(fleet, peer + "_url")
        key = getattr(fleet, peer + "_key")
        if not isinstance(base, str) or not base or urlsplit(base).scheme not in {"http", "https"} or urlsplit(base).username or urlsplit(base).password:
            raise ReadError("peer URL not configured")
        # Configured peer URLs only; never accept a caller URL, credentials,
        # agent selector or arbitrary request body.
        auth = {"inference": "X-INFERENCE-API-KEY", "vyralx": "X-API-Key", "intelx": "Authorization",
                "futuris": "X-API-Key", "memora": "Authorization", "stratex": "X-API-Key",
                "forge": "Authorization", "sentinel": "X-API-Key", "cortex": "X-Friday-Api-Key"}
        if hasattr(key, "get_secret_value"):
            key = key.get_secret_value()
        headers = {auth[peer]: ("Bearer " + key if peer in {"intelx", "memora", "forge"} else key)} if key else {}
        if peer == "memora":
            headers["X-Agent-Name"] = "friday"
        reader = {"inference": _inference, "vyralx": _vyralx, "intelx": _intelx, "futuris": _futuris,
                  "stratex": _stratex, "memora": _memora, "forge": _forge, "sentinel": _sentinel, "cortex": _cortex}[peer]
        async with httpx.AsyncClient(timeout=httpx.Timeout(8.0, connect=3.0), trust_env=False, follow_redirects=False) as client:
            attempted = True
            operation = (reader(client, base, headers, query or "FRIDAY deployment runbook") if peer == "memora"
                         else reader(client, base, headers, include_latest=True) if peer == "vyralx" and include_latest
                         else reader(client, base, headers))
            answer = await asyncio.wait_for(operation, timeout=20)
        success = True
    except ReadError as exc:
        answer, success = f"Stored result unavailable: {exc}. No new task was dispatched.", False
    except Exception as exc:
        answer, success = f"Stored result unavailable ({type(exc).__name__}). No new task was dispatched.", False
    if peer == "vyralx" and include_latest and not success:
        answer += " Most recent published Short unavailable."
    return {"reply": answer, "metadata": {"success": success, "fast_path": True, "read_only": True, "agent_id": peer,
            "specialist_result_confirmed": success, "read_endpoint": _ENDPOINTS[peer],
            "read_endpoints": [_ENDPOINTS[peer], "/api/publish"] if peer == "vyralx" and include_latest else [_ENDPOINTS[peer]], "method": "GET",
            "request_attempted": attempted, "duration_ms": int((time.perf_counter() - started) * 1000), "automatic_retry": False}}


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
            results[peer] = {"confirmed": confirmed, "read_endpoint": _ENDPOINTS[peer], "method": "GET", "duration_ms": meta.get("duration_ms"), "request_attempted": meta.get("request_attempted", False), "automatic_retry": False}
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
