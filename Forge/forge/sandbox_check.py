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
import unicodedata
from typing import Any, Iterable

_MAX_IDENTITY = 256
_MAX_PATH = 512
_MAX_ENTRIES = 256
_MAX_SEGMENT = 1024 * 1024
_FIELDS = frozenset({"local_roots", "side_effects", "files", "expected_digest"})
_CONFUSABLES = str.maketrans({"а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b", "α": "a", "ε": "e", "ο": "o", "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x", "ι": "i", "ѕ": "s", "і": "i", "ј": "j"})

_SECRET_RE = re.compile(
    r"(github_pat_|AKIA[0-9A-Z]|AIza[0-9A-Za-z_-]|"
    r"-----BEGIN|bearer\s|password\s*=|api[_-]?key\s*=)",
    re.IGNORECASE,
)
_STRONG = ("sklive", "sktest", "githubpat", "apikey", "password",
           "passwd", "accesstoken", "authtoken", "bearer", "xoxb",
           "xoxa", "xoxp", "xoxr", "xoxs", "eyj", "akia", "aiza", "privatekey", "signingkey", "sessiontoken", "clientsecret")
_WORDS = ("secret", "token", "auth", "key", "pwd", "password", "passwd", "xoxb", "xoxa", "xoxp", "xoxr", "xoxs", "sensitive")


def _credential_shaped(value: str) -> bool:
    import urllib.parse
    folded = unicodedata.normalize("NFKC", value.casefold()).translate(_CONFUSABLES)
    folded = "".join(ch for ch in unicodedata.normalize("NFKD", folded)
                     if not unicodedata.combining(ch))
    decoded = folded
    for _ in range(10):
        nxt = urllib.parse.unquote(decoded)
        if nxt == decoded:
            break
        decoded = nxt
    decoded = unicodedata.normalize("NFKC", decoded.casefold()).translate(_CONFUSABLES)
    if _SECRET_RE.search(decoded):
        return True
    segments = [seg for seg in re.split(r"[^a-z0-9]+", decoded.casefold()) if seg]
    if any(seg in _WORDS or seg == "sk" or seg in
           ("ghp", "gho", "ghu", "ghs", "ghr") for seg in segments):
        return True
    skeleton = "".join(segments)
    if any(seg in ("secrets", "tokens", "keys", "auths", "credentials", "secretkey", "refreshtoken") for seg in segments):
        return True
    _skel = skeleton.replace("secretary", "x").replace("tokenizer", "x")
    if any(m in _skel for m in ("secret", "secrets", "token", "tokens", "credential", "credentials", "secretkey", "refreshtoken", "authkey", "passkey", "masterkey", "sshkey", "gpgkey", "licensekey", "productkey", "encryptionkey")):
        return True
    if any(marker in skeleton for marker in _STRONG):
        return True
    if re.match(r"^(ghp|gho|ghu|ghs|ghr|sk)[a-z0-9]", skeleton) and \
            not skeleton.startswith(("sketch", "skill", "skin")):
        return True
    # secret-1 / s.e.c.r.e.t-1 / token1 style, without refusing
    # benign secretary / monkey / keyboard / author / task-1 / risk-1.
    return any(re.match(rf"{word}(\d|$)", skeleton) for word in _WORDS)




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
    return not _credential_shaped(value)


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
        except BaseException:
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
    canon = lambda v: re.sub(r"[-_.]+", "-", unicodedata.normalize("NFKC", v).casefold())
    roots = [canon(r) for r in roots]
    allowed = [canon(a) for a in allowed]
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
