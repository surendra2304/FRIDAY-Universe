"""Stage 6: one honest, ranked daily FRIDAY update.

Read-only builder and collector. It never sends an outside message and never
turns an empty or failed source into a success claim.
"""

from __future__ import annotations

import asyncio
import gzip
import html
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FuturesTimeoutError
from datetime import datetime, timedelta, timezone
from typing import Any, Iterable

from friday.core.owner_time import OWNER_TZ

WINDOW_HOURS = 24
QUIET_START_HOUR = 22
QUIET_END_HOUR = 7
DEFAULT_MAX_ITEMS = 12
DEFAULT_MAX_PER_SOURCE = 4
MAX_ITEMS_HARD_LIMIT = 50

# Speed and honesty budget for the live collector. Sources run concurrently, so
# one slow source can never hold the whole route: it becomes a gap with a reason.
SOURCE_TIMEOUT_S = 16.0
COLLECT_DEADLINE_S = 22.0
CACHE_TTL_S = 60.0
_MEMORA_PAGE_LIMIT = 500
_MEMORA_MAX_PAGES = 12

# The assembled update, keyed by item limit. Short TTL so a repeated read is
# instant while the 08:00 delivery still builds from live sources.
_CACHE: dict[str, tuple[float, dict[str, Any]]] = {}
# Flipped off if the running Memora build does not accept created_after/
# created_before, so the collector keeps working against an older Memora.
_MEMORA_WINDOW_SUPPORTED = True

_NOISY_MEMORA_TYPES = frozenset(
    {
        "memory.created",
        "memory.updated",
        "memory.shared",
        "memory.superseded",
        "memory.promoted",
        "context.generated",
        "access.denied",
    }
)

_SOURCE_LABELS = {
    "memora": "Memora agent events",
    "intelx": "IntelX notices",
    "futuris": "Futuris forecasts",
    "stratex": "Stratex paper decisions and errors",
    "health": "FRIDAY agent health",
}

_TAG_RE = re.compile(r"<[^>]+>")
_SPACE_RE = re.compile(r"\s+")
_INTELX_PREFIX_RE = re.compile(
    r"new feed items collected by intelx;\s*claims have not been independently verified\.?",
    re.IGNORECASE,
)
_TEST_FLAG_KEYS = ("is_test", "test", "test_event", "dry_run", "synthetic")
_TEST_ENV_VALUES = frozenset(
    {"test", "testing", "staging", "simulation", "sandbox", "mock", "pytest", "fixture"}
)


def _utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def parse_timestamp(value: Any) -> datetime | None:
    """Parse ISO-8601 or epoch seconds as UTC. Memora naive timestamps are UTC."""
    if isinstance(value, datetime):
        return _utc(value)
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        try:
            return datetime.fromtimestamp(float(value), tz=timezone.utc)
        except (OSError, OverflowError, ValueError):
            return None
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip()
    try:
        return _utc(datetime.fromisoformat(text.replace("Z", "+00:00")))
    except ValueError:
        return None


def iso_utc(value: datetime) -> str:
    return _utc(value).strftime("%Y-%m-%dT%H:%M:%SZ")


def iso_owner(value: datetime) -> str:
    return _utc(value).astimezone(OWNER_TZ).isoformat(timespec="seconds")


def in_quiet_hours(now: datetime) -> bool:
    """True inside 22:00-07:00 IST (start inclusive, end exclusive)."""
    local = _utc(now).astimezone(OWNER_TZ)
    hour = local.hour
    if QUIET_START_HOUR > QUIET_END_HOUR:
        return hour >= QUIET_START_HOUR or hour < QUIET_END_HOUR
    return QUIET_START_HOUR <= hour < QUIET_END_HOUR


def _clean_text(value: Any, limit: int = 320) -> str:
    if value is None:
        return ""
    text = html.unescape(str(value))
    text = _TAG_RE.sub(" ", text)
    text = _INTELX_PREFIX_RE.sub(" ", text)
    text = _SPACE_RE.sub(" ", text).strip(" \t\r\n-:•")
    if len(text) > limit:
        text = text[: limit - 1].rstrip() + "…"
    return text


def _normalize_url(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    text = value.strip()
    if not text:
        return ""
    try:
        parts = urllib.parse.urlsplit(text)
        if parts.scheme and parts.netloc:
            return f"{parts.scheme.lower()}://{parts.netloc.lower()}{parts.path.rstrip('/')}"
    except ValueError:
        pass
    return text.lower().rstrip("/")


def _looks_like_test(payload: Any, *, source: str = "", title: str = "", event_type: str = "") -> bool:
    if isinstance(payload, dict):
        for key in _TEST_FLAG_KEYS:
            if payload.get(key) is True:
                return True
        for key in ("environment", "env", "mode", "source"):
            value = payload.get(key)
            if isinstance(value, str) and value.strip().lower() in _TEST_ENV_VALUES:
                return True
    lowered_event = (event_type or "").strip().lower()
    if lowered_event.startswith(("test.", "test_", "test-")) or ".test" in lowered_event:
        return True
    for value in (source, title):
        lowered = (value or "").strip().lower()
        if lowered.startswith(("[test]", "test event", "test-event")):
            return True
    return False


def _evidence_label(evidence: dict[str, Any]) -> str:
    parts = [
        f"agent={evidence.get('agent') or 'unknown'}",
        f"source={evidence.get('source') or 'unknown'}",
        f"record={evidence.get('record_id') or 'n/a'}",
    ]
    if evidence.get("link"):
        parts.append(f"link={evidence['link']}")
    merged = evidence.get("merged_from") or []
    if merged:
        also = []
        for entry in merged:
            label = entry.get("source") or entry.get("agent") or "source"
            record = entry.get("record_id") or entry.get("link") or ""
            also.append(f"{label}({record})" if record else str(label))
        parts.append("also=" + ", ".join(also))
    return " | ".join(parts)


def _make_item(
    *,
    item_id: str,
    category: str,
    family: str,
    agent: str,
    source: str,
    title: str,
    detail: str,
    occurred_at: datetime,
    importance: int,
    rank_reason: str,
    kind: str,
    evidence: dict[str, Any],
    dedupe_keys: Iterable[str],
) -> dict[str, Any]:
    evidence = dict(evidence or {})
    evidence.setdefault("agent", agent)
    evidence.setdefault("source", source)
    evidence.setdefault("record_id", None)
    evidence.setdefault("link", None)
    if not evidence.get("record_id") and not evidence.get("link"):
        evidence["record_id"] = item_id
    keys = {str(key) for key in dedupe_keys if key}
    keys.add(f"item:{item_id}")
    return {
        "id": item_id,
        "category": category,
        "family": family,
        "agent": agent,
        "source": source,
        "title": _clean_text(title, 220) or "(untitled item)",
        "detail": _clean_text(detail, 360),
        "occurred_at_utc": iso_utc(occurred_at),
        "importance": int(importance),
        "rank_reason": rank_reason,
        "kind": kind,
        "is_test": kind == "test",
        "event_label": "test" if kind == "test" else "real event",
        "evidence": evidence,
        "evidence_label": _evidence_label(evidence),
        "dedupe_keys": sorted(keys),
        "_keys": keys,
        "_occurred": _utc(occurred_at),
    }


def _forecast_importance(target: str, confidence: Any) -> tuple[int, str]:
    conf = str(confidence or "unknown").strip().lower()
    score = 44
    if target.startswith("friday:"):
        score += 12
    if conf == "high":
        score += 8
    elif conf == "medium":
        score += 4
    reason = (
        f"Active Futuris forecast for {target or 'unknown target'}; "
        f"confidence={conf} (calibration trust, not event probability); prediction is not authorization."
    )
    if target.startswith("friday:"):
        reason = "Direct FRIDAY fleet target; " + reason
    return score, reason


def _memora_items(
    events: Iterable[dict[str, Any]] | None,
    start: datetime,
    end: datetime,
    raw_total: int | None = None,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    items: list[dict[str, Any]] = []
    counts = Counter()
    for event in events or []:
        if not isinstance(event, dict):
            continue
        event_type = str(event.get("event_type") or "").strip()
        payload = event.get("payload") if isinstance(event.get("payload"), dict) else {}
        created = parse_timestamp(event.get("created_at") or payload.get("as_of"))
        if created is None or not (start <= created <= end):
            continue
        counts["raw_in_window"] += 1
        if event_type in _NOISY_MEMORA_TYPES:
            continue
        event_id = str(event.get("event_id") or event.get("id") or "")
        agent = str(payload.get("source_agent") or event_type.split(".")[0] or "unknown")
        common_keys = [f"memora_event:{event_id}"] if event_id else []

        if event_type == "intelx.news":
            counts["intelx_notice"] += 1
            signal_id = str(payload.get("signal_id") or event_id or "unknown")
            url = str(payload.get("source_url") or "")
            if not url and isinstance(payload.get("sources"), list) and payload["sources"]:
                url = str(payload["sources"][0])
            headline = _clean_text(payload.get("headline") or payload.get("summary") or "(IntelX notice)", 220)
            summary = _clean_text(payload.get("summary") or payload.get("headline") or "", 320)
            relevance = payload.get("relevance") if isinstance(payload.get("relevance"), dict) else {}
            category = str(relevance.get("category") or "unknown")
            try:
                rel_conf = float(relevance.get("confidence"))
            except (TypeError, ValueError):
                rel_conf = 0.0
            score = 46 + int(round(max(0.0, min(1.0, rel_conf)) * 10))
            if category in {"crypto_trading", "cybersecurity", "macro_economics", "world_event", "world_events"}:
                score += 4
            reason = (
                f"IntelX notice from Memora (unverified feed claim; category={category}; "
                f"relevance confidence={rel_conf:.2f}; no alert score in this event)."
            )
            title = headline or "(IntelX notice)"
            detail = "Unverified feed claim. " + summary if summary and summary != headline else "Unverified feed claim."
            kind = "test" if _looks_like_test(payload, title=headline, event_type=event_type) else "real_event"
            keys = [f"intelx_signal:{signal_id}"] + common_keys
            if url:
                keys.append(f"intelx_url:{_normalize_url(url)}")
            items.append(
                _make_item(
                    item_id=f"memora:intelx:{signal_id}",
                    category="intelx_notice",
                    family="intelx",
                    agent=agent or "intelx",
                    source="Memora event (intelx.news)",
                    title=title,
                    detail=detail,
                    occurred_at=parse_timestamp(payload.get("published_at")) or created,
                    importance=min(65, score),
                    rank_reason=reason,
                    kind=kind,
                    evidence={
                        "agent": agent or "intelx",
                        "source": "Memora event (intelx.news)",
                        "record_id": signal_id,
                        "link": url or None,
                    },
                    dedupe_keys=keys,
                )
            )
        elif event_type == "futuris.forecast":
            counts["forecast"] += 1
            forecast_id = str(payload.get("forecast_id") or event_id or "unknown")
            target = str(payload.get("target") or "unknown target")
            confidence = payload.get("confidence")
            score, reason = _forecast_importance(target, confidence)
            prediction = payload.get("prediction")
            lower = payload.get("range_lower")
            upper = payload.get("range_upper")
            detail = (
                f"Prediction={prediction} (range {lower}–{upper}); "
                f"probability={payload.get('probability')}; model={payload.get('model_version') or 'unknown'}. "
                "Prediction is not authorization."
            )
            title = f"Futuris forecast: {target}"
            kind = "test" if _looks_like_test(payload, event_type=event_type) else "real_event"
            items.append(
                _make_item(
                    item_id=f"memora:futuris:{forecast_id}",
                    category="forecast",
                    family="futuris",
                    agent=agent or "futuris",
                    source="Memora event (futuris.forecast)",
                    title=title,
                    detail=detail,
                    occurred_at=parse_timestamp(payload.get("as_of")) or created,
                    importance=score,
                    rank_reason=reason,
                    kind=kind,
                    evidence={
                        "agent": agent or "futuris",
                        "source": "Memora event (futuris.forecast)",
                        "record_id": forecast_id,
                        "link": None,
                    },
                    dedupe_keys=[f"forecast:{forecast_id}", f"memora_event:{event_id}"],
                )
            )
        elif event_type == "stratex.decision":
            counts["paper_decision"] += 1
            decision_id = str(payload.get("decision_id") or event_id or "unknown")
            action = str(payload.get("action") or "unknown")
            paper_only = payload.get("paper_only")
            policy = str(payload.get("policy_reason") or "unknown")
            summary = _clean_text(payload.get("summary") or payload.get("headline") or "", 260)
            if paper_only is True:
                if action.lower() in {"watch", "hold", "no_action", "none", "ignore"}:
                    score = 48
                    reason = f"Stratex paper-only decision action={action} (no order placed; policy={policy})."
                else:
                    score = 76
                    reason = f"Stratex paper decision action={action} (paper_only=true; policy={policy})."
            else:
                score = 85
                reason = f"Stratex decision action={action} is NOT marked paper_only=true; review required."
            detail = f"paper_only={paper_only}; policy={policy}."
            if summary:
                detail += " " + summary
            title = f"Stratex paper decision: {action}"
            kind = "test" if _looks_like_test(payload, event_type=event_type) else "real_event"
            items.append(
                _make_item(
                    item_id=f"memora:stratex:{decision_id}",
                    category="paper_decision",
                    family="stratex",
                    agent=agent or "stratex",
                    source="Memora event (stratex.decision)",
                    title=title,
                    detail=detail,
                    occurred_at=parse_timestamp(payload.get("decided_at")) or created,
                    importance=score,
                    rank_reason=reason,
                    kind=kind,
                    evidence={
                        "agent": agent or "stratex",
                        "source": "Memora event (stratex.decision)",
                        "record_id": decision_id,
                        "link": None,
                    },
                    dedupe_keys=[f"stratex_decision:{decision_id}", f"memora_event:{event_id}"],
                )
            )
        else:
            counts["other_event"] += 1
            lowered = event_type.lower()
            is_error = "error" in lowered or "fail" in lowered or "alert" in lowered
            severity = str(payload.get("severity") or "").lower()
            if "stratex" in lowered and is_error:
                score = 88
                family = "stratex"
                category = "stratex_error"
                reason = f"Stratex error event from Memora (event_type={event_type})."
            elif severity in {"critical", "high"} or is_error:
                score = 82 if severity == "critical" else 68
                family = "other"
                category = "agent_event"
                reason = f"Agent error/alert event from Memora (event_type={event_type}; severity={severity or 'unknown'})."
            else:
                score = 40
                family = "other"
                category = "agent_event"
                reason = f"Agent event from Memora (event_type={event_type})."
            title = str(payload.get("headline") or payload.get("summary") or event_type or "Agent event")
            detail_bits = []
            for key in ("summary", "status", "severity", "alert_id", "build_id", "topic"):
                value = payload.get(key)
                if value not in (None, ""):
                    detail_bits.append(f"{key}={_clean_text(value, 120)}")
            detail = "; ".join(detail_bits) or f"event_type={event_type}"
            kind = "test" if _looks_like_test(payload, title=title, event_type=event_type) else "real_event"
            items.append(
                _make_item(
                    item_id=f"memora:{event_type}:{event_id}",
                    category=category,
                    family=family,
                    agent=agent,
                    source=f"Memora event ({event_type})",
                    title=title,
                    detail=detail,
                    occurred_at=created,
                    importance=score,
                    rank_reason=reason,
                    kind=kind,
                    evidence={
                        "agent": agent,
                        "source": f"Memora event ({event_type})",
                        "record_id": event_id or "unknown",
                        "link": str(payload.get("source_url") or payload.get("url") or "") or None,
                    },
                    dedupe_keys=common_keys,
                )
            )
    if raw_total is not None:
        # Memora counted every event type in the window, including the noisy
        # bookkeeping types this collector does not fetch.
        counts["raw_in_window"] = max(int(raw_total), counts["raw_in_window"])
    return items, dict(counts)


def _intelx_items(
    envelopes: Iterable[dict[str, Any]] | None,
    start: datetime,
    end: datetime,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    items: list[dict[str, Any]] = []
    counts = Counter()
    for envelope in envelopes or []:
        if not isinstance(envelope, dict):
            continue
        counts["raw_read"] += 1
        occurred = parse_timestamp(envelope.get("published_at")) or parse_timestamp(envelope.get("fired_at"))
        if occurred is None or not (start <= occurred <= end):
            continue
        counts["in_window"] += 1
        url = str(envelope.get("url") or "")
        dedupe_key = str(envelope.get("dedupe_key") or envelope.get("watch_id") or url or "unknown")
        title = str(envelope.get("title") or "(untitled watch alert)")
        summary = _clean_text(envelope.get("summary") or "", 320)
        publisher = _clean_text(envelope.get("publisher") or "", 80)
        score_raw = envelope.get("score")
        try:
            score_num = float(score_raw)
        except (TypeError, ValueError):
            score_num = 0.0
        importance = 46 + int(round(max(0.0, min(15.0, abs(score_num) * 3))))
        severity = str(envelope.get("severity") or envelope.get("alert_class") or "").lower()
        if severity in {"critical", "high"}:
            importance += 18
        elif severity in {"medium", "warning"}:
            importance += 8
        reasons = envelope.get("score_reasons") if isinstance(envelope.get("score_reasons"), list) else []
        reason_bits = [f"IntelX standing-watch envelope score={score_num:g}"]
        if reasons:
            reason_bits.append("signals=" + ", ".join(str(r) for r in reasons[:4]))
        if publisher:
            reason_bits.append(f"publisher={publisher}")
        reason = "; ".join(reason_bits) + "."
        detail = "Unverified feed claim. " + summary if summary else "Unverified feed claim."
        kind = "test" if _looks_like_test(envelope, title=title) else "real_event"
        keys = [f"intelx_envelope:{dedupe_key}"]
        if url:
            keys.append(f"intelx_url:{_normalize_url(url)}")
        items.append(
            _make_item(
                item_id=f"intelx:{dedupe_key}",
                category="intelx_notice",
                family="intelx",
                agent="intelx",
                source="IntelX watch outbox (/v1/watches/outbox)",
                title=title,
                detail=detail,
                occurred_at=occurred,
                importance=min(80, importance),
                rank_reason=reason,
                kind=kind,
                evidence={
                    "agent": "intelx",
                    "source": "IntelX watch outbox (/v1/watches/outbox)",
                    "record_id": dedupe_key,
                    "link": url or None,
                },
                dedupe_keys=keys,
            )
        )
    return items, dict(counts)


def _futuris_items(
    forecasts: Iterable[dict[str, Any]] | None,
    start: datetime,
    end: datetime,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    items: list[dict[str, Any]] = []
    counts = Counter()
    for forecast in forecasts or []:
        if not isinstance(forecast, dict):
            continue
        counts["raw_read"] += 1
        occurred = parse_timestamp(forecast.get("as_of")) or parse_timestamp(forecast.get("created_at"))
        if occurred is None or not (start <= occurred <= end):
            continue
        counts["in_window"] += 1
        forecast_id = str(forecast.get("forecast_id") or forecast.get("id") or "unknown")
        target = str(forecast.get("target") or "unknown target")
        confidence = forecast.get("confidence")
        score, reason = _forecast_importance(target, confidence)
        range_info = forecast.get("range") if isinstance(forecast.get("range"), dict) else {}
        lower = range_info.get("lower", forecast.get("range_lower"))
        upper = range_info.get("upper", forecast.get("range_upper"))
        presentation = forecast.get("presentation") if isinstance(forecast.get("presentation"), dict) else {}
        calibration = presentation.get("calibration_status")
        detail = (
            f"Prediction={forecast.get('prediction')} (range {lower}–{upper}); "
            f"probability={forecast.get('probability')}; model={forecast.get('model') or forecast.get('model_version') or 'unknown'}."
        )
        if calibration:
            detail += f" Calibration={calibration}."
        detail += " Prediction is not authorization."
        title = f"Futuris forecast: {target}"
        kind = "test" if _looks_like_test(forecast, title=title) else "real_event"
        items.append(
            _make_item(
                item_id=f"futuris:{forecast_id}",
                category="forecast",
                family="futuris",
                agent="futuris",
                source="Futuris API (/v1/forecasts)",
                title=title,
                detail=detail,
                occurred_at=occurred,
                importance=score,
                rank_reason=reason,
                kind=kind,
                evidence={
                    "agent": "futuris",
                    "source": "Futuris API (/v1/forecasts)",
                    "record_id": forecast_id,
                    "link": None,
                },
                dedupe_keys=[f"forecast:{forecast_id}"],
            )
        )
    return items, dict(counts)


def _stratex_errors(health: dict[str, Any] | None, now: datetime) -> list[dict[str, Any]]:
    if not isinstance(health, dict):
        return []
    items: list[dict[str, Any]] = []
    occurred = parse_timestamp(health.get("daemon_last_evaluation")) or now
    last_error = health.get("paper_runner_last_error")
    if last_error:
        error_text = _clean_text(last_error, 300)
        items.append(
            _make_item(
                item_id="stratex:health:paper_runner_last_error",
                category="stratex_error",
                family="stratex",
                agent="stratex",
                source="Stratex API (/api/engine-health)",
                title="Stratex paper runner reports an error",
                detail=f"paper_runner_last_error: {error_text}",
                occurred_at=now,
                importance=90,
                rank_reason="Stratex engine-health reports paper_runner_last_error; paper decisions may be affected.",
                kind="test" if _looks_like_test(health) else "real_event",
                evidence={
                    "agent": "stratex",
                    "source": "Stratex API (/api/engine-health)",
                    "record_id": "/api/engine-health#paper_runner_last_error",
                    "link": "/api/engine-health",
                },
                dedupe_keys=["stratex_health:paper_runner_last_error"],
            )
        )
    engine_status = str(health.get("engine_status") or "").strip().upper()
    unhealthy = health.get("healthy") is False or (engine_status and engine_status not in {"ONLINE", "HEALTHY", "OK"})
    if unhealthy:
        items.append(
            _make_item(
                item_id="stratex:health:engine_status",
                category="stratex_error",
                family="stratex",
                agent="stratex",
                source="Stratex API (/api/engine-health)",
                title="Stratex engine health is not OK",
                detail=(
                    f"healthy={health.get('healthy')}; engine_status={health.get('engine_status')}; "
                    f"paper_runner_status={health.get('paper_runner_status')}; "
                    f"open_positions={health.get('open_positions')}; environment={health.get('environment')}."
                ),
                occurred_at=now,
                importance=86,
                rank_reason="Stratex engine-health reports an unhealthy engine state; not a success.",
                kind="test" if _looks_like_test(health) else "real_event",
                evidence={
                    "agent": "stratex",
                    "source": "Stratex API (/api/engine-health)",
                    "record_id": "/api/engine-health#engine_status",
                    "link": "/api/engine-health",
                },
                dedupe_keys=["stratex_health:engine_status"],
            )
        )
    runner_status = str(health.get("paper_runner_status") or "").strip().upper()
    if any(token in runner_status for token in ("ERROR", "FAIL", "CRASH", "DEGRADED")):
        items.append(
            _make_item(
                item_id="stratex:health:paper_runner_status",
                category="stratex_error",
                family="stratex",
                agent="stratex",
                source="Stratex API (/api/engine-health)",
                title=f"Stratex paper runner status is {runner_status}",
                detail=f"paper_runner_status={health.get('paper_runner_status')}; restarts={health.get('paper_runner_restarts')}.",
                occurred_at=now,
                importance=84,
                rank_reason="Stratex paper runner is not running normally; not a success.",
                kind="test" if _looks_like_test(health) else "real_event",
                evidence={
                    "agent": "stratex",
                    "source": "Stratex API (/api/engine-health)",
                    "record_id": "/api/engine-health#paper_runner_status",
                    "link": "/api/engine-health",
                },
                dedupe_keys=["stratex_health:paper_runner_status"],
            )
        )
    return items


def _as_status_dict(status: Any) -> dict[str, Any]:
    if isinstance(status, dict):
        return dict(status)
    data = getattr(status, "__dict__", None)
    if isinstance(data, dict):
        return {k: v for k, v in data.items() if not str(k).startswith("_")}
    return {"name": str(status), "status": "UNKNOWN"}


def _agent_health_items(
    agent_statuses: Iterable[Any] | None,
    now: datetime,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    rows = [_as_status_dict(s) for s in (agent_statuses or []) if s is not None]
    if not rows:
        return [], {"total": 0, "counts": {}}
    counts: Counter[str] = Counter()
    items: list[dict[str, Any]] = []
    latest_checked: datetime | None = None
    for row in rows:
        name = str(row.get("name") or row.get("agent_id") or row.get("id") or "unknown")
        status = str(row.get("status") or row.get("health") or "UNKNOWN").strip().upper()
        counts[status] += 1
        checked = parse_timestamp(row.get("last_checked") or row.get("checked_at") or row.get("timestamp"))
        if checked and (latest_checked is None or checked > latest_checked):
            latest_checked = checked
        record_stamp = iso_utc(checked) if checked else iso_utc(now)
        if status in {"UNREACHABLE", "OFFLINE", "FAILED", "ERROR"}:
            error_text = _clean_text(row.get("error") or row.get("last_error") or "", 240)
            detail = f"status={status}; last_checked={record_stamp}."
            if error_text:
                detail += f" error={error_text}"
            items.append(
                _make_item(
                    item_id=f"health:{name.lower()}:{status.lower()}",
                    category="agent_health",
                    family="health",
                    agent=name,
                    source="FRIDAY FleetClient (/api/agents/status)",
                    title=f"Agent {name} is {status}",
                    detail=detail,
                    occurred_at=now,
                    importance=95,
                    rank_reason=f"Agent health failure ({status}); highest importance.",
                    kind="test" if _looks_like_test(row) else "real_event",
                    evidence={
                        "agent": name,
                        "source": "FRIDAY FleetClient (/api/agents/status)",
                        "record_id": f"agent_status:{name}:{record_stamp}",
                        "link": "/api/agents/status",
                    },
                    dedupe_keys=[f"agent_health:{name}:{status}"],
                )
            )
        elif status == "DEGRADED":
            items.append(
                _make_item(
                    item_id=f"health:{name.lower()}:degraded",
                    category="agent_health",
                    family="health",
                    agent=name,
                    source="FRIDAY FleetClient (/api/agents/status)",
                    title=f"Agent {name} is DEGRADED",
                    detail=f"status=DEGRADED; last_checked={record_stamp}.",
                    occurred_at=now,
                    importance=85,
                    rank_reason="Agent health is DEGRADED; needs attention.",
                    kind="test" if _looks_like_test(row) else "real_event",
                    evidence={
                        "agent": name,
                        "source": "FRIDAY FleetClient (/api/agents/status)",
                        "record_id": f"agent_status:{name}:{record_stamp}",
                        "link": "/api/agents/status",
                    },
                    dedupe_keys=[f"agent_health:{name}:{status}"],
                )
            )
    non_online = {key: value for key, value in counts.items() if key != "ONLINE"}
    if non_online and not items:
        latest_stamp = iso_utc(latest_checked or now)
        summary_counts = ", ".join(f"{key}={value}" for key, value in sorted(counts.items()))
        items.append(
            _make_item(
                item_id="health:fleet:overall_degraded",
                category="agent_health",
                family="health",
                agent="fleet",
                source="FRIDAY FleetClient (/api/agents/status)",
                title="Fleet health is degraded, with no failed agent",
                detail=(
                    f"overall={summary_counts}. No agent is UNREACHABLE or DEGRADED; "
                    f"some agents are REACHABLE with capability unverified. last_checked={latest_stamp}."
                ),
                occurred_at=now,
                importance=66,
                rank_reason=(
                    "Fleet health is marked degraded because "
                    + ", ".join(f"{value} {key}" for key, value in sorted(non_online.items()))
                    + " agent(s) are not fully ONLINE; no failed or degraded agent is reported."
                ),
                kind="real_event",
                evidence={
                    "agent": "fleet",
                    "source": "FRIDAY FleetClient (/api/agents/status)",
                    "record_id": f"fleet_status:{latest_stamp}",
                    "link": "/api/agents/status",
                },
                dedupe_keys=["fleet_health:overall_degraded"],
            )
        )
    return items, {"total": len(rows), "counts": dict(counts)}


def _source_error_items(source_errors: dict[str, str], now: datetime) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for key, error in source_errors.items():
        name = _SOURCE_LABELS.get(key, key)
        items.append(
            _make_item(
                item_id=f"source_error:{key}",
                category="source_error",
                family="other",
                agent="friday",
                source="FRIDAY daily update collector",
                title=f"Source check failed: {name}",
                detail=f"Could not read {name}: {_clean_text(error, 200)}. No events from this source are confirmed.",
                occurred_at=now,
                importance=78,
                rank_reason="Source unavailable; this is a visibility gap, not a success.",
                kind="real_event",
                evidence={
                    "agent": "friday",
                    "source": "FRIDAY daily update collector",
                    "record_id": f"source_error:{key}:{iso_utc(now)}",
                    "link": "/v1/friday/daily",
                },
                dedupe_keys=[f"source_error:{key}"],
            )
        )
    return items


def _merge_group(group: list[dict[str, Any]], primary: dict[str, Any]) -> dict[str, Any]:
    merged = dict(primary)
    merged_evidence = dict(primary.get("evidence") or {})
    merged_from = list(merged_evidence.get("merged_from") or [])
    sources = []
    if merged.get("source"):
        sources.append(str(merged["source"]))
    for item in group:
        if item is primary:
            continue
        if item.get("source") and str(item["source"]) not in sources:
            sources.append(str(item["source"]))
        for source_name in item.get("sources") or []:
            if source_name and str(source_name) not in sources:
                sources.append(str(source_name))
        candidates = [dict(item.get("evidence") or {})]
        candidates.extend(dict(entry) for entry in (item.get("evidence") or {}).get("merged_from") or [])
        for entry in candidates:
            entry_key = (
                str(entry.get("source") or ""),
                str(entry.get("record_id") or ""),
                str(entry.get("link") or ""),
            )
            primary_key = (
                str(merged_evidence.get("source") or ""),
                str(merged_evidence.get("record_id") or ""),
                str(merged_evidence.get("link") or ""),
            )
            if entry_key == primary_key:
                continue
            if not any(
                (
                    str(existing.get("source") or ""),
                    str(existing.get("record_id") or ""),
                    str(existing.get("link") or ""),
                )
                == entry_key
                for existing in merged_from
            ):
                merged_from.append(entry)
    merged_keys = set(primary.get("_keys") or set())
    for item in group:
        merged_keys.update(item.get("_keys") or set())
    merged["_keys"] = merged_keys
    merged["dedupe_keys"] = sorted(merged_keys)
    merged["sources"] = sources
    merged_evidence["merged_from"] = merged_from
    merged["evidence"] = merged_evidence
    merged["evidence_label"] = _evidence_label(merged_evidence)
    if any(item.get("kind") == "test" for item in group):
        merged["kind"] = "test"
        merged["is_test"] = True
        merged["event_label"] = "test"
    return merged


def _dedupe_candidates(candidates: Iterable[dict[str, Any]]) -> tuple[list[dict[str, Any]], int]:
    items: list[dict[str, Any] | None] = []
    key_to_index: dict[str, int] = {}
    raw_count = 0
    for candidate in candidates:
        raw_count += 1
        matched = sorted({key_to_index[key] for key in candidate["_keys"] if key in key_to_index})
        if not matched:
            index = len(items)
            items.append(candidate)
            for key in candidate["_keys"]:
                key_to_index[key] = index
            continue
        group = [items[index] for index in matched if items[index] is not None]
        group.append(candidate)
        primary = max(group, key=lambda item: (item.get("importance", 0), item.get("_occurred") or datetime.min.replace(tzinfo=timezone.utc)))
        merged = _merge_group(group, primary)
        for index in matched:
            items[index] = None
        target_index = matched[0]
        items[target_index] = merged
        for key in merged["_keys"]:
            key_to_index[key] = target_index
    unique = [item for item in items if item is not None]
    return unique, raw_count


def _build_source_statuses(
    *,
    memora_events: Iterable[dict[str, Any]] | None,
    intelx_envelopes: Iterable[dict[str, Any]] | None,
    futuris_forecasts: Iterable[dict[str, Any]] | None,
    stratex_health: dict[str, Any] | None,
    agent_statuses: Iterable[Any] | None,
    source_errors: dict[str, str],
    memora_counts: dict[str, int],
    intelx_counts: dict[str, int],
    futuris_counts: dict[str, int],
    health_info: dict[str, Any],
    source_timings: dict[str, float] | None = None,
) -> list[dict[str, Any]]:
    statuses: list[dict[str, Any]] = []

    def add(key: str, *, status: str, count: int = 0, detail: str = "") -> None:
        statuses.append(
            {
                "key": key,
                "name": _SOURCE_LABELS.get(key, key),
                "status": status,
                "count": count,
                "detail": detail,
            }
        )

    if "memora" in source_errors:
        add("memora", status="error", detail=f"Unavailable: {source_errors['memora']}")
    elif memora_events is None:
        add("memora", status="not_checked", detail="Source not queried in this build.")
    else:
        raw = int(memora_counts.get("raw_in_window", 0))
        meaningful = (
            memora_counts.get("intelx_notice", 0)
            + memora_counts.get("forecast", 0)
            + memora_counts.get("paper_decision", 0)
            + memora_counts.get("other_event", 0)
        )
        detail = (
            f"{raw} raw events in window; {meaningful} meaningful ("
            f"{memora_counts.get('intelx_notice', 0)} IntelX notices, "
            f"{memora_counts.get('forecast', 0)} Futuris forecasts, "
            f"{memora_counts.get('paper_decision', 0)} Stratex decisions). "
            "Memory bookkeeping events are not shown as daily items."
        )
        add("memora", status="ok", count=meaningful, detail=detail)

    if "intelx" in source_errors:
        add("intelx", status="error", detail=f"Unavailable: {source_errors['intelx']}")
    elif intelx_envelopes is None:
        add("intelx", status="not_checked", detail="Direct watch outbox not queried in this build.")
    else:
        add(
            "intelx",
            status="ok",
            count=int(intelx_counts.get("in_window", 0)),
            detail=(
                f"{intelx_counts.get('raw_read', 0)} envelopes read from watch outbox; "
                f"{intelx_counts.get('in_window', 0)} in last 24h. "
                "IntelX notices forwarded to Memora are counted under Memora agent events."
            ),
        )

    if "futuris" in source_errors:
        add("futuris", status="error", detail=f"Unavailable: {source_errors['futuris']}")
    elif futuris_forecasts is None:
        add("futuris", status="not_checked", detail="Direct Futuris API not queried in this build.")
    else:
        add(
            "futuris",
            status="ok",
            count=int(futuris_counts.get("in_window", 0)),
            detail=(
                f"{futuris_counts.get('raw_read', 0)} forecasts read from /v1/forecasts; "
                f"{futuris_counts.get('in_window', 0)} active in last 24h."
            ),
        )

    if "stratex" in source_errors:
        add("stratex", status="error", detail=f"Unavailable: {source_errors['stratex']}")
    elif stratex_health is None:
        if memora_events is None or "memora" in source_errors:
            add(
                "stratex",
                status="not_checked",
                detail="Neither Memora paper decisions nor Stratex engine health were available in this build.",
            )
        else:
            decisions = memora_counts.get("paper_decision", 0)
            add(
                "stratex",
                status="partial",
                count=decisions,
                detail=(
                    f"{decisions} paper decision(s) read from Memora; Stratex engine health not checked in this build."
                ),
            )
    else:
        health_bits = [
            f"engine_status={stratex_health.get('engine_status')}",
            f"healthy={stratex_health.get('healthy')}",
            f"paper_runner_status={stratex_health.get('paper_runner_status')}",
            f"paper_runner_last_error={stratex_health.get('paper_runner_last_error')}",
            f"open_positions={stratex_health.get('open_positions')}",
        ]
        add(
            "stratex",
            status="ok",
            count=memora_counts.get("paper_decision", 0),
            detail=(
                f"{memora_counts.get('paper_decision', 0)} paper decision(s) read from Memora; "
                "engine health: " + ", ".join(health_bits) + "."
            ),
        )

    if "health" in source_errors:
        add("health", status="error", detail=f"Unavailable: {source_errors['health']}")
    elif agent_statuses is None:
        add("health", status="not_checked", detail="Agent health not queried in this build.")
    else:
        counts = health_info.get("counts") or {}
        count_text = ", ".join(f"{k}={v}" for k, v in sorted(counts.items())) or "no rows"
        add(
            "health",
            status="ok",
            count=int(health_info.get("total", 0)),
            detail=f"Fleet health check: {count_text}.",
        )

    for key in source_errors:
        if key not in _SOURCE_LABELS:
            add(key, status="error", detail=f"Unavailable: {source_errors[key]}")

    timings = source_timings or {}
    for source in statuses:
        key = str(source.get("key"))
        source["elapsed_ms"] = timings.get(key)
        if key in source_errors:
            source["reason"] = source_errors[key]
    return statuses


def _compose_text(result: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append(f"FRIDAY daily update - {result['generated_at_utc']} UTC")
    lines.append(f"Local time: {result['generated_at_ist']}")
    lines.append(
        f"Window: {result['window_start_utc']} to {result['window_end_utc']} UTC (last {WINDOW_HOURS} hours)"
    )
    quiet = result["quiet_hours"]
    if quiet["active"]:
        lines.append(
            f"Quiet hours: ACTIVE ({quiet['start_ist']}–{quiet['end_ist']} IST) - "
            "items are held and not delivered."
        )
    else:
        lines.append(
            f"Quiet hours: not active (quiet period is {quiet['start_ist']}–{quiet['end_ist']} IST)."
        )
    lines.append(f"Summary: {result['summary']}")
    lines.append(f"Collection status: {result['status']}")
    lines.append("Sources:")
    for source in result["sources"]:
        lines.append(f"- {source['name']}: {source['status']} - {source['detail']}")
    if result["items"]:
        lines.append(f"Top {len(result['items'])} ranked items:")
        for item in result["items"]:
            hold = " [held by quiet hours]" if item.get("held_for_quiet_hours") else ""
            lines.append(
                f"{item['rank']}. [{item['event_label']}] {item['title']} "
                f"(importance {item['importance']}){hold}"
            )
            lines.append(f"   Time: {item['occurred_at_utc']} UTC")
            if item.get("detail"):
                lines.append(f"   Detail: {item['detail']}")
            lines.append(f"   Why this rank: {item['rank_reason']}")
            lines.append(f"   Evidence: {item['evidence_label']}")
    else:
        lines.append("No items to show.")
    omitted = result["collected"]["omitted_items"]
    if omitted:
        lines.append(f"Not shown: {omitted} lower-ranked or over-quota items omitted.")
    lines.append("Delivery: no email, Slack, Telegram, or other outside message was sent.")
    return "\n".join(lines)


def build_daily_update(
    now: datetime | None = None,
    *,
    memora_events: Iterable[dict[str, Any]] | None = None,
    intelx_envelopes: Iterable[dict[str, Any]] | None = None,
    futuris_forecasts: Iterable[dict[str, Any]] | None = None,
    stratex_health: dict[str, Any] | None = None,
    agent_statuses: Iterable[Any] | None = None,
    source_errors: dict[str, str] | None = None,
    source_timings: dict[str, float] | None = None,
    memora_raw_total: int | None = None,
    max_items: int = DEFAULT_MAX_ITEMS,
    max_per_source: int = DEFAULT_MAX_PER_SOURCE,
) -> dict[str, Any]:
    """Build the read-only daily update from already-fetched real records."""
    now_utc = _utc(now or datetime.now(timezone.utc))
    start = now_utc - timedelta(hours=WINDOW_HOURS)
    errors = {str(k): str(v) for k, v in (source_errors or {}).items() if v}
    limit = max(1, min(int(max_items), MAX_ITEMS_HARD_LIMIT))
    per_family = max(1, int(max_per_source))

    memora_list = None if memora_events is None else list(memora_events)
    intelx_list = None if intelx_envelopes is None else list(intelx_envelopes)
    futuris_list = None if futuris_forecasts is None else list(futuris_forecasts)
    health_list = None if agent_statuses is None else list(agent_statuses)

    memora_items, memora_counts = _memora_items(memora_list, start, now_utc, raw_total=memora_raw_total)
    intelx_items, intelx_counts = _intelx_items(intelx_list, start, now_utc)
    futuris_items, futuris_counts = _futuris_items(futuris_list, start, now_utc)
    stratex_error_items = _stratex_errors(stratex_health, now_utc)
    health_items, health_info = _agent_health_items(health_list, now_utc)
    source_error_items = _source_error_items(errors, now_utc)

    candidates = (
        memora_items
        + intelx_items
        + futuris_items
        + stratex_error_items
        + health_items
        + source_error_items
    )
    unique_items, raw_count = _dedupe_candidates(candidates)
    unique_items.sort(
        key=lambda item: (
            -int(item.get("importance", 0)),
            -(item.get("_occurred") or start).timestamp(),
            str(item.get("id") or ""),
        )
    )

    selected: list[dict[str, Any]] = []
    family_counts: Counter[str] = Counter()
    for item in unique_items:
        if len(selected) >= limit:
            break
        family = str(item.get("family") or "other")
        if family_counts[family] >= per_family:
            continue
        family_counts[family] += 1
        selected.append(item)

    quiet_active = in_quiet_hours(now_utc)
    delivery_state = "held_quiet_hours" if quiet_active else "shown_read_only_not_sent"
    delivery_note = (
        "Quiet hours are active (22:00–07:00 IST). Items are held and not delivered."
        if quiet_active
        else "Quiet hours are not active. This route only shows the update; no push was sent."
    )
    sources = _build_source_statuses(
        memora_events=memora_list,
        intelx_envelopes=intelx_list,
        futuris_forecasts=futuris_list,
        stratex_health=stratex_health,
        agent_statuses=health_list,
        source_errors=errors,
        memora_counts=memora_counts,
        intelx_counts=intelx_counts,
        futuris_counts=futuris_counts,
        health_info=health_info,
        source_timings=source_timings,
    )
    if errors:
        overall_status = "degraded"
    elif any(source["status"] in {"partial", "not_checked"} for source in sources):
        overall_status = "partial"
    else:
        overall_status = "ok"

    out_items: list[dict[str, Any]] = []
    for index, item in enumerate(selected, start=1):
        public_item = {key: value for key, value in item.items() if not key.startswith("_")}
        public_item["rank"] = index
        public_item["held_for_quiet_hours"] = quiet_active
        public_item["delivery_state"] = delivery_state
        public_item["evidence_label"] = _evidence_label(public_item.get("evidence") or {})
        out_items.append(public_item)

    omitted = len(unique_items) - len(out_items)
    if len(unique_items) == 0:
        if errors:
            summary = (
                "Nothing confirmed happened in the last 24 hours. "
                "Some sources could not be checked."
            )
        else:
            summary = "Nothing important happened in the last 24 hours."
    else:
        summary = (
            f"{len(out_items)} ranked item(s) shown from {len(unique_items)} unique item(s) "
            "in the last 24 hours."
        )
        if omitted:
            summary += f" {omitted} lower-ranked or over-quota item(s) omitted."
        if errors:
            summary += " Some sources could not be checked."

    result: dict[str, Any] = {
        "status": overall_status,
        "generated_at_utc": iso_utc(now_utc),
        "generated_at_ist": iso_owner(now_utc),
        "window_start_utc": iso_utc(start),
        "window_end_utc": iso_utc(now_utc),
        "window_hours": WINDOW_HOURS,
        "summary": summary,
        "message": summary,
        "quiet_hours": {
            "start_ist": f"{QUIET_START_HOUR:02d}:00",
            "end_ist": f"{QUIET_END_HOUR:02d}:00",
            "active": quiet_active,
            "now_ist": iso_owner(now_utc),
        },
        "delivery": {
            "channel": "friday_route_only",
            "status": delivery_state,
            "quiet_hours_active": quiet_active,
            "held": quiet_active,
            "delivered": False,
            "note": delivery_note,
        },
        "decision_authority": False,
        "action_taken": False,
        "selection_rule": (
            f"Sort by importance (descending); show at most {limit} items with at most "
            f"{per_family} per source family so one source does not crowd out the rest."
        ),
        "collected": {
            "raw_candidates": raw_count,
            "unique_items": len(unique_items),
            "deduped_removed": max(0, raw_count - len(unique_items)),
            "shown_items": len(out_items),
            "omitted_items": omitted,
        },
        "sources": sources,
        "source_gaps": [
            {
                "source": key,
                "name": _SOURCE_LABELS.get(key, key),
                "reason": str(value),
                "elapsed_ms": (source_timings or {}).get(key),
            }
            for key, value in errors.items()
        ],
        "items": out_items,
    }
    result["text"] = _compose_text(result)
    return result


# ---------------------------------------------------------------------------
# Live collector (read-only; no outside delivery)
# ---------------------------------------------------------------------------


def _error_text(exc: BaseException) -> str:
    if isinstance(exc, urllib.error.HTTPError):
        return f"HTTP {exc.code}"
    if isinstance(exc, urllib.error.URLError):
        return f"URLError: {str(exc.reason)[:120]}"
    return f"{type(exc).__name__}: {str(exc)[:160]}"


def clear_daily_update_cache() -> None:
    """Drop the assembled-update cache (tests and forced rebuilds)."""
    _CACHE.clear()


def _cache_get(key: str) -> dict[str, Any] | None:
    entry = _CACHE.get(key)
    if entry is None:
        return None
    stored_at, value = entry
    if time.monotonic() - stored_at > CACHE_TTL_S:
        _CACHE.pop(key, None)
        return None
    return value


def _cache_put(key: str, value: dict[str, Any]) -> None:
    _CACHE[key] = (time.monotonic(), value)


def _http_get_json(url: str, headers: dict[str, str], timeout: float = 20.0) -> Any:
    """GET JSON, asking for gzip: the ingress compresses event feeds ~5x."""
    request_headers = dict(headers)
    request_headers.setdefault("Accept-Encoding", "gzip")
    request = urllib.request.Request(url, headers=request_headers, method="GET")
    with urllib.request.urlopen(request, timeout=timeout) as response:
        status = getattr(response, "status", 200)
        if status != 200:
            raise RuntimeError(f"HTTP {status}")
        body = response.read()
        encoding = (response.headers.get("Content-Encoding") or "").lower()
    if encoding in {"gzip", "x-gzip"}:
        body = gzip.decompress(body)
    return json.loads(body.decode("utf-8", "replace"))


def _service_headers(api_key: str, header_name: str = "X-API-Key") -> dict[str, str]:
    headers = {"Accept": "application/json"}
    if api_key:
        headers[header_name] = api_key
        headers["Authorization"] = f"Bearer {api_key}"
    return headers


def _base_url(env_name: str) -> str:
    value = (os.getenv(env_name) or "").strip().rstrip("/")
    if not value:
        raise RuntimeError(f"{env_name} is not set")
    return value


def _fetch_memora_events(
    start: datetime,
    end: datetime,
    meta: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    base = _base_url("FRIDAY_MEMORA_URL")
    api_key = (os.getenv("FRIDAY_MEMORA_API_KEY") or os.getenv("FRIDAY_API_KEY") or "").strip()
    if not api_key:
        raise RuntimeError("FRIDAY_MEMORA_API_KEY or FRIDAY_API_KEY is not set")
    headers = {
        "Accept": "application/json",
        "Authorization": f"Bearer {api_key}",
        "X-Agent-Name": "friday",
    }

    def page(
        after_id: int,
        limit: int = _MEMORA_PAGE_LIMIT,
        *,
        windowed: bool = True,
        include_counts: bool = False,
    ) -> dict[str, Any]:
        params: dict[str, Any] = {"after_id": after_id, "limit": limit}
        if windowed:
            params["created_after"] = iso_utc(start)
            params["created_before"] = iso_utc(end)
            # Memory bookkeeping events are never daily items; Memora counts them
            # for the evidence line but does not send them.
            params["exclude_types"] = sorted(_NOISY_MEMORA_TYPES)
            if include_counts:
                params["include_counts"] = "true"
        query = urllib.parse.urlencode(params, doseq=True)
        data = _http_get_json(f"{base}/v1/events?{query}", headers, timeout=15.0)
        if not isinstance(data, dict) or not isinstance(data.get("events"), list):
            raise RuntimeError("Memora returned an invalid event feed")
        return data

    def in_window(events: Iterable[Any]) -> list[dict[str, Any]]:
        found: list[dict[str, Any]] = []
        for event in events:
            if not isinstance(event, dict):
                continue
            created = parse_timestamp(event.get("created_at"))
            if created is not None and start <= created <= end:
                found.append(event)
        return found

    def collect_pages(start_after: int) -> list[dict[str, Any]]:
        found: list[dict[str, Any]] = []
        cursor = start_after
        for index in range(_MEMORA_MAX_PAGES):
            data = page(cursor, include_counts=(index == 0))
            if meta is not None and isinstance(data.get("total_in_window"), int):
                meta["raw_total"] = int(data["total_in_window"])
            found.extend(in_window(data["events"]))
            next_after = data.get("next_after_id", cursor)
            if not isinstance(next_after, int) or next_after <= cursor:
                break
            cursor = next_after
            if not data.get("has_more"):
                break
        return found

    # Fast path: one pass over the window, filtered by Memora itself, so the
    # whole scan is a few calls instead of ~13 id probes plus pages.
    global _MEMORA_WINDOW_SUPPORTED
    if _MEMORA_WINDOW_SUPPORTED:
        try:
            return collect_pages(0)
        except urllib.error.HTTPError as exc:
            if exc.code not in (400, 404, 422):
                raise
            # Older Memora build without the time window: use the id search.
            _MEMORA_WINDOW_SUPPORTED = False

    def first_after(after_id: int) -> dict[str, Any] | None:
        data = page(after_id, limit=1, windowed=False)
        event = data["events"][0] if data["events"] else None
        return event if isinstance(event, dict) else None

    def collect_from(start_after: int) -> list[dict[str, Any]]:
        found: list[dict[str, Any]] = []
        cursor = start_after
        for _ in range(60):
            data = page(cursor, windowed=False)
            found.extend(in_window(data["events"]))
            next_after = data.get("next_after_id", cursor)
            if not isinstance(next_after, int) or next_after <= cursor:
                break
            cursor = next_after
            if not data.get("has_more"):
                break
        return found

    # Fallback: use the consumer's recent event id as a high bound, binary-search
    # the first event inside the time window, then read forward only from there.
    max_id = 0
    try:
        cursor_query = urllib.parse.urlencode({"consumer_id": "friday-cloud"})
        cursor_data = _http_get_json(
            f"{base}/v1/events/cursor?{cursor_query}", headers, timeout=10.0
        )
        cursor_after = cursor_data.get("after_id") if isinstance(cursor_data, dict) else None
        if isinstance(cursor_after, int) and cursor_after > 0:
            max_id = cursor_after
            probe = page(cursor_after, windowed=False)
            probe_events = [ev for ev in probe["events"] if isinstance(ev, dict)]
            for event in probe_events:
                event_id = event.get("id")
                if isinstance(event_id, int) and event_id > max_id:
                    max_id = event_id
    except Exception:  # noqa: BLE001 - fall back to a full scan if cursor is unavailable
        max_id = 0

    if max_id <= 0:
        return collect_from(0)

    lo, hi = 0, max_id + 1
    while lo < hi:
        mid = (lo + hi) // 2
        try:
            event = first_after(mid)
        except Exception:  # noqa: BLE001 - fall back to the safe full scan
            return collect_from(0)
        created = parse_timestamp(event.get("created_at")) if event else None
        if event is None or created is None or created >= start:
            hi = mid
        else:
            lo = mid + 1
    return collect_from(max(0, lo - 1))


def _fetch_intelx_envelopes(start: datetime, end: datetime) -> list[dict[str, Any]]:
    base = _base_url("FRIDAY_INTELX_URL")
    api_key = (os.getenv("FRIDAY_INTELX_API_KEY") or os.getenv("FRIDAY_API_KEY") or "").strip()
    data = _http_get_json(f"{base}/v1/watches/outbox", _service_headers(api_key), timeout=20.0)
    if isinstance(data, dict) and isinstance(data.get("envelopes"), list):
        envelopes = data["envelopes"]
    elif isinstance(data, list):
        envelopes = data
    else:
        raise RuntimeError("IntelX outbox returned an invalid payload")
    filtered: list[dict[str, Any]] = []
    for envelope in envelopes:
        if not isinstance(envelope, dict):
            continue
        occurred = parse_timestamp(envelope.get("published_at")) or parse_timestamp(envelope.get("fired_at"))
        if occurred is not None and start <= occurred <= end:
            filtered.append(envelope)
    return filtered


def _fetch_futuris_forecasts(start: datetime, end: datetime) -> list[dict[str, Any]]:
    base = _base_url("FRIDAY_FUTURIS_URL")
    api_key = (os.getenv("FRIDAY_FUTURIS_API_KEY") or "").strip()
    query = urllib.parse.urlencode({"limit": 200, "as_of_after": start.isoformat()})
    data = _http_get_json(f"{base}/v1/forecasts?{query}", _service_headers(api_key), timeout=20.0)
    if not isinstance(data, list):
        raise RuntimeError("Futuris /v1/forecasts returned an invalid payload")
    filtered: list[dict[str, Any]] = []
    for forecast in data:
        if not isinstance(forecast, dict):
            continue
        occurred = parse_timestamp(forecast.get("as_of")) or parse_timestamp(forecast.get("created_at"))
        if occurred is not None and start <= occurred <= end:
            filtered.append(forecast)
    return filtered


def _fetch_stratex_health() -> dict[str, Any]:
    base = _base_url("FRIDAY_STRATEX_URL")
    api_key = (os.getenv("FRIDAY_STRATEX_API_KEY") or "").strip()
    data = _http_get_json(f"{base}/api/engine-health", _service_headers(api_key), timeout=20.0)
    if not isinstance(data, dict):
        raise RuntimeError("Stratex /api/engine-health returned an invalid payload")
    return data


def _collect_sync_sources(
    start: datetime,
    end: datetime,
    errors: dict[str, str],
    timings: dict[str, float] | None = None,
    *,
    deadline_s: float = SOURCE_TIMEOUT_S,
) -> dict[str, Any]:
    """Fetch independent sources concurrently under one hard time budget."""
    timings = timings if timings is not None else {}
    deadline = time.perf_counter() + deadline_s

    def run(key: str, fn: Any) -> Any:
        started = time.perf_counter()
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001 - each source fails independently
            errors[key] = _error_text(exc)
            return None
        finally:
            timings[key] = round((time.perf_counter() - started) * 1000, 1)

    memora_meta: dict[str, Any] = {}
    pool = ThreadPoolExecutor(max_workers=4)
    try:
        futures = {
            "memora": pool.submit(run, "memora", lambda: _fetch_memora_events(start, end, memora_meta)),
            "intelx": pool.submit(run, "intelx", lambda: _fetch_intelx_envelopes(start, end)),
            "futuris": pool.submit(run, "futuris", lambda: _fetch_futuris_forecasts(start, end)),
            "stratex": pool.submit(run, "stratex", _fetch_stratex_health),
        }
        results: dict[str, Any] = {}
        for key, future in futures.items():
            remaining = max(0.1, deadline - time.perf_counter())
            try:
                results[key] = future.result(timeout=remaining)
            except FuturesTimeoutError:
                errors.setdefault(key, f"timeout after {deadline_s:.0f}s")
                timings.setdefault(key, round(deadline_s * 1000, 1))
                results[key] = None
            except Exception as exc:  # noqa: BLE001 - reported as a gap, never hidden
                errors.setdefault(key, _error_text(exc))
                results[key] = None
        results["memora_raw_total"] = memora_meta.get("raw_total")
        return results
    finally:
        pool.shutdown(wait=False, cancel_futures=True)


async def _collect_health(
    errors: dict[str, str],
    timings: dict[str, float],
    deadline: float,
) -> list[dict[str, Any]] | None:
    """Fleet health runs beside the other sources, inside the same budget."""
    started = time.perf_counter()
    budget = max(1.0, min(15.0, deadline - started))
    try:
        from friday.ecosystem.fleet_client import fleet_client

        raw_statuses = await asyncio.wait_for(
            fleet_client.get_all_statuses(), timeout=budget
        )
        return [_as_status_dict(status) for status in (raw_statuses or [])]
    except (asyncio.TimeoutError, TimeoutError):
        errors["health"] = f"timeout after {budget:.0f}s"
        return None
    except Exception as exc:  # noqa: BLE001 - health fetch failure is reported, not hidden
        errors["health"] = _error_text(exc)
        return None
    finally:
        timings["health"] = round((time.perf_counter() - started) * 1000, 1)


async def collect_daily_update(
    now: datetime | None = None,
    *,
    max_items: int = DEFAULT_MAX_ITEMS,
    use_cache: bool = True,
) -> dict[str, Any]:
    """Fetch real sources, then build the daily update. Never sends a message."""
    started = time.perf_counter()
    cache_key = f"daily:{int(max_items)}"
    # An explicit ``now`` means the caller wants a build for that moment.
    use_cache = bool(use_cache) and now is None
    if use_cache:
        cached = _cache_get(cache_key)
        if cached is not None:
            hit = dict(cached)
            hit["cache_hit"] = True
            hit["total_ms"] = round((time.perf_counter() - started) * 1000, 1)
            return hit

    fetch_now = _utc(now or datetime.now(timezone.utc))
    start = fetch_now - timedelta(hours=WINDOW_HOURS)
    errors: dict[str, str] = {}
    timings: dict[str, float] = {}
    deadline = time.perf_counter() + COLLECT_DEADLINE_S

    sync_task = asyncio.create_task(
        asyncio.to_thread(_collect_sync_sources, start, fetch_now, errors, timings)
    )
    health_task = asyncio.create_task(_collect_health(errors, timings, deadline))
    sync_result, agent_statuses = await asyncio.gather(
        sync_task, health_task, return_exceptions=True
    )
    if isinstance(sync_result, dict):
        sync_data = sync_result
    else:
        sync_data = {}
        if isinstance(sync_result, BaseException):
            errors.setdefault("memora", _error_text(sync_result))
    if isinstance(agent_statuses, BaseException):
        errors.setdefault("health", _error_text(agent_statuses))
        agent_statuses = None

    # Timestamp the built update after collection so health checks never appear
    # to have happened in the future relative to generated_at_utc.
    build_now = _utc(now) if now is not None else _utc(datetime.now(timezone.utc))
    result = build_daily_update(
        build_now,
        memora_events=sync_data.get("memora"),
        intelx_envelopes=sync_data.get("intelx"),
        futuris_forecasts=sync_data.get("futuris"),
        stratex_health=sync_data.get("stratex"),
        agent_statuses=agent_statuses,
        source_errors=errors,
        source_timings=timings,
        memora_raw_total=sync_data.get("memora_raw_total"),
        max_items=max_items,
    )
    result["cache_hit"] = False
    result["total_ms"] = round((time.perf_counter() - started) * 1000, 1)
    if use_cache:
        _cache_put(cache_key, result)
    return result
