"""UTP-255: read-only sandbox manifest check, typed denials."""

import hashlib
import os
import sys
from collections.abc import Mapping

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


def _check(manifest, allowed=("fixture-root",), segments=SEGMENTS):
    return check_sandbox_manifest(manifest, allowed_roots=list(allowed),
                                  segments=segments)


def test_valid_manifest_exact_owned_file_proof_only():
    r = _check(_manifest())
    assert r["status"] == "verified_static_fixture"
    assert r["proof"]["files"] == FILES
    assert r["actions_executed"] == 0 and r["runtime_claim"] is False


def test_incomplete_segments_denied():
    r = _check(_manifest(), segments=SEGMENTS[:1])
    assert r["status"] == "denied"
    assert r["reason"] == "incomplete_segment_list"


def test_broader_than_requested_denied_without_execution():
    r = _check(_manifest(local_roots=["fixture-root", "outside-root"]))
    assert r["status"] == "denied"
    assert r["reason"] == "broader_than_requested_roots"
    assert r["actions_executed"] == 0


def test_missing_manifest_and_digest_mismatch_denied():
    assert _check(None)["reason"] == "missing_manifest"
    r = _check(_manifest(expected_digest="0" * 64))
    assert r["reason"] == "digest_mismatch"


def test_whitespace_roots_and_files_denied():
    for over, allowed in (
            ({"local_roots": ["  "]}, ["  "]),
            ({"files": ["  "]}, ["fixture-root"]),
            ({"local_roots": ["fixture-root", " "]}, ["fixture-root"])):
        r = _check(_manifest(**over), allowed=allowed)
        assert r["status"] == "denied", over
        assert r["proof"] is None


def test_non_bytes_segments_typed_denial_never_crash():
    for bad in (["alpha-segment", "beta-segment"], [SEGMENTS[0], 7],
                [SEGMENTS[0], None], "alpha-segment"):
        r = _check(_manifest(), segments=bad)
        assert r["status"] == "denied", bad
        assert r["reason"] in ("invalid_segment", "missing_segments")


def test_generator_roots_materialized_in_proof():
    r = check_sandbox_manifest(
        _manifest(local_roots=(x for x in ["fixture-root"])),
        allowed_roots=(x for x in ["fixture-root"]), segments=SEGMENTS)
    assert r["status"] == "verified_static_fixture"
    assert r["proof"]["local_roots"] == ["fixture-root"]


def test_m16_bare_roots():
    assert check_sandbox_manifest(
        {"local_roots": "r", "side_effects": "none", "files": ["f"],
         "expected_digest": _digest([b"x"])},
        allowed_roots=["r"], segments=[b"x"])["status"] == "denied"


# --- Muse 002 regressions for PR #4834 verdicts 8077713658/8078190307 ---

def test_traversal_absolute_duplicate_files_never_verify():
    for files in (["../escape.txt", "owned/b.txt"],
                  ["owned/../../escape.txt", "owned/b.txt"],
                  ["/etc/passwd", "owned/b.txt"],
                  ["owned//a.txt", "owned/b.txt"],
                  ["owned/./a.txt", "owned/b.txt"],
                  ["owned\\a.txt", "owned/b.txt"],
                  ["owned/a.txt", "owned/a.txt"]):
        r = _check(_manifest(files=files))
        assert r["status"] == "denied", files
        assert r["proof"] is None


def test_dict_containers_not_accepted_by_keys():
    r = _check(_manifest(local_roots={"fixture-root": 1}))
    assert r["status"] == "denied"
    r = _check(_manifest(files={"owned/a.txt": 1, "owned/b.txt": 2}))
    assert r["status"] == "denied"
    r = check_sandbox_manifest(_manifest(),
                               allowed_roots={"fixture-root": 1},
                               segments=SEGMENTS)
    assert r["status"] == "denied"


def test_padded_surrogate_huge_secret_identity_never_echoed():
    secret = "sk-" + "A" * 24
    for over, allowed in (
            ({"local_roots": [" fixture-root "]}, [" fixture-root "]),
            ({"local_roots": ["\ud800root"]}, ["\ud800root"]),
            ({"local_roots": ["r" * 1_000_000]}, ["r" * 1_000_000]),
            ({"local_roots": [secret]}, [secret]),
            ({"files": [secret, "owned/b.txt"]}, ["fixture-root"]),
            ({"files": ["owned/\ud800.txt", "owned/b.txt"]},
             ["fixture-root"])):
        r = _check(_manifest(**over), allowed=allowed)
        assert r["status"] == "denied", over.keys()
        assert secret not in repr(r) and "\ud800" not in repr(r)


def test_hostile_mapping_str_generator_typed_never_raw():
    class HostileMapping(Mapping):
        def __getitem__(self, key):
            raise RuntimeError("caller-secret-text")

        def __iter__(self):
            raise RuntimeError("caller-secret-text")

        def __len__(self):
            raise RuntimeError("caller-secret-text")

    class HostileStr(str):
        def strip(self, *a):
            raise RuntimeError("caller-secret-text")

    def hostile_gen():
        yield "fixture-root"
        raise RuntimeError("caller-secret-text")

    for manifest, allowed in (
            (HostileMapping(), ["fixture-root"]),
            (_manifest(local_roots=[HostileStr("fixture-root")]),
             ["fixture-root"]),
            (_manifest(local_roots=hostile_gen()), ["fixture-root"]),
            (_manifest(), hostile_gen())):
        r = check_sandbox_manifest(manifest, allowed_roots=allowed,
                                   segments=SEGMENTS)
        assert r["status"] == "denied"
        assert "caller-secret-text" not in repr(r)
    r = _check(_manifest(), segments=hostile_gen())
    assert r["status"] == "denied"
    assert "caller-secret-text" not in repr(r)


def test_extra_and_missing_fields_denied_not_ignored():
    m = _manifest()
    m["execute"] = "rm -rf /"
    assert _check(m)["reason"] == "invalid_manifest_fields"
    m = _manifest()
    del m["files"]
    assert _check(m)["reason"] == "invalid_manifest_fields"


def test_invalid_digest_shape_typed():
    for bad in ("Z" * 64, "ab", None, 7, "A" * 64):
        r = _check(_manifest(expected_digest=bad))
        assert r["status"] == "denied"
        assert r["reason"] == "invalid_expected_digest"



def test_m16_credential_separator_variants_denied_not_echoed():
    for bad in ("sk_live_12345678", "s k_live_12345678",
                "sk.live.12345678", "ghp.12345678",
                "pass word=12345678", "api+key=12345678",
                "bearer.12345678", "github-pat-12345678",
                "api key:12345678", "xoxb-12345678",
                "eyJ12345678", "\u0301\u0300"):
        manifest = _manifest()
        manifest["local_roots"] = [bad]
        result = check_sandbox_manifest(
            manifest, allowed_roots=[bad], segments=SEGMENTS)
        assert result["status"] == "denied", bad
        assert bad not in repr(result)


def test_m16_spaced_sk_live_denied_not_echoed():
    for bad in ("s k_live_12345678", "s.k.live.12345678", "s e c r e t-1"):
        manifest = _manifest()
        manifest["local_roots"] = [bad]
        result = check_sandbox_manifest(manifest, allowed_roots=[bad], segments=SEGMENTS)
        assert result["status"] == "denied" and bad not in repr(result)


def test_muse3_residual_variants_hostile_shadow():
    for bad in ("token-1","auth-1","key-1","%73ecret-1","%2573ecret-1","akia123","aiza123","sk-ab1","xoxb.123","s\u0435cret-1","\uff53ecret-1"):
        r=_check(_manifest(local_roots=[bad]),allowed=(bad,))
        assert r["status"]=="denied",bad
        assert bad not in repr(r),bad
        r=_check(_manifest(files=[f"owned/{bad}.txt","owned/b.txt"]))
        assert r["status"]=="denied",bad
    r=_check(_manifest(local_roots=["secretary-1"]),allowed=("secretary-1",))
    assert r["status"]=="verified_static_fixture"
    def gen():
        yield "fixture-root"
        raise KeyboardInterrupt("caller-text")
    r=check_sandbox_manifest(_manifest(local_roots=gen()),allowed_roots=["fixture-root"],segments=SEGMENTS)
    assert r["status"]=="denied" and "caller-text" not in repr(r)
    r=_check(_manifest(local_roots=["A_B","a.b"]),allowed=("a-b",))
    assert r["status"]=="verified_static_fixture" and r["proof"]["local_roots"]==["a-b"]


def test_m16_plural_compact_credential_root_and_file_refused():
    for name in ("secrets-1", "tokens-1", "keys-1", "auths-1", "credentials-1", "secretkey-1", "refreshtoken-1"):
        r = _check(_manifest(local_roots=[name]), allowed=[name])
        assert r["status"] == "denied", name
        assert name not in str(r)
        r = _check(_manifest(files=[f"owned/{name}.txt"]))
        assert r["status"] == "denied", name
        assert name not in str(r)


def test_m16_compact_key_root_denied():
    for name in ("authkey", "passkey", "masterkey", "sshkey", "gpgkey", "licensekey", "productkey", "encryptionkey"):
        r = _check(_manifest(local_roots=[name]), allowed=(name,))
        assert r["status"] == "denied", name
        assert name not in str(r)
