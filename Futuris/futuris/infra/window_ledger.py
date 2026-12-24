"""Scheduler window ledger: a missed window stays missing through recovery.

UTP-141 (Futuris). Pure stdlib, local file only, caller-supplied clock values.

Each expected scheduler window gets a stable window id and exactly one
record. A window that passes with no run is recorded ``missed`` and stays
explicitly missing forever: a later successful run records its own output
under its own window id and timestamps, never rewriting older coverage and
never spawning a duplicate run for a window that already has a record.
Outputs are linked to their window id with actual measured counts; no
synthetic output is counted as real and no forecast-quality claim is made.
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

SCHEMA = "futuris.window_ledger.v1"
STATUSES = ("expected", "completed", "missed")


class WindowLedgerUnavailableError(RuntimeError):
    """Persisted ledger state is corrupt/unreadable; never reload as empty."""


class WindowConflictError(ValueError):
    """A window id was reused with different bounds."""


def _check_window(window_id: str, start: float, end: float) -> None:
    if not isinstance(window_id, str) or not window_id.strip():
        raise ValueError("window_id must be a non-empty string")
    if not (isinstance(start, (int, float)) and isinstance(end, (int, float))):
        raise ValueError("window bounds must be numbers")
    if end <= start:
        raise ValueError("window end must be after start")


class WindowLedger:
    """Durable per-window records in one atomic JSON file."""

    def __init__(self, path: str | Path) -> None:
        self._path = Path(path)
        self._windows: dict[str, dict[str, Any]] = {}
        if self._path.exists():
            try:
                data = json.loads(self._path.read_text(encoding="utf-8"))
                if data.get("schema") != SCHEMA or not isinstance(data.get("windows"), dict):
                    raise ValueError("bad schema")
                self._windows = data["windows"]
            except Exception as exc:
                raise WindowLedgerUnavailableError(f"corrupt window ledger: {exc}") from exc

    # -- persistence -----------------------------------------------------
    def _persist(self, windows: dict[str, dict[str, Any]]) -> None:
        payload = json.dumps({"schema": SCHEMA, "windows": windows}, sort_keys=True)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=str(self._path.parent), suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(payload)
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp, self._path)
        except BaseException:
            try:
                os.unlink(tmp)
            except OSError:
                pass
            raise

    def _commit(self, windows: dict[str, dict[str, Any]]) -> None:
        self._persist(windows)  # durability before in-memory commit
        self._windows = windows

    # -- recording -------------------------------------------------------
    def expect(self, window_id: str, start: float, end: float) -> dict[str, Any]:
        """Register an expected window. Idempotent; conflicting bounds rejected."""
        _check_window(window_id, start, end)
        existing = self._windows.get(window_id)
        if existing is not None:
            if existing["start"] != start or existing["end"] != end:
                raise WindowConflictError(f"window {window_id!r} already registered with different bounds")
            return dict(existing)
        windows = dict(self._windows)
        windows[window_id] = {
            "window_id": window_id, "start": start, "end": end,
            "status": "expected", "output_count": None,
            "run_started_at": None, "run_finished_at": None,
        }
        self._commit(windows)
        return dict(windows[window_id])

    def complete(self, window_id: str, *, output_count: int,
                 run_started_at: float, run_finished_at: float) -> dict[str, Any]:
        """Record a real run's output under its own window id.

        A completed window replay returns the original record (no duplicate
        run). A missed window can never be completed after the fact.
        """
        rec = self._windows.get(window_id)
        if rec is None:
            raise KeyError(f"unknown window {window_id!r}; register it with expect() first")
        if not isinstance(output_count, int) or isinstance(output_count, bool) or output_count < 0:
            raise ValueError("output_count must be a non-negative measured count")
        if run_finished_at < run_started_at:
            raise ValueError("run_finished_at before run_started_at")
        if rec["status"] == "completed":
            return dict(rec)  # replay: original receipt, no duplicate run
        if rec["status"] == "missed":
            raise WindowConflictError(
                f"window {window_id!r} is missed and stays missing; "
                "record recovery output under its own window id")
        windows = dict(self._windows)
        windows[window_id] = {**rec, "status": "completed",
                              "output_count": output_count,
                              "run_started_at": run_started_at,
                              "run_finished_at": run_finished_at}
        self._commit(windows)
        return dict(windows[window_id])

    def sweep(self, now: float) -> list[dict[str, Any]]:
        """Mark every expected window whose end has passed as missed.

        Returns the newly-missed records. Completed windows are untouched,
        so recovery never rewrites older coverage.
        """
        windows = dict(self._windows)
        newly = []
        for wid, rec in windows.items():
            if rec["status"] == "expected" and rec["end"] <= now:
                windows[wid] = {**rec, "status": "missed"}
                newly.append(dict(windows[wid]))
        if newly:
            self._commit(windows)
        return newly

    # -- reporting -------------------------------------------------------
    def get(self, window_id: str) -> dict[str, Any] | None:
        rec = self._windows.get(window_id)
        return dict(rec) if rec else None

    def coverage(self) -> dict[str, Any]:
        """Actual measured counts per status; missed stays explicitly missing."""
        counts = {s: 0 for s in STATUSES}
        outputs = 0
        for rec in self._windows.values():
            counts[rec["status"]] += 1
            if rec["status"] == "completed":
                outputs += rec["output_count"] or 0
        return {
            "schema": SCHEMA,
            "windows_total": len(self._windows),
            "completed": counts["completed"],
            "missed": counts["missed"],
            "expected": counts["expected"],
            "measured_output_count": outputs,
            "complete": counts["missed"] == 0 and counts["expected"] == 0,
            "missed_window_ids": sorted(
                w for w, r in self._windows.items() if r["status"] == "missed"),
        }
