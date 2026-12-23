"""Latest FRIDAY result is a bounded SELECT; never generate a forecast on read."""
import asyncio
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from uuid import uuid4

import httpx
from fastapi import FastAPI
from sqlalchemy import create_engine, event
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from futuris.storage import db as storage_db
from futuris.api.routers.friday import router
from futuris.api.routers import latest_forecast
from futuris.infra.config import settings
from futuris.storage.models import Base, ForecastModel, ForecastScoreModel, OutcomeModel

KEY = "futuris_synthetic_latest_read_test_key_123456"
ADMIN_KEY = "futuris_synthetic_admin_fixture_key_654321"
NOW = datetime(2026, 12, 1, tzinfo=timezone.utc)


def forecast(session, *, state="active", age=0, evidence="synthetic", probability=0.2):
    f = ForecastModel(
        target="test:load", as_of=NOW + timedelta(hours=age), horizon=timedelta(hours=24),
        expires_at=NOW + timedelta(hours=age+24), prediction=2.0, range_lower=0.0,
        range_upper=4.0, probability=probability, confidence="low", model_version="fixture",
        review_at=NOW + timedelta(hours=age+1), status=state, evidence_class=evidence,
        evidence_source="offline fixture",
    )
    session.add(f)
    session.flush()
    return f


def outcome(session, f, *, actual=0.0, event_occurred=False):
    o = OutcomeModel(forecast_id=f.forecast_id, observed_value=actual,
                     event_occurred=event_occurred, resolved_at=NOW + timedelta(hours=30),
                     resolution_method="human", resolution_rule_version="test-rule")
    session.add(o)
    session.flush()
    return o


def score(session, f, o, *, score_actual=None):
    value = o.observed_value if score_actual is None else score_actual
    s = ForecastScoreModel(
        forecast_id=f.forecast_id, target=f.target, model_version=f.model_version,
        evidence_class=f.evidence_class or "synthetic", confidence=f.confidence,
        as_of=f.as_of, horizon_seconds=86400.0, expires_at=f.expires_at,
        prediction=f.prediction, range_lower=f.range_lower, range_upper=f.range_upper,
        nominal_level=0.9, nominal_level_source="fixture", observed_value=value,
        resolved_at=o.resolved_at, signed_error=value - f.prediction, abs_error=abs(value - f.prediction),
        pct_error=(abs(value - f.prediction) / abs(value) * 100.0) if value != 0 else None,
        interval_hit=True, interval_width=4.0, winkler=4.0,
        scored_at=NOW + timedelta(hours=31),
    )
    session.add(s)
    session.flush()
    return s


class ReadSession:
    """Only expose execute, and execute actual ORM SQL against isolated SQLite."""
    def __init__(self, session, *, fail=False, delay=False):
        self.session, self.fail, self.delay = session, fail, delay
        self.calls = 0
        self.cancelled = False
        self.closed = 0
        self.release = None

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        self.closed += 1

    async def execute(self, stmt):
        self.calls += 1
        if self.fail:
            raise OperationalError("fixture query", {}, Exception("private DB detail"))
        if self.delay:
            try:
                await self.release.wait()
            except asyncio.CancelledError:
                self.cancelled = True
                raise
        return self.session.execute(stmt)


def fixture(monkeypatch, seed=lambda session: None, *, fail=False, delay=False):
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = Session(engine, expire_on_commit=False)
    seeded = seed(session)
    session.commit()
    statements = []

    @event.listens_for(engine, "before_cursor_execute")
    def observe(conn, cursor, statement, parameters, context, executemany):
        statements.append(statement)

    db = ReadSession(session, fail=fail, delay=delay)
    monkeypatch.setattr(storage_db, "async_session_factory", lambda: db)

    async def approved_rate(*args, **kwargs):
        return SimpleNamespace(allowed=True)
    monkeypatch.setattr(settings, "FUTURIS_API_KEY", ADMIN_KEY)
    monkeypatch.setattr(settings, "FUTURIS_FRIDAY_SINGLE_OWNER_READS_ATTESTED", True)
    for field in ("INFERENCE_API_KEY", "MEMORA_API_KEY", "STRATEX_API_KEY", "INTELX_API_KEY", "VYRALX_API_KEY", "NEXUS_API_KEY", "INTELX_WEBHOOK_API_KEY", "LLM_API_KEY"):
        monkeypatch.setattr(settings, field, None)
    monkeypatch.setattr(settings, "FUTURIS_FRIDAY_API_KEY", KEY)
    monkeypatch.setattr("futuris.api.routers.friday.friday_limiter.consume", approved_rate)
    app = FastAPI()
    app.include_router(router)

    async def fetch(*, suffix="", headers=None):
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            return await client.get("/v1/friday/forecasts/latest" + suffix,
                                    headers={"X-API-Key": KEY} if headers is None else headers)
    try:
        yield fetch, db, statements, seeded
    finally:
        session.close()
        engine.dispose()


def _call(fetch, **kwargs):
    return asyncio.run(fetch(**kwargs))


def test_latest_produced_does_not_borrow_older_resolution_or_score(monkeypatch):
    def seed(session):
        old = forecast(session, state="resolved", age=1)
        score(session, old, outcome(session, old))
        latest = forecast(session, age=2)
        forecast(session, state="draft", age=3)
        forecast(session, state="blocked", age=4)
        return str(latest.forecast_id)
    with _fixture(monkeypatch, seed) as (fetch, db, sql, latest_id):
        res = _call(fetch)
        assert res.status_code == 200, res.text
        body = res.json()
        assert body["status"] == "found"
        assert body["selection"] == "latest_produced_by_as_of"
        assert body["forecast"]["forecast_id"] == latest_id
        assert body["forecast"]["status"] == "active"
        assert body["resolution"]["status"] == "pending"
        assert body["evaluation"]["status"] == "not_evaluated"
        assert body["evaluation"]["score_id"] is None
        assert body["prediction_is_not_authorization"] is True
        assert body["executable_commands"] == []
        assert db.calls == len(sql) == 1 and sql[0].lstrip().upper().startswith("SELECT")


def test_resolved_filter_returns_exact_outcome_score_and_provenance(monkeypatch):
    def seed(session):
        f = forecast(session, state="resolved", evidence="demo")
        o = outcome(session, f)
        s = score(session, f, o)
        forecast(session, age=1)
        return str(f.forecast_id), str(o.outcome_id), str(s.score_id)
    with _fixture(monkeypatch, seed) as (fetch, db, sql, ids):
        body = _call(fetch, suffix="?resolved_only=true").json()
        assert body["selection"] == "latest_resolved_by_as_of"
        assert body["forecast"]["forecast_id"] == ids[0]
        assert body["forecast"]["evidence_class"] == "demo"
        assert body["resolution"]["status"] == "recorded"
        assert body["resolution"]["outcome_id"] == ids[1]
        assert body["resolution"]["observed_value"] == 0.0
        assert body["resolution"]["event_occurred"] is False
        assert body["evaluation"]["status"] == "recorded"
        assert body["evaluation"]["score_id"] == ids[2]
        assert body["evaluation"]["forecast_id"] == ids[0]
        assert body["evaluation"]["evidence_class"] == "demo"
        assert body["evaluation"]["abs_error"] == 2.0
        assert body["evaluation"]["signed_error"] == -2.0
        assert db.calls == len(sql) == 1


def test_no_results_and_no_writes(monkeypatch):
    with _fixture(monkeypatch, lambda session: forecast(session, state="draft")) as (fetch, db, sql, _):
        res = _call(fetch)
        assert res.status_code == 200
        assert res.json()["status"] == "no_completed_forecast"
        assert res.json()["forecast"] is None
        assert res.json()["resolution"]["status"] == "not_applicable"
        assert res.json()["evaluation"]["status"] == "not_applicable"
        assert db.calls == len(sql) == 1


def test_resolution_and_evaluation_gaps_are_explicit(monkeypatch):
    def missing(session):
        forecast(session, state="resolved")
    with _fixture(monkeypatch, missing) as (fetch, db, sql, _):
        body = _call(fetch).json()
        assert body["resolution"]["status"] == "missing"
        assert body["evaluation"]["status"] == "not_evaluated"
    def event_only(session):
        f = forecast(session, state="resolved")
        outcome(session, f, actual=None, event_occurred=False)
    with _fixture(monkeypatch, event_only) as (fetch, db, sql, _):
        body = _call(fetch).json()
        assert body["resolution"]["status"] == "recorded"
        assert body["resolution"]["event_occurred"] is False
        assert body["evaluation"]["status"] == "not_applicable"


def test_inconsistent_score_not_reported_as_evaluated(monkeypatch):
    def seed(session):
        f = forecast(session, state="resolved")
        o = outcome(session, f)
        score(session, f, o, score_actual=99.0)
    with _fixture(monkeypatch, seed) as (fetch, db, sql, _):
        body = _call(fetch).json()
        assert body["resolution"]["status"] == "recorded"
        assert body["evaluation"]["status"] == "inconsistent"
        assert body["evaluation"]["abs_error"] is None


def test_score_snapshot_and_numeric_errors_are_not_silently_accepted(monkeypatch):
    def seed(session):
        f = forecast(session, state="resolved")
        o = outcome(session, f)
        recorded = score(session, f, o)
        recorded.range_upper = 999.0
        recorded.abs_error = 0.0
    with _fixture(monkeypatch, seed) as (fetch, db, sql, _):
        body = _call(fetch).json()
        assert body["evaluation"]["status"] == "inconsistent"
        assert body["evaluation"]["interval_width"] is None


def test_expired_and_invalid_probability_are_labelled(monkeypatch):
    with _fixture(monkeypatch, lambda s: forecast(s, state="expired", evidence=None, probability=1.5)) as (fetch, db, sql, _):
        body = _call(fetch).json()
        assert body["forecast"]["status"] == "expired"
        assert body["forecast"]["data_status"] == "inconsistent"
        assert body["forecast"]["probability"] is None
        assert body["forecast"]["evidence_class_recorded"] is False
        assert body["forecast"]["evidence_class"] == "synthetic"
        assert body["resolution"]["status"] == "unresolved"


def test_auth_failure_does_not_access_storage(monkeypatch):
    with _fixture(monkeypatch) as (fetch, db, sql, _):
        for headers in ({}, {"X-API-Key": "incorrect"}):
            res = _call(fetch, headers=headers)
            assert res.status_code == 401
        assert db.calls == len(sql) == 0


def test_storage_failure_and_deadline_are_503_not_generation(monkeypatch):
    with _fixture(monkeypatch, fail=True) as (fetch, db, sql, _):
        res = _call(fetch)
        assert res.status_code == 503
        assert res.json()["detail"]["code"] == "storage_unavailable"
        assert res.json()["detail"]["forecast_created"] is False
        assert "private DB detail" not in res.text
    monkeypatch.setattr(latest_forecast, "_READ_TIMEOUT_SECONDS", 0.01)
    with _fixture(monkeypatch, delay=True) as (fetch, db, sql, _):
        async def scenario():
            db.release = asyncio.Event()
            first, second = await asyncio.gather(fetch(), fetch())
            other = await fetch(suffix="?resolved_only=true")
            assert first.status_code == second.status_code == other.status_code == 503
            assert first.json()["detail"]["forecast_created"] is False
            assert db.calls == 1 and sql == [] and db.closed == 0 and not db.cancelled
            db.release.set()
            await asyncio.sleep(0.02)
            assert db.closed == 1 and len(sql) == 1 and not db.cancelled
            db.delay = False
            fresh = await fetch(suffix="?resolved_only=true")
            assert fresh.status_code == 200
            assert db.calls == 2 and db.closed == 2 and len(sql) == 2
        asyncio.run(scenario())


def test_cancelled_http_waiter_does_not_cancel_or_close_own_session(monkeypatch):
    with _fixture(monkeypatch, delay=True) as (fetch, db, sql, _):
        async def scenario():
            db.release = asyncio.Event()
            waiter = asyncio.create_task(fetch())
            for _ in range(100):
                if db.calls:
                    break
                await asyncio.sleep(0.001)
            assert db.calls == 1
            waiter.cancel()
            try:
                await waiter
            except asyncio.CancelledError:
                pass
            assert not db.cancelled and db.closed == 0
            db.release.set()
            await asyncio.sleep(0.02)
            assert not db.cancelled and db.closed == 1 and len(sql) == 1
        asyncio.run(scenario())


from contextlib import contextmanager
_fixture = contextmanager(fixture)


def test_private_read_requires_attested_deployment_and_distinct_key(monkeypatch):
    with _fixture(monkeypatch) as (fetch, db, sql, _):
        def denied(expected, headers=None):
            assert _call(fetch, headers=headers).status_code == expected
            assert db.calls == len(sql) == 0
        monkeypatch.setattr(settings, "FUTURIS_FRIDAY_SINGLE_OWNER_READS_ATTESTED", False)
        denied(503)
        monkeypatch.setattr(settings, "FUTURIS_FRIDAY_SINGLE_OWNER_READS_ATTESTED", True)
        monkeypatch.setattr(settings, "FUTURIS_FRIDAY_API_KEY", None)
        denied(503, {"X-API-Key": ADMIN_KEY})
        monkeypatch.setattr(settings, "FUTURIS_FRIDAY_API_KEY", "short")
        denied(503, {"X-API-Key": "short"})
        monkeypatch.setattr(settings, "FUTURIS_FRIDAY_API_KEY", ADMIN_KEY)
        denied(503, {"X-API-Key": ADMIN_KEY})
        monkeypatch.setattr(settings, "FUTURIS_FRIDAY_API_KEY", KEY)
        monkeypatch.setattr(settings, "INTELX_API_KEY", KEY)
        denied(503)
        monkeypatch.setattr(settings, "INTELX_API_KEY", None)
        denied(401, {"X-API-Key": ADMIN_KEY})
        denied(401, {})
        denied(401, {"Authorization": "Basic " + KEY})
        assert _call(fetch, suffix="?resolved_only=true").json()["selection"] == "latest_resolved_by_as_of"
        assert _call(fetch, headers={"Authorization": "Bearer " + KEY}).status_code == 200
        assert db.calls == len(sql) == 2


def test_ordinary_friday_auth_retains_existing_admin_fallback(monkeypatch):
    from futuris.api.routers.friday import verify_friday_auth
    with _fixture(monkeypatch):
        assert asyncio.run(verify_friday_auth(x_api_key=ADMIN_KEY, authorization=None)).principal_id == "principal_friday"
        monkeypatch.setattr(settings, "FUTURIS_FRIDAY_API_KEY", None)
        assert asyncio.run(verify_friday_auth(x_api_key=ADMIN_KEY, authorization=None)).principal_id == "principal_friday"


def test_latest_read_rejects_impossible_chronology_and_winkler(monkeypatch):
    cases = ("valid", "early_score", "future_score", "early_resolution",
             "future_resolution", "wrong_winkler", "invalid_nominal", "out_of_range")
    for case in cases:
        def seed(session):
            f = forecast(session, state="resolved")
            o = outcome(session, f, actual=5.0 if case == "out_of_range" else 0.0)
            s = score(session, f, o)
            if case == "early_score":
                s.scored_at = o.resolved_at - timedelta(seconds=1)
            elif case == "future_score":
                s.scored_at = datetime.now(timezone.utc) + timedelta(days=1)
            elif case == "early_resolution":
                o.resolved_at = f.as_of - timedelta(seconds=1)
                s.resolved_at = o.resolved_at
            elif case == "future_resolution":
                o.resolved_at = datetime.now(timezone.utc) + timedelta(days=1)
                s.resolved_at = o.resolved_at
                s.scored_at = o.resolved_at
            elif case == "wrong_winkler":
                s.winkler = 99.0
            elif case == "invalid_nominal":
                s.nominal_level = 1.0
            elif case == "out_of_range":
                s.interval_hit = False
                s.winkler = 24.0
        with _fixture(monkeypatch, seed) as (fetch, db, sql, _):
            response = _call(fetch, suffix="?resolved_only=true")
            assert response.status_code == 200, response.text
            body = response.json()
            assert db.calls == len(sql) == 1
            if case in {"valid", "out_of_range"}:
                assert body["evaluation"]["status"] == "recorded", case
                assert body["evaluation"]["nominal_level"] == 0.9
                assert body["evaluation"]["nominal_level_source"] == "fixture"
            else:
                assert body["evaluation"]["status"] == "inconsistent", case
                assert body["evaluation"]["winkler"] is None
                if case in {"early_resolution", "future_resolution"}:
                    assert body["resolution"]["status"] == "inconsistent"
