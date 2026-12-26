import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import Mock

from app.services.subtitle_review import render_review, reviewed_bytes


class ReviewTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.src = Path(temp.name) / "dance.mp4"
        self.out = self.src.with_name("output.mp4")
        subprocess.check_call(["ffmpeg", "-v", "error", "-f", "lavfi", "-i",
                               "color=black:s=360x640:r=10:d=2", "-f", "lavfi", "-i",
                               "sine=frequency=440:duration=2", "-c:a", "aac", str(self.src)])
        self.cues = [dict(start_seconds=0.5, end_seconds=1.5, text="Dance")]

    def test_queue_and_substitution(self):
        with ThreadPoolExecutor(1) as queue:
            result = queue.submit(render_review, self.src, self.out, self.cues, "fixture-440").result()
        receipt = json.loads(self.out.with_suffix(".review.json").read_text())
        self.assertEqual(result, receipt)
        self.assertEqual(receipt["original_pcm"], receipt["rendered_pcm"])
        self.assertFalse(receipt["narration"])
        frames = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(self.out),
                                          "-pix_fmt", "gray", "-f", "rawvideo", "-"])
        size = 360 * 640
        self.assertEqual(len(frames), 20 * size)
        self.assertEqual([i for i in range(20) if max(frames[i*size:(i+1)*size]) > 100],
                         list(range(5, 15)))
        sink = Mock()
        sink(reviewed_bytes(self.out, receipt))
        with self.assertRaises(ValueError):
            sink(reviewed_bytes(self.out, dict(receipt, rights="")))
        self.out.write_bytes(self.src.read_bytes())
        with self.assertRaises(ValueError):
            sink(reviewed_bytes(self.out, receipt))
        sink.assert_called_once()

    def test_missing_rights(self):
        with self.assertRaises(ValueError):
            render_review(self.src, self.out, self.cues, " ")
        self.assertFalse(self.out.exists())

    def test_late_caption(self):
        self.cues[0]["end_seconds"] = 3
        with self.assertRaises(ValueError):
            render_review(self.src, self.out, self.cues, "fixture")
        self.assertFalse(self.out.exists())
