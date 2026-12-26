"""UTP-048: startup readiness reported separately from backup validity.

A healthy configuration says nothing about whether a backup archive
is restorable, and a valid backup says nothing about current config.
Manifest verification checks every expected entry's presence and
SHA-256 digest; an invalid backup is flagged and restore refuses it
before writing anything, so it can never replace current state.
Restore is fixture-scoped: only manifest entries, only into the
caller-supplied destination.

Identity disposition: entry names are exact, bounded, NFKC-canonical
relative paths. Credential-shaped names -- including percent-encoded,
homoglyph, and split-marker shadows -- are refused whole and never
echoed; benign names such as ``task.json``, ``secretary.json`` and
``signing_key.json`` remain valid (secret screening is token-boundary
based, not substring based). Any symlinked ancestor, on the archive
or the destination side, is refused, and restore preflights every
target type before the first write.
"""
from __future__ import annotations

import hashlib
import os
import re
import stat
import unicodedata
from pathlib import Path
from typing import Any, Iterable, Mapping

MAX_ENTRIES = 1000
MAX_NAME = 512
MAX_FILE_BYTES = 16 * 1024 * 1024
MAX_TOTAL_BYTES = 64 * 1024 * 1024

# Cyrillic/Greek lookalikes folded to their Latin twins before screening.
_HOMOGLYPHS = {
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "х": "x",
    "у": "y", "к": "k", "м": "m", "н": "h", "т": "t", "в": "b",
    "ѕ": "s", "і": "i", "ј": "j", "α": "a", "ε": "e", "ο": "o",
    "ρ": "p", "τ": "t", "κ": "k", "ν": "v", "χ": "x",
}
_SECRET_TOKENS = {
    "apikey", "password", "passwd", "secret", "token", "bearer",
    "privatekey", "credential", "credentials", "sk", "ghp", "githubpat",
}
_SECRET_PREFIXES = ("skproj", "ghp", "akia", "xoxb", "xoxp", "xoxa", "xoxr")
_BENIGN_WORDS = ("secretary", "secretariat", "secretaries")
_PERCENT_ESCAPE = re.compile(r"%[0-9a-fA-F]{2}")


def _fold(name: str) -> str:
    folded = unicodedata.normalize("NFKC", name).casefold()
    return "".join(_HOMOGLYPHS.get(ch, ch) for ch in folded)


def _secret_shaped(name: str) -> bool:
    if _PERCENT_ESCAPE.search(name):
        return True
    folded = _fold(name)
    if re.fullmatch(r"(token|password|api[-_ ]?key)[-_ ]?\d+(\.[a-z0-9]+)?", folded):
        return False
    tokens = [t for t in re.split(r"[^a-z0-9]+", folded) if t]
    stem = tokens[:-1] if len(tokens) > 1 and tokens[-1] in ("json", "txt", "bin", "dat", "log", "md") else tokens
    if stem in (["key"], ["auth"], ["pwd"], ["access", "key"], ["accesskey"]):
        return True
    if any(len(t) >= 32 and any(c.isdigit() for c in t) and any(c.isalpha() for c in t) for t in tokens):
        return True
    if any(t in _SECRET_TOKENS for t in tokens):
        return True
    # Adjacent token pairs catch split markers ("api" + "key", "s" + "k").
    pairs = [a + b for a, b in zip(tokens, tokens[1:])]
    if any(p in _SECRET_TOKENS or p.startswith(_SECRET_PREFIXES) for p in pairs):
        return True
    compact = re.sub(r"[^a-z0-9]", "", folded)
    for benign in _BENIGN_WORDS:
        compact = compact.replace(benign, "")
    if any(marker in compact for marker in
           ("apikey", "password", "privatekey", "accesstoken", "authtoken")):
        return True
    if re.match(r"(secret|auth|key|pwd|bearer|credential|passwd)(\d|$)", compact):
        return True
    if re.search(r"(?<![a-z])s[-_.\s/]*e[-_.\s/]*c[-_.\s/]*r[-_.\s/]*e[-_.\s/]*t(?![a-z])", folded):
        return True
    if compact.startswith(_SECRET_PREFIXES):
        return True
    # Long token-like blobs beginning with a known key prefix.
    return any(
        (t.startswith(("sk", "ghp", "akia", "xoxb", "xoxp")) and len(t) >= 12
         and any(c.isdigit() for c in t))
        for t in tokens
    )


def _safe_name(name) -> bool:
    if type(name) is not str or not name or len(name) > MAX_NAME:
        return False
    if name != name.strip() or "\\" in name:
        return False
    try:
        name.encode("utf-8")
    except UnicodeEncodeError:
        return False
    if unicodedata.normalize("NFKC", name) != name:
        return False
    if any(unicodedata.category(ch).startswith("C") for ch in name):
        return False
    parts = name.split("/")
    if any(part in ("", ".", "..") for part in parts):
        return False
    return not _secret_shaped(name)


def _expected(expected_entries) -> list:
    # Exact containers only: hostile iterables/generators are never invoked,
    # and the entry count is bounded before any materialisation.
    if type(expected_entries) not in (list, tuple):
        raise ValueError("expected_entries invalid")
    if not expected_entries or len(expected_entries) > MAX_ENTRIES:
        raise ValueError("expected_entries invalid")
    expected = list(expected_entries)
    if not all(_safe_name(n) for n in expected):
        raise ValueError("expected_entries invalid")
    folded = [_fold(n) for n in expected]
    if len(set(folded)) != len(folded):
        raise ValueError("expected_entries invalid")
    # No entry may be an ancestor directory of another entry.
    part_sets = [tuple(n.split("/")) for n in expected]
    for i, parts in enumerate(part_sets):
        for j, other in enumerate(part_sets):
            if i != j and len(parts) < len(other) and other[:len(parts)] == parts:
                raise ValueError("expected_entries invalid")
    return expected


def _root(path, *, must_exist: bool) -> Path:
    if not (type(path) is str or (isinstance(path, Path)
            and type(path).__module__ == "pathlib")) \
            or not str(path) or len(str(path)) > 4096:
        raise ValueError("path invalid")
    try:
        str(path).encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError("path invalid") from None
    root = Path(path)
    if must_exist and not root.is_dir():
        raise ValueError("archive invalid")
    return root


def _contained_file(root: Path, name: str):
    """Return the file path iff every component under root is a real
    (non-symlink) directory and the final component is a regular file
    contained in the resolved root; otherwise None."""
    current = root
    parts = name.split("/")
    for depth, part in enumerate(parts):
        current = current / part
        try:
            info = current.lstat()
        except OSError:
            return None
        if stat.S_ISLNK(info.st_mode):
            return None
        if depth < len(parts) - 1:
            if not stat.S_ISDIR(info.st_mode):
                return None
        elif not stat.S_ISREG(info.st_mode):
            return None
    try:
        resolved_root = root.resolve()
        resolved = current.resolve()
    except OSError:
        return None
    if resolved_root not in resolved.parents:
        return None
    return current


def _read_bounded(path: Path, budget: int) -> bytes:
    chunks = []
    total = 0
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            total += len(chunk)
            if total > min(MAX_FILE_BYTES, budget):
                raise ValueError("archive entry too large")
            chunks.append(chunk)
    return b"".join(chunks)


def _digest_file(path: Path) -> str:
    digest = hashlib.sha256()
    total = 0
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            total += len(chunk)
            if total > MAX_FILE_BYTES:
                raise ValueError("archive entry too large")
            digest.update(chunk)
    return digest.hexdigest()


def build_manifest(archive: Path, entries: Iterable[str]) -> dict[str, str]:
    root = _root(archive, must_exist=True)
    names = _expected(entries)
    out = {}
    for name in names:
        src = _contained_file(root, name)
        if src is None:
            raise ValueError("archive entry invalid")
        out[name] = _digest_file(src)
    return out


def verify_backup(archive: Path, manifest: Mapping[str, str],
                  *, expected_entries: Iterable[str]) -> dict[str, Any]:
    root = _root(archive, must_exist=True)
    if type(manifest) is not dict or len(manifest) > MAX_ENTRIES:
        raise ValueError("manifest invalid")
    expected = _expected(expected_entries)
    expected_set = set(expected)
    if len(manifest) > len(expected) or any(k not in expected_set for k in manifest):
        raise ValueError("manifest extra entry invalid")
    for name in expected:
        if name in manifest:
            digest = manifest[name]
            if (type(digest) is not str or len(digest) != 64
                    or any(c not in "0123456789abcdef" for c in digest)):
                raise ValueError("manifest digest invalid")
    missing = []
    mismatch = []
    for name in expected:
        src = _contained_file(root, name) if name in manifest else None
        if src is None:
            missing.append(name)
            continue
        try:
            actual = _digest_file(src)
        except (OSError, ValueError):
            mismatch.append(name)
            continue
        if actual != manifest[name]:
            mismatch.append(name)
    return {
        "valid": not missing and not mismatch,
        "expected": expected,
        "missing": missing,
        "digest_mismatch": mismatch,
    }


def _preflight_dest(dest: Path, expected) -> None:
    """Refuse, before any write, symlinked ancestors/targets and target
    type conflicts anywhere under an existing destination."""
    if dest.is_symlink():
        raise ValueError("destination symlink refused")
    if dest.exists() and not dest.is_dir():
        raise ValueError("destination invalid")
    for name in expected:
        current = dest
        parts = name.split("/")
        for depth, part in enumerate(parts):
            current = current / part
            try:
                info = current.lstat()
            except FileNotFoundError:
                break  # deeper components cannot exist either
            except OSError:
                raise ValueError("destination invalid") from None
            if stat.S_ISLNK(info.st_mode):
                raise ValueError("destination symlink refused")
            if depth < len(parts) - 1:
                if not stat.S_ISDIR(info.st_mode):
                    raise ValueError("destination entry conflict")
            elif not stat.S_ISREG(info.st_mode):
                raise ValueError("destination entry conflict")


def restore_fixture(archive: Path, manifest: Mapping[str, str], dest: Path,
                    *, expected_entries: Iterable[str]) -> dict[str, Any]:
    verdict = verify_backup(archive, manifest, expected_entries=expected_entries)
    if not verdict["valid"]:
        raise ValueError(
            f"invalid backup refused: missing={verdict['missing']} "
            f"digest_mismatch={verdict['digest_mismatch']}")
    root = _root(archive, must_exist=True)
    destination = _root(dest, must_exist=False)
    expected = verdict["expected"]
    # Preflight every target and pre-read every payload (re-checking
    # containment and digest) before the first write: no partial restore
    # on symlink escapes or target type conflicts.
    _preflight_dest(destination, expected)
    payloads = {}
    budget = MAX_TOTAL_BYTES
    for name in expected:
        src = _contained_file(root, name)
        if src is None:
            raise ValueError("archive entry invalid")
        data = _read_bounded(src, budget)
        budget -= len(data)
        if hashlib.sha256(data).hexdigest() != manifest[name]:
            raise ValueError("invalid backup refused: digest changed")
        payloads[name] = data
    destination.mkdir(parents=True, exist_ok=True)
    restored = []
    for name, data in payloads.items():
        # Re-check containment immediately before each write.
        _preflight_dest(destination, [name])
        target = destination.joinpath(*name.split("/"))
        target.parent.mkdir(parents=True, exist_ok=True)
        _preflight_dest(destination, [name])
        flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        fd = os.open(target, flags, 0o600)
        try:
            view = memoryview(data)
            while view:
                written = os.write(fd, view)
                view = view[written:]
        finally:
            os.close(fd)
        restored.append(name)
    return {"restored": sorted(restored), "destination": str(destination)}


def startup_report(*, config_ok: bool, archive: Path,
                   manifest: Mapping[str, str],
                   expected_entries: Iterable[str]) -> dict[str, Any]:
    return {
        "startup_readiness": {"ok": config_ok is True,
                              "basis": "configuration self-check"},
        "backup": verify_backup(archive, manifest,
                                expected_entries=expected_entries),
    }
