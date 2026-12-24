"""Synthetic-only checks for OCI off-host logical backup preflight."""
import datetime as dt
import gzip
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from oracle_backup_preflight import budget, scoped_plan, verify_restored, retention_candidates

NOW = dt.datetime(2026, 12, 24, tzinfo=dt.timezone.utc)


def usage(**changes):
    data = {"scope": "whole_tenancy", "region_verified": True,
            "account_mode": "always_free_only", "observed_at": NOW.isoformat(),
            "standard_bytes": 0, "infrequent_access_bytes": 0, "archive_bytes": 0,
            "pending_standard_bytes": 0, "pending_infrequent_access_bytes": 0,
            "pending_archive_bytes": 0, "requests_this_month": 0, "pending_requests": 0}
    data.update(changes)
    return data


class BackupPreflightTests(unittest.TestCase):
    def make_dump(self, root, table, rows, *, agent="INTELX"):
        directory = root / agent
        directory.mkdir(exist_ok=True)
        path = directory / f"{table}.jsonl.gz"
        with gzip.open(path, "wt", encoding="utf-8") as fh:
            for row in rows:
                fh.write(json.dumps(row) + "\n")
        return {"table": table, "file": f"{agent}/{path.name}", "row_count": len(rows),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}

    def manifest(self, tables):
        return {"complete": True, "verify": {"failed": 0}, "agents": [
            {"agent": "INTELX", "tables": tables}],
            "agent_envs": [{"path": "fake-env"}], "configs": [{"path": "fake-config"}],
            "fleet_state": {"files": [{"path": "fake-local-data"}]}}

    def test_existing_manifest_scoped_readback(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            t = self.make_dump(root, "CLAIMS", [{"id": "fixture-1"}, {"id": "fixture-2"}])
            secret = self.make_dump(root, "API_KEYS", [])  # never read or include
            (root / secret["file"]).unlink()
            plan = scoped_plan(root, self.manifest([t, secret]), ["INTELX"])
            self.assertEqual(plan["excluded_sensitive_tables"], ["INTELX/API_KEYS.jsonl.gz"])
            self.assertEqual(len(plan["files"]), 1)
            self.assertIn("agent_envs", plan["excluded_legs"])
            self.assertFalse(plan["database_restore_verified"])
            report = verify_restored(root, plan)
            self.assertEqual(report["files_verified"], 1)
            self.assertTrue(report["logical_file_readback_verified"])
            self.assertFalse(report["database_restore_verified"])

    def test_tamper_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            t = self.make_dump(root, "CLAIMS", [{"id": 1}])
            plan = scoped_plan(root, self.manifest([t]), ["INTELX"])
            (root / t["file"]).write_bytes(b"corrupt")
            with self.assertRaises(ValueError):
                verify_restored(root, plan)

    def test_extra_restore_file_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            t = self.make_dump(root, "CLAIMS", [{"id": 1}])
            plan = scoped_plan(root, self.manifest([t]), ["INTELX"])
            (root / "unexpected").write_text("fixture")
            with self.assertRaises(ValueError):
                verify_restored(root, plan)

    def test_row_count_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            t = self.make_dump(root, "CLAIMS", [{"id": 1}])
            t["row_count"] = 2
            with self.assertRaises(ValueError):
                scoped_plan(root, self.manifest([t]), ["INTELX"])

    def test_duplicate_or_path_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            t = self.make_dump(root, "CLAIMS", [{"id": 1}])
            with self.assertRaises(ValueError):
                scoped_plan(root, self.manifest([t, t]), ["INTELX"])
            t["file"] = "../outside.jsonl.gz"
            with self.assertRaises(ValueError):
                scoped_plan(root, self.manifest([t]), ["INTELX"])

    def test_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            t = self.make_dump(root, "CLAIMS", [{"id": 1}])
            file = root / t["file"]
            moved = root / "alternate"
            file.rename(moved)
            file.symlink_to(moved)
            with self.assertRaises(ValueError):
                scoped_plan(root, self.manifest([t]), ["INTELX"])

    def test_incomplete_source_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = self.manifest([])
            source["complete"] = False
            with self.assertRaises(ValueError):
                scoped_plan(Path(tmp), source, ["INTELX"])

    def test_combined_free_usage_includes_other_tiers_pending(self):
        check = budget(usage(standard_bytes=9_000_000_000, archive_bytes=4_000_000_000,
                             pending_standard_bytes=1_000_000_000),
                       proposed_bytes=2_100_000_000, proposed_requests=10, now=NOW)
        self.assertFalse(check["admissible"])
        self.assertEqual(check["projected_bytes"], 16_100_000_000)

    def test_paid_standard_tier_and_request_guard(self):
        check = budget(usage(account_mode="paid_or_trial", standard_bytes=7_000_000_000,
                             archive_bytes=5_000_000_000),
                       proposed_bytes=1_000_000_000, proposed_requests=10, now=NOW)
        self.assertTrue(check["admissible"])
        check = budget(usage(requests_this_month=39_950, pending_requests=30),
                       proposed_bytes=1000, proposed_requests=21, now=NOW)
        self.assertFalse(check["admissible"])

    def test_unknown_stale_future_usage_fails_closed(self):
        for values in ({"scope": "bucket"}, {"account_mode": "unknown"},
                       {"region_verified": False}, {"standard_bytes": -1},
                       {"observed_at": "2026-12-23T22:00:00+00:00"},
                       {"observed_at": "2026-12-24T01:00:00+00:00"}):
            with self.subTest(values=values), self.assertRaises(ValueError):
                budget(usage(**values), proposed_bytes=1000, proposed_requests=1, now=NOW)

    def test_retention_requires_verified_restore(self):
        gens = [
            {"id": "a", "created_at": "2026-12-20T00:00:00Z", "readback_verified": True,
             "database_restore_verified": True},
            {"id": "b", "created_at": "2026-12-21T00:00:00Z", "readback_verified": True,
             "database_restore_verified": True},
            {"id": "c", "created_at": "2026-12-22T00:00:00Z", "readback_verified": True,
             "database_restore_verified": True},
            {"id": "d", "created_at": "2026-12-23T00:00:00Z", "readback_verified": True,
             "database_restore_verified": False}]
        self.assertEqual(retention_candidates(gens, 2), ["a"])
        self.assertEqual(retention_candidates(gens[2:], 2), [])
        with self.assertRaises(ValueError):
            retention_candidates(gens, 1)


if __name__ == "__main__":
    unittest.main()
