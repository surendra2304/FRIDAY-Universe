"""Local artifact readiness: a consumer checks the exact delivered bytes."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from forge_upgrade.artifacts import ArtifactManager


TOOL = b'print(sum(i * i for i in (2, 3, 5)))\n'


class ToolArtifactReadback(unittest.TestCase):
    def test_owned_tool_manifest_and_consumer_match_after_reopen(self):
        with tempfile.TemporaryDirectory() as d:
            manager = ArtifactManager(d)
            receipt = manager.store("owned-tool.py", TOOL, "text/x-python")
            payload = json.loads(ArtifactManager(d).manifest_json([receipt]))
            self.assertEqual(len(payload), 1)
            output = Path(payload[0]["path"])
            self.assertEqual(output.read_bytes(), TOOL)
            self.assertEqual(payload[0]["sha256"], hashlib.sha256(output.read_bytes()).hexdigest())
            self.assertEqual(payload[0]["size_bytes"], len(TOOL))
            self.assertEqual(payload[0]["content_type"], "text/x-python")
            result = subprocess.run([sys.executable, "-I", str(output)], check=True,
                                    capture_output=True, cwd=d, env={}, timeout=5)
            self.assertEqual(result.stdout.strip(), b"38")

    def test_missing_owned_artifact_does_not_get_a_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            manager = ArtifactManager(d)
            receipt = manager.store("owned-tool.py", TOOL)
            Path(receipt.path).unlink()
            with self.assertRaisesRegex(ValueError, "unavailable"):
                manager.manifest_json([receipt])

    def test_changed_owned_artifact_with_same_size_does_not_get_old_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            manager = ArtifactManager(d)
            receipt = manager.store("owned-tool.py", TOOL)
            other = TOOL.replace(b"2, 3, 5", b"2, 3, 4")
            self.assertEqual(len(TOOL), len(other))
            Path(receipt.path).write_bytes(other)
            with self.assertRaisesRegex(ValueError, "no longer matches"):
                manager.manifest_json([receipt])
