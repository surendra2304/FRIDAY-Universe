"""Read the actual Stratex archive using only synthetic, disposable records."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from measurement.fill_ledger import fill_exists, read_fills


class MixedDemoArchive(unittest.TestCase):
    def test_non_record_json_does_not_block_recovery_of_valid_demo_fills(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "owned-demo.jsonl"
            valid_fill = {
                "record_type": "FILL", "venue": "demo-fixture", "order_id": "synthetic-close",
                "entry_order_id": "synthetic-entry", "symbol": "FIXTURE", "fees": 1.5,
            }
            original = 'null\n42\n[]\n"not a record"\n{broken\n' + json.dumps(valid_fill) + "\n"
            archive.write_text(original, encoding="utf-8")
            with patch.dict(os.environ, {"STRATEX_FILL_LEDGER_FILE": str(archive)}):
                self.assertTrue(fill_exists(order_id="synthetic-close"))
                self.assertFalse(fill_exists(order_id="not-found"))
                self.assertEqual(read_fills(), [valid_fill])
            self.assertEqual(archive.read_text(encoding="utf-8"), original)
