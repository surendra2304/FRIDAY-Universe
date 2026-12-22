"""Verify actual color-changing, animated ASS output, rather than only syntax."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from app.services.remix_caption_style import validate_remix_cues, write_remix_ass


class TestRemixCaptionStyle(unittest.TestCase):
    def test_real_phrase_motion_and_reviewed_timing(self):
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            self.skipTest("FFmpeg required")
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "style.ass"
            write_remix_ass([
                {"text": "THE MOMENT ARRIVED", "start_seconds": 0.2, "end_seconds": 2},
                {"text": "wait for it", "start_seconds": 2, "end_seconds": 3.8,
                 "words": [{"text":"wait", "start_seconds": 2, "end_seconds": 2.5},
                           {"text":"for", "start_seconds": 2.5, "end_seconds": 3},
                           {"text":"it", "start_seconds": 3.1, "end_seconds": 3.8}]},
            ], path)
            mp4 = root / "style.mp4"
            subprocess.run([
                ffmpeg, "-v", "error", "-f", "lavfi", "-i",
                "color=c=0x202834:s=540x960:r=25:d=4",
                "-vf", f"ass={path}", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(mp4),
            ], check=True, capture_output=True, timeout=60)
            def measure(seconds):
                pixels = subprocess.run([
                    ffmpeg, "-v", "error", "-ss", str(seconds), "-i", str(mp4),
                    "-frames:v", "1", "-pix_fmt", "rgb24", "-f", "rawvideo", "-",
                ], check=True, capture_output=True).stdout
                assert len(pixels) == 540 * 960 * 3
                points, accent = [], []
                for idx in range(0, len(pixels), 3):
                    r,g,b = pixels[idx:idx+3]
                    cyan = g > 150 and b > 150 and r < 100
                    gold = r > 150 and g > 140 and b < 110
                    if cyan or gold:
                        accent.append((idx // 3) % 540)
                    if cyan or gold or min(r,g,b) > 170:
                        points.append((idx // 3) % 540)
                assert points and accent
                return max(points) - min(points), sum(accent) / len(accent)
            small,_ = measure(.24)
            larger,_ = measure(.32)
            assert larger > small + 8
            _,x1 = measure(2.12)
            _,x2 = measure(2.72)
            _,x3 = measure(3.18)
            assert x1 + 20 < x2 < x3 - 20

            # If OCR is installed, also verify the decoded phrase from the visible frame.
            if shutil.which("tesseract"):
                image = subprocess.run([
                    ffmpeg, "-v", "error", "-ss", "0.60", "-i", str(mp4),
                    "-frames:v", "1", "-vf", "crop=540:180:0:600,scale=1080:360",
                    "-f", "image2pipe", "-vcodec", "png", "-threads", "1", "-",
                ], check=True, capture_output=True).stdout
                transcript = subprocess.run(["tesseract", "stdin", "stdout", "--psm", "7"],
                                            input=image, check=True, capture_output=True).stdout.decode().strip()
                assert "THE MOMENT ARRIVED" in transcript.upper(), transcript

    def test_rejects_fake_word_metadata_and_invalid_cues(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "style.ass"
            for segments in (
                [],
                [{"text":"bad", "start_seconds":0, "end_seconds":True}],
                [{"text":"one two", "start_seconds":0, "end_seconds":1,
                  "words":[{"text":"fake", "start_seconds":0, "end_seconds":.5}]}],
                [{"text":"one", "start_seconds":0, "end_seconds":1,
                  "words":[{"text":"one", "start_seconds":.5, "end_seconds":1.5}]}],
            ):
                with self.assertRaises(ValueError):
                    write_remix_ass(segments, path)
                self.assertFalse(path.exists())


    def test_rejects_invisible_dense_or_markup_cues_without_overwriting(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "style.ass"
            good = [{"text":"Clear readable phrase", "start_seconds":0.2, "end_seconds":1.2}]
            validate_remix_cues(good)
            self.assertFalse(path.exists())
            write_remix_ass(good, path)
            reviewed_bytes = path.read_bytes()
            for cue, reason in (
                ({"text":"Blink", "start_seconds":0, "end_seconds":0.01}, "too brief"),
                ({"text":" ".join(["readable"] * 13), "start_seconds":0, "end_seconds":4}, "row budget"),
                ({"text":"Review {\\i1} exact text", "start_seconds":0, "end_seconds":1}, "unsafe markup"),
                ({"text":"literal <tag> words", "start_seconds":0, "end_seconds":1}, "unsafe markup"),
            ):
                with self.assertRaisesRegex(ValueError, reason):
                    validate_remix_cues([cue])
                with self.assertRaisesRegex(ValueError, reason):
                    write_remix_ass([cue], path)
                self.assertEqual(path.read_bytes(), reviewed_bytes)

    def test_keeps_actual_reviewed_and_word_intervals(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "style.ass"
            write_remix_ass([{"text":"exact word", "start_seconds":.2, "end_seconds":.8,
                              "words":[{"text":"exact","start_seconds":.21,"end_seconds":.4},
                                       {"text":"word","start_seconds":.46,"end_seconds":.8}]}], path)
            contents = path.read_text()
            self.assertIn("0:00:00.21,0:00:00.40", contents)
            self.assertIn("0:00:00.46,0:00:00.80", contents)
            self.assertIn("0:00:00.40,0:00:00.46", contents)
