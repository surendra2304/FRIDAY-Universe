"""Exercise the real read-only latest-report HTTP route using in-memory SQLite."""
from datetime import datetime,timedelta,timezone
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from fastapi import FastAPI
from fastapi.testclient import TestClient
from types import SimpleNamespace as NS
from intelx.db.models import Base, ResearchRun, Source, Document, Chunk, Claim, Evidence, Finding
from intelx.core.enums import RunStatus, RunOutcome, SourceKind, TrustTier, ClaimType, ClaimOrigin, EvidenceSupportType
from intelx.api import latest_research as m
from intelx.core import auth
from intelx.db import session as sessionmod


def test_latest_report_evidence_scope_and_outage(monkeypatch):
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    Base.metadata.create_all(engine)
    now=datetime.now(timezone.utc)
    def seed_run(db,id,owner,hours,status=RunStatus.COMPLETED):
     db.add(ResearchRun(id=id,objective="Synthetic "+id,created_by=owner,status=status,outcome=RunOutcome.ANSWERED,completed_at=now-timedelta(hours=hours) if status==RunStatus.COMPLETED else None))
    def seed_claim(db,run,id,*,bad_quote=False,bad_evidence=False,private=False,origin=ClaimOrigin.EXTRACTED):
     text="The synthetic benchmark achieved 42 points."
     source="src-"+id;doc="doc-"+id;chunk="chunk-"+id
     db.add(Source(id=source,kind=SourceKind.WEB,location=("http://127.0.0.1/private" if private else "https://example.org/"+id),fingerprint=id,trust_tier=TrustTier.STANDARD,title="Synthetic source"))
     db.add(Document(id=doc,source_id=source,text=text))
     db.add(Chunk(id=chunk,document_id=doc,idx=0,start_char=0,end_char=len(text),text=text))
     quote=("forged" if bad_quote else text)
     db.add(Claim(id=id,run_id=run,source_id=source,document_id=doc,chunk_id=chunk,text=text,quote=quote,span_start=0,span_end=len(text),claim_type=ClaimType.FACT,origin=origin,created_by_agent="fixture"))
     db.add(Evidence(id="ev-"+id,claim_id=id,source_id=source,document_id=doc,chunk_id=chunk,span_start=0,span_end=len(text),quote=("forged" if bad_evidence else quote),support_type=EvidenceSupportType.SUPPORTS,created_by_run_id=run,created_by_agent="fixture"))
    def report(db,run,ids):
     db.add(Finding(id="report-"+run,run_id=run,conclusion="Synthetic summary",confidence=0.9,claim_ids_json=ids))
    class AsyncAdapter:
     async def __aenter__(self):self.db=Session(engine);return self
     async def __aexit__(self,*a):self.db.close()
     async def execute(self,stmt):
      assert stmt.is_select, "write attempted"
      return self.db.execute(stmt)
    monkeypatch.setattr(sessionmod, 'get_sessionmaker', lambda: AsyncAdapter)
    key=NS(role="member",name="friday")
    app=FastAPI();app.include_router(m.router);app.dependency_overrides[auth.get_friday_api_key]=lambda:key
    client=TestClient(app,raise_server_exceptions=False)
    def read():
     r=client.get("/v1/research/latest");return r,r.json()
    r,d=read();assert r.status_code==200 and d["status"]=="no_evidence" and not d["findings"]
    with Session(engine) as db:
     for id,owner,hours,status in [("old","archive",30,RunStatus.COMPLETED),("new","friday",1,RunStatus.COMPLETED),("other","other",.5,RunStatus.COMPLETED),("pending","friday",0,RunStatus.QUEUED)]:
      seed_run(db,id,owner,hours,status)
     seed_claim(db,"old","oldclaim")
     report(db,"old",["oldclaim"])
     seed_claim(db,"other","otherclaim")
     report(db,"other",["otherclaim"])
     seed_claim(db,"new","good")
     seed_claim(db,"new","badquote",bad_quote=True)
     seed_claim(db,"new","badref",private=True)
     seed_claim(db,"new","badev",bad_evidence=True)
     seed_claim(db,"new","inference",origin=ClaimOrigin.INFERRED)
     report(db,"new",["good","badquote","badref","badev","inference","otherclaim"])
     db.commit()
    r,d=read();assert r.status_code==200 and d["status"]=="ok" and d["run_id"]=="new",d
    assert {x["claim_id"] for x in d["findings"]}=={"good","inference"},d
    assert {x["status"] for x in d["findings"]}=={"source_excerpt","stored_inference"}
    assert "some_stored_claims_have_no_verified_source_references" in d["reasons"]
    assert len(d["sources"])==2 and all(x["url"].startswith("https://example.org") for x in d["sources"])
    r=client.get("/v1/research/latest?limit=1");assert r.status_code==200 and len(r.json()["findings"])==1 and r.json()["truncated"]
    r=client.get("/v1/research/latest?limit=21");assert r.status_code==422
    key.role="admin";r,d=read();assert d["run_id"]=="other";key.role="member"
    key.name="absent";r,d=read();assert d["status"]=="no_evidence";key.name="friday"
    key.name="archive"
    r,d=read();assert d["status"]=="stale" and d["run_id"]=="old",d
    key.name="friday"
    with Session(engine) as db:
     seed_run(db,"empty","friday",.1)
     report(db,"empty",["no-claim"]);db.commit()
    r,d=read();assert d["status"]=="no_evidence" and d["run_id"]=="empty" and not d["findings"],d
    monkeypatch.setattr(sessionmod, 'get_sessionmaker', lambda: (_ for _ in ()).throw(RuntimeError("private details")))
    r,d=read();assert r.status_code==503 and d["detail"]["status"]=="unavailable" and "private details" not in r.text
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
        calls.append(principal.name)
        if principal.name == "first-owner":
            started.set()
            try:
                await release.wait()
            except asyncio.CancelledError:
                cancelled.append(principal.name)
                raise
            finally:
                finished.set()
        return {"status": "ok", "owner_fixture": principal.name}

    monkeypatch.setattr(m, "_read_report_in_own_session", read_own_session)
    app = FastAPI()
    app.include_router(m.router)

    def identity(request: Request):
        return NS(role="member", name=request.headers["X-Owner"])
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
        assert busy.status_code == 503
        assert busy.json()["detail"]["reason"] == "canonical_store_read_in_progress"
        assert "first-owner" not in busy.text and calls == ["first-owner"]

        release.set()
        await asyncio.wait_for(finished.wait(), timeout=1)
        await asyncio.sleep(0)
        await asyncio.sleep(0)
        recovered = await client.get("/v1/research/latest", headers={"X-Owner": "second-owner"})
        assert recovered.status_code == 200
        assert recovered.json() == {"status": "ok", "owner_fixture": "second-owner"}
        assert not cancelled and calls == ["first-owner", "second-owner"]


def test_deadline_does_not_cancel_checkout_or_share_owner_result(monkeypatch):
    import asyncio
    asyncio.run(_exercise_pending_read(monkeypatch, cancel_caller=False))


def test_caller_disconnect_does_not_cancel_checkout_or_share_owner_result(monkeypatch):
    import asyncio
    asyncio.run(_exercise_pending_read(monkeypatch, cancel_caller=True))
