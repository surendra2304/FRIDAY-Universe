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
        nominal_level=0.9, nominal_level_source="adapter_default", observed_value=value,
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
    from weakref import WeakSet
    monkeypatch.setattr(latest_forecast, "_inflight", None)
    monkeypatch.setattr(latest_forecast, "_inflight_selection", None)
    monkeypatch.setattr(latest_forecast, "_inflight_started", 0.0)
    monkeypatch.setattr(latest_forecast, "_detached_inflight", None)
    monkeypatch.setattr(latest_forecast, "_abandoned_reads", WeakSet())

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
    # Freeze the read clock in the fixture's genuine active horizon.
    monkeypatch.setattr(latest_forecast, "_now_utc", lambda: NOW + timedelta(hours=5))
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
        assert body["forecast"]["horizon_status"] == "within_horizon"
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
                assert body["evaluation"]["nominal_level_source"] == "adapter_default"
            else:
                assert body["evaluation"]["status"] == "inconsistent", case
                assert body["evaluation"]["winkler"] is None
                if case in {"early_resolution", "future_resolution"}:
                    assert body["resolution"]["status"] == "inconsistent"


def test_actual_score_producer_and_latest_read_require_exact_nominal_provenance(monkeypatch):
    from futuris.services.forecast_tracker import score_forecast
    from futuris.storage.repositories import ForecastRepository, OutcomeRepository
    cases = ("valid", "forged_level_source", "forged_source", "unlabelled_evidence",
             "invalid_method", "empty_rule", "empty_human_outcome", "ambiguous_numeric")
    for case in cases:
        def seed(session):
            f = forecast(session, state="resolved", evidence=None if case == "unlabelled_evidence" else "synthetic")
            f.predictive_distribution = {"p10": f.range_lower, "p90": f.range_upper}
            o = outcome(session, f, actual=2.0)
            # The real producer determines interval level and source. No model
            # or provider is called, and the read itself is only one SELECT.
            produced = score_forecast(ForecastRepository(session)._to_domain(f),
                                      OutcomeRepository(session)._to_domain(o),
                                      scored_at=NOW + timedelta(hours=31))
            assert produced is not None
            assert produced.nominal_level == 0.8
            assert produced.nominal_level_source == "predictive_distribution:p10/p90"
            s = produced.to_model()
            session.add(s)
            session.flush()
            if case == "forged_level_source":
                # For an in-range outcome Winkler is identical across levels:
                # arithmetic agreement alone cannot prove source provenance.
                s.nominal_level = 0.9
                s.nominal_level_source = "predictive_distribution:p5/p95"
            elif case == "forged_source":
                s.nominal_level_source = "unverifiable"
            elif case == "invalid_method":
                o.resolution_method = "unverified-legacy-method"
            elif case == "empty_rule":
                o.resolution_rule_version = " "
            elif case == "empty_human_outcome":
                o.observed_value = None
                o.event_occurred = None
            elif case == "ambiguous_numeric":
                o.resolution_method = "ambiguous"
            return str(f.forecast_id), str(s.score_id)
        with _fixture(monkeypatch, seed) as (fetch, db, sql, ids):
            response = _call(fetch)
            assert response.status_code == 200, response.text
            assert db.calls == len(sql) == 1
            assert sql[0].lstrip().upper().startswith("SELECT")
            body = response.json()
            assert body["forecast"]["forecast_id"] == ids[0]
            assert body["prediction_is_not_authorization"] is True and body["executable_commands"] == []
            if case == "valid":
                assert body["evaluation"]["status"] == "recorded"
                assert body["evaluation"]["score_id"] == ids[1]
                assert body["evaluation"]["nominal_level"] == 0.8
                assert body["evaluation"]["nominal_level_source"] == "predictive_distribution:p10/p90"
            else:
                assert body["evaluation"]["status"] == "inconsistent", case
                assert body["evaluation"]["score_id"] is None
                assert body["evaluation"]["nominal_level"] is None
                if case in {"invalid_method", "empty_rule", "empty_human_outcome"}:
                    assert body["resolution"]["status"] == "inconsistent", case


def test_stale_owner_read_can_recover_on_one_replacement_without_cancel(monkeypatch):
    monkeypatch.setattr(latest_forecast, "_READ_TIMEOUT_SECONDS", 0.01)
    monkeypatch.setattr(latest_forecast, "_READ_MAX_AGE_SECONDS", 0.02)
    def seed(session):
        prior = forecast(session, state="resolved")
        outcome(session, prior)
        current = forecast(session, age=1)
        return str(prior.forecast_id), str(current.forecast_id)
    with _fixture(monkeypatch, seed, delay=True) as (fetch, db, sql, ids):
        async def scenario():
            db.release = asyncio.Event()
            first = await fetch()
            assert first.status_code == 503 and db.calls == 1 and db.closed == 0
            await asyncio.sleep(0.03)
            # Storage recovers for new sessions while the old checkout remains stuck.
            db.delay = False
            fresh = await fetch(suffix="?resolved_only=true")
            assert fresh.status_code == 200
            assert fresh.json()["forecast"]["forecast_id"] == ids[0]
            assert db.calls == 2 and db.closed == 1 and len(sql) == 1 and not db.cancelled
            assert latest_forecast._detached_inflight is not None
            db.release.set()
            await asyncio.sleep(0.02)
            assert db.closed == 2 and len(sql) == 2 and not db.cancelled
            current = await fetch()
            assert current.status_code == 200 and current.json()["forecast"]["forecast_id"] == ids[1]
            assert db.calls == 3
        asyncio.run(scenario())


def test_two_stalled_owner_reads_remain_unavailable_without_retry_storm(monkeypatch):
    monkeypatch.setattr(latest_forecast, "_READ_TIMEOUT_SECONDS", 0.01)
    monkeypatch.setattr(latest_forecast, "_READ_MAX_AGE_SECONDS", 0.02)
    with _fixture(monkeypatch, delay=True) as (fetch, db, sql, _):
        async def scenario():
            db.release = asyncio.Event()
            first = await fetch()
            assert first.status_code == 503
            await asyncio.sleep(0.03)
            second = await fetch(suffix="?resolved_only=true")
            assert second.status_code == 503
            assert db.calls == 2 and db.closed == 0
            await asyncio.sleep(0.03)
            responses = await asyncio.gather(*[
                fetch(suffix="?resolved_only=true" if i % 2 else "") for i in range(6)
            ])
            assert all(item.status_code == 503 for item in responses)
            assert db.calls == 2 and not db.cancelled and sql == []
            db.release.set()
            await asyncio.sleep(0.02)
            assert db.closed == 2 and len(sql) == 2 and not db.cancelled
            db.delay = False
            recovered = await fetch()
            assert recovered.status_code == 200 and db.calls == 3
        asyncio.run(scenario())


def test_pure_latest_response_normalizes_utc_wire_timestamps_and_score_identity():
    """Synthetic row only: no database or forecast execution is needed."""
    ident = uuid4()
    issued = NOW
    expiry = NOW + timedelta(hours=2)
    resolved = NOW + timedelta(hours=1)
    scored = NOW + timedelta(hours=1, minutes=5)
    current = NOW + timedelta(hours=3)
    for zone in (None, timezone(timedelta(hours=5, minutes=30))):
        def storage_stamp(value):
            return value.replace(tzinfo=None) if zone is None else value.astimezone(zone)
        row = {
            "forecast_id": ident, "target": "fixture", "as_of": storage_stamp(issued),
            "expires_at": storage_stamp(expiry), "horizon": timedelta(hours=2),
            "prediction": 2.0, "range_lower": 1.0, "range_upper": 4.0, "probability": 0.2,
            "confidence": "low", "model_version": "fixture", "status": "resolved",
            "evidence_class": "synthetic", "evidence_source": "offline fixture", "predictive_distribution": None,
            "outcome_id": uuid4(), "outcome_forecast_id": ident, "resolved_at": storage_stamp(resolved),
            "observed_value": 3.0, "event_occurred": True, "resolution_method": "human",
            "resolution_rule_version": "fixture", "score_id": uuid4(), "score_forecast_id": ident,
            "score_target": "fixture", "score_model_version": "fixture", "score_as_of": issued,
            "score_prediction": 2.0, "score_range_lower": 1.0, "score_range_upper": 4.0,
            "score_horizon_seconds": 7200.0, "score_expires_at": expiry, "score_confidence": "low",
            "score_observed_value": 3.0, "score_resolved_at": resolved, "scored_at": storage_stamp(scored),
            "abs_error": 1.0, "signed_error": 1.0, "pct_error": 100.0/3.0, "interval_hit": True,
            "interval_width": 3.0, "winkler": 3.0, "nominal_level": 0.9,
            "nominal_level_source": "adapter_default", "score_evidence_class": "synthetic",
        }
        result = latest_forecast._response(row, False, now=current)
        assert result.forecast.data_status == "recorded"
        assert result.resolution.status == result.evaluation.status == "recorded"
        assert result.forecast.as_of == issued and result.forecast.as_of.tzinfo == timezone.utc
        assert result.forecast.expires_at == expiry and result.forecast.expires_at.tzinfo == timezone.utc
        assert result.resolution.resolved_at == resolved and result.resolution.resolved_at.tzinfo == timezone.utc
        assert result.evaluation.scored_at == scored and result.evaluation.scored_at.tzinfo == timezone.utc
        wire = result.model_dump(mode="json")
        assert all(wire[section][field].endswith(("Z", "+00:00")) for section,field in (
            ("forecast","as_of"),("forecast","expires_at"),("resolution","resolved_at"),("evaluation","scored_at")))
        bad = dict(row, scored_at=storage_stamp(current+timedelta(hours=1)))
        assert latest_forecast._response(bad, False, now=current).evaluation.status == "inconsistent"


def test_latest_forecast_horizon_matches_expiry_and_withholds_inconsistent_score(monkeypatch):
    cases = ("consistent", "horizon_short", "horizon_long", "expiry_short", "expiry_long")
    for case in cases:
        def seed(session):
            f = forecast(session, state="resolved")
            o = outcome(session, f, actual=2.0)
            s = score(session, f, o)
            # Mutate both forecast and the score's copied timing consistently;
            # matching stored copies cannot establish an impossible horizon.
            if case in {"horizon_short", "horizon_long"}:
                f.horizon = timedelta(hours=1 if case == "horizon_short" else 48)
                s.horizon_seconds = f.horizon.total_seconds()
            elif case in {"expiry_short", "expiry_long"}:
                f.expires_at = f.as_of + timedelta(hours=1 if case == "expiry_short" else 48)
                s.expires_at = f.expires_at
            return str(f.forecast_id)
        with _fixture(monkeypatch, seed) as (fetch, db, sql, ident):
            response = _call(fetch)
            assert response.status_code == 200, response.text
            body = response.json()
            assert body["forecast"]["forecast_id"] == ident
            assert body["prediction_is_not_authorization"] is True
            assert body["executable_commands"] == []
            assert db.calls == len(sql) == 1 and sql[0].lstrip().upper().startswith("SELECT")
            if case == "consistent":
                assert body["forecast"]["data_status"] == "recorded"
                assert body["evaluation"]["status"] == "recorded"
            else:
                assert body["forecast"]["data_status"] == "inconsistent", case
                assert body["evaluation"]["status"] == "inconsistent", case
                assert body["evaluation"]["score_id"] is None
                assert body["evaluation"]["abs_error"] is None


def test_latest_stored_horizon_freshness_is_separate_from_lifecycle(monkeypatch):
    cases = (
        ("active", 23.99, "within_horizon", "recorded", "pending"),
        ("active", 24, "past_horizon", "recorded", "unresolved"),
        ("active", 25, "past_horizon", "recorded", "unresolved"),
        ("expired", 23, "inconsistent", "inconsistent", "inconsistent"),
        ("expired", 24, "past_horizon", "recorded", "unresolved"),
        ("expired", 25, "past_horizon", "recorded", "unresolved"),
        ("resolved", 14, "within_horizon", "recorded", "recorded"),
        ("resolved", 32, "past_horizon", "recorded", "recorded"),
    )
    for state, hour, horizon_status, data_status, resolution_status in cases:
        def seed(session):
            f = forecast(session, state=state)
            if state == "resolved":
                o = outcome(session, f, actual=2.0, event_occurred=True)
                if hour < 24:
                    o.resolved_at = NOW + timedelta(hours=12)
                recorded = score(session, f, o)
                if hour < 24:
                    recorded.scored_at = NOW + timedelta(hours=13)
            return str(f.forecast_id)
        monkeypatch.setattr(latest_forecast, "_now_utc", lambda: NOW + timedelta(hours=hour))
        with _fixture(monkeypatch, seed) as (fetch, db, sql, ident):
            response = _call(fetch)
            assert response.status_code == 200, response.text
            body = response.json()
            assert body["status"] == "found"
            assert body["forecast"]["forecast_id"] == ident
            assert body["forecast"]["status"] == state  # do not rewrite persisted lifecycle
            assert body["forecast"]["horizon_status"] == horizon_status
            assert body["forecast"]["data_status"] == data_status
            assert body["resolution"]["status"] == resolution_status
            if state == "active" and hour >= 24:
                assert "horizon ended" in body["resolution"]["reason"]
                assert body["resolution"]["outcome_id"] is None
            if state == "resolved":
                assert body["evaluation"]["status"] == "recorded"
                assert body["evaluation"]["score_id"] is not None
            else:
                assert body["evaluation"]["status"] == "not_evaluated"
                assert body["evaluation"]["score_id"] is None
            assert body["prediction_is_not_authorization"] is True
            assert body["executable_commands"] == []
            assert db.calls == len(sql) == 1 and sql[0].lstrip().upper().startswith("SELECT")



def test_latest_read_known_resolution_rule_must_apply_to_target(monkeypatch):
    # TASK-FUT-043: a capacity rule once produced outcomes for the fleet
    # demand target. Matching IDs, timestamps and numeric score copies do
    # not establish that those outcomes represent the requested quantity.
    capacity = "service:gateway:capacity_exceedance_24h"
    fleet = "friday:fleet:forecast_demand_24h"
    topic = "vyralx:trends:topic_volume_24h"
    cases = (
        (capacity, "rule:capacity_exceedance:v1.0", True),
        (fleet, "rule:fleet_forecast_demand:v1.1", True),
        (topic, "rule:intelx_topic_volume:v1.0", True),
        (fleet, "rule:capacity_exceedance:v1.0", False),
        (capacity, "rule:fleet_forecast_demand:v1.1", False),
        (fleet, "rule:intelx_topic_volume:v1.0", False),
        ("fixture:manual", "fixture-human-rule", True),
    )
    monkeypatch.setattr(latest_forecast, "_now_utc", lambda: NOW + timedelta(hours=32))
    for target, rule, valid in cases:
        def seed(session):
            f = forecast(session, state="resolved")
            f.target = target
            o = outcome(session, f, actual=3.0, event_occurred=True)
            o.resolution_rule_version = rule
            o.resolution_method = "human" if rule.startswith("fixture") else "automatic"
            s = score(session, f, o)
            return str(f.forecast_id), str(o.outcome_id), str(s.score_id)
        with _fixture(monkeypatch, seed) as (fetch, db, sql, ids):
            response = _call(fetch)
            assert response.status_code == 200, response.text
            body = response.json()
            assert body["forecast"]["forecast_id"] == ids[0]
            assert body["forecast"]["data_status"] == "recorded"
            expected = "recorded" if valid else "inconsistent"
            assert body["resolution"]["status"] == expected, (target, rule)
            assert body["evaluation"]["status"] == expected, (target, rule)
            if valid:
                assert body["resolution"]["outcome_id"] == ids[1]
                assert body["evaluation"]["score_id"] == ids[2]
            else:
                assert body["resolution"]["outcome_id"] is None
                assert body["resolution"]["observed_value"] is None
                assert body["evaluation"]["score_id"] is None
                assert body["evaluation"]["abs_error"] is None
            assert body["prediction_is_not_authorization"] is True
            assert body["executable_commands"] == []
            assert db.calls == len(sql) == 1 and sql[0].lstrip().upper().startswith("SELECT")



def test_latest_read_winkler_requires_matching_finite_percentile_bounds(monkeypatch):
    # The original score fixture's in-range outcome makes the arithmetic
    # agree at every nominal level, so interval-source evidence is the
    # deciding factor. All data stays in the existing isolated fixture.
    cases = (
        (None, .9, "adapter_default", True),
        ({"p50": 2}, .9, "adapter_default", True),
        ({"p5": 0, "p95": 4}, .9, "predictive_distribution:p5/p95", True),
        ({"p10": 0, "p90": 4}, .8, "predictive_distribution:p10/p90", True),
        ({"p25": 0, "p75": 4}, .5, "predictive_distribution:p25/p75", True),
        ({"p5": -1, "p95": 5, "p10": 0, "p90": 4}, .8, "predictive_distribution:p10/p90", True),
        ({"p10": 1, "p90": 3}, .8, "predictive_distribution:p10/p90", False),
        ({"p5": 0, "p95": 4, "p10": 0, "p90": 4}, .9, "predictive_distribution:p5/p95", False),
        ({"p5": 0}, .9, "adapter_default", False),
        ({"p5": 4, "p95": 0}, .9, "predictive_distribution:p5/p95", False),
        ({"p5": None, "p95": 4}, .9, "predictive_distribution:p5/p95", False),
        ({"p5": "0", "p95": 4}, .9, "predictive_distribution:p5/p95", False),
    )
    monkeypatch.setattr(latest_forecast, "_now_utc", lambda: NOW + timedelta(hours=32))
    for distribution, nominal, nominal_source, valid in cases:
        def seed(session):
            f = forecast(session, state="resolved")
            f.predictive_distribution = distribution
            o = outcome(session, f, actual=3.0)
            s = score(session, f, o)
            s.nominal_level = nominal
            s.nominal_level_source = nominal_source
            return str(f.forecast_id), str(s.score_id)
        with _fixture(monkeypatch, seed) as (fetch, db, sql, ids):
            response = _call(fetch, suffix="?resolved_only=true")
            assert response.status_code == 200, response.text
            body = response.json()
            assert body["forecast"]["forecast_id"] == ids[0]
            assert body["resolution"]["status"] == "recorded"
            assert body["evaluation"]["status"] == ("recorded" if valid else "inconsistent")
            if valid:
                assert body["evaluation"]["score_id"] == ids[1]
                assert body["evaluation"]["nominal_level"] == nominal
                assert body["evaluation"]["nominal_level_source"] == nominal_source
                assert body["evaluation"]["winkler"] == 4.0
            else:
                assert body["evaluation"]["score_id"] is None
                assert body["evaluation"]["nominal_level"] is None
                assert body["evaluation"]["winkler"] is None
            assert body["prediction_is_not_authorization"] is True
            assert body["executable_commands"] == []
            assert db.calls == len(sql) == 1 and sql[0].lstrip().upper().startswith("SELECT")


def test_joined_owner_waiter_never_receives_result_past_original_read_age(monkeypatch):
    """Real owner route: a recent HTTP waiter cannot refresh an old SELECT."""
    for completion_age, expected_status in ((14.5, 200), (15.0, 503), (16.0, 503)):
        ticks = {"value": 100.0}
        # Inject the module clock, not asyncio's own scheduling clock.
        monkeypatch.setattr(latest_forecast, "time", SimpleNamespace(monotonic=lambda: ticks["value"]))
        monkeypatch.setattr(latest_forecast, "_READ_MAX_AGE_SECONDS", 15.0)
        monkeypatch.setattr(latest_forecast, "_READ_TIMEOUT_SECONDS", 0.05)
        def seed(session):
            return str(forecast(session).forecast_id)
        with _fixture(monkeypatch, seed, delay=True) as (fetch, db, sql, ident):
            async def scenario():
                db.release = asyncio.Event()
                entered = asyncio.Event()
                callbacks = []
                real_wait = asyncio.wait
                async def observe_wait(tasks, *, timeout):
                    callbacks.append(tasks)
                    if len(callbacks) == 2:
                        entered.set()
                    return await real_wait(tasks, timeout=timeout)
                # Preserve real task creation, cancellation and waiting while
                # observing exactly when the second owner waiter joined.
                monkeypatch.setattr(latest_forecast, "asyncio", SimpleNamespace(
                    create_task=asyncio.create_task, get_running_loop=asyncio.get_running_loop,
                    wait=observe_wait))
                first = await fetch()
                assert first.status_code == 503 and db.calls == 1 and db.closed == 0
                ticks["value"] = 114.0
                second = asyncio.create_task(fetch())
                await asyncio.wait_for(entered.wait(), timeout=1)
                assert db.calls == 1 and callbacks[0] == callbacks[1]
                ticks["value"] = 100.0 + completion_age
                db.release.set()
                response = await second
                assert response.status_code == expected_status, response.text
                assert db.calls == db.closed == len(sql) == 1 and not db.cancelled
                assert sql[0].lstrip().upper().startswith("SELECT")
                if expected_status == 200:
                    assert response.json()["forecast"]["forecast_id"] == ident
                else:
                    assert response.json()["detail"]["code"] == "storage_unavailable"
                    assert response.json()["detail"]["forecast_created"] is False
                    assert ident not in response.text
                # Recovery creates a fresh SELECT; stale completion did not
                # become a cache entry or a retry/generation request.
                db.delay = False
                recovered = await fetch()
                assert recovered.status_code == 200
                assert recovered.json()["forecast"]["forecast_id"] == ident
                assert db.calls == db.closed == len(sql) == 2 and not db.cancelled
            asyncio.run(scenario())
