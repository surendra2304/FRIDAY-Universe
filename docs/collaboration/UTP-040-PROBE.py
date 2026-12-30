"""UTP-040 probe: armed vs delivery-pending vs delivered (IntelX watches).

Synthetic feed + fixed clock + mock sink. Run from IntelX/.
Prints each distinct state; exits non-zero on any mismatch.
"""
import asyncio, sys, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
sys.path.insert(0, ".")
from intelx.watches.engine import WATCH_AI_MODEL_RELEASES, FeedSource, WatchService, with_overrides
UTC = timezone.utc
NOW = datetime(2026, 12, 24, 12, 0, tzinfo=UTC)
URL = "https://feed.example/utp040.xml"
UNCHANGED = b'<rss version="2.0"><channel><item><title>Podcast chat</title><link>https://example.com/p</link><pubDate>Thu, 24 Dec 2026 10:00:00 GMT</pubDate></item></channel></rss>'
MATCHING = b'<rss version="2.0"><channel><item><title>Introducing GPT-9 Turbo for developers via the API</title><link>https://example.com/gpt9-turbo-utp040</link><pubDate>Thu, 24 Dec 2026 11:30:00 GMT</pubDate></item></channel></rss>'
class Fake:
    payload = UNCHANGED
    async def fetch(self, url): return (200, self.payload)
async def main():
    d = Path(tempfile.mkdtemp(prefix="utp040_"))
    fake = Fake()
    watch = with_overrides(WATCH_AI_MODEL_RELEASES, sources=(FeedSource(URL, "Synthetic"),), enabled=True)
    svc = WatchService(state_path=d/"state.json", outbox_path=d/"outbox.jsonl", fetcher=fake)
    await svc.poll_once(watch, now=NOW)
    st = svc.status(watch); print("unchanged:", st["state"], st["watch_id"], "next_due", st["next_due_at"], "receipts", len(st["delivery_receipts"]))
    assert st["state"] == "armed_waiting" and st["delivery_receipts"] == []
    fake.payload = MATCHING
    later = NOW + timedelta(seconds=1800)
    await svc.poll_once(watch, now=later)
    st = svc.status(watch); print("matching:", st["state"], st["delivery_receipts"])
    assert st["state"] == "delivery_pending" and len(st["delivery_receipts"]) == 1
    svc.record_delivery(watch, st["delivery_receipts"][0]["envelope_id"], delivered_at=later, sink="mock")
    await svc.poll_once(watch, now=later + timedelta(seconds=1800))
    st = svc.status(watch); print("delivered+replay:", st["state"], "receipts", len(st["delivery_receipts"]))
    assert st["state"] == "delivered" and len(st["delivery_receipts"]) == 1
    print("PASS armed/pending/delivered distinct, replay count stays 1")
asyncio.run(main())
