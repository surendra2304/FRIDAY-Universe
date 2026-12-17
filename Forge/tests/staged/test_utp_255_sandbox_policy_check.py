"""UTP-255 static sandbox policy check. No filesystem or network effects."""
from __future__ import annotations

import hashlib
import json

import pytest

from forge_upgrade.sandbox_policy_check import verify_sandbox_requirements


FILES = {"src/main.py": b"print('fixture')\n", "README.md": b"owned fixture\n"}
ROWS = [
    {"path": path, "size": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}
    for path, payload in FILES.items()
]
MANIFEST_SHA = hashlib.sha256(
    json.dumps(sorted(ROWS, key=lambda row: row["path"]), sort_keys=True, separators=(",", ":")).encode()
).hexdigest()


def check(*, roots=None, side_effects=None, files=None, rows=None, digest=None):
    selected_rows = ROWS if rows is None else rows
    selected_digest = MANIFEST_SHA if digest is None else digest
    return verify_sandbox_requirements(
        policy={"allowed_roots": roots or ["/workspace/task"], "side_effects": side_effects or []},
        requested_roots=["/workspace/task"],
        manifest={"files": selected_rows, "sha256": selected_digest},
        file_segments=FILES if files is None else files,
        expected_manifest_sha256=MANIFEST_SHA,
    )


def test_valid_static_policy_and_owned_segments_are_verified():
    result = check()
    assert result.accepted is True
    assert result.status == "verified_static_manifest"
    assert result.manifest_sha256 == MANIFEST_SHA
    assert result.verified_files == ("README.md", "src/main.py")


def test_missing_changed_and_extra_segments_are_refused():
    missing = check(files={"README.md": FILES["README.md"]})
    assert not missing.accepted
    assert any("exactly match" in error for error in missing.errors)

    changed = check(files={**FILES, "src/main.py": b"print('changed')\n"})
    assert not changed.accepted
    assert any("bytes do not match" in error for error in changed.errors)

    extra = check(files={**FILES, "outside.txt": b"extra"})
    assert not extra.accepted


def test_broader_roots_and_non_noop_side_effects_are_refused():
    broad = check(roots=["/workspace"])
    assert not broad.accepted
    assert any("broader" in error for error in broad.errors)

    effect = check(side_effects=["network"])
    assert not effect.accepted
    assert any("no-op" in error for error in effect.errors)


def test_manifest_path_traversal_and_digest_mismatch_are_refused():
    traversal = [dict(ROWS[0], path="../outside.py"), ROWS[1]]
    result = check(rows=traversal)
    assert not result.accepted
    assert any("invalid or duplicate" in error for error in result.errors)

    result = check(digest="0" * 64)
    assert not result.accepted
    assert any("digest does not match" in error for error in result.errors)


def test_missing_policy_and_malformed_rows_return_typed_rejection():
    result = verify_sandbox_requirements(
        policy={}, requested_roots=["relative"], manifest={"files": [None]},
        file_segments={}, expected_manifest_sha256="0" * 64,
    )
    assert not result.accepted
    assert result.status == "rejected_static_manifest"
    assert result.errors
