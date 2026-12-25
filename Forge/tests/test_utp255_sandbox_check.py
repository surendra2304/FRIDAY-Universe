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


def test_whitespace_roots_and_files_denied():
    for over, allowed in (
            ({"local_roots": ["  "]}, ["  "]),
            ({"files": ["  "]}, ["fixture-root"]),
            ({"local_roots": ["fixture-root", " "]}, ["fixture-root"])):
        r = check_sandbox_manifest(_manifest(**over),
                                   allowed_roots=allowed,
                                   segments=SEGMENTS)
        assert r["status"] == "denied", over
        assert r["proof"] is None


def test_non_bytes_segments_typed_denial_never_crash():
    for bad in (["alpha-segment", "beta-segment"], [SEGMENTS[0], 7],
                [SEGMENTS[0], None], "alpha-segment"):
        r = check_sandbox_manifest(_manifest(),
                                   allowed_roots=["fixture-root"],
                                   segments=bad)
        assert r["status"] == "denied", bad
        assert r["reason"] in ("invalid_segment", "missing_segments")


def test_generator_roots_materialized_in_proof():
    r = check_sandbox_manifest(
        _manifest(local_roots=(x for x in ["fixture-root"])),
        allowed_roots=(x for x in ["fixture-root"]), segments=SEGMENTS)
    assert r["status"] == "verified_static_fixture"
    assert r["proof"]["local_roots"] == ["fixture-root"]


def test_m16_bare_roots():
    from forge.sandbox_check import check_sandbox_manifest
    assert check_sandbox_manifest({"local_roots":"r","side_effects":"none","files":["f"]},allowed_roots=["r"],segments=[b"x"])["status"]=="denied"
