"""Real scheduled jobs, a disposable HTTP checkout source, and a reopened ledger."""

import asyncio
from collections import Counter
from datetime import UTC, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from threading import Thread
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest
from apscheduler.events import EVENT_JOB_EXECUTED
from sqlalchemy import update
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from futuris.core.enums import ConfidenceLevel, EvidenceClass, ForecastStatus
from futuris.core.schemas import Forecast
from futuris.infra.config import settings
from futuris.infra.scheduler import CHECKOUT_CAPACITY_TARGET, ForecastScheduler
from futuris.storage.models import Base, ForecastModel
from futuris.storage.repositories import ForecastRepository, OutcomeRepository, ObservationRepository


@pytest.mark.parametrize("job", ["calibration_sweep_job", "lifecycle_sweep_job"])
@pytest.mark.asyncio
async def test_checkout_source_outage_does_not_stop_other_scheduled_resolution(tmp_path, monkeypatch, job):
    horizon_end = (
        datetime.now(UTC).replace(hour=12, minute=0, second=0, microsecond=0)
        - timedelta(days=2)
    )
    horizon_start = horizon_end - timedelta(hours=1)
    slots = [(horizon_start + timedelta(minutes=5 * n)).isoformat() for n in range(1, 13)]
    counters = Counter()
    statuses = []
    available = False
    completed_ticks = []

    class Serve(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            url = urlsplit(self.path)
            query = parse_qs(url.query)
            if url.path == "/checkout-fixture" and query.get("slot", [""])[0] in slots:
                counters[query["slot"][0]] += 1
                self.send_response(204)
                self.end_headers()
                return
            if (url.path != "/api/v1/telemetry" or "start" not in query or "end" not in query
                    or self.headers.get("Authorization") != "Bearer local-checkout-fixture"):
                self.send_error(400)
                return
            status = 200 if available else 503
            statuses.append(status)
            entries = [
                {"observed_at": stamp, "source": "loopback:checkout-fixture",
                 "series_id": "service:checkout:requests_per_minute", "unit": "rpm",
                 "value": requests, "tags": {"fixture_interval": stamp}}
                for stamp, requests in sorted(counters.items())
            ]
            body = json.dumps(entries if available else {"unavailable": True}).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Serve)
    service = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
    service.start()
    url = f"http://127.0.0.1:{server.server_port}"
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setattr(settings, "FUTURIS_TELEMETRY_SOURCE", "nexus")
    monkeypatch.setattr(settings, "NEXUS_URL", url)
    monkeypatch.setattr(settings, "NEXUS_API_KEY", "local-checkout-fixture")
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'ledger.db'}")
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    scheduler = ForecastScheduler(session_factory=sessions)

    async def eventually(predicate):
        for _ in range(160):
            result = await predicate()
            if result:
                return result
            await asyncio.sleep(0.025)
        pytest.fail(f"Scheduled result did not appear; source statuses: {statuses!r}")

    def forecast(target):
        return Forecast(
            target=target, as_of=horizon_start, horizon=timedelta(hours=1),
            expires_at=horizon_end, review_at=horizon_end, prediction=2.0,
            range_lower=1.0, range_upper=4.0, probability=0.1,
            confidence=ConfidenceLevel.HIGH, model_version="owned-fixture",
            status=ForecastStatus.ACTIVE, evidence_class=EvidenceClass.LIVE,
        )

    capacity = forecast(CHECKOUT_CAPACITY_TARGET)
    independent = forecast("friday:fleet:forecast_demand_24h")
    # Collection began the day before the scored day, so the latter has
    # a complete UTC record rather than the initial partial day.
    prior = forecast("friday:fleet:forecast_demand_24h").model_copy(
        update={"status": ForecastStatus.INVALIDATED}
    )
    try:
        # The source bucket values are counted from real fixture requests, not
        # injected into the resolver. Bucket timestamps belong to the fixture.
        async with httpx.AsyncClient(base_url=url, trust_env=False) as client:
            for stamp in slots:
                for _ in range(2):
                    response = await client.get("/checkout-fixture", params={"slot": stamp})
                    assert response.status_code == 204
        async with engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        async with sessions() as session:
            repo = ForecastRepository(session)
            await repo.create(capacity)
            await repo.create(independent)
            await repo.create(prior)
            await session.execute(update(ForecastModel).values(created_at=horizon_start))
            await session.execute(update(ForecastModel)
                                  .where(ForecastModel.forecast_id == prior.forecast_id)
                                  .values(created_at=horizon_start - timedelta(days=1)))
            await session.commit()

        async def outcome(forecast_id):
            async with sessions() as session:
                return await OutcomeRepository(session).get_for_forecast(forecast_id)

        # Use the actual async scheduler and job, with a short test cadence.
        scheduler.scheduler.add_job(getattr(scheduler, job), "interval", seconds=0.2,
                                    id=job, max_instances=1, coalesce=True)
        scheduler.scheduler.add_listener(completed_ticks.append, EVENT_JOB_EXECUTED)
        scheduler.scheduler.start()
        independent_outcome = await eventually(lambda: outcome(independent.forecast_id))
        assert statuses and set(statuses) == {503}
        assert independent_outcome.observed_value == 2.0
        assert await outcome(capacity.forecast_id) is None

        available = True
        capacity_outcome = await eventually(lambda: outcome(capacity.forecast_id))
        assert 200 in statuses
        assert capacity_outcome.observed_value == 2.0
        assert capacity_outcome.event_occurred is False
        ticks_at_resolution = len(completed_ticks)

        async def completed_another_tick():
            return len(completed_ticks) > ticks_at_resolution

        await eventually(completed_another_tick)
        assert statuses.count(200) == 1
        await scheduler.shutdown()
        async with sessions() as session:
            assert len(await OutcomeRepository(session).list_all()) == 2
            rows = await ObservationRepository(session).list_by_series(CHECKOUT_CAPACITY_TARGET)
        assert len(rows) == 12
        assert {row.value for row in rows} == {2.0}
        assert all(row.tags["fixture_interval"] in slots for row in rows)
    finally:
        await scheduler.shutdown()
        await engine.dispose()
        server.shutdown()
        server.server_close()
        service.join(timeout=1)
