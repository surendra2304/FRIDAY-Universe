"""Synthetic authenticated dependency receipts; no database or real credential."""
import logging
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from intelx.api import latest_research as m


@pytest.mark.parametrize(("changes","reason"), [
    ({"name":"fixture_unapproved_identity"},"principal_name_mismatch"),
    ({"role":"ADMIN"},"principal_role_mismatch"),
    ({"tenant_id":"fixture_foreign_tenant"},"principal_tenant_mismatch"),
    ({"id":""},"principal_key_id_missing"),
    ({"id":None},"principal_key_id_missing"),
    ({"is_active":False},"principal_inactive"),
    ({"is_active":None},"principal_inactive"),
    ({"revoked":True},"principal_revoked_or_unknown"),
    ({"revoked":None},"principal_revoked_or_unknown"),
])
def test_post_auth_scope_denial_never_reads_store(monkeypatch,caplog,changes,reason):
    p=dict(name=m.FRIDAY_CREATOR,role="MEMBER",tenant_id="default",id="fixture_credential_id",is_active=True,revoked=False)
    p.update(changes)
    calls=[]
    async def never_read(*a,**kw):
        calls.append(True)
        raise AssertionError("Rejected guard must not start canonical read")
    monkeypatch.setattr(m,"_read_report_in_own_session",never_read)
    monkeypatch.setattr(m,"_pending_report_read",None)
    app=FastAPI()
    app.include_router(m.router)
    app.dependency_overrides[m.get_friday_api_key]=lambda: SimpleNamespace(**p)
    with TestClient(app) as client,caplog.at_level(logging.WARNING,logger=m.logger.name):
        response=client.get("/v1/research/latest")
    assert response.status_code==403 and response.json()=={"detail":"Research identity unavailable"}
    assert calls==[] and m._pending_report_read is None
    messages=[r.getMessage() for r in caplog.records if r.name==m.logger.name]
    assert messages==["latest research post-auth scope denied: "+reason]
    assert not any(v in messages[0] for v in ("fixture_unapproved_identity","fixture_foreign_tenant","fixture_credential_id","friday-delegation"))


def test_correct_principal_calls_only_inert_fixture(monkeypatch,caplog):
    p=SimpleNamespace(name=m.FRIDAY_CREATOR,role="MEMBER",tenant_id="default",id="fixture_credential_id",is_active=True,revoked=False)
    calls=[]
    async def fixture(principal,limit):
        calls.append((principal,limit))
        return {"status":"fixture_only"}
    monkeypatch.setattr(m,"_read_report_in_own_session",fixture)
    monkeypatch.setattr(m,"_pending_report_read",None)
    app=FastAPI()
    app.include_router(m.router)
    app.dependency_overrides[m.get_friday_api_key]=lambda:p
    with TestClient(app) as client,caplog.at_level(logging.WARNING,logger=m.logger.name):
        response=client.get("/v1/research/latest?limit=1")
    assert response.status_code==200 and response.json()=={"status":"fixture_only"}
    assert len(calls)==1 and calls[0][1]==1
    assert not [r for r in caplog.records if r.name==m.logger.name and "scope denied" in r.getMessage()]
