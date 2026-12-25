"""UTP-040 probe: watch armed vs delivery-pending vs delivered.

Synthetic feed, fixed clock, mock delivery sink. No third-party send.
Run from IntelX/.
"""
import asyncio, sys, tempfile
from datetime import UTC, datetime, timedelta
from pathlib import Path

from intelx.watches.engine import FeedSource, ScoreRule, WatchDefinition, WatchService

NOW = datetime(2026, 12, 24, 12, 0, tzinfo=UTC)
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))

def feed(items):
    body = "".join(
        f"<item><title>{t}</title><link>{u}</link><description>{d}</description>"
        f"<pubDate>{p}</pubDate></item>" for t, u, d, p in items)
    return f'<?xml version="1.0"?><rss version="2.0"><channel><title>Synthetic</title>{body}</channel></rss>'.encode()

UNCHANGED = feed([("Weekly office notes", "https://example.com/notes", "Nothing new.",
                   "Thu, 24 Dec 2026 11:00:00 GMT")])
MATCHING = feed([
    ("Weekly office notes", "https://example.com/notes", "Nothing new.", "Thu, 24 Dec 2026 11:00:00 GMT"),
    ("Introducing GPT-9 Turbo for developers via the API", "https://example.com/gpt9",
     "The newest model is here.", "Thu, 24 Dec 2026 11:30:00 GMT"),
])

class FakeFetcher:
    def __init__(self): self.payload = UNCHANGED
    async def fetch(self, url): return 200, self.payload

async def main():
    tmp = Path(tempfile.mkdtemp(prefix="utp040_"))
    fetcher = FakeFetcher()
    service = WatchService(state_path=tmp/"state.json", outbox_path=tmp/"outbox.jsonl",
                           fetcher=fetcher, feed_enabled=False)
    watch = WatchDefinition(
        id="utp040-watch", title="UTP-040 synthetic watch", owner_value="probe",
        sources=(FeedSource("https://example.com/feed", "Synthetic"),),
        rules=(ScoreRule("release", r"\bintroducing\b", 3),
               ScoreRule("model", r"\bgpt[- ]?9\b", 3),
               ScoreRule("api", r"\bapi\b", 2, where="title_summary")),
        excludes=(), min_score=4, poll_interval_seconds=1800, enabled=True)

    def status(delivered=()):
        fn = getattr(service, "watch_status", None)
        return fn(watch, now=NOW, delivered_envelope_ids=set(delivered)) if fn else {}

    # Armed: unchanged feed, zero receipts, schedule visible.
    r1 = await service.poll_once(watch, now=NOW)
    st = status()
    check("armed: no alerts on unchanged feed", r1.alerted == [])
    check("armed: state armed_waiting", st.get("state") == "armed_waiting", str(st))
    check("armed: watch id + schedule + next due",
          st.get("watch_id") == "utp040-watch" and st.get("poll_interval_seconds") == 1800
          and st.get("next_due_at") == (NOW + timedelta(seconds=1800)).isoformat(), str(st))
    check("armed: zero delivery receipts", st.get("delivery_receipts") == [])

    # Matching observation: exactly one pending receipt, correlated.
    fetcher.payload = MATCHING
    r2 = await service.poll_once(watch, now=NOW + timedelta(minutes=30))
    check("matching: one alert", len(r2.alerted) == 1)
    st = status()
    receipts = st.get("delivery_receipts") or []
    check("pending: state delivery_pending (not delivered, not merely armed)",
          st.get("state") == "delivery_pending", str(st.get("state")))
    check("pending: exactly one receipt with source link + observation time",
          len(receipts) == 1 and receipts[0].get("url") == "https://example.com/gpt9"
          and receipts[0].get("observed_at") == "2026-12-24T11:30:00+00:00"
          and receipts[0].get("delivery_state") == "pending", str(receipts))

    # Mock sink delivers; only then delivered.
    envelope_id = receipts[0]["envelope_id"] if receipts else None
    st = status(delivered={envelope_id})
    check("delivered: state delivered after sink ack",
          st.get("state") == "delivered"
          and (st.get("delivery_receipts") or [{}])[0].get("delivery_state") == "delivered")

    # Replay same event: still exactly one receipt.
    r3 = await service.poll_once(watch, now=NOW + timedelta(hours=1))
    st = status(delivered={envelope_id})
    check("replay: no new alert, receipt count still one",
          r3.alerted == [] and len(st.get("delivery_receipts") or []) == 1)

    print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
    return 0 if all(RESULTS) else 1

sys.exit(asyncio.run(main()))
