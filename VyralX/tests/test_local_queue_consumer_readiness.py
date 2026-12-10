"""An actual VyralX HTTP process must expose its in-process queue failures."""
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
from time import monotonic, sleep

import httpx
import pytest

WORKER = r"""
import os, socket, sys
from pathlib import Path
from app import main, worker
import uvicorn

real = worker.run_once
def run_once():
    if not Path(os.environ["OWNED_QUEUE_RELEASE"]).exists():
        raise RuntimeError("owned simulated queue dependency failure")
    return real()
worker.run_once = run_once
listener = socket.socket(fileno=int(sys.argv[1]))
uvicorn.Server(uvicorn.Config(main.app, log_level="error", ws="none")).run(sockets=[listener])
"""


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="needs real local FFmpeg for /ready")
def test_in_process_queue_failure_and_recovery_are_observable_through_http(tmp_path: Path):
    base = tmp_path
    release = base / "restore-owned-fixture"
    log_path = base / "vyralx-http.log"
    env = {
        "HOME": str(base), "PATH": os.environ["PATH"],
        "PYTHONPATH": os.pathsep.join(p for p in sys.path if p),
        "APP_ENV": "development", "DATA_DIR": str(base / "data"),
        "DATABASE_URL": f"sqlite:///{base / 'owned-queue.sqlite'}",
        "FFMPEG_BIN": str(shutil.which("ffmpeg")), "QUEUE_WORKER_ENABLED": "true",
        "WORKER_REQUIRED": "false", "WORKER_POLL_SECONDS": "0.5",
        "OWNED_QUEUE_RELEASE": str(release),
    }
    with socket.socket() as listener, log_path.open("w") as log:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        port = listener.getsockname()[1]
        process = subprocess.Popen(
            [sys.executable, "-c", WORKER, str(listener.fileno())],
            env=env, cwd=base, pass_fds=(listener.fileno(),),
            stdout=log, stderr=subprocess.STDOUT,
        )
        listener.close()
        try:
            with httpx.Client(base_url=f"http://127.0.0.1:{port}", trust_env=False, timeout=1) as client:
                def observe(route, predicate):
                    deadline = monotonic() + 9
                    last = None
                    while monotonic() < deadline and process.poll() is None:
                        try:
                            response = client.get(route)
                            last = (response.status_code, response.text)
                            if predicate(response):
                                return response
                        except httpx.TransportError:
                            pass
                        sleep(0.025)
                    raise AssertionError((last, log_path.read_text()[-2000:]))

                observe("/health", lambda res: res.status_code == 200)
                observed = observe("/ready", lambda res: res.json().get("queue_consumer", {}).get("state") == "degraded")
                assert observed.status_code == 503
                assert observed.json()["worker"] == "not_required"
                release.touch()
                recovered = observe("/ready", lambda res: res.status_code == 200)
                assert recovered.json()["queue_consumer"] == {"state": "healthy", "ready": True}
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=3)
