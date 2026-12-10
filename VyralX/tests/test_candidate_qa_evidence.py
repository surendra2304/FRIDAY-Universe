"""Offline regressions; the runner never invokes a downloader or accounts."""
import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


path = Path(__file__).resolve().parents[1] / "scripts" / "qa_gate_runner.py"
spec = importlib.util.spec_from_file_location("candidate_qa", path)
qa = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = qa
spec.loader.exec_module(qa)


class CandidateQAEvidenceTests(unittest.TestCase):
    def test_nonzero_ffmpeg_cannot_pass_with_partial_metrics(self):
        def failed_measurement(cmd, timeout):
            return subprocess.CompletedProcess(cmd, 1, "", "I: -18.0 LUFS\nPeak: -3.0 dBFS")
        result = qa.loudness_gate("synthetic.mp4", "ffmpeg", 2, runner=failed_measurement)
        self.assertEqual(result["status"], "FAILED")
        self.assertEqual(result["rc"], 1)
        self.assertNotIn("passed", result)

    def test_failed_download_does_not_reuse_stale_media(self):
        calls = []

        def no_network(cmd, timeout):
            calls.append(cmd)
            if "--list-subs" in cmd:
                return subprocess.CompletedProcess(cmd, 0, "fixture has no subtitles", "")
            if "--merge-output-format" in cmd:
                return subprocess.CompletedProcess(cmd, 1, "", "fixture download failed")
            return subprocess.CompletedProcess(cmd, 0, "", "I: -18.0 LUFS\nPeak: -3.0 dBFS")

        with tempfile.TemporaryDirectory() as temp:
            workdir = Path(temp)
            (workdir / "fixture.mp4").write_bytes(b"stale render from a previous run")
            r = qa.run_candidate({"id": "fixture"}, "fixture-downloader", None, workdir, 2,
                                 runner=no_network)
        self.assertEqual(r["download"]["rc"], 1)
        self.assertIsNone(r["download"]["media_path"])
        self.assertEqual([r["gates"][k]["status"] for k in ("loudness", "watermark", "bgm")],
                         ["BLOCKED", "BLOCKED", "BLOCKED"])
        self.assertEqual(len(calls), 2)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"),
                         "local FFmpeg and FFprobe required")
    def test_real_local_measurement_on_own_synthetic_media(self):
        with tempfile.TemporaryDirectory() as temp:
            good = Path(temp) / "generated.m4a"
            subprocess.run(
                ["ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi", "-i",
                 "aevalsrc=0.15*sin(2*PI*440*t):s=48000:d=2",
                 "-metadata", "comment=vyralx-provenance:fixture-only",
                 "-c:a", "aac", str(good)],
                check=True, capture_output=True, timeout=10,
            )
            self.assertTrue(qa.loudness_gate(str(good), "ffmpeg", 10)["passed"])
            self.assertTrue(qa.watermark_gate(str(good), "ffprobe", 10)["passed"])
            self.assertEqual(qa.bgm_gate(str(good), "ffmpeg", 10)["status"],
                             "UNMEASURED_NO_ASS")
