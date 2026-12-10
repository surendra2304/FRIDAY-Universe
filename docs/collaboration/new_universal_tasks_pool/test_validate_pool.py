"""Offline tests for task-pool validation, including fail-closed cases."""
import copy
import csv
import io
import json
import unittest
from pathlib import Path
from validate_pool import COLUMNS, validate, validate_review_ledgers

ROOT = Path(__file__).resolve().parent
DOC = json.loads((ROOT / "tasks.json").read_text(encoding="utf-8"))

def render_index(doc):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, COLUMNS, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(doc["tasks"])
    return output.getvalue()

class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.doc = copy.deepcopy(DOC)

    def test_checked_in_pool(self):
        counts = validate(self.doc, (ROOT / "index.csv").read_text(encoding="utf-8"))
        self.assertEqual(sum(counts.values()), len(self.doc["tasks"]))

    def test_duplicate_source_id(self):
        self.doc["tasks"].append(dict(self.doc["tasks"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate task ID"):
            validate(self.doc, render_index(self.doc))

    def test_missing_dependency(self):
        self.doc["tasks"][0]["depends_on"] = ["UTP-999999"]
        with self.assertRaisesRegex(ValueError, "missing dependency"):
            validate(self.doc, render_index(self.doc))

    def test_cycle(self):
        self.doc["tasks"][0]["depends_on"] = [self.doc["tasks"][1]["id"]]
        self.doc["tasks"][1]["depends_on"] = [self.doc["tasks"][0]["id"]]
        with self.assertRaisesRegex(ValueError, "dependency cycle"):
            validate(self.doc, render_index(self.doc))

    def test_index_disagreement(self):
        index = render_index(self.doc)
        self.doc["tasks"][0]["title"] += " (edited)"
        with self.assertRaisesRegex(ValueError, "index disagrees"):
            validate(self.doc, index)

    def test_missing_index_row(self):
        index = render_index({"tasks": self.doc["tasks"][1:]})
        with self.assertRaisesRegex(ValueError, "index is missing IDs"):
            validate(self.doc, index)

    def test_duplicate_index_row(self):
        index = render_index({"tasks": [*self.doc["tasks"], self.doc["tasks"][0]]})
        with self.assertRaisesRegex(ValueError, "duplicate index ID"):
            validate(self.doc, index)

    def test_blank_failure_check(self):
        self.doc["tasks"][0]["fail"] = " "
        with self.assertRaisesRegex(ValueError, "blank fail"):
            validate(self.doc, render_index(self.doc))

class ReviewLedgerTests(unittest.TestCase):
    ledger = ("assignment_id,source_location,disposition,queue_task\n"
              "FU-0010,/sections/0,hold_source,UTP-001\n")
    source = "assignment\nFU-0010\nFU-X19\n"

    def test_hold_counted_without_certifying_task(self):
        got = validate_review_ledgers({"a.csv": self.ledger}, {"UTP-001"}, self.source)
        self.assertEqual(got, {"reviewed": 1, "indexed": 2, "decisions": {"hold_source": 1}})

    def test_duplicate_across_ledgers(self):
        with self.assertRaisesRegex(ValueError, "duplicate review assignment"):
            validate_review_ledgers({"a.csv": self.ledger, "b.csv": self.ledger}, {"UTP-001"})

    def test_unknown_source_assignment(self):
        with self.assertRaisesRegex(ValueError, "unknown source index ID"):
            validate_review_ledgers({"a.csv": self.ledger}, {"UTP-001"}, "assignment\nFU-X19\n")

    def test_unknown_pool_task(self):
        with self.assertRaisesRegex(ValueError, "unknown pool task"):
            validate_review_ledgers({"a.csv": self.ledger}, set())

    def test_blank_source_pointer(self):
        with self.assertRaisesRegex(ValueError, "invalid or blank"):
            validate_review_ledgers({"a.csv": self.ledger.replace("/sections/0", "")}, {"UTP-001"})

if __name__ == "__main__":
    unittest.main()
