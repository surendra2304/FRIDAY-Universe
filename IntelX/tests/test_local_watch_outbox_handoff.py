"""Exercise the real watch and local outbox consumer; never construct SSH."""
from __future__ import annotations

import json
import socket
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from intelx.watches.engine import FeedSource, ScoreRule, WatchDefinition, WatchService
from intelx.watches.outbox_shipper import LocalAppendTransport, OutboxShipper, OUTBOX_NAME, ShipperError, read_envelope_ids


class OwnedFeed:
    async def fetch(self, url):
        assert url == "https://fixture.invalid/owned-feed"
        return 200, (
            "<rss version='2.0'><channel><item>"
            "<title>Fixture release from the owned rehearsal</title>"
            "<link>https://fixture.invalid/owned-report</link>"
            "<pubDate>Thu, 10 Dec 2026 01:00:00 GMT</pubDate>"
            "</item></channel></rss>"
        ).encode()


class LostAckOnce:
    def __init__(self, destination):
        self.real = LocalAppendTransport(destination)

    def append_lines(self, name, lines):
        self.real.append_lines(name, lines)
        raise ShipperError("fixture acknowledgement lost after write")


class IntelXLocalWatchHandoff(unittest.IsolatedAsyncioTestCase):
    async def test_watch_delivery_survives_lost_ack_without_duplicate_local_output(self):
        now = datetime(2026, 12, 10, 2, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as tmp, patch.object(
            socket.socket, "connect", side_effect=AssertionError("network denied")
        ), patch.object(socket, "create_connection", side_effect=AssertionError("network denied")):
            root = Path(tmp)
            source, dest = root / "source", root / "destination"
            source.mkdir()
            service = WatchService(state_path=root / "watch.json", outbox_path=source / OUTBOX_NAME,
                                   fetcher=OwnedFeed(), feed_enabled=False)
            watch = WatchDefinition(id="fixture", title="Owned Fixture", owner_value="fixture",
                                    sources=(FeedSource("https://fixture.invalid/owned-feed", "fixture"),),
                                    rules=(ScoreRule("release", "release", 5),), excludes=())
            result = await service.poll_once(watch, now=now)
            self.assertEqual(len(result.alerted), 1)
            expected = json.loads((source / OUTBOX_NAME).read_text())
            self.assertEqual(expected["url"], "https://fixture.invalid/owned-report")

            def shipper(transport):
                return OutboxShipper(source_dir=source, transport=transport, state_path=root / "ship.json",
                                     log_path=root / "receipt.jsonl")

            lost = shipper(LostAckOnce(dest))
            failed = lost.run()
            self.assertFalse(failed.ok)
            self.assertEqual(failed.shipped, 0)
            self.assertEqual(json.loads((dest / OUTBOX_NAME).read_text()), expected)
            restart = shipper(LocalAppendTransport(dest))
            self.assertTrue(restart.run().ok)
            self.assertEqual([json.loads(l) for l in (dest / OUTBOX_NAME).read_text().splitlines()], [expected])
            self.assertEqual(shipper(LocalAppendTransport(dest)).run().shipped, 0)
            self.assertEqual(restart.audit(dest)["missing"], [])

    async def test_local_file_with_incomplete_tail_is_not_modified(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dest = root / OUTBOX_NAME
            dest.write_bytes(b'{"envelope_id":"incomplete-fixture"}')
            before = dest.read_bytes()
            with self.assertRaises(ShipperError):
                LocalAppendTransport(root).append_lines(OUTBOX_NAME, [b'{"envelope_id":"next-fixture"}'])
            self.assertEqual(dest.read_bytes(), before)

    async def test_conflicting_receipt_is_refused_before_writing_any_new_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            transport = LocalAppendTransport(root)
            first = b'{"envelope_id":"same-fixture-id","summary":"one"}'
            changed = b'{"envelope_id":"same-fixture-id","summary":"two"}'
            dest = root / OUTBOX_NAME
            transport.append_lines(OUTBOX_NAME, [first])
            before = dest.read_bytes()
            with self.assertRaises(ShipperError):
                transport.append_lines(OUTBOX_NAME, [b'{"envelope_id":"other-fixture"}', changed])
            self.assertEqual(dest.read_bytes(), before)

    async def test_audit_does_not_count_an_unterminated_tail_as_delivery(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / OUTBOX_NAME
            path.write_bytes(b'{"envelope_id":"complete-fixture"}\n{"envelope_id":"pending-fixture"}')
            self.assertEqual(read_envelope_ids(path), {"complete-fixture"})
            with path.open("ab") as out:
                out.write(b"\n")
            self.assertEqual(read_envelope_ids(path), {"complete-fixture", "pending-fixture"})
