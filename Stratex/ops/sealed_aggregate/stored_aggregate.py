"""Bounded read of the daemon's stored aggregate, NOT an attested wallet.

The daemon may republish old totals in a fresh heartbeat. The publication
instant and currently matching daemon PID do not attest when a venue read
occurred, currency, account scope, demo status, or reconciliation. Never
query a venue, inspect positions or ledgers, or initiate market analysis.
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
import math
import os
import stat
import subprocess
from typing import Any

import daemon_book

_MAX_AGE = 60
_MAX_BYTES = 1024 * 1024


class StoredAggregateUnavailable(ValueError):
    """Fixed reason from a known validation gate; no raw exception details."""


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate field")
        result[key] = value
    return result


def _reject_constant(_value):
    raise ValueError("nonfinite JSON")


def _read_heartbeat() -> tuple[dict[str, Any], float]:
    # Use the same priority convention as the daemon reader, but never
    # silently fall back after an existing candidate is malformed/stale.
    for path in daemon_book.daemon_heartbeat_candidates():
        try:
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        except FileNotFoundError:
            continue
        except OSError:
            raise StoredAggregateUnavailable("DAEMON_HEARTBEAT_UNAVAILABLE") from None
        try:
            with os.fdopen(fd, "rb") as file:
                before = os.fstat(file.fileno())
                if not stat.S_ISREG(before.st_mode) or not 0 < before.st_size <= _MAX_BYTES:
                    raise ValueError("not bounded regular file")
                raw = file.read(_MAX_BYTES + 1)
                after = os.fstat(file.fileno())
                if (len(raw) != before.st_size or
                        before.st_mtime_ns != after.st_mtime_ns or
                        before.st_size != after.st_size):
                    raise ValueError("heartbeat changed during read")
                payload = json.loads(raw, object_pairs_hook=_unique_object,
                                     parse_constant=_reject_constant)
            if type(payload) is not dict or payload.get("status") != "RUNNING":
                raise ValueError("heartbeat invalid")
            return payload, before.st_mtime
        except (OSError, ValueError, TypeError, OverflowError, RecursionError):
            raise StoredAggregateUnavailable("DAEMON_HEARTBEAT_UNAVAILABLE") from None
    raise StoredAggregateUnavailable("DAEMON_HEARTBEAT_UNAVAILABLE")


def _active_daemon_pid() -> int:
    """Read only the systemd main PID of the dedicated daemon; never execute it."""
    try:
        result = subprocess.run(
            ["systemctl", "show", "Stratex-Daemon.service", "--property=MainPID", "--value"],
            capture_output=True, text=True, check=True, timeout=1,
        )
        pid = int(result.stdout.strip())
        if pid <= 1 or not daemon_book.pid_alive(pid):
            raise ValueError("daemon unavailable")
        return pid
    except (OSError, subprocess.SubprocessError, ValueError, OverflowError):
        raise StoredAggregateUnavailable("DAEMON_PID_UNVERIFIED") from None


def _utc(value: Any) -> datetime:
    if type(value) is not str or not value or len(value) > 80:
        raise ValueError("invalid timestamp")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp lacks timezone")
    return parsed.astimezone(timezone.utc)


def _finite(value: Any) -> bool:
    try:
        return type(value) in (float, int) and math.isfinite(value)
    except (OverflowError, TypeError, ValueError):
        return False


def read_stored_aggregate() -> dict[str, Any]:
    """Return only current publication evidence, never a verified live wallet."""
    hb, mtime = _read_heartbeat()
    pid = hb.get("pid")
    if type(pid) is not int or pid <= 1 or pid != _active_daemon_pid():
        raise StoredAggregateUnavailable("DAEMON_PID_UNVERIFIED")
    now = datetime.now(timezone.utc)
    try:
        published = _utc(hb.get("timestamp"))
        if "updated_at" in hb and _utc(hb["updated_at"]) != published:
            raise ValueError("conflicting publication timestamps")
        age = (now - published).total_seconds()
        file_age = now.timestamp() - mtime
        if not (0 <= age <= _MAX_AGE and 0 <= file_age <= _MAX_AGE
                and abs(published.timestamp() - mtime) <= 5):
            raise ValueError("heartbeat stale")
    except (ValueError, TypeError, OverflowError, OSError):
        raise StoredAggregateUnavailable("DAEMON_PUBLICATION_UNVERIFIED") from None
    balance, equity = hb.get("total_balance"), hb.get("total_equity")
    if not _finite(balance) or not _finite(equity):
        raise StoredAggregateUnavailable("AGGREGATE_VALUES_UNVERIFIED")
    return {
        "schema": "stratex.stored_aggregate.v1",
        "source": "daemon_heartbeat",
        "evidence_scope": "legacy_daemon_stored_aggregate",
        "total_balance": balance,
        "total_equity": equity,
        "published_at": published.isoformat(),
        "heartbeat_age_seconds": age,
        "file_age_seconds": file_age,
        "read_at": now.isoformat(),
        "observed_at": None,
        "observation_status": "UNVERIFIED",
        "daemon_pid": pid,
        "daemon_pid_match": True,
        "currency_basis": None,
        "account_scope": "UNVERIFIED",
        "demo_attestation": "UNVERIFIED",
        "account_identity_verified": False,
        "wallet_ledger_reconciled": False,
        "reconciliation_status": "UNVERIFIED",
    }
