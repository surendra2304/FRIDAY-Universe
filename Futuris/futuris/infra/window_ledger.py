"""Scheduler window ledger: a missed window stays missing through recovery.

UTP-141 (Futuris). Pure stdlib, local file only, caller-supplied clock values.

Each expected scheduler window gets a stable window id and exactly one
record. Windows partition time: overlapping windows are refused, so one
run's output can never be counted under two windows. A window that passes
with no run is recorded ``missed`` and stays explicitly missing forever:
a later successful run records its own output under its own window id and
timestamps, never rewriting older coverage and never spawning a duplicate
run for a window that already has a record. Outputs are linked to their
window id with actual bounded measured counts; no synthetic output is
counted as real and no forecast-quality claim is made.

Durability/concurrency: every operation takes an exclusive file lock and
reloads the persisted state under it before acting, so two ledger
instances (or processes) on one file cannot lost-update each other.
Persisted state carries a strict schema (exact keys, exact types, bounded
values, non-overlapping windows) plus an integrity digest over the
canonical payload; fabricated, legacy, extra-field or tampered state is
typed unavailable, never reloaded as empty/complete.
"""

from __future__ import annotations

import fcntl
import hashlib
import json
import math
import os
import re
import tempfile
import unicodedata
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

SCHEMA = "futuris.window_ledger.v1"
STATUSES = ("expected", "completed", "missed")

MAX_WINDOW_ID = 128
MAX_WINDOWS = 10_000
MAX_FILE_BYTES = 5_000_000
MAX_TIMESTAMP = 253_402_300_799  # 9999-12-31T23:59:59Z, epoch seconds
MAX_WINDOW_SECONDS = 366 * 24 * 3600
MAX_OUTPUT_COUNT = 1_000_000_000

_RECORD_KEYS = {
    "window_id", "start", "end", "status",
    "output_count", "run_started_at", "run_finished_at",
}
_CREDENTIAL_RE = re.compile(
    r"(?i)(sk-[a-z0-9]{8,}|ghp_[a-z0-9]{8,}|github_pat_[a-z0-9_]{8,}|"
    r"akia[0-9a-z]{16}|bearer\s|(?:api[_-]?key|secret|password|passwd|"
    r"credential|private[_-]?key)\s*[=:])"
)
_CRED_ROOTS = {
    "session", "cookie", "private", "recovery", "signing", "master",
    "mnemonic", "seedphrase", "passphrase", "passcode", "otp", "pin",
    "seed", "passkey", "auth", "key", "token", "apikey", "password",
    "passwd", "secret", "credential", "credentials", "bearer", "jwt",
    "authcode", "accesscode", "logincode", "masterkey", "vaultkey",
    "pincode", "otpcode", "keystore", "totp", "mfa", "2fa", "webauthn",
    "certificate", "cert", "biometric", "keycard", "accesscard",
    "smartcard", "authenticator", "vault", "login", "username", "hmac",
    "salt", "nonce", "sso", "cipher", "kerberos", "saml", "gpg",
    "accesskey", "code",
}
_CRED_SUFFIXES = ("value", "code", "id", "key", "token", "secret", "phrase",
                  "pair", "ring", "chain")
_CRED_COMPOUND_PREFIXES = ("client", "access", "user", "security",
                           "hardware", "encryption", "backup",
                           "verification", "yubi")
_CRED_PREFIXES = ("the", "my", "your", "our")
_LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s",
                       "7": "t", "@": "a", "$": "s"})
_HOMOGLYPH = str.maketrans({
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
    "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i",
    "\u0458": "j", "\u04bb": "h", "\u03b1": "a", "\u03bf": "o",
    "\u03c1": "p", "\u03c4": "t", "\u03bd": "v", "\u03ba": "k",
})


def _screen_fold(text: str) -> str:
    folded = text
    for _ in range(3):
        decoded = re.sub(r"%([0-9a-fA-F]{2})",
                         lambda m: chr(int(m.group(1), 16)), folded)
        if decoded == folded:
            break
        folded = decoded
    folded = unicodedata.normalize("NFKC", folded).casefold()
    folded = folded.translate(_HOMOGLYPH)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    return folded


def _token_credential(token: str) -> bool:
    for form in {token, token.translate(_LEET)}:
        base = form.rstrip("0123456789")
        if base in _CRED_ROOTS or base.rstrip("s") in _CRED_ROOTS:
            return True
        for root in _CRED_ROOTS:
            if form.startswith(root) and form[len(root):] in _CRED_SUFFIXES:
                return True
            if any(form == pre + root for pre in _CRED_PREFIXES):
                return True
            if form.startswith(root) and form[len(root):] in _CRED_ROOTS:
                return True
            # Affixed forms: xsecret / secretx / xsession / sessionx.
            if form in ("x" + root, root + "x"):
                return True
            # Compound forms: clientsecret / accesstoken / yubikey /
            # backupcode (allowlisted prefix + credential root).
            if any(form == pre + root
                   for pre in _CRED_COMPOUND_PREFIXES):
                return True
    return False


def _credential_shaped(canon: str) -> bool:
    if _CREDENTIAL_RE.search(canon):
        return True
    folded = _screen_fold(canon)
    if "@" in folded:
        return True
    if ":" in folded:
        head, _, tail = folded.partition(":")
        if tail and not tail.replace("-", "").isdigit() and (
                _token_credential(head.strip("-_./ "))
                or head.strip("-_./ ") in ("admin", "user", "root", "login")):
            return True
    tokens = [t for t in re.split(r"[^a-z0-9]+", folded) if t]
    if any(_token_credential(t) for t in tokens):
        return True
    joined = "".join(tokens)
    return _token_credential(joined)


class WindowLedgerUnavailableError(RuntimeError):
    """Persisted ledger state is corrupt/unreadable; never reload as empty."""


class WindowConflictError(ValueError):
    """A window id was reused with different bounds, or windows overlap."""


def _canonical_id(window_id: Any) -> str:
    if type(window_id) is not str:
        raise ValueError("window_id must be an exact string")
    canon = unicodedata.normalize("NFKC", window_id.strip())
    if not canon or len(canon) > MAX_WINDOW_ID:
        raise ValueError("window_id must be non-empty and bounded")
    if any(unicodedata.category(ch) in ("Cc", "Cf", "Cs") for ch in canon):
        raise ValueError("window_id contains forbidden characters")
    if all(unicodedata.combining(ch) for ch in canon):
        raise ValueError("window_id must contain a base character")
    try:
        canon.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError("window_id is not valid text") from None
    if _credential_shaped(canon):
        # Credential-shaped ids are refused whole and never echoed;
        # benign labels such as secretary-1/task-1 stay usable.
        raise ValueError("window_id is credential-shaped")
    # Shadow separators canonicalise to one record: w/1, w-1, w_1, w.1,
    # w:1 and "w 1" are the same window, never distinct coverage.
    canon = re.sub(r"[/\-_.:\s]+", "-", canon).strip("-")
    if not canon:
        raise ValueError("window_id must be non-empty and bounded")
    return canon


def _finite(value: Any) -> bool:
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(float(value)) and abs(float(value)) <= MAX_TIMESTAMP
    except OverflowError:
        return False


def _check_window(window_id: Any, start: Any, end: Any) -> str:
    canon = _canonical_id(window_id)
    if not (_finite(start) and _finite(end)):
        raise ValueError("window bounds must be finite bounded numbers")
    if start < 0 or end <= start or (end - start) > MAX_WINDOW_SECONDS:
        raise ValueError("window bounds are out of range")
    return canon


def _check_run(rec: dict[str, Any], output: Any, started: Any, finished: Any) -> None:
    if type(output) is not int or not (0 <= output <= MAX_OUTPUT_COUNT):
        raise ValueError("output_count must be a bounded measured count")
    if not (_finite(started) and _finite(finished)):
        raise ValueError("run timestamps must be finite bounded numbers")
    if finished < started:
        raise ValueError("run_finished_at before run_started_at")
    if started < rec["start"] or started >= rec["end"]:
        raise ValueError("run_started_at outside window")
    # A run may overrun its window by at most the window's own length;
    # an absurd finish time never earns a completed record.
    if finished > rec["end"] + (rec["end"] - rec["start"]):
        raise ValueError("run_finished_at beyond window overrun bound")


def _validate_record(window_id: Any, rec: Any) -> None:
    if type(window_id) is not str or _canonical_id(window_id) != window_id:
        raise ValueError("bad window id")
    if type(rec) is not dict or set(rec) != _RECORD_KEYS:
        raise ValueError("record must have the exact schema keys")
    if rec["window_id"] != window_id:
        raise ValueError("window_id mismatch")
    _check_window(window_id, rec["start"], rec["end"])
    status = rec["status"]
    if status not in STATUSES:
        raise ValueError("bad status")
    if status == "completed":
        _check_run(rec, rec["output_count"], rec["run_started_at"],
                   rec["run_finished_at"])
    elif (rec["output_count"] is not None or rec["run_started_at"] is not None
          or rec["run_finished_at"] is not None):
        raise ValueError("non-completed record carries run data")


def _validate_windows(windows: Any) -> dict[str, dict[str, Any]]:
    if type(windows) is not dict or len(windows) > MAX_WINDOWS:
        raise ValueError("bad windows mapping")
    spans = []
    for wid, rec in windows.items():
        _validate_record(wid, rec)
        spans.append((rec["start"], rec["end"]))
    spans.sort()
    for (_, prev_end), (start, _) in zip(spans, spans[1:]):
        if start < prev_end:
            raise ValueError("overlapping windows")
    return windows


def _digest(windows: dict[str, dict[str, Any]]) -> str:
    payload = json.dumps({"schema": SCHEMA, "windows": windows},
                         sort_keys=True, separators=(",", ":"),
                         ensure_ascii=True).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


class WindowLedger:
    """Durable per-window records in one atomic, locked JSON file."""

    def __init__(self, path: str | Path) -> None:
        if type(path) is str:
            if not path.strip() or "\x00" in path:
                raise ValueError("ledger path must be non-empty text")
            self._path = Path(path)
        elif isinstance(path, Path) and type(path).__module__ == "pathlib":
            self._path = path
        else:
            raise ValueError("ledger path must be a string or Path")
        self._windows: dict[str, dict[str, Any]] = {}
        with self._locked():
            self._windows = self._load_locked()

    # -- persistence -----------------------------------------------------
    @contextmanager
    def _locked(self) -> Iterator[None]:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        lock_path = self._path.with_name(self._path.name + ".lock")
        fd = os.open(lock_path, os.O_CREAT | os.O_RDWR, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            try:
                fcntl.flock(fd, fcntl.LOCK_UN)
            finally:
                os.close(fd)

    def _load_locked(self) -> dict[str, dict[str, Any]]:
        if not self._path.exists():
            return {}
        try:
            if not self._path.is_file() or self._path.is_symlink():
                raise ValueError("ledger path is not a regular file")
            raw = self._path.read_bytes()
            if len(raw) > MAX_FILE_BYTES:
                raise ValueError("ledger file too large")
            data = json.loads(raw.decode("utf-8"))
            if type(data) is not dict or set(data) != {"schema", "windows", "integrity"}:
                raise ValueError("bad schema")
            if data["schema"] != SCHEMA or type(data["integrity"]) is not str:
                raise ValueError("bad schema")
            windows = _validate_windows(data["windows"])
            if data["integrity"] != _digest(windows):
                raise ValueError("integrity mismatch")
            return {wid: dict(rec) for wid, rec in windows.items()}
        except WindowLedgerUnavailableError:
            raise
        except Exception:
            raise WindowLedgerUnavailableError(
                "corrupt window ledger") from None

    def _persist_locked(self, windows: dict[str, dict[str, Any]]) -> None:
        _validate_windows(windows)
        payload = json.dumps(
            {"schema": SCHEMA, "windows": windows,
             "integrity": _digest(windows)},
            sort_keys=True, ensure_ascii=True)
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

    # -- recording -------------------------------------------------------
    def expect(self, window_id: str, start: float, end: float) -> dict[str, Any]:
        """Register an expected window. Idempotent; conflicts rejected."""
        canon = _check_window(window_id, start, end)
        with self._locked():
            windows = self._load_locked()
            existing = windows.get(canon)
            if existing is not None:
                if existing["start"] != start or existing["end"] != end:
                    raise WindowConflictError(
                        "window already registered with different bounds")
                self._windows = windows
                return dict(existing)
            if len(windows) >= MAX_WINDOWS:
                raise ValueError("too many windows")
            for rec in windows.values():
                if start < rec["end"] and rec["start"] < end:
                    raise WindowConflictError("window overlaps an existing window")
            windows[canon] = {
                "window_id": canon, "start": start, "end": end,
                "status": "expected", "output_count": None,
                "run_started_at": None, "run_finished_at": None,
            }
            self._persist_locked(windows)
            self._windows = windows
            return dict(windows[canon])

    def complete(self, window_id: str, *, output_count: int,
                 run_started_at: float, run_finished_at: float) -> dict[str, Any]:
        """Record a real run's output under its own window id.

        A completed window replay returns the original record (no duplicate
        run). A missed window can never be completed after the fact.
        """
        canon = _canonical_id(window_id)
        with self._locked():
            windows = self._load_locked()
            rec = windows.get(canon)
            if rec is None:
                raise KeyError("unknown window; register it with expect() first")
            if rec["status"] == "expected":
                _check_run(rec, output_count, run_started_at, run_finished_at)
            else:
                # Still validate the replay/refusal inputs are sane types.
                if type(output_count) is not int or not (
                        0 <= output_count <= MAX_OUTPUT_COUNT):
                    raise ValueError("output_count must be a bounded measured count")
                if not (_finite(run_started_at) and _finite(run_finished_at)):
                    raise ValueError("run timestamps must be finite bounded numbers")
                if run_finished_at < run_started_at:
                    raise ValueError("run_finished_at before run_started_at")
            if rec["status"] == "completed":
                self._windows = windows
                return dict(rec)
            if rec["status"] == "missed":
                raise WindowConflictError(
                    "window is missed and stays missing; record recovery "
                    "output under its own window id")
            windows[canon] = {**rec, "status": "completed",
                              "output_count": output_count,
                              "run_started_at": run_started_at,
                              "run_finished_at": run_finished_at}
            self._persist_locked(windows)
            self._windows = windows
            return dict(windows[canon])

    def sweep(self, now: float) -> list[dict[str, Any]]:
        """Mark every expected window whose end has passed as missed."""
        if not _finite(now) or now < 0:
            raise ValueError("sweep now must be a finite bounded number")
        with self._locked():
            windows = self._load_locked()
            newly = []
            for wid, rec in windows.items():
                if rec["status"] == "expected" and rec["end"] <= now:
                    windows[wid] = {**rec, "status": "missed"}
                    newly.append(dict(windows[wid]))
            if newly:
                self._persist_locked(windows)
            self._windows = windows
            return newly

    # -- reporting -------------------------------------------------------
    def get(self, window_id: str) -> dict[str, Any] | None:
        try:
            canon = _canonical_id(window_id)
        except ValueError:
            return None
        with self._locked():
            windows = self._load_locked()
            self._windows = windows
            rec = windows.get(canon)
            return dict(rec) if rec else None

    def coverage(self) -> dict[str, Any]:
        """Actual measured counts per status; missed stays explicitly missing."""
        with self._locked():
            windows = self._load_locked()
            self._windows = windows
        counts = {s: 0 for s in STATUSES}
        outputs = 0
        for rec in windows.values():
            counts[rec["status"]] += 1
            if rec["status"] == "completed":
                outputs += rec["output_count"]
        return {
            "schema": SCHEMA,
            "windows_total": len(windows),
            "completed": counts["completed"],
            "missed": counts["missed"],
            "expected": counts["expected"],
            "measured_output_count": outputs,
            "complete": len(windows) > 0 and counts["missed"] == 0
                        and counts["expected"] == 0,
            "missed_window_ids": sorted(
                w for w, r in windows.items() if r["status"] == "missed"),
        }
