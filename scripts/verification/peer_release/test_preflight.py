import copy
import subprocess
import unittest
from unittest.mock import patch
from pathlib import Path
import preflight as p

NOW = 1000

p.configure_policy({"host": "fixture-host", "agents": {name: {
    "root": "/offline/" + name, "unit": name + ".service", "venv": "/offline/python",
    "python": "3.12.3", "dropins": ["fixture.conf"], "route": "/fixture",
    "upstream": "fixture.invalid:9999", "preserve": {"requirements.txt": "a" * 40},
    "packages": {"fixture": "1.0"}} for name in p.ALLOWLIST["agents"]}})

class ReleaseTests(unittest.TestCase):
    def fixture(self, agent):
        c = p.MANIFEST["agents"][agent]
        old = {k: v["before"] for k, v in c["files"].items()}
        new = {k: v["after"] for k, v in c["files"].items()}
        live = {"captured_at": NOW, "host": p.MANIFEST["host"], "root": c["root"],
                "unit": c["unit"], "venv": c["venv"], "python": "3.12.3",
                "dropins": c["dropins"], "root_directory": "", "root_image": "",
                "bind_paths": [], "bind_read_only_paths": [], "route": c["route"],
                "upstream": c["upstream"], "tree_kind": "plain_source",
                "active_state": "active", "pid": 42, "liveness_status": 200,
                "readiness_status": 200, "path_types_checked": True,
                "writers_quiesced": True, "preserve": copy.deepcopy(c["preserve"]),
                "packages": copy.deepcopy(c["packages"]), "files": old.copy()}
        candidate = {"head": c["revision"], "clean": True, "files": new}
        return live, candidate, old, new

    def test_both_two_files_exact(self):
        for agent in p.MANIFEST["agents"]:
            live, candidate, old, new = self.fixture(agent)
            plan = p.build_plan(agent, candidate, live, now=NOW)
            self.assertEqual(plan["mode"], "dry-run-only")
            self.assertEqual({a["operation"] for a in plan["actions"]}, {"create", "replace"})
            self.assertEqual(plan["backup"], old)
            self.assertEqual(plan["expected_postimages"], new)
            self.assertFalse(plan["whole_tree_clean_verified"])
            self.assertFalse(plan["restart_performed"])

    def test_git_digest(self):
        data = b"test fixture\n"
        expected = subprocess.check_output(["git", "hash-object", "--stdin"], input=data).decode().strip()
        self.assertEqual(p.git_blob(data), expected)

    def test_candidate_git_metadata_refuses_symlink(self):
        agent = "IntelX"
        head = p.MANIFEST["agents"]["IntelX"]["revision"]
        with patch.object(p, "git_read", side_effect=[head.encode(), b"", b"120000 blob abc\tIntelX/intelx/api/router.py"]):
            with self.assertRaises(p.Blocked):
                p.candidate_snapshot(agent, Path("/offline"))

    def test_candidate_git_metadata_refuses_dirty(self):
        head = p.MANIFEST["agents"]["IntelX"]["revision"]
        with patch.object(p, "git_read", side_effect=[head.encode(), b"?? unexpected"]):
            with self.assertRaises(p.Blocked):
                p.candidate_snapshot("IntelX", Path("/offline"))

    def test_backup_root_must_be_absolute(self):
        with self.assertRaises(p.Blocked):
            p.backup_snapshot("Futuris", Path("relative"))

    def test_prior_integrated_revision_not_valid_for_scoped_intelx(self):
        live, candidate, _, _ = self.fixture("IntelX")
        candidate["head"] = p.MANIFEST["agents"]["Futuris"]["integrated_revision"]
        with self.assertRaises(p.Blocked):
            p.build_plan("IntelX", candidate, live, now=NOW)

    def test_candidate_drift_and_dirty(self):
        for key, value in [("clean", False), ("head", "bogus"), ("files", {"unexpected": "a"})]:
            live, candidate, _, _ = self.fixture("IntelX")
            candidate[key] = value
            with self.assertRaises(p.Blocked):
                p.build_plan("IntelX", candidate, live, now=NOW)

    def test_stale_unhealthy_or_uncoordinated(self):
        for key, value in [("captured_at", NOW - 301), ("readiness_status", 0), ("writers_quiesced", False),
                           ("path_types_checked", False), ("host", "other"), ("venv", "/tmp/hijack"),
                           ("tree_kind", "git"), ("bind_paths", ["unexpected"])]:
            live, candidate, _, _ = self.fixture("Futuris")
            live[key] = value
            with self.assertRaises(p.Blocked):
                p.build_plan("Futuris", candidate, live, now=NOW)

    def test_live_manifest_version_preimage_drift(self):
        for key in ("preserve", "packages", "files"):
            live, candidate, _, _ = self.fixture("IntelX")
            live[key][next(iter(live[key]))] = "unexpected"
            with self.assertRaises(p.Blocked):
                p.build_plan("IntelX", candidate, live, now=NOW)

    def test_new_path_already_present(self):
        live, candidate, old, _ = self.fixture("IntelX")
        target = next(path for path, before in old.items() if before is None)
        live["files"][target] = "existing"
        with self.assertRaises(p.Blocked):
            p.build_plan("IntelX", candidate, live, now=NOW)

    def test_rollback_exact_even_when_failed_service(self):
        for agent in p.MANIFEST["agents"]:
            live, _, old, new = self.fixture(agent)
            live.update(files=new.copy(), pid=0, active_state="failed", liveness_status=0, readiness_status=0)
            plan = p.rollback_plan(agent, live, old, now=NOW)
            self.assertEqual({a["operation"] for a in plan["actions"]}, {"remove", "restore"})
            self.assertEqual({a["path"]: a["after"] for a in plan["actions"]}, old)

    def test_rollback_refuses_partial_or_modified_candidate(self):
        live, _, old, new = self.fixture("Futuris")
        live["files"] = new.copy()
        live["files"][next(iter(new))] = "drift"
        with self.assertRaises(p.Blocked):
            p.rollback_plan("Futuris", live, old, now=NOW)
        live["files"] = old.copy()
        with self.assertRaises(p.Blocked):
            p.rollback_plan("Futuris", live, old, now=NOW)

    def test_rollback_refuses_bad_backup_no_partial_plan(self):
        live, _, old, new = self.fixture("Futuris")
        live["files"] = new.copy()
        old[next(iter(old))] = "corrupt backup"
        with self.assertRaises(p.Blocked):
            p.rollback_plan("Futuris", live, old, now=NOW)

if __name__ == "__main__":
    unittest.main()
