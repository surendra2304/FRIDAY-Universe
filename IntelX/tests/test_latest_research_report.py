"""Exercise the real read-only latest-report HTTP route using in-memory SQLite."""
from datetime import datetime,timedelta,timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from fastapi import FastAPI
from fastapi.testclient import TestClient
from types import SimpleNamespace as NS
from intelx.db.models import Base, ApiKey, ResearchRun, Source, Document, Chunk, Claim, Evidence, Finding
from intelx.core.enums import ApiKeyRole, RunStatus, RunOutcome, SourceKind, TrustTier, ClaimType, ClaimOrigin, EvidenceSupportType
from intelx.api import latest_research as m
from intelx.core import auth
from intelx.db import session as sessionmod


def test_latest_report_evidence_scope_and_outage(monkeypatch, caplog):
    caplog.set_level('INFO', logger=m.logger.name)
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    Base.metadata.create_all(engine)
    now=datetime.now(timezone.utc)
    chron_before=now-timedelta(hours=72)
    def seed_run(db,id,owner,hours,status=RunStatus.COMPLETED):
     db.add(ResearchRun(id=id,objective="Synthetic "+id,created_by=owner,status=status,outcome=RunOutcome.ANSWERED,created_at=chron_before,started_at=chron_before,completed_at=now-timedelta(hours=hours) if status==RunStatus.COMPLETED else None))
    def seed_claim(db,run,id,*,bad_quote=False,bad_evidence=False,private=False,origin=ClaimOrigin.EXTRACTED,location=None,source_title="Synthetic source",source_text=None,claim_text=None,chunk_end=None,retrieved_at=None,document_at=None,claim_at=None,evidence_at=None):
     text=source_text or "The synthetic benchmark achieved 42 points."
     source="src-"+id;doc="doc-"+id;chunk="chunk-"+id
     db.add(Source(id=source,kind=SourceKind.WEB,location=location or ("http://127.0.0.1/private" if private else "https://example.org/"+id),fingerprint=id,trust_tier=TrustTier.STANDARD,title=source_title,retrieved_at=retrieved_at or chron_before))
     db.add(Document(id=doc,source_id=source,text=text,created_at=document_at or chron_before))
     end=len(text) if chunk_end is None else chunk_end
     db.add(Chunk(id=chunk,document_id=doc,idx=0,start_char=0,end_char=end,text=text[:end]))
     quote=("forged" if bad_quote else text)
     db.add(Claim(id=id,run_id=run,source_id=source,document_id=doc,chunk_id=chunk,text=claim_text or text,quote=quote,span_start=0,span_end=len(text),claim_type=ClaimType.FACT,origin=origin,created_by_agent="fixture",created_at=claim_at or chron_before))
     db.add(Evidence(id="ev-"+id,claim_id=id,source_id=source,document_id=doc,chunk_id=chunk,span_start=0,span_end=len(text),quote=("forged" if bad_evidence else quote),support_type=EvidenceSupportType.SUPPORTS,created_by_run_id=run,created_by_agent="fixture",created_at=evidence_at or chron_before))
    def report(db,run,ids):
     db.add(Finding(id="report-"+run,run_id=run,conclusion="Synthetic summary",confidence=0.9,claim_ids_json=ids,created_at=chron_before))
    read_queries=[]
    class AsyncAdapter:
     async def __aenter__(self):self.db=Session(engine);return self
     async def __aexit__(self,*a):self.db.close()
     async def execute(self,stmt):
      assert stmt.is_select, "write attempted"
      read_queries.append(str(stmt))
      return self.db.execute(stmt)
    monkeypatch.setattr(sessionmod, 'get_sessionmaker', lambda: AsyncAdapter)
    monkeypatch.setattr(auth, 'get_sessionmaker', lambda: AsyncAdapter)
    # Real authentication dependency, only synthetic keys in local SQLite.
    raw="fixture-friday-key"
    with Session(engine) as db:
     db.add(ApiKey(id="fixture-key",name=m.FRIDAY_CREATOR,role=ApiKeyRole.MEMBER,
                   tenant_id="default",key_hash=auth.hash_api_key(raw),is_active=True,revoked=False))
     db.add(ApiKey(id="other-key",name="other",role=ApiKeyRole.ADMIN,
                   tenant_id="other-tenant",key_hash=auth.hash_api_key("fixture-other-key"),is_active=True,revoked=False))
     db.commit()
    # Mount the same root router used by the deployed API, rather than
    # testing only the leaf router in isolation. Keep actual authentication
    # and the complete synthetic evidence/foreign/revoked assertions below.
    from intelx.api.router import root_api_router
    app=FastAPI();app.include_router(root_api_router)
    client=TestClient(app,headers={"X-API-Key":raw},raise_server_exceptions=False)
    def read():
     r=client.get("/v1/research/latest");return r,r.json()
    r,d=read();assert r.status_code==200 and d["status"]=="no_evidence" and not d["findings"]
    with Session(engine) as db:
     for id,owner,hours,status in [("old","archive",30,RunStatus.COMPLETED),("prior",m.FRIDAY_CREATOR,48,RunStatus.COMPLETED),("new",m.FRIDAY_CREATOR,1,RunStatus.COMPLETED),("other","other",.5,RunStatus.COMPLETED),("pending",m.FRIDAY_CREATOR,0,RunStatus.QUEUED)]:
      seed_run(db,id,owner,hours,status)
     seed_claim(db,"old","oldclaim")
     report(db,"old",["oldclaim"])
     seed_claim(db,"prior","priorclaim")
     report(db,"prior",["priorclaim"])
     seed_claim(db,"other","otherclaim")
     report(db,"other",["otherclaim"])
     # Deduplicated source/document may predate this run; the supporting
     # record is made after the early report but before a second valid report.
     seed_claim(db,"new","good",source_title="   ",retrieved_at=chron_before-timedelta(days=2),
                document_at=chron_before-timedelta(days=1),evidence_at=chron_before+timedelta(minutes=3))
     db.add(Finding(id="valid-good-report",run_id="new",conclusion="Synthetic valid later report",confidence=.9,
                    claim_ids_json=["good"],created_at=chron_before+timedelta(minutes=4)))
     seed_claim(db,"new","badquote",bad_quote=True)
     seed_claim(db,"new","badref",private=True)
     seed_claim(db,"new","credentialref",location="https://example.org/report?X-Amz-Signature=synthetic-private-value")
     seed_claim(db,"new","angle-path",location="https://example.org/<synthetic>")
     seed_claim(db,"new","angle-query",location="https://example.org/report?q=synthetic>")
     seed_claim(db,"new","badev",bad_evidence=True)
     seed_claim(db,"new","inference",origin=ClaimOrigin.INFERRED)
     seed_claim(db,"new","crosschunk",chunk_end=12)
     seed_claim(db,"new","numeric-sign",source_text="The synthetic benchmark changed -42 percent.",claim_text="The synthetic benchmark changed +42 percent.")
     seed_claim(db,"new","numeric-scale",source_text="The synthetic benchmark reached 42 million points.",claim_text="The synthetic benchmark reached 42 billion points.")
     seed_claim(db,"new","oddhost",location="http://0x7f.0.0.1/private")
     seed_claim(db,"new","future-source",retrieved_at=now+timedelta(hours=2))
     seed_claim(db,"new","late-source",retrieved_at=now-timedelta(minutes=5))
     seed_claim(db,"new","late-doc",document_at=now-timedelta(minutes=5))
     seed_claim(db,"new","late-claim",claim_at=now-timedelta(minutes=5))
     seed_claim(db,"new","late-evidence",evidence_at=now-timedelta(minutes=5))
     seed_claim(db,"new","source-after-document",retrieved_at=chron_before+timedelta(minutes=1))
     seed_claim(db,"new","document-after-claim",document_at=chron_before+timedelta(minutes=1))
     seed_claim(db,"new","evidence-before-claim",claim_at=chron_before+timedelta(minutes=1))
     seed_claim(db,"new","claim-before-run",retrieved_at=chron_before-timedelta(days=2),
                document_at=chron_before-timedelta(days=1),claim_at=chron_before-timedelta(minutes=1))
     seed_claim(db,"new","report-before-evidence",evidence_at=chron_before+timedelta(minutes=1))
     seed_claim(db,"new","late-finding")
     db.add(Finding(id="late-finding-row",run_id="new",conclusion="Synthetic later finding",confidence=.9,
                    claim_ids_json=["late-finding"],created_at=now-timedelta(minutes=5)))
     report(db,"new",["good","badquote","badref","credentialref","angle-path","angle-query","badev","inference","otherclaim","crosschunk","numeric-sign","numeric-scale","oddhost","future-source","late-source","late-doc","late-claim","late-evidence","source-after-document",
                       "document-after-claim","evidence-before-claim","claim-before-run","report-before-evidence"])
     db.commit()
    r,d=read();assert r.status_code==200 and d["status"]=="ok" and d["run_id"]=="new",d
    assert {x["claim_id"] for x in d["findings"]}=={"good","inference"},d
    assert "synthetic-private-value" not in r.text and "synthetic-private-value" not in caplog.text
    assert {x["status"] for x in d["findings"]}=={"source_excerpt","stored_inference"}
    assert "some_stored_claims_have_no_verified_source_references" in d["reasons"]
    assert "some_stored_evidence_has_invalid_or_postcompletion_timestamp" in d["reasons"]
    assert "some_stored_evidence_has_inconsistent_causal_order" in d["reasons"]
    good_result = next(x for x in d["findings"] if x["claim_id"] == "good")
    assert good_result["report_ids"] == ["valid-good-report"]
    assert good_result["citations"][0]["title"] == "Source"
    assert next(x for x in d["sources"] if x["id"] == "src-good")["title"] == "Source"
    assert not any(label in r.text for label in ("angle-path", "angle-query", "<synthetic>", "synthetic>"))
    assert not any(label in r.text for label in ("future-source","late-source","late-doc","late-claim","late-evidence","late-finding",
          "source-after-document","document-after-claim","evidence-before-claim","claim-before-run","report-before-evidence"))
    assert len(d["sources"])==2 and all(x["url"].startswith("https://example.org") for x in d["sources"])
    # A terminal run may have intact supporting spans without being an
    # answered report. Never label these outcomes usable or borrow prior.
    for outcome in (
        RunOutcome.INSUFFICIENT_EVIDENCE, RunOutcome.NO_EVIDENCE_FOUND,
        RunOutcome.CONTRADICTION_DETECTED, RunOutcome.CANCELLED,
        RunOutcome.FAILED, None,
    ):
     with Session(engine) as db:
      db.get(ResearchRun,"new").outcome=outcome
      db.commit()
     read_queries.clear()
     r,d=read()
     assert r.status_code==200 and d["status"]=="no_evidence",d
     assert d["run_id"]=="new" and d["fresh_research"] is False
     assert d["outcome"]==(outcome.value if outcome is not None else "")
     assert d["reasons"]==["latest_completed_run_did_not_answer"]
     assert d["findings"]==d["sources"]==[]
     assert len(read_queries)==3,read_queries  # authentication, creator, latest run only
     assert "priorclaim" not in r.text
    with Session(engine) as db:
     db.get(ResearchRun,"new").outcome=RunOutcome.ANSWERED
     original=db.get(Finding,"report-new").claim_ids_json
     db.get(Finding,"valid-good-report").claim_ids_json=[]
     db.get(Finding,"report-new").claim_ids_json=["future-source","late-doc","late-evidence"]
     db.commit()
    r,d=read();assert r.status_code==200 and d["status"]=="no_evidence" and d["run_id"]=="new"
    assert d["reasons"]==["latest_report_has_no_precompletion_evidence"] and not d["findings"]
    with Session(engine) as db:
     db.get(Finding,"report-new").claim_ids_json=["source-after-document","document-after-claim",
        "evidence-before-claim","claim-before-run","report-before-evidence"]
     # Exclude the pre-existing post-completion report to isolate causal failure.
     db.get(Finding,"late-finding-row").created_at=chron_before
     db.get(Finding,"late-finding-row").claim_ids_json=[]
     db.commit()
    r,d=read();assert r.status_code==200 and d["status"]=="no_evidence" and d["run_id"]=="new"
    assert d["reasons"]==["latest_report_has_no_causally_consistent_evidence"] and not d["findings"]
    with Session(engine) as db:
     db.get(Finding,"valid-good-report").claim_ids_json=["good"]
     db.get(Finding,"late-finding-row").created_at=now-timedelta(minutes=5)
     db.get(Finding,"late-finding-row").claim_ids_json=["late-finding"]
     db.get(Finding,"report-new").claim_ids_json=original
     db.commit()
    r,d=read();assert d["status"]=="ok" and d["run_id"]=="new" and len(d["findings"])==2
    # Isolate malformed persisted reference metadata from temporal/causal
    # omissions. A verified sibling must remain useful, but not look complete.
    # Duplicate links to the same finding are not independent report IDs.
    ref_cases = (
        (["good"], [], ["valid-good-report"], [], "ok"),
        (["good"], {"malformed": "good"}, ["valid-good-report"],
         ["some_stored_claims_have_no_verified_source_references"], "ok"),
        (["good", None, "", 42, "x" * 37], [], ["valid-good-report"],
         ["some_stored_claims_have_no_verified_source_references"], "ok"),
        (["good", "good"], [], ["valid-good-report"], [], "ok"),
        (["good", "good"], ["good"], ["report-new", "valid-good-report"], [], "ok"),
        ([], [None, "", 42], [], ["latest_report_has_no_verified_source_references"], "no_evidence"),
        ([], [], [], ["latest_report_has_no_stored_claims"], "no_evidence"),
    )
    with Session(engine) as db:
     ref_snapshot = {
      ident: (db.get(Finding, ident).claim_ids_json, db.get(Finding, ident).created_at)
      for ident in ("valid-good-report", "report-new", "late-finding-row")
     }
    for valid_ids, sibling_ids, report_ids, reasons, expected_status in ref_cases:
     with Session(engine) as db:
      good = db.get(Finding, "valid-good-report")
      good.claim_ids_json = valid_ids
      sibling = db.get(Finding, "report-new")
      sibling.claim_ids_json = sibling_ids
      sibling.created_at = chron_before + timedelta(minutes=4)
      late = db.get(Finding, "late-finding-row")
      late.claim_ids_json = []
      late.created_at = chron_before
      db.commit()
     read_queries.clear()
     r,d=read()
     assert r.status_code==200 and d["status"]==expected_status and d["run_id"]=="new",d
     assert d["reasons"] == reasons and d["fresh_research"] is False and d["truncated"] is False
     if expected_status == "ok":
      assert len(d["findings"])==len(d["sources"])==1
      assert d["findings"][0]["claim_id"]=="good"
      actual=d["findings"][0]["report_ids"]
      assert sorted(actual)==report_ids and len(actual)==len(set(actual))
     else:
      assert d["findings"]==d["sources"]==[]
     assert len(read_queries)==(5 if expected_status=="ok" else 4),read_queries
    with Session(engine) as db:
     for ident,(ids,stamp) in ref_snapshot.items():
      report_row=db.get(Finding,ident)
      report_row.claim_ids_json=ids
      report_row.created_at=stamp
     db.commit()
    for field in ("created_at","started_at"):
     with Session(engine) as db:
      run=db.get(ResearchRun,"new"); prior=getattr(run,field)
      setattr(run,field,now); db.commit()
     r,d=read();assert r.status_code==200 and d["status"]=="no_evidence"
     assert d["reasons"]==["invalid_completion_timestamp"] and d["findings"]==[]
     with Session(engine) as db:
      setattr(db.get(ResearchRun,"new"),field,prior); db.commit()
    r=client.get("/v1/research/latest?limit=1");assert r.status_code==200 and len(r.json()["findings"])==1 and r.json()["truncated"]
    r=client.get("/v1/research/latest?limit=21");assert r.status_code==422
    # Generic ADMIN cannot fetch a different creator's report.
    foreign=client.get("/v1/research/latest",headers={"X-API-Key":"fixture-other-key"})
    assert foreign.status_code==403 and "otherclaim" not in foreign.text
    missing=client.get("/v1/research/latest",headers={"X-API-Key":"fixture-invalid-key"})
    assert missing.status_code==401
    for field,bad in [("role",ApiKeyRole.ADMIN),("tenant_id","foreign"),("is_active",False)]:
     with Session(engine) as db:
      key=db.get(ApiKey,"fixture-key"); before=getattr(key,field); setattr(key,field,bad);db.commit()
     r,d=read();assert r.status_code==403 and d["detail"]=="Research identity unavailable"
     with Session(engine) as db:
      key=db.get(ApiKey,"fixture-key");setattr(key,field,before);db.commit()
    # Even a revoked duplicate creator name makes the historical owner ambiguous.
    with Session(engine) as db:
     db.add(ApiKey(id="duplicate-key",name=m.FRIDAY_CREATOR,role=ApiKeyRole.MEMBER,
                   tenant_id="other-tenant",key_hash=auth.hash_api_key("fixture-duplicate-key"),is_active=False,revoked=True))
     db.commit()
    r,d=read();assert r.status_code==403 and d["detail"]=="Research identity unavailable"
    with Session(engine) as db:
     db.delete(db.get(ApiKey,"duplicate-key"))
     db.get(ResearchRun,"new").completed_at=now-timedelta(hours=30);db.commit()
    r,d=read();assert r.status_code==200 and d["status"]=="stale" and d["run_id"]=="new",d
    with Session(engine) as db:
     db.get(ResearchRun,"new").completed_at=now-timedelta(hours=1);db.commit()
    with Session(engine) as db:
     seed_run(db,"empty",m.FRIDAY_CREATOR,.1)
     report(db,"empty",["no-claim"]);db.commit()
    r,d=read();assert d["status"]=="no_evidence" and d["run_id"]=="empty" and not d["findings"],d
    # Auth remains functional; canonical read failure is isolated and sanitized.
    async def broken(*a): raise RuntimeError("private details")
    monkeypatch.setattr(m, "_read_report_in_own_session", broken)
    r,d=read();assert r.status_code==503 and d["detail"]["status"]=="unavailable" and "private details" not in r.text
    receipts = [x.getMessage() for x in caplog.records if "intelx_owner_read_receipt" in x.getMessage()]
    for category in ("principal_name_mismatch", "principal_role_not_member", "principal_tenant_mismatch", "principal_inactive_or_revoked", "creator_mapping_unconfirmed"):
     assert any("status=403 reason="+category in line for line in receipts), category
    assert any("status=200 outcome=ok findings=2 sources=2" in line for line in receipts)
    assert all(nope not in "\n".join(receipts) for nope in ("fixture-friday-key", "fixture-key", "other-tenant", "Synthetic", "otherclaim"))
    engine.dispose()
    

async def _exercise_pending_read(monkeypatch, *, cancel_caller):
    import asyncio
    import httpx
    from fastapi import Request

    started = asyncio.Event()
    release = asyncio.Event()
    finished = asyncio.Event()
    calls = []
    cancelled = []
    monkeypatch.setattr(m, "READ_DEADLINE_SECONDS", 0.03)
    monkeypatch.setattr(m, "_pending_report_read", None)

    async def read_own_session(principal, limit):
        calls.append(principal.key_id)
        if len(calls)==1:
            started.set()
            try:
                await release.wait()
            except asyncio.CancelledError:
                cancelled.append(principal.key_id)
                raise
            finally:
                finished.set()
        return {"status": "ok", "owner_fixture": principal.key_id}

    monkeypatch.setattr(m, "_read_report_in_own_session", read_own_session)
    app = FastAPI()
    app.include_router(m.router)

    def identity(request: Request):
        return NS(role="member",name=(m.FRIDAY_CREATOR if request.headers["X-Owner"]=="first-owner" else "foreign"),id="fixture-key",tenant_id="default",is_active=True,revoked=False)
    app.dependency_overrides[auth.get_friday_api_key] = identity

    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        first = asyncio.create_task(client.get("/v1/research/latest", headers={"X-Owner": "first-owner"}))
        await asyncio.wait_for(started.wait(), timeout=1)
        if cancel_caller:
            first.cancel()
            try:
                await first
            except asyncio.CancelledError:
                pass
        else:
            failed = await first
            assert failed.status_code == 503
            assert failed.json()["detail"]["reason"] == "canonical_store_read_deadline"
        assert not cancelled
        assert m._pending_report_read is not None and not m._pending_report_read.done()

        # A different authorized identity never joins or sees the earlier
        # owner's result, and cannot cause additional Oracle checkouts.
        busy = await client.get("/v1/research/latest", headers={"X-Owner": "second-owner"})
        assert busy.status_code == 403
        assert busy.json()["detail"] == "Research identity unavailable"
        assert "fixture-key" not in busy.text and calls == ["fixture-key"]
        same = await client.get("/v1/research/latest", headers={"X-Owner": "first-owner"})
        assert same.status_code == 503 and same.json()["detail"]["reason"] == "canonical_store_read_in_progress"

        release.set()
        await asyncio.wait_for(finished.wait(), timeout=1)
        await asyncio.sleep(0)
        await asyncio.sleep(0)
        recovered = await client.get("/v1/research/latest", headers={"X-Owner": "first-owner"})
        assert recovered.status_code == 200
        assert recovered.json() == {"status": "ok", "owner_fixture": "fixture-key"}
        assert not cancelled and calls == ["fixture-key", "fixture-key"]


def test_deadline_does_not_cancel_checkout_or_share_owner_result(monkeypatch):
    import asyncio
    asyncio.run(_exercise_pending_read(monkeypatch, cancel_caller=False))


def test_caller_disconnect_does_not_cancel_checkout_or_share_owner_result(monkeypatch):
    import asyncio
    asyncio.run(_exercise_pending_read(monkeypatch, cancel_caller=True))


def test_public_reference_rejects_credential_parameters():
    for url in (
        "https://example.org/report?access_token=synthetic",
        "https://example.org/report?%61pi_key=synthetic",
        "https://example.org/report?X-Amz-Signature=synthetic",
        "https://example.org/report#id_token=synthetic",
        "https://example.org/report?X-Goog-Credential=synthetic",
        "http://127.0.0.1/report",
        "https://example.org/<synthetic>",
        "https://example.org/report?q=synthetic>",
    ):
        assert not m._public_reference(url), url
    for url in ("https://example.org/report", "https://example.org/search?q=weather#section",
                "https://example.org/article?id=123", "https://example.org/%3Csynthetic%3E"):
        assert m._public_reference(url), url


def test_root_router_mounts_authenticated_get_only(monkeypatch):
    # Exercise the actual root registration, not a standalone reader router.
    # No credential or live database is needed for a missing-key rejection.
    from intelx.api.router import root_api_router

    def unexpected_database():
        raise AssertionError("unauthenticated request reached database")

    monkeypatch.setattr(auth, "get_sessionmaker", unexpected_database)
    monkeypatch.setattr(sessionmod, "get_sessionmaker", unexpected_database)
    app = FastAPI()
    app.include_router(root_api_router)
    client = TestClient(app, raise_server_exceptions=False)
    assert client.get("/v1/research/latest").status_code == 401
    assert client.post("/v1/research/latest").status_code == 405


def test_root_latest_report_bounded_replacement_never_shares_stale_principal(monkeypatch):
    import asyncio
    import httpx
    from fastapi import Request, HTTPException
    from weakref import WeakSet
    from intelx.api.router import root_api_router

    monkeypatch.setattr(m,"_pending_report_read",None)
    monkeypatch.setattr(m,"_pending_report_started",0.0)
    monkeypatch.setattr(m,"_detached_report_read",None)
    monkeypatch.setattr(m,"_abandoned_report_reads",WeakSet())
    monkeypatch.setattr(m,"READ_DEADLINE_SECONDS",.03)
    monkeypatch.setattr(m,"READ_MAX_AGE_SECONDS",15.0)
    ticks={"value":100.0}
    monkeypatch.setattr(m,"time",NS(monotonic=lambda:ticks["value"]))
    app=FastAPI()
    app.include_router(root_api_router)
    def principal(request:Request):
        key=request.headers["X-Fixture-Owner"]
        return NS(role="member",name="foreign" if key=="foreign" else m.FRIDAY_CREATOR,
                  id=key,tenant_id="default",is_active=True,revoked=False)
    app.dependency_overrides[auth.get_friday_api_key]=principal

    async def scenario():
        releases=[asyncio.Event(),asyncio.Event()]
        called=[]
        cancelled=[]
        async def read_in_session(owner,limit):
            index=len(called)
            called.append((owner.key_id,limit))
            try:
                if index<2:await releases[index].wait()
                return {"status":"no_evidence","fresh_research":False,
                        "fixture_receipt":owner.key_id,"findings":[],"sources":[]}
            except asyncio.CancelledError:
                cancelled.append(index)
                raise
        monkeypatch.setattr(m,"_read_report_in_own_session",read_in_session)
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),base_url="http://test") as c:
            async def fetch(owner,limit=10):
                return await c.get("/v1/research/latest",params={"limit":limit},
                    headers={"X-Fixture-Owner":owner})
            assert (await fetch("old-owner",1)).status_code==503
            assert called==[("old-owner",1)]
            ticks["value"]=114.0
            assert (await fetch("new-owner",2)).status_code==503
            assert called==[("old-owner",1)]
            ticks["value"]=115.0
            assert (await fetch("foreign")).status_code==403
            assert called==[("old-owner",1)]
            second=asyncio.create_task(fetch("new-owner",2))
            for _ in range(100):
                if len(called)==2:break
                await asyncio.sleep(.001)
            assert called==[("old-owner",1),("new-owner",2)] and m._detached_report_read is not None
            ticks["value"]=131.0
            busy=await asyncio.gather(*(fetch("third-owner",3) for _ in range(5)))
            assert all(r.status_code==503 for r in busy) and len(called)==2
            assert (await second).status_code==503
            releases[1].set()
            for _ in range(100):
                if m._pending_report_read is None:break
                await asyncio.sleep(.001)
            recovered=await fetch("third-owner",3)
            assert recovered.status_code==200 and recovered.json()["fixture_receipt"]=="third-owner"
            assert "old-owner" not in recovered.text and "new-owner" not in recovered.text
            assert called[-1]==("third-owner",3) and not cancelled
            releases[0].set()
            for _ in range(100):
                if m._detached_report_read is None:break
                await asyncio.sleep(.001)
            assert m._detached_report_read is None and not cancelled

            async def stale(*args):
                ticks["value"]+=15.0
                return {"status":"ok","private_late":"fixture-late-result"}
            monkeypatch.setattr(m,"_read_report_in_own_session",stale)
            r=await fetch("third-owner")
            assert r.status_code==503 and "fixture-late-result" not in r.text
            assert r.json()["detail"]["reason"]=="canonical_store_stale_read"
            async def internal(*args):
                raise HTTPException(503,"fixture-private-store")
            monkeypatch.setattr(m,"_read_report_in_own_session",internal)
            r=await fetch("third-owner")
            assert r.status_code==503 and "fixture-private-store" not in r.text
            assert r.json()["detail"]["reason"]=="canonical_store_unavailable"
    asyncio.run(scenario())
