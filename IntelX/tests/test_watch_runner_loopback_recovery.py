"""Run IntelX's real scheduled poller against a disposable loopback source."""

import asyncio
import json
import tempfile
import unittest
from datetime import UTC, datetime
from email.utils import format_datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from unittest.mock import patch

from intelx.watches import engine
from intelx.watches.outbox_shipper import LocalAppendTransport, OUTBOX_NAME, OutboxShipper


class WatchRunnerLoopbackRecovery(unittest.IsolatedAsyncioTestCase):
    async def test_outage_then_quiet_then_one_delivery_after_restart(self):
        requests = []
        published = format_datetime(datetime.now(UTC), usegmt=True)

        class Source(BaseHTTPRequestHandler):
            def do_GET(self):
                requests.append(self.path)
                item = (
                    "<item><title>Owned fixture release</title>"
                    f"<link>http://127.0.0.1:{self.server.server_port}/owned-release</link>"
                    f"<pubDate>{published}</pubDate></item>"
                ) if len(requests) > 2 else ""
                body = f"<rss version='2.0'><channel>{item}</channel></rss>".encode()
                self.send_response(503 if len(requests) == 1 else 200)
                self.send_header("Content-Type", "application/rss+xml")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        async def wait_for_reads(record, count):
            async with asyncio.timeout(8):
                while sum("fetched=" in line for line in record.output) < count:
                    await asyncio.sleep(0.05)

        with tempfile.TemporaryDirectory() as tmp, ThreadingHTTPServer(
            ("127.0.0.1", 0), Source
        ) as server:
            host = f"http://127.0.0.1:{server.server_port}"
            thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)
            thread.start()
            out_dir = Path(tmp) / "producer"
            state = Path(tmp) / "seen.json"
            destination = Path(tmp) / "owned-inbox"
            spec = engine.WatchDefinition(
                "fixture-release", "Owned fixture release", "Stage-only replay",
                (engine.FeedSource(host + "/feed", "Owned loopback"),),
                (engine.ScoreRule("release", "release", 5),), (),
                poll_interval_seconds=1, enabled=True,
            )

            def runner():
                return engine.WatchRunner(engine.WatchService(
                    state_path=state, outbox_path=out_dir / OUTBOX_NAME,
                    fetcher=engine.UrllibFetcher(timeout=2), feed_enabled=False,
                ))

            def shipper():
                return OutboxShipper(
                    source_dir=out_dir, transport=LocalAppendTransport(destination),
                    state_path=Path(tmp) / "ship.json", log_path=Path(tmp) / "ship-receipt.jsonl",
                )

            try:
                with patch.object(engine, "WATCHES", {spec.id: spec}), self.assertLogs(
                    engine.logger, "INFO"
                ) as log:
                    first = runner()
                    await first.start()
                    try:
                        await wait_for_reads(log, 3)
                    finally:
                        await first.stop()
                    result = shipper().run()
                    self.assertTrue(result.ok)
                    self.assertEqual(result.shipped, 1)

                    restarted = runner()
                    await restarted.start()
                    try:
                        await wait_for_reads(log, 4)
                    finally:
                        await restarted.stop()
                    self.assertEqual(shipper().run().shipped, 0)
                    polls = [line for line in log.output if "fetched=" in line]

                self.assertEqual(requests, ["/feed"] * 4)
                self.assertIn("fetched=0", polls[0])
                self.assertIn("source_errors=1", polls[0])
                self.assertIn("fetched=0", polls[1])
                self.assertIn("source_errors=0", polls[1])
                self.assertIn("alerted=1", polls[2])
                self.assertIn("dup=1", polls[3])
                rows = (destination / OUTBOX_NAME).read_text().splitlines()
                self.assertEqual(len(rows), 1)
                alert = json.loads(rows[0])
                self.assertEqual(alert["url"], host + "/owned-release")
                self.assertEqual(alert["provenance"]["source_feed"], host + "/feed")
            finally:
                server.shutdown()
                thread.join(timeout=2)
