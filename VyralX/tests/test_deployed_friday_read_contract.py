"""Exact deployed FRIDAY reader versus actual mounted VyralX producer, no live I/O.

The producer's database dependency returns inert rows. YouTube traffic is
strictly a mocked transport; no provider, account, media or DB is contacted.
"""
import ast
import asyncio
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import httpx
import pytest
from fastapi.testclient import TestClient

from app import security
from app.api import channel_evidence
from app.main import app, get_db
from app.services import tracked_analytics

C="UC"+"a"*22
A="a"*11
B="b"*11
AUTH={"X-FRIDAY-API-Key":"fixture-auth"}


class FakeDB:
    def __init__(self, rows):
        self.rows=rows
        self.calls=[]
        self.ledger=(4,3,2,2,datetime.now(timezone.utc)-timedelta(seconds=60))
        self.titles=[]
    def scalars(self, statement):
        sql=str(statement)
        self.calls.append(sql)
        assert "dense_rank" in sql.lower(),sql
        return SimpleNamespace(all=lambda: list(self.rows))
    def execute(self, statement):
        sql=str(statement)
        self.calls.append(sql)
        if "count" not in sql.lower():
            assert "publish_jobs.title" in sql.lower(),sql
            return SimpleNamespace(all=lambda:list(self.titles))
        return SimpleNamespace(one=lambda:self.ledger)


def row(video,views,likes,comments,stamp,ident):
    return SimpleNamespace(id=ident,youtube_video_id=video,publish_job_id=0,
                           view_count=views,like_count=likes,comment_count=comments,fetched_at=stamp)


@pytest.fixture
def mounted(monkeypatch):
    now=datetime.now(timezone.utc)
    rows=[row(A,9,2,1,now-timedelta(seconds=20),1),
          row(A,9,2,1,now-timedelta(seconds=20),2),
          row(B,5,1,0,now-timedelta(seconds=10),3)]
    db=FakeDB(rows)
    settings=SimpleNamespace(app_env="production",api_key="fixture-auth",
                             youtube_data_api_key="fixture-data",youtube_channel_id=C)
    monkeypatch.setattr(security,"get_settings",lambda:settings)
    monkeypatch.setattr(channel_evidence,"get_settings",lambda:settings)
    monkeypatch.setitem(app.dependency_overrides,get_db,lambda:db)
    monkeypatch.setitem(app.dependency_overrides,channel_evidence.get_db,lambda:db)
    calls=[]
    response=[{"items":[{"id":C,"statistics":{"videoCount":"9","viewCount":"64",
                    "subscriberCount":"1","hiddenSubscriberCount":False}}]}]
    original=httpx.Client
    def fake(req):
        assert req.method=="GET" and req.url.host=="www.googleapis.com"
        assert req.url.path.endswith("/channels")
        assert req.headers["x-goog-api-key"]=="fixture-data"
        assert "key" not in req.url.params
        calls.append(req)
        value=response[0]
        if isinstance(value,Exception):
            raise value
        return httpx.Response(200,json=value)
    monkeypatch.setattr(channel_evidence.httpx,"Client",
                        lambda **kw:original(transport=httpx.MockTransport(fake),**kw))
    # No context-manager lifespan: no startup connections.
    client=TestClient(app)
    yield client,db,settings,calls,response
    client.close()


def deployed_reader(get_json):
    source=Path(os.environ["FRIDAY_READER_SOURCE"]).read_text(encoding="utf-8")
    tree=ast.parse(source)
    names={"ReadError","PartialRead","_strict_observation_time","_vyralx_stored",
           "_vyralx_channel","_vyralx_ledger","_vyralx"}
    nodes=[node for node in tree.body if isinstance(node,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef))
           and node.name in names]
    assert len(nodes)==len(names)
    ns={"asyncio":asyncio,"datetime":datetime,"timezone":timezone,"Any":Any,"_get_json":get_json}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),"<exact deployed FRIDAY reader>","exec"),ns)
    return ns


def test_actual_mounted_producer_deployed_consumer_all_sources(mounted):
    client,db,settings,calls,_=mounted
    for path in ("summary","channel-current","publish-ledger"):
        assert client.get("/api/analytics/"+path).status_code==401
    assert not calls and not db.calls
    async def read(_client,_base,path,headers):
        response=client.get(path,headers=headers)
        assert response.status_code==200,response.text
        return response.json()
    ns=deployed_reader(read)
    result=asyncio.run(ns["_vyralx"](None,"",AUTH))
    assert "2 distinct tracked video(s): 14 views, 3 likes, 1 comments" in result
    assert "bounded historical tracked-video evidence" in result
    assert "9 public videos, 64 channel views" in result
    assert "Owner identity not verified" in result
    with pytest.raises(ns["PartialRead"]) as partial:
        asyncio.run(ns["_vyralx"](None,"",AUTH,include_latest=True))
    text=str(partial.value)
    assert "4 jobs, 3 uploaded jobs, 2 distinct uploaded video IDs, 2 public upload jobs" in text
    assert "not proof of current channel uploads" in text
    assert "Most recent published Short specifically: unavailable" in text
    assert len(calls)==2 and any("dense_rank" in q.lower() for q in db.calls)


def test_empty_conflicting_and_provider_unavailable_never_fabricates(mounted):
    client,db,settings,calls,responses=mounted
    async def read(_client,_base,path,headers):
        r=client.get(path,headers=headers)
        assert r.status_code==200,r.text
        return r.json()
    ns=deployed_reader(read)
    db.rows=[]
    assert "not evidence of zero channel views" in asyncio.run(ns["_vyralx_stored"](None,"",AUTH))
    now=datetime.now(timezone.utc)-timedelta(seconds=10)
    db.rows=[row(A,5,0,0,now,1),row(A,6,0,0,now,2)]
    with pytest.raises(ns["ReadError"]):
        asyncio.run(ns["_vyralx_stored"](None,"",AUTH))
    responses[0]=httpx.ReadTimeout("synthetic provider timeout")
    with pytest.raises(ns["ReadError"]):
        asyncio.run(ns["_vyralx_channel"](None,"",AUTH))
    db.rows=[row(A,5,0,0,now,1)]
    with pytest.raises(ns["PartialRead"]) as partial:
        asyncio.run(ns["_vyralx"](None,"",AUTH))
    assert "Stored performance across 1 distinct tracked video(s)" in str(partial.value)
    assert "Current YouTube channel statistics unavailable" in str(partial.value)


def test_legacy_top100_summary_is_rejected_by_exact_consumer():
    async def legacy(*args):
        return {"total_videos_tracked":2,"total_views":99,"total_likes":5,"total_comments":1}
    ns=deployed_reader(legacy)
    with pytest.raises(ns["ReadError"],match="summary invalid"):
        asyncio.run(ns["_vyralx_stored"](None,"",AUTH))

@pytest.mark.parametrize("video,views,stamp",[
    ("alias",1,"valid"),
    ("a"*11+" ",1,"valid"),
    ("a"*11,True,"valid"),
    ("a"*11,2**63,"valid"),
    ("a"*11,1,"naive"),
    ("a"*11,1,"future"),
])
def test_malformed_snapshot_is_never_presented_as_observed(mounted,video,views,stamp):
    client,db,_,calls,_=mounted
    now=datetime.now(timezone.utc)
    observed={"valid":now-timedelta(seconds=10),"naive":now.replace(tzinfo=None),
              "future":now+timedelta(minutes=10)}[stamp]
    db.rows=[row(video,views,0,0,observed,1)]
    response=client.get("/api/analytics/summary",headers=AUTH)
    assert response.status_code==200
    evidence=response.json()
    assert evidence["data_status"]=="unavailable"
    assert evidence["total_views"] is None and evidence["observation_end"] is None
    assert not calls


@pytest.mark.parametrize("configured",[None," "+C,C+" ","alias"])
def test_malformed_channel_identity_fails_before_provider(mounted,configured):
    client,db,settings,calls,_=mounted
    settings.youtube_channel_id=configured
    response=client.get("/api/analytics/channel-current",headers=AUTH)
    assert response.status_code==200
    assert response.json()["reason"]=="invalid_configured_channel"
    assert response.json()["channel_view_count"] is None
    assert not calls and not db.calls


@pytest.mark.parametrize("counts,stamp",[
    ((4,3,True,2),"valid"),((4,5,2,2),"valid"),((4,3,4,2),"valid"),
    ((4,3,2,4),"valid"),((4,0,0,0),"valid"),((4,3,2,2),"naive"),
    ((4,3,2,2),"future"),
])
def test_malformed_ledger_aggregate_is_not_authoritative(mounted,counts,stamp):
    client,db,_,calls,_=mounted
    now=datetime.now(timezone.utc)
    observed={"valid":now-timedelta(seconds=10),"naive":now.replace(tzinfo=None),
              "future":now+timedelta(minutes=10)}[stamp]
    db.ledger=(*counts,observed)
    response=client.get("/api/analytics/publish-ledger",headers=AUTH)
    assert response.status_code==503
    assert response.json()["detail"]=="Stored upload ledger unavailable"
    assert not calls

def test_historical_title_requires_exact_link_and_clean_display(mounted):
    client,db,_,calls,_=mounted
    now=datetime.now(timezone.utc)-timedelta(seconds=10)
    metric=row(A,5,0,0,now,1)
    metric.publish_job_id=7
    db.rows=[metric]
    for linked,title,expected in [(B,"Other video",""),(A,"bad\nlabel",""),(A,"x"*101,""),(A,"Verified historical title","Verified historical title")]:
        db.titles=[(7,linked,title)]
        response=client.get("/api/analytics/summary",headers=AUTH)
        assert response.status_code==200
        top=response.json()["top_performers"][0]
        assert top["title"]==expected
        assert top["title_basis"]==("stored_linked_uploaded_job" if expected else "unavailable")
    assert not calls
