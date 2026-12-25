"""Systemd OpenFile-only reader for the isolated aggregate publisher.

No heartbeat pathname open, project-tree access, sibling state reads, or signals.
Every oneshot receives a new read-only heartbeat descriptor from PID1; only
fixed read-only unit cgroup metadata is opened independently.
"""
from __future__ import annotations

from datetime import datetime, timezone
import fcntl
import json
import math
import os
import stat
from typing import Any

_MAX_AGE=60
_MAX_BYTES=1024*1024
_EXPECTED_PATH="/opt/friday_universe/Stratex/state/daemon_heartbeat.json"
_EXPECTED_UID=1000  # Exact S4 owner preflight; different owner fails closed.
_EXPECTED_GID=1000
_DAEMON_CGROUP='/sys/fs/cgroup/system.slice/Stratex-Daemon.service'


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


def _parse_cgroup_member(procs: bytes, events: bytes) -> int:
    """Require a single live unit member, not a heartbeat or MainPID assertion."""
    lines=procs.splitlines()
    if (len(lines)!=1 or not lines[0].isdigit() or len(lines[0])>10
            or set(events.splitlines())!={b'populated 1',b'frozen 0'}
            or len(events.splitlines())!=2):
        raise ValueError("unverified cgroup membership")
    pid=int(lines[0])
    if not 1<pid<2**31 or str(pid).encode()!=lines[0]:
        raise ValueError("invalid sole process")
    return pid


def _read_cgroup_pair(dirfd,path,uid,gid):
    values=[]
    for name,mode in (("cgroup.procs",0o644),("cgroup.events",0o444)):
        fd=os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=dirfd)
        try:
            before=os.fstat(fd)
            if (not stat.S_ISREG(before.st_mode) or before.st_uid!=uid or before.st_gid!=gid
                    or stat.S_IMODE(before.st_mode)!=mode
                    or not os.fstatvfs(fd).f_flag&os.ST_RDONLY
                    or os.readlink(f"/proc/self/fd/{fd}")!=path+"/"+name):
                raise ValueError("untrusted cgroup metadata")
            raw=os.read(fd,129)
            after=os.fstat(fd)
            if (not 0<len(raw)<=128
                    or (before.st_dev,before.st_ino,before.st_uid,before.st_gid,before.st_mode)!=
                       (after.st_dev,after.st_ino,after.st_uid,after.st_gid,after.st_mode)):
                raise ValueError("changed cgroup metadata")
            values.append(raw)
        finally:
            os.close(fd)
    return tuple(values)


def _read_unit_member_at(path,uid,gid):
    """Exact read-only, root-managed unit cgroup; two coherent observations."""
    dirfd=os.open(path,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        before=os.fstat(dirfd)
        if (not stat.S_ISDIR(before.st_mode) or before.st_uid!=uid or before.st_gid!=gid
                or stat.S_IMODE(before.st_mode)!=0o755
                or not os.fstatvfs(dirfd).f_flag&os.ST_RDONLY
                or os.readlink(f"/proc/self/fd/{dirfd}")!=path):
            raise ValueError("untrusted unit cgroup")
        first=_read_cgroup_pair(dirfd,path,uid,gid)
        second=_read_cgroup_pair(dirfd,path,uid,gid)
        after=os.fstat(dirfd)
        if (first!=second or (before.st_dev,before.st_ino,before.st_uid,before.st_gid,before.st_mode)!=
                (after.st_dev,after.st_ino,after.st_uid,after.st_gid,after.st_mode)):
            raise ValueError("changed unit membership")
        return _parse_cgroup_member(*first)
    finally:
        os.close(dirfd)


def _unit_member_pid():
    """Independently observed sole active member of the fixed daemon unit cgroup.

    The actual S4 unit is non-delegated and root-controlled. A populated,
    unfrozen cgroup with one member gives a bounded unit-PID observation,
    not a claim that this process independently queried systemd MainPID.
    Empty, multiple, changing, inaccessible or nonmatching members fail.
    """
    try:
        return _read_unit_member_at(_DAEMON_CGROUP,0,0)
    except (OSError,ValueError,OverflowError,TypeError):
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
    unit_pid_before = _unit_member_pid()
    hb, mtime = _read_heartbeat()
    pid = hb.get("pid")
    if type(pid) is not int or pid <= 1 or pid != unit_pid_before:
        raise StoredAggregateUnavailable("DAEMON_PID_UNVERIFIED")
    now = datetime.now(timezone.utc)
    try:
        published = _utc(hb.get("timestamp"))
        updated = hb.get("updated_at")
        # Exact active writer uses epoch seconds for updated_at and ISO UTC
        # for timestamp. Its heartbeat pulse advances both together without
        # refreshing the stored underlying risk observation. An older ISO
        # form is accepted only when it equals the publication timestamp.
        if type(updated) is str:
            if _utc(updated)!=published:
                raise ValueError("conflicting publication timestamps")
            updated_epoch=published.timestamp()
        elif _finite(updated):
            updated_epoch=float(updated)
        else:
            raise ValueError("updated epoch unavailable")
        age = (now - published).total_seconds()
        file_age = now.timestamp() - mtime
        updated_age=now.timestamp()-updated_epoch
        if not (0 <= age <= _MAX_AGE and 0 <= file_age <= _MAX_AGE
                and 0 <= updated_age <= _MAX_AGE
                and abs(published.timestamp() - mtime) <= 5
                and abs(published.timestamp()-updated_epoch)<=5
                and abs(mtime-updated_epoch)<=5):
            raise ValueError("heartbeat stale")
    except (ValueError, TypeError, OverflowError, OSError):
        raise StoredAggregateUnavailable("DAEMON_PUBLICATION_UNVERIFIED") from None
    balance, equity = hb.get("total_balance"), hb.get("total_equity")
    if not _finite(balance) or not _finite(equity):
        raise StoredAggregateUnavailable("AGGREGATE_VALUES_UNVERIFIED")
    if pid != _unit_member_pid():
        raise StoredAggregateUnavailable("DAEMON_PID_UNVERIFIED")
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
