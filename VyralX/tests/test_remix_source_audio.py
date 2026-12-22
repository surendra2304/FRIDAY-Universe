"""Real FFmpeg regression for original speech and background music in a remix."""
from __future__ import annotations

import array
import math
import shutil
import subprocess
from types import SimpleNamespace

import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

from app.services import probe, renderer


class TestRemixSourceAudio(unittest.TestCase):
    def setUp(self):
        ffmpeg, ffprobe = shutil.which("ffmpeg"), shutil.which("ffprobe")
        if not ffmpeg or not ffprobe:
            self.skipTest("FFmpeg and FFprobe required")
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        tmp_path = Path(directory.name)
        settings = SimpleNamespace(
            media_dir=tmp_path, data_dir=tmp_path, render_dir=tmp_path,
            ffmpeg_bin=ffmpeg, ffprobe_bin=ffprobe, max_render_seconds=60,
        )
        for obj in (renderer, probe):
            patcher = patch.object(obj, "get_settings", lambda: settings)
            patcher.start()
            self.addCleanup(patcher.stop)
        # Exercise the real renderer and audio filters at an inexpensive test size.
        patcher = patch.dict(renderer.PRESETS, {"shorts": (90, 160)})
        patcher.start()
        self.addCleanup(patcher.stop)

        def run(*args):
            return subprocess.run(
                [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", *map(str, args)],
                check=True, capture_output=True,
            )

        bgm = tmp_path / "music.wav"
        run("-f", "lavfi", "-i", "sine=frequency=900:duration=3", bgm)

        def source(kind):
            path = tmp_path / f"{kind}.mp4"
            args = []
            if kind != "missing":
                signal = ("anullsrc=r=44100:cl=mono" if kind == "silent"
                          else "sine=frequency=440:sample_rate=44100")
                args = ["-f", "lavfi", "-i", signal, "-c:a", "aac"]
            run("-f", "lavfi", "-i", "color=c=blue:s=90x160:r=25",
                *args, "-t", "2", "-c:v", "mpeg4", path)
            return path

        def render(kind, *, preserve, music=True):
            dest = tmp_path / f"out-{kind}-{preserve}-{music}.mp4"
            renderer.render_video(source(kind), dest, "shorts",
                                  trim_end_seconds=2, bgm_path=bgm if music else None,
                                  bgm_volume=0.18, preserve_source_audio=preserve,
                                  normalize_loudness=True, cpu_threads=1, max_memory_mb=4096)
            meta = probe.probe_media(dest)
            assert meta["audio_stream_count"] == 1
            assert 1.9 <= meta["video_duration_seconds"] <= 2.1
            assert 1.9 <= meta["audio_duration_seconds"] <= 2.1
            run("-xerror", "-i", dest, "-f", "null", "-")
            raw = run("-i", dest, "-map", "0:a:0", "-ar", "16000",
                      "-ac", "1", "-f", "f32le", "-").stdout
            samples = array.array("f", raw)
            # Exclude codec and normalization startup; compare tone amplitudes.
            steady = samples[8000:24000]
            def amplitude(frequency):
                angular = 2 * math.pi * frequency / 16000
                real = sum(x * math.cos(i * angular) for i, x in enumerate(steady))
                imag = sum(x * math.sin(i * angular) for i, x in enumerate(steady))
                return 2 * math.hypot(real, imag) / len(steady)
            return amplitude(440), amplitude(900), max(map(abs, samples))

        self.render = render

    def test_remix_mixes_source_audio_and_music_with_headroom(self):
        speech, bgm, peak = self.render("audible", preserve=True)
        assert speech > 0.02
        assert bgm > 0.003
        assert speech > bgm * 2
        assert peak < 1.0

    def test_remix_without_source_audio_still_has_music(self):
        speech, bgm, peak = self.render("missing", preserve=True)
        assert bgm > 0.01
        assert speech < bgm / 20
        assert peak < 1.0

    def test_remix_with_silent_source_still_has_music(self):
        speech, bgm, peak = self.render("silent", preserve=True)
        assert bgm > 0.01
        assert speech < bgm / 20
        assert peak < 1.0

    def test_nonremix_music_only_is_unchanged(self):
        speech, bgm, peak = self.render("audible", preserve=False)
        assert bgm > 0.01
        assert speech < bgm / 20

    def test_without_music_source_audio_remains_unchanged(self):
        speech, bgm, peak = self.render("audible", preserve=True, music=False)
        assert speech > 0.02
        assert bgm < speech / 20
