"""Synthetic localhost-only standard-library tests; all state is temporary."""
import hashlib
import multiprocessing as mp
import os
import sqlite3
import shutil
import tempfile
import threading
import time
import unittest
from pathlib import Path
from persistent_gate import PersistentGate,JournalIdentity,TransportStartDenied,Operation,Outcome,canonical_digest,gated_put,gated_log_reads

F=canonical_digest({"target":"synthetic-fixture","intent":"no external request"})
G=canonical_digest({"target":"different-fixture"})
PROOF=canonical_digest({"evidence":"independent synthetic durable record"})
SHA="a"*40
def op(i,method="GET",fingerprint=F):return Operation(method,i,fingerprint)
class Response:
    def __init__(self,status=200,headers=None,payload=None,text=""):
        self.status_code=status;self.headers=headers or {};self._payload=payload or {};self.text=text
    def json(self):return self._payload

def adapter(fn):
    return lambda permit:permit.run(fn)
def put_adapter(fn):
    return lambda sha,permit:permit.run(lambda timeout:fn(sha,timeout))
def fixture_receipt(op,status,resource,resp):
    # Synthetic known fixture response/route policy; not authenticated upstream proof.
    return isinstance(resp,Response) and (
        bool(resource) or op.method=="DELETE" and status==204)
def fixture_recovery(proof):
    return (proof.get("proof_digest")==PROOF and proof.get("operator_ref")=="fixture-operator"
            and proof.get("kind") in ("operation_reconciliation","hold_recovery"))
def open_gate(path,identity=None,**kwargs):
    return PersistentGate(path,bootstrap=identity is None,expected_identity=identity,
        receipt_verifier=fixture_receipt,recovery_verifier=fixture_recovery,**kwargs)
def _waiting_child(path,identity,ready,release,results):
    g=open_gate(path,identity,deadline=2)
    def send(t):
        ready.set();release.wait(t/2);return Response(201,payload={"number":22})
    r=g.request(op("child","POST"),adapter(send));results.put(r.metadata())

def _crash_child(path,identity):
    g=open_gate(path,identity)
    g.request(op("crash","POST"),adapter(lambda t:os._exit(17)))

def _contender(path,identity,start,counter,results,idx):
    g=open_gate(path,identity,deadline=1)
    start.wait(3)
    def send(t):
        with counter.get_lock():counter.value+=1
        time.sleep(.15)
        return Response(201,payload={"number":123})
    o=g.request(op("same","POST"),adapter(send))
    results.put((o.source,o.reason,o.receipt_digest))

class GateTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"journal.sqlite"
        self.g=open_gate(self.path,deadline=.15,wait=.08,fallback=2)
        self.calls=0
    def tearDown(self):self.tmp.cleanup()
    def send(self,status=200,headers=None,payload=None,text=""):
        def f(t):
            self.calls+=1
            self.assertGreater(t,0)
            return Response(status,headers,payload,text)
        return adapter(f)
    def reopen(self):return open_gate(self.path,self.g.identity,deadline=.15,wait=.08,fallback=2)
    def rec(self,g,o,verdict="committed",**kwargs):
        params=dict(verdict=verdict,proof_digest=PROOF,operator_authorized=True,operator_ref="fixture-operator",
                    transport_quiescent=True,resource={"number":42},observed_status=201)
        params.update(kwargs);return g.reconcile(o,**params)
    def test_01_first_read(self):
        r=self.g.request(op("r"),self.send())
        self.assertTrue(r.ok);self.assertEqual(self.calls,1);self.assertIsNotNone(r.receipt_digest)
    def test_02_exact_mutation_receipt_restart(self):
        o=op("m","POST");a=self.g.request(o,self.send(201,payload={"number":42,"private":"fixture-private"}))
        b=self.reopen().request(o,self.send(201))
        self.assertEqual((b.source,b.resource,b.receipt_digest),("journal",{"number":42},a.receipt_digest))
        self.assertIsNone(b.response);self.assertFalse(b.ok);self.assertEqual(self.calls,1)
        self.assertEqual(a.recorded_receipt,b.recorded_receipt)
        self.assertEqual(canonical_digest(b.recorded_receipt),b.receipt_digest)
    def test_03_identity_mismatch(self):
        self.g.request(op("m","POST"),self.send(201))
        self.assertEqual(self.reopen().request(op("m","POST",G),self.send()).reason,"operation_identity_conflict")
        self.assertEqual(self.calls,1)
    def test_04_method_mismatch(self):
        self.g.request(op("m","POST"),self.send(201))
        self.assertEqual(self.g.request(op("m","PUT"),self.send()).status,409);self.assertEqual(self.calls,1)
    def test_05_invalid_operation(self):
        for bad in (Operation("TRACE","x",F),Operation("POST","unsafe/id",F),Operation("POST","x","bad")):
            self.assertEqual(self.g.request(bad,self.send()).status,400)
        self.assertEqual(self.calls,0)
    def test_06_primary_latch_persists(self):
        o=op("r");r=self.g.request(o,self.send(403,{"x-ratelimit-remaining":"0","retry-after":"60"}))
        self.assertEqual(r.reason,"primary_rate_limit")
        self.assertEqual(self.reopen().request(op("new","POST"),self.send()).reason,"held_quota");self.assertEqual(self.calls,1)
    def test_07_secondary_rate_limit(self):
        r=self.g.request(op("r"),self.send(403,{"retry-after":"10"},text='{"message":"secondary rate limit"}'))
        self.assertEqual(r.reason,"secondary_rate_limit")
    def test_08_generic_permission_halt(self):
        r=self.g.request(op("r"),self.send(403,text='{"message":"not authorized"}'))
        self.assertEqual(r.reason,"permission_denied")
        self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"held_permission")
    def test_09_401_halt(self):
        self.g.request(op("r"),self.send(401))
        self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"held_permission")
    def test_10_success_exhaustion_halts_next(self):
        r=self.g.request(op("m","POST"),self.send(201,{"x-ratelimit-remaining":"0"},payload={"id":1}))
        self.assertTrue(r.ok);self.assertEqual(r.reason,"quota_exhausted")
        self.assertEqual(self.reopen().request(op("next"),self.send()).reason,"held_quota")
        self.assertEqual(self.reopen().request(op("m","POST"),self.send()).receipt_digest,r.receipt_digest)
    def test_11_oversize_delay_manual(self):
        self.g.request(op("r"),self.send(429,{"retry-after":"999999999999999"}))
        self.assertEqual(self.reopen().request(op("next"),self.send()).reason,"held_quota_manual")
    def test_12_cooldown_not_auto_released(self):
        wall=[1000.];g=open_gate(self.path,self.g.identity,wall=lambda:wall[0],fallback=2)
        o=op("r");g.request(o,self.send(429,{"retry-after":"2"}))
        wall[0]+=4;h=open_gate(self.path,self.g.identity,wall=lambda:wall[0],fallback=2)
        self.assertEqual(h.request(op("later"),self.send()).reason,"held_quota")
        self.assertEqual(h.recover_hold(o,proof_digest=PROOF,operator_authorized=True,operator_ref="fixture-operator",verified_recovery=True).status,200)
        self.assertTrue(h.request(op("new"),self.send()).ok)
    def test_13_recovery_refuses_early_wait(self):
        wall=[1000.];g=open_gate(self.path,self.g.identity,wall=lambda:wall[0],fallback=2)
        o=op("r");g.request(o,self.send(429,{"retry-after":"20"}))
        self.assertEqual(g.recover_hold(o,proof_digest=PROOF,operator_authorized=True,operator_ref="fixture-operator",verified_recovery=True).reason,"cooldown_not_elapsed")
    def test_14_recovery_requires_exact_proof(self):
        o=op("r");self.g.request(o,self.send(403))
        self.assertEqual(self.g.recover_hold(op("r",fingerprint=G),proof_digest=PROOF,operator_authorized=True,operator_ref="fixture-operator",verified_recovery=True).status,409)
        self.assertEqual(self.g.recover_hold(o,proof_digest=PROOF,operator_authorized=False,operator_ref="fixture-operator",verified_recovery=True).status,400)
        self.assertEqual(self.g.recover_hold(o,proof_digest=PROOF,operator_authorized=True,operator_ref="fixture-operator",verified_recovery=True).status,200)
    def test_15_mutation_timeout_bounded(self):
        o=op("m","POST");stop=threading.Event();start=time.monotonic()
        try:
            r=self.g.request(o,adapter(lambda t:stop.wait(3) or Response(201)))
            self.assertLess(time.monotonic()-start,.7);self.assertEqual(r.reason,"transport_outcome_unknown")
            self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"held_mutation_reconciliation")
            self.assertEqual(self.rec(self.reopen(),o,transport_quiescent=False).status,400)
        finally:stop.set()
    def test_16_transport_failure_no_raw_text(self):
        def broken(t):raise OSError("synthetic private exception marker")
        r=self.g.request(op("m","POST"),adapter(broken))
        self.assertNotIn("private",str(r.metadata()))
        self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"held_mutation_reconciliation")
        self.assertNotIn(b"synthetic private exception marker",self.path.read_bytes())
    def test_17_5xx_ambiguous(self):
        o=op("m","POST");r=self.g.request(o,self.send(503))
        self.assertEqual(r.reason,"mutation_outcome_unknown")
        self.assertEqual(self.reopen().request(o,self.send()).reason,"operation_reconciliation_required")
    def test_18_redirect_mutation_ambiguous(self):
        r=self.g.request(op("m","PATCH"),self.send(307))
        self.assertEqual(r.reason,"mutation_outcome_unknown")
    def test_19_committed_reconciliation_exact_receipt(self):
        o=op("m","POST");self.g.request(o,self.send(500))
        self.assertEqual(self.rec(self.reopen(),op("m","POST",G)).status,409)
        self.assertEqual(self.rec(self.reopen(),o,resource={}).status,400)
        r=self.rec(self.reopen(),o)
        again=self.reopen().request(o,self.send(201))
        self.assertEqual((again.receipt_digest,again.resource),(r.receipt_digest,{"number":42}))
        self.assertEqual(self.calls,1);self.assertTrue(self.reopen().request(op("fresh"),self.send()).ok)
    def test_20_absent_reconciliation_no_replay(self):
        o=op("m","POST");self.g.request(o,self.send(500))
        out=self.rec(self.reopen(),o,"absent",resource=None,observed_status=None)
        self.assertEqual(out.reason,"reconciled_absent")
        self.assertEqual(self.reopen().request(o,self.send()).reason,"prior_reconciled_absent")
        self.assertEqual(self.calls,1)
    def test_21_read_transport_hold(self):
        def broken(t):raise OSError()
        o=op("r");self.g.request(o,adapter(broken))
        self.assertEqual(self.reopen().request(op("fresh"),self.send()).reason,"held_transport_recovery")
        self.assertEqual(self.rec(self.reopen(),o,"read_recovered",resource=None,observed_status=None).source,"journal")
        self.assertTrue(self.reopen().request(op("fresh"),self.send()).ok)
    def test_22_process_reservation_shared(self):
        ctx=mp.get_context("fork");ready=ctx.Event();release=ctx.Event();results=ctx.Queue()
        proc=ctx.Process(target=_waiting_child,args=(self.path,self.g.identity,ready,release,results));proc.start()
        try:
            self.assertTrue(ready.wait(3))
            self.assertEqual(self.reopen().request(op("parent"),self.send()).reason,"admission_busy_or_recovery_required")
            self.assertEqual(self.calls,0)
        finally:release.set();proc.join(5)
        self.assertEqual(proc.exitcode,0);self.assertEqual(results.get(timeout=2)["resource"],{"number":22})
    def test_23_concurrent_duplicate_one_start(self):
        ctx=mp.get_context("fork");start=ctx.Event();counter=ctx.Value("i",0);results=ctx.Queue()
        procs=[ctx.Process(target=_contender,args=(self.path,self.g.identity,start,counter,results,i)) for i in range(6)]
        for p in procs:p.start()
        start.set()
        for p in procs:p.join(5);self.assertEqual(p.exitcode,0)
        self.assertEqual(counter.value,1)
        values=[results.get(timeout=2) for _ in procs]
        self.assertEqual(sum(v[0]=="github" for v in values),1)
        self.assertEqual(self.reopen().lookup(op("same","POST")).resource,{"number":123})
    def test_24_crash_persistent_reservation_reconcile(self):
        ctx=mp.get_context("fork");p=ctx.Process(target=_crash_child,args=(self.path,self.g.identity));p.start();p.join(5)
        self.assertEqual(p.exitcode,17)
        g=self.reopen();self.assertEqual(g.request(op("fresh"),self.send()).reason,"admission_busy_or_recovery_required")
        self.assertEqual(g.request(op("crash","POST"),self.send()).reason,"operation_reconciliation_required")
        self.assertEqual(self.rec(g,op("crash","POST")).resource,{"number":42})
        self.assertTrue(self.reopen().request(op("fresh"),self.send()).ok)
    def test_25_journal_lock_bounded_fail_closed(self):
        db=sqlite3.connect(self.path,timeout=.1,isolation_level=None);db.execute("BEGIN IMMEDIATE")
        start=time.monotonic()
        try:
            r=self.g.request(op("r"),self.send())
            self.assertEqual(r.reason,"journal_unavailable");self.assertLess(time.monotonic()-start,.5)
        finally:db.rollback();db.close()
        self.assertEqual(self.calls,0)
    def test_26_compound_put_exact_and_duplicate(self):
        g=self.g;calls=[]
        def put(sha,t):calls.append(sha);return Response(200,payload={"sha":"b"*40})
        args=dict(expected_sha=SHA,allow_create=False,create_access_verified=False)
        a=gated_put(g,op("pre"),self.send(payload={"sha":SHA}),op("put","PUT"),put_adapter(put),**args)
        b=gated_put(self.reopen(),op("pre2"),self.send(payload={"sha":SHA}),op("put","PUT"),put_adapter(put),**args)
        self.assertEqual(a.receipt_digest,b.receipt_digest);self.assertEqual(calls,[SHA]);self.assertEqual(self.calls,1)
    def test_27_compound_put_changed_preimage(self):
        r=gated_put(self.g,op("pre"),self.send(payload={"sha":"b"*40}),op("put","PUT"),
                   lambda *a:self.fail("PUT invoked"),expected_sha=SHA,allow_create=False,create_access_verified=False)
        self.assertEqual(r.reason,"preimage_changed")
    def test_28_preflight_404_requires_independent_authorization(self):
        for a,b in ((False,False),(True,False),(False,True)):
            r=gated_put(self.g,op(f"pre{a}{b}"),self.send(404),op(f"p{a}{b}","PUT"),
                lambda *a:self.fail("PUT invoked"),expected_sha=None,allow_create=a,create_access_verified=b)
            self.assertEqual(r.status,404)
        called=[]
        r=gated_put(self.g,op("preyes"),self.send(404),op("pyes","PUT"),put_adapter(lambda sha,t:(called.append(sha) or Response(201,payload={"sha":"b"*40}))),
            expected_sha=None,allow_create=True,create_access_verified=True)
        self.assertTrue(r.ok);self.assertEqual(called,[None])
    def test_29_preflight_exhaustion_blocks_put(self):
        r=gated_put(self.g,op("pre"),self.send(404,{"x-ratelimit-remaining":"0"}),op("put","PUT"),
            lambda *a:self.fail("PUT invoked"),expected_sha=None,allow_create=True,create_access_verified=True)
        self.assertEqual(r.reason,"held_quota")
    def test_30_log_loop_stops(self):
        a=gated_log_reads(self.g,[(op("r1"),self.send()),(op("r2"),self.send(429)),(op("r3"),self.send())])
        self.assertEqual(len(a),2);self.assertEqual(self.calls,2)
    def test_31_receipt_omits_raw_body_and_response(self):
        r=self.g.request(op("m","POST"),self.send(201,payload={"id":42,"token":"fixture-token-secret"},text="fixture-text-secret"))
        self.assertEqual(r.resource,{"id":42});self.assertNotIn("response",r.metadata())
        b=self.path.read_bytes();self.assertNotIn(b"fixture-token-secret",b);self.assertNotIn(b"fixture-text-secret",b)
    def test_32_proof_digest_and_recovery_audit_persist(self):
        o=op("m","POST");self.g.request(o,self.send(500));self.rec(self.reopen(),o)
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT proof_digest FROM operations").fetchone()[0],PROOF)
            self.assertEqual(db.execute("SELECT kind,proof_digest,operator_ref FROM recovery").fetchone(),("committed",PROOF,"fixture-operator"))
    def test_33_invalid_create_booleans(self):
        r=gated_put(self.g,op("pre"),self.send(404),op("put","PUT"),lambda *a:self.fail(),
             expected_sha=None,allow_create="yes",create_access_verified=True)
        self.assertEqual(r.status,400);self.assertEqual(self.calls,0)

    def test_34_tampered_receipt_denies_replay(self):
        o=op("m","POST");self.g.request(o,self.send(201,payload={"number":42}))
        with sqlite3.connect(self.path) as db:
            db.execute("UPDATE operations SET resource=? WHERE operation_id=?",('{"number":43}',o.operation_id))
        out=self.reopen().request(o,self.send())
        self.assertEqual(out.reason,"receipt_integrity_unknown")
        self.assertEqual(self.calls,1)
    def test_35_invalid_operator_ref(self):
        o=op("m","POST");self.g.request(o,self.send(500))
        self.assertEqual(self.rec(self.reopen(),o,operator_ref="").status,400)
        self.assertEqual(self.reopen().request(op("fresh"),self.send()).reason,"held_mutation_reconciliation")
    def test_36_compound_identity_binds_expected_preimage(self):
        def put(sha,t):return Response(200,payload={"sha":"b"*40})
        a=gated_put(self.g,op("pre"),self.send(payload={"sha":SHA}),op("put","PUT"),put_adapter(put),
             expected_sha=SHA,allow_create=False,create_access_verified=False)
        b=gated_put(self.g,op("pre2"),self.send(payload={"sha":"c"*40}),op("put","PUT"),put_adapter(put),
             expected_sha="c"*40,allow_create=False,create_access_verified=False)
        self.assertTrue(a.ok);self.assertEqual(b.reason,"operation_identity_conflict")
        self.assertEqual(self.calls,1)

    def test_37_empty_created_success_ambiguous_no_retry(self):
        o=op("m","POST");r=self.g.request(o,self.send(201))
        self.assertFalse(r.ok);self.assertEqual(r.reason,"mutation_success_identity_unverified")
        self.assertEqual(self.reopen().request(o,self.send(201)).reason,"operation_reconciliation_required")
        self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"held_mutation_reconciliation")
        self.assertEqual(self.calls,1)
    def test_38_nested_contents_receipt(self):
        o=op("m","PUT");r=self.g.request(o,self.send(200,payload={"content":{"sha":"b"*40},"commit":{"sha":"c"*40}}))
        self.assertTrue(r.ok);self.assertEqual(r.resource,{"content_sha":"b"*40,"commit_sha":"c"*40})
        self.assertEqual(self.reopen().lookup(o).recorded_receipt,r.recorded_receipt)
    def test_39_delete_ack_no_replay(self):
        o=op("m","DELETE");r=self.g.request(o,self.send(204))
        self.assertTrue(r.ok);self.assertEqual(self.reopen().request(o,self.send(204)).receipt_digest,r.receipt_digest)
        self.assertEqual(self.calls,1)
    def test_40_202_is_only_acceptance_not_commit(self):
        o=op("m","POST");r=self.g.request(o,self.send(202,payload={"id":42}))
        self.assertFalse(r.ok);self.assertEqual(r.reason,"mutation_acceptance_unverified")
        self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"held_mutation_reconciliation")
    def test_41_non_delete_204_ambiguous(self):
        o=op("m","POST");r=self.g.request(o,self.send(204))
        self.assertFalse(r.ok);self.assertEqual(r.reason,"mutation_success_identity_unverified")

    def test_42_scope_identity_mismatch_fails_closed(self):
        with self.assertRaisesRegex(ValueError,"scope does not match"):
            PersistentGate(self.path,scope_ref="other-fixture",expected_identity=self.g.identity)
        self.assertTrue(self.reopen().request(op("r"),self.send()).ok)
    def test_43_ambiguous_success_plus_quota_preserves_both_holds(self):
        wall=[1000.];g=open_gate(self.path,self.g.identity,wall=lambda:wall[0],fallback=2)
        o=op("m","POST");r=g.request(o,self.send(201,{"x-ratelimit-remaining":"0","x-ratelimit-reset":"1020"}))
        self.assertFalse(r.ok)
        self.assertEqual(self.rec(g,o).reason,"reconciled_committed")
        h=open_gate(self.path,self.g.identity,wall=lambda:wall[0],fallback=2)
        self.assertEqual(h.request(op("new"),self.send()).reason,"held_quota")
        self.assertEqual(h.recover_hold(o,proof_digest=PROOF,operator_authorized=True,operator_ref="fixture-operator",verified_recovery=True).reason,"cooldown_not_elapsed")
        wall[0]=1021.
        self.assertEqual(h.request(op("new"),self.send()).reason,"held_quota")
        self.assertEqual(h.recover_hold(o,proof_digest=PROOF,operator_authorized=True,operator_ref="fixture-operator",verified_recovery=True).status,200)
        self.assertTrue(h.request(op("new"),self.send()).ok)

    def test_44_oversized_primary_reset_manual_never_fallback(self):
        wall=[1000.];g=open_gate(self.path,self.g.identity,wall=lambda:wall[0],fallback=2)
        o=op("oversized");r=g.request(o,self.send(403,{"x-ratelimit-remaining":"0","x-ratelimit-reset":"999999999999999"}))
        self.assertEqual(r.reason,"primary_rate_limit");self.assertIsNone(r.retry_after_seconds)
        wall[0]+=10000;h=open_gate(self.path,self.g.identity,wall=lambda:wall[0],fallback=2)
        self.assertEqual(h.request(op("new"),self.send()).reason,"held_quota_manual")
        self.assertEqual(h.recover_hold(o,proof_digest=PROOF,operator_authorized=True,operator_ref="fixture-operator",
            verified_recovery=True).reason,"manual_timing_reconciliation_required")
        self.assertEqual(self.calls,1)
    def test_45_malformed_present_retry_after_manual(self):
        wall=[1000.];g=open_gate(self.path,self.g.identity,wall=lambda:wall[0],fallback=2)
        o=op("malformed");r=g.request(o,self.send(429,{"retry-after":"bad-timing"}))
        self.assertIsNone(r.retry_after_seconds);wall[0]+=10000
        h=open_gate(self.path,self.g.identity,wall=lambda:wall[0],fallback=2)
        self.assertEqual(h.recover_hold(o,proof_digest=PROOF,operator_authorized=True,operator_ref="fixture-operator",
            verified_recovery=True).reason,"manual_timing_reconciliation_required")
        self.assertEqual(h.request(op("new"),self.send()).reason,"held_quota_manual")
    def test_46_malformed_retry_after_403_without_remaining_manual(self):
        r=self.g.request(op("malformed"),self.send(403,{"retry-after":""}))
        self.assertEqual(r.reason,"secondary_rate_limit");self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"held_quota_manual")
    def test_47_malformed_reset_on_success_preserves_quota_manual(self):
        r=self.g.request(op("r"),self.send(200,{"x-ratelimit-remaining":"0","x-ratelimit-reset":"oops"}))
        self.assertTrue(r.ok);self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"held_quota_manual")
    def test_48_replaced_different_scope_old_and_fresh_deny(self):
        backup=self.path.with_suffix(".old");os.rename(self.path,backup)
        other=PersistentGate(self.path,bootstrap=True,scope_ref="other-fixture")
        self.assertNotEqual(other.identity,self.g.identity)
        self.assertEqual(self.g.request(op("old","POST"),self.send()).reason,"journal_unavailable")
        with self.assertRaises(sqlite3.DatabaseError):self.reopen()
        self.assertEqual(self.calls,0)
    def test_49_replaced_same_scope_old_and_fresh_deny(self):
        backup=self.path.with_suffix(".old");os.rename(self.path,backup)
        other=open_gate(self.path)
        self.assertNotEqual(other.identity,self.g.identity)
        self.assertEqual(self.g.request(op("old","POST"),self.send()).reason,"journal_unavailable")
        with self.assertRaises(sqlite3.DatabaseError):self.reopen()
        self.assertEqual(self.calls,0)
    def test_50_same_scope_same_generation_copy_different_inode_deny(self):
        backup=self.path.with_suffix(".old");os.rename(self.path,backup)
        shutil.copyfile(backup,self.path)
        self.assertEqual(self.g.request(op("old","POST"),self.send()).reason,"journal_unavailable")
        with self.assertRaises(sqlite3.DatabaseError):self.reopen()
        self.assertEqual(self.calls,0)
    def test_51_missing_journal_no_fresh_bootstrap(self):
        os.rename(self.path,self.path.with_suffix(".old"))
        with self.assertRaisesRegex(ValueError,"requires original pinned"):PersistentGate(self.path)
        with self.assertRaises(sqlite3.DatabaseError):self.reopen()
        self.assertFalse(self.path.exists())
        self.assertEqual(self.g.request(op("old"),self.send()).reason,"journal_unavailable")
        self.assertFalse(self.path.exists())
    def test_52_existing_journal_cannot_bootstrap(self):
        with self.assertRaises(FileExistsError):PersistentGate(self.path,bootstrap=True)
        self.assertTrue(self.g.request(op("r"),self.send()).ok)
    def test_53_logical_generation_changed_same_inode(self):
        with sqlite3.connect(self.path) as db:db.execute("UPDATE identity SET generation=?",("f"*32,))
        self.assertEqual(self.g.request(op("old","POST"),self.send()).reason,"journal_unavailable")
        with self.assertRaises(sqlite3.DatabaseError):self.reopen()
        self.assertEqual(self.calls,0)
    def test_54_deleted_operation_while_active_no_clearing(self):
        o=op("deleted","POST")
        def send(t):
            self.calls+=1
            with sqlite3.connect(self.path) as db:db.execute("DELETE FROM operations WHERE operation_id=?",(o.operation_id,))
            return Response(201,payload={"id":42})
        r=self.g.request(o,adapter(send))
        self.assertEqual(r.reason,"journal_completion_unknown")
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT active FROM gate").fetchone()[0],o.operation_id)
        self.assertEqual(self.reopen().request(o,self.send()).reason,"admission_busy_or_recovery_required")
        self.assertEqual(self.reopen().request(op("new","POST"),self.send()).reason,"admission_busy_or_recovery_required")
        self.assertEqual(self.rec(self.reopen(),o).reason,"reconciliation_mismatch")
        self.assertEqual(self.calls,1)
    def test_55_altered_operation_row_while_active_no_clearing(self):
        o=op("altered","POST")
        def send(t):
            self.calls+=1
            with sqlite3.connect(self.path) as db:db.execute("UPDATE operations SET fingerprint=? WHERE operation_id=?",(G,o.operation_id))
            return Response(201,payload={"id":42})
        self.assertEqual(self.g.request(o,adapter(send)).reason,"journal_completion_unknown")
        self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"admission_busy_or_recovery_required")
        self.assertEqual(self.calls,1)
    def test_56_shape_only_receipt_no_trusted_verifier(self):
        g=PersistentGate(self.path,expected_identity=self.g.identity)
        o=op("nov","POST");r=g.request(o,self.send(201,payload={"id":42}))
        self.assertFalse(r.ok);self.assertEqual(r.reason,"mutation_success_identity_unverified")
        self.assertEqual(self.reopen().request(o,self.send()).reason,"operation_reconciliation_required")
    def test_57_trusted_verifier_rejects_shape_only_identity(self):
        g=PersistentGate(self.path,expected_identity=self.g.identity,receipt_verifier=lambda *a:False)
        o=op("rejected","POST");r=g.request(o,self.send(201,payload={"id":42}))
        self.assertFalse(r.ok);self.assertEqual(r.reason,"mutation_success_identity_unverified")
    def test_58_shape_only_proof_no_trusted_recovery_verifier(self):
        o=op("m","POST");self.g.request(o,self.send(500))
        g=PersistentGate(self.path,expected_identity=self.g.identity)
        self.assertEqual(self.rec(g,o).reason,"unverified_reconciliation_evidence")
        self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"held_mutation_reconciliation")
    def test_59_wrong_evidence_digest_not_verified(self):
        o=op("m","POST");self.g.request(o,self.send(500))
        self.assertEqual(self.rec(self.reopen(),o,proof_digest=G).reason,"unverified_reconciliation_evidence")
        self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"held_mutation_reconciliation")
    def test_60_shape_only_quota_recovery_no_verifier(self):
        o=op("r");self.g.request(o,self.send(403))
        g=PersistentGate(self.path,expected_identity=self.g.identity)
        self.assertEqual(g.recover_hold(o,proof_digest=PROOF,operator_authorized=True,operator_ref="fixture-operator",
            verified_recovery=True).reason,"unverified_recovery_evidence")
        self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"held_permission")
    def test_61_verified_resource_bound_to_specific_operation(self):
        def verify(operation,status,resource,response):
            return operation.operation_id=="exact" and operation.fingerprint==F and resource=={"number":42} and status==201
        g=PersistentGate(self.path,expected_identity=self.g.identity,receipt_verifier=verify)
        r=g.request(op("exact","POST"),self.send(201,payload={"number":42}))
        self.assertTrue(r.ok);self.assertEqual(g.lookup(op("exact","POST")).recorded_receipt,r.recorded_receipt)
    def test_62_wrong_resource_under_exact_operation_ambiguous(self):
        def verify(operation,status,resource,response):
            return operation.operation_id=="exact" and operation.fingerprint==F and resource=={"number":42} and status==201
        g=PersistentGate(self.path,expected_identity=self.g.identity,receipt_verifier=verify)
        r=g.request(op("exact","POST"),self.send(201,payload={"number":43}))
        self.assertFalse(r.ok);self.assertEqual(r.reason,"mutation_success_identity_unverified")

    def test_63_admission_deleted_before_transport_never_sends(self):
        o=op("before","POST");original=self.g._admit
        def admit(operation):
            result=original(operation)
            with sqlite3.connect(self.path) as db:
                db.execute("DELETE FROM operations WHERE operation_id=?",(operation.operation_id,))
            return result
        self.g._admit=admit
        r=self.g.request(o,self.send(201,payload={"id":42}))
        self.assertEqual(r.reason,"journal_completion_unknown");self.assertEqual(self.calls,0)
        self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"admission_busy_or_recovery_required")
    def test_64_admission_altered_before_transport_never_sends(self):
        o=op("before","POST");original=self.g._admit
        def admit(operation):
            result=original(operation)
            with sqlite3.connect(self.path) as db:
                db.execute("UPDATE operations SET status=200 WHERE operation_id=?",(operation.operation_id,))
            return result
        self.g._admit=admit
        r=self.g.request(o,self.send(201,payload={"id":42}))
        self.assertEqual(r.reason,"journal_completion_unknown");self.assertEqual(self.calls,0)
    def test_65_missing_pinned_state_cannot_bootstrap_with_identity(self):
        os.rename(self.path,self.path.with_suffix(".old"))
        with self.assertRaisesRegex(ValueError,"cannot replace pinned"):
            PersistentGate(self.path,bootstrap=True,expected_identity=self.g.identity)
        self.assertFalse(self.path.exists())
    def test_66_403_invalid_reset_without_remaining_manual(self):
        r=self.g.request(op("r"),self.send(403,{"x-ratelimit-reset":"invalid"}))
        self.assertEqual(r.reason,"permission_or_quota_timing_unknown")
        self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"held_quota_manual")
    def test_67_receipt_verifier_timeout_latches(self):
        waiter=threading.Event()
        def verifier(*args):waiter.wait(3);return True
        g=PersistentGate(self.path,expected_identity=self.g.identity,deadline=.12,receipt_verifier=verifier)
        start=time.monotonic()
        try:
            r=g.request(op("m","POST"),self.send(201,payload={"id":42}))
            self.assertLess(time.monotonic()-start,.6);self.assertFalse(r.ok)
            self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"held_mutation_reconciliation")
        finally:waiter.set()

    def test_68_paused_after_verify_expired_never_enters_adapter(self):
        paused=threading.Event();release=threading.Event();resumed=threading.Event();entered=threading.Event()
        original=self.g._verify_admission
        def verify(operation):
            valid=original(operation);paused.set();release.wait(3);resumed.set();return valid
        self.g._verify_admission=verify
        def send(permit):
            entered.set();return permit.run(lambda t:Response(201,payload={"id":42}))
        try:
            r=self.g.request(op("late","POST"),send)
            self.assertTrue(paused.is_set());self.assertFalse(r.ok)
            self.assertEqual(r.reason,"transport_outcome_unknown")
            self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"held_mutation_reconciliation")
        finally:release.set()
        self.assertTrue(resumed.wait(1));self.assertFalse(entered.wait(.3))
    def test_69_paused_inside_adapter_before_permit_no_io_start(self):
        entered=threading.Event();release=threading.Event();done=threading.Event();io=threading.Event()
        def send(permit):
            entered.set();release.wait(3)
            try:
                return permit.run(lambda t:(io.set() or Response(201,payload={"id":42})))
            finally:done.set()
        try:
            r=self.g.request(op("late","POST"),send)
            self.assertTrue(entered.is_set());self.assertEqual(r.reason,"transport_outcome_unknown")
            self.assertFalse(io.is_set())
        finally:release.set()
        self.assertTrue(done.wait(1));self.assertFalse(io.is_set())
        self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"held_mutation_reconciliation")
    def test_70_already_started_may_finish_late_remains_ambiguous(self):
        started=threading.Event();release=threading.Event();finished=threading.Event()
        def send(t):
            started.set();release.wait(3);finished.set();return Response(201,payload={"id":42})
        try:
            r=self.g.request(op("maybe","POST"),adapter(send))
            self.assertTrue(started.is_set());self.assertFalse(finished.is_set())
            self.assertEqual(r.reason,"transport_outcome_unknown")
        finally:release.set()
        self.assertTrue(finished.wait(1))
        self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"held_mutation_reconciliation")
    def test_71_adapter_ignoring_permit_cannot_supply_success(self):
        r=self.g.request(op("bad","POST"),lambda permit:Response(201,payload={"id":42}))
        self.assertFalse(r.ok);self.assertEqual(r.reason,"transport_outcome_unknown")
        self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"held_mutation_reconciliation")
    def test_72_permit_one_shot(self):
        calls=[]
        def send(permit):
            first=permit.run(lambda t:(calls.append(t) or Response(201,payload={"id":42})))
            with self.assertRaises(TransportStartDenied):
                permit.run(lambda t:self.fail("second start"))
            return first
        out=self.g.request(op("m","POST"),send)
        self.assertTrue(out.ok);self.assertEqual(len(calls),1);self.assertGreater(calls[0],0)
    def test_73_corrupt_permission_receipt_blocks_recovery(self):
        o=op("r");self.g.request(o,self.send(403))
        with sqlite3.connect(self.path) as db:db.execute("UPDATE operations SET receipt_digest=? WHERE operation_id=?",("f"*64,o.operation_id))
        r=self.reopen().recover_hold(o,proof_digest=PROOF,operator_authorized=True,operator_ref="fixture-operator",verified_recovery=True)
        self.assertEqual(r.reason,"receipt_integrity_unknown")
        self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"held_permission")
        with sqlite3.connect(self.path) as db:self.assertEqual(db.execute("SELECT count(*) FROM recovery").fetchone()[0],0)
    def test_74_corrupt_ambiguity_receipt_blocks_reconciliation(self):
        o=op("m","POST");self.g.request(o,self.send(500))
        with sqlite3.connect(self.path) as db:db.execute("UPDATE operations SET resource=? WHERE operation_id=?",('{"id":99}',o.operation_id))
        r=self.rec(self.reopen(),o)
        self.assertEqual(r.reason,"receipt_integrity_unknown")
        self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"held_mutation_reconciliation")
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT state,resource FROM operations WHERE operation_id=?",(o.operation_id,)).fetchone(),("ambiguous",'{"id":99}'))
            self.assertEqual(db.execute("SELECT count(*) FROM recovery").fetchone()[0],0)
    def test_75_conditional_reconciliation_update_refusal_preserves_hold(self):
        o=op("m","POST");self.g.request(o,self.send(500))
        with sqlite3.connect(self.path) as db:
            old=db.execute("SELECT receipt_digest FROM operations").fetchone()[0]
            db.execute("CREATE TRIGGER refuse_reconcile BEFORE UPDATE ON operations WHEN OLD.state='ambiguous' AND NEW.state='reconciled_committed' BEGIN SELECT RAISE(IGNORE); END")
        self.assertEqual(self.rec(self.reopen(),o).reason,"reconciliation_integrity_unknown")
        self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"held_mutation_reconciliation")
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT state,receipt_digest FROM operations").fetchone(),("ambiguous",old))
            self.assertEqual(db.execute("SELECT count(*) FROM recovery").fetchone()[0],0)
    def test_76_conditional_fence_clear_refusal_rolls_back_reconciliation(self):
        o=op("m","POST");self.g.request(o,self.send(500))
        with sqlite3.connect(self.path) as db:
            old=db.execute("SELECT receipt_digest FROM operations").fetchone()[0]
            db.execute("CREATE TRIGGER refuse_fence BEFORE UPDATE ON gate WHEN OLD.hold='mutation_reconciliation' AND NEW.hold IS NULL BEGIN SELECT RAISE(IGNORE); END")
        self.assertEqual(self.rec(self.reopen(),o).reason,"reconciliation_integrity_unknown")
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute("SELECT state,receipt_digest FROM operations").fetchone(),("ambiguous",old))
            self.assertEqual(db.execute("SELECT count(*) FROM recovery").fetchone()[0],0)
    def test_77_corrupt_crash_admission_cannot_be_reconciled(self):
        ctx=mp.get_context("fork");p=ctx.Process(target=_crash_child,args=(self.path,self.g.identity));p.start();p.join(5)
        self.assertEqual(p.exitcode,17)
        with sqlite3.connect(self.path) as db:db.execute("UPDATE operations SET status=200 WHERE operation_id='crash'")
        self.assertEqual(self.rec(self.reopen(),op("crash","POST")).reason,"admission_integrity_unknown")
        self.assertEqual(self.reopen().request(op("new"),self.send()).reason,"admission_busy_or_recovery_required")

    def test_78_rate_signal_persisted_before_slow_receipt_verifier(self):
        wall=[1000.];entered=threading.Event();release=threading.Event();observed=[]
        def verifier(operation,status,resource,response):
            with sqlite3.connect(self.path) as db:
                observed.append(db.execute("SELECT post_reconcile_hold,post_reconcile_until FROM gate WHERE singleton=1").fetchone())
            entered.set();release.wait(3);return True
        g=PersistentGate(self.path,expected_identity=self.g.identity,wall=lambda:wall[0],deadline=.15,
            fallback=2,receipt_verifier=verifier,recovery_verifier=fixture_recovery)
        o=op("quota-before-verifier","POST")
        try:
            r=g.request(o,self.send(201,{"x-ratelimit-remaining":"0","x-ratelimit-reset":"1100"},payload={"id":42}))
            self.assertTrue(entered.is_set());self.assertEqual(observed,[("quota",1100.0)])
            self.assertEqual(r.reason,"transport_outcome_unknown");self.assertFalse(r.ok)
        finally:release.set()
        h=open_gate(self.path,self.g.identity,wall=lambda:wall[0],fallback=2)
        self.assertEqual(self.rec(h,o).reason,"reconciled_committed")
        self.assertEqual(h.request(op("new"),self.send()).reason,"held_quota")
        self.assertEqual(h.recover_hold(o,proof_digest=PROOF,operator_authorized=True,operator_ref="fixture-operator",verified_recovery=True).reason,"cooldown_not_elapsed")
        wall[0]=1101.
        self.assertEqual(h.request(op("new"),self.send()).reason,"held_quota")
        self.assertEqual(h.recover_hold(o,proof_digest=PROOF,operator_authorized=True,operator_ref="fixture-operator",verified_recovery=True).status,200)
        self.assertTrue(h.request(op("new"),self.send()).ok)
        self.assertEqual(self.calls,2)
    def test_79_unclassified_arrived_response_timeout_manual_hold(self):
        wall=[1000.];entered=threading.Event();release=threading.Event()
        class DelayedStatus:
            @property
            def status_code(self):
                entered.set();release.wait(3);return 201
            headers={"x-ratelimit-remaining":"0","x-ratelimit-reset":"1100"}
            def json(self):return {"id":42}
        g=PersistentGate(self.path,expected_identity=self.g.identity,wall=lambda:wall[0],deadline=.15,
            fallback=2,receipt_verifier=fixture_receipt,recovery_verifier=fixture_recovery)
        o=op("response-pending","POST")
        try:
            r=g.request(o,adapter(lambda t:DelayedStatus()))
            self.assertTrue(entered.is_set());self.assertEqual(r.reason,"transport_outcome_unknown")
        finally:release.set()
        h=open_gate(self.path,self.g.identity,wall=lambda:wall[0],fallback=2)
        self.assertEqual(self.rec(h,o).reason,"reconciled_committed")
        self.assertEqual(h.request(op("new"),self.send()).reason,"held_quota_manual")
        self.assertEqual(h.recover_hold(o,proof_digest=PROOF,operator_authorized=True,operator_ref="fixture-operator",verified_recovery=True).reason,"manual_timing_reconciliation_required")
    def test_80_late_started_transport_observation_attaches_to_ambiguity(self):
        wall=[1000.];started=threading.Event();release=threading.Event();recorded=threading.Event()
        g=PersistentGate(self.path,expected_identity=self.g.identity,wall=lambda:wall[0],deadline=.15,
            fallback=2,receipt_verifier=fixture_receipt,recovery_verifier=fixture_recovery)
        original=g._record_observed_hold
        def record(*args):
            value=original(*args);recorded.set();return value
        g._record_observed_hold=record
        def send(t):
            started.set();release.wait(3)
            return Response(201,{"x-ratelimit-remaining":"0","x-ratelimit-reset":"1100"},payload={"id":42})
        o=op("late-response","POST")
        try:
            r=g.request(o,adapter(send))
            self.assertTrue(started.is_set());self.assertEqual(r.reason,"transport_outcome_unknown")
        finally:release.set()
        self.assertTrue(recorded.wait(1))
        h=open_gate(self.path,self.g.identity,wall=lambda:wall[0],fallback=2)
        self.assertEqual(self.rec(h,o).reason,"reconciled_committed")
        self.assertEqual(h.request(op("new"),self.send()).reason,"held_quota")
        self.assertEqual(h.recover_hold(o,proof_digest=PROOF,operator_authorized=True,operator_ref="fixture-operator",verified_recovery=True).reason,"cooldown_not_elapsed")
    def test_81_crash_after_observation_before_receipt_preserves_quota(self):
        ctx=mp.get_context("fork")
        def crash():
            g=PersistentGate(self.path,expected_identity=self.g.identity,wall=lambda:1000.,deadline=1,
                fallback=2,receipt_verifier=lambda *a:os._exit(18),recovery_verifier=fixture_recovery)
            g.request(op("quota-crash","POST"),adapter(lambda t:Response(201,{"x-ratelimit-remaining":"0","x-ratelimit-reset":"1100"},payload={"id":42})))
        p=ctx.Process(target=crash);p.start();p.join(5);self.assertEqual(p.exitcode,18)
        h=open_gate(self.path,self.g.identity,wall=lambda:1000.,fallback=2)
        self.assertEqual(self.rec(h,op("quota-crash","POST")).reason,"reconciled_committed")
        self.assertEqual(h.request(op("new"),self.send()).reason,"held_quota")

if __name__=="__main__":unittest.main(verbosity=2)
