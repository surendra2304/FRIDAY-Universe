"""UTP-255: read-only sandbox manifest check, typed denials."""

import hashlib
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from forge.sandbox_check import check_sandbox_manifest

SEGMENTS = [b"alpha-segment", b"beta-segment"]
FILES = ["owned/a.txt", "owned/b.txt"]


def _digest(segments):
    h = hashlib.sha256()
    for seg in segments:
        h.update(len(seg).to_bytes(8, "big"))
        h.update(seg)
    return h.hexdigest()


def _manifest(**over):
    m = {"local_roots": ["fixture-root"], "side_effects": "none",
         "files": FILES, "expected_digest": _digest(SEGMENTS)}
    m.update(over)
    return m


def test_valid_manifest_exact_owned_file_proof_only():
    r = check_sandbox_manifest(_manifest(), allowed_roots=["fixture-root"],
                               segments=SEGMENTS)
    assert r["status"] == "verified_static_fixture"
    assert r["proof"]["files"] == FILES
    assert r["actions_executed"] == 0 and r["runtime_claim"] is False


def test_incomplete_segments_denied():
    r = check_sandbox_manifest(_manifest(), allowed_roots=["fixture-root"],
                               segments=SEGMENTS[:1])
    assert r["status"] == "denied"
    assert r["reason"] == "incomplete_segment_list"


def test_broader_than_requested_denied_without_execution():
    r = check_sandbox_manifest(
        _manifest(local_roots=["fixture-root", "outside-root"]),
        allowed_roots=["fixture-root"], segments=SEGMENTS)
    assert r["status"] == "denied"
    assert r["reason"] == "broader_than_requested_roots"
    assert r["actions_executed"] == 0


def test_missing_manifest_and_digest_mismatch_denied():
    assert check_sandbox_manifest(
        None, allowed_roots=["fixture-root"],
        segments=SEGMENTS)["reason"] == "missing_manifest"
    r = check_sandbox_manifest(_manifest(expected_digest="0" * 64),
                               allowed_roots=["fixture-root"],
                               segments=SEGMENTS)
    assert r["reason"] == "digest_mismatch"
