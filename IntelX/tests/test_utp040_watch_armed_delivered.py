"""UTP-040: armed vs delivery-pending vs delivered are distinct states.

Synthetic allowed feed, fixed clock, mock alert sink; no real message.
Unchanged feed -> armed_waiting with watch ID + next due, zero receipts.
Matching observation -> exactly one delivery_pending receipt correlated
by envelope ID with source link + observation timestamp; recording the
mock delivery flips it to delivered; replaying the event and recording
again both leave the count at one.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone
from pathlib import Path

from intelx.watches.engine import (
    WATCH_AI_MODEL_RELEASES,
    FeedSource,
    WatchService,
    with_overrides,
)

UTC = timezone.utc
NOW = datetime(2026, 12, 24, 12, 0, tzinfo=UTC)
FEED_URL = "https://feed.example/utp040.xml"
ITEM_URL = "https://example.com/gpt9-turbo-utp040"

UNCHANGED_FEED = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Synthetic</title>
<item><title>Our podcast: a conversation about AI safety</title>
<link>https://example.com/podcast-utp040</link>
<description>Nothing matching.</description>
<pubDate>Thu, 24 Dec 2026 10:00:00 GMT</pubDate></item>
</channel></rss>"""

MATCHING_FEED = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Synthetic</title>
<item><title>Introducing GPT-9 Turbo for developers via the API</title>
<link>https://example.com/gpt9-turbo-utp040</link>
<description>The newest model is here.</description>
<pubDate>Thu, 24 Dec 2026 11:30:00 GMT</pubDate></item>
</channel></rss>"""


class FakeFetcher:
    def __init__(self, payload: bytes) -> None:
        self.payload = payload

    async def fetch(self, url: str) -> tuple[int, bytes]:
        return (200, self.payload) if url == FEED_URL else (404, b"")


def make_watch():
    return with_overrides(
        WATCH_AI_MODEL_RELEASES,
        sources=(FeedSource(FEED_URL, "Synthetic"),),
        enabled=True,
        poll_interval_seconds=1800,
    )


def test_armed_pending_delivered_are_distinct(tmp_path: Path) -> None:
    watch = make_watch()
    fetcher = FakeFetcher(UNCHANGED_FEED)
    service = WatchService(
        state_path=tmp_path / "state.json",
        outbox_path=tmp_path / "outbox.jsonl",
        fetcher=fetcher,
    )

    # Unchanged feed: positive armed evidence, zero delivery receipts.
    asyncio.run(service.poll_once(watch, now=NOW))
    status = service.status(watch)
    assert status["watch_id"] == watch.id
    assert status["armed"] is True
    assert status["state"] == "armed_waiting"
    assert status["last_poll_at"] == NOW.isoformat()
    assert status["next_due_at"] == (NOW + timedelta(seconds=1800)).isoformat()
    assert status["delivery_receipts"] == []

    # Matching observation: exactly one pending receipt, correlated.
    fetcher.payload = MATCHING_FEED
    later = NOW + timedelta(seconds=1800)
    result = asyncio.run(service.poll_once(watch, now=later))
    assert len(result.alerted) == 1
    status = service.status(watch)
    assert status["state"] == "delivery_pending"
    assert len(status["delivery_receipts"]) == 1
    receipt = status["delivery_receipts"][0]
    assert receipt["state"] == "delivery_pending"
    assert receipt["envelope_id"] == result.alerted[0]["envelope_id"]
    assert receipt["url"] == ITEM_URL
    assert receipt["observed_at"] == "2026-12-24T11:30:00+00:00"
    assert receipt["delivered_at"] is None

    # Mock delivery flips pending -> delivered; watch stays armed.
    recorded = service.record_delivery(
        watch, receipt["envelope_id"], delivered_at=later, sink="mock"
    )
    assert recorded["state"] == "delivered"
    status = service.status(watch)
    assert status["armed"] is True
    assert status["state"] == "delivered"
    assert len(status["delivery_receipts"]) == 1
    assert status["delivery_receipts"][0]["delivered_at"] == later.isoformat()
    assert status["delivery_receipts"][0]["sink"] == "mock"

    # Replay of the same event: duplicate, receipt count stays one.
    replay = asyncio.run(
        service.poll_once(watch, now=later + timedelta(seconds=1800))
    )
    assert replay.alerted == []
    assert replay.duplicates == 1
    status = service.status(watch)
    assert status["state"] == "delivered"
    assert len(status["delivery_receipts"]) == 1

    # Recording the same delivery again is idempotent; unknown is None.
    again = service.record_delivery(
        watch, receipt["envelope_id"], delivered_at=NOW, sink="mock"
    )
    assert again["delivered_at"] == later.isoformat()
    assert service.record_delivery(watch, "0" * 64) is None
    assert len(service.status(watch)["delivery_receipts"]) == 1


def test_disabled_watch_is_never_reported_armed(tmp_path: Path) -> None:
    watch = with_overrides(make_watch(), enabled=False)
    service = WatchService(
        state_path=tmp_path / "state.json",
        outbox_path=tmp_path / "outbox.jsonl",
        fetcher=FakeFetcher(UNCHANGED_FEED),
    )
    status = service.status(watch)
    assert status["armed"] is False
    assert status["state"] == "disabled"
    assert status["delivery_receipts"] == []


def test_m16_never_polled_not_armed_waiting(tmp_path: Path) -> None:
    watch = make_watch()
    service = WatchService(
        state_path=tmp_path / "state.json",
        outbox_path=tmp_path / "outbox.jsonl",
        fetcher=FakeFetcher(UNCHANGED_FEED),
    )
    status = service.status(watch)
    assert status["state"] == "never_polled"
    assert service.record_delivery(watch, ["x"]) is None


def test_m16_record_delivery_bad_sink_rejected(tmp_path: Path) -> None:
    watch = make_watch()
    service = WatchService(
        state_path=tmp_path / "state.json",
        outbox_path=tmp_path / "outbox.jsonl",
        fetcher=FakeFetcher(UNCHANGED_FEED),
    )
    assert service.record_delivery(watch, "env-1", sink=["mock"]) is None
    assert service.record_delivery(watch, "env-1", sink=" mock ") is None


def test_m16_status_non_dict_receipts_no_crash(tmp_path: Path) -> None:
    watch = make_watch()
    service = WatchService(
        state_path=tmp_path / "state.json",
        outbox_path=tmp_path / "outbox.jsonl",
        fetcher=FakeFetcher(UNCHANGED_FEED),
    )
    asyncio.run(service.poll_once(watch, now=NOW))
    section = service.store.section(watch.id)
    section["delivery_receipts"] = "junk"
    status = service.status(watch)
    assert status["state"] == "armed_waiting"


def test_m16_pending_never_reported_delivered(tmp_path: Path) -> None:
    watch = make_watch()
    fetcher = FakeFetcher(MATCHING_FEED)
    service = WatchService(
        state_path=tmp_path / "state.json",
        outbox_path=tmp_path / "outbox.jsonl",
        fetcher=fetcher,
    )
    result = asyncio.run(service.poll_once(watch, now=NOW))
    assert len(result.alerted) == 1
    status = service.status(watch)
    assert status["state"] == "delivery_pending"
    assert status["delivery_receipts"][0]["delivered_at"] is None
