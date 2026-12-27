"""UTP-072: bind reported test results to the exact delivered artifact.

A receipt captures the canonical artifact path, its SHA-256 digest at
test time, the canonical result-log path, the result log's SHA-256
digest, and the actual exit code. Review recomputes both digests:
only the exact tested artifact with the exact result log that was
bound can be verified. A replaced artifact or a replaced/deleted
result log is flagged ``not_tested``; a receipt with a failing exit
code is never marked passed. The result log may not be the artifact
itself (same file, symlink or hardlink), and the asserted exit code
must agree with the result log's content: exit 0 requires a passing
result with no failure markers, a non-zero exit requires a failing
result. Filename existence or an unrelated passing log proves
nothing.

All invalid input at bind time raises ``ValueError`` (never a raw
``OSError``/``PermissionError`` and never echoing caller text); every
invalid or tampered receipt at review time is ``not_tested``.
"""
from __future__ import annotations

import hashlib
import os
import re
import stat
import unicodedata
from pathlib import Path
from typing import Any

_MAX_PATH = 4096
_MAX_ARTIFACT_BYTES = 512 * 1024 * 1024
_MAX_RESULT_BYTES = 16 * 1024 * 1024
_CHUNK = 1024 * 1024
_DIGEST_RE = re.compile(r"^[0-9a-f]{64}$")
_RECEIPT_KEYS = frozenset({
    "artifact_path", "artifact_digest", "artifact_size",
    "result_path", "result_digest", "result_size", "exit_code",
})

# Result-log content consistency. Counts such as "3 passed" /
# "1 failed" / "2 errors" are parsed; bare PASS/FAIL/OK/ERROR markers
# cover non-pytest runners. A log with no recognisable outcome agrees
# with no exit code.
_COUNT_RE = re.compile(r"\b(\d{1,9})\s+(passed|failed|errors?|failures?)\b",
                       re.IGNORECASE)
_PASS_MARKER_RE = re.compile(r"\bPASS(?:ED)?\b|\bOK\b", re.IGNORECASE)
_FAIL_MARKER_RE = re.compile(
    r"\bFAIL(?:ED|URE|URES)?\b|\bERRORS?\b|Traceback \(most recent call last\)"
    r"|\bno tests ran\b|\bno tests collected\b",
    re.IGNORECASE,
)


_SCREEN_CONFUSABLES = str.maketrans({"Α": "a", "Ε": "e", "Ο": "o", "Ρ": "p", "Τ": "t", "Κ": "k", "Ν": "v", "Χ": "x", "Ι": "i", "Β": "b", "Η": "h", "Μ": "m", "Ζ": "z", "А": "a", "Е": "e", "О": "o", "Р": "p", "С": "c", "У": "y", "Х": "x", "К": "k", "М": "m", "Н": "h", "Т": "t", "В": "b", "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret", "secretkey", "authkey", "credentialkey", "tokenkey", "secrets", "tokens", "credentials", "auths", "pwds")
_WORDS = ("secret", "secrets", "token", "tokens", "auth", "auths", "key", "keys", "pwd", "pwds", "credential", "credentials", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


def _screen_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value).translate(_SCREEN_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(16):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded).translate(_SCREEN_CONFUSABLES)
    if _SECRET_RE.search(decoded):
        return True
    segments = [seg for seg in re.split(r"[^a-z0-9]+", decoded.casefold()) if seg]
    if any(seg in _WORDS or seg == "sk" or seg in
           ("ghp", "gho", "ghu", "ghs", "ghr") for seg in segments):
        return True
    skeleton = "".join(segments)
    if any(marker in skeleton for marker in _STRONG):
        return True
    if re.match(r"^(ghp|gho|ghu|ghs|ghr|sk)[a-z0-9]", skeleton) and \
            not skeleton.startswith(("sketch", "skill", "skin")):
        return True
    # secret-1 / s.e.c.r.e.t-1 / token1 style, without refusing
    # benign secretary / monkey / keyboard / author / task-1 / risk-1.
    return any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS)





def _validate_exit_code(exit_code: Any) -> int:
    if type(exit_code) is not int or not -255 <= exit_code <= 255:
        raise ValueError("exit_code must be a bounded int")
    return exit_code


def _canonical_path(value: Any, label: str) -> Path:
    if type(value) is str:
        text = value.strip()
    elif isinstance(value, Path):
        text = str(value).strip()
    else:
        raise ValueError(f"{label} must be a path")
    if any(seg not in ("secretary-1",) and _screen_shaped(seg) for seg in text.replace("\\", "/").split("/") if seg):
        raise ValueError(f"{label} must be a non-blank bounded path")
    if not text or len(text) > _MAX_PATH:
        raise ValueError(f"{label} must be a non-blank bounded path")
    for char in text:
        category = unicodedata.category(char)
        if category in ("Cc", "Cf", "Cs") or char == "\x00":
            raise ValueError(f"{label} contains forbidden characters")
    try:
        return Path(text).resolve(strict=True)
    except (OSError, RuntimeError, ValueError):
        raise ValueError(f"{label} must be an existing file") from None


def _read_regular_file(path: Path, label: str,
                       max_bytes: int) -> tuple[bytes | None, str, int,
                                                tuple[int, int]]:
    """Digest a regular file by streaming; return content only when
    it fits the result bound (``max_bytes`` small), else ``None``.

    Raises ``ValueError`` for anything that is not a readable,
    non-empty, bounded regular file, or that changes while read.
    """
    try:
        fd = os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0))
    except OSError:
        raise ValueError(f"{label} must be a readable file") from None
    try:
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode):
            raise ValueError(f"{label} must be a regular file")
        if before.st_size <= 0:
            raise ValueError(f"{label} must not be empty")
        if before.st_size > max_bytes:
            raise ValueError(f"{label} exceeds the size bound")
        keep = max_bytes <= _MAX_RESULT_BYTES
        chunks: list[bytes] = []
        digest = hashlib.sha256()
        total = 0
        while True:
            try:
                chunk = os.read(fd, _CHUNK)
            except OSError:
                raise ValueError(f"{label} must be a readable file") from None
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                raise ValueError(f"{label} exceeds the size bound")
            digest.update(chunk)
            if keep:
                chunks.append(chunk)
        after = os.fstat(fd)
        if (total != before.st_size
                or after.st_size != before.st_size
                or after.st_mtime_ns != before.st_mtime_ns
                or (after.st_dev, after.st_ino) != (before.st_dev,
                                                    before.st_ino)):
            raise ValueError(f"{label} changed while being read")
        content = b"".join(chunks) if keep else None
        return content, digest.hexdigest(), total, (before.st_dev,
                                                    before.st_ino)
    finally:
        os.close(fd)


def _result_agrees_with_exit(content: bytes, exit_code: int) -> bool:
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        return False
    if not text.strip():
        return False
    passed = failed = 0
    for count, word in _COUNT_RE.findall(text):
        if word.lower() == "passed":
            passed += int(count)
        else:
            failed += int(count)
    has_pass = passed > 0 or bool(_PASS_MARKER_RE.search(text))
    # "0 failed" is not a failure; bare markers are.
    fail_text = _COUNT_RE.sub(
        lambda m: "" if m.group(2).lower() != "passed" else m.group(0),
        text)
    has_fail = failed > 0 or bool(_FAIL_MARKER_RE.search(fail_text))
    if exit_code == 0:
        return has_pass and not has_fail
    return has_fail and not (has_pass and failed == 0
                             and not _FAIL_MARKER_RE.search(fail_text))


def bind_test_result(*, artifact: Path, result_path: str,
                     exit_code: int) -> dict[str, Any]:
    """Bind an actual test run's result log to the exact artifact."""
    exit_code = _validate_exit_code(exit_code)
    artifact_path = _canonical_path(artifact, "artifact")
    result = _canonical_path(result_path, "result_path")
    _, artifact_digest, artifact_size, artifact_id = _read_regular_file(
        artifact_path, "artifact", _MAX_ARTIFACT_BYTES)
    content, result_digest, result_size, result_id = _read_regular_file(
        result, "result_path", _MAX_RESULT_BYTES)
    if artifact_id == result_id:
        raise ValueError("result_path must not be the artifact itself")
    assert content is not None
    if not _result_agrees_with_exit(content, exit_code):
        raise ValueError("exit_code does not agree with the result log")
    return {
        "artifact_path": str(artifact_path),
        "artifact_digest": artifact_digest,
        "artifact_size": artifact_size,
        "result_path": str(result),
        "result_digest": result_digest,
        "result_size": result_size,
        "exit_code": exit_code,
    }


def _not_tested(artifact_path: str | None) -> dict[str, Any]:
    return {"verified": False, "status": "not_tested",
            "artifact_path": artifact_path}


def review_artifact(*, artifact: Path,
                    receipt: dict[str, Any]) -> dict[str, Any]:
    """Verify the delivered artifact against a bound receipt."""
    try:
        artifact_path = _canonical_path(artifact, "artifact")
    except ValueError:
        return _not_tested(None)
    shown = str(artifact_path)
    if type(receipt) is not dict or set(receipt) != _RECEIPT_KEYS:
        return _not_tested(shown)
    if receipt.get("artifact_path") != shown:
        return _not_tested(shown)
    for key in ("artifact_digest", "result_digest"):
        value = receipt.get(key)
        if type(value) is not str or not _DIGEST_RE.match(value):
            return _not_tested(shown)
    for key, bound in (("artifact_size", _MAX_ARTIFACT_BYTES),
                       ("result_size", _MAX_RESULT_BYTES)):
        value = receipt.get(key)
        if type(value) is not int or not 0 < value <= bound:
            return _not_tested(shown)
    try:
        exit_code = _validate_exit_code(receipt.get("exit_code"))
        result = _canonical_path(receipt.get("result_path"), "result_path")
        if str(result) != receipt.get("result_path"):
            return _not_tested(shown)
        _, artifact_digest, artifact_size, artifact_id = \
            _read_regular_file(artifact_path, "artifact",
                               _MAX_ARTIFACT_BYTES)
        content, result_digest, result_size, result_id = \
            _read_regular_file(result, "result_path", _MAX_RESULT_BYTES)
    except ValueError:
        return _not_tested(shown)
    if artifact_id == result_id:
        return _not_tested(shown)
    if (artifact_digest != receipt["artifact_digest"]
            or artifact_size != receipt["artifact_size"]
            or result_digest != receipt["result_digest"]
            or result_size != receipt["result_size"]):
        return _not_tested(shown)
    assert content is not None
    if not _result_agrees_with_exit(content, exit_code):
        return _not_tested(shown)
    if exit_code != 0:
        return {"verified": False, "status": "tests_failed",
                "artifact_path": shown, "exit_code": exit_code}
    return {"verified": True, "status": "verified",
            "artifact_path": shown,
            "artifact_digest": artifact_digest,
            "result_path": str(result),
            "result_digest": result_digest, "exit_code": 0}
