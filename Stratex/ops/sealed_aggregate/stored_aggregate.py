"""Systemd OpenFile-only reader for the isolated aggregate publisher.

No pathname open, project-tree access, sibling state reads, or signals.
Every oneshot receives a new read-only heartbeat descriptor from PID1.
"""
from __future__ import annotations

from datetime import datetime, timezone
import fcntl
import json
import math
import os
import stat
import subprocess
from typing import Any

_MAX_AGE=60
_MAX_BYTES=1024*1024
_EXPECTED_PATH="/opt/friday_universe/Stratex/state/daemon_heartbeat.json"
_EXPECTED_UID=1000  # Exact S4 owner preflight; different owner fails closed.
_EXPECTED_GID=1000


class StoredAggregateUnavailable(ValueError):
    """Fixed rejection reason; no heartbeat or raw exception in output."""


def _unique_object(pairs):
    result={}
    for k,v in pairs:
        if k in result:
            raise ValueError("duplicate field")
        result[k]=v
    return result


def _reject_constant(_):
    raise ValueError("nonfinite JSON")


def _read_fd(fd, expected_path, expected_uid, expected_gid):
    """Consume exactly one regular, read-only, non-replaced named descriptor."""
    try:
        link=f"/proc/self/fd/{fd}"
        before=os.fstat(fd)
        if (fcntl.fcntl(fd,fcntl.F_GETFL)&os.O_ACCMODE)!=os.O_RDONLY:
            raise ValueError("not read only")
        if (os.readlink(link)!=expected_path or not stat.S_ISREG(before.st_mode)
                or before.st_uid!=expected_uid or before.st_gid!=expected_gid
                or before.st_mode & 0o022 or before.st_nlink!=1
                or not 0<before.st_size<=_MAX_BYTES):
            raise ValueError("invalid descriptor identity")
        os.lseek(fd,0,os.SEEK_SET)
        with os.fdopen(os.dup(fd),"rb") as file:
            raw=file.read(_MAX_BYTES+1)
            after=os.fstat(file.fileno())
        if (os.readlink(link)!=expected_path or after.st_nlink!=1
                or before.st_dev!=after.st_dev or before.st_ino!=after.st_ino
                or before.st_uid!=after.st_uid or before.st_gid!=after.st_gid
                or before.st_mode!=after.st_mode
                or before.st_mtime_ns!=after.st_mtime_ns or before.st_size!=after.st_size
                or len(raw)!=before.st_size):
            raise ValueError("descriptor replaced during read")
        payload=json.loads(raw,object_pairs_hook=_unique_object,parse_constant=_reject_constant)
        if type(payload) is not dict or payload.get("status")!="RUNNING":
            raise ValueError("invalid payload")
        return payload,before.st_mtime
    except (OSError,ValueError,TypeError,OverflowError,RecursionError):
        raise StoredAggregateUnavailable("DAEMON_HEARTBEAT_UNAVAILABLE") from None


def _read_heartbeat():
    """Require the exact single systemd OpenFile descriptor contract."""
    if (os.environ.get("LISTEN_PID")!=str(os.getpid())
            or os.environ.get("LISTEN_FDS")!="1"
            or os.environ.get("LISTEN_FDNAMES")!="heartbeat"):
        raise StoredAggregateUnavailable("DAEMON_HEARTBEAT_UNAVAILABLE")
    return _read_fd(3,_EXPECTED_PATH,_EXPECTED_UID,_EXPECTED_GID)


def _active_daemon_pid():
    """Read only exact unit status metadata. No zero-signal liveness probe."""
    try:
        result=subprocess.run(
            ["systemctl","show","Stratex-Daemon.service","--property=MainPID",
             "--property=ActiveState","--property=SubState"],
            capture_output=True,text=True,check=True,timeout=1,
        )
        if len(result.stdout)>512:
            raise ValueError("unexpected metadata")
        fields={}
        for line in result.stdout.splitlines():
            k,v=line.split("=",1)
            if k in fields:
                raise ValueError("duplicate metadata")
            fields[k]=v
        if (set(fields)!={"MainPID","ActiveState","SubState"}
                or fields["ActiveState"]!="active" or fields["SubState"]!="running"
                or not fields["MainPID"].isascii() or not fields["MainPID"].isdecimal()):
            raise ValueError("daemon not active")
        pid=int(fields["MainPID"])
        if not 1<pid<2**31:
            raise ValueError("invalid daemon pid")
        return pid
    except (OSError,subprocess.SubprocessError,ValueError,OverflowError):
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
