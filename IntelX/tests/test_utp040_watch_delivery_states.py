"""UTP-040 regression: watch arming and delivery truth stay distinct."""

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
NOW = datetime(2026, 12, 11, 10, 0, tzinfo=UTC)
FEED_URL = "https://fixture.local/feed.xml"
MATCH_URL = "https://fixture.local/releases/gpt9"


def rss(title: str, url: str) -> bytes:
    return f"""<?xml version="1.0"?>
<rss version="2.0"><channel><title>Fixture</title>
<item><title>{title}</title><link>{url}</link>
<description>Offline fixture.</description>
<pubDate>Fri, 11 Dec 2026 09:00:00 GMT</pubDate></item>
</channel></rss>""".encode()


class MutableFetcher:
    def __init__(self, payload: bytes) -> None:
        self.payload = payload

    async def fetch(self, url: str) -> tuple[int, bytes]:
        assert url == FEED_URL
        return 200, self.payload


def watch():
    return with_overrides(
        WATCH_AI_MODEL_RELEASES,
        sources=(FeedSource(FEED_URL, "Offline Fixture"),),
        poll_interval_seconds=1800,
    )


def service(
    tmp_path: Path, fetcher: MutableFetcher, alert_sink=None
) -> WatchService:
    return WatchService(
        state_path=tmp_path / "state.json",
        outbox_path=tmp_path / "outbox.jsonl",
        fetcher=fetcher,
        alert_sink=alert_sink,
    )


def poll(instance: WatchService, *, now: datetime):
    return asyncio.run(instance.poll_once(watch(), now=now))


def test_armed_watch_delivers_once_and_replay_does_not_redeliver(tmp_path: Path) -> None:
    fetcher = MutableFetcher(
        rss("Routine office update", "https://fixture.local/office")
    )
    sink_calls: list[dict] = []

    async def sink(envelope: dict) -> dict:
        sink_calls.append(envelope)
        return {
            "receipt_id": f"fixture:{envelope['envelope_id']}",
            "envelope_id": envelope["envelope_id"],
            "delivered_at": NOW.isoformat(),
            "sink": "offline_fixture",
        }

    instance = service(tmp_path, fetcher, sink)

    armed = poll(instance, now=NOW)
    assert armed.state == "armed_waiting"
    assert armed.watch_id == "ai_model_releases"
    assert armed.observed_at == NOW.isoformat()
    assert armed.next_due_at == (NOW + timedelta(seconds=1800)).isoformat()
    assert armed.delivery_pending == []
    assert armed.delivery_receipts == []
    assert sink_calls == []

    fetcher.payload = rss(
        "Introducing GPT-9 Turbo for developers via the API", MATCH_URL
    )
    delivered = poll(instance, now=NOW + timedelta(minutes=5))
    assert delivered.state == "delivered"
    assert delivered.delivery_pending == []
    assert len(delivered.delivery_receipts) == 1
    receipt = delivered.delivery_receipts[0]
    assert receipt["watch_id"] == "ai_model_releases"
    assert receipt["envelope_id"] == delivered.alerted[0]["envelope_id"]
    assert receipt["dedupe_key"] == delivered.alerted[0]["dedupe_key"]
    assert receipt["source_url"] == MATCH_URL
    assert receipt["observed_at"] == (NOW + timedelta(minutes=5)).isoformat()
    assert len(sink_calls) == 1

    replay = poll(instance, now=NOW + timedelta(minutes=10))
    assert replay.state == "armed_waiting"
    assert replay.duplicates == 1
    assert replay.delivery_pending == []
    assert replay.delivery_receipts == []
    assert len(sink_calls) == 1


def test_outbox_without_sink_is_pending_not_delivered(tmp_path: Path) -> None:
    fetcher = MutableFetcher(
        rss("Introducing GPT-9 Turbo for developers via the API", MATCH_URL)
    )
    result = poll(service(tmp_path, fetcher), now=NOW)

    assert result.state == "delivery_pending"
    assert len(result.alerted) == 1
    assert len(result.delivery_pending) == 1
    assert result.delivery_pending[0]["envelope_id"] == result.alerted[0]["envelope_id"]
    assert result.delivery_receipts == []
    assert result.delivery_errors == []



def test_mixed_sink_outcomes_remain_pending(tmp_path: Path) -> None:
    payload = rss("Introducing GPT-9 Turbo for developers via the API", MATCH_URL)
    second_url = "https://fixture.local/releases/claude7"
    second_item = rss("Introducing Claude 7 for developers via the API", second_url)
    second_item_xml = second_item.split(b"<item>", 1)[1].split(b"</channel>", 1)[0]
    feed = payload.replace(b"</channel>", b"<item>" + second_item_xml + b"</channel>")
    calls = []

    async def sink(envelope: dict) -> dict:
        calls.append(envelope["envelope_id"])
        if len(calls) == 1:
            raise TimeoutError("not acknowledged")
        return {"receipt_id": "verified-2", "envelope_id": envelope["envelope_id"]}

    instance = service(tmp_path, MutableFetcher(feed), sink)
    definition = with_overrides(watch(), max_alerts_per_poll=2, max_alerts_per_day=2)
    result = asyncio.run(instance.poll_once(definition, now=NOW))
    assert len(calls) == 2
    assert result.state == "delivery_pending"
    assert [row["envelope_id"] for row in result.delivery_pending] == calls[:1]
    assert [row["envelope_id"] for row in result.delivery_receipts] == calls[1:]


def test_receipt_must_identify_exact_envelope(tmp_path: Path) -> None:
    async def sink(envelope: dict) -> dict:
        return {"receipt_id": "unbound"}

    fetcher = MutableFetcher(rss("Introducing GPT-9 Turbo for developers via the API", MATCH_URL))
    result = poll(service(tmp_path, fetcher, sink), now=NOW)
    assert result.state == "delivery_pending"
    assert len(result.delivery_pending) == 1
    assert result.delivery_receipts == []
