"""Actual health routes: aggregate inventory does not certify model serving."""
import time
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app import health
from app.core.security import require_inference_api_key
from app.providers import gateway


def report(*, total=0, live=0, dead=0, exhausted=0, transient=0,
           unknown=0, not_probed=0, probed=True, old=False):
    return SimpleNamespace(
        probed=probed, generated_at=time.time()-(120 if old else 0),
        totals=lambda: dict(total=total,live=live,dead=dead,exhausted=exhausted,
                            transient=transient,unknown=unknown,not_probed=not_probed),
    )


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(health,"_provider_readiness_cache",None)
    app=FastAPI()
    app.include_router(health.health_router)
    # Synthetic identity only; the existing auth dependency remains mounted.
    app.dependency_overrides[require_inference_api_key]=lambda:"synthetic-reader"
    with TestClient(app) as c:
        yield c


def test_metadata_success_is_scoped_and_cached_observation_retains_time(client,monkeypatch):
    calls=[]
    async def probe(**kwargs):
        calls.append(kwargs)
        return report(total=7,live=2,dead=1,transient=3,unknown=1)
    monkeypatch.setattr(health,"run_health_check",probe)
    first=client.get("/health/provider-readiness")
    assert first.status_code==200
    body=first.json()
    assert body["state"]=="ok" and body["configured_keys"]==7 and body["live_keys"]==2
    assert body["probe_completed"] is True
    assert body["model_completion_verified"] is False and body["model_servability"]=="not_probed"
    assert body["state_scope"]=="provider_credential_metadata_only"
    cached=client.get("/health/provider-readiness").json()
    assert cached["cached"] is True and cached["observed_at"]==body["observed_at"]
    assert len(calls)==1


@pytest.mark.parametrize("kind",["failure","negative","boolean","mismatch","incomplete","stale"])
def test_unobserved_or_invalid_probe_never_invents_zero_counts(client,monkeypatch,kind):
    async def probe(**_kwargs):
        if kind=="failure":
            raise RuntimeError("synthetic secret exception")
        if kind=="negative":
            return report(total=1,live=-1,dead=2)
        if kind=="boolean":
            return report(total=1,live=True)
        if kind=="mismatch":
            return report(total=3,live=1)
        if kind=="incomplete":
            return report(total=3,live=1,not_probed=2)
        return report(total=1,live=1,old=True)
    monkeypatch.setattr(health,"run_health_check",probe)
    result=client.get("/health/provider-readiness")
    assert result.status_code==200
    body=result.json()
    assert body["state"]=="unknown" and not body["probe_completed"]
    assert body["observed_at"] is None and body["attempted_at"]
    assert body["configured_keys"] is None and body["live_keys"] is None
    assert body["not_probed_keys"] is None and not body["model_completion_verified"]
    assert "synthetic secret" not in result.text


@pytest.mark.parametrize("count",[0,3])
def test_known_inventory_is_not_a_live_readiness_probe(client,monkeypatch,count):
    async def probe(**_kwargs):
        # A zero-entry sweep is still no authenticated metadata request.
        return report(total=count,not_probed=count,probed=(count==0))
    monkeypatch.setattr(health,"run_health_check",probe)
    body=client.get("/health/provider-readiness").json()
    assert body["state"]=="unknown"
    assert body["configured_keys"]==count
    assert body["live_keys"] is None and body["not_probed_keys"]==count
    assert body["probe_completed"] is False and body["model_completion_verified"] is False


def test_short_unknown_cache_does_not_prevent_recovery_and_known_bad_keys(client,monkeypatch):
    calls=[]
    async def probe(**_kwargs):
        calls.append(True)
        if len(calls)==1:
            raise TimeoutError("synthetic")
        return report(total=2,dead=1,exhausted=1)
    monkeypatch.setattr(health,"run_health_check",probe)
    assert client.get("/health/provider-readiness").json()["state"]=="unknown"
    assert client.get("/health/provider-readiness").json()["cached"] is True and len(calls)==1
    monkeypatch.setattr(health,"_PROVIDER_UNOBSERVED_TTL_SECONDS",0.0)
    body=client.get("/health/provider-readiness").json()
    assert body["state"]=="unavailable" and body["configured_keys"]==2
    assert body["live_keys"]==0 and body["probe_completed"] is True
    assert body["model_completion_verified"] is False and len(calls)==2


def test_status_is_catalogue_not_live_readiness(client,monkeypatch):
    monkeypatch.setattr(health.agent_registry,"list_agents",lambda:[
        SimpleNamespace(role="fixture-one"),SimpleNamespace(role="fixture-two")])
    monkeypatch.setattr(gateway,"routing_receipt_counts",lambda:{"synthetic_receipts":1})
    monkeypatch.setattr(gateway,"routing_receipts",lambda **_: [{"synthetic":"old receipt"}])
    async def forbidden(**_kwargs):
        pytest.fail("catalogue status must not invoke a provider probe")
    monkeypatch.setattr(health,"run_health_check",forbidden)
    result=client.get("/status")
    assert result.status_code==200
    body=result.json()
    assert body["status"]=="unknown" and body["catalogue_status"]=="available"
    assert body["registered_specialists_count"]==2 and body["active_specialists_count"]==2
    assert body["specialist_count_scope"]=="registry_membership_only"
    assert body["readiness_checked"] is False and body["model_servability"]=="not_probed"
    assert body["routing"]["receipt_scope"]=="historical_process_local_observations_not_current_verification"
