#!/usr/bin/env python3
"""TASK-REL-132 — S2 disk-full guard: threshold alerting + bounded cleanup.

On 2026-11-28 Server 2's root filesystem reached 100% full silently
(675M avail at TP2's 20:09 IST probe). Nothing alerted before the wall.
This guard is the missing sensor: it samples filesystem usage on a timer,
converts threshold breaches into explicit alerts (log + state file +
optional alert command), and can inventory — or, only when explicitly
asked, apply — the bounded cleanup from the WATCH276 ruling:

    in scope:  /tmp entries older than 24h, rotated /var/log files
               (*.gz, *.1, *.old) older than 7d
    retained:  systemd-private-*, .X11-unix, .ICE-unix, .XIM-unix,
               .font-unix, snap-private-tmp, kh_* (SSH known_hosts)

Everything outside that scope (swapfile, /opt, home dirs, journals,
package caches) is reported for a human decision, never deleted here.

Designed for the production hosts (see deploy/disk-guard.{service,timer}).

Usage:
    python scripts/disk_guard.py --once                  # one cycle (timer mode)
    python scripts/disk_guard.py --once --dry-run        # + cleanup inventory, deletes nothing
    python scripts/disk_guard.py --status                # liveness from the state file (exit 0/1/2)
    python scripts/disk_guard.py --once --warn-pct 80    # threshold override (alert-path proof)

Alerting contract (mirrors scripts/fleet_health_watcher.py):
    * Every alert is written to the log and the state file (auditable).
    * `--alert-command` is invoked once per NEW alert with two env vars:
      DISK_ALERT_TEXT and DISK_ALERT_JSON (deduplicated by --cooldown).
    * A failed probe is data, not a crash: it is recorded and the cycle
      continues. The cycle exits 2 only on a CRITICAL threshold breach.

Thresholds (defaults): WARN at >=85% used; CRITICAL at >=92% used OR
<5 GiB available (the REL-090 5G line). Percentages use the df
convention: used / (used + avail), so reserved blocks count as used.
"""
from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import json
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

STATE_DEFAULT = "/var/lib/friday-universe/disk-guard-state.json"
WARN_PCT_DEFAULT = 85.0
CRIT_PCT_DEFAULT = 92.0
CRIT_AVAIL_GIB_DEFAULT = 5.0
COOLDOWN_S_DEFAULT = 3600
STATUS_MAX_AGE_S_DEFAULT = 900  # state older than 15 min reads as stale

# WATCH276 bounded-cleanup scope.
TMP_MAX_AGE_S = 24 * 3600
LOG_MAX_AGE_S = 7 * 24 * 3600
LOG_PATTERNS = ("*.gz", "*.1", "*.old")
RETAIN_PATTERNS = (
    "systemd-private-*",
    ".X11-unix",
    ".ICE-unix",
    ".XIM-unix",
    ".font-unix",
    "snap-private-tmp",
    "kh_*",
)

LEVEL_OK = "OK"
LEVEL_WARN = "WARN"
LEVEL_CRIT = "CRITICAL"


def utcnow() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# Owner decision (2026-11-10 IST, "It should be IST"): every timestamp the
# owner reads is IST (Asia/Kolkata, no DST). Machine fields stay UTC.
_IST = dt.timezone(dt.timedelta(hours=5, minutes=30), "IST")


def ist_now() -> str:
    return dt.datetime.now(dt.timezone.utc).astimezone(_IST).strftime("%Y-%m-%d %H:%M:%S IST")


def gib(nbytes: int) -> float:
    return nbytes / (1024 ** 3)


@dataclass
class FsSnapshot:
    """One observation of one filesystem (df convention)."""

    path: str
    total: int = 0
    used: int = 0
    avail: int = 0
    error: str = ""
    observed_at: str = field(default_factory=utcnow)

    @property
    def used_pct(self) -> float:
        denom = self.used + self.avail
        return (100.0 * self.used / denom) if denom else 0.0

    @property
    def avail_gib(self) -> float:
        return gib(self.avail)


def probe_fs(path: str) -> FsSnapshot:
    snap = FsSnapshot(path=path)
    try:
        usage = shutil.disk_usage(path)
    except OSError as exc:
        snap.error = f"{type(exc).__name__}: {exc}"
        return snap
    snap.total, snap.used, snap.avail = usage.total, usage.used, usage.free
    return snap


def evaluate(snap: FsSnapshot, warn_pct: float, crit_pct: float,
             crit_avail_gib: float) -> tuple[str, str]:
    """Return (level, reason) for one snapshot. Pure; unit-tested."""
    if snap.error:
        return LEVEL_WARN, f"probe failed: {snap.error}"
    if snap.used_pct >= crit_pct:
        return LEVEL_CRIT, f"{snap.used_pct:.1f}% used >= {crit_pct:.0f}% critical threshold"
    if snap.avail_gib < crit_avail_gib:
        return LEVEL_CRIT, f"{snap.avail_gib:.2f} GiB avail < {crit_avail_gib:.0f} GiB critical floor"
    if snap.used_pct >= warn_pct:
        return LEVEL_WARN, f"{snap.used_pct:.1f}% used >= {warn_pct:.0f}% warning threshold"
    return LEVEL_OK, f"{snap.used_pct:.1f}% used, {snap.avail_gib:.2f} GiB avail"


def is_retained(name: str) -> bool:
    return any(fnmatch.fnmatch(name, pat) for pat in RETAIN_PATTERNS)


@dataclass
class CleanupCandidate:
    path: str
    kind: str  # "tmp" | "log"
    size: int
    age_s: float
    retained: bool = False
    retain_reason: str = ""


def inventory_cleanup(tmp_dir: Path, log_dir: Path, now: float | None = None) -> list[CleanupCandidate]:
    """List WATCH276 in-scope entries with ages; retained ones are flagged.

    Read-only: this never deletes. Age uses mtime, matching the
    `find -mtime` probes used in REL-132/REL-134 evidence.
    """
    now = time.time() if now is None else now
    out: list[CleanupCandidate] = []
    try:
        tmp_entries = sorted(tmp_dir.iterdir())
    except OSError:
        tmp_entries = []
    for entry in tmp_entries:
        try:
            st = entry.lstat()
        except OSError:
            continue
        age = now - st.st_mtime
        if age < TMP_MAX_AGE_S:
            continue
        size = st.st_size if entry.is_file() and not entry.is_symlink() else 0
        retained = is_retained(entry.name)
        out.append(CleanupCandidate(
            path=str(entry), kind="tmp", size=size, age_s=age,
            retained=retained,
            retain_reason="system/runtime entry (WATCH276 retain list)" if retained else "",
        ))
    try:
        log_entries = sorted(p for p in log_dir.rglob("*") if p.is_file())
    except OSError:
        log_entries = []
    for entry in log_entries:
        if not any(fnmatch.fnmatch(entry.name, pat) for pat in LOG_PATTERNS):
            continue
        try:
            st = entry.lstat()
        except OSError:
            continue
        age = now - st.st_mtime
        if age < LOG_MAX_AGE_S:
            continue
        out.append(CleanupCandidate(path=str(entry), kind="log", size=st.st_size, age_s=age))
    return out


def apply_cleanup(candidates: list[CleanupCandidate]) -> tuple[int, int, list[str]]:
    """Delete non-retained candidates. Returns (files_deleted, bytes_freed, errors).

    Only regular files are deleted; directories and symlinks are skipped
    and reported, so a raced path swap cannot widen the blast radius.
    """
    deleted, freed, errors = 0, 0, []
    for cand in candidates:
        if cand.retained:
            continue
        p = Path(cand.path)
        try:
            if p.is_symlink() or not p.is_file():
                errors.append(f"skipped non-regular file: {cand.path}")
                continue
            size = p.lstat().st_size
            p.unlink()
            deleted += 1
            freed += size
        except OSError as exc:
            errors.append(f"{cand.path}: {type(exc).__name__}: {exc}")
    return deleted, freed, errors


@dataclass
class GuardState:
    last_run_at: str = ""
    last_level: str = ""
    alerted: dict = field(default_factory=dict)  # alert key -> epoch of last dispatch

    @classmethod
    def load(cls, path: Path) -> "GuardState":
        try:
            data = json.loads(path.read_text())
        except (OSError, ValueError):
            return cls()
        return cls(
            last_run_at=data.get("last_run_at", ""),
            last_level=data.get("last_level", ""),
            alerted=data.get("alerted", {}) if isinstance(data.get("alerted"), dict) else {},
        )

    def save(self, path: Path, payload: dict) -> None:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(payload, indent=2) + "\n")
            tmp.replace(path)
        except OSError as exc:
            print(f"disk-guard: state write failed: {exc}", file=sys.stderr)


def dispatch_alert(command: str, text: str, payload: dict) -> None:
    env = dict(os.environ)
    env["DISK_ALERT_TEXT"] = text
    env["DISK_ALERT_JSON"] = json.dumps(payload)
    try:
        subprocess.run(command, shell=True, env=env, timeout=30,
                       capture_output=True, text=True)
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(f"disk-guard: alert command failed: {exc}", file=sys.stderr)


def run_once(args: argparse.Namespace) -> int:
    state_path = Path(args.state)
    state = GuardState.load(state_path)
    paths = [p.strip() for p in args.paths.split(",") if p.strip()] or ["/"]
    snapshots = [probe_fs(p) for p in paths]

    worst = LEVEL_OK
    results = []
    alerts = []
    now_epoch = time.time()
    for snap in snapshots:
        level, reason = evaluate(snap, args.warn_pct, args.crit_pct, args.crit_avail_gib)
        if level == LEVEL_CRIT or (level == LEVEL_WARN and worst == LEVEL_OK):
            worst = level
        results.append({
            "path": snap.path, "level": level, "reason": reason,
            "used_pct": round(snap.used_pct, 2), "avail_gib": round(snap.avail_gib, 3),
            "total_bytes": snap.total, "used_bytes": snap.used, "avail_bytes": snap.avail,
            "error": snap.error, "observed_at": snap.observed_at,
        })
        print(f"disk-guard: {snap.path} {level} — {reason} ({ist_now()})")
        if level != LEVEL_OK:
            key = f"{snap.path}:{level}"
            last = state.alerted.get(key, 0)
            # A dry run may report a would-alert condition, but it is not
            # an external delivery and must not consume the next real alert.
            fresh = not args.dry_run and (now_epoch - last) >= args.cooldown
            alerts.append({"key": key, "level": level, "path": snap.path,
                           "reason": reason, "dispatched": bool(fresh and args.alert_command)})
            if fresh:
                state.alerted[key] = now_epoch
                if args.alert_command:
                    text = (f"DISK {level}: {snap.path} — {reason} "
                            f"({snap.used_pct:.1f}% used, {snap.avail_gib:.2f} GiB avail) at {ist_now()}")
                    dispatch_alert(args.alert_command, text,
                                   {"level": level, "path": snap.path, "reason": reason,
                                    "used_pct": round(snap.used_pct, 2),
                                    "avail_gib": round(snap.avail_gib, 3),
                                    "observed_at": snap.observed_at})

    cleanup_payload = None
    if args.dry_run or args.apply_cleanup:
        candidates = inventory_cleanup(Path(args.tmp_dir), Path(args.log_dir))
        deletable = [c for c in candidates if not c.retained]
        cleanup_payload = {
            "mode": "apply" if args.apply_cleanup else "dry-run",
            "candidates": [
                {"path": c.path, "kind": c.kind, "size_bytes": c.size,
                 "age_hours": round(c.age_s / 3600, 1), "retained": c.retained,
                 "retain_reason": c.retain_reason}
                for c in candidates
            ],
            "deletable_count": len(deletable),
            "deletable_bytes": sum(c.size for c in deletable),
        }
        for c in candidates:
            tag = "RETAIN" if c.retained else ("DELETE" if args.apply_cleanup else "WOULD-DELETE")
            print(f"disk-guard: cleanup {tag} {c.path} ({c.size} B, {c.age_s / 3600:.1f}h old)")
        if args.apply_cleanup:
            deleted, freed, errors = apply_cleanup(candidates)
            cleanup_payload.update({"deleted_count": deleted, "freed_bytes": freed,
                                    "errors": errors})
            print(f"disk-guard: cleanup applied — deleted {deleted} files, freed {freed} B")

    payload = {
        "task": "TASK-REL-132",
        "last_run_at": utcnow(),
        "last_level": worst,
        "thresholds": {"warn_pct": args.warn_pct, "crit_pct": args.crit_pct,
                       "crit_avail_gib": args.crit_avail_gib},
        "filesystems": results,
        "alerts": alerts,
        "alerted": state.alerted,
        "cleanup": cleanup_payload,
    }
    state.save(state_path, payload)
    return 2 if worst == LEVEL_CRIT else 0


def run_status(args: argparse.Namespace) -> int:
    state_path = Path(args.state)
    try:
        data = json.loads(state_path.read_text())
    except (OSError, ValueError) as exc:
        print(f"disk-guard status: no readable state ({exc})")
        return 2
    level = data.get("last_level", "")
    last = data.get("last_run_at", "")
    age_s = None
    try:
        parsed = dt.datetime.strptime(last, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
        age_s = (dt.datetime.now(dt.timezone.utc) - parsed).total_seconds()
    except ValueError:
        pass
    print(f"disk-guard status: level={level or '?'} last_run={last or '?'} age_s={age_s}")
    if level == LEVEL_CRIT:
        return 2
    if level != LEVEL_OK or age_s is None or age_s > args.status_max_age:
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="TASK-REL-132 disk-full guard")
    parser.add_argument("--once", action="store_true", help="run one check cycle")
    parser.add_argument("--status", action="store_true", help="report liveness from the state file")
    cleanup_mode = parser.add_mutually_exclusive_group()
    cleanup_mode.add_argument("--dry-run", action="store_true",
                              help="inventory cleanup candidates; delete nothing and send no alerts")
    cleanup_mode.add_argument("--apply-cleanup", action="store_true",
                              help="apply the WATCH276 bounded cleanup (non-retained files only)")
    parser.add_argument("--paths", default=os.environ.get("DISK_GUARD_PATHS", "/"),
                        help="comma-separated filesystems to check")
    parser.add_argument("--warn-pct", type=float, default=WARN_PCT_DEFAULT)
    parser.add_argument("--crit-pct", type=float, default=CRIT_PCT_DEFAULT)
    parser.add_argument("--crit-avail-gib", type=float, default=CRIT_AVAIL_GIB_DEFAULT)
    parser.add_argument("--cooldown", type=int, default=COOLDOWN_S_DEFAULT,
                        help="seconds between repeat dispatches of the same alert")
    parser.add_argument("--alert-command", default=os.environ.get("DISK_ALERT_COMMAND", ""))
    parser.add_argument("--state", default=os.environ.get("DISK_GUARD_STATE", STATE_DEFAULT))
    parser.add_argument("--status-max-age", type=int, default=STATUS_MAX_AGE_S_DEFAULT)
    parser.add_argument("--tmp-dir", default="/tmp")
    parser.add_argument("--log-dir", default="/var/log")
    args = parser.parse_args(argv)
    if args.status:
        return run_status(args)
    return run_once(args)


if __name__ == "__main__":
    raise SystemExit(main())
