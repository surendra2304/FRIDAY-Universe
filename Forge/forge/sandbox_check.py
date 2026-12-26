"""UTP-255: read-only sandbox requirement check over static manifests.

Static configuration comparison only: nothing is executed, probed,
downloaded, or applied. A valid manifest yields exact owned-file
proof only; incomplete inputs or broader-than-requested declarations
are denied with a typed reason. No runtime/security claim is made
beyond the static fixture.

Hardened (Muse 002 fix of PR #4834): identities must be exact,
bounded, UTF-8-encodable, control/secret-free strings; traversal,
absolute, and duplicate file paths never verify; dict containers are
not accepted by keys; hostile mappings/strings/iterables return typed
denials instead of raw exceptions; unknown manifest fields are denied
rather than ignored.
"""

from __future__ import annotations

import hashlib
import re
from typing import Any, Iterable

_MAX_IDENTITY = 256
_MAX_PATH = 512
_MAX_ENTRIES = 256
_MAX_SEGMENT = 1024 * 1024
_FIELDS = frozenset({"local_roots", "side_effects", "files", "expected_digest"})
_SECRET_RE = re.compile(
    r"(?i)(?:(?:sk|ghp|github[\s_./:+%-]*pat|akia|xox[baprs])"
    r"[\s_./:+%-]*[A-Za-z0-9]{4,}|-----BEGIN"
    r"|bearer[\s_./:+%-]+\S"
    r"|(?:api[\s_./:+%-]*key|pass[\s_./:+%-]*word|passwd|secret|token)"
    r"\s*[:=]|eyJ[A-Za-z0-9_-]{8,})")
_DIGEST_RE = re.compile(r"^[0-9a-f]{64}$")


def _digest(segments: list[bytes]) -> str:
    h = hashlib.sha256()
    for seg in segments:
        h.update(len(seg).to_bytes(8, "big"))
        h.update(seg)
    return h.hexdigest()


def _valid_identity(value: Any, *, max_len: int = _MAX_IDENTITY) -> bool:
    """Exact bounded string, unpadded, encodable, control/secret-free."""
    if type(value) is not str:
        return False
    if not value or len(value) > max_len or value != value.strip():
        return False
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return False
    if any(ord(c) < 0x20 or ord(c) == 0x7F for c in value):
        return False
    if not any(c.isalnum() for c in value):
        return False
    skeleton = re.sub(r"[^a-z0-9]+", "", value.lower())
    if any(marker in skeleton for marker in ("sklive", "sktest", "ghp", "githubpat", "secret", "password", "apikey", "bearer")):
        return False
    return _SECRET_RE.search(value) is None


def _valid_root(value: Any) -> bool:
    return (_valid_identity(value) and "/" not in value
            and "\\" not in value and value not in (".", ".."))


def _valid_file_path(value: Any) -> bool:
    """Relative POSIX path: no traversal, absolute, empty/dot segments."""
    if not _valid_identity(value, max_len=_MAX_PATH):
        return False
    if value.startswith("/") or "\\" in value or ":" in value.split("/", 1)[0]:
        return False
    parts = value.split("/")
    return all(part not in ("", ".", "..") and len(part) <= _MAX_IDENTITY
               for part in parts)


def _materialize(value: Any) -> list | None:
    """List/tuple/iterator only; dicts and bare strings never by keys.

    Hostile iterators that raise mid-iteration yield None (typed
    denial by the caller), never a raw exception.
    """
    if value is None or type(value) in (str, bytes, bytearray, dict):
        return None
    if type(value) in (list, tuple):
        items = list(value)
    elif hasattr(value, "__next__") and hasattr(value, "__iter__"):
        items = []
        try:
            for item in value:
                items.append(item)
                if len(items) > _MAX_ENTRIES:
                    return None
        except Exception:
            return None
    else:
        return None
    if len(items) > _MAX_ENTRIES:
        return None
    return items


def check_sandbox_manifest(
    manifest: Any,
    *,
    allowed_roots: Iterable[str],
    segments: Iterable[bytes] | None,
) -> dict[str, Any]:
    def deny(reason: str) -> dict[str, Any]:
        return {"status": "denied", "reason": reason, "proof": None,
                "actions_executed": 0, "runtime_claim": False}

    # Exact dict only: hostile Mapping subclasses are never invoked.
    if type(manifest) is not dict:
        return deny("missing_manifest")
    if set(manifest.keys()) != _FIELDS or not all(
            type(k) is str for k in manifest.keys()):
        return deny("invalid_manifest_fields")

    roots = _materialize(manifest["local_roots"])
    if not roots:
        return deny("missing_local_roots")
    if not all(_valid_root(r) for r in roots):
        return deny("invalid_local_roots")
    allowed = _materialize(allowed_roots)
    if not allowed or not all(_valid_root(a) for a in allowed):
        return deny("invalid_allowed_roots")
    if not set(roots) <= set(allowed):
        return deny("broader_than_requested_roots")
    if type(manifest["side_effects"]) is not str \
            or manifest["side_effects"] != "none":
        return deny("side_effect_boundary_not_noop")

    files = _materialize(manifest["files"])
    if not files:
        return deny("missing_file_list")
    if not all(_valid_file_path(f) for f in files):
        return deny("invalid_files")
    if len(set(files)) != len(files):
        return deny("duplicate_files")

    if segments is None or type(segments) in (str, bytes, bytearray, dict):
        return deny("missing_segments")
    segs = _materialize(segments)
    if segs is None:
        return deny("missing_segments")
    if not all(type(seg) is bytes and len(seg) <= _MAX_SEGMENT
               for seg in segs):
        return deny("invalid_segment")
    if len(segs) != len(files):
        return deny("incomplete_segment_list")

    expected = manifest["expected_digest"]
    if type(expected) is not str or _DIGEST_RE.match(expected) is None:
        return deny("invalid_expected_digest")
    digest = _digest(segs)
    if expected != digest:
        return deny("digest_mismatch")
    return {
        "status": "verified_static_fixture",
        "reason": "exact_owned_file_proof",
        "proof": {"files": list(files), "digest": digest,
                  "local_roots": sorted(set(roots))},
        "actions_executed": 0,
        "runtime_claim": False,
    }
