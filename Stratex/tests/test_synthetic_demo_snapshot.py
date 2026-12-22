"""Exercise the actual offline command with disposable data only."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "synthetic_demo_snapshot.py"
FILES = {
    "fill_ledger.jsonl": b'{"record_type":"FILL","recorded_at":"2026-01-02T12:00:00Z","net_pnl":0}\n',
    "equity_snapshots.jsonl": b'{"record_type":"EQUITY_SNAPSHOT","timestamp":"2026-01-03T00:00:00Z"}\n',
    "forward_scorecard.json": b'{"generated_at":"2026-01-03T00:01:00Z","count":1}',
    "position_tags.jsonl": b'{"record_type":"POSITION_TAG","timestamp":"2026-01-02T10:00:00Z"}\n',
}


class TestSnapshot(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.source = self.root / "fixture"
        self.source.mkdir()
        (self.source / ".stratex-synthetic-demo-fixture").write_bytes(b"synthetic-demo-only-v1\n")
        for name, payload in FILES.items():
            (self.source / name).write_bytes(payload)
        self.archive = self.root / "state.zip"

    def run_cli(self, *args, ok=True):
        p = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                           capture_output=True, text=True, timeout=10)
        self.assertEqual(p.returncode, 0 if ok else 2, p.stderr)
        return json.loads(p.stdout) if ok else None

    def create(self):
        return self.run_cli("create", self.source, self.archive)

    def test_integrity_restore_and_timestamps(self):
        manifest = self.create()
        self.assertEqual(manifest, self.run_cli("verify", self.archive))
        dest = self.root / "restored"
        self.assertEqual(manifest, self.run_cli("restore", self.archive, dest))
        for rec in manifest["files"]:
            payload = (dest / rec["name"]).read_bytes()
            self.assertEqual(payload, FILES[rec["name"]])
            self.assertEqual(rec["sha256"], hashlib.sha256(payload).hexdigest())
            self.assertEqual(rec["records"], 1)
        ledger = next(x for x in manifest["files"] if x["name"] == "fill_ledger.jsonl")
        self.assertEqual(ledger["latest_observed_at"], "2026-01-02T12:00:00+00:00")

    def test_truncated_archive_leaves_destination_absent(self):
        self.create()
        self.archive.write_bytes(self.archive.read_bytes()[:120])
        dest = self.root / "restored"
        self.run_cli("restore", self.archive, dest, ok=False)
        self.assertFalse(dest.exists())

    def test_manifest_mismatch_no_partial_restore(self):
        self.create()
        with zipfile.ZipFile(self.archive) as z:
            entries = {n: z.read(n) for n in z.namelist()}
        entries["fill_ledger.jsonl"] = b'{"record_type":"FILL","net_pnl":1}\n'
        with zipfile.ZipFile(self.archive, "w") as z:
            for name, value in entries.items():
                z.writestr(name, value)
        dest = self.root / "restored"
        self.run_cli("restore", self.archive, dest, ok=False)
        self.assertFalse(dest.exists())

    def test_unsafe_archive_and_existing_destination(self):
        self.create()
        dest = self.root / "existing"
        dest.mkdir()
        (dest / "sentinel").write_bytes(b"preserve")
        self.run_cli("restore", self.archive, dest, ok=False)
        self.assertEqual((dest / "sentinel").read_bytes(), b"preserve")
        with zipfile.ZipFile(self.archive, "a") as z:
            z.writestr("../escape", b"invalid")
        self.run_cli("restore", self.archive, self.root / "restored", ok=False)
        self.assertFalse((self.root / "escape").exists())

    def test_marker_and_symlink_required(self):
        (self.source / ".stratex-synthetic-demo-fixture").unlink()
        self.run_cli("create", self.source, self.archive, ok=False)
        self.assertFalse(self.archive.exists())
        (self.source / ".stratex-synthetic-demo-fixture").write_bytes(b"synthetic-demo-only-v1\n")
        path = self.source / "fill_ledger.jsonl"
        path.unlink()
        other = self.root / "elsewhere"
        other.write_bytes(FILES[path.name])
        path.symlink_to(other)
        self.run_cli("create", self.source, self.archive, ok=False)
        self.assertFalse(self.archive.exists())

    def test_retry_does_not_replace_archive(self):
        self.create()
        original = self.archive.read_bytes()
        self.run_cli("create", self.source, self.archive, ok=False)
        self.assertEqual(self.archive.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
