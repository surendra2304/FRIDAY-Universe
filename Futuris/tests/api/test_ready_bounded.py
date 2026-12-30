"""Futuris /ready must stay bounded when the DB probe is slow/refused."""

from __future__ import annotations

import asyncio
import json

import pytest

from futuris.api import app as app_module


def _payload(response):
    return json.loads(response.body)


@pytest.mark.asyncio
async def test_ready_healthy(monkeypatch):
    import futuris.storage.db as db

    async def bounded():
        return {"ready": True, "expected": 13, "present": 13, "missing": []}

    monkeypatch.setattr(db, "verify_schema_bounded", bounded)
    response = await app_module.readiness_check()
    assert response.status_code == 200
    assert _payload(response)["status"] == "ready"


@pytest.mark.asyncio
async def test_ready_refused_reports_not_ready(monkeypatch):
    import futuris.storage.db as db

    async def bounded():
        return {"ready": False, "error": "DPY-6000", "missing": []}

    monkeypatch.setattr(db, "verify_schema_bounded", bounded)
    response = await app_module.readiness_check()
    assert response.status_code == 503
    assert _payload(response)["status"] == "not_ready"


@pytest.mark.asyncio
async def test_ready_pending_is_bounded_not_ready(monkeypatch):
    import futuris.storage.db as db

    async def bounded():
        return {"ready": False, "pending": True, "missing": []}

    monkeypatch.setattr(db, "verify_schema_bounded", bounded)
    response = await asyncio.wait_for(app_module.readiness_check(), timeout=2)
    assert response.status_code == 503
    assert _payload(response)["database"] == "check_pending"
