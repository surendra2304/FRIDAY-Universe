"""Run reviewed, disposable workflow checks without depending on a chat session."""
from __future__ import annotations

import argparse
import concurrent.futures
import fcntl
import hashlib
import json
import os
from pathlib import Path
import signal
import sqlite3
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
JOBS = {
    "forge-dag": ("Forge", (
        "tests/staged/test_offline_dag_store_resume.py",
        "tests/staged/test_offline_scheduler_invalid_plans.py",
    )),
    "stratex-demo": ("Stratex", ("tests/staged/test_offline_demo_fill_replay.py",)),
}
# Trusted, reviewed fixtures only. This is a guard against accidental egress,
# not a sandbox for hostile code. The service unit also isolates networking.
RUNNER = """
import os, sys, unittest
def contain(event, args):
    if event in ('socket.connect', 'socket.bind', 'socket.sendto',
                 'socket.getaddrinfo', 'socket.gethostbyname', 'socket.gethostbyaddr',
                 'subprocess.Popen', 'os.system', 'os.posix_spawn', 'os.exec'):
        raise PermissionError('external I/O is disabled in qualification')
sys.addaudithook(contain)
lane, *paths = sys.argv[1:]
sys.path.insert(0, lane)
suite = unittest.TestSuite()
for path in paths:
    suite.addTests(unittest.defaultTestLoader.discover(
        os.path.dirname(path), pattern=os.path.basename(path)))
result = unittest.TextTestRunner().run(suite)
sys.exit(0 if result.testsRun and not result.skipped and result.wasSuccessful() else 1)
"""
SCHEMA = """
CREATE TABLE IF NOT EXISTS receipt (
  revision TEXT NOT NULL, period INTEGER NOT NULL, slot INTEGER NOT NULL, lane TEXT NOT NULL,
  status TEXT NOT NULL, attempts INTEGER NOT NULL, started REAL NOT NULL, finished REAL,
  output_sha256 TEXT, diagnostic TEXT,
  PRIMARY KEY (revision, period, slot, lane)
);
"""
MAX_ATTEMPTS = 2
CASE_TIMEOUT = 45


def open_ledger(state):
    db = sqlite3.connect(state / "receipts.sqlite3")
    db.row_factory = sqlite3.Row
    db.execute(SCHEMA)
    return db


def prepare(db, revision, period, slot, now):
    # One retry for an interrupted *fixture* execution; no blocked run can
    # consume all subsequent cycles. Jobs for other lanes remain independent.
    for lane in JOBS:
        db.execute("INSERT OR IGNORE INTO receipt VALUES (?, ?, ?, ?, 'queued', 0, ?, NULL, NULL, NULL)",
                   (revision, period, slot, lane, now))
    db.execute("""UPDATE receipt SET status = 'interrupted', finished = ?
                  WHERE revision = ? AND period = ? AND status = 'running' AND attempts >= ?""",
               (now, revision, period, MAX_ATTEMPTS))
    # Keep current/interrupted work, but don't replay an abandoned old checkout.
    db.execute("""UPDATE receipt SET status = 'interrupted', finished = ?
                  WHERE status IN ('queued', 'running') AND started < ?""",
               (now, now - 30 * 86400))
    db.execute("DELETE FROM receipt WHERE finished < ?", (now - 30 * 86400,))
    pending = db.execute("""SELECT * FROM receipt WHERE revision = ? AND period = ?
                         AND slot <= ? AND status IN ('queued', 'running') ORDER BY slot, lane""",
                         (revision, period, slot)).fetchall()
    return pending


def run_fixture(lane, state):
    component, paths = JOBS[lane]
    root = ROOT / component
    with tempfile.TemporaryDirectory(prefix="fixture-", dir=state) as home:
        env = {
            "PATH": os.defpath, "HOME": home, "TMPDIR": home,
            "PYTHONNOUSERSITE": "1", "PYTHONDONTWRITEBYTECODE": "1",
            "APP_ENV": "testing", "FORGE_ENV": "testing",
        }
        process = subprocess.Popen(
            [sys.executable, "-I", "-B", "-c", RUNNER, str(root), *(str(root / p) for p in paths)],
            cwd=home, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        try:
            output, _ = process.communicate(timeout=CASE_TIMEOUT)
            status = "passed" if process.returncode == 0 else "failed"
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            output, _ = process.communicate()
            status = "timeout"
    return status, hashlib.sha256(output).hexdigest(), output[-2400:].decode(errors="replace") if status != "passed" else None


def work_cycle(db, state, revision, period, now):
    slot = int(now // period)
    with db:
        pending = prepare(db, revision, period, slot, now)
    # Only one check per lane at a time, even when recovering an older slot.
    seen = set()
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(JOBS)) as workers:
        running = {}
        for row in pending:
            lane = row["lane"]
            if lane in seen:
                continue
            seen.add(lane)
            key = (revision, period, row["slot"], lane)
            with db:
                db.execute("""UPDATE receipt SET status = 'running', attempts = attempts + 1, started = ?
                              WHERE revision = ? AND period = ? AND slot = ? AND lane = ?""",
                           (time.time(), *key))
            running[workers.submit(run_fixture, lane, state)] = key
        for future in concurrent.futures.as_completed(running):
            key = running[future]
            try:
                status, digest, diagnostic = future.result()
            except (OSError, ValueError) as exc:
                status, digest, diagnostic = "blocked", None, type(exc).__name__
            with db:
                db.execute("""UPDATE receipt SET status = ?, finished = ?, output_sha256 = ?, diagnostic = ?
                              WHERE revision = ? AND period = ? AND slot = ? AND lane = ?""",
                           (status, time.time(), digest, diagnostic, *key))
            print(json.dumps({"revision": revision, "slot": key[2], "lane": key[3],
                              "status": status, "production_verified": False}), flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage-state", type=Path, required=True)
    parser.add_argument("--period", type=int, default=300)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--once", action="store_true")
    mode.add_argument("--status", action="store_true")
    args = parser.parse_args(argv)
    if not 10 <= args.period <= 86400:
        parser.error("--period must be between 10 and 86400 seconds")
    state = args.stage_state.resolve()
    if state == ROOT or ROOT in state.parents:
        parser.error("stage state must be separate from the checkout")
    if args.status:
        with sqlite3.connect((state / "receipts.sqlite3").as_uri() + "?mode=ro", uri=True) as db:
            db.row_factory = sqlite3.Row
            for row in db.execute("SELECT * FROM receipt ORDER BY slot DESC, lane LIMIT 30"):
                print(json.dumps(dict(row) | {"production_verified": False}))
        return 0
    # Start only from an exact, reviewed checkout. No checkout/pull/deploy
    # actions are performed by the worker itself.
    git_env = {"PATH": os.defpath, "HOME": str(state), "GIT_CONFIG_NOSYSTEM": "1",
               "GIT_CONFIG_GLOBAL": os.devnull, "GIT_OPTIONAL_LOCKS": "0"}
    command = ["git", "-c", f"safe.directory={ROOT}"]
    revision = subprocess.check_output(
        command + ["rev-parse", "HEAD"], cwd=ROOT, env=git_env, text=True).strip()
    dirty = subprocess.check_output(
        command + ["status", "--porcelain", "-uno"], cwd=ROOT, env=git_env, text=True).strip()
    if dirty:
        parser.error("checkout has tracked changes; use a clean reviewed revision")
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (state / "worker.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("Qualification worker already owns this state", file=sys.stderr)
            return 3
        with open_ledger(state) as db:
            while True:
                now = time.time()
                work_cycle(db, state, revision, args.period, now)
                if args.once:
                    rows = db.execute(
                        "SELECT status FROM receipt WHERE revision = ? AND period = ? AND slot = ?",
                        (revision, args.period, int(now // args.period)),
                    ).fetchall()
                    return 0 if len(rows) == len(JOBS) and all(row["status"] == "passed" for row in rows) else 1
                time.sleep(min(5, args.period / 2))


if __name__ == "__main__":
    raise SystemExit(main())
