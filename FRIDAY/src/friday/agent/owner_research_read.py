"""Owner-authenticated, fixed GET retrieval of stored specialist results."""
from __future__ import annotations

import asyncio
import ipaddress
import json
import logging
from contextvars import ContextVar
import math
import re
import time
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
    "memora": r"\b(?:memory|memories|recall|search|query|runbook|preference)\b",
    "stratex": r"\b(?:portfolio|balance|positions|pnl|demo)\b",
    "forge": r"\b(?:stored tasks?|task records?|task queue|task results?|completed tasks?|engineering records?)\b",
    "sentinel": r"\b(?:findings|security findings|vulnerabilities)\b",
    "cortex": r"\b(?:properties|property registry|governed sites|web operations)\b",
}
_PEER_ORDER = ("inference", "memora", "stratex", "vyralx", "intelx", "futuris", "forge", "sentinel", "cortex")
_ENDPOINTS = {
    "inference": "/v1/models", "memora": "/v1/memories/owner-search",
    "stratex": "/v1/friday/supervision/demo-snapshot", "vyralx": "/api/analytics",
    "intelx": "/v1/research/latest", "futuris": "/v1/friday/forecasts/latest",
    "forge": "/api/v1/tasks", "sentinel": "/api/v1/findings/summary", "cortex": "/v1/friday/properties",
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

_READ = re.compile(r"\b(?:ask|show|tell|give|report|what|how many|read|get|list|check|retrieve|count|search|query|recall)\b", re.I)
_NEGATIVE = re.compile(r"\b(?:read[- ]only|do not|don't|never|without)\b", re.I)
_MUTATE = re.compile(r"\b(?:create|produce|generate|start|launch|change|modify|download|edit|update|refresh|sync|send|upload|publish|delete|cancel|execute|deploy|restart|train|switch|run)\b", re.I)
# Remove only explicit negative *clauses*. Do not erase affirmative requests.
_NEG_CLAUSE = re.compile(r"\b(?:do not|don't|never|without)\s+(?:create|produce|generate|start|launch|change|modify|download|edit|update|refresh|sync|send|upload|publish|delete|cancel|execute|deploy|restart|train|switch|run)\b[^.!?;]*", re.I)


def _contains_private_url_parameters(url) -> bool:
    """Reject credential-bearing query/fragment fields; a link is never fetched."""
    sensitive = {"token", "access_token", "refresh_token", "id_token", "api_key", "apikey",
                 "key", "auth", "authorization", "signature", "sig", "credential", "credentials",
                 "password", "passwd", "secret", "session", "sessionid", "session_id", "jwt",
                 "client_secret", "code", "sas", "access_key"}
    try:
        for part in (url.query, url.fragment):
            for key, _ in parse_qsl(part, keep_blank_values=True, max_num_fields=64):
                name = key.strip().lower().replace("-", "_")
                if name in sensitive or name.startswith(("x_amz_", "x_goog_", "oauth_", "awsaccesskeyid")):
                    return True
    except ValueError:
        return True
    return False


def _public_reference(value) -> bool:
    """Accept only a public-looking HTTP(S) citation; never contact it."""
    if not isinstance(value, str) or len(value) > 2048:
        return False
    try:
        url = urlsplit(value)
        if url.scheme not in {"http", "https"} or not url.hostname or url.username or url.password:
            return False
        if _contains_private_url_parameters(url):
            return False
        hostname = url.hostname.rstrip(".").lower()
        try:
            return ipaddress.ip_address(hostname).is_global
        except ValueError:
            # Reject private-looking hostnames and local single-label service names.
            return "." in hostname and not hostname.replace(".", "").isdigit() and not hostname.endswith((".local", ".localhost", ".internal", ".lan"))
    except ValueError:
        return False



def _read_only_clauses(text: str) -> str:
    """Ignore only standalone, explicitly negative clauses, never a positive
    'but/then/also' clause. No user instruction is passed to a peer."""
    clauses = re.split(r"[.!?;]+|\b(?:but|then|also)\b|"
                       r"\band\s+(?=(?:do not|don't|never|without)\b)", text, flags=re.I)
    result = []
    for clause in clauses:
        stripped = clause.strip()
        negation = re.match(r"^(?:do not|don't|never|without)\s+", stripped, re.I)
        if negation:
            verb = _WRITE_TERMS.match(stripped, negation.end())
            if verb:
                # Negative alternatives joined by "or" stay inside the
                # prohibition. A bare comma-separated verb list is accepted
                # only when it culminates in an explicit "or" alternative.
                # Otherwise a following mutation stays visible to the gate.
                tail = stripped[verb.end():]
                safe_tail = not _SECRET_INTENT.search(tail)
                while safe_tail:
                    follow = _WRITE_TERMS.search(tail)
                    if not follow:
                        break
                    prefix = tail[:follow.start()]
                    if re.search(r"\bor\s*$", prefix, re.I):
                        tail = tail[follow.end():]
                        continue
                    if re.fullmatch(r"\s*,\s*", prefix):
                        rest = tail[follow.end():]
                        while True:
                            item = _WRITE_TERMS.search(rest)
                            if not item:
                                safe_tail = False
                                break
                            separator = rest[:item.start()]
                            if re.fullmatch(r"\s*,?\s*or\s+", separator, re.I):
                                tail = rest[item.end():]
                                break
                            if not re.fullmatch(r"\s*,\s*", separator):
                                safe_tail = False
                                break
                            rest = rest[item.end():]
                        continue
                    safe_tail = False
                if safe_tail:
                    continue
        result.append(stripped)
    return " ; ".join(result)


_MEMORA_QUERY = re.compile(r"\b(?:search|query|recall\s+from)\s+memora\s+(?:for|about)\s+", re.I)

def _valid_memory_query(term: Any) -> bool:
    if not isinstance(term, str) or not re.fullmatch(r"[\w][\w '\u2019-]{0,119}", term, re.UNICODE):
        return False
    tokens = list(dict.fromkeys(re.findall(r"[^\W_]+", term.lower())))
    return bool(tokens) and len(tokens) <= 8 and all(len(t) <= 64 for t in tokens) and not (
        _SECRET_INTENT.search(term) or _SECRET_LITERAL.search(term) or _WRITE_TERMS.search(term))

def _memory_query(text: str) -> tuple[str | None, str]:
    matches = list(_MEMORA_QUERY.finditer(text))
    if not matches:
        return None, text
    if len(matches) != 1:
        return None, text[:matches[0].end()]
    match = matches[0]
    tail = text[match.end():]
    quoted = re.match(r'''(?:"([^"]+)"|'([^']+)')''', tail)
    if quoted:
        term = (quoted.group(1) or quoted.group(2)).strip()
        stop = match.end() + quoted.end()
    else:
        raw_term = re.split(r"[;!?]|\.(?=\s|$)|,\s*(?=(?:read[- ]only|do not|don't|without)\b)", tail, maxsplit=1, flags=re.I)[0]
        term = raw_term.strip()
        stop = match.end() + len(raw_term)
    routing = text[:match.end()] + " [search term]" + text[stop:]
    if re.search(r"\b(?:do not|don't|never|without)\s*$", text[:match.start()], re.I):
        return None, routing
    if not quoted and re.search(r"\b(?:and|or|but|then|also)\b", term, re.I):
        return None, routing
    return (term if _valid_memory_query(term) else None), routing


def match_owner_research_plan(text: str) -> dict[str, Any] | None:
    """Handle explicit specialist reads with honest per-peer availability."""
    memora_query, routing_text = _memory_query(text)
    names = {m.group().lower() for m in _PEERS.finditer(routing_text)}
    all_nine = bool(_ALL_NINE.search(routing_text))
    if (not names and not all_nine) or not (_EXPLICIT_READ.search(text) or _NO_CALL.search(text)):
        return None
    peers = list(_PEER_ORDER) if all_nine else [name for name in _PEER_ORDER if name in names]
    denied = {"peers": peers, "allowed": False, "futuris_resolved_only": False}
    if _NO_CALL.search(text) or not _EXPLICIT_READ.search(routing_text):
        return denied
    clean = _read_only_clauses(routing_text)
    if not _READ.search(clean) or (not all_nine and not all(re.search(_TOPICS[name], clean, re.I) for name in peers)):
        return denied
    write_check = re.sub(r"\bwith\s+(?:its|the|their)\s+run\s+ids?\b", "with record identifier", _read_only_clauses(text), flags=re.I)
    if _WRITE_TERMS.search(write_check) or _SECRET_INTENT.search(text) or _SECRET_LITERAL.search(text):
        return denied
    resolved_only = "futuris" in peers and bool(re.search(
        r"\b(?:latest|last|most recent|only)\s+(?:(?:already[- ]?)?stored\s+)?resolved\s+forecasts?\b|"
        r"\bforecasts?\s+(?:that (?:has|have) been|already)\s+resolved\b|"
        r"\bresolved forecasts? only\b", clean, re.I))
    return {"peers": peers, "allowed": True, "futuris_resolved_only": resolved_only, "memora_query": memora_query}

class ReadError(Exception):
    pass

class PartialRead(ReadError):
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
                raise ReadError(f"HTTP {status}")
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
    rows = obj.get("data") if isinstance(obj, dict) and obj.get("object") == "list" else None
    if not isinstance(rows, list) or len(rows) > 256 or any(not isinstance(r, dict) or r.get("object") != "model"
            or not isinstance(r.get("id"), str) or not re.fullmatch(r"[A-Za-z0-9._:/-]{1,160}", r["id"]) for r in rows):
        raise ReadError("invalid configured model catalogue")
    ids = sorted({r["id"] for r in rows})
    models = [x for x in ids if x != "auto"]
    formatted = ", ".join(_safe_text(x, 160) for x in models)
    return f"Configured model catalogue: {len(models)} distinct model(s) — {formatted or 'none listed'}. " + ("The auto alias is excluded. " if "auto" in ids else "") + "Catalogue membership is not live provider serving proof. No provider was invoked."


async def _memora(client, base, headers, query: str):
    if not _valid_memory_query(query):
        raise ReadError("specify an explicit bounded Memora search term")
    rows = await _get_json(client, base, "/v1/memories/owner-search", headers,
                           {"q": query, "limit": 5, "min_score": 0.2})
    if not isinstance(rows, list) or len(rows) > 5:
        raise ReadError("invalid owner memory search response")
    if not rows:
        return "Memora returned no matching FRIDAY-owned active records for this bounded search. No local fallback substituted."
    tokens = set(re.findall(r"[^\W_]+", query.lower()))
    lines = []
    omitted = False
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or row.get("owner_name") != "friday" or row.get("lifecycle_state") != "active":
            raise ReadError("memory ownership or lifecycle not verified")
        ident = _id(row.get("id"))
        content = row.get("content_text")
        if ident in seen or not isinstance(content, str) or not content.strip() or not tokens.issubset(set(re.findall(r"[^\W_]+", content.lower()))):
            raise ReadError("memory record does not match the requested lexical search")
        seen.add(ident)
        if any(type(row.get(k)) not in {int, float} or row[k] != v for k, v in (
            ("semantic_score", 0), ("graph_boost", 0), ("keyword_score", 1), ("final_score", 1))):
            raise ReadError("memory response does not match the owner-only lexical contract")
        if row.get("is_tainted") or row.get("quarantined") or _SECRET_INTENT.search(content) or _SECRET_LITERAL.search(content):
            omitted = True
            continue
        lines.append(f"- {ident}: {_safe_text(content, 200)}")
    answer = "Memora stored FRIDAY-owned active lexical matches:\n" + "\n".join(lines) if lines else "No safe FRIDAY-owned active match can be displayed."
    if omitted:
        raise PartialRead(answer + "\nSome matching records were withheld; no local fallback substituted.")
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
            if not _public_reference(loc):
                raise ReadError("invalid or private source URL")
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

async def _futuris(client, base, headers, *, resolved_only: bool = False):
    expected_selection = "latest_resolved_by_as_of" if resolved_only else "latest_produced_by_as_of"
    obj = await _get_json(client, base, "/v1/friday/forecasts/latest", headers,
                          {"resolved_only": "true"} if resolved_only else None)
    if not isinstance(obj, dict) or obj.get("prediction_is_not_authorization") is not True or obj.get("executable_commands") != []:
        raise ReadError("invalid prediction-only stored forecast contract")
    if obj.get("selection") != expected_selection:
        raise ReadError("stored forecast selection unverified")
    if obj.get("status") == "no_completed_forecast":
        if obj.get("forecast") is not None:
            raise ReadError("contradictory empty forecast receipt")
        raise ReadError("no stored resolved forecast available" if resolved_only else "no stored produced forecast available")
    if obj.get("status") != "found":
        raise ReadError("stored forecast unavailable")
    forecast, resolution, evaluation = (obj.get(k) for k in ("forecast", "resolution", "evaluation"))
    if not all(isinstance(v, dict) for v in (forecast, resolution, evaluation)):
        raise ReadError("forecast, resolution or evaluation evidence missing")
    if forecast.get("data_status") != "recorded":
        raise ReadError("stored forecast has inconsistent or unverified numerical data")
    state = forecast.get("status")
    if state not in {"active", "resolved", "expired"} or (resolved_only and state != "resolved"):
        raise ReadError("stored forecast status does not match requested selection")
    ident = _id(forecast.get("forecast_id"))
    as_of = _time(forecast.get("as_of"))
    now = datetime.now(timezone.utc)
    expires = _time(forecast.get("expires_at"))
    def finite_number(value):
        return type(value) in {int, float} and math.isfinite(value)
    prediction, lower, upper = (forecast.get(k) for k in ("prediction", "range_lower", "range_upper"))
    probability = forecast.get("probability")
    if (not as_of <= now or not as_of < expires
            or not all(finite_number(v) for v in (prediction, lower, upper))
            or not lower <= prediction <= upper
            or (probability is not None and (not finite_number(probability) or not 0 <= probability <= 1))):
        raise ReadError("stored forecast numeric data or chronology contradicts the recorded status")
    rst, est = resolution.get("status"), evaluation.get("status")
    if rst not in {"pending", "unresolved", "recorded", "missing", "inconsistent", "not_applicable"} or est not in {"recorded", "not_evaluated", "not_applicable", "inconsistent"}:
        raise ReadError("unrecognized resolution/evaluation status")
    # A foreign or contradictory outcome/score must never appear as
    # authoritative even when its response says "recorded". The exact peer
    # contract explicitly distinguishes pending, unresolved and missing rows.
    valid_resolutions = {"active": {"pending", "inconsistent"},
                         "expired": {"unresolved", "inconsistent"},
                         "resolved": {"recorded", "missing", "inconsistent"}}
    if rst not in valid_resolutions[state] or (rst != "recorded" and est not in {"not_evaluated", "inconsistent"}):
        raise ReadError("forecast lifecycle contradicts outcome or evaluation")
    if rst == "recorded" and resolution.get("forecast_id") != ident:
        raise ReadError("resolution belongs to a different forecast")
    if est == "recorded" and evaluation.get("forecast_id") != ident:
        raise ReadError("evaluation belongs to a different forecast")
    if rst == "recorded":
        resolved_at = _time(resolution.get("resolved_at"))
        observed = resolution.get("observed_value")
        if not as_of <= resolved_at <= now or (observed is not None and not finite_number(observed)):
            raise ReadError("recorded outcome data or chronology contradicts the forecast")
    if est == "recorded":
        scored_at = _time(evaluation.get("scored_at"))
        error = evaluation.get("abs_error")
        interval_hit = evaluation.get("interval_hit")
        if (not resolved_at <= scored_at <= now or not finite_number(observed)
                or not finite_number(error) or error < 0
                or not math.isclose(error, abs(observed - prediction), abs_tol=1e-8)
                or type(interval_hit) is not bool or interval_hit != (lower <= observed <= upper)):
            raise ReadError("recorded evaluation contradicts the stored forecast and outcome")
    label = "Latest stored resolved Futuris forecast" if resolved_only else "Latest stored Futuris forecast"
    lines = [f"{label} {ident}: {_display_value(forecast.get('target'))}; generated as of {as_of.isoformat()}.",
             f"Status: {_display_value(forecast.get('status'))}; evidence class: {_display_value(forecast.get('evidence_class'))} ({'recorded' if forecast.get('evidence_class_recorded') is True else 'unlabelled legacy record, conservatively classified'}); evidence source: {_display_value(forecast.get('evidence_source'))}.",
             f"Prediction: {_display_value(forecast.get('prediction'))}; range {_display_value(forecast.get('range_lower'))} to {_display_value(forecast.get('range_upper'))}; probability {_display_value(forecast.get('probability'))}.",
             f"Resolution: {rst}."]
    if rst == "recorded":
        lines.append(f"Recorded outcome: {_display_value(resolution.get('observed_value'))}; event occurred: {_display_value(resolution.get('event_occurred'))}; resolved at {_display_value(resolution.get('resolved_at'))}.")
    lines.append(f"Evaluation: {est}.")
    if est == "recorded":
        lines.append(f"Absolute error: {_display_value(evaluation.get('abs_error'))}; interval hit: {_display_value(evaluation.get('interval_hit'))}; score evidence class: {_display_value(evaluation.get('evidence_class'))}.")
    lines.append("Stored prediction only. No forecast was created and this is not authorization for an action.")
    answer = "\n".join(lines)
    if rst in {"missing", "inconsistent"} or est == "inconsistent":
        # Preserve valid forecast evidence without overstating unresolved or
        # contradictory subordinate data as a confirmed complete result.
        raise PartialRead(answer)
    return answer


async def reply_owner_research_plan(fleet: Any, plan: dict[str, Any]) -> dict[str, Any]:
    """Fixed GETs only; response is never a task receipt or new research."""
    peers = plan["peers"]
    if not plan["allowed"] or not peers or any(peer not in _PEER_ORDER for peer in peers):
        return {"reply": "The read-only request is ambiguous, sensitive or conflicts with a change request. No task was dispatched.",
                "metadata": {"success": False, "read_only": True, "fast_path": True, "agent_results": {}}}
    async def read(peer: str):
        receipts = []
        token = _read_receipts.set((peer, receipts))
        partial = False
        try:
            if peer not in {"inference", "memora", "intelx", "futuris"}:
                raise ReadError("dedicated result reader not yet integrated")
            if peer == "memora" and not _valid_memory_query(plan.get("memora_query")):
                raise ReadError("specify an explicit bounded Memora search term")
            base = getattr(fleet, peer + "_url", "")
            key = getattr(fleet, "intelx_owner_read_key", "") if peer == "intelx" else getattr(fleet, peer + "_key", "")
            if hasattr(key, "get_secret_value"):
                key = key.get_secret_value()
            if not key:
                raise ReadError("dedicated read credential not configured" if peer == "intelx" else "read credential not configured")
            parsed = urlsplit(base) if isinstance(base, str) else None
            if not parsed or parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
                raise ReadError("peer URL not configured")
            headers = {"Authorization": "Bearer " + key, "X-Agent-Name": "friday"} if peer == "memora" else {"Authorization": "Bearer " + key} if peer == "intelx" else ({"X-INFERENCE-API-KEY": key} if peer == "inference" else {"X-API-Key": key})
            async with httpx.AsyncClient(timeout=httpx.Timeout(14.0, connect=4.0), trust_env=False, follow_redirects=False) as client:
                operation = _memora(client, base, headers, plan["memora_query"]) if peer == "memora" else _inference(client, base, headers) if peer == "inference" else _intelx(client, base, headers) if peer == "intelx" else _futuris(
                    client, base, headers, resolved_only=plan.get("futuris_resolved_only") is True)
                answer = await asyncio.wait_for(operation, timeout=20)
            ok = True
        except PartialRead as exc:
            answer, ok, partial = str(exc), False, True
        except ReadError as exc:
            answer, ok = f"Stored result unavailable: {exc}. No new task was dispatched.", False
        except Exception as exc:
            answer, ok = f"Stored result unavailable ({type(exc).__name__}). No new task was dispatched.", False
        finally:
            _read_receipts.reset(token)
        return answer, {"confirmed": ok, "partial_evidence": partial, "http_receipts": receipts, "method": "GET", "automatic_retry": False}
    outcomes = await asyncio.gather(*(read(peer) for peer in peers))
    results = {peer: meta for peer, (_, meta) in zip(peers, outcomes)}
    count = sum(meta["confirmed"] for meta in results.values())
    return {"reply": "\n".join(f"**{peer}**: {answer}" for peer, (answer, _) in zip(peers, outcomes)),
            "metadata": {"success": count == len(peers), "partial_success": 0 < count < len(peers),
                         "read_only": True, "fast_path": True, "agent_results": results,
                         "requested_peers": peers, "confirmed_read_count": count, "automatic_retry": False}}
