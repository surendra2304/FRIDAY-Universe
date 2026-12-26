"""Exact live FRIDAY reader → reviewed mounted Forge producer; synthetic only."""
import importlib.util
from datetime import datetime, timezone, timedelta
from pathlib import Path

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from Forge.tests.test_live_preimage_stored_summary import mounted, row, KEY, FRIDAY_KEY, SECRET
from app.memory.models import TaskState

spec=importlib.util.spec_from_file_location("review_exact_friday_reader",Path(__file__).parent/".review_exact_friday_reader.py")
reader=importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)


@pytest.mark.asyncio
async def test_exact_consumer_uses_only_dedicated_credential_and_stored_evidence(mounted):
    app,store=mounted
    path_receipts=[]
    async def request(req):
        path_receipts.append((req.method,req.url.path))
    async with AsyncClient(transport=ASGITransport(app=app),base_url="http://fixture",event_hooks={"request":[request]}) as c:
        for credential in (None,FRIDAY_KEY,"wrong"):
            headers={} if credential is None else {"Authorization":"Bearer "+credential}
            with pytest.raises(reader.RemoteReadError) as failure:
                await reader._forge(c,"http://fixture",headers)
            assert failure.value.kind=="authorization_denied"
        assert store.calls==[]
        headers={"Authorization":"Bearer "+KEY}
        store.rows=[row("clean",TaskState.COMPLETED),row("ready")]
        result=await reader._forge(c,"http://fixture",headers)
        assert "stored COMPLETED" in result and "stored READY" in result
        assert "not a complete inventory or live execution proof" in result
        assert "No new task was dispatched" in result
        assert "artifact quality and real execution are not independently verified" in result
        assert SECRET not in result and KEY not in result
        store.rows=[row("unknown",TaskState.COMPLETED),row("future",updated_at=datetime.now(timezone.utc)+timedelta(days=1))]
        with pytest.raises(reader.PartialRead) as partial:
            await reader._forge(c,"http://fixture",headers)
        assert "Stored provider-degradation evidence unavailable" in str(partial.value)
        assert "timestamp unverified" in str(partial.value)
        assert SECRET not in str(partial.value)
        store.rows=[]
        result=await reader._forge(c,"http://fixture",headers)
        assert "No records were returned by this bounded read" in result
        store.fail=True
        with pytest.raises(reader.RemoteReadError) as unavailable:
            await reader._forge(c,"http://fixture",headers)
        assert unavailable.value.kind=="temporarily_unavailable"
    assert path_receipts==[("GET","/api/v1/tasks/stored-summary")]*7
    assert store.lookup==[]


@pytest.mark.asyncio
async def test_legacy_absent_route_is_unavailable_not_fallback():
    app=FastAPI()
    calls=[]
    async def request(req):
        calls.append((req.method,req.url.path))
    async with AsyncClient(transport=ASGITransport(app=app),base_url="http://fixture",event_hooks={"request":[request]}) as c:
        with pytest.raises(reader.RemoteReadError) as failure:
            await reader._forge(c,"http://fixture",{"Authorization":"Bearer "+KEY})
        assert failure.value.kind=="endpoint_not_found"
    assert calls==[("GET","/api/v1/tasks/stored-summary")]
