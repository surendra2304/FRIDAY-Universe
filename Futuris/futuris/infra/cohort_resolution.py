"""Frozen synthetic cohort resolution: every forecast resolved or stated why.

UTP-168 (Futuris). Pure stdlib, local file only, caller-supplied clock
values. Synthetic fixtures only: this module makes no real forecast, no
historical-membership claim and no production claim.

A cohort is sealed (immutable) before evaluation. Resolution gives each
member exactly one outcome status:

- ``resolved``: eligible observations exist; the observed value is the
  median of observations at the last eligible timestamp (median-of-last-
  eligible-timestamp rule), with the tie range recorded. Only resolved
  members get a numeric score row (absolute error).
- ``deferred``: no eligible observation (missing, only pre-window,
  post-expiry or future observations). Deferred is never scored as zero.
- ``excluded``: fleet/capacity targets, excluded by their own rule and
  never silently treated as synthetic cohort members.

Replay (including a duplicate resolution attempt, after reopening the
store) returns the stored outcomes/scores unchanged.
"""

from __future__ import annotations

import json
import os
import statistics
import tempfile
from pathlib import Path
from typing import Any

SCHEMA = "futuris.cohort_resolution.v1"
STATUSES = ("resolved", "deferred", "excluded")
EXCLUDED_KINDS = ("fleet", "capacity")


class CohortUnavailableError(RuntimeError):
    """Persisted cohort state is corrupt/unreadable; never reload as empty."""


class CohortConflictError(ValueError):
    """A sealed cohort id was reused with different membership."""


def _num(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    return float(value)


def _member(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise ValueError("member must be an object")
    fid = raw.get("forecast_id")
    if not isinstance(fid, str) or not fid.strip():
        raise ValueError("forecast_id must be a non-empty string")
    target = raw.get("target")
    if not isinstance(target, str) or not target.strip():
        raise ValueError("target must be a non-empty string")
    kind = raw.get("target_kind", "synthetic")
    if not isinstance(kind, str) or not kind.strip():
        raise ValueError("target_kind must be a non-empty string")
    start = _num(raw.get("window_start"), "window_start")
    expiry = _num(raw.get("horizon_expiry"), "horizon_expiry")
    if expiry < start:
        raise ValueError("horizon_expiry must not precede window_start")
    return {
        "forecast_id": fid,
        "target": target,
        "target_kind": kind,
        "forecast_value": _num(raw.get("forecast_value"), "forecast_value"),
        "window_start": start,
        "horizon_expiry": expiry,
    }


class CohortStore:
    """Durable sealed cohorts + outcomes in one atomic JSON file."""

    def __init__(self, path: str | Path) -> None:
        self._path = Path(path)
        self._cohorts: dict[str, dict[str, Any]] = {}
        if self._path.exists():
            try:
                data = json.loads(self._path.read_text(encoding="utf-8"))
                if data.get("schema") != SCHEMA or not isinstance(data.get("cohorts"), dict):
                    raise ValueError("bad schema")
                self._cohorts = data["cohorts"]
            except Exception as exc:
                raise CohortUnavailableError(f"corrupt cohort store: {exc}") from exc

    def _persist(self, cohorts: dict[str, dict[str, Any]]) -> None:
        payload = json.dumps({"schema": SCHEMA, "cohorts": cohorts}, sort_keys=True)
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

    def _commit(self, cohorts: dict[str, dict[str, Any]]) -> None:
        self._persist(cohorts)  # durability before in-memory commit
        self._cohorts = cohorts

    def seal(self, cohort_id: str, version: str, members: list[dict[str, Any]]) -> dict[str, Any]:
        """Seal a synthetic cohort before evaluation; immutable thereafter."""
        if not isinstance(cohort_id, str) or not cohort_id.strip():
            raise ValueError("cohort_id must be a non-empty string")
        if not isinstance(version, str) or not version.strip():
            raise ValueError("version must be a non-empty string")
        if not members:
            raise ValueError("cohort must have at least one member")
        norm = [_member(m) for m in members]
        ids = [m["forecast_id"] for m in norm]
        if len(set(ids)) != len(ids):
            raise ValueError("duplicate forecast_id in cohort")
        record = {
            "cohort_id": cohort_id,
            "version": version,
            "synthetic": True,
            "historical_claim": False,
            "members": norm,
            "outcomes": None,
            "scores": None,
        }
        existing = self._cohorts.get(cohort_id)
        if existing is not None:
            if existing["version"] == version and existing["members"] == norm:
                return json.loads(json.dumps(existing))  # replay: original
            raise CohortConflictError(f"cohort {cohort_id} already sealed differently")
        cohorts = json.loads(json.dumps(self._cohorts))
        cohorts[cohort_id] = record
        self._commit(cohorts)
        return json.loads(json.dumps(record))

    def resolve(
        self,
        cohort_id: str,
        observations: list[dict[str, Any]],
        evaluated_at: float,
    ) -> dict[str, Any]:
        """Resolve every member exactly once, or state why not. Idempotent."""
        record = self._cohorts.get(cohort_id)
        if record is None:
            raise KeyError(f"unknown cohort {cohort_id}")
        if record["outcomes"] is not None:
            return self._result(record)  # duplicate attempt / replay: unchanged
        evaluated_at = _num(evaluated_at, "evaluated_at")
        by_target: dict[str, list[dict[str, Any]]] = {}
        for raw in observations or []:
            if not isinstance(raw, dict):
                raise ValueError("observation must be an object")
            target = raw.get("target")
            if not isinstance(target, str) or not target.strip():
                raise ValueError("observation target must be a non-empty string")
            by_target.setdefault(target, []).append(
                {
                    "target": target,
                    "timestamp": _num(raw.get("timestamp"), "timestamp"),
                    "value": _num(raw.get("value"), "value"),
                }
            )
        outcomes: list[dict[str, Any]] = []
        scores: list[dict[str, Any]] = []
        for m in record["members"]:
            base = {
                "forecast_id": m["forecast_id"],
                "target": m["target"],
                "target_kind": m["target_kind"],
                "forecast_value": m["forecast_value"],
            }
            if m["target_kind"] in EXCLUDED_KINDS:
                outcomes.append(
                    {
                        **base,
                        "status": "excluded",
                        "reason": "fleet_capacity_target_excluded",
                        "observed_value": None,
                    }
                )
                continue
            obs = by_target.get(m["target"], [])
            eligible = [
                o
                for o in obs
                if m["window_start"] <= o["timestamp"] <= m["horizon_expiry"]
                and o["timestamp"] <= evaluated_at
            ]
            if not eligible:
                if not obs:
                    reason = "missing_observations"
                elif all(o["timestamp"] > evaluated_at for o in obs):
                    reason = "only_future_observations"
                else:
                    reason = "no_eligible_observations"
                outcomes.append(
                    {
                        **base,
                        "status": "deferred",
                        "reason": reason,
                        "observed_value": None,
                        "pre_window": sum(1 for o in obs if o["timestamp"] < m["window_start"]),
                        "post_expiry": sum(1 for o in obs if o["timestamp"] > m["horizon_expiry"]),
                        "future": sum(1 for o in obs if o["timestamp"] > evaluated_at),
                    }
                )
                continue
            last_ts = max(o["timestamp"] for o in eligible)
            tie = sorted(o["value"] for o in eligible if o["timestamp"] == last_ts)
            observed = float(statistics.median(tie))
            outcomes.append(
                {
                    **base,
                    "status": "resolved",
                    "reason": "last_eligible_timestamp_median",
                    "observed_value": observed,
                    "observed_range": [tie[0], tie[-1]],
                    "observed_at": last_ts,
                    "tie_count": len(tie),
                }
            )
            scores.append(
                {
                    "forecast_id": m["forecast_id"],
                    "score": abs(m["forecast_value"] - observed),
                    "metric": "absolute_error",
                }
            )
        cohorts = json.loads(json.dumps(self._cohorts))
        cohorts[cohort_id]["outcomes"] = outcomes
        cohorts[cohort_id]["scores"] = scores
        cohorts[cohort_id]["evaluated_at"] = evaluated_at
        self._commit(cohorts)
        return self._result(cohorts[cohort_id])

    @staticmethod
    def _result(record: dict[str, Any]) -> dict[str, Any]:
        outcomes = record["outcomes"] or []
        counts = {s: sum(1 for o in outcomes if o["status"] == s) for s in STATUSES}
        return {
            "cohort_id": record["cohort_id"],
            "version": record["version"],
            "synthetic": True,
            "historical_claim": False,
            "member_count": len(record["members"]),
            "counts": counts,
            "outcomes": json.loads(json.dumps(outcomes)),
            "scores": json.loads(json.dumps(record["scores"] or [])),
        }
