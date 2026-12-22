"""UTP-176 scoped stale-vector recall, actual HTTP and disposable relational DB."""
import importlib
from datetime import datetime, timedelta, timezone

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from apps.api.routers.v1_memories import router
from core.identity.service import IdentityService
from core.memory.graph_service import GraphService
from storage.relational.models import MemoryRecord, MemoryType, LifecycleState
from storage.relational.session import get_db
from storage.vector.qdrant_adapter import VectorSearchResult

search_module=importlib.import_module("core.memory.search_service")
oracle_module=importlib.import_module("storage.vector.oracle_vector_adapter")
HEADERS={"X-Agent-Name":"friday","Authorization":"Bearer synthetic-fixture-friday"}
OTHER={"X-Agent-Name":"intelx","Authorization":"Bearer synthetic-fixture-intelx"}
BASE="/v1/memories"


def app_for(monkeypatch,test_db):
    monkeypatch.setenv("MEMORA_ALLOW_ANONYMOUS_DEV","0")
    monkeypatch.setenv("FRIDAY_API_KEY","synthetic-fixture-friday")
    monkeypatch.setenv("INTELX_API_KEY","synthetic-fixture-intelx")
    monkeypatch.setenv("MEMORA_MASTER_KEY","")
    app=FastAPI()
    app.include_router(router)
    # Each real route invocation reopens a new Session on the fixture DB.
    factory=sessionmaker(bind=test_db.get_bind())
    def reopened():
        with factory() as db:
            yield db
    app.dependency_overrides[get_db]=reopened
    monkeypatch.setattr(search_module.EmbeddingGenerator,"generate_embedding",lambda *_:[1.0,0.0])
    return app


def record(db,ns,owner,text,**kwargs):
    item=MemoryRecord(namespace_id=ns.id,owner_id=owner.id,owner_agent=owner.name,
                      agent_id=owner.name, memory_type=MemoryType.EPISODIC, content_text=text,
                      confidence=kwargs.pop("confidence",.9),importance=.8,
                      lifecycle_state=kwargs.pop("lifecycle_state",LifecycleState.ACTIVE),**kwargs)
    db.add(item);db.commit()
    return item.id


def hit(memory_id,score):
    return VectorSearchResult(memory_id=memory_id,score=score,payload={})


class Replica:
    def __init__(self,hits):
        self.hits=hits
        self.unavailable=False
        self.calls=0
    def is_oracle_backend(self):
        return True
    def search_similarity(self,**kwargs):
        self.calls+=1
        if self.unavailable:
            raise RuntimeError("synthetic vector replica unavailable")
        return self.hits[:kwargs["limit"]]


def search(c,q,headers=HEADERS):
    response=c.get(BASE+"/search",params={"q":q,"limit":10},headers=headers)
    assert response.status_code==200,response.text
    return {row["id"]:row for row in response.json()}


def test_stale_vector_revision_cannot_seed_graph_or_depress_current_rank(test_db,monkeypatch):
    app=app_for(monkeypatch,test_db)
    owner=IdentityService.register_agent(test_db,"friday")
    own=IdentityService.get_namespace_by_path(test_db,"memora://friday/private")
    guest=IdentityService.register_agent(test_db,"intelx")
    guests=IdentityService.get_namespace_by_path(test_db,"memora://intelx/private")
    old=record(test_db,own,owner,"Synthetic fixture favorite color azure",confidence=.6)
    new=record(test_db,own,owner,"Synthetic fixture favorite color teal",confidence=.99,
               lifecycle_state=LifecycleState.VERIFIED)
    near1=record(test_db,own,owner,"Synthetic fixture room-A favorite color cobalt")
    near2=record(test_db,own,owner,"Synthetic fixture room-B favorite color violet")
    ghost=record(test_db,own,owner,"Unrelated orphan compass stowage")
    other=record(test_db,guests,guest,"Synthetic fixture favorite color private-foreign")
    foreign_neighbor=record(test_db,own,owner,"Unrelated foreign companion notes")
    GraphService.create_relationship(test_db,source_memory_id=old,target_memory_id=ghost,
                                     relationship_type="relates_to",weight=.9)
    GraphService.create_relationship(test_db,source_memory_id=other,target_memory_id=foreign_neighbor,
                                     relationship_type="relates_to",weight=.9)
    # A stale high-ranked older id and an unauthorized id keep arriving from
    # the synthetic replica after a relational correction; both must be ignored.
    replica=Replica([hit(old,.99),hit(other,.98),hit(new,.9),hit(near1,.8),
                     hit(near1,.7),hit(near2,.75)])
    monkeypatch.setattr(oracle_module,"oracle_vector_adapter",replica)
    cfg=search_module.get_retrieval_config()
    monkeypatch.setattr(search_module,"get_retrieval_config",lambda:{**cfg,"lexical_fast_lane":False})
    with TestClient(app) as c:
        warm=search(c,"synthetic fixture favorite color azure")
        assert old in warm and ghost in warm  # allowed graph edge before correction
        assert other not in warm and foreign_neighbor not in warm
        correction=c.post(BASE+f"/{old}/supersede",headers=HEADERS,
                          json={"new_memory_id":new,"reason":"Synthetic fixture correction"})
        assert correction.status_code==200,correction.text
        assert correction.json()["winner_id"]==new
        assert correction.json()["superseded_id"]==old
        # The replica still returns the warmed original first.
        for prompt in ("synthetic fixture favorite color azure","synthetic fixture favorite color teal"):
            rows=search(c,prompt)
            assert {new,near1,near2}.issubset(rows)
            assert old not in rows and ghost not in rows
            assert other not in rows and foreign_neighbor not in rows
            assert rows[new]["lifecycle_state"]=="verified"
            assert rows[new]["semantic_score"]==.9
            assert any("Semantic match (rank 1" in reason for reason in rows[new]["match_reasons"])
            assert rows[near1]["semantic_score"]==.8  # duplicate replica hit cannot overwrite rank
        guest_rows=search(c,"synthetic fixture favorite color teal",headers=OTHER)
        assert set(guest_rows).isdisjoint({old,new,near1,near2,ghost,foreign_neighbor})
        # Outage: lexical fallback remains scoped and correction persists.
        replica.unavailable=True
        fallback=search(c,"synthetic fixture favorite color teal")
        assert new in fallback and old not in fallback and ghost not in fallback
        assert {near1,near2}.issubset(fallback)
    assert replica.calls>=4


def test_expired_keyword_match_cannot_seed_graph_only_recall(test_db,monkeypatch):
    app=app_for(monkeypatch,test_db)
    owner=IdentityService.register_agent(test_db,"friday")
    ns=IdentityService.get_namespace_by_path(test_db,"memora://friday/private")
    expired=record(test_db,ns,owner,"Obsolete zinnia zephyr marker",
                   expires_at=datetime.now(timezone.utc)-timedelta(days=1))
    ghost=record(test_db,ns,owner,"Unrelated compass landing")
    GraphService.create_relationship(test_db,source_memory_id=expired,target_memory_id=ghost,
                                     relationship_type="relates_to",weight=.9)
    monkeypatch.setattr(oracle_module,"oracle_vector_adapter",Replica([]))
    with TestClient(app) as c:
        rows=search(c,"zinnia zephyr")
        assert not rows
