"""Exact-live preimage transformer, custom route preservation and inert mounted evidence checks."""
import ast
import asyncio
import os
import importlib.util
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from typing import Any
import zipfile

import pytest
from fastapi.testclient import TestClient
from app import security
from app.api import channel_evidence
from app.database import get_db

spec=importlib.util.spec_from_file_location("s5_patch",Path(__file__).parents[1]/"scripts/release_s5_evidence_snapshot.py")
p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)

def fixture_main():
    return ('''from fastapi import FastAPI, APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.security import require_api_key
app = FastAPI()
analytics_router = APIRouter()
@app.get("/custom-customer-route")
def custom():
    return {"custom":"preserved"}
''' + p.LEGACY + '''
# Custom runtime service attachment, intentionally not in repo source.
app.include_router(analytics_router)
@app.post("/custom-publish")
def untouched_publish():
    raise RuntimeError("must never run in evidence fixture")
''').encode()


def test_reader_patch_changes_only_exact_route_and_mount():
    prior=fixture_main()
    candidate=p._prepare(prior,p.digest(prior))
    assert b'custom-customer-route' in candidate
    assert b'# Custom runtime service attachment, intentionally not in repo source.\n' in candidate
    assert b'raise RuntimeError("must never run in evidence fixture")' in candidate
    assert p.digest(prior)!=p.digest(candidate)
    assert b'limit(100)' not in candidate
    assert candidate.count(b'app.include_router(channel_evidence_router)')==1


@pytest.mark.parametrize("mutator",[
    lambda src:src+b"\n# unrelated changed bytes\n",
    lambda src:src.replace(b"limit(100)",b"limit(99)"),
])
def test_drift_rejected_before_transform(mutator):
    prior=fixture_main()
    with pytest.raises(ValueError,match="preimage mismatch"):
        p._prepare(mutator(prior),p.digest(prior))


@pytest.mark.parametrize("mutator",[
    lambda src:src+b"\napp.include_router(analytics_router)\n",
    lambda src:src.replace(b"limit(100)",b"limit(90)"),
    lambda src:src+b'\n@app.get("/api/analytics/channel-current")\ndef conflicting(): return {}\n',
])
def test_unknown_or_colliding_route_denied_even_with_fixture_hash(mutator):
    raw=mutator(fixture_main())
    with pytest.raises(ValueError,match="changed|collision"):
        p._prepare(raw,p.digest(raw))


def test_generated_patch_mounts_actual_reviewed_read_helpers(monkeypatch):
    prior=fixture_main()
    ns={}
    exec(compile(p._prepare(prior,p.digest(prior)),"<isolated transformed fixture>","exec"),ns)
    app=ns["app"]
    now=datetime.now(timezone.utc)
    row=SimpleNamespace(id=1,youtube_video_id="a"*11,publish_job_id=0,view_count=12,
                        like_count=2,comment_count=1,fetched_at=now-timedelta(seconds=3))
    calls=[]
    class DB:
        def scalars(self,stmt):
            calls.append(str(stmt))
            return SimpleNamespace(all=lambda:[row])
        def execute(self,stmt):
            calls.append(str(stmt))
            return SimpleNamespace(one=lambda:(1,1,1,0,now-timedelta(seconds=10)))
    settings=SimpleNamespace(app_env="production",api_key="fixture-auth",youtube_data_api_key="",youtube_channel_id="")
    monkeypatch.setattr(security,"get_settings",lambda:settings)
    monkeypatch.setattr(channel_evidence,"get_settings",lambda:settings)
    app.dependency_overrides[get_db]=lambda:DB()
    with TestClient(app) as c:
        assert c.get("/custom-customer-route").json()=={"custom":"preserved"}
        for route in ("summary","channel-current","publish-ledger"):
            assert c.get("/api/analytics/"+route).status_code==401
        assert not calls
        headers={"X-FRIDAY-API-Key":"fixture-auth"}
        summary=c.get("/api/analytics/summary",headers=headers).json()
        assert summary["scope"]=="latest_snapshot_per_distinct_tracked_video_id"
        assert summary["total_views"]==12 and summary["channel_totals"] is None
        channel=c.get("/api/analytics/channel-current",headers=headers).json()
        assert channel["reason"]=="data_api_key_unconfigured" and channel["channel_view_count"] is None
        ledger=c.get("/api/analytics/publish-ledger",headers=headers).json()
        assert ledger["source"]=="stored_publish_jobs" and ledger["current_channel_count_verified"] is False
        assert ledger["distinct_uploaded_video_ids"]==1
        # Exact deployed FRIDAY read functions, exercised on the *actual*
        # patched route fixture under S5's installed Python 3.10 dependencies.
        source=Path(os.environ["FRIDAY_READER_SOURCE"]).read_text(encoding="utf-8")
        names={"ReadError","PartialRead","_strict_observation_time","_vyralx_stored","_vyralx_channel","_vyralx_ledger","_vyralx"}
        nodes=[node for node in ast.parse(source).body if isinstance(node,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and node.name in names]
        assert len(nodes)==len(names)
        async def get_json(_client,_base,path,headers):
            response=c.get(path,headers=headers)
            assert response.status_code==200
            return response.json()
        ns={"asyncio":asyncio,"datetime":datetime,"timezone":timezone,"Any":Any,"_get_json":get_json}
        exec(compile(ast.Module(body=nodes,type_ignores=[]),"<exact deployed reader>","exec"),ns)
        with pytest.raises(ns["_vyralx"].__globals__["PartialRead"]) as partial:
            asyncio.run(ns["_vyralx"](None,"",headers,include_latest=True))
        assert "1 distinct tracked video(s): 12 views, 2 likes, 1 comments" in str(partial.value)
        assert "Current YouTube channel statistics unavailable" in str(partial.value)
        assert "Historical publish ledger" in str(partial.value)
        assert "Most recent published Short specifically: unavailable" in str(partial.value)
    assert len(calls)==4


def _snapshot(tmp_path,monkeypatch):
    snapshot,reviewed=tmp_path/"source",Path(__file__).parents[1]
    snapshot.mkdir()
    raw=fixture_main()
    candidate=p._prepare(raw,p.digest(raw))
    monkeypatch.setattr(p,"LIVE_MAIN_SHA",p.digest(raw))
    monkeypatch.setattr(p,"LIVE_MAIN_POST_SHA",p.digest(candidate))
    values={rel:("synthetic read-only "+rel).encode() for rel in p.DEPENDENCIES}
    monkeypatch.setattr(p,"DEPENDENCIES",{k:p.digest(v) for k,v in values.items()})
    for rel,data in {**values,"app/main.py":raw}.items():
        path=snapshot/rel;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
    return snapshot,reviewed,raw,candidate


def test_sealed_candidate_and_exact_rollback_have_only_scoped_paths(tmp_path,monkeypatch):
    snapshot,reviewed,raw,candidate=_snapshot(tmp_path,monkeypatch)
    out=tmp_path/"bundle"
    report=p.seal_snapshot(snapshot,reviewed,out)
    with zipfile.ZipFile(out/"candidate.zip") as z:
        assert set(z.namelist())=={"app/main.py",*p.HELPERS}
        assert z.read("app/main.py")==candidate
        assert all(p.digest(z.read(k))==v for k,v in p.HELPERS.items())
    with zipfile.ZipFile(out/"rollback.zip") as z:
        assert z.namelist()==["app/main.py"]
        assert z.read("app/main.py")==raw
    assert (snapshot/"app/main.py").read_bytes()==raw
    assert not any((snapshot/x).exists() for x in p.HELPERS)
    assert report["rollback_remove_only_if_exact_candidate"]==p.HELPERS
    assert report["live_deployment_authorized"] is False
    assert json.loads((out/"release-plan.json").read_text())==report


@pytest.mark.parametrize("conflict",["dependency-drift","helper-present","helper-symlink"])
def test_snapshot_scope_drift_does_not_emit_artifact(tmp_path,monkeypatch,conflict):
    snapshot,reviewed,raw,candidate=_snapshot(tmp_path,monkeypatch)
    if conflict=="dependency-drift":
        (snapshot/"app/services/viral_loop.py").write_bytes(b"changed")
    else:
        rel=next(iter(p.HELPERS))
        target=snapshot/rel;target.parent.mkdir(parents=True,exist_ok=True)
        if conflict=="helper-present":
            target.write_bytes(b"custom helper")
        else:
            target.symlink_to(tmp_path/"absent")
    out=tmp_path/"bundle"
    with pytest.raises(ValueError,match="preimage"):
        p.seal_snapshot(snapshot,reviewed,out)
    assert not out.exists()
    assert (snapshot/"app/main.py").read_bytes()==raw
