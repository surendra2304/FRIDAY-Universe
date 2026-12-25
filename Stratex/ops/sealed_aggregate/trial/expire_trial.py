"""Root-only fixed stop guard. No data reads, transport, keys, or trading services."""
from __future__ import annotations

import os
import pathlib
import stat
import subprocess
import tempfile
from collections.abc import Callable

CONFIG = pathlib.Path("/etc/stratex-sealed-aggregate/public.conf")
MARKER = pathlib.Path("/run/stratex-sealed-aggregate-trial/enabled")
PATH = "stratex-sealed-aggregate.path"
TIMER = "stratex-sealed-aggregate.timer"
SENDER = "stratex-sealed-aggregate.service"
PIN = "STRATEX_SEALED_RECIPIENT_PUB_B64=xtKYy4lJ9lsWGbOoTAEe+rTd6reWElcdqTcos7rNizg=\n"
ENABLED = ("STRATEX_SEALED_AGGREGATE_ENABLED=1\n" + PIN).encode()
DISABLED = ("STRATEX_SEALED_AGGREGATE_ENABLED=0\n" + PIN).encode()


def _disable_exact_config(config: pathlib.Path) -> None:
    d = config.parent.lstat()
    if not stat.S_ISDIR(d.st_mode) or d.st_uid != 0 or d.st_mode & 0o777 != 0o700:
        raise ValueError("config directory unverified")
    fd = os.open(config, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        s = os.fstat(fd)
        if not stat.S_ISREG(s.st_mode) or s.st_uid != 0 or s.st_mode & 0o777 != 0o600 or s.st_size > 512:
            raise ValueError("config unverified")
        content = os.read(fd, 513)
        after = os.fstat(fd)
        if (s.st_ino, s.st_dev, s.st_mtime_ns, s.st_size) != (after.st_ino, after.st_dev, after.st_mtime_ns, after.st_size):
            raise ValueError("config changed during read")
        actual = config.lstat()
        if (s.st_ino, s.st_dev) != (actual.st_ino, actual.st_dev):
            raise ValueError("config path changed")
        if content not in (ENABLED, DISABLED):
            raise ValueError("config unexpected")
    finally:
        os.close(fd)
    if content == DISABLED:
        return
    tmp_fd, tmp_name = tempfile.mkstemp(prefix=".public.conf.expiry-", dir=config.parent)
    try:
        with os.fdopen(tmp_fd, "wb") as out:
            out.write(DISABLED)
            out.flush()
            os.fsync(out.fileno())
        os.replace(tmp_name, config)
        directory = os.open(config.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        pathlib.Path(tmp_name).unlink(missing_ok=True)


def _remove_marker(marker: pathlib.Path) -> None:
    try:
        parent = marker.parent.lstat()
    except FileNotFoundError:
        return
    if not stat.S_ISDIR(parent.st_mode) or parent.st_uid != 0 or parent.st_mode & 0o777 != 0o700:
        raise ValueError("marker directory unverified")
    marker.unlink(missing_ok=True)


def _systemctl_stop(unit: str) -> None:
    subprocess.run(["/usr/bin/systemctl", "stop", unit], timeout=10,
                   check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def _systemctl_state(unit: str) -> str:
    result = subprocess.run(["/usr/bin/systemctl", "show", unit, "-p", "ActiveState", "--value"],
                            timeout=4, capture_output=True, text=True, check=False)
    return result.stdout.strip() if result.returncode == 0 else "unknown"


def expire(*, config: pathlib.Path = CONFIG, marker: pathlib.Path = MARKER,
           stop: Callable[[str], None] = _systemctl_stop,
           state: Callable[[str], str] = _systemctl_state) -> bool:
    # Disarm each independent trigger first. A failure stopping one must not
    # skip other stops, marker removal, or the independent configuration gate.
    completed = True
    for unit in (PATH, TIMER):
        try:
            stop(unit)
        except Exception:
            completed = False
    try:
        _remove_marker(marker)
    except Exception:
        completed = False
    try:
        _disable_exact_config(config)
    except Exception:
        completed = False
    try:
        stop(SENDER)
    except Exception:
        completed = False
    try:
        # Failed path after a trigger-limit hit cannot schedule service work.
        inactive = all(state(unit) in {"inactive", "failed"} for unit in (PATH, TIMER, SENDER))
        return completed and inactive and not marker.exists() and config.read_bytes() == DISABLED
    except Exception:
        return False


if __name__ == "__main__":
    if os.geteuid() != 0:
        raise SystemExit("TRIAL_GUARD_REJECTED")
    ok = expire()
    print("TRIAL_GUARD_DISABLED" if ok else "TRIAL_GUARD_UNVERIFIED")
    raise SystemExit(0 if ok else 1)
