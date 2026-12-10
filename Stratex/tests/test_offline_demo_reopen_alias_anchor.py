"""Read-only archive regression: use the new opening after an old booked close."""
from __future__ import annotations

import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from measurement.fill_ledger import earliest_position_tag


def rows(file, records):
    file.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")


class ReopenAnchor(unittest.TestCase):
    def run_fixture(self, tag_sides, archived_side, requested_side):
        with tempfile.TemporaryDirectory() as temp:
            tags = Path(temp) / "tags.jsonl"
            fills = Path(temp) / "fills.jsonl"
            identity = {"symbol": "OWNED_FIXTURE", "venue": "demo-fixture", "qty": 2, "entry_price": 18}
            rows(tags, [dict(identity, side=side, ts=ts)
                        for side, ts in zip(tag_sides, (100, 240, 300), strict=True)])
            rows(fills, [dict(identity, side=archived_side, exit_time=160)])
            before = tags.read_bytes(), fills.read_bytes()
            with patch.dict(os.environ, {"STRATEX_POSITION_TAGS_FILE": str(tags),
                                          "STRATEX_FILL_LEDGER_FILE": str(fills)}):
                anchor = earliest_position_tag("demo-fixture", "OWNED_FIXTURE",
                                               requested_side, qty=2, entry_price=18)
            self.assertEqual((tags.read_bytes(), fills.read_bytes()), before)
            return anchor

    def test_long_alias_reopen_anchors_to_the_reopened_trade(self):
        self.assertEqual(self.run_fixture(("BUY", "BUY", "LONG"), "BUY", "LONG")["ts"], 240)

    def test_short_alias_reopen_anchors_to_the_reopened_trade(self):
        self.assertEqual(self.run_fixture(("SELL", "SELL", "SHORT"), "SHORT", "SHORT")["ts"], 240)

    def test_an_opposite_side_close_does_not_reanchor_an_open_position(self):
        self.assertEqual(self.run_fixture(("LONG", "LONG", "LONG"), "SELL", "LONG")["ts"], 100)

    def test_unknown_tag_never_matches_a_requested_side(self):
        self.assertIsNone(self.run_fixture(("no-side", "no-side", "no-side"), "BUY", "LONG"))
