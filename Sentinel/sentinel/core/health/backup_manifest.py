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

import hashlib, unicodedata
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
    if unicodedata.normalize("NFKC", name) != name:
        return False
    _low = name.lower().replace(" ", "").replace("_", "").replace("-", "")
    if any(t in _low for t in ("apikey", "password", "secret", "token", "sk", "ghp", "bearer", "akia", "xoxb", "xoxp")):
        return False
    parts = Path(name).parts
    return not Path(name).is_absolute() and ".." not in parts and name not in (".", "")

def _expected(expected_entries) -> list:
    if isinstance(expected_entries, (str, bytes, dict)) or expected_entries is None:
        raise ValueError("expected_entries invalid")
    try:
        expected = list(expected_entries)
    except Exception:
        raise ValueError("expected_entries invalid") from None
    if not expected or len(expected) > 1000 or not all(_safe_name(n) for n in expected) or len(set(expected)) != len(expected):
        raise ValueError("expected_entries invalid")
    return expected

def build_manifest(archive: Path, entries: Iterable[str]) -> dict[str, str]:
    archive = Path(archive)
    names = _expected(entries)
    out = {}
    for name in names:
        src = archive / name
        if src.is_symlink() or not src.is_file():
            raise ValueError("archive entry invalid")
        out[name] = _digest(src.read_bytes())
    return out


def verify_backup(archive: Path, manifest: Mapping[str, str],
                  *, expected_entries: Iterable[str]) -> dict[str, Any]:
    archive = Path(archive)
    if type(manifest) is not dict:
        raise ValueError("manifest invalid")
    expected = _expected(expected_entries)
    if any(k not in expected for k in manifest):
        raise ValueError("manifest extra entry invalid")
    for n in expected:
        if n in manifest and (type(manifest[n]) is not str or len(manifest[n]) != 64 or any(c not in "0123456789abcdef" for c in manifest[n])):
            raise ValueError("manifest digest invalid")
    missing = [n for n in expected
               if n not in manifest or (archive / n).is_symlink() or not (archive / n).is_file()]
    mismatch = [n for n in expected
                if n not in missing
                and _digest((archive / n).read_bytes()) != manifest[n]]
    return {
        "valid": not missing and not mismatch,
        "expected": expected,
        "missing": missing,
        "digest_mismatch": mismatch,
    }


def restore_fixture(archive: Path, manifest: Mapping[str, str], dest: Path,
                    *, expected_entries: Iterable[str]) -> dict[str, Any]:
    verdict = verify_backup(archive, manifest, expected_entries=expected_entries)
    if not verdict["valid"]:
        raise ValueError(
            f"invalid backup refused: missing={verdict['missing']} "
            f"digest_mismatch={verdict['digest_mismatch']}")
    archive, dest = Path(archive), Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    # Pre-read all + refuse symlink targets before any write (no partial).
    payloads = {}
    for name in verdict["expected"]:
        target = dest / name
        if target.is_symlink() or target.parent.is_symlink():
            raise ValueError("destination symlink refused")
        payloads[name] = (archive / name).read_bytes()
    restored = []
    for name, data in payloads.items():
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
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
