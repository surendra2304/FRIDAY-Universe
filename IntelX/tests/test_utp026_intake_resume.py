"""UTP-026 — resume interrupted IntelX source intake without false freshness.

Hermetic: fixture fetcher only, no network. Covers the interrupt between
delivery-persist and cursor save, overlapping-page resume, durable cursor
freshness separation, and unavailable-source reporting.
"""

from __future__ import annotations

import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path

from intelx.watches.engine import FeedSource, ScoreRule, WatchDefinition, WatchService

UTC = timezone.utc
NOW1 = datetime(2026, 12, 24, 8, 0, tzinfo=UTC)
NOW2 = datetime(2026, 12, 24, 8, 30, tzinfo=UTC)
NOW3 = datetime(2026, 12, 24, 9, 0, tzinfo=UTC)

PAGE1 = b"""<?xml version="1.0"?><rss version="2.0"><channel><title>Fixture</title>
<item><title>Fixture observation one: GPT-9 Turbo generally available for developers</title>
<link>https://example.com/obs-one</link><description>First dated observation.</description>
<pubDate>Thu, 24 Dec 2026 06:00:00 GMT</pubDate></item>
</channel></rss>"""

PAGE2 = b"""<?xml version="1.0"?><rss version="2.0"><channel><title>Fixture</title>
<item><title>Fixture observation one: GPT-9 Turbo generally available for developers</title>
<link>https://example.com/obs-one</link><description>First dated observation.</description>
<pubDate>Thu, 24 Dec 2026 06:00:00 GMT</pubDate></item>
<item><title>Fixture observation two: Claude Opus 9.1 available in the API for developers</title>
<link>https://example.com/obs-two</link><description>Second dated observation.</description>
<pubDate>Thu, 24 Dec 2026 07:00:00 GMT</pubDate></item>
</channel></rss>"""

WATCH = WatchDefinition(
    id="utp026-fixture",
    title="UTP-026 fixture watch",
    owner_value="test",
    sources=(FeedSource(url="https://example.com/feed", publisher="Fixture"),),
    rules=(
        ScoreRule(
            name="release",
            pattern=r"generally available|available in the api",
            weight=5,
        ),
    ),
    excludes=(),
    min_score=4,
    max_alerts_per_poll=5,
    max_alerts_per_day=10,
    baseline_max_age_hours=72,
    enabled=True,
)


class FixtureFetcher:
    def __init__(self) -> None:
        self.page = PAGE1
        self.down = False

    async def fetch(self, url: str):
        if self.down:
            return 503, b""
        return 200, self.page


def make_service(tmp_path: Path, fetcher: FixtureFetcher) -> WatchService:
    return WatchService(
        state_path=tmp_path / "state.json",
        outbox_path=tmp_path / "outbox.jsonl",
        fetcher=fetcher,
    )


def envelopes(tmp_path: Path) -> list[dict]:
    outbox = tmp_path / "outbox.jsonl"
    if not outbox.exists():
        return []
    return [json.loads(line) for line in outbox.read_text().splitlines() if line.strip()]


def section(tmp_path: Path) -> dict:
    data = json.loads((tmp_path / "state.json").read_text())
    return data["watches"][WATCH.id]


def poll(service: WatchService, now: datetime):
    return asyncio.run(service.poll_once(WATCH, now=now))


def test_interrupt_then_overlapping_resume_delivers_once(tmp_path: Path) -> None:
    fetcher = FixtureFetcher()
    svc = make_service(tmp_path, fetcher)
    real_save = svc.store.save
    calls = {"n": 0}

    def crashing_save() -> None:
        calls["n"] += 1
        if calls["n"] == 1:
            raise RuntimeError("simulated interrupt before cursor save")
        real_save()

    svc.store.save = crashing_save  # type: ignore[method-assign]
    try:
        poll(svc, NOW1)
        raise AssertionError("interrupt was not injected")
    except RuntimeError:
        pass

    fetcher.page = PAGE2
    result = poll(make_service(tmp_path, fetcher), NOW2)
    assert sorted(e["url"] for e in envelopes(tmp_path)) == [
        "https://example.com/obs-one",
        "https://example.com/obs-two",
    ]
    assert len(section(tmp_path)["seen"]) == 2
    assert result.source_state == "ok"
    assert result.last_successful_fetch_at == NOW2.isoformat()
    assert result.newest_observation_at == "2026-12-24T07:00:00+00:00"

    replay = poll(make_service(tmp_path, fetcher), NOW2)
    assert len(envelopes(tmp_path)) == 2
    assert replay.alerted == []
    assert replay.duplicates == 2


def test_cursor_freshness_separation_and_unavailable(tmp_path: Path) -> None:
    fetcher = FixtureFetcher()
    fetcher.page = PAGE2
    poll(make_service(tmp_path, fetcher), NOW2)
    cursor = section(tmp_path)["cursor"]
    assert cursor["last_successful_fetch_at"] == NOW2.isoformat()
    assert cursor["newest_observation_at"] == "2026-12-24T07:00:00+00:00"
    assert cursor["source_state"] == "ok"

    fetcher.down = True
    result = poll(make_service(tmp_path, fetcher), NOW3)
    assert result.source_state == "stale"
    assert result.errors == ["Fixture: HTTP 503"]
    assert result.last_successful_fetch_at == NOW2.isoformat()
    cursor = section(tmp_path)["cursor"]
    assert cursor["last_successful_fetch_at"] == NOW2.isoformat()
    assert cursor["last_poll_at"] == NOW3.isoformat()
    assert len(envelopes(tmp_path)) == 2


def test_unavailable_without_prior_success_is_unavailable(tmp_path: Path) -> None:
    fetcher = FixtureFetcher()
    fetcher.down = True
    result = poll(make_service(tmp_path, fetcher), NOW1)
    assert result.source_state == "unavailable"
    assert result.last_successful_fetch_at is None
    assert result.fetched == 0
    assert envelopes(tmp_path) == []


def test_m16_repeated_unavailable_never_fresh(tmp_path: Path) -> None:
    fetcher = FixtureFetcher()
    fetcher.down = True
    for now in (NOW1, NOW2, NOW3):
        result = poll(make_service(tmp_path, fetcher), now)
        assert result.source_state == "unavailable"
        assert result.last_successful_fetch_at is None


def test_corrupt_pending_and_cursor_shapes_degrade_empty(tmp_path: Path) -> None:
    """UTP-026 regression: corrupt persisted shapes never crash resume."""
    service = make_service(tmp_path, FixtureFetcher())
    section = service.store.section(WATCH.id)
    section["pending_envelopes"] = {"dedupe_key": "bogus"}
    section["cursor"] = "not-a-dict"
    healed = service.store.section(WATCH.id)
    assert healed["pending_envelopes"] == []
    assert healed["cursor"] == {}
    section["pending_envelopes"] = ["junk", {"dedupe_key": "k1"}, 42]
    healed = service.store.section(WATCH.id)
    assert healed["pending_envelopes"] == [{"dedupe_key": "k1"}]
