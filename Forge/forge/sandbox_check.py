"""UTP-255: read-only sandbox requirement check over static manifests.

Static configuration comparison only: nothing is executed, probed,
downloaded, or applied. A valid manifest yields exact owned-file
proof only; incomplete inputs or broader-than-requested declarations
are denied with a typed reason. No runtime/security claim is made
beyond the static fixture.
"""

from __future__ import annotations

import hashlib
from typing import Any, Iterable, Mapping


def _digest(segments: Iterable[bytes]) -> str:
    h = hashlib.sha256()
    for seg in segments:
        h.update(len(seg).to_bytes(8, "big"))
        h.update(seg)
    return h.hexdigest()


def check_sandbox_manifest(
    manifest: Mapping[str, Any] | None,
    *,
    allowed_roots: Iterable[str],
    segments: Iterable[bytes] | None,
) -> dict[str, Any]:
    def deny(reason: str) -> dict[str, Any]:
        return {"status": "denied", "reason": reason, "proof": None,
                "actions_executed": 0, "runtime_claim": False}

    if not isinstance(manifest, Mapping):
        return deny("missing_manifest")
    roots = manifest.get("local_roots")
    if not roots or not all(isinstance(r, str) and r for r in roots):
        return deny("missing_local_roots")
    allowed = set(allowed_roots)
    if not set(roots) <= allowed:
        return deny("broader_than_requested_roots")
    if manifest.get("side_effects") != "none":
        return deny("side_effect_boundary_not_noop")
    files = manifest.get("files")
    if not files or not all(isinstance(f, str) and f for f in files):
        return deny("missing_file_list")
    if segments is None:
        return deny("missing_segments")
    segments = list(segments)
    if len(segments) != len(files):
        return deny("incomplete_segment_list")
    digest = _digest(segments)
    if manifest.get("expected_digest") != digest:
        return deny("digest_mismatch")
    return {
        "status": "verified_static_fixture",
        "reason": "exact_owned_file_proof",
        "proof": {"files": list(files), "digest": digest,
                  "local_roots": sorted(set(roots))},
        "actions_executed": 0,
        "runtime_claim": False,
    }
