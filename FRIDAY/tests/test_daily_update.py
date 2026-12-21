"""Stage 6 tests: ranked, deduped, evidence-labelled, quiet-hours daily update."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

pytestmark = [pytest.mark.unit]

from friday.proactive import daily_update as du

UTC = timezone.utc
OUTSIDE_QUIET = datetime(2026, 12, 20, 10, 0, tzinfo=UTC)  # 15:30 IST
INSIDE_QUIET = datetime(2026, 12, 20, 17, 30, tzinfo=UTC)  # 23:00 IST


def _memora(event_type: str, created_at: str, payload=None, event_id="evt-1"):
    return {
        "id": 1,
        "event_id": event_id,
        "event_type": event_type,
        "created_at": created_at,
        "payload": payload or {},
    }


def _forecast(forecast_id: str, target: str = "friday:fleet:forecast_demand_24h", **extra):
    return {
        "forecast_id": forecast_id,
        "target": target,
        "prediction": 384.0,
        "range": {"lower": 249.49, "upper": 518.51},
        "probability": 0.96,
        "confidence": "low",
        "status": "active",
        "as_of": "2026-12-20T09:00:00Z",
        "model": "naive@v1",
        **extra,
    }


def _all_sources_empty(**overrides):
    kwargs = {
        "memora_events": [],
        "intelx_envelopes": [],
        "futuris_forecasts": [],
        "stratex_health": {"engine_status": "ONLINE", "healthy": True, "paper_runner_status": "RUNNING", "paper_runner_last_error": None},
        "agent_statuses": [{"name": "Futuris", "status": "ONLINE"}],
    }
    kwargs.update(overrides)
    return du.build_daily_update(OUTSIDE_QUIET, **kwargs)


def test_ranking_orders_by_importance_with_reasons():
    result = du.build_daily_update(
        OUTSIDE_QUIET,
        memora_events=[
            _memora("intelx.news", "2026-12-20T08:00:00", {
                "signal_id": "news-1",
                "headline": "New feed items collected by IntelX; claims have not been independently verified.\n- A headline",
                "summary": "A feed summary",
                "published_at": "2026-12-20T08:00:00Z",
                "source_url": "https://example.test/story-1",
                "relevance": {"category": "crypto_trading", "confidence": 0.5},
            }, event_id="evt-news-1"),
            _memora("stratex.decision", "2026-12-20T08:10:00", {
                "decision_id": "dec-1",
                "action": "watch",
                "paper_only": True,
                "policy_reason": "ALLOWED_FUTURES",
                "decided_at": "2026-12-20T08:10:00Z",
            }, event_id="evt-dec-1"),
        ],
        futuris_forecasts=[_forecast("fc-1")],
        stratex_health={
            "engine_status": "ONLINE",
            "healthy": True,
            "paper_runner_status": "RUNNING",
            "paper_runner_last_error": None,
        },
        agent_statuses=[
            {"name": "Futuris", "status": "ONLINE", "last_checked": "2026-12-20T09:59:00+00:00"},
            {"name": "Sentinel", "status": "UNREACHABLE", "last_checked": "2026-12-20T09:59:00+00:00"},
        ],
        max_items=10,
        max_per_source=10,
    )
    items = result["items"]
    assert len(items) >= 4
    assert [item["rank"] for item in items] == list(range(1, len(items) + 1))
    importances = [item["importance"] for item in items]
    assert importances == sorted(importances, reverse=True)
    assert items[0]["category"] == "agent_health"
    assert "UNREACHABLE" in items[0]["rank_reason"]
    assert all(item["rank_reason"] for item in items)
    assert result["selection_rule"]


def test_dedupe_merges_same_event_across_sources():
    result = du.build_daily_update(
        OUTSIDE_QUIET,
        memora_events=[
            _memora("futuris.forecast", "2026-12-20T08:00:00", {
                "source_agent": "futuris",
                "forecast_id": "fc-dupe",
                "target": "friday:fleet:forecast_demand_24h",
                "as_of": "2026-12-20T08:00:00Z",
                "status": "active",
                "confidence": "low",
                "prediction": 10,
            }, event_id="evt-fc"),
            _memora("intelx.news", "2026-12-20T08:05:00", {
                "signal_id": "news-dupe",
                "headline": "Dupe notice",
                "summary": "Same notice",
                "published_at": "2026-12-20T08:05:00Z",
                "source_url": "https://example.test/dup",
                "relevance": {"category": "world_events", "confidence": 0.5},
            }, event_id="evt-news"),
        ],
        futuris_forecasts=[
            _forecast("fc-dupe", as_of="2026-12-20T08:00:00Z"),
        ],
        intelx_envelopes=[
            {
                "dedupe_key": "outbox-dupe",
                "watch_id": "watch-1",
                "title": "Dupe notice",
                "summary": "Same notice",
                "published_at": "2026-12-20T08:05:00Z",
                "score": 3,
                "url": "https://example.test/dup",
            }
        ],
        stratex_health={"engine_status": "ONLINE", "healthy": True, "paper_runner_status": "RUNNING"},
        agent_statuses=[{"name": "Futuris", "status": "ONLINE"}],
        max_items=10,
        max_per_source=10,
    )
    forecast_items = [i for i in result["items"] if i["category"] == "forecast"]
    notice_items = [i for i in result["items"] if i["category"] == "intelx_notice"]
    assert len(forecast_items) == 1
    assert len(notice_items) == 1
    assert "Memora event (futuris.forecast)" in forecast_items[0]["sources"]
    assert "Futuris API (/v1/forecasts)" in forecast_items[0]["sources"]
    assert forecast_items[0]["evidence"]["merged_from"]
    assert "Memora event (intelx.news)" in notice_items[0]["sources"]
    assert "IntelX watch outbox (/v1/watches/outbox)" in notice_items[0]["sources"]
    assert result["collected"]["deduped_removed"] == 2
    ids = [item["id"] for item in result["items"]]
    assert len(ids) == len(set(ids))


def test_quiet_hours_boundaries_and_hold_flag():
    # 21:59 IST = 16:29 UTC; 22:00 IST = 16:30 UTC; 06:59 IST = 01:29 UTC; 07:00 IST = 01:30 UTC
    assert du.in_quiet_hours(datetime(2026, 12, 20, 16, 29, tzinfo=UTC)) is False
    assert du.in_quiet_hours(datetime(2026, 12, 20, 16, 30, tzinfo=UTC)) is True
    assert du.in_quiet_hours(datetime(2026, 12, 21, 1, 29, tzinfo=UTC)) is True
    assert du.in_quiet_hours(datetime(2026, 12, 21, 1, 30, tzinfo=UTC)) is False

    held = du.build_daily_update(
        INSIDE_QUIET,
        memora_events=[_memora("intelx.news", "2026-12-20T17:00:00", {
            "signal_id": "news-q",
            "headline": "Quiet hour notice",
            "published_at": "2026-12-20T17:00:00Z",
            "source_url": "https://example.test/q",
        }, event_id="evt-q")],
        intelx_envelopes=[],
        futuris_forecasts=[],
        stratex_health={"engine_status": "ONLINE", "healthy": True, "paper_runner_status": "RUNNING"},
        agent_statuses=[{"name": "Futuris", "status": "ONLINE"}],
    )
    assert held["quiet_hours"]["active"] is True
    assert held["delivery"]["held"] is True
    assert held["delivery"]["delivered"] is False
    assert held["delivery"]["status"] == "held_quiet_hours"
    assert held["items"] and held["items"][0]["held_for_quiet_hours"] is True
    assert "held" in held["text"].lower()
    assert "22:00–07:00 IST" in held["text"]

    shown = du.build_daily_update(
        OUTSIDE_QUIET,
        memora_events=[],
        intelx_envelopes=[],
        futuris_forecasts=[],
        stratex_health={"engine_status": "ONLINE", "healthy": True, "paper_runner_status": "RUNNING"},
        agent_statuses=[{"name": "Futuris", "status": "ONLINE"}],
    )
    assert shown["quiet_hours"]["active"] is False
    assert shown["delivery"]["held"] is False
    assert shown["delivery"]["delivered"] is False
    assert shown["delivery"]["status"] == "shown_read_only_not_sent"


def test_evidence_labels_real_and_test_events():
    result = du.build_daily_update(
        OUTSIDE_QUIET,
        memora_events=[
            _memora("intelx.news", "2026-12-20T08:00:00", {
                "signal_id": "news-real",
                "headline": "Real notice",
                "published_at": "2026-12-20T08:00:00Z",
                "source_url": "https://example.test/real",
                "relevance": {"category": "crypto_trading", "confidence": 0.5},
            }, event_id="evt-real"),
            _memora("intelx.news", "2026-12-20T08:05:00", {
                "signal_id": "news-test",
                "headline": "[test] Synthetic notice",
                "published_at": "2026-12-20T08:05:00Z",
                "source_url": "https://example.test/test",
                "is_test": True,
                "relevance": {"category": "crypto_trading", "confidence": 0.5},
            }, event_id="evt-test"),
        ],
        intelx_envelopes=[],
        futuris_forecasts=[],
        stratex_health={
            "engine_status": "ONLINE",
            "healthy": True,
            "paper_runner_status": "RUNNING",
            "paper_runner_last_error": "paper loop failed",
        },
        agent_statuses=[{"name": "Futuris", "status": "ONLINE"}],
        max_items=10,
        max_per_source=10,
    )
    by_id = {item["id"]: item for item in result["items"]}
    assert by_id["memora:intelx:news-real"]["kind"] == "real_event"
    assert by_id["memora:intelx:news-real"]["event_label"] == "real event"
    assert by_id["memora:intelx:news-test"]["kind"] == "test"
    assert by_id["memora:intelx:news-test"]["is_test"] is True
    assert by_id["memora:intelx:news-test"]["event_label"] == "test"
    assert "[test]" in result["text"]
    assert "[real event]" in result["text"]
    for item in result["items"]:
        assert item["evidence"]["agent"]
        assert item["evidence"]["source"]
        assert item["evidence"].get("record_id") or item["evidence"].get("link")
        assert item["evidence_label"]
        assert "record=" in item["evidence_label"]
    stratex_error = by_id["stratex:health:paper_runner_last_error"]
    assert stratex_error["category"] == "stratex_error"
    assert stratex_error["evidence"]["source"] == "Stratex API (/api/engine-health)"
    assert "/api/engine-health" in stratex_error["evidence_label"]


def test_quiet_day_says_nothing_important_happened():
    result = _all_sources_empty()
    assert result["items"] == []
    assert result["summary"] == "Nothing important happened in the last 24 hours."
    assert result["message"] == "Nothing important happened in the last 24 hours."
    assert "Nothing important happened in the last 24 hours." in result["text"]
    assert result["delivery"]["delivered"] is False
    assert result["action_taken"] is False
    assert result["decision_authority"] is False


def test_source_failure_is_reported_and_not_faked_as_success():
    result = du.build_daily_update(
        OUTSIDE_QUIET,
        memora_events=None,
        intelx_envelopes=[],
        futuris_forecasts=[],
        stratex_health={"engine_status": "ONLINE", "healthy": True, "paper_runner_status": "RUNNING"},
        agent_statuses=[{"name": "Futuris", "status": "ONLINE"}],
        source_errors={"memora": "HTTPError: HTTP Error 503"},
    )
    assert result["status"] == "degraded"
    assert result["delivery"]["delivered"] is False
    assert result["action_taken"] is False
    memora_source = [s for s in result["sources"] if s["key"] == "memora"][0]
    assert memora_source["status"] == "error"
    assert "503" in memora_source["detail"]
    error_items = [i for i in result["items"] if i["category"] == "source_error"]
    assert error_items
    assert error_items[0]["kind"] == "real_event"
    assert "source_error:memora" in error_items[0]["evidence_label"]
    assert "could not be checked" in result["summary"]
    assert "Nothing important happened" not in result["summary"]
    assert "Some sources could not be checked" in result["text"]
    assert "not a success" in result["text"].lower()
    assert "delivered: true" not in result["text"].lower()


def test_insufficient_evidence_does_not_invent_items():
    result = du.build_daily_update(
        OUTSIDE_QUIET,
        memora_events=None,
        intelx_envelopes=None,
        futuris_forecasts=None,
        stratex_health=None,
        agent_statuses=None,
    )
    assert result["items"] == []
    assert result["status"] == "partial"
    assert all(source["status"] == "not_checked" for source in result["sources"])
    assert result["delivery"]["delivered"] is False
    assert "Nothing important happened" in result["summary"]


def test_stratex_unhealthy_engine_and_health_degraded_are_evidence_labelled():
    result = du.build_daily_update(
        OUTSIDE_QUIET,
        memora_events=[],
        intelx_envelopes=[],
        futuris_forecasts=[],
        stratex_health={
            "engine_status": "OFFLINE",
            "healthy": False,
            "paper_runner_status": "ERROR",
            "paper_runner_last_error": "connection refused",
        },
        agent_statuses=[
            {"name": "Futuris", "status": "ONLINE"},
            {"name": "VyralX", "status": "DEGRADED"},
        ],
        max_items=20,
        max_per_source=20,
    )
    categories = [item["category"] for item in result["items"]]
    assert "stratex_error" in categories
    assert "agent_health" in categories
    for item in result["items"]:
        assert item["evidence_label"]
        assert item["importance"] > 0
        assert item["rank_reason"]
    degraded = [i for i in result["items"] if i["id"] == "health:vyralx:degraded"]
    assert degraded and "DEGRADED" in degraded[0]["rank_reason"]
    assert result["status"] == "ok"


# ---------------------------------------------------------------------------
# New tests: concurrency, timeout-as-gap, cache hit
# ---------------------------------------------------------------------------

import time as _time


def test_slow_source_does_not_block_others(monkeypatch):
    """A slow source must not delay the others beyond its own timeout."""
    import friday.proactive.daily_update as du

    def slow_memora(start, end):
        _time.sleep(5.0)
        return []

    monkeypatch.setattr(du, "_fetch_memora_events", slow_memora)
    monkeypatch.setattr(du, "_fetch_intelx_envelopes", lambda s, e: [])
    monkeypatch.setattr(du, "_fetch_futuris_forecasts", lambda s, e: [])
    monkeypatch.setattr(du, "_fetch_stratex_health", lambda: {"engine_status": "ONLINE", "healthy": True, "paper_runner_status": "RUNNING"})

    # Shrink per-source timeout so the test runs fast.
    monkeypatch.setattr(du, "PER_SOURCE_TIMEOUT_S", 0.5)

    t0 = _time.monotonic()
    result = __import__("asyncio").run(du.collect_daily_update(now=OUTSIDE_QUIET, max_items=5, cache_ttl=0))
    elapsed = _time.monotonic() - t0

    # Should finish in roughly one timeout, not 5 seconds.
    assert elapsed < 2.0, f"collect took {elapsed:.2f}s, expected <2s"
    memora_src = [s for s in result["sources"] if s["key"] == "memora"][0]
    assert memora_src["status"] == "error"
    assert "timeout" in memora_src["detail"].lower() or "Timeout" in memora_src["detail"]
    assert memora_src.get("elapsed_ms") is not None
    # Other sources still ok.
    intelx_src = [s for s in result["sources"] if s["key"] == "intelx"][0]
    assert intelx_src["status"] == "ok"


def test_timeout_becomes_gap_with_reason(monkeypatch):
    """A timed-out source shows up as a source gap with name, reason, elapsed."""
    import friday.proactive.daily_update as du
    import asyncio

    def slow_intelx(start, end):
        _time.sleep(5.0)
        return []

    monkeypatch.setattr(du, "_fetch_memora_events", lambda s, e: [])
    monkeypatch.setattr(du, "_fetch_intelx_envelopes", slow_intelx)
    monkeypatch.setattr(du, "_fetch_futuris_forecasts", lambda s, e: [])
    monkeypatch.setattr(du, "_fetch_stratex_health", lambda: {"engine_status": "ONLINE", "healthy": True, "paper_runner_status": "RUNNING"})
    monkeypatch.setattr(du, "PER_SOURCE_TIMEOUT_S", 0.5)

    result = asyncio.run(du.collect_daily_update(now=OUTSIDE_QUIET, max_items=5, cache_ttl=0))

    assert result["cache_hit"] is False
    assert result["total_ms"] is not None
    intelx_src = [s for s in result["sources"] if s["key"] == "intelx"][0]
    assert intelx_src["status"] == "error"
    assert intelx_src.get("elapsed_ms") is not None
    # source_gaps contains the gap.
    gaps = result.get("source_gaps") or []
    gap_names = [g.get("name") for g in gaps]
    assert "IntelX notices" in gap_names or "intelx" in [str(g.get("name", "")).lower() for g in gaps]
    gap = [g for g in gaps if "intelx" in str(g.get("name", "")).lower() or "IntelX" in str(g.get("name", ""))][0]
    assert gap.get("reason")
    assert gap.get("elapsed_ms") is not None


def test_cache_hit_path(monkeypatch):
    """Second call within TTL returns cached result with cache_hit=True."""
    import friday.proactive.daily_update as du
    import asyncio

    monkeypatch.setattr(du, "_fetch_memora_events", lambda s, e: [])
    monkeypatch.setattr(du, "_fetch_intelx_envelopes", lambda s, e: [])
    monkeypatch.setattr(du, "_fetch_futuris_forecasts", lambda s, e: [])
    monkeypatch.setattr(du, "_fetch_stratex_health", lambda: {"engine_status": "ONLINE", "healthy": True, "paper_runner_status": "RUNNING"})

    # Clear cache.
    du._DAILY_UPDATE_CACHE.clear()

    r1 = asyncio.run(du.collect_daily_update(now=OUTSIDE_QUIET, max_items=5, cache_ttl=60))
    assert r1["cache_hit"] is False

    r2 = asyncio.run(du.collect_daily_update(now=OUTSIDE_QUIET, max_items=5, cache_ttl=60))
    assert r2["cache_hit"] is True
    assert r2["total_ms"] is not None
