"""Cached bounded dependency probe (stdlib only).

/health and /ready must not pay two sequential Oracle probes per call
(measured ~2.7s). The result is cached for a short TTL, refresh runs in
a single background thread (guard-busy serves the last result labelled
stale with its age), and a hard wait bound caps the first/cold call.
Stale is never faked fresh: age rides along in meta().
"""
import os
import threading
import time


def env_seconds(name, default, low, high):
    try:
        value = float(os.getenv(name, "") or default)
    except (TypeError, ValueError):
        return float(default)
    if value != value or value in (float("inf"), float("-inf")):
        return float(default)
    return max(float(low), min(float(high), value))


class CachedResult:
    """Thread-safe TTL cache around a live probe callable returning a dict."""

    def __init__(self, live, ttl_env, timeout_env, default_ttl=20, default_timeout=2.5):
        self._live = live
        self._ttl_env = ttl_env
        self._timeout_env = timeout_env
        self._default_ttl = default_ttl
        self._default_timeout = default_timeout
        self._lock = threading.Lock()
        self._result = None
        self._checked_at = None
        self._refreshing = False

    def reset(self):
        with self._lock:
            self._result = None
            self._checked_at = None
            self._refreshing = False

    def _refresh(self):
        try:
            result = self._live()
            with self._lock:
                self._result = result
                self._checked_at = time.monotonic()
        finally:
            with self._lock:
                self._refreshing = False

    def meta(self):
        ttl = env_seconds(self._ttl_env, self._default_ttl, 5, 60)
        wait = env_seconds(self._timeout_env, self._default_timeout, 0.5, 10)
        now = time.monotonic()
        with self._lock:
            checked_at = self._checked_at
            stale = checked_at is None or (now - checked_at) >= ttl
            start = stale and not self._refreshing
            if start:
                self._refreshing = True
        if start:
            worker = threading.Thread(
                target=self._refresh, name="vyralx-probe-refresh", daemon=True
            )
            worker.start()
            if checked_at is None:
                worker.join(wait)  # cold call: bounded wait for first result
        now = time.monotonic()
        with self._lock:
            checked_at = self._checked_at
            age = None if checked_at is None else max(0.0, now - checked_at)
            return {
                "result": self._result,
                "age_seconds": age,
                "stale": bool(age is None or age >= ttl),
                "refreshing": self._refreshing,
            }
