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

import hashlib
from pathlib import Path
from typing import Any, Iterable, Mapping


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_manifest(archive: Path, entries: Iterable[str]) -> dict[str, str]:
    archive = Path(archive)
    return {name: _digest((archive / name).read_bytes()) for name in entries}


def verify_backup(archive: Path, manifest: Mapping[str, str],
                  *, expected_entries: Iterable[str]) -> dict[str, Any]:
    archive = Path(archive)
    expected = list(expected_entries)
    missing = [n for n in expected
               if n not in manifest or not (archive / n).is_file()]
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
    restored = []
    for name in verdict["expected"]:
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((archive / name).read_bytes())
        restored.append(name)
    return {"restored": sorted(restored), "destination": str(dest)}


def startup_report(*, config_ok: bool, archive: Path,
                   manifest: Mapping[str, str],
                   expected_entries: Iterable[str]) -> dict[str, Any]:
    return {
        "startup_readiness": {"ok": bool(config_ok),
                              "basis": "configuration self-check"},
        "backup": verify_backup(archive, manifest,
                                expected_entries=expected_entries),
    }
