"""Exact owner diagnostic HTTP contract using independent synthetic SDK receipts."""
import asyncio
import threading
from types import SimpleNamespace

import httpx
import pytest
from fastapi import FastAPI

from sentinel.api import cloud_diagnostics_routes as route
from sentinel.apps.api.middleware import APIKeyAuthMiddleware
from sentinel.modules.cloud import aws_read_diagnostics as aws, oci_read_diagnostics as oci

OWNER = "owner-fixture-unique-nonproduction-key-12345"
SHARED = "shared-fixture-unique-nonproduction-key-98765"
AWS_ID = "i-1234567890abcdef0"
OCI_ID = "ocid1.instance.oc1.ap-test-1.fixtureinstance"
ACCOUNT = "123456789012"
PATH = "/api/v1/sentinel/cloud-diagnostics"


class FixtureAws:
    def __init__(self):
        self.calls = []
        self.bad = False

    def factory(self, service, region):
        self.calls.append((service, region))
        return self

    def get_caller_identity(self):
        return {"Account": ACCOUNT, "Arn": f"arn:aws:sts::{ACCOUNT}:assumed-role/fixture/session",
                "ResponseMetadata": {"HTTPStatusCode": 200, "RequestId": "fixture-sts"}}

    def describe_instances(self, InstanceIds):
        self.calls.append(("describe", InstanceIds))
        return {"Reservations": [{"OwnerId": ACCOUNT,
                "Instances": [{"InstanceId": AWS_ID if not self.bad else "i-fffffffffffffffff", "State": {"Name": "running"}}]}],
                "ResponseMetadata": {"HTTPStatusCode": 200, "RequestId": "fixture-describe"}}

    def describe_instance_status(self, InstanceIds, IncludeAllInstances):
        self.calls.append(("status", InstanceIds))
        return {"InstanceStatuses": [{"InstanceId": AWS_ID,
                "InstanceState": {"Name": "running"}, "SystemStatus": {"Status": "ok"},
                "InstanceStatus": {"Status": "ok"}}],
                "ResponseMetadata": {"HTTPStatusCode": 200, "RequestId": "fixture-status"}}


class FixtureOci:
    def __init__(self):
        self.calls = []
        self.bad = False

    def factory(self, region):
        self.calls.append(("client", region))
        return self

    def get_instance(self, iid):
        self.calls.append(("get", iid))
        return SimpleNamespace(status=200, data=SimpleNamespace(
            id=iid if not self.bad else "different-resource", lifecycle_state="RUNNING",
            display_name="private-field-not-for-API",
        ))


def setup(monkeypatch):
    monkeypatch.setenv("SENTINEL_OWNER_DIAGNOSTICS_KEY", OWNER)
    monkeypatch.setenv("SENTINEL_API_KEY", SHARED)
    monkeypatch.setenv("SENTINEL_API_AUTH_REQUIRED", "true")
    monkeypatch.delenv("RENDER", raising=False)
    monkeypatch.setenv("AWS_DIAGNOSTICS_EXPECTED_ACCOUNT", ACCOUNT)
    monkeypatch.setenv("AWS_DIAGNOSTICS_REGION", "ap-south-1")
    monkeypatch.setenv("AWS_DIAGNOSTICS_ALLOWED_INSTANCE_IDS", AWS_ID)
    monkeypatch.setenv("OCI_MCP_REGION", "ap-test-1")
    monkeypatch.setenv("OCI_MCP_ALLOWED_INSTANCE_IDS", OCI_ID)
    a, o = FixtureAws(), FixtureOci()
    def read_a(ids):
        try:
            scope = aws.AwsDiagnosticScope.from_environment()
        except ValueError:
            return aws._base("unconfigured", "aws_diagnostic_scope_unconfigured")
        return aws._diagnose(scope, ids, _fixture_client_factory=a.factory)
    monkeypatch.setattr(route, "read_aws_diagnostics", read_a)
    monkeypatch.setattr(route, "read_oci_diagnostics", lambda iid: oci._diagnose_oci(iid, _fixture_client_factory=o.factory))
    app = FastAPI()
    app.add_middleware(APIKeyAuthMiddleware)
    app.include_router(route.cloud_diagnostics_router)

    async def get(provider="oci", iid=OCI_ID, headers=None, suffix=""):
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            return await client.get(f"{PATH}/{provider}/{iid}{suffix}", headers=(
                {"X-API-Key": SHARED, "X-Owner-Diagnostics-Key": OWNER} if headers is None else headers))
    return get, a, o


@pytest.mark.asyncio
async def test_owner_exact_oci_and_aws_synthetic_never_live(monkeypatch):
    get, a, o = setup(monkeypatch)
    for provider, iid, state in (("oci", OCI_ID, "RUNNING"), ("aws", AWS_ID, "running")):
        res = await get(provider, iid)
        assert res.status_code == 200
        body = res.json()
        assert body["provider"] == provider and body["instance_id"] == iid
        assert body["status"] == "unverified" and body["evidence_class"] == "synthetic_fixture"
        assert body["provider_verified"] is False and body["application_health_verified"] is False
        assert body["lifecycle_state"] == state and body["read_only"] is True
        assert res.headers["cache-control"] == "no-store"
        assert "private-field" not in res.text and OWNER not in res.text and SHARED not in res.text
    assert a.calls == [("sts", "ap-south-1"), ("ec2", "ap-south-1"), ("describe", [AWS_ID]), ("status", [AWS_ID])]
    assert o.calls == [("client", "ap-test-1"), ("get", OCI_ID)]


@pytest.mark.asyncio
async def test_shared_key_or_forged_identity_cannot_access_owner_route(monkeypatch):
    get, a, o = setup(monkeypatch)
    for headers, code in [
        ({}, 401), ({"X-API-Key": SHARED}, 401),
        ({"X-API-Key": SHARED, "X-Service-Identity": "admin", "X-Owner-Diagnostics-Key": "wrong"}, 403),
        ({"X-API-Key": "wrong", "X-Owner-Diagnostics-Key": OWNER}, 403),
    ]:
        assert (await get(headers=headers)).status_code == code
    monkeypatch.setenv("SENTINEL_OWNER_DIAGNOSTICS_KEY", SHARED)
    assert (await get()).status_code == 503
    assert a.calls == o.calls == []


@pytest.mark.asyncio
async def test_malformed_unknown_query_and_outside_scope_never_contact_sdk(monkeypatch):
    get, a, o = setup(monkeypatch)
    assert (await get("aws", "bogus")).status_code == 422
    assert (await get("gcp", OCI_ID)).status_code == 422
    assert (await get(suffix="?region=other")).status_code == 422
    assert (await get("oci", "ocid1.instance.oc1.ap-test-1.outside")).status_code == 403
    assert (await get("aws", "i-fffffffffffffffff")).status_code == 403
    assert a.calls == o.calls == []


@pytest.mark.asyncio
async def test_unconfigured_owner_and_provider_are_explicit(monkeypatch):
    get, a, o = setup(monkeypatch)
    monkeypatch.delenv("SENTINEL_OWNER_DIAGNOSTICS_KEY")
    assert (await get()).status_code == 503
    monkeypatch.setenv("SENTINEL_OWNER_DIAGNOSTICS_KEY", OWNER)
    monkeypatch.delenv("OCI_MCP_ALLOWED_INSTANCE_IDS")
    monkeypatch.delenv("AWS_DIAGNOSTICS_ALLOWED_INSTANCE_IDS")
    for provider, iid in (("oci", OCI_ID), ("aws", AWS_ID)):
        res = await get(provider, iid)
        assert res.status_code == 503 and res.json()["status"] == "unconfigured"
    assert a.calls == o.calls == []


@pytest.mark.asyncio
async def test_provider_returns_wrong_resource_fails_closed(monkeypatch):
    get, a, o = setup(monkeypatch)
    a.bad = o.bad = True
    for provider, iid in (("aws", AWS_ID), ("oci", OCI_ID)):
        res = await get(provider, iid)
        assert res.status_code in (403, 503)
        assert res.json()["provider_verified"] is False and res.json()["lifecycle_state"] is None
        assert "different-resource" not in res.text


@pytest.mark.asyncio
async def test_timeout_busy_and_cleanup_no_duplicate_provider_threads(monkeypatch):
    get, a, o = setup(monkeypatch)
    started, release = threading.Event(), threading.Event()
    normal = route.read_oci_diagnostics
    calls = []
    def slow(iid):
        calls.append(iid)
        started.set()
        release.wait(2)
        return normal(iid)
    monkeypatch.setattr(route, "read_oci_diagnostics", slow)
    monkeypatch.setattr(route, "_READ_TIMEOUT_SECONDS", 0.03)
    try:
        first = await get()
        assert started.is_set() and first.status_code == 503 and first.json()["status"] == "timeout"
        busy = await get("aws", AWS_ID)
        assert busy.status_code == 503 and busy.json()["status"] == "busy"
        assert calls == [OCI_ID] and a.calls == []
    finally:
        release.set()
        for _ in range(100):
            if route._inflight is None:
                break
            await asyncio.sleep(0.01)
    assert route._inflight is None
    monkeypatch.setattr(route, "_READ_TIMEOUT_SECONDS", 1)
    res = await get("aws", AWS_ID)
    assert res.status_code == 200 and res.json()["evidence_class"] == "synthetic_fixture"

@pytest.mark.asyncio
async def test_owner_auth_remains_required_when_shared_auth_disabled(monkeypatch):
    get, a, o = setup(monkeypatch)
    monkeypatch.setenv("SENTINEL_API_AUTH_REQUIRED", "false")
    # Whether deployment's settings also require the shared key, providing a
    # valid shared key must never bypass the dedicated owner check.
    res = await get(headers={"X-API-Key": SHARED})
    assert res.status_code == 401 and a.calls == o.calls == []
