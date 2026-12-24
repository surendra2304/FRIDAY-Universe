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



class LiveReleaseEvidence(unittest.TestCase):
    """The new gate checks actual rollback preimages, not just package separation."""
    def fixture(self, phase="pre"):
        from datetime import datetime, timedelta, timezone
        from review_live_release_evidence import _inventory_digest
        now = datetime(2026, 12, 24, 12, tzinfo=timezone.utc)
        def stamp(seconds):
            return (now + timedelta(seconds=seconds)).isoformat()
        def row(data):
            return {"sha256":digest(data), "bytes":len(data), "git_mode":"100644",
                    "git_blob_sha1":hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()}
        api_old={"api/server.py":row(b"old API")}
        api_new={"api/server.py":row(b"new API"),"voice/owner_session.py":row(b"default off")}
        worker_old={"voice/livekit_worker.py":row(b"old worker")}
        worker_new={"voice/livekit_worker.py":row(b"new worker"),"voice/local_drain.py":row(b"drain")}
        plan={"schema":"friday-worker-separated-release-review/v1","signed_voice_issuance_required_value":"0",
              "signed_reader_activation_authorized":False,"worker_install_requires_independently_verified_maintenance_or_drain":True,
              "api":{"candidate":{"files":api_new},"rollback":{"files":api_old}},
              "worker":{"candidate":{"files":worker_new},"rollback":{"files":worker_old}}}
        import copy
        api,worker=copy.deepcopy((api_old,worker_old) if phase=="pre" else (api_new,worker_new))
        evidence={"schema":"friday-live-release-evidence/v1","phase":phase,"plan_sha256":"a"*64,
            "snapshot":{"observed_at":stamp(-10),"observer":"snapshot-observer",
                "inventory":{"api":api,"worker":worker},"repeat_inventory_sha256":_inventory_digest(api,worker),
                "complete_inventory":True,"code_only_reviewed_allowlist":True,"secret_exclusion_reviewed":True,
                "raw_contents_in_receipt":False,"ui_action":"preserve","ui_before_sha256":"c"*64,"ui_current_sha256":"c"*64,
                "api_process":{"pid":1,"started_at":stamp(-120),"unit":"FRIDAY.service",
                               "source_root":"FRIDAY/src/friday","entrypoint_verified":True},
                "worker_process":{"pid":2,"started_at":stamp(-120),"unit":"FRIDAY-Voice.service",
                                  "source_root":"FRIDAY/src/friday","entrypoint_verified":True}},
            "approval":{"receipt_id":"approval-id","approved":True,"authority":"human-owner","scope":"voice_release_maintenance",
                        "plan_sha256":"a"*64,"window_start":stamp(-60),"window_end":stamp(60)},
            "maintenance":{"receipt_id":"maintenance-id","observer":"maintenance-observer","observed_at":stamp(-8),
                "basis":"independent_external_admission_maintenance","worker_pid":2,"worker_started_at":stamp(-120),
                "admission_closed":True,"pending_jobs":0,"active_jobs":0,"uncertain":False},
            "room_observation":{"receipt_id":"room-id","observer":"independent-room-observer","observed_at":stamp(-3),
                "basis":"independent_authoritative_room_metadata","worker_pid":2,"worker_started_at":stamp(-120),
                "admission_closed":True,"active_rooms":0,"complete_scope":True,"audio_accessed":False},
            "health":None}
        if phase=="post":
            evidence["health"]={"observed_at":stamp(-1),"basis":"local_metadata_liveness","api_pid":1,"worker_pid":2,
                "api_liveness":"ok","worker_liveness":"ok","signed_voice_issuance_enabled":False,
                "provider_or_db_probe":False,"private_audio_accessed":False}
        return plan,evidence,now

    def review(self, plan, evidence, now):
        from review_live_release_evidence import evaluate
        return evaluate(plan,evidence,plan_digest="a"*64,expected_evidence_digest="b"*64,
                        evidence_digest="b"*64,now=now)

    def test_structurally_complete_pre_and_post_are_not_authorization_or_functional_acceptance(self):
        for phase in ("pre","post"):
            with self.subTest(phase=phase):
                result=self.review(*self.fixture(phase))
                self.assertEqual(result["status"],"structural_checks_passed_human_review_required")
                self.assertIs(result["operation_authorized"],False)
                self.assertIs(result["functional_acceptance"],False)

    def test_old_live_api_modified_or_worker_rollback_mismatches_block(self):
        for family,path in (("api","api/server.py"),("worker","voice/livekit_worker.py")):
            with self.subTest(family=family):
                plan,evidence,now=self.fixture()
                evidence["snapshot"]["inventory"][family][path]["sha256"]="f"*64
                with self.assertRaisesRegex(ValueError,"exact rollback bytes/mode mismatch"):
                    self.review(plan,evidence,now)

    def test_actual_inventory_scope_and_live_process_identity_fail_closed(self):
        for case in ("extra","missing","mode","repeat","incomplete","unknown_import","same_pid",
                     "secret_review","raw_contents","credential_field","ui_replace","ui_drift"):
            with self.subTest(case=case):
                plan,evidence,now=self.fixture()
                s=evidence["snapshot"]
                if case=="extra":s["inventory"]["api"][".env"]=dict(s["inventory"]["api"]["api/server.py"])
                elif case=="missing":s["inventory"]["api"].clear()
                elif case=="mode":s["inventory"]["api"]["api/server.py"]["git_mode"]="100755"
                elif case=="repeat":s["repeat_inventory_sha256"]="d"*64
                elif case=="incomplete":s["complete_inventory"]=False
                elif case=="unknown_import":s["api_process"]["entrypoint_verified"]=False
                elif case=="same_pid":s["api_process"]["pid"]=2
                elif case=="secret_review":s["secret_exclusion_reviewed"]=False
                elif case=="raw_contents":s["raw_contents_in_receipt"]=True
                elif case=="credential_field":s["credential_value"]="synthetic"
                elif case=="ui_replace":s["ui_action"]="replace"
                elif case=="ui_drift":s["ui_current_sha256"]="d"*64
                with self.assertRaises(ValueError):self.review(plan,evidence,now)

    def test_approval_drain_and_independent_room_evidence_fail_closed(self):
        from datetime import timedelta
        for case in ("approval_absent","approval_wrong_plan","approval_expired","open_admission","pending_job",
                     "active_job","uncertain","old_pid","stale_room","future_room","active_room","bool_zero",
                     "same_observer","same_receipt","audio_seen","incomplete_room_scope","unbound_receipt"):
            with self.subTest(case=case):
                plan,evidence,now=self.fixture()
                a,m,r=(evidence[k] for k in ("approval","maintenance","room_observation"))
                if case=="approval_absent":a["approved"]=False
                elif case=="approval_wrong_plan":a["plan_sha256"]="f"*64
                elif case=="approval_expired":a["window_end"]=(now-timedelta(seconds=1)).isoformat()
                elif case=="open_admission":m["admission_closed"]=False
                elif case=="pending_job":m["pending_jobs"]=1
                elif case=="active_job":m["active_jobs"]=1
                elif case=="uncertain":m["uncertain"]=True
                elif case=="old_pid":m["worker_pid"]=3
                elif case=="stale_room":r["observed_at"]=(now-timedelta(seconds=16)).isoformat()
                elif case=="future_room":r["observed_at"]=(now+timedelta(seconds=1)).isoformat()
                elif case=="active_room":r["active_rooms"]=1
                elif case=="bool_zero":r["active_rooms"]=False
                elif case=="same_observer":r["observer"]=m["observer"]
                elif case=="same_receipt":r["receipt_id"]=m["receipt_id"]
                elif case=="audio_seen":r["audio_accessed"]=True
                elif case=="incomplete_room_scope":r["complete_scope"]=False
                elif case=="unbound_receipt":r["worker_started_at"]=(now-timedelta(seconds=2)).isoformat()
                with self.assertRaises(ValueError):self.review(plan,evidence,now)

    def test_post_exact_candidate_and_metadata_liveness_required(self):
        for case in ("wrong_source","missing_health","bad_health","wrong_process","issuance_on","database_probe","audio_access"):
            with self.subTest(case=case):
                plan,evidence,now=self.fixture("post")
                h=evidence["health"]
                if case=="wrong_source":evidence["snapshot"]["inventory"]["api"]["api/server.py"]["sha256"]="d"*64
                elif case=="missing_health":evidence["health"]=None
                elif case=="bad_health":h["api_liveness"]="unavailable"
                elif case=="wrong_process":h["worker_pid"]=5
                elif case=="issuance_on":h["signed_voice_issuance_enabled"]=True
                elif case=="database_probe":h["provider_or_db_probe"]=True
                elif case=="audio_access":h["private_audio_accessed"]=True
                with self.assertRaises(ValueError):self.review(plan,evidence,now)

    def test_unpinned_evidence_digest_is_blocked(self):
        from review_live_release_evidence import evaluate
        plan,evidence,now=self.fixture()
        with self.assertRaisesRegex(ValueError,"pinned evidence digest"):
            evaluate(plan,evidence,plan_digest="a"*64,expected_evidence_digest="b"*64,
                     evidence_digest="c"*64,now=now)


    def test_duplicate_evidence_keys_and_mode_changed_archive_rejected(self):
        from review_live_release_evidence import _unique_object, check_archives
        with self.assertRaisesRegex(ValueError,"duplicate metadata key"):
            _unique_object([("approved",False),("approved",True)])
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            plan={}
            for family,path in (("api","api/server.py"),("worker","voice/livekit_worker.py")):
                plan[family]={}
                for label in ("candidate","rollback"):
                    plan[family][label]=pack(root,f"{family}-{label}","fixture",{path:source(b"fixture")})
            check_archives(root,plan)
            plan["api"]["rollback"]["files"]["api/server.py"]["git_mode"]="100755"
            with self.assertRaisesRegex(ValueError,"archive mode differs"):
                check_archives(root,plan)

if __name__ == "__main__":
    unittest.main()
