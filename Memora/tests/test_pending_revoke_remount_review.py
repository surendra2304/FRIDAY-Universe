"""UTP-024 partial: actual mounted erase/read contract with a stale vector fixture.

Uses only synthetic test SQLite and local vector/cache adapters. Remount and
new session factory are NOT a full service/process restart.
"""
import importlib

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from apps.api.routers.v1_memories import router
from core.cache.memory_cache import memory_cache
from core.identity.service import IdentityService
from storage.relational.models import DeletionTombstone, MemoryRecord
from storage.relational import session as relational_session
from storage.vector.qdrant_adapter import vector_adapter
from storage.vector.oracle_vector_adapter import oracle_vector_adapter

lane=importlib.import_module("core.memory.owner_lexical_search")
OWNER={"X-Agent-Name":"friday","X-API-Key":"fixture-revoke-friday"}
GUEST={"X-Agent-Name":"intelx","X-API-Key":"fixture-revoke-intelx"}
BASE="/v1/memories"
TEXT="synthetic quasar violet cabinet"
CONTROL="emerald forest lantern"


def _mount(monkeypatch, engine):
    factory=sessionmaker(bind=engine)
    monkeypatch.setattr(lane,"SessionLocal",factory)
    monkeypatch.setattr(lane,"_pending",None)
    app=FastAPI()
    app.include_router(router)
    def session_dependency():
        with factory() as db:
            yield db
    app.dependency_overrides[relational_session.get_db]=session_dependency
    return app


def test_pending_vector_erase_never_reappears_after_remount(test_db,monkeypatch):
    monkeypatch.setenv("MEMORA_ALLOW_ANONYMOUS_DEV","0")
    monkeypatch.setenv("ENVIRONMENT","testing")
    monkeypatch.setenv("MEMORA_EMBEDDING_MODE","hashing")
    monkeypatch.setenv("FRIDAY_API_KEY",OWNER["X-API-Key"])
    monkeypatch.setenv("INTELX_API_KEY",GUEST["X-API-Key"])
    monkeypatch.setenv("MEMORA_MASTER_KEY","")
    monkeypatch.setenv("MEMORA_DELEGATIONS","")
    monkeypatch.setattr(relational_session,"_active_storage_backend","sqlite")
    monkeypatch.setattr(relational_session,"_active_storage_durable",False)
    monkeypatch.setattr(oracle_vector_adapter,"is_oracle_backend",lambda:False)
    monkeypatch.setattr(vector_adapter,"_initialized",False)
    monkeypatch.setattr(vector_adapter,"_mock_store",{})
    IdentityService.register_agent(test_db,"friday",role="supervisor")
    IdentityService.register_agent(test_db,"intelx")
    test_db.commit()
    engine=test_db.get_bind()

    def write(client,text,token):
        r=client.post(BASE,headers=OWNER,json={
            "content_text":text,"source":"synthetic-revoke-fixture",
            "memory_type":"episodic","scope":"PRIVATE",
            "target_namespace_path":"memora://friday/private",
            "idempotency_key":token,"allow_duplicates":True,
        })
        assert r.status_code==201,r.status_code
        return r.json()["id"]
    def lexical(client,headers=OWNER):
        r=client.get(BASE+"/owner-search",headers=headers,params={"q":TEXT})
        assert r.status_code==200
        return [x["id"] for x in r.json()]
    def direct(client,mid,headers=OWNER):
        return client.get(BASE+"/"+mid,headers=headers)
    def hybrid(client,headers=OWNER):
        r=client.get(BASE+"/search",headers=headers,params={"q":TEXT})
        assert r.status_code==200,r.status_code
        return [x["id"] for x in r.json()]

    with TestClient(_mount(monkeypatch,engine)) as c:
        target=write(c,TEXT,"fixture-revoke-target")
        control=write(c,CONTROL,"fixture-revoke-control")
        assert target in vector_adapter._mock_store
        assert direct(c,target).status_code==200
        assert lexical(c)==[target]
        assert target in hybrid(c)
        assert lexical(c,GUEST)==[]
        assert direct(c,target,GUEST).status_code in (403,404)
        assert c.post(BASE+"/"+target+"/forget",headers=GUEST).status_code in (403,404)
        # Warm the actual tenant-scoped cache with a synthetic value so its
        # erasure flag must correspond to real removal, not a cold miss.
        memory_cache.set("default",target,{"text":TEXT})
        assert memory_cache.get("default",target) is not None
        real_delete=vector_adapter.delete_embedding
        def lagging_vector_delete(mid,*a,**kw):
            if mid==target:
                return False   # stale fixture vector remains retrievable
            return real_delete(mid,*a,**kw)
        monkeypatch.setattr(vector_adapter,"delete_embedding",lagging_vector_delete)
        r=c.post(BASE+"/"+target+"/forget",headers=OWNER)
        assert r.status_code==200,r.status_code
        receipt=r.json()
        assert receipt["status"]=="forget_incomplete"
        assert receipt["deletion_converged"] is False
        assert receipt["erasure_verified"] is False
        assert receipt["tombstone_status"]=="PENDING_RETRY"
        assert receipt["verification"]["stores"]=={
            "relational":True,"vector":False,"graph":True,"cache":True}
        assert memory_cache.get("default",target) is None
        assert target in vector_adapter._mock_store
        assert lexical(c)==[]
        assert direct(c,target).status_code==404

    # Same disposable SQLite state, entirely new mounted app and session
    # factory; deliberately retain stale replica to exercise candidate filtering.
    real_search=vector_adapter.search_similarity
    hits=[]
    def observed_search(*a,**kw):
        result=real_search(*a,**kw)
        hits.extend(x.memory_id for x in result)
        return result
    monkeypatch.setattr(vector_adapter,"search_similarity",observed_search)
    with TestClient(_mount(monkeypatch,engine)) as c:
        assert lexical(c)==[]
        assert lexical(c,GUEST)==[]
        assert direct(c,target).status_code==404
        assert direct(c,target,GUEST).status_code==404
        assert target not in hybrid(c)
        assert target in hits, "stale vector path must actually have been exercised"
        assert target not in hybrid(c,GUEST)
        assert direct(c,control).status_code==200
        assert memory_cache.get("default",target) is None
    test_db.expire_all()
    assert test_db.query(MemoryRecord).filter(MemoryRecord.id==target).count()==0
    assert test_db.query(MemoryRecord).filter(MemoryRecord.id==control).count()==1
    tombstone=test_db.query(DeletionTombstone).filter(DeletionTombstone.memory_id==target).one()
    assert tombstone.relational_deleted is True and tombstone.vector_deleted is False
