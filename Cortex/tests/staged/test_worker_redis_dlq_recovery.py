"""Cortex worker-process recovery against a disposable loopback Redis."""

import asyncio
import os
from pathlib import Path
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time

import pytest
import redis


def wait_until(probe, timeout=8):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            if probe():
                return
        except redis.ConnectionError:
            pass
        time.sleep(0.025)
    raise AssertionError("Expected worker/Redis condition did not occur before deadline")


def stop(process):
    if process is not None and process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=3)


def test_worker_recovers_pending_poison_after_dlq_storage_returns(monkeypatch):
    binary = shutil.which(os.getenv("CORTEX_TEST_REDIS_SERVER", "redis-server"))
    if not binary:
        pytest.skip("requires a local redis-server executable")

    root = Path(__file__).resolve().parents[2]
    packages = list(root.glob("packages/*/src")) + list(root.glob("apps/*/src"))
    with tempfile.TemporaryDirectory(prefix="cortex-dlq-", dir="/tmp") as tmp:
        work = Path(tmp)
        with socket.socket() as reservation:
            reservation.bind(("127.0.0.1", 0))
            port = reservation.getsockname()[1]
        password = secrets.token_hex(16)
        url = f"redis://:{password}@127.0.0.1:{port}/0"
        broker = subprocess.Popen(
            [binary, "--bind", "127.0.0.1", "--port", str(port), "--requirepass", password,
             "--save", "", "--appendonly", "no", "--dir", tmp],
            cwd=tmp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        stream, group, dlq = "fixture:events", "fixture-worker", "fixture:quarantine"
        client = redis.Redis.from_url(url, decode_responses=True, protocol=2)
        worker = None

        def start_worker(name):
            env = {
                "PATH": os.environ.get("PATH", ""),
                "HOME": tmp,
                "PYTHONPATH": os.pathsep.join([str(root), *(str(p) for p in packages), *sys.path]),
                "APP_ENV": "development",
                "DATABASE_URL": f"sqlite+aiosqlite:///{work / 'cortex.db'}",
                "REDIS_URL": url,
                "REDIS_EVENT_STREAM": stream,
                "REDIS_CONSUMER_GROUP": group,
                "REDIS_DLQ_STREAM": dlq,
                "REDIS_CONSUMER_NAME": name,
                "WORKER_MAX_DELIVERY_ATTEMPTS": "2",
                "WORKER_PEL_RECOVERY_INTERVAL_SECONDS": "0.08",
                "WORKER_PEL_MIN_IDLE_MS": "30",
            }
            with (work / f"{name}.log").open("w") as log:
                return subprocess.Popen(
                    [sys.executable, "-m", "cortex_worker.main"],
                    cwd=tmp, env=env, stdout=log, stderr=subprocess.STDOUT,
                )

        try:
            wait_until(client.ping)
            # A wrong-type key models a DLQ that cannot accept writes while the
            # source stream and acknowledgments are still available.
            client.set(dlq, "unavailable")
            worker = start_worker("initial")
            payload = "{malformed fixture"
            event_id = client.xadd(stream, {"payload": payload})

            log = work / "initial.log"
            wait_until(lambda: log.exists() and "Failed to quarantine message" in log.read_text())
            # Make the restarted worker use its persisted delivery cap, not
            # counters from the original process.
            wait_until(lambda: any(row["times_delivered"] >= 2 for row in
                                   client.xpending_range(stream, group, "-", "+", 10)))
            stop(worker)
            assert client.xpending(stream, group)["pending"] == 1

            client.delete(dlq)
            worker = start_worker("restarted")
            wait_until(lambda: client.type(dlq) == "stream" and client.xpending(stream, group)["pending"] == 0)
            stop(worker)
            worker = start_worker("replay-check")
            replay_log = work / "replay-check.log"
            wait_until(lambda: replay_log.exists() and "autonomous worker listening" in replay_log.read_text())
            rows = client.xrange(dlq)
            assert len(rows) == 1
            assert rows[0][1]["original_message_id"] == event_id
            assert rows[0][1]["payload"] == payload
            assert client.xpending(stream, group)["pending"] == 0
            stop(worker)

            # Now exercise the window where Redis has written the quarantine
            # entry but the client observes a failed acknowledgment. The
            # legacy split write/ack is interrupted before XACK; the revised
            # operation receives the same failure after Redis executes EVAL.
            from cortex_worker import main as worker_main
            from redis import asyncio as aioredis

            monkeypatch.setattr(worker_main, "STREAM_NAME", stream)
            monkeypatch.setattr(worker_main, "CONSUMER_GROUP", group)
            monkeypatch.setattr(worker_main, "DLQ_STREAM", dlq)
            interrupted_id = client.xadd(stream, {"payload": payload})
            assert client.xreadgroup(group, "interrupted", {stream: ">"}, count=1)

            async def interrupt_reply_then_repeat():
                async with aioredis.Redis.from_url(url, decode_responses=True, protocol=2) as backend:
                    class InterruptedReply:
                        async def eval(self, *args):
                            await backend.eval(*args)
                            raise ConnectionError("reply lost after Redis executed the command")

                        async def xadd(self, *args):
                            return await backend.xadd(*args)

                        async def xack(self, *args):
                            raise ConnectionError("acknowledgment interrupted after dead-letter write")

                    try:
                        confirmed = await worker_main.quarantine_and_ack(
                            InterruptedReply(), interrupted_id, payload, "fixture", {},
                        )
                    except ConnectionError:
                        confirmed = False
                    assert not confirmed

                    # Retry using a fresh caller without relying on client memory.
                    assert await worker_main.quarantine_and_ack(
                        backend, interrupted_id, payload, "fixture", {},
                    )

            asyncio.run(interrupt_reply_then_repeat())
            worker = start_worker("lost-reply-reopen")
            reopen_log = work / "lost-reply-reopen.log"
            wait_until(lambda: reopen_log.exists()
                       and "autonomous worker listening" in reopen_log.read_text())
            ids = [fields["original_message_id"] for _, fields in client.xrange(dlq)]
            assert ids.count(interrupted_id) == 1, ids
            assert client.xpending(stream, group)["pending"] == 0
        finally:
            stop(worker)
            client.close()
            stop(broker)
