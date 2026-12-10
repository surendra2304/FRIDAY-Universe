"""Exercise the real standing watch runner with isolated, clocked no-op polls."""
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import socket
import tempfile
from types import SimpleNamespace
import asyncio
import unittest
from unittest.mock import patch

from intelx.watches import engine
from intelx.watches.outbox_shipper import LocalAppendTransport, OutboxShipper, OUTBOX_NAME


class WatchRunnerCadence(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.now = 0
        self.reference = next(iter(engine.WATCHES.values()))

    def watch(self, id, interval, **kwargs):
        return replace(self.reference, id=id, poll_interval_seconds=interval, enabled=True, **kwargs)

    def clock(self, runner, stop_at):
        async def sleep(delay):
            self.assertGreater(delay, 0)
            self.now += delay
            if self.now >= stop_at:
                runner._running = False

        return SimpleNamespace(
            get_running_loop=lambda: SimpleNamespace(time=lambda: self.now),
            create_task=asyncio.create_task, sleep=sleep, CancelledError=asyncio.CancelledError,
        )

    async def test_each_watch_uses_its_own_interval_even_when_a_poll_fails(self):
        watched = {}
        for id, interval in (("fast", 10), ("slow", 30)):
            watched[id] = self.watch(id, interval)
        calls = []

        async def poll(watch):
            calls.append((watch.id, self.now))
            if watch.id == "fast" and self.now == 0:
                raise RuntimeError("owned fixture source unavailable")

        runner = engine.WatchRunner(SimpleNamespace(poll_once=poll))
        with patch.object(engine, "WATCHES", watched), patch.object(
            engine, "asyncio", self.clock(runner, 41)
        ), self.assertLogs(engine.logger, level="ERROR"):
            await runner.start()
            await runner._task
        self.assertEqual(calls, [
            ("fast", 0), ("slow", 0), ("fast", 10), ("fast", 20),
            ("fast", 30), ("slow", 30), ("fast", 40),
        ])

    async def test_empty_domain_exits_cleanly_and_can_start_again(self):
        calls = []

        async def poll(watch):
            calls.append(watch.id)

        runner = engine.WatchRunner(SimpleNamespace(poll_once=poll), domains={"fixture"})
        with patch.object(engine, "WATCHES", {}):
            await runner.start()
            await runner._task
        self.assertFalse(runner._running)
        self.assertEqual(calls, [])

        watch = self.watch("armed", 10, domain="fixture")
        with patch.object(engine, "WATCHES", {"armed": watch}), patch.object(
            engine, "asyncio", self.clock(runner, 1)
        ):
            await runner.start()
            await runner._task
        self.assertEqual(calls, ["armed"])

    async def test_quiet_watch_then_one_source_link_receipt_on_replay(self):
        source_url = "https://fixture.invalid/release-feed"
        item_url = "https://fixture.invalid/owned-release"
        start = datetime(2026, 12, 10, 2, tzinfo=timezone.utc)
        watch = self.watch(
            "fixture-release", 10, sources=(engine.FeedSource(source_url, "Owned fixture"),),
            rules=(engine.ScoreRule("release", "release", 5),), excludes=(),
            min_score=3, instant_min_score=None,
        )
        calls = []
        poll_receipts = []
        wake_delays = []

        async def fetch(url):
            self.assertEqual(url, source_url)
            item = "" if self.now == 0 else (
                "<item><title>Owned fixture release</title>"
                f"<link>{item_url}</link><pubDate>Thu, 10 Dec 2026 02:00:05 GMT</pubDate></item>"
            )
            return 200, f"<rss version='2.0'><channel>{item}</channel></rss>".encode()

        with tempfile.TemporaryDirectory() as name, patch.object(
            socket.socket, "connect", side_effect=AssertionError("network denied")
        ), patch.object(socket, "create_connection", side_effect=AssertionError("network denied")):
            root = Path(name)
            source, dest = root / "source", root / "mock-destination"
            state_path = root / "watch.json"
            source.mkdir()
            service = engine.WatchService(
                state_path=state_path, outbox_path=source / OUTBOX_NAME,
                fetcher=SimpleNamespace(fetch=fetch), feed_enabled=False,
            )

            async def poll(definition):
                calls.append(self.now)
                result = await service.poll_once(
                    definition, now=start + timedelta(seconds=self.now)
                )
                self.assertFalse(result.errors)
                self.assertEqual(result.watch_id, "fixture-release")
                self.assertIn("fixture-release", json.loads(state_path.read_text())["watches"])
                if self.now == 0:
                    self.assertFalse((source / OUTBOX_NAME).exists())
                    self.assertFalse((dest / OUTBOX_NAME).exists())
                else:
                    shipper = OutboxShipper(
                        source_dir=source, transport=LocalAppendTransport(dest),
                        state_path=root / "ship.json", log_path=root / "receipt.jsonl",
                    )
                    shipped = shipper.run()
                    self.assertTrue(shipped.ok)
                    poll_receipts.append(shipped.shipped)
                    self.assertEqual(shipper.audit(dest)["missing"], [])
                    if self.now == 20:
                        self.assertEqual(result.duplicates, 1)

            runner = engine.WatchRunner(SimpleNamespace(poll_once=poll))
            clock = self.clock(runner, 21)
            advance = clock.sleep

            async def observe_sleep(delay):
                wake_delays.append(delay)
                await advance(delay)

            clock.sleep = observe_sleep
            with patch.object(engine, "WATCHES", {watch.id: watch}), patch.object(
                engine, "asyncio", clock
            ), self.assertNoLogs(engine.logger, level="ERROR"):
                await runner.start()
                await runner._task
            self.assertEqual(calls, [0, 10, 20])
            self.assertEqual(wake_delays, [10, 10, 10])
            self.assertEqual(poll_receipts, [1, 0])
            delivered = [json.loads(row) for row in (dest / OUTBOX_NAME).read_text().splitlines()]
            self.assertEqual(len(delivered), 1)
            self.assertEqual(delivered[0]["watch_id"], watch.id)
            self.assertEqual(delivered[0]["url"], item_url)
            self.assertEqual(delivered[0]["provenance"]["source_feed"], source_url)
            self.assertEqual(delivered[0]["provenance"]["fetched_at"], "2026-12-10T02:00:10+00:00")
