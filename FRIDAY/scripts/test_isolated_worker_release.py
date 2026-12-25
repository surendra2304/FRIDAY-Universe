"""Synthetic immutable-worker release proof; no live mount or service contact."""
import copy
import hashlib
import tempfile
import unittest
from pathlib import Path
from isolated_worker_release import (
    ACTIVE, API_OWNER_SESSION, CANDIDATE, EXPECTED, ROLLBACK,
    assert_distinct_mount_identity, check_archive, digest, pack, safe_path,
    validate_isolation_manifest, verify_expected,
)


def source(data):
    return (data, "100644", hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest())


def manifest_for(revision):
    files = {path: {"sha256": h} for path, h in EXPECTED[revision].items() if h is not None}
    files.update({f"fixture/{i}.py": {"sha256": "fixture"} for i in range(15)})
    return {"source_revision": revision, "files": files}


def plan():
    return {
        "service": "FRIDAY-Voice", "api_mount_write_forbidden": True,
        "install_mode": "whole_immutable_separate_worker_source_mount",
        "live_rollout_authorized": False,
        "initial_authoritative_active_call_state": "unknown",
        "requires_authorized_maintenance_or_verified_drain": True,
        "signed_reader_enabled": "0", "device_action_enabled": "0",
        "api_shared_owner_session_sha256": API_OWNER_SESSION,
        "active_preimage": {"source_revision": ACTIVE, "full_live_root_verified": False},
        "candidate": manifest_for(CANDIDATE), "rollback": manifest_for(ROLLBACK),
    }


class IsolatedWorkerReleaseTests(unittest.TestCase):
    def test_exact_scope_does_not_authorize_restart(self):
        validate_isolation_manifest(plan())
        for field, value in (
            ("service", "FRIDAY"), ("api_mount_write_forbidden", False),
            ("install_mode", "overlay"), ("live_rollout_authorized", True),
            ("initial_authoritative_active_call_state", "zero"),
            ("requires_authorized_maintenance_or_verified_drain", False),
            ("signed_reader_enabled", "1"), ("device_action_enabled", "1"),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                invalid = plan()
                invalid[field] = value
                validate_isolation_manifest(invalid)

    def test_no_alias_or_unknown_mount_identity(self):
        assert_distinct_mount_identity((1, 2), (1, 3))
        for worker, api in (((1, 2), (1, 2)), ((0, 2), (1, 3)), ((True, 2), (1, 3)),
                            ((1,), (1, 3)), (None, (1, 3))):
            with self.subTest(worker=worker), self.assertRaises(ValueError):
                assert_distinct_mount_identity(worker, api)

    def test_deny_stale_or_wrong_dependency_and_rollback(self):
        for change in (
            lambda p: p["candidate"]["files"].pop("voice/local_drain.py"),
            lambda p: p["candidate"]["files"]["voice/owner_session.py"].update(sha256=API_OWNER_SESSION),
            lambda p: p["rollback"]["files"].update({"voice/local_drain.py": {"sha256":"fixture"}}),
            lambda p: p["rollback"].update(source_revision=ACTIVE),
            lambda p: p["active_preimage"].update(full_live_root_verified=True),
        ):
            invalid = plan()
            change(invalid)
            with self.assertRaises(ValueError):
                validate_isolation_manifest(invalid)

    def test_preimage_checks_presence_and_digest(self):
        expected = {"voice/a.py": digest(b"fixture"), "voice/b.py": None}
        verify_expected({"voice/a.py": source(b"fixture")}, expected)
        for invalid in ({}, {"voice/a.py": source(b"wrong")},
                        {"voice/a.py": source(b"fixture"), "voice/b.py": source(b"extra")}):
            with self.assertRaises(ValueError):
                verify_expected(invalid, expected)

    def test_full_archive_paths_and_tamper_detection(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            files = {"voice/livekit_worker.py": source(b"fixture worker"),
                     "remote/device_action_admission.py": source(b"fixture remote")}
            record = pack(root, "worker.zip", files, "synthetic")
            self.assertEqual(set(record["files"]), set(files))
            check_archive(root, record)
            wrong = copy.deepcopy(record)
            wrong["files"]["voice/livekit_worker.py"]["sha256"] = "wrong"
            with self.assertRaises(ValueError):
                check_archive(root, wrong)
            (root / record["archive"]).write_bytes(b"tamper")
            with self.assertRaises(ValueError):
                check_archive(root, record)

    def test_path_traversal_rejected(self):
        for path in ("", "../outside", "voice/../outside", "voice//worker.py", "/outside", "voice\\worker.py"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                safe_path(path)


if __name__ == "__main__":
    unittest.main()
