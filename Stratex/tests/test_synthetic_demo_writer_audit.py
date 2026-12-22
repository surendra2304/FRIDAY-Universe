"""UTP-103 actual CLI on frozen synthetic fixtures only."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "scripts/synthetic_demo_writer_audit.py"


def event(key, writer="writer-a", at="2026-01-01T01:00:00Z"):
    row = {"event_id": key, "recorded_at": at, "mode": "DEMO",
           "synthetic_fixture": True, "fee": 0.01}
    if writer is not None:
        row["writer_id"] = writer
    return row


class TestWriterAudit(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.manifest = self.root / "manifest.json"

    def fixture(self, *exports):
        sources = []
        for idx, (writer, rows) in enumerate(exports):
            name = f"export_{idx}.jsonl"
            data = ("\n".join(json.dumps(r, sort_keys=True) for r in rows) + "\n").encode()
            (self.root / name).write_bytes(data)
            sources.append({"file": name, "writer_id": writer,
                            "sha256": hashlib.sha256(data).hexdigest()})
        self.manifest.write_text(json.dumps({
            "schema": "stratex.synthetic_demo_writer_audit.v1",
            "synthetic_fixture": True, "mode": "DEMO", "expected_writer": "writer-a",
            "handoff_at": "2026-01-01T00:00:00Z", "end_at": "2026-01-02T00:00:00Z",
            "exports": sources,
        }))

    def invoke(self, expected):
        prior = {p.name: p.read_bytes() for p in self.root.iterdir() if p.is_file()}
        p = subprocess.run([sys.executable, str(CLI), str(self.manifest)],
                           capture_output=True, text=True, timeout=10)
        self.assertEqual(p.returncode, expected, p.stderr)
        self.assertEqual(prior, {p.name: p.read_bytes() for p in self.root.iterdir() if p.is_file()})
        receipt = json.loads(p.stdout)
        self.assertIs(receipt["live_ownership_verified"], False)
        return receipt

    def test_complete_one_writer_and_replay_stays_singular(self):
        earlier = event("before", "writer-old", "2025-12-31T23:00:00Z")
        boundary = event("end", "writer-old", "2026-01-02T00:00:00Z")
        start = event("start", at="2026-01-01T00:00:00Z")
        one = event("once")
        self.fixture(("writer-a", [earlier, start, one]), ("writer-a", [one, boundary]))
        receipt = self.invoke(0)
        self.assertEqual(receipt["status"], "VERIFIED_FIXTURE")
        self.assertEqual(receipt["unique_verified_events"], ["once", "start"])
        self.assertEqual(receipt["outside_window_rows"], 2)
        self.assertEqual(receipt["replays"], [{"event_id": "once", "copies": 2}])
        self.assertEqual(receipt, self.invoke(0))

    def test_second_writer_and_duplicate_id_excluded(self):
        self.fixture(("writer-a", [event("safe"), event("contested")]),
                     ("writer-b", [event("contested", "writer-b"), event("foreign", "writer-b")]))
        receipt = self.invoke(1)
        self.assertEqual(receipt["status"], "CONFLICT")
        self.assertEqual(receipt["unique_verified_events"], ["safe"])
        self.assertEqual([r["event_id"] for r in receipt["conflicts"]],
                         ["contested", "foreign"])
        self.assertTrue(all(r["reason"] == "unexpected_or_conflicting_writer"
                            for r in receipt["conflicts"]))

    def test_missing_writer_never_rescued_by_matching_copy(self):
        self.fixture(("writer-a", [event("ambiguous", None)]),
                     ("writer-a", [event("ambiguous")]))
        receipt = self.invoke(1)
        self.assertEqual(receipt["status"], "UNVERIFIED")
        self.assertEqual(receipt["conflicts"], [])
        self.assertNotIn("ambiguous", receipt["unique_verified_events"])
        self.assertEqual(receipt["unverified"][0]["reason"], "unknown_writer")

    def test_conflicting_same_writer_payload_is_not_verified(self):
        a = event("changed")
        b = dict(a, fee=42)
        self.fixture(("writer-a", [a]), ("writer-a", [b]))
        receipt = self.invoke(1)
        self.assertEqual(receipt["unique_verified_events"], [])
        self.assertEqual(receipt["conflicts"][0]["reason"], "conflicting_event_content")

    def test_empty_window_and_invalid_mode_are_not_verified(self):
        self.fixture(("writer-a", [event("old", at="2025-12-31T23:00:00Z")]))
        self.assertEqual(self.invoke(1)["status"], "UNVERIFIED")
        self.fixture(("writer-a", [dict(event("live"), mode="LIVE")]))
        receipt = self.invoke(1)
        self.assertEqual(receipt["status"], "UNVERIFIED")
        self.assertEqual(receipt["unverified"][0]["reason"], "invalid_demo_row_or_time")
        self.assertEqual(receipt["unique_verified_events"], [])

    def test_digest_mutation_and_wrong_source_meta_rejected(self):
        self.fixture(("writer-a", [event("a")]))
        with (self.root / "export_0.jsonl").open("ab") as stream:
            stream.write(b"tamper")
        self.assertEqual(self.invoke(2)["status"], "REJECTED_FIXTURE")
        self.fixture(("writer-a", [event("a", "writer-b")]))
        self.assertEqual(self.invoke(1)["status"], "CONFLICT")

    def test_nonfixture_manifest_rejected(self):
        self.fixture(("writer-a", [event("a")]))
        m = json.loads(self.manifest.read_text())
        m["synthetic_fixture"] = False
        self.manifest.write_text(json.dumps(m))
        self.assertEqual(self.invoke(2)["status"], "REJECTED_FIXTURE")


if __name__ == "__main__":
    unittest.main()
