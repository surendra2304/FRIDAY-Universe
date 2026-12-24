"""UTP-040: armed vs delivery-pending vs delivered are distinct states."""
from datetime import UTC, datetime, timedelta

import pytest

from intelx.watches.engine import FeedSource, ScoreRule, WatchDefinition, WatchService

NOW = datetime(2026, 12, 24, 12, 0, tzinfo=UTC)


def _feed(items):
    body = "".join(
        f"<item><title>{t}</title><link>{u}</link><description>{d}</description>"
        f"<pubDate>{p}</pubDate></item>" for t, u, d, p in items)
    return (f'<?xml version="1.0"?><rss version="2.0"><channel>'
            f"<title>Synthetic</title>{body}</channel></rss>").encode()


UNCHANGED = _feed([("Weekly office notes", "https://example.com/notes",
                    "Nothing new.", "Thu, 24 Dec 2026 11:00:00 GMT")])
MATCHING = _feed([
    ("Weekly office notes", "https://example.com/notes", "Nothing new.",
     "Thu, 24 Dec 2026 11:00:00 GMT"),
    ("Introducing GPT-9 Turbo for developers via the API",
     "https://example.com/gpt9", "The newest model is here.",
     "Thu, 24 Dec 2026 11:30:00 GMT"),
])


class FakeFetcher:
    def __init__(self):
        self.payload = UNCHANGED

    async def fetch(self, url):
        return 200, self.payload


@pytest.mark.asyncio
async def test_armed_pending_delivered_are_distinct(tmp_path):
    fetcher = FakeFetcher()
    service = WatchService(state_path=tmp_path / "state.json",
                           outbox_path=tmp_path / "outbox.jsonl",
                           fetcher=fetcher, feed_enabled=False)
    watch = WatchDefinition(
        id="utp040-watch", title="UTP-040 synthetic", owner_value="probe",
        sources=(FeedSource("https://example.com/feed", "Synthetic"),),
        rules=(ScoreRule("release", r"\bintroducing\b", 3),
               ScoreRule("model", r"\bgpt[- ]?9\b", 3),
               ScoreRule("api", r"\bapi\b", 2, where="title_summary")),
        excludes=(), min_score=4, poll_interval_seconds=1800, enabled=True)

    await service.poll_once(watch, now=NOW)
    st = service.watch_status(watch, now=NOW)
    assert st["state"] == "armed_waiting"
    assert st["next_due_at"] == (NOW + timedelta(seconds=1800)).isoformat()
    assert st["delivery_receipts"] == []

    fetcher.payload = MATCHING
    await service.poll_once(watch, now=NOW + timedelta(minutes=30))
    st = service.watch_status(watch, now=NOW)
    assert st["state"] == "delivery_pending"
    (receipt,) = st["delivery_receipts"]
    assert receipt["url"] == "https://example.com/gpt9"
    assert receipt["observed_at"] == "2026-12-24T11:30:00+00:00"
    assert receipt["delivery_state"] == "pending"

    st = service.watch_status(
        watch, now=NOW, delivered_envelope_ids={receipt["envelope_id"]})
    assert st["state"] == "delivered"

    await service.poll_once(watch, now=NOW + timedelta(hours=1))  # replay
    st = service.watch_status(
        watch, now=NOW, delivered_envelope_ids={receipt["envelope_id"]})
    assert len(st["delivery_receipts"]) == 1
