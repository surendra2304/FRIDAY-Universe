"""Review-only persistent GitHub request fence. Standard library, no network or credentials.

One local SQLite journal per bridge/fleet egress identity. Every worker must use
the same journal and all outbound GitHub traffic must be fenced independently.
The injected adapter is trusted; production auth/recovery/transport not wired.
"""
from __future__ import annotations
from dataclasses import dataclass, fields
from contextlib import contextmanager
from datetime import timezone
from email.utils import parsedate_to_datetime
import hashlib
import json
import math
import os
from pathlib import Path
import stat
import queue
import re
import sqlite3
import threading
import time
import uuid

_HASH = re.compile(r"[0-9a-f]{64}\Z")
_ID = re.compile(r"[A-Za-z0-9_-]{1,64}\Z")
_SHA = re.compile(r"[0-9a-f]{40}\Z")
_READ = {"GET", "HEAD"}
_WRITE = {"POST", "PUT", "PATCH", "DELETE"}
_TERMINAL = {"complete", "reconciled_committed", "reconciled_absent"}
_SAFE_RESOURCE = ("id", "number", "sha")

@dataclass(frozen=True)
class Operation:
    method: str
    operation_id: str
    fingerprint: str
    @property
    def mutation(self):
        return self.method in _WRITE
    def valid(self):
        return (isinstance(self.method,str) and self.method in _READ | _WRITE
                and isinstance(self.operation_id, str) and _ID.fullmatch(self.operation_id)
                and isinstance(self.fingerprint, str) and _HASH.fullmatch(self.fingerprint))

@dataclass
class Outcome:
    status: int
    source: str
    reason: str
    operation_id: str | None = None
    fingerprint: str | None = None
    retry_after_seconds: int | None = None
    resource: dict | None = None
    receipt_digest: str | None = None
    response: object | None = None
    recorded_receipt: dict | None = None
    @property
    def ok(self):
        return (self.source == "github" and 200 <= self.status < 300
                and self.reason not in ("mutation_outcome_unknown","mutation_success_identity_unverified",
                                        "mutation_acceptance_unverified"))
    def metadata(self):
        return {f.name: getattr(self, f.name) for f in fields(self) if f.name != "response"}

def canonical_digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()

def read_operation(fingerprint):
    return Operation("GET", uuid.uuid4().hex, fingerprint)

def _bounded_int(value, maximum):
    s = str(value).strip()
    if len(s) > 14 or not s.isascii() or not s.isdigit():
        return None
    value = int(s)
    return value if value <= maximum else None

def _delay(value, wall):
    if value is None:
        return None
    s = str(value).strip()
    if s.isascii() and s.isdigit():
        n = _bounded_int(s, 10**12)
        return float(n) if n is not None else math.inf
    try:
        if len(s) > 128: return None
        dt = parsedate_to_datetime(s)
        if dt.tzinfo is None: dt = dt.replace(tzinfo=timezone.utc)
        return max(0.0, dt.timestamp() - wall)
    except (ValueError, TypeError, OverflowError, OSError):
        return None

def _safe_resource(payload):
    if not isinstance(payload, dict):
        return {}
    result = {}
    for key in _SAFE_RESOURCE:
        val = payload.get(key)
        if key == "sha" and isinstance(val, str) and _SHA.fullmatch(val):
            result[key] = val
        elif key != "sha" and type(val) is int and 0 < val < 2**63:
            result[key] = val
    for key in ("content","commit"):
        nested=payload.get(key)
        if isinstance(nested,dict):
            val=nested.get("sha")
            if isinstance(val,str) and _SHA.fullmatch(val):result[key+"_sha"]=val
    # Trusted reconciliation may pass normalized, already screened identifiers.
    for key in ("content_sha","commit_sha"):
        val=payload.get(key)
        if isinstance(val,str) and _SHA.fullmatch(val):result[key]=val
    return result

def _result(status, headers, wall, fallback, max_cooldown, message=""):
    hdr = {str(k).lower():v for k,v in headers.items()}
    remaining = _bounded_int(hdr.get("x-ratelimit-remaining"), 10**9)
    reset = _bounded_int(hdr.get("x-ratelimit-reset"), 10**12)
    after = _delay(hdr.get("retry-after"), wall)
    primary = status in (403, 429) and remaining == 0
    secondary = status in (403, 429) and (status == 429 or "retry-after" in hdr
        or "secondary rate limit" in message or "api rate limit exceeded" in message
        or "abuse detection mechanism" in message)
    exhausted = remaining == 0 and status not in (401,403,429)
    if status==403 and "x-ratelimit-reset" in hdr and reset is None and not (primary or secondary):
        return "permission_or_quota_timing_unknown", "quota_manual", None
    if primary or secondary or exhausted:
        reason = "primary_rate_limit" if primary else "secondary_rate_limit" if secondary else "quota_exhausted"
        # A present invalid timing instruction cannot be shortened to fallback.
        if (("retry-after" in hdr and after is None)
                or ("x-ratelimit-reset" in hdr and reset is None)):
            return reason, "quota_manual", None
        ds = []
        if after is not None: ds.append(after)
        if reset is not None: ds.append(max(0.0, reset-wall))
        delay = max(ds) if ds else fallback
        if delay <= 0: delay = fallback
        delay = max(1.0, delay)
        # Preserve oversized upstream waits as a manual hold; never truncate.
        return reason, "quota_manual" if delay > max_cooldown else "quota", (
            None if not math.isfinite(delay) or delay > max_cooldown else wall + delay)
    if status in (401,403): return "permission_denied", "permission", None
    return "upstream", None, None

def _merge_signal(old_hold, old_until, new_hold, new_until):
    if not old_hold:return new_hold,new_until
    if not new_hold:return old_hold,old_until
    if "quota_manual" in (old_hold,new_hold):return "quota_manual",None
    if "quota" in (old_hold,new_hold):
        observed=[x for x in (old_until,new_until) if x is not None]
        return "quota",max(observed) if observed else None
    return old_hold,old_until

@dataclass(frozen=True)
class JournalIdentity:
    scope_ref: str
    generation: str
    device: int
    inode: int

class TransportStartDenied(RuntimeError):
    """Local transport-start deadline/cancellation or repeat denied."""

class TransportPermit:
    """One-shot trusted adapter handoff. Adapter must call run() immediately
    before the actual I/O entry, passing the remaining bounded deadline.
    After consumption any outcome is potentially started: Python cannot
    atomically control OS scheduling or remote network effects.
    """
    def __init__(self, seconds, observer=None):
        self._observer=observer
        self._until=time.monotonic()+seconds
        self._lock=threading.Lock()
        self._cancelled=False
        self._started=False
    def remaining(self):
        return max(0.0,self._until-time.monotonic())
    def entry_allowed(self):
        with self._lock:
            return not self._cancelled and not self._started and self.remaining()>0
    def run(self,transport):
        with self._lock:
            remaining=self.remaining()
            if self._cancelled or self._started or remaining<=0:
                raise TransportStartDenied("transport start denied")
            self._started=True
        # The trusted adapter performs bounded I/O only inside this callable.
        # A suspension after the permit is consumed is potentially started.
        return transport(remaining)
    def observe_http_headers(self,status,headers):
        # Called only by the trusted adapter as the response headers arrive,
        # before any bounded body streaming or receipt decoding.
        if not self.started() or self._observer is None:
            raise TransportStartDenied("response observation denied")
        if self._observer(status,headers) is not True:
            raise TransportStartDenied("response observation journal unavailable")
    def started(self):
        with self._lock:return self._started
    def cancel(self):
        with self._lock:self._cancelled=True

class PersistentGate:
    """Persistent pre-dispatch reservation, exact externally pinned generation.

    Bootstrap is explicit, exclusive and fixture-only. All reopeners must be
    given the original identity kept outside this journal by a coordinator.
    Local file checks are defensive, not a security boundary against privileged
    concurrent path replacement; production must protect the directory.
    """
    def __init__(self, path, *, scope_ref="fixture-scope", wait=.15, deadline=1.0, fallback=60,
                 max_cooldown=86400, wall=time.time, bootstrap=False, expected_identity=None,
                 receipt_verifier=None, recovery_verifier=None):
        if not isinstance(scope_ref,str) or not _ID.fullmatch(scope_ref):
            raise ValueError("invalid opaque credential scope")
        if not 0 < wait <= .5 or not 0 < deadline <= 60:
            raise ValueError("invalid bounded windows")
        if not 1 <= fallback <= max_cooldown <= 604800:
            raise ValueError("invalid cooldown")
        if type(bootstrap) is not bool:
            raise ValueError("invalid bootstrap")
        self.path=os.path.abspath(os.fspath(path));self.wait=wait;self.deadline=deadline
        self.fallback=fallback;self.max_cooldown=max_cooldown;self.wall=wall
        self.receipt_verifier=receipt_verifier;self.recovery_verifier=recovery_verifier
        if bootstrap:
            if expected_identity is not None:
                raise ValueError("bootstrap cannot replace pinned journal")
            # Exclusive creation: existing, dangling symlink or partial previous
            # initialization never becomes an implicit new journal.
            fd=os.open(self.path,os.O_CREAT|os.O_EXCL|os.O_WRONLY|getattr(os,"O_NOFOLLOW",0),0o600)
            try:
                st=os.fstat(fd)
                self.identity=JournalIdentity(scope_ref,uuid.uuid4().hex,st.st_dev,st.st_ino)
            finally:os.close(fd)
            with self._db(initializing=True) as db:
                db.execute("BEGIN IMMEDIATE")
                db.execute("CREATE TABLE identity (singleton INTEGER PRIMARY KEY CHECK(singleton=1), scope_ref TEXT NOT NULL, generation TEXT NOT NULL)")
                db.execute("INSERT INTO identity VALUES(1,?,?)",(scope_ref,self.identity.generation))
                db.execute("CREATE TABLE gate (singleton INTEGER PRIMARY KEY CHECK(singleton=1), active TEXT, hold TEXT, hold_until REAL, held_op TEXT, held_status INTEGER, post_reconcile_hold TEXT, post_reconcile_until REAL)")
                db.execute("INSERT INTO gate(singleton) VALUES(1)")
                db.execute("CREATE TABLE operations (operation_id TEXT PRIMARY KEY, fingerprint TEXT NOT NULL, method TEXT NOT NULL, state TEXT NOT NULL, started REAL NOT NULL, finished REAL, status INTEGER, reason TEXT, resource TEXT, receipt_digest TEXT, proof_digest TEXT)")
                db.execute("CREATE TABLE recovery (seq INTEGER PRIMARY KEY AUTOINCREMENT, operation_id TEXT, kind TEXT NOT NULL, proof_digest TEXT NOT NULL, operator_ref TEXT NOT NULL, at REAL NOT NULL)")
                db.execute("CREATE TABLE verified_objects (repo TEXT NOT NULL, kind TEXT NOT NULL, sha TEXT NOT NULL, operation_id TEXT NOT NULL, fingerprint TEXT NOT NULL, receipt_digest TEXT NOT NULL, proof_mac TEXT NOT NULL, PRIMARY KEY(repo,kind,sha))")
                self._assert_identity(db);db.commit()
        else:
            if not isinstance(expected_identity,JournalIdentity):
                raise ValueError("reopen requires original pinned journal identity")
            if (expected_identity.scope_ref!=scope_ref or not isinstance(expected_identity.generation,str)
                or not re.fullmatch(r"[0-9a-f]{32}",expected_identity.generation)):
                raise ValueError("credential scope does not match pinned journal")
            self.identity=expected_identity
            # mode=rw, never silently creates a file on restart.
            with self._db():pass
    def _assert_file(self):
        try:st=os.stat(self.path,follow_symlinks=False)
        except OSError as exc:raise sqlite3.DatabaseError("journal identity unavailable") from exc
        if (not stat.S_ISREG(st.st_mode) or st.st_nlink!=1 or
            (st.st_dev,st.st_ino)!=(self.identity.device,self.identity.inode)):
            raise sqlite3.DatabaseError("journal generation file identity changed")
    def _assert_identity(self,db):
        self._assert_file()
        row=db.execute("SELECT scope_ref,generation FROM identity WHERE singleton=1").fetchone()
        if row is None or (row["scope_ref"],row["generation"])!=(self.identity.scope_ref,self.identity.generation):
            raise sqlite3.DatabaseError("journal scope or generation changed")
    @contextmanager
    def _db(self,initializing=False):
        self._assert_file()
        db=sqlite3.connect(Path(self.path).as_uri()+"?mode=rw",uri=True,timeout=self.wait,isolation_level=None)
        try:
            db.row_factory=sqlite3.Row
            db.execute("PRAGMA synchronous=FULL")
            db.execute("PRAGMA busy_timeout="+str(max(1,int(self.wait*1000))))
            if not initializing:self._assert_identity(db)
            yield db
            self._assert_identity(db)
        finally:
            db.close()
    def _local(self,status,reason,op=None,**kwargs):
        return Outcome(status,"bridge",reason,
                       op.operation_id if op else None,op.fingerprint if op else None,**kwargs)
    def _recorded(self,row):
        try:
            record={"operation_id":row["operation_id"],"fingerprint":row["fingerprint"],
                    "method":row["method"],"state":row["state"],"status":row["status"],
                    "reason":row["reason"],"resource":json.loads(row["resource"] or "{}")}
            if row["proof_digest"] is not None:record["proof_digest"]=row["proof_digest"]
            if canonical_digest(record)!=row["receipt_digest"]:return None
            return record
        except (ValueError,TypeError,KeyError):return None
    def _prior(self,row,op):
        record=self._recorded(row)
        if record is None:return self._local(503,"receipt_integrity_unknown",op)
        return Outcome(row["status"] or 409,"journal","prior_"+row["state"],
            op.operation_id,op.fingerprint,resource=record["resource"],
            receipt_digest=row["receipt_digest"],recorded_receipt=record)
    def lookup(self,op):
        """Read exact durable receipt before a compound preflight; never sends."""
        if not isinstance(op,Operation) or not op.valid():
            return self._local(400,"invalid_operation")
        try:
            with self._db() as db:
                row=db.execute("SELECT * FROM operations WHERE operation_id=?",(op.operation_id,)).fetchone()
                if row is None:return None
                if (row["fingerprint"],row["method"])!=(op.fingerprint,op.method):
                    return self._local(409,"operation_identity_conflict",op)
                if row["state"] in _TERMINAL:
                    return self._prior(row,op)
                return self._local(409,"operation_reconciliation_required",op)
        except sqlite3.Error:
            return self._local(503,"journal_unavailable",op)
    def _admit(self,op):
        try:
            with self._db() as db:
                db.execute("BEGIN IMMEDIATE")
                self._assert_identity(db)
                row=db.execute("SELECT * FROM operations WHERE operation_id=?",(op.operation_id,)).fetchone()
                if row:
                    if (row["fingerprint"],row["method"]) != (op.fingerprint,op.method):
                        db.rollback();return self._local(409,"operation_identity_conflict",op)
                    if row["state"] in _TERMINAL:
                        result=self._prior(row,op)
                        db.rollback();return result
                    db.rollback();return self._local(409,"operation_reconciliation_required",op)
                gate=db.execute("SELECT * FROM gate WHERE singleton=1").fetchone()
                if gate is None:
                    db.rollback();return self._local(503,"journal_unavailable",op)
                if gate["hold"]:
                    left=gate["hold_until"]
                    delay=max(0,math.ceil(left-self.wall())) if left is not None else None
                    db.rollback();return self._local(429 if gate["hold"].startswith("quota") else 503,
                        "held_"+gate["hold"],op,retry_after_seconds=delay)
                if gate["active"]:
                    db.rollback();return self._local(503,"admission_busy_or_recovery_required",op)
                db.execute("INSERT INTO operations(operation_id,fingerprint,method,state,started) VALUES(?,?,?,?,?)",
                           (op.operation_id,op.fingerprint,op.method,"admitted",self.wall()))
                updated=db.execute("UPDATE gate SET active=? WHERE singleton=1 AND active IS NULL AND hold IS NULL",(op.operation_id,))
                if updated.rowcount!=1:
                    db.rollback();return self._local(503,"journal_unavailable",op)
                self._assert_identity(db);db.commit();return None
        except sqlite3.Error:
            return self._local(503,"journal_unavailable",op)
    def _record_observed_hold(self,op,hold,until,status):
        """Persist a real observed rate/permission signal before any slower
        receipt verifier; observation is independent of mutation outcome."""
        if not hold:return True
        try:
            with self._db() as db:
                db.execute("BEGIN IMMEDIATE");self._assert_identity(db)
                g=db.execute("SELECT * FROM gate WHERE singleton=1").fetchone()
                row=db.execute("SELECT * FROM operations WHERE operation_id=?",(op.operation_id,)).fetchone()
                if not g or not row or (row["fingerprint"],row["method"])!=(op.fingerprint,op.method):
                    db.rollback();return False
                active=(g["active"]==op.operation_id and row["state"]=="admitted")
                ambiguous=(g["active"] is None and g["held_op"]==op.operation_id
                    and g["hold"] in ("mutation_reconciliation","transport_recovery")
                    and row["state"]=="ambiguous" and self._recorded(row) is not None)
                if not (active or ambiguous):
                    db.rollback();return False
                signal,when=_merge_signal(g["post_reconcile_hold"],g["post_reconcile_until"],hold,until)
                changed=db.execute("UPDATE gate SET post_reconcile_hold=?,post_reconcile_until=?,held_status=? WHERE singleton=1 AND active IS ? AND held_op IS ? AND hold IS ?",
                    (signal,when,status,g["active"],g["held_op"],g["hold"]))
                if changed.rowcount!=1:
                    db.rollback();return False
                self._assert_identity(db);db.commit();return True
        except sqlite3.Error:return False
    def _finish(self,op,status,reason,resource,hold=None,until=None,ambiguous=False,secondary_hold=None,secondary_until=None):
        state="ambiguous" if ambiguous else "complete"
        receipt={"operation_id":op.operation_id,"fingerprint":op.fingerprint,"method":op.method,
                 "state":state,"status":status,"reason":reason,"resource":resource}
        digest=canonical_digest(receipt)
        try:
            with self._db() as db:
                db.execute("BEGIN IMMEDIATE")
                self._assert_identity(db)
                row=db.execute("SELECT * FROM gate WHERE singleton=1").fetchone()
                if row is None or row["active"]!=op.operation_id:
                    db.rollback();return None
                # The operation and fence transition are one compare-and-swap
                # transaction. A missing or altered admission cannot be cleared.
                changed=db.execute("UPDATE operations SET state=?,finished=?,status=?,reason=?,resource=?,receipt_digest=? WHERE operation_id=? AND fingerprint=? AND method=? AND state='admitted' AND receipt_digest IS NULL AND finished IS NULL AND status IS NULL AND reason IS NULL AND resource IS NULL AND proof_digest IS NULL",
                    (state,self.wall(),status,reason,json.dumps(resource,sort_keys=True),digest,op.operation_id,op.fingerprint,op.method))
                if changed.rowcount!=1:
                    db.rollback();return None
                # A signal already stored at HTTP observation must survive
                # any later verifier timeout, unknown receipt or crash recovery.
                observed,observed_until=_merge_signal(row["post_reconcile_hold"],row["post_reconcile_until"],secondary_hold,secondary_until)
                if ambiguous:
                    secondary_hold,secondary_until=observed,observed_until
                else:
                    hold,until=_merge_signal(hold,until,observed,observed_until)
                    secondary_hold,secondary_until=None,None
                gate_changed=db.execute("UPDATE gate SET active=NULL,hold=?,hold_until=?,held_op=?,held_status=?,post_reconcile_hold=?,post_reconcile_until=? WHERE singleton=1 AND active=?",
                    (hold,until,op.operation_id if hold else None,(row["held_status"] or status) if hold else None,secondary_hold,secondary_until,op.operation_id))
                if gate_changed.rowcount!=1:
                    db.rollback();return None
                self._assert_identity(db);db.commit();return digest
        except sqlite3.Error:
            # Reservation remains active if durable completion cannot be recorded.
            return None
    def _verify_admission(self,op):
        # Last local check before the sole transport start. Corruption or
        # removed reservation leaves the fence held, rather than sending.
        try:
            with self._db() as db:
                db.execute("BEGIN")
                self._assert_identity(db)
                row=db.execute("SELECT * FROM operations WHERE operation_id=?",(op.operation_id,)).fetchone()
                g=db.execute("SELECT active,hold FROM gate WHERE singleton=1").fetchone()
                valid=(row is not None and g is not None and
                    g["active"]==op.operation_id and g["hold"] is None and
                    (row["fingerprint"],row["method"],row["state"])==(op.fingerprint,op.method,"admitted") and
                    all(row[k] is None for k in ("finished","status","reason","resource","receipt_digest","proof_digest")))
                db.rollback()
                return valid
        except sqlite3.Error:return False
    def request(self,op,send):
        if not isinstance(op,Operation) or not op.valid():
            return self._local(400,"invalid_operation")
        refused=self._admit(op)
        if refused is not None: return refused
        # One absolute deadline includes pre-send verification and response
        # processing. Cancellation and one-shot start handoff share a lock.
        # A consumed permit remains potentially started; never assume cancellation
        # aborts an already-started remote effect.
        result=queue.Queue(maxsize=1)
        observation_lock=threading.Lock()
        observation={"seen":False,"classified":False,"hold":None,"until":None}
        def observe_headers(status,headers):
            with observation_lock:
                observation["seen"]=True
                observation["classified"]=False
            if type(status) is not int or not 100<=status<=599:return False
            _,hold,until=_result(status,headers,self.wall(),self.fallback,self.max_cooldown)
            with observation_lock:
                signal,when=_merge_signal(observation["hold"],observation["until"],hold,until)
                observation.update(classified=True,hold=signal,until=when)
            return not hold or self._record_observed_hold(op,hold,until,status)
        permit=TransportPermit(self.deadline,observe_headers)
        def worker():
            try:
                # Recheck pinned file immediately before transport admission.
                # Directory protection is still required to exclude privileged races.
                if not self._verify_admission(op) or not permit.entry_allowed():
                    result.put(None);return
                resp=send(permit)
                # Publish arrival before parsing response fields or performing
                # receipt-verification. A timeout during classification must
                # fail closed, not assume rate/permission state was absent.
                with observation_lock:observation["seen"]=True
                if not permit.started():
                    # A callback that skipped the required permit protocol
                    # cannot supply trusted successful transport evidence.
                    result.put(None);return
                status=int(resp.status_code)
                if not 100<=status<=599: raise ValueError("invalid HTTP status")
                message=""
                if status in (403,429):
                    try:
                        payload=json.loads(resp.text[:4096])
                        if isinstance(payload,dict) and isinstance(payload.get("message"),str):
                            message=payload["message"].lower()
                    except (ValueError,TypeError,AttributeError): pass
                reason,hold,until=_result(status,resp.headers,self.wall(),self.fallback,self.max_cooldown,message)
                with observation_lock:
                    signal,when=_merge_signal(observation["hold"],observation["until"],hold,until)
                    observation.update(classified=True,hold=signal,until=when)
                # Persist observed upstream hold before response JSON parsing
                # or any receipt verifier. Even late started I/O may publish
                # the observed hold for its still-ambiguous operation.
                if hold and not self._record_observed_hold(op,hold,until,status):
                    result.put(None);return
                if permit.remaining()<=0:
                    result.put(None);return
                resource={}
                if op.mutation and 200<=status<300:
                    try: resource=_safe_resource(resp.json())
                    except Exception: pass
                verified=False
                if op.mutation and 200<=status<300 and status!=202:
                    try:
                        verified=(callable(self.receipt_verifier)
                                  and self.receipt_verifier(op,status,resource,resp) is True)
                    except Exception:pass
                result.put((status,reason,hold,until,resource,resp if 200<=status<300 else None,verified))
            except Exception:
                result.put(None)
        try:
            threading.Thread(target=worker,daemon=True).start()
            value=result.get(timeout=permit.remaining())
            if permit.remaining()<=0:value=None
        except (queue.Empty,RuntimeError):
            value=None
        if value is None:
            # Cancel before recording ambiguity; a worker paused before either
            # admission check or adapter permit consumption must not start later.
            permit.cancel()
            hold="mutation_reconciliation" if op.mutation else "transport_recovery"
            with observation_lock:
                signal=observation["hold"];signal_until=observation["until"]
                if observation["seen"] and not observation["classified"]:
                    signal,signal_until="quota_manual",None
            digest=self._finish(op,503,"transport_outcome_unknown",{},hold,ambiguous=True,
                                secondary_hold=signal,secondary_until=signal_until)
            return self._local(503,"transport_outcome_unknown" if digest else "journal_completion_unknown",
                               op,receipt_digest=digest)
        status,reason,hold,until,resource,response,verified=value
        original_hold, original_until = hold, until
        ambiguous=op.mutation and (status>=500 or 300<=status<400)
        if ambiguous: hold="mutation_reconciliation";reason="mutation_outcome_unknown"
        if op.mutation and status==202:
            ambiguous=True;hold="mutation_reconciliation";reason="mutation_acceptance_unverified"
        elif op.mutation and 200<=status<300 and (not verified or (not resource and not (op.method=="DELETE" and status==204))):
            ambiguous=True;hold="mutation_reconciliation";reason="mutation_success_identity_unverified"
        if ambiguous:response=None
        secondary_hold=original_hold if ambiguous and original_hold else None
        secondary_until=original_until if secondary_hold else None
        digest=self._finish(op,status,reason,resource,hold,until,ambiguous,secondary_hold,secondary_until)
        if not digest: return self._local(503,"journal_completion_unknown",op)
        delay=max(0,math.ceil(until-self.wall())) if until is not None else None
        receipt={"operation_id":op.operation_id,"fingerprint":op.fingerprint,"method":op.method,
                 "state":"ambiguous" if ambiguous else "complete","status":status,
                 "reason":reason,"resource":resource}
        return Outcome(status,"github",reason,op.operation_id,op.fingerprint,delay,resource,digest,response,receipt)
    def reconcile(self,op,*,verdict,proof_digest,operator_authorized,operator_ref,transport_quiescent,
                  resource=None,observed_status=None):
        """Integration must authenticate the operator and independently attest exact
        durable upstream evidence and transport quiescence. No automatic reset,
        no exact-operation replay even if proven absent. Fixture only here."""
        if (not isinstance(op,Operation) or not op.valid() or
            operator_authorized is not True or transport_quiescent is not True
            or not isinstance(operator_ref,str) or not _ID.fullmatch(operator_ref)
            or not isinstance(proof_digest,str) or not _HASH.fullmatch(proof_digest)
            or verdict not in ("committed","absent","read_recovered")):
            return self._local(400,"invalid_reconciliation")
        if op.mutation and verdict=="read_recovered" or not op.mutation and verdict!="read_recovered":
            return self._local(400,"invalid_reconciliation",op)
        if verdict=="committed" and (type(observed_status) is not int or not 200<=observed_status<300):
            return self._local(400,"invalid_observed_status",op)
        rid=_safe_resource(resource)
        if verdict=="committed" and not rid: return self._local(400,"missing_durable_identity",op)
        proof={"kind":"operation_reconciliation","operation_id":op.operation_id,"method":op.method,
               "fingerprint":op.fingerprint,"verdict":verdict,"proof_digest":proof_digest,
               "operator_ref":operator_ref,"transport_quiescent":transport_quiescent,
               "resource":rid,"observed_status":observed_status}
        if not self._verify_recovery(proof):return self._local(400,"unverified_reconciliation_evidence",op)
        try:
            with self._db() as db:
                db.execute("BEGIN IMMEDIATE")
                self._assert_identity(db)
                row=db.execute("SELECT * FROM operations WHERE operation_id=?",(op.operation_id,)).fetchone()
                g=db.execute("SELECT * FROM gate WHERE singleton=1").fetchone()
                if not g or not row or (row["fingerprint"],row["method"])!=(op.fingerprint,op.method) or row["state"] not in ("admitted","ambiguous") or (
                    g["active"]!=op.operation_id and g["held_op"]!=op.operation_id):
                    db.rollback();return self._local(409,"reconciliation_mismatch",op)
                # Reconciliation must preserve existing journal evidence.
                # An admitted crash has no terminal receipt; an ambiguous row
                # must retain the exact original receipt digest and content.
                if row["state"]=="ambiguous":
                    if (g["active"] is not None or g["held_op"]!=op.operation_id
                        or g["hold"] not in ("mutation_reconciliation","transport_recovery")):
                        db.rollback();return self._local(409,"reconciliation_mismatch",op)
                    if self._recorded(row) is None:
                        db.rollback();return self._local(503,"receipt_integrity_unknown",op)
                elif (g["active"]!=op.operation_id or g["hold"] is not None or g["held_op"] is not None
                      or any(row[k] is not None for k in ("finished","status","reason","resource","receipt_digest","proof_digest"))):
                    db.rollback();return self._local(503,"admission_integrity_unknown",op)
                state="reconciled_committed" if verdict=="committed" else "reconciled_absent"
                status=observed_status if verdict=="committed" else 409
                receipt={"operation_id":op.operation_id,"fingerprint":op.fingerprint,"method":op.method,
                    "state":state,"status":status,"reason":verdict,"resource":rid,"proof_digest":proof_digest}
                digest=canonical_digest(receipt)
                changed=db.execute("UPDATE operations SET state=?,finished=?,status=?,reason=?,resource=?,receipt_digest=?,proof_digest=? WHERE operation_id=? AND fingerprint=? AND method=? AND state=? AND receipt_digest IS ?",
                   (state,self.wall(),status,verdict,json.dumps(rid,sort_keys=True),digest,proof_digest,
                    op.operation_id,op.fingerprint,op.method,row["state"],row["receipt_digest"]))
                if changed.rowcount!=1:
                    db.rollback();return self._local(503,"reconciliation_integrity_unknown",op)
                db.execute("INSERT INTO recovery(operation_id,kind,proof_digest,operator_ref,at) VALUES(?,?,?,?,?)",
                           (op.operation_id,verdict,proof_digest,operator_ref,self.wall()))
                # An observed quota hold is independent of operation ambiguity;
                # resolving the operation must not silently clear that latch.
                next_hold=g["post_reconcile_hold"]
                fence=db.execute("UPDATE gate SET active=NULL,hold=?,hold_until=?,held_op=?,held_status=?,post_reconcile_hold=NULL,post_reconcile_until=NULL WHERE singleton=1 AND active IS ? AND held_op IS ? AND hold IS ?",
                           (next_hold,g["post_reconcile_until"],op.operation_id if next_hold else None,g["held_status"] if next_hold else None,
                            g["active"],g["held_op"],g["hold"]))
                if fence.rowcount!=1:
                    db.rollback();return self._local(503,"reconciliation_integrity_unknown",op)
                self._assert_identity(db);db.commit()
                return Outcome(status,"journal",state,op.operation_id,op.fingerprint,resource=rid,receipt_digest=digest,recorded_receipt=receipt)
        except sqlite3.Error:
            return self._local(503,"journal_unavailable",op)
    def _verify_recovery(self,proof):
        if not callable(self.recovery_verifier):return False
        result=queue.Queue(maxsize=1)
        def verify():
            try:result.put(self.recovery_verifier(proof) is True)
            except Exception:result.put(False)
        try:
            threading.Thread(target=verify,daemon=True).start()
            return result.get(timeout=self.deadline)
        except (queue.Empty,RuntimeError):return False
    def recover_hold(self,op,*,proof_digest,operator_authorized,operator_ref,verified_recovery):
        """Explicit recovery for quota/permission only; waits never auto-clear."""
        if (not isinstance(op,Operation) or not op.valid()
            or operator_authorized is not True or verified_recovery is not True
            or not isinstance(operator_ref,str) or not _ID.fullmatch(operator_ref)
            or not isinstance(proof_digest,str) or not _HASH.fullmatch(proof_digest)):
            return self._local(400,"invalid_recovery")
        proof={"kind":"hold_recovery","operation_id":op.operation_id,"method":op.method,"fingerprint":op.fingerprint,
               "proof_digest":proof_digest,"operator_ref":operator_ref}
        if not self._verify_recovery(proof):return self._local(400,"unverified_recovery_evidence",op)
        try:
            with self._db() as db:
                db.execute("BEGIN IMMEDIATE")
                self._assert_identity(db)
                g=db.execute("SELECT * FROM gate WHERE singleton=1").fetchone()
                row=db.execute("SELECT * FROM operations WHERE operation_id=?",(op.operation_id,)).fetchone()
                if (not g or not row or (row["fingerprint"],row["method"])!=(op.fingerprint,op.method) or
                    g["active"] or g["held_op"]!=op.operation_id or g["hold"] not in ("quota","quota_manual","permission")):
                    db.rollback();return self._local(409,"recovery_mismatch",op)
                if row["state"] not in _TERMINAL or self._recorded(row) is None:
                    db.rollback();return self._local(503,"receipt_integrity_unknown",op)
                if g["hold"]=="quota_manual":
                    # Malformed/oversized timing cannot be cleared by ordinary
                    # recovery, even with an otherwise verified attestation.
                    db.rollback();return self._local(429,"manual_timing_reconciliation_required",op)
                if g["hold_until"] is not None and self.wall()<g["hold_until"]:
                    db.rollback();return self._local(429,"cooldown_not_elapsed",op)
                db.execute("INSERT INTO recovery(operation_id,kind,proof_digest,operator_ref,at) VALUES(?,?,?,?,?)",
                           (op.operation_id,g["hold"],proof_digest,operator_ref,self.wall()))
                fence=db.execute("UPDATE gate SET hold=NULL,hold_until=NULL,held_op=NULL,held_status=NULL WHERE singleton=1 AND active IS NULL AND held_op=? AND hold=?",
                    (op.operation_id,g["hold"]))
                if fence.rowcount!=1:
                    db.rollback();return self._local(503,"recovery_integrity_unknown",op)
                self._assert_identity(db);db.commit();return self._local(200,"recovery_recorded",op)
        except sqlite3.Error:
            return self._local(503,"journal_unavailable",op)

def gated_put(gate, get_op, get, put_op, put, *, expected_sha, allow_create, create_access_verified):
    """Trusted adapter binds target+content fingerprint and expected preimage.
    Derive exact compound operation identity; duplicate returns stored receipt
    before even the preflight GET. No second leg after a latch."""
    if (type(allow_create) is not bool or type(create_access_verified) is not bool or
        not isinstance(get_op,Operation) or get_op.method!="GET" or
        not isinstance(put_op,Operation) or put_op.method!="PUT" or not put_op.valid() or
        not (expected_sha is None or isinstance(expected_sha,str) and _SHA.fullmatch(expected_sha))):
        return Outcome(400,"bridge","invalid_preflight")
    exact=Operation("PUT",put_op.operation_id,
                    canonical_digest({"intent":put_op.fingerprint,"expected_sha":expected_sha}))
    prior=gate.lookup(exact)
    if prior is not None:return prior
    pre=gate.request(get_op,get)
    if pre.source=="github" and pre.status==200:
        try: sha=pre.response.json().get("sha")
        except Exception: sha=None
        if not isinstance(sha,str) or not _SHA.fullmatch(sha):
            return Outcome(409,"bridge","invalid_existing_sha")
        if expected_sha!=sha:return Outcome(409,"bridge","preimage_changed")
    elif pre.source=="github" and pre.status==404 and allow_create and create_access_verified and expected_sha is None:
        sha=None
    else:return pre
    return gate.request(exact,lambda permit:put(sha,permit))

def gated_log_reads(gate, requests):
    outcomes=[]
    for op,send in requests:
        if not isinstance(op,Operation) or op.method!="GET":
            return outcomes+[Outcome(400,"bridge","invalid_log_read")]
        out=gate.request(op,send);outcomes.append(out)
        if out.source!="github" or out.status in (401,403,429):break
    return outcomes
