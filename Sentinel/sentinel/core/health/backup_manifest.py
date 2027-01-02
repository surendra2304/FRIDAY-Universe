"""UTP-048: startup readiness reported separately from backup validity.

A healthy configuration says nothing about whether a backup archive
is restorable, and a valid backup says nothing about current config.
Manifest verification checks every expected entry's presence and
SHA-256 digest; an invalid backup is flagged and restore refuses it
before writing anything, so it can never replace current state.
Restore is fixture-scoped: only manifest entries, only into the
caller-supplied destination.
"""
from __future__ import annotations

import hashlib, os, re, tempfile, unicodedata
from urllib.parse import unquote

_SECRET = re.compile(
    r"(?i)(?<![a-z])(secret|token|password|passwd|api[_-]?key|bearer|credential|private[_-]?key)(?![a-z])"
    r"|(?<![a-z])s[_-]?k[_-][A-Za-z0-9_-]{4,}"
    r"|sk-[A-Za-z0-9_-]{8,}|sk_live_[A-Za-z0-9_]*|ghp_[A-Za-z0-9]{8,}"
    r"|github_pat_[A-Za-z0-9_]{8,}|AKIA[A-Z0-9]{12,}|xox[baprs][-_]?[A-Za-z0-9-]{6,}"
    r"|eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}(?:\.|$)|-----BEGIN")
_SECRET2 = re.compile(r"(?i)(?<![a-z])(pass[-_ ]?word|github[-_]?pat|pass[-_]?phrase)(?![a-z])")
_HOMOGLYPH = str.maketrans({
    "\u0430":"a","\u0435":"e","\u043e":"o","\u0440":"p","\u0441":"c",
    "\u0443":"y","\u0445":"x","\u0456":"i","\u0458":"j","\u0455":"s",
    "\u0410":"A","\u0412":"B","\u0415":"E","\u041a":"K","\u041c":"M",
    "\u041d":"H","\u041e":"O","\u0420":"P","\u0421":"C","\u0422":"T",
    "\u0425":"X","\u03b1":"a","\u03bf":"o","\u03c1":"p","\u03b5":"e",
    "\u03b9":"i","\u03ba":"k","\u03bd":"v","\u03c4":"t","\u03c7":"x"})
MAX_ENTRY_BYTES = 10 * 1024 * 1024
from pathlib import Path
from typing import Any, Iterable, Mapping


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _safe_name(name) -> bool:
    if type(name) is not str or not name.strip() or len(name) > 512:
        return False
    try:
        name.encode("utf-8")
    except UnicodeEncodeError:
        return False
    if name != name.strip() or unicodedata.normalize("NFKC", name) != name:
        return False
    folded = name
    for _ in range(3):
        decoded = unquote(folded)
        if decoded == folded:
            break
        folded = decoded
    folded = unicodedata.normalize("NFKC", folded).translate(_HOMOGLYPH)
    if _SECRET.search(name) or _SECRET.search(folded) or _SECRET2.search(folded):
        return False
    if "\\" in name or any(seg in ("", ".", "..") for seg in name.split("/")):
        return False
    if any(unicodedata.combining(ch) or unicodedata.category(ch).startswith("C")
           for ch in name):
        return False
    parts = Path(name).parts
    return (not Path(name).is_absolute() and ".." not in parts
            and "." not in parts and all(parts)
            and not name.startswith("./") and "//" not in name)

def _expected(expected_entries) -> list:
    if isinstance(expected_entries, (str, bytes, dict)) or expected_entries is None:
        raise ValueError("expected_entries invalid")
    try:
        expected = list(expected_entries)
    except BaseException:
        raise ValueError("expected_entries invalid") from None
    if not expected or len(expected) > 1000 or not all(_safe_name(n) for n in expected) or len(set(expected)) != len(expected) or len({n.casefold() for n in expected if type(n) is str}) != len(expected):
        raise ValueError("expected_entries invalid")
    return expected


def _as_path(value, label) -> Path:
    if type(value) is not str and not isinstance(value, os.PathLike):
        raise ValueError(f"{label} invalid")
    try:
        raw = os.fspath(value)
        if type(raw) is not str or not raw or "\x00" in raw:
            raise ValueError(f"{label} invalid")
        return Path(raw)
    except ValueError:
        raise
    except BaseException:
        raise ValueError(f"{label} invalid") from None


def _contained(root: Path, name: str) -> Path:
    """Target for name under root, refusing any symlinked ancestor."""
    target = root / name
    current = root
    for part in Path(name).parts[:-1]:
        current = current / part
        if current.is_symlink():
            raise ValueError("symlinked ancestor refused")
    if target.is_symlink():
        raise ValueError("symlink entry refused")
    try:
        resolved_root = root.resolve()
        resolved = target.resolve()
    except Exception:
        raise ValueError("path invalid") from None
    if resolved != resolved_root and resolved_root not in resolved.parents:
        raise ValueError("path escapes root")
    return target


def build_manifest(archive: Path, entries: Iterable[str]) -> dict[str, str]:
    archive = _as_path(archive, "archive")
    if archive.is_symlink():
        raise ValueError("archive root symlink refused")
    names = _expected(entries)
    out = {}
    for name in names:
        src = _contained(archive, name)
        if not src.is_file() or src.stat().st_size > MAX_ENTRY_BYTES:
            raise ValueError("archive entry invalid")
        out[name] = _digest(src.read_bytes())
    return out


def verify_backup(archive: Path, manifest: Mapping[str, str],
                  *, expected_entries: Iterable[str]) -> dict[str, Any]:
    archive = _as_path(archive, "archive")
    if archive.is_symlink():
        raise ValueError("archive root symlink refused")
    if type(manifest) is not dict:
        raise ValueError("manifest invalid")
    expected = _expected(expected_entries)
    if any(k not in expected for k in manifest):
        raise ValueError("manifest extra entry invalid")
    for n in expected:
        if n in manifest and (type(manifest[n]) is not str or len(manifest[n]) != 64 or any(c not in "0123456789abcdef" for c in manifest[n])):
            raise ValueError("manifest digest invalid")
    def _entry_ok(n):
        try:
            return _contained(archive, n).is_file()
        except ValueError:
            return False
    missing = [n for n in expected if n not in manifest or not _entry_ok(n)]
    oversized = [n for n in expected if n not in missing
                 and _contained(archive, n).stat().st_size > MAX_ENTRY_BYTES]
    mismatch = [n for n in expected
                if n not in missing and n not in oversized
                and _digest(_contained(archive, n).read_bytes()) != manifest[n]]
    return {
        "valid": not missing and not mismatch and not oversized,
        "expected": expected,
        "missing": missing,
        "digest_mismatch": mismatch,
        "oversized": oversized,
    }


def restore_fixture(archive: Path, manifest: Mapping[str, str], dest: Path,
                    *, expected_entries: Iterable[str]) -> dict[str, Any]:
    verdict = verify_backup(archive, manifest, expected_entries=expected_entries)
    if not verdict["valid"]:
        raise ValueError(
            f"invalid backup refused: missing={verdict['missing']} "
            f"digest_mismatch={verdict['digest_mismatch']}")
    archive = _as_path(archive, "archive")
    dest = _as_path(dest, "destination")
    if dest.is_symlink() or (dest.exists() and not dest.is_dir()):
        raise ValueError("destination invalid")
    for parent in dest.parents:
        if parent.exists() and not parent.is_dir():
            raise ValueError("destination parent invalid")
        if parent.is_symlink():
            raise ValueError("destination parent symlink refused")
    # Preflight every target + pre-read all payloads before any write,
    # so a refused restore leaves the destination untouched (atomic).
    payloads = {}
    for name in verdict["expected"]:
        target = _contained(dest, name)
        if target.exists() and not target.is_file():
            raise ValueError("destination entry invalid")
        ancestor = dest
        for part in Path(name).parts[:-1]:
            ancestor = ancestor / part
            if ancestor.exists() and not ancestor.is_dir():
                raise ValueError("destination ancestor invalid")
        payloads[name] = _contained(archive, name).read_bytes()
    try:
        dest.mkdir(parents=True, exist_ok=True)
    except OSError:
        raise ValueError("destination invalid") from None
    restored = []
    for name, data in payloads.items():
        target = dest / name
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
        except OSError:
            raise ValueError("destination ancestor invalid") from None
        # Unique O_EXCL temp: a pre-existing .x3tmp symlink/file is never
        # followed or clobbered.
        fd, tmp_name = tempfile.mkstemp(dir=str(target.parent),
                                        prefix=".x3tmp-")
        try:
            with os.fdopen(fd, "wb") as fh:
                fh.write(data)
            os.replace(tmp_name, target)
        except BaseException:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise
        restored.append(name)
    return {"restored": sorted(restored), "destination": str(dest)}

def startup_report(*, config_ok: bool, archive: Path,
                   manifest: Mapping[str, str],
                   expected_entries: Iterable[str]) -> dict[str, Any]:
    return {
        "startup_readiness": {"ok": config_ok is True,
                              "basis": "configuration self-check"},
        "backup": verify_backup(archive, manifest,
                                expected_entries=expected_entries),
    }
