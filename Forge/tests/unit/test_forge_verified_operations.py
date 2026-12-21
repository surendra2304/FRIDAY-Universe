import hashlib
from pathlib import Path

import pytest


@pytest.mark.asyncio
async def test_verified_operation_success_records_evidence(async_client):
    response = await async_client.post("/api/v1/forge/verify", json={"operation": "file_hash", "path": "README.md"})
    assert response.status_code == 200
    body = response.json()
    assert body["result"] == "success"
    assert body["evidence"]["sha256"] == hashlib.sha256(Path("README.md").read_bytes()).hexdigest()
    assert body["evidence"]["size_bytes"] > 0

    record = await async_client.get(f"/api/v1/forge/verify/{body['record_id']}")
    assert record.status_code == 200
    stored = record.json()
    assert stored["result"] == "success"
    assert stored["evidence"]["sha256"] == body["evidence"]["sha256"]
    assert stored["asked"] == body["asked"]
    assert stored["ran"] == body["ran"]


@pytest.mark.asyncio
async def test_verified_operation_failure_records_real_error(async_client):
    response = await async_client.post("/api/v1/forge/verify", json={"operation": "file_hash", "path": "missing-forge-file.txt"})
    assert response.status_code == 200
    body = response.json()
    assert body["result"] == "failed"
    assert body["evidence"]["exists"] is False
    assert body["error"] == "file not found"

    record = await async_client.get(f"/api/v1/forge/verify/{body['record_id']}")
    assert record.status_code == 200
    assert record.json()["result"] == "failed"
    assert record.json()["error"] == "file not found"


@pytest.mark.asyncio
async def test_verified_operation_unknown_on_missing_input(async_client):
    response = await async_client.post("/api/v1/forge/verify", json={})
    assert response.status_code == 200
    body = response.json()
    assert body["result"] == "unknown"
    assert body["error"] == "required input is missing: operation"

    record = await async_client.get(f"/api/v1/forge/verify/{body['record_id']}")
    assert record.status_code == 200
    assert record.json()["result"] == "unknown"


@pytest.mark.asyncio
async def test_verified_operation_response_has_no_deployment_or_destruction_claim(async_client):
    response = await async_client.post("/api/v1/forge/verify", json={"operation": "file_hash", "path": "README.md"})
    assert response.status_code == 200
    body = response.json()
    assert body["result"] == "success"
    assert "deployed" not in body
    assert "deleted" not in body
    assert body["evidence"].get("deployed") is not True
