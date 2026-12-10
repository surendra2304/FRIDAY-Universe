"""Only synthetic feeds and local outboxes; no messaging or providers."""
from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest
from xml.sax.saxutils import escape

from intelx.watches.engine import FeedSource, ScoreRule, WatchDefinition, WatchService


def rss(items):
    lines = ["<rss version='2.0'><channel>"]
    for title, url in items:
        lines.append(f"<item><title>{escape(title)}</title><link>{escape(url)}</link>"
                     "<pubDate>Thu, 10 Dec 2026 01:00:00 GMT</pubDate></item>")
    return ("".join(lines) + "</channel></rss>").encode()


class FakeFeeds:
    async def fetch(self, url):
        return 200, self.payloads[url]


class WatchSamePollDedupeTests(unittest.IsolatedAsyncioTestCase):
    async def test_duplicate_story_does_not_consume_two_slots(self):
        now = datetime(2026, 12, 10, 2, tzinfo=timezone.utc)
        feeds = FakeFeeds()
        one = "Fixture release breaks a synthetic benchmark with stable hardware"
        two = "Fixture release resolves a different synthetic analysis problem"
        feeds.payloads = {
            "https://one.invalid/feed": rss([(one, "https://one.invalid/first")]),
            "https://two.invalid/feed": rss([(one, "https://two.invalid/mirror"),
                                            (two, "https://two.invalid/distinct")]),
        }
        watch = WatchDefinition(
            id="fixture", title="fixture", owner_value="fixture",
            sources=tuple(FeedSource(url, url) for url in feeds.payloads),
            rules=(ScoreRule("release", "release", 5),), excludes=(),
            max_alerts_per_poll=2, max_alerts_per_day=4,
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            def service():
                return WatchService(state_path=path / "state.json", outbox_path=path / "out.jsonl",
                                    fetcher=feeds, feed_enabled=False)
            first = await service().poll_once(watch, now=now)
            self.assertEqual(len(first.alerted), 2)
            self.assertEqual([item["title"] for item in first.alerted], [one, two])
            self.assertEqual(first.duplicates, 1)
            self.assertEqual(first.suppressed_budget, [])
            retry = await service().poll_once(watch, now=now)
            self.assertEqual(retry.alerted, [])
            self.assertEqual(len((path / "out.jsonl").read_text().splitlines()), 2)

    async def test_tracking_alias_in_one_feed_is_not_another_notification(self):
        now = datetime(2026, 12, 10, 2, tzinfo=timezone.utc)
        feeds = FakeFeeds()
        url = "https://one.invalid/feed"
        feeds.payloads = {url: rss([("release A", "https://one.invalid/story"),
                                   ("release B", "https://one.invalid/story/?utm_source=fixture")])}
        watch = WatchDefinition(
            id="fixture", title="fixture", owner_value="fixture", sources=(FeedSource(url, "test"),),
            rules=(ScoreRule("release", "release", 5),), excludes=(),
            max_alerts_per_poll=2, max_alerts_per_day=4,
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            service = WatchService(state_path=path / "state.json", outbox_path=path / "out.jsonl",
                                   fetcher=feeds, feed_enabled=False)
            result = await service.poll_once(watch, now=now)
            self.assertEqual(len(result.alerted), 1)
            self.assertEqual(result.duplicates, 1)
