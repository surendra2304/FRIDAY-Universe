"""UTP-152: report a synthetic secret finding without copying content.

Defensive local change-range classification only. The caller configures
an intentionally marked *fake* secret marker; this module reports where
it occurs (path / line / column) with the matched content redacted, and
never returns the raw marker or the surrounding line. A nonsecret
control stays unflagged. An unavailable / invalid scan is reported as
such and never claims a clean scan.

No actual credentials, no public data, no repository-history scan or
rewrite: only caller-supplied local entries are classified.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

REDACTED = "[REDACTED]"


def _marker_fingerprint(marker: str) -> str:
    # Short digest so reports can correlate a configured marker without
    # copying it. The marker itself never appears in any output.
    return hashlib.sha256(marker.encode("utf-8")).hexdigest()[:12]


def _redact_text(text: str, marker: str) -> str:
    return text.replace(marker, REDACTED) if marker else text


def classify_change_range(entries, marker, marker_label="synthetic-secret"):
    """Classify caller-supplied local entries against a configured marker.

    entries: iterable of dicts {path, content, lines?} where content is
    str, bytes, or None (unavailable) and lines is an optional
    (start, end) 1-based inclusive change range.
    Returns a JSON-serializable dict. Status is one of:
    findings / clean / unavailable / invalid_input. "clean" is only
    returned when every entry was actually read and none matched.
    """
    if not isinstance(marker, str) or not marker.strip():
        return {
            "status": "invalid_input",
            "clean": False,
            "reason": "configured marker missing or blank; scan not performed",
            "findings": [],
            "scanned": 0,
            "unavailable": [],
        }
    label = str(marker_label or "synthetic-secret")
    if marker in label:
        label = "synthetic-secret"
    findings = []
    unavailable = []
    scanned = 0
    try:
        entry_list = list(entries)
    except TypeError:
        return {
            "status": "invalid_input",
            "clean": False,
            "reason": "entries not iterable; scan not performed",
            "findings": [],
            "scanned": 0,
            "unavailable": [],
        }
    for entry in entry_list:
        if not isinstance(entry, dict) or "path" not in entry:
            unavailable.append({"path": REDACTED, "reason": "malformed_entry"})
            continue
        path = _redact_text(str(entry["path"]), marker)
        content = entry.get("content")
        if content is None:
            unavailable.append({"path": path, "reason": "content_unavailable"})
            continue
        if isinstance(content, bytes):
            try:
                content = content.decode("utf-8")
            except UnicodeDecodeError:
                unavailable.append({"path": path, "reason": "content_not_utf8"})
                continue
        if not isinstance(content, str):
            unavailable.append({"path": path, "reason": "content_not_text"})
            continue
        lines = content.splitlines()
        start, end = 1, len(lines)
        rng = entry.get("lines")
        if rng is not None:
            try:
                start, end = int(rng[0]), int(rng[1])
            except (TypeError, ValueError, IndexError):
                unavailable.append({"path": path, "reason": "invalid_line_range"})
                continue
            if start < 1 or end < start:
                unavailable.append({"path": path, "reason": "invalid_line_range"})
                continue
            end = min(end, len(lines))
        scanned += 1
        for lineno in range(start, end + 1):
            line = lines[lineno - 1]
            col = line.find(marker)
            while col != -1:
                findings.append(
                    {
                        "path": path,
                        "line": lineno,
                        "column": col + 1,
                        "marker_label": label,
                        "marker_fingerprint": _marker_fingerprint(marker),
                        "matched": REDACTED,
                        "evidence_origin": "synthetic_fixture",
                    }
                )
                col = line.find(marker, col + len(marker))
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
        "marker_fingerprint": _marker_fingerprint(marker),
    }
    # Defence in depth: serialized output must never contain the marker.
    assert marker not in json.dumps(report)
    return report


def scan_local_files(paths, marker, marker_label="synthetic-secret", root=None):
    """Classify explicit local files. Missing/unreadable files make the
    result unavailable, never clean. No directory walking, no history."""
    if paths is None or isinstance(paths, (str, bytes)):
        return classify_change_range(None, marker, marker_label)
    try:
        path_list = list(paths)
    except TypeError:
        return classify_change_range(None, marker, marker_label)
    entries = []
    base = Path(root) if root else None
    for raw in path_list:
        p = Path(raw)
        full = (base / p) if base and not p.is_absolute() else p
        try:
            content = full.read_bytes()
        except OSError:
            content = None
        entries.append({"path": str(p), "content": content})
    return classify_change_range(entries, marker, marker_label)
