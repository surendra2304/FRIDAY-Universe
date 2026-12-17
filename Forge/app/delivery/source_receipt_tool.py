"""Package a tiny source-lookup tool for the FRIDAY consumer path.

The packager reads only a caller-provided disposable worktree.  It performs no
network access, deployment, publication, or credential lookup.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping
from urllib.parse import urlparse

CONTRACT = "forge.source-lookup/v1"


class SourceToolPackagingError(ValueError):
    """The source tool lacks safe, verifiable delivery evidence."""


def _timestamp(value: Any, field: str) -> str:
    text = str(value or "").strip()
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError as exc:
        raise SourceToolPackagingError(f"{field} must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None:
        raise SourceToolPackagingError(f"{field} must include a timezone")
    return text


def _source_receipt(receipt: Mapping[str, Any]) -> dict[str, str]:
    if receipt.get("permission") != "permitted":
        raise SourceToolPackagingError("source receipt is not explicitly permitted")
    url = str(receipt.get("url") or "").strip()
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise SourceToolPackagingError("source receipt URL must be absolute HTTP(S)")
    return {
        "url": url,
        "observed_at": _timestamp(receipt.get("observed_at"), "observed_at"),
        "permission": "permitted",
    }


def _manifest(worktree: Path) -> list[dict[str, Any]]:
    if not worktree.is_dir():
        raise SourceToolPackagingError("disposable worktree is missing")
    entries: list[dict[str, Any]] = []
    for path in sorted(worktree.rglob("*")):
        if not path.is_file() or path.is_symlink() or ".git" in path.parts:
            continue
        relative = path.relative_to(worktree).as_posix()
        content = path.read_bytes()
        entries.append(
            {
                "path": relative,
                "sha256": hashlib.sha256(content).hexdigest(),
                "size": len(content),
            }
        )
    if not entries:
        raise SourceToolPackagingError("disposable worktree contains no artifact files")
    return entries


def _revision(manifest: list[dict[str, Any]]) -> str:
    encoded = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def package_source_lookup_tool(
    worktree: str | Path,
    *,
    source_receipt: Mapping[str, Any],
    test_result: Mapping[str, Any],
) -> dict[str, Any]:
    """Return a content-addressed Forge artifact for FRIDAY consumption."""
    if test_result.get("passed") is not True or type(test_result.get("exit_code")) is not int:
        raise SourceToolPackagingError("test result is missing a boolean pass and integer exit code")
    if test_result["exit_code"] != 0:
        raise SourceToolPackagingError("source tool tests did not pass")
    command = str(test_result.get("command") or "").strip()
    if not command:
        raise SourceToolPackagingError("test result has no command")
    completed_at = _timestamp(test_result.get("completed_at"), "completed_at")
    manifest = _manifest(Path(worktree))
    revision = _revision(manifest)
    stage = {
        "stage": "test",
        "check_name": "source lookup fixture",
        "passed": True,
        "exit_code": 0,
        "command": command,
        "completed_at": completed_at,
    }
    return {
        "tool_contract": CONTRACT,
        "artifact_revision": revision,
        "artifact_manifest": manifest,
        "source_receipt": _source_receipt(source_receipt),
        "verification_manifest": {
            "all_passed": True,
            "failed_stages": 0,
            "stages": {"source_lookup_fixture": stage},
        },
        "artifacts": [entry["path"] for entry in manifest],
        "summary": "Forge source lookup tool packaged from a verified disposable worktree.",
    }


__all__ = [
    "CONTRACT",
    "SourceToolPackagingError",
    "package_source_lookup_tool",
]
