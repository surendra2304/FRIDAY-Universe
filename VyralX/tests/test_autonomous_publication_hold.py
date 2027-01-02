"""Autonomous legacy publishing must stop before any external transfer.

Actual source functions are extracted to run in isolated fixtures without
importing media/provider modules. The standalone CLI is executed with an
empty home and synthetic environment. No video is acquired, rendered or sent.
"""
from __future__ import annotations

import ast
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
from typing import Any
import unittest


ROOT = Path(__file__).resolve().parents[1]
PIPELINE = ROOT / "app/services/autonomous_pipeline.py"
CLI = ROOT / "scripts/publish_single.py"


def source_function(name, namespace):
    tree = ast.parse(PIPELINE.read_text(encoding="utf-8"))
    fn = next(
        node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == name
    )
    globals_ = dict(namespace, Any=Any, VideoJob=object, Path=Path)
    exec(compile(ast.Module(body=[fn], type_ignores=[]), str(PIPELINE), "exec"), globals_)
    return globals_[name]


def fixture_job(privacy="private"):
    return SimpleNamespace(
        video_id="synthetic-fixture", title_concept="Synthetic title",
        script="Synthetic text", debate_question="Fixture?", tags=[],
        category_id="24", privacy_status=privacy,
    )


class AutonomousPublicationHoldTests(unittest.TestCase):
    def setUp(self):
        self.calls = []

        def forbidden(*args, **kwargs):
            self.calls.append("unexpected external operation")
            raise AssertionError("legacy publishing must never contact a provider")

        self.stage = source_function("publish_or_stage", {
            "get_settings": forbidden, "upload_video": forbidden,
            "log": SimpleNamespace(info=forbidden, exception=forbidden),
        })

    def test_private_unlisted_public_and_default_are_held_without_transfer(self):
        for privacy in ("private", "unlisted", "public", None):
            with self.subTest(privacy=privacy):
                result = self.stage(fixture_job(privacy), Path("/synthetic-not-real.mp4"))
                self.assertEqual(result, {
                    "video_id": "synthetic-fixture",
                    "status": "held_owner_review_required",
                    "reason": "exact_owner_review_required",
                    "file": "/synthetic-not-real.mp4",
                })
        self.assertEqual(self.calls, [])

    def test_unverified_job_approval_cannot_authorize_legacy_transfer(self):
        job = fixture_job("public")
        job.approved = True
        job.approval_digest = "synthetic-unverified-digest"
        job.publish_job_id = "synthetic-unverified-job"
        self.assertEqual(self.stage(job, Path("/x"))["status"], "held_owner_review_required")
        self.assertEqual(self.calls, [])

    def test_hold_never_reads_the_render_or_configuration(self):
        class PathSentinel:
            def __str__(self):
                return "/synthetic"

            def __getattr__(self, name):
                raise AssertionError("held route must not inspect the file")

        self.assertEqual(self.stage(fixture_job(), PathSentinel())["file"], "/synthetic")
        self.assertEqual(self.calls, [])

    def test_actual_pipeline_no_legacy_upload_or_config_dependency(self):
        tree = ast.parse(PIPELINE.read_text(encoding="utf-8"))
        imports = {
            (node.module, alias.name)
            for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)
            for alias in node.names
        }
        self.assertNotIn(("app.services.youtube", "upload_video"), imports)
        self.assertNotIn(("app.config", "get_settings"), imports)
        self.assertFalse(any(
            isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
            and node.func.id == "upload_video" for node in ast.walk(tree)
        ))

    def test_standalone_cli_exits_held_without_external_dependencies(self):
        tree = ast.parse(CLI.read_text(encoding="utf-8"))
        self.assertEqual(
            [a.name for n in tree.body if isinstance(n, ast.Import) for a in n.names],
            ["sys"],
        )
        self.assertFalse(any(isinstance(n, ast.ImportFrom) for n in tree.body))
        with tempfile.TemporaryDirectory(prefix="vyralx-held-cli-") as td:
            root = Path(td)
            result = subprocess.run(
                [sys.executable, "-B", str(CLI)],
                cwd=root,
                env={"PATH": "/usr/bin:/bin", "HOME": td, "LANG": "C.UTF-8",
                     "PYTHONNOUSERSITE": "1", "PYTHONDONTWRITEBYTECODE": "1"},
                capture_output=True, text=True, timeout=5,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("HELD", result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(list(root.iterdir()), [])

    def test_render_to_local_review_stage_and_manifest_with_fake_renderer(self):
        renders = []

        def render(job, output_dir):
            renders.append((job.video_id, output_dir))
            return Path("/synthetic-not-real.mp4")

        log = SimpleNamespace(info=lambda *a: None, exception=lambda *a: None)
        run = source_function("run_pipeline", {
            "render_video_job": render, "publish_or_stage": self.stage,
            "log": log, "json": json,
        })
        old_cwd = Path.cwd()
        with tempfile.TemporaryDirectory(prefix="vyralx-local-review-") as td:
            try:
                os.chdir(td)
                outputs = run([fixture_job("public")])
                self.assertEqual(len(renders), 1)
                self.assertEqual(outputs[0]["status"], "held_owner_review_required")
                self.assertEqual(
                    json.loads(Path("data/autonomous_run_manifest.json").read_text()),
                    outputs,
                )
                self.assertEqual(self.calls, [])
            finally:
                os.chdir(old_cwd)


if __name__ == "__main__":
    unittest.main()
