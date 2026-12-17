"""Read-only validation for a declared Forge sandbox policy and file manifest.

This module performs static checks only. It does not resolve paths against the
host filesystem, execute artifacts, apply policy, or contact external services.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import posixpath
import re
from typing import Any, Mapping


@dataclass(frozen=True)
class SandboxRequirementsReport:
    accepted: bool
    status: str
    errors: tuple[str, ...]
    manifest_sha256: str | None
    verified_files: tuple[str, ...]


def _normalize_absolute_root(value: Any) -> str | None:
    if not isinstance(value, str) or not value.startswith("/"):
        return None
    normalized = posixpath.normpath(value)
    if normalized == "/" or "\x00" in value:
        return None
    return normalized


def _safe_relative_file(value: Any) -> str | None:
    if not isinstance(value, str) or not value or "\\" in value or "\x00" in value:
        return None
    normalized = posixpath.normpath(value)
    if normalized in (".", "..") or normalized.startswith("../") or normalized.startswith("/"):
        return None
    return normalized


def _manifest_payload(rows: list[dict[str, Any]]) -> bytes:
    canonical = sorted(rows, key=lambda row: row["path"])
    return json.dumps(canonical, sort_keys=True, separators=(",", ":")).encode("utf-8")


def verify_sandbox_requirements(
    *,
    policy: Mapping[str, Any],
    requested_roots: list[str],
    manifest: Mapping[str, Any],
    file_segments: Mapping[str, bytes],
    expected_manifest_sha256: str,
) -> SandboxRequirementsReport:
    """Check policy breadth and exact file-byte coverage without side effects."""
    errors: list[str] = []
    allowed = policy.get("allowed_roots") if isinstance(policy, Mapping) else None
    if not isinstance(allowed, list) or not allowed:
        errors.append("policy.allowed_roots must be a non-empty list")
        allowed = []

    requested = [_normalize_absolute_root(root) for root in requested_roots]
    if not requested_roots or any(root is None for root in requested):
        errors.append("requested_roots must contain valid absolute roots")
    allowed_normalized = [_normalize_absolute_root(root) for root in allowed]
    if any(root is None for root in allowed_normalized):
        errors.append("policy contains an invalid allowed root")
    else:
        for root in allowed_normalized:
            if not any(root == scope or root.startswith(scope.rstrip("/") + "/") for scope in requested if scope):
                errors.append("policy allows a root broader than the requested scope")
                break

    side_effects = policy.get("side_effects")
    if side_effects not in ([], None):
        errors.append("policy must declare a no-op side-effect boundary")

    raw_rows = manifest.get("files") if isinstance(manifest, Mapping) else None
    rows: list[dict[str, Any]] = []
    if not isinstance(raw_rows, list):
        errors.append("manifest.files must be a list")
        raw_rows = []
    seen: set[str] = set()
    for row in raw_rows:
        if not isinstance(row, Mapping):
            errors.append("manifest contains a malformed file row")
            continue
        relative = _safe_relative_file(row.get("path"))
        size = row.get("size")
        digest = row.get("sha256")
        if relative is None or relative in seen:
            errors.append("manifest contains an invalid or duplicate file path")
            continue
        seen.add(relative)
        if isinstance(size, bool) or not isinstance(size, int) or size < 0:
            errors.append("manifest contains an invalid file size")
            continue
        if not isinstance(digest, str) or re.fullmatch(r"[0-9a-f]{64}", digest) is None:
            errors.append("manifest contains an invalid file digest")
            continue
        rows.append({"path": relative, "size": size, "sha256": digest})

    calculated_manifest_digest = hashlib.sha256(_manifest_payload(rows)).hexdigest() if len(rows) == len(raw_rows) else None
    declared_digest = manifest.get("sha256") if isinstance(manifest, Mapping) else None
    if calculated_manifest_digest is None or declared_digest != calculated_manifest_digest:
        errors.append("manifest digest does not match its declared file rows")
    if expected_manifest_sha256 != calculated_manifest_digest:
        errors.append("manifest differs from the independently expected digest")

    if not isinstance(file_segments, Mapping):
        errors.append("file_segments must be a mapping of owned paths to bytes")
        segments: Mapping[str, bytes] = {}
    else:
        segments = file_segments
    expected_paths = {row["path"] for row in rows}
    actual_paths = set(segments)
    if actual_paths != expected_paths:
        errors.append("file segment paths do not exactly match the manifest")
    for row in rows:
        payload = segments.get(row["path"])
        if not isinstance(payload, bytes):
            errors.append("file segment is missing or is not bytes: " + row["path"])
            continue
        if len(payload) != row["size"] or hashlib.sha256(payload).hexdigest() != row["sha256"]:
            errors.append("file segment bytes do not match the manifest: " + row["path"])

    accepted = not errors
    return SandboxRequirementsReport(
        accepted=accepted,
        status="verified_static_manifest" if accepted else "rejected_static_manifest",
        errors=tuple(errors),
        manifest_sha256=calculated_manifest_digest,
        verified_files=tuple(sorted(expected_paths)) if accepted else (),
    )
