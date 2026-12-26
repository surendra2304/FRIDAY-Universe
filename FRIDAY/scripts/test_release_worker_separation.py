"""Pure, local release-preflight tests; no live service or DB."""
import hashlib
import tempfile
import unittest
from pathlib import Path
from release_worker_separation import (
    WORKER_ONLY, checked_archive, digest, pack, preserve_worker_snapshot,
    validate_path, verify_separation,
)


def source(data):
    return (data, "100644", hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest())


class ReleaseSeparation(unittest.TestCase):
    def test_candidate_and_rollback_api_both_preserve_worker(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            worker = {"voice/livekit_worker.py": b"quarantine", "voice/local_drain.py": b"drain"}
            expected = {name: digest(value) for name, value in worker.items()}
            w = checked_archive(root, pack(root, "worker", "fixture", {k: source(v) for k, v in worker.items()}))
            api_new = {"api/server.py": b"new", "voice/owner_session.py": b"default off"}
            api_old = {"api/server.py": b"old"}
            for name, api in (("new", api_new), ("old", api_old)):
                a = checked_archive(root, pack(root, name, "fixture", {k: source(v) for k, v in api.items()}))
                verify_separation(a, w, expected)
                preserve_worker_snapshot(w, expected)
                self.assertEqual({k: (a | w)[k] for k in w}, w)

    def test_worker_path_in_api_fails_even_if_bytes_match(self):
        worker = {"voice/livekit_worker.py": b"fixture"}
        expected = {"voice/livekit_worker.py": digest(b"fixture")}
        for path in WORKER_ONLY:
            with self.subTest(path=path), self.assertRaises(ValueError):
                verify_separation({path: b"fixture"}, worker, expected)

    def test_wrong_missing_extra_worker_snapshot_fails_closed(self):
        expected = {"voice/livekit_worker.py": digest(b"fixture")}
        for snapshot in ({}, {"voice/livekit_worker.py": b"wrong"},
                         {"voice/livekit_worker.py": b"fixture", "voice/local_drain.py": b"extra"}):
            with self.subTest(snapshot=snapshot), self.assertRaises(ValueError):
                preserve_worker_snapshot(snapshot, expected)

    def test_mutated_archive_and_entry_manifest_fail_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            record = pack(root, "fixture", "fixture", {"api/server.py": source(b"fixture")})
            record["files"]["api/server.py"]["sha256"] = digest(b"wrong")
            with self.assertRaises(ValueError):
                checked_archive(root, record)
            record = pack(root, "fixture", "fixture", {"api/server.py": source(b"fixture")})
            with (root / record["archive"]).open("ab") as stream:
                stream.write(b"tamper")
            with self.assertRaises(ValueError):
                checked_archive(root, record)

    def test_unsafe_relative_paths_rejected(self):
        for path in ("", "/absolute", "../escape", "voice/../api", "voice//worker", "voice/./worker", "voice\\worker"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                validate_path(path)


if __name__ == "__main__":
    unittest.main()
