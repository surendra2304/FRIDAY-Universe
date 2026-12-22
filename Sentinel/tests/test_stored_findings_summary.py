"""Metadata-only read: no scanning, finding-content read, or live database."""
import asyncio
from contextlib import asynccontextmanager
from datetime import datetime
from unittest.mock import AsyncMock

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.dialects import oracle as oracle_dialect

from sentinel.apps.api import main
from sentinel.core.models import Finding, FindingStatus, SeverityLevel
from sentinel.storage.repositories import factory, oracle

KEY = "synthetic-unit-test-key-for-sentinel-only"


def fixture_row(id, task, status, severity):
    return Finding(id=id, task_id=task, status=status, severity=severity,
                   title="synthetic sensitive title", description="synthetic sensitive content",
                   target_ref="synthetic.invalid", evidence_refs=["synthetic-evidence"])


@pytest.mark.asyncio
async def test_actual_route_auth_counts_only_with_filters(monkeypatch):
    monkeypatch.setenv("SENTINEL_API_AUTH_REQUIRED", "true")
    monkeypatch.setenv("SENTINEL_API_KEY", KEY)
    repo = factory.get_finding_repository()
    for row in [
        fixture_row("1", "a", FindingStatus.OPEN, SeverityLevel.HIGH),
        fixture_row("2", "a", FindingStatus.REMEDIATED, SeverityLevel.HIGH),
        fixture_row("3", "b", FindingStatus.OPEN, SeverityLevel.LOW),
    ]:
        await repo.save_finding(row)
    monkeypatch.setattr(repo, "list_findings", AsyncMock(side_effect=AssertionError("no content read")))
    path = "/api/v1/findings/summary"
    async with AsyncClient(transport=ASGITransport(app=main.app), base_url="http://test") as client:
        assert (await client.get(path)).status_code == 401
        headers = {"X-API-Key": KEY}
        result = await client.get(path, headers=headers, params={"status":"open", "task_id":"a", "severity":"high"})
        assert result.status_code == 200, result.text
        body = result.json()
        assert body == {
            "count": 1, "status":"open", "source":"memory", "observed_at":body["observed_at"],
            "assessment_run":False, "task_id":"a", "severity":"high",
        }
        assert datetime.fromisoformat(body["observed_at"]).tzinfo is not None
        assert result.headers["Cache-Control"] == "no-store"
        assert (await client.get(path, headers=headers, params={"task_id":"missing"})).json()["count"] == 0
        assert (await client.get(path, headers=headers, params={"status":"invalid"})).status_code == 422
    repo.list_findings.assert_not_called()


@pytest.mark.asyncio
@pytest.mark.parametrize("error", ["timeout", "exception", "invalid"])
async def test_summary_failure_never_empty_success(monkeypatch, error):
    monkeypatch.setenv("SENTINEL_API_AUTH_REQUIRED", "true")
    monkeypatch.setenv("SENTINEL_API_KEY", KEY)
    repo = factory.get_finding_repository()
    cancelled = asyncio.Event()
    async def stalled(*args, **kwargs):
        try:
            await asyncio.Event().wait()
        finally:
            cancelled.set()
    if error == "timeout":
        monkeypatch.setattr(repo, "count_findings", stalled)
    elif error == "exception":
        monkeypatch.setattr(repo, "count_findings", AsyncMock(side_effect=RuntimeError("synthetic private detail")))
    else:
        monkeypatch.setattr(repo, "count_findings", AsyncMock(return_value=True))
    monkeypatch.setattr(main, "FINDINGS_READ_BUDGET_SECONDS", 0.05)
    async with AsyncClient(transport=ASGITransport(app=main.app), base_url="http://test") as client:
        response = await client.get("/api/v1/findings/summary", headers={"X-API-Key":KEY})
    assert response.status_code == 503
    assert "no snapshot verified" in response.text
    assert "synthetic private detail" not in response.text
    if error == "timeout":
        assert cancelled.is_set()


@pytest.mark.asyncio
async def test_oracle_count_uses_only_aggregate_and_filter_columns(monkeypatch):
    seen = []
    class Result:
        def scalar_one(self):
            return 7
    class Session:
        async def execute(self, stmt):
            seen.append(stmt.compile(dialect=oracle_dialect.dialect()))
            return Result()
    @asynccontextmanager
    async def session():
        yield Session()
    monkeypatch.setattr(oracle, "get_db_session", session)
    result = await oracle.OracleFindingRepository().count_findings(
        task_id="a", severity=SeverityLevel.HIGH, status=FindingStatus.OPEN
    )
    assert result == 7
    sql = str(seen[0]).lower()
    assert "select count(*)" in sql
    assert "title" not in sql and "description" not in sql and "evidence_refs" not in sql
    assert set(seen[0].params.values()) == {"a", "high", "open"}


@pytest.mark.asyncio
async def test_legacy_list_shape_and_honest_timeout(monkeypatch):
    monkeypatch.setenv("SENTINEL_API_AUTH_REQUIRED", "true")
    monkeypatch.setenv("SENTINEL_API_KEY", KEY)
    monkeypatch.setattr(main.finding_engine, "list_findings_async", AsyncMock(return_value=[]))
    async with AsyncClient(transport=ASGITransport(app=main.app), base_url="http://test") as client:
        headers = {"X-API-Key":KEY}
        response = await client.get("/api/v1/findings?status=open", headers=headers)
        assert response.status_code == 200 and response.json() == []
        async def stalled(**kw):
            await asyncio.Event().wait()
        monkeypatch.setattr(main.finding_engine, "list_findings_async", stalled)
        monkeypatch.setattr(main, "FINDINGS_READ_BUDGET_SECONDS", 0.05)
        response = await client.get("/api/v1/findings?status=open", headers=headers)
        assert response.status_code == 503 and "no snapshot verified" in response.text
