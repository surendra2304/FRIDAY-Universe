"""Tests for the IG wiring of the standing feeds (package item X-07).

HeadlineWatch (TASK-IG-INT-01) and AiRadar (TASK-IG2-INT-05) shipped as
libraries with no production consumer. These tests exercise the actual
consumer paths added by the wiring — the /api/v1/feeds routes over the
shared feed_service instances, the lifespan scheduler hooks, and the
StrateX delivery subscriber — not just the libraries. Hermetic: all
network fetches are fakes.
"""

from __future__ import annotations

import asyncio
from dataclasses import replace
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest
from httpx import ASGITransport, AsyncClient

from intelx.app.factory import create_app
from intelx.ingestion import feed_service
from intelx.ingestion.ai_radar import TrendingTopic
from intelx.ingestion.headline_watch import (
    DEFAULT_SOURCES,
    Headline,
    HeadlineSource,
    HeadlineWatch,
    ImpactAssessment,
)
from intelx.integrations.stratex_context import StratexConnector

UTC = timezone.utc

RSS_FIXTURE = """<?xml version="1.0"?>
<rss version="2.0"><channel>
<title>Test Wire</title>
<item><title>FinancialJuice: Fed cuts rates by 25bp in emergency meeting</title>
<link>https://example.com/fed</link><pubDate>Mon, 16 Nov 2026 10:00:00 GMT</pubDate></item>
<item><title>Local bakery wins regional bread award</title>
<link>https://example.com/bakery</link><pubDate>Mon, 16 Nov 2026 09:00:00 GMT</pubDate></item>
</channel></rss>"""

SRC = HeadlineSource(source_id="t_rss", name="Test RSS", kind="rss", url="https://example.com/feed")


@pytest.fixture(autouse=True)
def _reset_feed_singletons(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(feed_service, "_headline_watch", None)
    monkeypatch.setattr(feed_service, "_ai_radar", None)
    monkeypatch.setattr(feed_service, "_delivery_attached", False)


async def _fake_fetch(url: str) -> str:
    return RSS_FIXTURE


def _client() -> AsyncClient:
    app = create_app()
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


# ---------------------------------------------------------------------------
# X-02: First Squawk registration
# ---------------------------------------------------------------------------


def test_first_squawk_registered_inactive_with_reason() -> None:
    by_id = {s.source_id: s for s in DEFAULT_SOURCES}
    squawk = by_id["first_squawk_x"]
    assert squawk.kind == "x_account"
    assert squawk.handle == "FirstSquawk"
    # No keyless X feed exists; the source registers inactive and honest,
    # exactly like the three accounts named in the original video.
    assert squawk.active is False
    assert squawk.unavailable_reason
    # The accounts the baseline under-enumerated stay registered.
    assert by_id["unusual_whales_x"].handle == "unusual_whales"
    assert by_id["financialjuice_x"].handle == "financialjuice"
    assert by_id["deltaone_x"].handle == "Deltaone"


# ---------------------------------------------------------------------------
# TASK-INT-045: First Squawk free-route verdict
# ---------------------------------------------------------------------------


def test_first_squawk_no_free_route_verdict() -> None:
    """The INT-045 verdict is recorded on the source, not just in a doc.

    Probed first-hand 2026-11-25 (evidence doc
    docs/collaboration/TASK-INT-045.md): no free route carries First Squawk
    headlines — no site feed, dead blog RSS, paid-only products, no official
    Telegram channel, dead X mirrors, paid-only X API. The source stays
    registered inactive with the dated verdict as its reason, so the watch
    reports WHY it is unavailable and never invents its headlines.
    """
    from intelx.ingestion.headline_watch import FIRST_SQUAWK_NO_FREE_ROUTE

    by_id = {s.source_id: s for s in DEFAULT_SOURCES}
    squawk = by_id["first_squawk_x"]
    assert squawk.active is False
    assert squawk.kind == "x_account"
    assert squawk.handle == "FirstSquawk"
    assert squawk.unavailable_reason == FIRST_SQUAWK_NO_FREE_ROUTE
    # The verdict names the probe date and every route that was checked.
    assert "2026-11-25" in squawk.unavailable_reason
    assert "TASK-INT-045" in squawk.unavailable_reason
    for route in (
        "firstsquawk.com",
        "blog/feed",
        "2019-03-28",
        "Telegram",
        "FAKE",
        "nitter",
        "xcancel",
        "X API",
        "TASK-INT-045.md",
    ):
        assert route in squawk.unavailable_reason, route


def test_first_squawk_stays_out_of_active_polls() -> None:
    """An inactive source never yields headlines, even with a fake fetch."""
    watch = HeadlineWatch(fetch_text=_fake_fetch)
    fresh = asyncio.run(watch.poll_once())
    assert all(h.source_id != "first_squawk_x" for h in fresh)
    assert watch.status["first_squawk_x"].active is False


# ---------------------------------------------------------------------------
# Consumer path: /api/v1/feeds routes over the shared instances
# ---------------------------------------------------------------------------


async def test_headline_routes_serve_the_shared_watch(monkeypatch: pytest.MonkeyPatch) -> None:
    watch = HeadlineWatch(sources=[SRC], fetch_text=_fake_fetch)
    monkeypatch.setattr(feed_service, "_headline_watch", watch)

    async with _client() as client:
        poll = await client.post("/api/v1/feeds/headlines/poll")
        assert poll.status_code == 200
        assert poll.json()["new"] == 2

        feed = await client.get("/api/v1/feeds/headlines")
        assert feed.status_code == 200
        titles = [h["title"] for h in feed.json()["headlines"]]
        assert any("Fed cuts rates" in t for t in titles)

        # The impact floor is honoured by the consumer query: only the
        # market-moving headline survives a high floor.
        floored = await client.get("/api/v1/feeds/headlines", params={"min_score": 90})
        assert floored.json()["count"] == 1
        assert "Fed cuts rates" in floored.json()["headlines"][0]["title"]

        sources = await client.get("/api/v1/feeds/headlines/sources")
        assert sources.status_code == 200
        report = {s["source_id"]: s for s in sources.json()["sources"]}
        assert report["t_rss"]["headlines_new"] == 2


async def test_ai_radar_route_returns_digest(monkeypatch: pytest.MonkeyPatch) -> None:
    from intelx.ingestion.ai_radar import AiRadar

    radar = AiRadar(fetch_text=_fake_fetch)
    monkeypatch.setattr(feed_service, "_ai_radar", radar)

    async with _client() as client:
        resp = await client.get("/api/v1/feeds/ai-radar")
        assert resp.status_code == 200
        body = resp.json()
        assert "trending" in body and "source_status" in body
        status_ids = {s["source_id"] for s in body["source_status"]}
        assert "arxiv_cs_ai" in status_ids

        poll = await client.post("/api/v1/feeds/ai-radar/poll")
        assert poll.status_code == 200
        # Every radar source is fed the same 2-item fixture; fingerprints
        # are per-source, so all of them land as new buffer items.
        assert poll.json()["new_items"] >= 2
        assert poll.json()["digest"]["items_buffered"] == poll.json()["new_items"]


# ---------------------------------------------------------------------------
# Consumer path: lifespan scheduler hooks drive the shared instances
# ---------------------------------------------------------------------------


async def test_headline_hook_polls_and_stops(monkeypatch: pytest.MonkeyPatch) -> None:
    from intelx.app import lifespan as lifespan_mod

    notify_flags: list[bool] = []

    class _CountingWatch:
        async def poll_once(self, *, notify_subscribers: bool = True) -> list:
            notify_flags.append(notify_subscribers)
            return []

    monkeypatch.setattr(feed_service, "get_headline_watch", lambda: _CountingWatch())
    monkeypatch.setattr(
        lifespan_mod,
        "get_settings",
        lambda: SimpleNamespace(HEADLINE_WATCH_INTERVAL_S=0.01, AI_RADAR_INTERVAL_S=0.01),
    )

    hook = lifespan_mod.HeadlineWatchHook()
    await hook.start()
    await asyncio.sleep(0.055)
    await hook.stop()
    await hook.stop()  # stop is idempotent
    assert len(notify_flags) >= 2
    assert notify_flags[0] is False
    assert all(notify_flags[1:])


async def test_headline_startup_warmup_buffers_current_feed_without_delivery() -> None:
    feeds = {SRC.url: RSS_FIXTURE}

    async def fetch(url: str) -> str:
        return feeds[url]

    watch = HeadlineWatch(sources=[SRC], fetch_text=fetch)
    delivered: list[list[Headline]] = []
    watch.subscribe(lambda batch: delivered.append(batch))

    warm = await watch.poll_once(notify_subscribers=False)
    assert len(warm) == 2
    assert delivered == []
    assert len(watch.latest(limit=10)) == 2

    feeds[SRC.url] = RSS_FIXTURE.replace(
        "</channel>",
        "<item><title>Fresh Fed decision update</title>"
        "<link>https://example.com/fed-update</link>"
        "<pubDate>Mon, 16 Nov 2026 10:01:00 GMT</pubDate></item></channel>",
    )
    fresh = await watch.poll_once()
    assert [item.title for item in fresh] == ["Fresh Fed decision update"]
    assert delivered == [fresh]


async def test_ai_radar_hook_polls_and_stops(monkeypatch: pytest.MonkeyPatch) -> None:
    from intelx.app import lifespan as lifespan_mod

    polls = 0

    class _CountingRadar:
        async def poll_once(self) -> list:
            nonlocal polls
            polls += 1
            return []

    monkeypatch.setattr(feed_service, "get_ai_radar", lambda: _CountingRadar())
    monkeypatch.setattr(
        lifespan_mod,
        "get_settings",
        lambda: SimpleNamespace(HEADLINE_WATCH_INTERVAL_S=0.01, AI_RADAR_INTERVAL_S=0.01),
    )

    hook = lifespan_mod.AiRadarHook()
    await hook.start()
    await asyncio.sleep(0.055)
    await hook.stop()
    assert polls >= 2


async def test_ai_radar_hook_delivers_new_poll_to_futuris_when_enabled(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from intelx.app import lifespan as lifespan_mod

    polls = 0
    deliveries: list[dict] = []

    class _OneFreshSweepRadar:
        async def poll_once(self) -> list:
            nonlocal polls
            polls += 1
            return [object()] if polls == 1 else []

    async def _deliver(_radar, *, skip_run_id=None):
        deliveries.append({"skip_run_id": skip_run_id})
        if skip_run_id:
            return {"status": "unchanged", "run_id": skip_run_id}
        return {"status": "delivered", "run_id": "stable-radar-run"}

    monkeypatch.setattr(feed_service, "get_ai_radar", lambda: _OneFreshSweepRadar())
    monkeypatch.setattr(feed_service, "deliver_ai_radar_to_futuris", _deliver)
    monkeypatch.setattr(
        lifespan_mod,
        "get_settings",
        lambda: SimpleNamespace(
            HEADLINE_WATCH_INTERVAL_S=0.01,
            AI_RADAR_INTERVAL_S=0.01,
            AI_RADAR_FUTURIS_DELIVERY=True,
        ),
    )

    hook = lifespan_mod.AiRadarHook()
    await hook.start()
    await asyncio.sleep(0.035)
    await hook.stop()

    assert polls >= 2
    assert deliveries[0] == {"skip_run_id": None}
    assert all(item == {"skip_run_id": "stable-radar-run"} for item in deliveries[1:])


async def test_ai_radar_hook_checks_buffer_when_poll_has_no_new_items(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from intelx.app import lifespan as lifespan_mod

    polls = 0
    deliveries: list[str | None] = []

    class _RadarWithExistingTrend:
        async def poll_once(self) -> list:
            nonlocal polls
            polls += 1
            return []

    async def _deliver(_radar, *, skip_run_id=None):
        deliveries.append(skip_run_id)
        if skip_run_id:
            return {"status": "unchanged", "run_id": skip_run_id}
        return {"status": "delivered", "run_id": "buffered-trend"}

    monkeypatch.setattr(feed_service, "get_ai_radar", lambda: _RadarWithExistingTrend())
    monkeypatch.setattr(feed_service, "deliver_ai_radar_to_futuris", _deliver)
    monkeypatch.setattr(
        lifespan_mod,
        "get_settings",
        lambda: SimpleNamespace(
            HEADLINE_WATCH_INTERVAL_S=0.01,
            AI_RADAR_INTERVAL_S=0.01,
            AI_RADAR_FUTURIS_DELIVERY=True,
        ),
    )

    hook = lifespan_mod.AiRadarHook()
    await hook.start()
    await asyncio.sleep(0.025)
    await hook.stop()

    assert polls >= 2
    assert deliveries[0] is None
    assert len(deliveries) >= 2
    assert all(run_id == "buffered-trend" for run_id in deliveries[1:])


# ---------------------------------------------------------------------------
# Consumer path: StrateX delivery subscriber
# ---------------------------------------------------------------------------


def _headline(title: str, score: int, fingerprint: str) -> Headline:
    return Headline(
        source_id="t_rss",
        source_name="Test RSS",
        title=title,
        url="https://example.com/x",
        published_at=None,
        fetched_at=datetime.now(UTC),
        fingerprint=fingerprint,
        impact=ImpactAssessment(
            score=score, tier="high" if score >= 50 else "low",
            assets=(), direction="neutral", matched_phrases=(),
        ),
    )


async def test_delivery_forwards_only_above_floor(monkeypatch: pytest.MonkeyPatch) -> None:
    sent: list[dict] = []

    async def _fake_notify(**kwargs) -> dict:
        sent.append(kwargs)
        return {"status": "delivered"}

    monkeypatch.setattr(StratexConnector, "notify_stratex_trade_signal", _fake_notify)
    monkeypatch.setattr(
        feed_service,
        "get_settings",
        lambda: SimpleNamespace(HEADLINE_STRATEX_MIN_SCORE=50, HEADLINE_STRATEX_DELIVERY=True),
    )

    hot = _headline("Fed cuts rates by 25bp", 90, "fp-hot-0123456789abcdef")
    cold = _headline("Local bakery wins award", 10, "fp-cold-0123456789abcdef")
    results = await feed_service.deliver_headlines_to_stratex([hot, cold])

    assert [r["fingerprint"] for r in results] == ["fp-hot-0123456789abcdef"]
    assert results[0]["status"] == "delivered"
    assert len(sent) == 1
    assert sent[0]["domain"] == "market_headlines"
    assert "Fed cuts rates" in sent[0]["finding_text"]
    assert sent[0]["confidence"] == pytest.approx(0.9)


async def test_delivery_failure_is_isolated(monkeypatch: pytest.MonkeyPatch) -> None:
    async def _boom(**kwargs) -> dict:
        raise RuntimeError("stratex down")

    monkeypatch.setattr(StratexConnector, "notify_stratex_trade_signal", _boom)
    monkeypatch.setattr(
        feed_service,
        "get_settings",
        lambda: SimpleNamespace(HEADLINE_STRATEX_MIN_SCORE=0, HEADLINE_STRATEX_DELIVERY=True),
    )
    results = await feed_service.deliver_headlines_to_stratex(
        [_headline("Fed cuts rates", 90, "fp-err-0123456789abcdef")]
    )
    assert results == [{"fingerprint": "fp-err-0123456789abcdef", "status": "error"}]


async def test_ai_radar_sends_corroborated_topics_to_futuris_and_memora(monkeypatch):
    from intelx.integrations.futuris_context import FuturisContextProvider

    topic = TrendingTopic(
        term="agentic models",
        score=24.0,
        mentions=8,
        sources=("arxiv", "google", "huggingface"),
        examples=("Agentic models improve planning",),
    )
    evidence = [
        replace(
            _headline(f"Agentic models report {source}", 0, f"fp-{source}-12345678"),
            source_id=source,
            source_name=name,
            url=f"https://{source}.example/report",
        )
        for source, name in (
            ("arxiv", "arXiv"),
            ("google", "Google AI Blog"),
            ("huggingface", "Hugging Face Blog"),
        )
    ]

    class _Radar:
        def trending(self, limit=50):
            return [topic]

        def evidence_for_topic(self, _topic, limit=12):
            return evidence[:limit]

    sent: list[dict] = []

    async def _notify(**kwargs):
        sent.append(kwargs)
        return {"status": "delivered"}

    monkeypatch.setattr(FuturisContextProvider, "notify_futuris_research_relevant", _notify)
    monkeypatch.setattr(
        feed_service,
        "get_settings",
        lambda: SimpleNamespace(
            AI_RADAR_FUTURIS_DELIVERY=True,
            AI_RADAR_FUTURIS_MIN_SOURCES=3,
            AI_RADAR_FUTURIS_MIN_SCORE=20,
        ),
    )

    first = await feed_service.deliver_ai_radar_to_futuris(_Radar())
    duplicate = await feed_service.deliver_ai_radar_to_futuris(
        _Radar(), skip_run_id=first["run_id"]
    )

    assert first["status"] == "delivered"
    assert first["source_ids"] == ["arxiv", "google", "huggingface"]
    assert duplicate["status"] == "unchanged"
    assert len(sent) == 1
    assert sent[0]["domain"] == "technology_news"
    assert sent[0]["confidence"] == 0.5
    assert sent[0]["forecast_targets"] == ["technology_news:agentic-models"]
    assert sent[0]["extra_context"]["evidence_status"] == "unverified_headline_trend"
    assert len(sent[0]["extra_context"]["sources"]) == 3
    assert sent[0]["extra_context"]["sources"][0]["domain"] == "arxiv.example"
    assert sent[0]["extra_context"]["sources"][0]["publisher"] == "arXiv"


async def test_ai_radar_does_not_forward_uncorroborated_topics(monkeypatch):
    from intelx.integrations.futuris_context import FuturisContextProvider

    topic = TrendingTopic("single-source topic", 50.0, 5, ("arxiv",), ("Example",))

    class _Radar:
        def trending(self, limit=50):
            return [topic]

        def evidence_for_topic(self, _topic, limit=12):
            return [_headline("Example", 0, "fp-arxiv-12345678")]

    async def _unexpected(**_kwargs):
        raise AssertionError("uncorroborated topics must not be delivered")

    monkeypatch.setattr(FuturisContextProvider, "notify_futuris_research_relevant", _unexpected)
    monkeypatch.setattr(
        feed_service,
        "get_settings",
        lambda: SimpleNamespace(
            AI_RADAR_FUTURIS_DELIVERY=True,
            AI_RADAR_FUTURIS_MIN_SOURCES=3,
            AI_RADAR_FUTURIS_MIN_SCORE=20,
        ),
    )

    assert await feed_service.deliver_ai_radar_to_futuris(_Radar()) is None


async def test_ai_radar_futuris_delivery_remains_opt_in(monkeypatch):
    class _Radar:
        def trending(self, _limit=50):
            raise AssertionError("disabled delivery must not inspect or publish trends")

    monkeypatch.setattr(
        feed_service,
        "get_settings",
        lambda: SimpleNamespace(AI_RADAR_FUTURIS_DELIVERY=False),
    )

    assert await feed_service.deliver_ai_radar_to_futuris(_Radar()) is None
