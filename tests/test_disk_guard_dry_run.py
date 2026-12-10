"""Read-only integration checks. No actual alert or cleanup is invoked."""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "disk_guard_readonly_test_target", Path(__file__).resolve().parents[1] / "scripts" / "disk_guard.py")
disk_guard = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = disk_guard
spec.loader.exec_module(disk_guard)


class DryRunSafety(unittest.TestCase):
    def test_dry_run_cannot_send_or_consume_an_alert(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            state = root / "guard.json"
            candidate = root / "owned_fixture.bin"
            candidate.write_bytes(b"keep this exact content")
            snapshot = disk_guard.FsSnapshot("fixture-volume", total=1000, used=999, avail=1)
            c = disk_guard.CleanupCandidate(str(candidate), "tmp", candidate.stat().st_size, 10**6)
            with patch.object(disk_guard, "probe_fs", return_value=snapshot), patch.object(
                disk_guard, "inventory_cleanup", return_value=[c]
            ), patch.object(disk_guard, "dispatch_alert") as delivery, patch.object(
                disk_guard, "apply_cleanup"
            ) as apply:
                code = disk_guard.main(["--dry-run", "--paths", "fixture-volume", "--state", str(state),
                                        "--alert-command", "nonexistent-fixture-only"])
            self.assertEqual(code, 2)
            delivery.assert_not_called()
            apply.assert_not_called()
            payload = json.loads(state.read_text())
            self.assertEqual(payload["alerted"], {})
            self.assertFalse(payload["alerts"][0]["dispatched"])
            self.assertEqual(payload["cleanup"]["mode"], "dry-run")
            self.assertEqual(candidate.read_bytes(), b"keep this exact content")

    def test_conflicting_flags_are_rejected_before_any_action(self):
        with tempfile.TemporaryDirectory() as d, patch.object(disk_guard, "run_once", return_value=0) as run:
            with self.assertRaises(SystemExit) as exc:
                disk_guard.main(["--dry-run", "--apply-cleanup", "--state", str(Path(d) / "unused")])
            self.assertEqual(exc.exception.code, 2)
            run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
