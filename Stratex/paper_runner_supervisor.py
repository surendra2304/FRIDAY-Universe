"""
paper_runner_supervisor.py — Supervised background execution of the paper
forward runner (upgrade 3).

The paper forward experiment (forward_exp_001) stalled on 2026-08-18 because
the runner was a standalone script with no supervision. This module runs
paper_forward_runner.run() in a daemon thread, restarts it with capped
backoff if it dies, and writes a heartbeat file that the dashboard exposes
via /api/engine-health (paper_runner_status).

Isolation: pure additive module. The runner only touches paper_* files and
never places exchange orders. Disable with SUPERVISE_PAPER_RUNNER=0.
"""
import datetime
import os
import sys
import threading
import time
import traceback

from atomic_io import atomic_write_json, load_json_state
from logger import get_logger

logger = get_logger("paper_supervisor")

HEARTBEAT_FILE = os.getenv("PAPER_RUNNER_HEARTBEAT_FILE", "paper_runner_heartbeat.json")
MAX_BACKOFF_SECONDS = 300
HEARTBEAT_STALE_SECONDS = 180
HEARTBEAT_FUTURE_TOLERANCE_SECONDS = 30

_state = {
    "thread": None,
    "alive": False,
    "started_at": None,
    "restarts": 0,
    "last_error": None,
    "last_heartbeat_ts": None,
}
_lock = threading.Lock()


def _write_heartbeat(status, error=None):
    _state["last_heartbeat_ts"] = time.time()
    payload = {
        "status": status,
        "alive": _state["alive"],
        "pid": os.getpid(),
        "restarts": _state["restarts"],
        "started_at": _state["started_at"],
        "last_error": error or _state["last_error"],
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    try:
        atomic_write_json(HEARTBEAT_FILE, payload, indent=2, default=str)
    except Exception as e:  # heartbeat must never crash supervision
        logger.error(f"[PAPER_SUPERVISOR] heartbeat write failed: {e}")


def _heartbeat_watchdog(stop_event):
    """Write a RUNNING heartbeat every 30s while the runner thread is alive.

    Without this, the heartbeat only updates on state transitions and a
    healthy runner in its 60s poll loop looks DEAD once the heartbeat goes
    stale (>180s) — a monitoring false-negative observed on Render.
    """
    while not stop_event.wait(30):
        if _state["alive"]:
            _write_heartbeat("RUNNING")


def _supervise():
    backoff = 5
    while True:
        try:
            _state["alive"] = True
            _write_heartbeat("RUNNING")
            logger.info("[PAPER_SUPERVISOR] Starting paper_forward_runner.run()")
            from paper_forward_runner import run as runner_run
            runner_run()  # blocks for the lifetime of the experiment
            # A clean return means the experiment ended (e.g., kill switch)
            logger.warning("[PAPER_SUPERVISOR] paper runner returned; restarting in case of restartable exit")
        except BaseException as e:  # incl. SystemExit — otherwise restarts never happen
            _state["last_error"] = f"{type(e).__name__}: {e}"
            logger.error(f"[PAPER_SUPERVISOR] paper runner DIED: {e}\n{traceback.format_exc()}")
        finally:
            _state["alive"] = False
            _write_heartbeat("DEAD", _state["last_error"])
        # Cap restarts storm: 5s,10s,20s,...300s
        time.sleep(backoff)
        backoff = min(backoff * 2, MAX_BACKOFF_SECONDS)
        with _lock:
            _state["restarts"] += 1


def start_supervised_runner(force=False):
    """Start the supervised paper-runner thread once. Idempotent."""
    if os.getenv("SUPERVISE_PAPER_RUNNER", "1") != "1" and not force:
        logger.info("[PAPER_SUPERVISOR] Disabled via SUPERVISE_PAPER_RUNNER=0")
        _write_heartbeat("DISABLED")
        return False
    # Never start under pytest. PYTEST_CURRENT_TEST alone is NOT sufficient:
    # test modules import dashboard at collection time, before any test (and
    # therefore before that variable exists) — match the shadow scheduler's
    # stronger "pytest is loaded" guard.
    if (os.environ.get("PYTEST_CURRENT_TEST") or "pytest" in sys.modules) and not force:
        return False
    with _lock:
        t = _state["thread"]
        if t is not None and t.is_alive():
            return True
        _state["started_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        t = threading.Thread(target=_supervise, name="paper-runner-supervisor", daemon=True)
        _state["thread"] = t
        t.start()
        # Periodic heartbeat so a healthy polling runner is never marked DEAD by staleness
        if _state.get("watchdog_thread") is None or not _state["watchdog_thread"].is_alive():
            wd = threading.Thread(target=_heartbeat_watchdog,
                                  args=(threading.Event(),),
                                  name="paper-runner-heartbeat", daemon=True)
            _state["watchdog_thread"] = wd
            wd.start()
        logger.info("[PAPER_SUPERVISOR] Supervised paper runner thread started")
        return True


def _heartbeat_timestamp(value):
    """Parse writer timestamps, preserving the legacy naive-UTC representation."""
    if not isinstance(value, str) or not value.strip() or "T" not in value:
        raise ValueError("invalid heartbeat timestamp")
    stamp = datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=datetime.timezone.utc)
    return stamp


def get_status():
    """Report stored supervisor evidence, not an independent process probe."""
    if os.getenv("SUPERVISE_PAPER_RUNNER", "1") != "1":
        return {"paper_runner_status": "DISABLED", "restarts": 0}
    # Prefer the on-disk heartbeat (works across processes)
    try:
        hb = load_json_state(HEARTBEAT_FILE, expected_type=dict, quarantine=False).data
        stamp = _heartbeat_timestamp(hb["timestamp"])
        age = time.time() - stamp.timestamp()
        status = hb.get("status")
        restarts = hb.get("restarts")
        valid_restarts = type(restarts) is int and restarts >= 0
        reason = "reported_not_running"
        if status == "RUNNING":
            if age > HEARTBEAT_STALE_SECONDS:
                status, reason = "DEAD", "stale_heartbeat"
            elif age < -HEARTBEAT_FUTURE_TOLERANCE_SECONDS:
                status, reason = "DEAD", "future_heartbeat"
            elif (hb.get("alive") is not True or type(hb.get("pid")) is not int
                    or hb["pid"] <= 0 or not valid_restarts):
                status, reason = "DEAD", "inconsistent_heartbeat_identity"
            else:
                try:
                    started = _heartbeat_timestamp(hb.get("started_at"))
                except (TypeError, ValueError, OverflowError):
                    status, reason = "DEAD", "invalid_runner_start_timestamp"
                else:
                    if started > stamp:
                        status, reason = "DEAD", "invalid_runner_start_timestamp"
                    else:
                        reason = "reported_running"
        elif status not in {"DEAD", "DISABLED", "STOPPED"}:
            status, reason = "DEAD", "invalid_reported_status"
        return {
            "paper_runner_status": status,
            "paper_runner_status_reason": reason,
            "paper_runner_restarts": restarts if valid_restarts else None,
            "paper_runner_heartbeat_age_seconds": round(age, 1),
            "paper_runner_last_error": hb.get("last_error"),
        }
    except Exception:
        return {"paper_runner_status": "DEAD", "paper_runner_restarts": _state["restarts"],
                "paper_runner_status_reason": "heartbeat_read_unavailable"}
