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
    def scalars(self, statement):
        sql=str(statement)
        self.calls.append(sql)
        assert "dense_rank" in sql.lower(),sql
        return SimpleNamespace(all=lambda: list(self.rows))
    def execute(self, statement):
        sql=str(statement)
        self.calls.append(sql)
        assert "count" in sql.lower(),sql
        return SimpleNamespace(one=lambda:(4,3,2,2,datetime.now(timezone.utc)-timedelta(seconds=60)))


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
