"""FFmpeg scans actual owned fixture video; unrelated QA gates are stubbed."""
from contextlib import ExitStack
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from app.services import held_render_qa as qa


@unittest.skipUnless(shutil.which("ffmpeg"), "local FFmpeg required")
class HeldRenderPictureContinuity(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.clean = Path(tmp.name) / "clean.mp4"
        self.blank = Path(tmp.name) / "blank.mp4"
        self._fixture(self.clean, ("blue", "green", "red"))
        self._fixture(self.blank, ("blue", "black", "red"))

    @staticmethod
    def _fixture(path, colors):
        inputs = []
        for color in colors:
            inputs.extend(["-f", "lavfi", "-i", f"color=c={color}:s=160x240:r=25:d=1"])
        subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", *inputs,
             "-filter_complex", "[0:v][1:v][2:v]concat=n=3:v=1:a=0,format=yuv420p[v]",
             "-map", "[v]", "-c:v", "libx264", "-threads", "1", str(path)],
            check=True, capture_output=True, timeout=20,
        )

    def review(self, path, **timeline):
        with ExitStack() as scope:
            for name in ("loudness_gate", "caption_gate", "bgm_gate", "watermark_gate"):
                scope.enter_context(patch.object(qa, name, return_value=(True, "fixture-control", {})))
            return qa.run_held_render_qa(path, duration=3, audio_stream_count=0, **timeline)

    def test_sustained_unplanned_blank_blocks_review_before_any_publishing(self):
        self.assertTrue(self.review(self.clean)["passed"])
        rejected = self.review(self.blank)
        self.assertFalse(rejected["passed"])
        self.assertEqual(rejected["failed_gates"], ["picture_continuity"])
        failed = rejected["gates"]["picture_continuity"]["detail"]["unexpected"]
        self.assertEqual(len(failed), 1)
        self.assertAlmostEqual(failed[0]["start_seconds"], 1.0, places=2)
        self.assertAlmostEqual(failed[0]["end_seconds"], 2.0, places=2)

    def test_only_an_explicit_covering_timeline_can_allow_intentional_black(self):
        self.assertTrue(self.review(self.blank, planned_black_intervals=[(1.0, 2.0)])["passed"])
        self.assertFalse(self.review(self.blank, planned_black_intervals=[(1.0, 1.5)])["passed"])
        self.assertFalse(self.review(self.blank, planned_black_intervals=[(1.0, 4.0)])["passed"])

    def test_missing_full_decode_does_not_pass(self):
        rejected = self.review(self.clean.parent / "absent.mp4")
        self.assertFalse(rejected["passed"])
        self.assertEqual(rejected["gates"]["picture_continuity"]["reason"], "picture_scan_unavailable")
