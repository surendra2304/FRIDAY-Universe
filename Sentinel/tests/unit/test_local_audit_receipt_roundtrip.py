"""Verify ordinary synthetic audit events without a service or production key."""
import json
from pathlib import Path
import tempfile
import unittest

from sentinel.audit.audit_logger import AuditLogger
from sentinel.gatekeeper.approval_policy import classify_approval


class LocalAuditReceiptRoundtripTests(unittest.TestCase):
    def test_redacted_local_records_read_back_after_reopen(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "audit.jsonl"
            key = "synthetic-local-audit-test-key"
            log = AuditLogger(str(path), signing_key=key)
            self.assertEqual(log.entry_count(), 0)
            review = classify_approval(agent_name="fixture", action="read fixture status",
                                       risk_level="LOW")
            self.assertTrue(review.auto_approve)
            first = log.append(
                "LOCAL_FIXTURE_CHECK", "fixture-agent", tenant_id="fixture-team-a",
                action_id="fixture-action-a", payload={
                    "note": "dummy record",
                    "nested": {"token": "SYNTHETIC-NOT-A-CREDENTIAL"},
                },
            )
            reopened = AuditLogger(str(path), signing_key=key)
            second = reopened.append(
                "LOCAL_FIXTURE_REVIEW", "fixture-agent", tenant_id="fixture-team-b",
                action_id="fixture-action-b", payload={"note": "dummy review"},
            )
            self.assertEqual((first.seq, second.seq), (1, 2))
            self.assertEqual(second.previous_hash, first.current_hash)
            self.assertTrue(reopened.verify_integrity())
            self.assertEqual(reopened.entry_count(), 2)
            raw = path.read_text()
            self.assertNotIn("SYNTHETIC-NOT-A-CREDENTIAL", raw)
            rows = [json.loads(line) for line in raw.splitlines()]
            self.assertEqual(rows[0]["details"]["nested"]["token"], "[REDACTED]")
            self.assertEqual([(r["tenant_id"], r["action_id"]) for r in rows],
                             [("fixture-team-a", "fixture-action-a"),
                              ("fixture-team-b", "fixture-action-b")])
