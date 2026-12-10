"""Cortex follow-up must reflect one committed, tenant-owned score, not a cache."""
import importlib
from pathlib import Path
import socket
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import AsyncMock, patch

from fastapi import FastAPI, Request
from httpx import ASGITransport, AsyncClient
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

crm = importlib.import_module("cortex_api.enhanced_crm")
models = importlib.import_module("cortex_api.db_models")


class OfflineCommittedFollowup(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.url = f"sqlite+aiosqlite:///{Path(scratch.name) / 'owned-leads.db'}"
        override = patch.object(socket.socket, "connect", side_effect=AssertionError("external network denied"))
        override.start()
        self.addCleanup(override.stop)

    def app(self, engine):
        app = FastAPI()
        app.include_router(crm.router)
        sessions = async_sessionmaker(engine, expire_on_commit=False)

        async def fixture_identity(request: Request):
            tenant = request.headers.get("X-Fixture-Tenant")
            return {"tenant_id": tenant} if tenant else {}

        async def fixture_session(request: Request):
            async with sessions() as session:
                if request.headers.get("X-Fixture-Interrupt") == "yes":
                    error = IntegrityError("owned fixture interrupted before commit", {}, ValueError("fixture"))
                    with patch.object(session, "commit", AsyncMock(side_effect=error)):
                        yield session
                else:
                    yield session

        for route in crm.router.routes:
            for dep in getattr(getattr(route, "dependant", None), "dependencies", ()):
                if dep.name == "user":
                    app.dependency_overrides[dep.call] = fixture_identity
        app.dependency_overrides[crm.get_db_session] = fixture_session
        return app, sessions

    async def test_followup_reads_committed_tenant_receipt_after_restart_and_failed_update(self):
        owner, other = {"X-Fixture-Tenant": "owned-a"}, {"X-Fixture-Tenant": "owned-b"}
        request_route = "/api/v1/leads/score"
        follow_up = "/api/v1/leads/fixture-lead/follow-up"
        high_signal = {"lead_id": "fixture-lead", "company_size": 300, "industry": "tech",
                       "demo_requests": 4, "website_visits": 100, "email_clicks": 35,
                       "engagement_time": 6000, "source": "referral"}
        first_engine = create_async_engine(self.url)
        try:
            async with first_engine.begin() as conn:
                await conn.run_sync(models.LeadModel.metadata.create_all, tables=[
                    models.ProfileModel.__table__, models.LeadModel.__table__, models.LeadScoreHistoryModel.__table__,
                ])
            app, sessions = self.app(first_engine)
            async with sessions() as session:
                session.add(models.LeadModel(id="fixture-lead", tenant_id="owned-a"))
                await session.commit()
            with patch.object(crm, "enhanced_crm", crm.EnhancedCRM()):
                async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture") as client:
                    response = await client.post(request_route, json={"lead_id": "fixture-lead"}, headers=owner)
                    self.assertEqual(response.status_code, 200)
                    receipt = response.json()["score_receipt_id"]
        finally:
            await first_engine.dispose()

        reopened = create_async_engine(self.url)
        try:
            app, sessions = self.app(reopened)
            with patch.object(crm, "enhanced_crm", crm.EnhancedCRM()):
                async with AsyncClient(transport=ASGITransport(app=app), base_url="http://fixture") as client:
                    prior = await client.get(follow_up, headers=owner)
                    self.assertEqual(prior.status_code, 200)
                    self.assertEqual(prior.json()["score_receipt_id"], receipt)
                    self.assertEqual(prior.json()["action"], "monitor")
                    self.assertFalse(prior.json()["provenance"]["original_score_inputs_available"])
                    self.assertEqual(prior.json()["provenance"]["inputs_used"][0]["source"], "stored_state")
                    self.assertEqual((await client.get(follow_up, headers=other)).status_code, 404)
                    self.assertEqual((await client.get(follow_up)).status_code, 403)
                    self.assertEqual((await client.post(request_route, json=high_signal, headers=other)).status_code, 404)
                    interrupted = await client.post(request_route, json=high_signal, headers={
                        **owner, "X-Fixture-Interrupt": "yes",
                    })
                    self.assertNotEqual(interrupted.status_code, 200)
                    still = await client.get(follow_up, headers=owner)
                    self.assertEqual(still.status_code, 200)
                    self.assertEqual(still.json()["score_receipt_id"], receipt)
                    self.assertEqual(still.json()["action"], prior.json()["action"])
                    async with sessions() as session:
                        self.assertEqual(await session.scalar(
                            select(func.count()).select_from(models.LeadScoreHistoryModel)
                        ), 1)
                    accepted = await client.post(request_route, json=high_signal, headers=owner)
                    self.assertEqual(accepted.status_code, 200)
                    latest = await client.get(follow_up, headers=owner)
                    self.assertEqual(latest.json()["score_receipt_id"], accepted.json()["score_receipt_id"])
                    self.assertNotEqual(latest.json()["score_receipt_id"], receipt)
                    self.assertEqual(latest.json()["action"], "schedule_demo")
        finally:
            await reopened.dispose()
