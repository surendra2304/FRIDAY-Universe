"""Real local rendering with owned generated pixels and synthetic tone only."""
from __future__ import annotations
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from array import array
from pathlib import Path
from unittest.mock import patch

from app.config import get_settings
from app.services.captions import write_ass
from app.services.renderer import render_video


def ffmpeg(*args):
    return subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", *args],
                          check=True, capture_output=True, timeout=35).stdout


def probe(path):
    return json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)],
                                     check=True, capture_output=True, timeout=15).stdout)


def audio_metrics(path):
    raw = ffmpeg("-ss", "0.2", "-i", str(path), "-t", "0.8", "-map", "0:a:0",
                 "-ac", "1", "-ar", "16000", "-f", "s16le", "-")
    samples = array("h")
    samples.frombytes(raw)
    assert len(samples) > 10000
    crossings = sum(a < 0 <= b for a, b in zip(samples, samples[1:]))
    hz = crossings * 16000 / len(samples)
    rms = (sum(x*x for x in samples) / len(samples)) ** 0.5
    return hz, rms


def gray_frame(path, t):
    return ffmpeg("-ss", str(t), "-i", str(path), "-frames:v", "1",
                  "-vf", "scale=135:240,format=gray", "-f", "rawvideo", "-")


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs local FFmpeg")
class AtomicSubtitleRender(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.data = self.root / "data"
        self.media = self.root / "media"
        self.renders = self.root / "renders"
        for folder in (self.data, self.media, self.renders):
            folder.mkdir()
        env = patch.dict(os.environ, {
            "PATH": os.environ.get("PATH", ""),
            "APP_ENV": "development", "DATA_DIR": str(self.data), "MEDIA_DIR": str(self.media),
            "RENDER_DIR": str(self.renders), "MAX_RENDER_SECONDS": "35",
        }, clear=True)
        env.start()
        self.addCleanup(env.stop)
        get_settings.cache_clear()
        self.addCleanup(get_settings.cache_clear)

    def test_actual_render_burns_timed_caption_and_preserves_source_tone(self):
        source = self.media / "owned-source.mp4"
        ffmpeg("-f", "lavfi", "-i", "color=c=black:s=180x320:r=10",
               "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=16000",
               "-t", "1.5", "-c:v", "libx264", "-threads", "1", "-c:a", "aac", str(source))
        caption = write_ass([{"start_seconds": 0.3, "end_seconds": 1.0, "text": "OWNED TEST CAPTION"}],
                            self.data / "owned.ass")
        final = self.renders / "owned-preview.mp4"
        self.assertEqual(Path(render_video(source, final, "shorts", subtitle_file=caption,
                                            cpu_threads=1, max_memory_mb=2048)), final)
        streams = probe(final)["streams"]
        video = next(stream for stream in streams if stream["codec_type"] == "video")
        self.assertEqual((video["width"], video["height"]), (1080, 1920))
        self.assertEqual(sum(s["codec_type"] == "audio" for s in streams), 1)
        before, during, after = [gray_frame(final, t) for t in (0.1, 0.5, 1.1)]
        self.assertEqual(len(before), 135 * 240)
        self.assertEqual(len(during), len(before))
        self.assertEqual(len(after), len(before))
        self.assertGreater(sum(v > 60 for v in during), 50)
        self.assertLess(sum(v > 60 for v in before), 3)
        self.assertLess(sum(v > 60 for v in after), 3)
        source_hz, source_rms = audio_metrics(source)
        rendered_hz, rendered_rms = audio_metrics(final)
        self.assertLess(abs(rendered_hz - source_hz), 4)
        self.assertGreater(source_rms, 10)
        self.assertTrue(0.80 < rendered_rms / source_rms < 1.20)
        self.assertEqual(list(self.renders.iterdir()), [final])
        print(json.dumps({"render":"1080x1920","timed_caption_checked":True,
                          "source_hz":source_hz,"rendered_hz":rendered_hz,
                          "rms_ratio":round(rendered_rms/source_rms,4),"narration_added":False}))

    def test_failed_replacement_does_not_remove_previously_received_file(self):
        source = self.media / "corrupt-owned-input.mp4"
        source.write_bytes(b"not a media file")
        final = self.renders / "previous-preview.mp4"
        baseline = b"previous independent fixture artifact"
        final.write_bytes(baseline)
        with self.assertRaises(RuntimeError):
            render_video(source, final, "shorts", cpu_threads=1, max_memory_mb=2048)
        self.assertTrue(final.is_file())
        self.assertEqual(final.read_bytes(), baseline)
        self.assertEqual(list(self.renders.iterdir()), [final])

    def test_timeout_hides_partial_file_and_preserves_previous_result(self):
        source = self.media / "owned-input.mp4"
        source.write_bytes(b"fake fixture source for controlled timeout")
        final = self.renders / "previous-preview.mp4"
        previous = b"previous complete fixture"
        final.write_bytes(previous)

        def timed_out(command, **kwargs):
            candidate = Path(command[-1])
            self.assertNotEqual(candidate, final)
            self.assertEqual(final.read_bytes(), previous)
            candidate.write_bytes(b"partial bytes for this attempt only")
            raise subprocess.TimeoutExpired(command, 1)

        with patch("app.services.renderer.subprocess.run", side_effect=timed_out):
            with self.assertRaisesRegex(RuntimeError, "Render exceeded"):
                render_video(source, final, "shorts")
        self.assertEqual(final.read_bytes(), previous)
        self.assertEqual(list(self.renders.iterdir()), [final])

    def test_worker_failed_retry_keeps_the_last_playable_candidate(self):
        from sqlalchemy import func, select
        from sqlalchemy.orm import sessionmaker

        from app import database
        from app.models import Asset, PublishJob, RenderJob, Source

        # Another test may have imported the module while its own temporary
        # database was active. Bind this check to its own database regardless
        # of module import order, including the worker's import-time bootstrap.
        engine = database.make_engine(f"sqlite:///{self.data / 'worker-retry.db'}")
        self.addCleanup(engine.dispose)
        database.Base.metadata.create_all(bind=engine)
        with patch.object(database, "engine", engine):
            from app import worker
        if worker.engine is engine:
            worker.engine = database.engine
        sessions = sessionmaker(bind=engine, autoflush=False)
        source_file = self.media / "owned-source.mp4"
        ffmpeg("-f", "lavfi", "-i", "color=c=black:s=180x320:r=10",
               "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=16000",
               "-t", "1.5", "-c:v", "libx264", "-threads", "1", "-c:a", "aac", str(source_file))
        options = {"subtitle_segments": [
            {"start_seconds": 0.3, "end_seconds": 1.0, "text": "OWNED RECOVERY CHECK"}
        ]}
        with patch.object(worker, "settings", get_settings()), patch.object(
            worker.settings, "render_max_memory_mb", 2048
        ), patch.object(worker, "SessionLocal", sessions), patch.object(
            worker, "process_publish_job", side_effect=AssertionError("no publish"),
        ) as pub:
            with worker.SessionLocal() as db:
                source = Source(title="Owned synthetic fixture", platform="manual",
                                license_name="Fixture owner permission",
                                permission_reference="Owned synthetic checkout-free media fixture",
                                rights_verified=True)
                db.add(source)
                db.flush()
                asset = Asset(source_id=source.id, title="Owned fixture asset",
                              file_path=str(source_file), rights_verified=True)
                db.add(asset)
                db.flush()
                job = RenderJob(asset_id=asset.id, preset="shorts", status="queued",
                                options_json=json.dumps(options))
                db.add(job)
                db.commit()
                job_id = job.id

            self.assertTrue(worker.run_once())
            with worker.SessionLocal() as db:
                job = db.get(RenderJob, job_id)
                self.assertEqual(job.status, "completed")
                self.assertEqual(job.attempts, 1)
                artifact = Path(job.output_path)
                original = artifact.read_bytes()
                self.assertGreater(len(original), 1000)
                self.assertGreater(sum(value > 60 for value in gray_frame(artifact, 0.5)), 50)
                job.status = "queued"
                db.commit()

            source_file.write_bytes(b"corrupt owned source fixture")
            self.assertTrue(worker.run_once())
            with worker.SessionLocal() as db:
                job = db.get(RenderJob, job_id)
                self.assertEqual(job.status, "failed")
                self.assertEqual(job.attempts, 2)
                self.assertEqual(db.scalar(select(func.count()).select_from(PublishJob)), 0)
            self.assertTrue(artifact.is_file())
            self.assertEqual(artifact.read_bytes(), original)
            self.assertEqual(list(self.renders.iterdir()), [artifact])
            pub.assert_not_called()

    def test_queued_render_runs_unattended_and_restart_preserves_prior_artifact(self):
        from contextlib import contextmanager
        import sys
        from time import monotonic, sleep
        from sqlalchemy import create_engine, func, select
        from sqlalchemy.orm import Session

        from app.database import Base
        from app.models import Asset, PublishJob, RenderJob, Source

        source_file = self.media / "owned-queue-source.mp4"
        ffmpeg("-f", "lavfi", "-i", "color=c=black:s=180x320:r=10",
               "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=16000",
               "-t", "1.5", "-c:v", "libx264", "-threads", "1", "-c:a", "aac", str(source_file))
        url = f"sqlite:///{self.data / 'worker-queue.sqlite'}"
        engine = create_engine(url)
        self.addCleanup(engine.dispose)
        Base.metadata.create_all(engine)
        with Session(engine) as db:
            source = Source(title="Owned queue fixture", platform="manual",
                            license_name="Fixture owner permission",
                            permission_reference="Owned synthetic queue fixture media",
                            rights_verified=True)
            db.add(source)
            db.flush()
            asset = Asset(source_id=source.id, title="Owned queue asset",
                          file_path=str(source_file), rights_verified=True)
            db.add(asset)
            db.flush()
            job = RenderJob(asset_id=asset.id, preset="shorts", status="queued", options_json=json.dumps({
                "subtitle_segments": [
                    {"start_seconds": 0.3, "end_seconds": 1.0, "text": "OWNED QUEUE CAPTION"}
                ],
            }))
            db.add(job)
            db.commit()
            job_id = job.id

        @contextmanager
        def worker_process(name):
            env = dict(os.environ, DATABASE_URL=url, MEDIA_DATABASE_URL="",
                       PYTHONPATH=os.pathsep.join(path for path in sys.path if path),
                       WORKER_POLL_SECONDS="0.5", RENDER_MAX_MEMORY_MB="2048")
            log_path = self.root / f"{name}.log"
            with log_path.open("w") as log:
                process = subprocess.Popen(
                    [sys.executable, "-m", "app.worker"],
                    cwd=self.root, env=env, stdout=log, stderr=subprocess.STDOUT,
                )
                try:
                    yield process, log_path
                finally:
                    if process.poll() is None:
                        process.terminate()
                        try:
                            process.wait(timeout=4)
                        except subprocess.TimeoutExpired:
                            process.kill()
                            process.wait(timeout=4)

        def wait_for_terminal(process, log, expected, attempts):
            until = monotonic() + 18
            while monotonic() < until and process.poll() is None:
                with Session(engine) as db:
                    job = db.get(RenderJob, job_id)
                    if job.status in {"completed", "failed"}:
                        self.assertEqual(job.status, expected, log.read_text())
                        self.assertEqual(job.attempts, attempts)
                        self.assertEqual(db.scalar(select(func.count()).select_from(PublishJob)), 0)
                        return Path(job.output_path)
                sleep(0.04)
            self.fail(log.read_text())

        with worker_process("initial") as (first, log):
            artifact = wait_for_terminal(first, log, "completed", 1)
            original = artifact.read_bytes()
            self.assertGreater(sum(value > 60 for value in gray_frame(artifact, 0.5)), 50)

        source_file.write_bytes(b"interrupted from an owned fixture source")
        with Session(engine) as db:
            db.get(RenderJob, job_id).status = "queued"
            db.commit()

        with worker_process("restarted") as (second, log):
            self.assertNotEqual(first.pid, second.pid)
            wait_for_terminal(second, log, "failed", 2)
            self.assertEqual(artifact.read_bytes(), original)
            self.assertEqual(list(self.renders.iterdir()), [artifact])
