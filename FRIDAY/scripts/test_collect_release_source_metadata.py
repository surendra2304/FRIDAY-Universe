"""Offline synthetic metadata collector acceptance; never contact a live server."""
import hashlib
import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from collect_release_source_metadata import (
    approved_paths, collect_metadata, normalize_room_metadata, sample,
)
from review_live_release_evidence import GateBlocked


def raw_allowlist(paths):
    raw=json.dumps({"schema":"friday-reviewed-code-paths/v1","paths":paths}).encode()
    return raw,hashlib.sha256(raw).hexdigest()


def code():
    return {"kind":"source","git_mode":"100644","immutable_sha256":None}


class SourceMetadataCollector(unittest.TestCase):
    def make_fixture(self, root):
        root=Path(root)
        (root/"api").mkdir();(root/"voice").mkdir()
        contents={"api/server.py":b"synthetic uncommitted source","voice/livekit_worker.py":b"synthetic worker"}
        for rel,data in contents.items():
            p=root/rel;p.write_bytes(data);p.chmod(0o644)
        return raw_allowlist({rel:code() for rel in contents})

    def test_real_local_inventory_hashes_all_reviewed_files_and_never_claims_rollback(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);raw,pin=self.make_fixture(root)
            (root/"api/__pycache__").mkdir()
            (root/"api/__pycache__/generated.pyc").write_bytes(b"never open cache")
            asset=root/"api/static.json";asset.write_bytes(b"{}");asset.chmod(0o644)
            paths=json.loads(raw)["paths"]
            paths["api/static.json"]={"kind":"immutable_asset","git_mode":"100644","immutable_sha256":hashlib.sha256(b"{}").hexdigest()}
            raw,pin=raw_allowlist(paths)
            result=collect_metadata(root,raw,pin)
            self.assertEqual(set(result["inventory"]["api"]),{"api/server.py","api/static.json"})
            self.assertEqual(set(result["inventory"]["worker"]),{"voice/livekit_worker.py"})
            self.assertEqual(result["inventory"]["api"]["api/server.py"]["sha256"],hashlib.sha256(b"synthetic uncommitted source").hexdigest())
            self.assertNotIn("synthetic uncommitted source",json.dumps(result))
            self.assertFalse(result["secret_exclusion_reviewed"])
            self.assertFalse(result["raw_contents_in_receipt"])
            self.assertFalse(result["rollback_artifact_created"])
            self.assertFalse(result["running_process_import_identity_verified"])
            self.assertFalse(result["operation_authorized"])

    def test_unknown_secret_path_is_never_opened(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);raw,pin=self.make_fixture(root)
            (root/".env").write_bytes(b"synthetic sensitive fixture")
            original=os.open
            opened=[]
            def guarded(name,*args,**kwargs):
                opened.append(str(name))
                self.assertNotEqual(str(name),".env")
                return original(name,*args,**kwargs)
            with patch("collect_release_source_metadata.os.open",side_effect=guarded):
                with self.assertRaisesRegex(GateBlocked,"unexpected unreviewed path"):
                    collect_metadata(root,raw,pin)
            self.assertNotIn(".env",opened)

    def test_invalid_reviewed_paths_are_rejected_before_collection(self):
        for path in ("../escape","/absolute",".env","api/.private.py","api/key.pem","api/data.sqlite","api/recording.wav","api/config.json"):
            with self.subTest(path=path):
                raw,pin=raw_allowlist({path:code()})
                with self.assertRaises(ValueError):approved_paths(raw,pin)
        raw,pin=raw_allowlist({"api/server.py":code()})
        with self.assertRaisesRegex(GateBlocked,"digest mismatch"):approved_paths(raw,"f"*64)

    def test_symlink_hardlink_special_mode_missing_and_immutable_drift_fail(self):
        for case in ("symlink","hardlink","fifo","wrong_mode","missing","extra_dir","asset_drift","symlink_root"):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as temp:
                root=Path(temp);raw,pin=self.make_fixture(root);path=root/"api/server.py"
                if case=="symlink":
                    path.unlink();path.symlink_to(root/"voice/livekit_worker.py")
                elif case=="hardlink":
                    path.unlink();os.link(root/"voice/livekit_worker.py",path)
                elif case=="fifo":
                    path.unlink();os.mkfifo(path)
                elif case=="wrong_mode":
                    path.chmod(0o600)
                elif case=="missing":
                    path.unlink()
                elif case=="extra_dir":
                    (root/"private-data").mkdir()
                elif case=="asset_drift":
                    asset=root/"api/static.json";asset.write_bytes(b'{"changed":true}');asset.chmod(0o644)
                    paths=json.loads(raw)["paths"]
                    paths["api/static.json"]={"kind":"immutable_asset","git_mode":"100644","immutable_sha256":hashlib.sha256(b"{}").hexdigest()}
                    raw,pin=raw_allowlist(paths)
                elif case=="symlink_root":
                    alias=root/"alias";alias.symlink_to(root,target_is_directory=True);root=alias
                with self.assertRaises((GateBlocked,OSError,ValueError)):
                    collect_metadata(root,raw,pin)

    def test_repeated_inventory_drift_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);raw,pin=self.make_fixture(root)
            original=sample;calls=[]
            def mutate(path,entries,dirs):
                result=original(path,entries,dirs)
                if not calls:
                    (root/"api/server.py").write_bytes(b"changed between observations")
                calls.append(True)
                return result
            with patch("collect_release_source_metadata.sample",side_effect=mutate):
                with self.assertRaisesRegex(GateBlocked,"source changed"):
                    collect_metadata(root,raw,pin)


class IndependentRoomMetadata(unittest.TestCase):
    def fixture(self):
        now=datetime(2026,12,24,10,tzinfo=timezone.utc)
        stamp=lambda seconds:(now+timedelta(seconds=seconds)).isoformat()
        maintenance={"receipt_id":"maintenance-id","observer":"maintenance-observer","observed_at":stamp(-8),
            "basis":"independent_external_admission_maintenance","worker_pid":7,"worker_started_at":stamp(-120),
            "admission_closed":True,"pending_jobs":0,"active_jobs":0,"uncertain":False}
        aggregate={"schema":"operator-room-count/v1","receipt_id":"room-id","observer":"separate-observer",
                   "observed_at":stamp(-2),"source":"authoritative_room_service_aggregate","scope":"all_friday_voice_rooms",
                   "worker_pid":7,"worker_started_at":stamp(-120),"active_rooms":0,"complete_scope":True,"audio_accessed":False}
        return aggregate,maintenance,now

    def test_actual_zero_and_nonzero_aggregate_retained_not_inferred(self):
        for count in (0,2):
            a,m,n=self.fixture();a["active_rooms"]=count
            r=normalize_room_metadata(a,m,now=n)
            self.assertEqual(r["active_rooms"],count)
            self.assertEqual(r["basis"],"independent_authoritative_room_metadata")
            self.assertTrue(r["admission_closed"])
            self.assertFalse(r["audio_accessed"])

    def test_diagnostics_heartbeat_child_count_or_unbound_scope_is_not_room_evidence(self):
        for source in ("voice_diagnostics","worker_heartbeat","process_child_count","logs","unknown"):
            with self.subTest(source=source):
                a,m,n=self.fixture();a["source"]=source
                with self.assertRaises(GateBlocked):normalize_room_metadata(a,m,now=n)
        a,m,n=self.fixture();a["scope"]="subset"
        with self.assertRaises(GateBlocked):normalize_room_metadata(a,m,now=n)

    def test_stale_open_admission_and_nonindependent_or_private_receipts_reject(self):
        for case in ("stale","future","before_admission","open","pending","uncertain","same_observer",
                     "same_receipt","boolean_count","negative_count","pid","start","partial_scope","audio","private_names"):
            with self.subTest(case=case):
                a,m,n=self.fixture()
                if case=="stale":a["observed_at"]=(n-timedelta(seconds=16)).isoformat()
                elif case=="future":a["observed_at"]=(n+timedelta(seconds=1)).isoformat()
                elif case=="before_admission":a["observed_at"]=(n-timedelta(seconds=10)).isoformat()
                elif case=="open":m["admission_closed"]=False
                elif case=="pending":m["pending_jobs"]=1
                elif case=="uncertain":m["uncertain"]=True
                elif case=="same_observer":a["observer"]=m["observer"]
                elif case=="same_receipt":a["receipt_id"]=m["receipt_id"]
                elif case=="boolean_count":a["active_rooms"]=False
                elif case=="negative_count":a["active_rooms"]=-1
                elif case=="pid":a["worker_pid"]=8
                elif case=="start":a["worker_started_at"]=(n-timedelta(seconds=12)).isoformat()
                elif case=="partial_scope":a["complete_scope"]=False
                elif case=="audio":a["audio_accessed"]=True
                elif case=="private_names":a["room_names"]=["synthetic"]
                with self.assertRaises((GateBlocked,ValueError)):normalize_room_metadata(a,m,now=n)


if __name__=="__main__":
    unittest.main()
