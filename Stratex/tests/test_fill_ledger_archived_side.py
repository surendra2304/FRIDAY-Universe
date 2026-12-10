"""Synthetic read-only ledger fixtures; no daemon, venue, or credentials."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from measurement import fill_ledger


class ArchivedDemoCloseSideTests(unittest.TestCase):
    def _lookup(self, asked, stored, *, venue="demo-fixture", symbol="FIXTURE", exit_time=120):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "fills.jsonl"
            file.write_text(json.dumps({
                "venue": venue, "symbol": symbol, "side": stored, "exit_time": exit_time,
            }) + "\n", encoding="utf-8")
            before = file.read_bytes()
            with patch.dict(os.environ, {"STRATEX_FILL_LEDGER_FILE": str(file)}):
                closed = fill_ledger.position_closed_in_ledger(
                    "demo-fixture", "FIXTURE", asked, since_ts=100
                )
            self.assertEqual(file.read_bytes(), before)
            return closed

    def test_long_lookup_matches_archived_buy(self):
        self.assertTrue(self._lookup("LONG", "BUY"))

    def test_buy_lookup_matches_archived_long(self):
        self.assertTrue(self._lookup("BUY", "LONG"))

    def test_short_lookup_matches_archived_sell(self):
        self.assertTrue(self._lookup("SHORT", "SELL"))

    def test_sell_lookup_matches_archived_short(self):
        self.assertTrue(self._lookup("SELL", "SHORT"))

    def test_canonical_spellings_remain_case_insensitive(self):
        self.assertTrue(self._lookup("long", "LONG"))
        self.assertTrue(self._lookup("short", "SHORT"))

    def test_opposite_side_stays_unmatched(self):
        self.assertFalse(self._lookup("LONG", "SELL"))

    def test_close_before_reference_stays_unmatched(self):
        self.assertFalse(self._lookup("LONG", "BUY", exit_time=80))

    def test_other_venue_stays_unmatched(self):
        self.assertFalse(self._lookup("LONG", "BUY", venue="other-demo-fixture"))

    def test_other_symbol_stays_unmatched(self):
        self.assertFalse(self._lookup("LONG", "BUY", symbol="OTHER"))

    def test_unknown_side_stays_unmatched(self):
        self.assertFalse(self._lookup("LONG", "unknown"))
