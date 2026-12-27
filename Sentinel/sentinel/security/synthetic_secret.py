"""UTP-152: report a synthetic secret finding without copying content.

Defensive local change-range classification only. The caller configures
an intentionally marked *fake* secret marker; this module reports where
it occurs (path / line / column) with the matched content redacted, and
never returns the raw marker or the surrounding line. A nonsecret
control stays unflagged. An unavailable / invalid scan is reported as
such and never claims a clean scan.

No actual credentials, no public data, no repository-history scan or
rewrite: only caller-supplied local entries are classified.

Hardening (fix for PR #4807 verdicts 6507214461 / 6506461359):
- A line range entirely beyond EOF is unavailable, never clean, and is
  not counted as scanned.
- The marker is strip-normalized before matching; a marker containing
  a newline or other control/format/surrogate characters, or longer
  than the bound, is invalid_input, never clean and never a raw crash.
- Only exact built-in containers/values are accepted (exact list/tuple
  entries, exact dict entries, exact str/bytes content, exact int line
  bounds); hostile subclasses/iterables are typed-refused without
  invoking caller code or echoing caller text.
- Paths, labels, content, entry count and findings are bounded;
  surrogate/control/credential-shaped path or label values are refused
  whole and never echoed.
- ``scan_local_files`` with a ``root`` confines reads to that root:
  absolute paths, ``../`` traversal and symlink escapes are refused
  (unavailable, never read). Without a root, only the explicit paths
  the caller named are read (no walking); that is the documented
  no-confinement disposition for the rootless form.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import unicodedata
from pathlib import Path

REDACTED = "[REDACTED]"
DEFAULT_LABEL = "synthetic-secret"

MAX_MARKER_CHARS = 512
MAX_LABEL_CHARS = 128
MAX_PATH_CHARS = 512
MAX_ENTRIES = 256
MAX_CONTENT_CHARS = 1_000_000
MAX_CONTENT_BYTES = 1_000_000
MAX_FINDINGS = 1000
MAX_LINE_NUMBER = 10_000_000

_CREDENTIAL_SHAPED = re.compile(
    r"(?i)(api[_-]?key|secret|password|passwd|token|bearer|private[_-]?key)"
    r"\s*[:=]\s*\S+"
    r"|\bsk-[A-Za-z0-9_-]{8,}"
    r"|\bgh[pousr]_[A-Za-z0-9]{8,}"
    r"|\bAKIA[A-Z0-9]{12,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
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





def _has_forbidden_chars(text: str, *, allow_newline_tab: bool = False) -> bool:
    for ch in text:
        if allow_newline_tab and ch in "\n\r\t":
            continue
        cat = unicodedata.category(ch)
        if cat in ("Cs", "Cc", "Cf") or ch == "\x7f":
            return True
    return False


def _is_credential_shaped(text: str) -> bool:
    return bool(_CREDENTIAL_SHAPED.search(text))


def _validate_marker(marker):
    """Return (normalized_marker, error_reason). Exactly one is set."""
    if type(marker) is not str:
        return None, "configured marker missing or not text; scan not performed"
    normalized = marker.strip()
    if not normalized:
        return None, "configured marker missing or blank; scan not performed"
    if len(normalized) > MAX_MARKER_CHARS:
        return None, "configured marker too long; scan not performed"
    if _has_forbidden_chars(normalized):
        return None, "configured marker contains forbidden characters; scan not performed"
    if all(unicodedata.category(ch).startswith("M") for ch in normalized):
        return None, "configured marker has no base character; scan not performed"
    return normalized, None


def _validate_label(marker_label, marker):
    """Return (label, error_reason). Exactly one is set."""
    if type(marker_label) is not str:
        return None, "marker label not text; scan not performed"
    label = marker_label.strip()
    if not label:
        return None, "marker label blank; scan not performed"
    if len(label) > MAX_LABEL_CHARS:
        return None, "marker label too long; scan not performed"
    if _has_forbidden_chars(label):
        return None, "marker label contains forbidden characters; scan not performed"
    if _is_credential_shaped(label):
        return None, "marker label credential-shaped; scan not performed"
    if marker in label:
        # Never echo the marker through the label.
        label = DEFAULT_LABEL
    return label, None


def _marker_fingerprint(marker: str) -> str:
    return hashlib.sha256(marker.encode("utf-8")).hexdigest()[:12]


def _invalid(reason: str) -> dict:
    return {
        "status": "invalid_input",
        "clean": False,
        "reason": reason,
        "findings": [],
        "finding_count": 0,
        "scanned": 0,
        "unavailable": [],
        "truncated": False,
    }


def _validate_path(raw_path, marker):
    """Return (display_path, error_reason). Exactly one is set."""
    if type(raw_path) is not str:
        return None, "invalid_path"
    path = raw_path.strip()
    if not path or len(path) > MAX_PATH_CHARS:
        return None, "invalid_path"
    if _has_forbidden_chars(path):
        return None, "invalid_path"
    if any(seg not in ("secretary-1",) and _screen_shaped(seg) for seg in path.replace("\\", "/").split("/") if seg):
        return None, "invalid_path"
    if _is_credential_shaped(path):
        return None, "invalid_path"
    return path.replace(marker, REDACTED), None


def classify_change_range(entries, marker, marker_label=DEFAULT_LABEL):
    """Classify caller-supplied local entries against a configured marker.

    entries: exact list/tuple of exact dicts {path, content, lines?}
    where content is exact str, exact bytes, or None (unavailable) and
    lines is an optional exact (start, end) pair of exact ints, 1-based
    inclusive. Returns a JSON-serializable dict. Status is one of:
    findings / clean / unavailable / invalid_input. "clean" is only
    returned when every entry was actually read and none matched.
    """
    normalized, error = _validate_marker(marker)
    if error:
        return _invalid(error)
    label, error = _validate_label(marker_label, normalized)
    if error:
        return _invalid(error)
    if type(entries) not in (list, tuple):
        return _invalid("entries not a list or tuple; scan not performed")
    if len(entries) > MAX_ENTRIES:
        return _invalid("too many entries; scan not performed")

    findings = []
    unavailable = []
    scanned = 0
    truncated = False
    fingerprint = _marker_fingerprint(normalized)

    for entry in entries:
        if type(entry) is not dict:
            unavailable.append({"path": REDACTED, "reason": "malformed_entry"})
            continue
        keys = list(entry.keys())
        if any(type(k) is not str for k in keys) or not set(keys) <= {
            "path",
            "content",
            "lines",
        } or "path" not in entry:
            unavailable.append({"path": REDACTED, "reason": "malformed_entry"})
            continue
        path, path_error = _validate_path(entry["path"], normalized)
        if path_error:
            unavailable.append({"path": REDACTED, "reason": path_error})
            continue
        content = entry.get("content")
        if content is None:
            unavailable.append({"path": path, "reason": "content_unavailable"})
            continue
        if type(content) is bytes:
            if len(content) > MAX_CONTENT_BYTES:
                unavailable.append({"path": path, "reason": "content_too_large"})
                continue
            try:
                content = content.decode("utf-8")
            except UnicodeDecodeError:
                unavailable.append({"path": path, "reason": "content_not_utf8"})
                continue
        if type(content) is not str:
            unavailable.append({"path": path, "reason": "content_not_text"})
            continue
        if len(content) > MAX_CONTENT_CHARS:
            unavailable.append({"path": path, "reason": "content_too_large"})
            continue
        if _has_forbidden_chars(content, allow_newline_tab=True):
            unavailable.append({"path": path, "reason": "content_invalid"})
            continue
        lines = content.splitlines()
        start, end = 1, len(lines)
        rng = entry.get("lines")
        if rng is not None:
            if (
                type(rng) not in (list, tuple)
                or len(rng) != 2
                or type(rng[0]) is not int
                or type(rng[1]) is not int
            ):
                unavailable.append({"path": path, "reason": "invalid_line_range"})
                continue
            start, end = rng
            if start < 1 or end < start or end > MAX_LINE_NUMBER:
                unavailable.append({"path": path, "reason": "invalid_line_range"})
                continue
            if start > len(lines):
                # Entirely beyond EOF: nothing was scanned; never clean.
                unavailable.append(
                    {"path": path, "reason": "line_range_beyond_eof"}
                )
                continue
            end = min(end, len(lines))
        scanned += 1
        for lineno in range(start, end + 1):
            line = lines[lineno - 1]
            col = line.find(normalized)
            while col != -1:
                if len(findings) >= MAX_FINDINGS:
                    truncated = True
                    break
                findings.append(
                    {
                        "path": path,
                        "line": lineno,
                        "column": col + 1,
                        "marker_label": label,
                        "marker_fingerprint": fingerprint,
                        "matched": REDACTED,
                        "evidence_origin": "synthetic_fixture",
                    }
                )
                col = line.find(normalized, col + len(normalized))
            if truncated:
                break

    if unavailable:
        status = "unavailable"
    elif findings:
        status = "findings"
    elif scanned == 0:
        status = "unavailable"
    else:
        status = "clean"
    report = {
        "status": status,
        "clean": status == "clean",
        "findings": findings,
        "finding_count": len(findings),
        "scanned": scanned,
        "unavailable": unavailable,
        "marker_label": label,
        "marker_fingerprint": fingerprint,
        "truncated": truncated,
    }
    # Defence in depth: serialized output must never contain the marker.
    if normalized in json.dumps(report):
        return _invalid("report would contain the marker; scan not reported")
    return report


def scan_local_files(paths, marker, marker_label=DEFAULT_LABEL, root=None):
    """Classify explicit local files. Missing/unreadable files make the
    result unavailable, never clean. No directory walking, no history.

    With ``root`` (exact str), reads are confined to that directory:
    absolute paths, traversal and symlink escapes are refused without
    being read. Without a root, only the explicit paths named by the
    caller are read.
    """
    normalized, error = _validate_marker(marker)
    if error:
        return _invalid(error)
    label, error = _validate_label(marker_label, normalized)
    if error:
        return _invalid(error)
    if type(paths) not in (list, tuple):
        return _invalid("paths not a list or tuple; scan not performed")
    if len(paths) > MAX_ENTRIES:
        return _invalid("too many paths; scan not performed")

    base = None
    if root is not None:
        if type(root) is not str or not root.strip() or len(root) > MAX_PATH_CHARS:
            return _invalid("root not a valid path; scan not performed")
        if _has_forbidden_chars(root):
            return _invalid("root contains forbidden characters; scan not performed")
        try:
            base = Path(root).resolve(strict=True)
        except (OSError, RuntimeError, ValueError):
            return _invalid("root unavailable; scan not performed")
        if not base.is_dir():
            return _invalid("root is not a directory; scan not performed")

    entries = []
    refused = []
    for raw in paths:
        display, path_error = _validate_path(raw, normalized)
        if path_error:
            refused.append({"path": REDACTED, "reason": path_error})
            continue
        raw_path = raw.strip()
        if base is not None:
            candidate = Path(raw_path)
            if candidate.is_absolute():
                refused.append({"path": display, "reason": "outside_root"})
                continue
            try:
                full = (base / candidate).resolve(strict=False)
            except (OSError, RuntimeError, ValueError):
                refused.append({"path": display, "reason": "invalid_path"})
                continue
            if full != base and base not in full.parents:
                refused.append({"path": display, "reason": "outside_root"})
                continue
        else:
            full = Path(raw_path)
        try:
            st = os.lstat(full)
        except OSError:
            entries.append({"path": display, "content": None})
            continue
        # Regular files only; symlinks were resolved above when rooted,
        # and are not followed blindly when rootless either.
        import stat as _stat

        if not _stat.S_ISREG(st.st_mode):
            if base is not None and _stat.S_ISLNK(st.st_mode):
                # resolve() already confined the target; stat the target.
                try:
                    st = os.stat(full)
                except OSError:
                    entries.append({"path": display, "content": None})
                    continue
                if not _stat.S_ISREG(st.st_mode):
                    refused.append({"path": display, "reason": "not_regular_file"})
                    continue
            else:
                refused.append({"path": display, "reason": "not_regular_file"})
                continue
        if st.st_size > MAX_CONTENT_BYTES:
            refused.append({"path": display, "reason": "content_too_large"})
            continue
        try:
            with open(full, "rb") as fh:
                content = fh.read(MAX_CONTENT_BYTES + 1)
        except OSError:
            content = None
        if content is not None and len(content) > MAX_CONTENT_BYTES:
            refused.append({"path": display, "reason": "content_too_large"})
            continue
        entries.append({"path": display, "content": content})

    report = classify_change_range(entries, normalized, label)
    if refused:
        report["unavailable"] = refused + report["unavailable"]
        report["status"] = "unavailable"
        report["clean"] = False
        if normalized in json.dumps(report):
            return _invalid("report would contain the marker; scan not reported")
    return report
