"""TASK-REL-067 §5 — Futuris /health capability-contract tests.

REL-004 §2.2: /health returns the capability report with a derived status
and HTTP 503 whenever a required capability is not ``ok``. The forecasting
capability is measured by a bounded, local GARCH model probe.
"""

import json

import pytest
from httpx import ASGITransport, AsyncClient

from futuris.api.app import app

_CAPABILITY_STATES = {"ok", "degraded", "unavailable", "unknown"}


def test_production_synthetic_telemetry_downgrades_forecasting(monkeypatch):
    from futuris.api.app import _apply_production_input_status
    from futuris.infra.config import settings

    monkeypatch.setattr(settings, "APP_ENV", "production")
    monkeypatch.setattr(settings, "FUTURIS_TELEMETRY_SOURCE", "synthetic")
    cap = _apply_production_input_status(
        {"state": "ok", "evidence": "local model fit passed"},
        "2026-12-08T00:00:00+00:00",
    )
    assert cap["state"] == "degraded"
    assert cap["detail"] == "SYNTHETIC_SOURCE_DISABLED"
    assert "configured general telemetry source is synthetic" in cap["evidence"]
    assert "targets without a dedicated verified source are unavailable" in cap["evidence"]


def test_production_synthetic_with_verified_real_source_is_ok(monkeypatch):
    from futuris.api.app import _apply_production_input_status
    from futuris.infra.config import settings

    monkeypatch.setattr(settings, "APP_ENV", "production")
    monkeypatch.setattr(settings, "FUTURIS_TELEMETRY_SOURCE", "synthetic")
    cap = _apply_production_input_status(
        {"state": "ok", "evidence": "local model fit passed"},
        "2026-12-08T00:00:00+00:00",
        real_source_probe={
            "ok": True,
            "evidence": "live market-data probe returned 6 real daily bars for SPY via yahoo_chart",
        },
    )
    assert cap["state"] == "ok"
    assert cap["detail"] == "REAL_SOURCE_VERIFIED"
    assert "6 real daily bars" in cap["evidence"]
    assert "synthetic general telemetry stays disabled" in cap["evidence"]
    assert "remain unavailable" in cap["evidence"]


def test_production_remote_telemetry_source_stays_unknown_without_live_probe(monkeypatch):
    from futuris.api.app import _apply_production_input_status
    from futuris.infra.config import settings

    monkeypatch.setattr(settings, "APP_ENV", "production")
    monkeypatch.setattr(settings, "FUTURIS_TELEMETRY_SOURCE", "vyralx")
    cap = _apply_production_input_status(
        {"state": "ok", "evidence": "local model fit passed"},
        "2026-12-08T00:00:00+00:00",
    )
    assert cap["state"] == "unknown"
    assert cap["detail"] == "LIVE_INPUTS_UNVERIFIED"
    assert "has no live data probe" in cap["evidence"]


def test_nonproduction_model_probe_keeps_existing_result(monkeypatch):
    from futuris.api.app import _apply_production_input_status
    from futuris.infra.config import settings

    monkeypatch.setattr(settings, "APP_ENV", "dev")
    monkeypatch.setattr(settings, "FUTURIS_TELEMETRY_SOURCE", "synthetic")
    original = {"state": "ok", "detail": "LOCAL_MODEL_PROBE_OK"}
    assert _apply_production_input_status(original, "2026-12-08T00:00:00+00:00") is original


@pytest.mark.asyncio
async def test_health_reports_capability_contract_when_storage_ready(health_storage):
    """Storage ready and a finite local-model forecast make /health healthy."""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "futuris"
    assert data["agent"] == "futuris"
    assert data["evidence_class"] == "capability_report"
    assert "observed_at" in data
    assert "version" in data

    caps = data["capabilities"]
    assert set(caps) == {"storage", "forecasting"}
    assert caps["storage"]["state"] == "ok"
    assert "checked_at" in caps["storage"]
    assert caps["forecasting"]["state"] == "ok"
    assert caps["forecasting"]["detail"] == "LOCAL_MODEL_PROBE_OK"
    assert "checked_at" in caps["forecasting"]
    assert "4 deterministic points" in caps["forecasting"]["evidence"]
    assert "1 finite forecast" in caps["forecasting"]["evidence"]

    deps = data["dependencies"]
    assert set(deps) == {"database"}
    assert deps["database"]["state"] == "ok"

    # Closed state vocabulary (§2.2 rule 4) — nothing free-text as a state.
    for cap in caps.values():
        assert cap["state"] in _CAPABILITY_STATES
    for dep in deps.values():
        assert dep["state"] in _CAPABILITY_STATES

    # The legacy storage block stays (additive change) and still says ready.
    assert data["storage"]["ready"] is True


async def _real_source_probe_failed(_checked_at):
    return {"ok": False, "evidence": "live market-data probe returned no real bars"}


async def _real_source_probe_ok(_checked_at):
    return {
        "ok": True,
        "evidence": "live market-data probe returned 6 real daily bars for SPY via yahoo_chart",
    }


@pytest.mark.asyncio
async def test_production_synthetic_input_makes_health_degraded(
    health_storage, monkeypatch
):
    from futuris.infra.config import settings

    monkeypatch.setattr(settings, "APP_ENV", "production")
    monkeypatch.setattr(settings, "FUTURIS_TELEMETRY_SOURCE", "synthetic")
    monkeypatch.setattr("futuris.api.app._probe_production_real_source", _real_source_probe_failed)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.get("/health")
    data = response.json()
    assert response.status_code == 503
    assert data["status"] == "degraded"
    assert data["capabilities"]["forecasting"]["state"] == "degraded"
    assert (
        data["capabilities"]["forecasting"]["detail"]
        == "SYNTHETIC_SOURCE_DISABLED"
    )


@pytest.mark.asyncio
async def test_production_synthetic_input_is_healthy_with_verified_real_source(
    health_storage, monkeypatch
):
    from futuris.infra.config import settings

    monkeypatch.setattr(settings, "APP_ENV", "production")
    monkeypatch.setattr(settings, "FUTURIS_TELEMETRY_SOURCE", "synthetic")
    monkeypatch.setattr("futuris.api.app._probe_production_real_source", _real_source_probe_ok)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.get("/health")
    data = response.json()
    assert response.status_code == 200
    assert data["status"] == "ok"
    assert data["capabilities"]["forecasting"]["state"] == "ok"
    assert data["capabilities"]["forecasting"]["detail"] == "REAL_SOURCE_VERIFIED"
    assert "6 real daily bars" in data["capabilities"]["forecasting"]["evidence"]


@pytest.mark.asyncio
async def test_health_storage_not_ready_is_unavailable_503(tmp_path, monkeypatch):
    """No schema: storage + database unavailable, SCHEMA_INCOMPLETE, 503."""
    from sqlalchemy.ext.asyncio import create_async_engine

    from futuris.storage import db as storage_db
    from futuris.storage.db import install_sqlite_pragmas

    empty = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'uninitialised.db'}")
    install_sqlite_pragmas(empty)
    monkeypatch.setattr(storage_db, "engine", empty)
    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://testserver") as client:
            response = await client.get("/health")
        assert response.status_code == 503
        data = response.json()
        assert data["status"] == "degraded"
        assert data["capabilities"]["storage"]["state"] == "unavailable"
        assert data["capabilities"]["storage"]["detail"] == "SCHEMA_INCOMPLETE"
        assert data["capabilities"]["storage"]["evidence"], "evidence must name what is missing"
        assert data["dependencies"]["database"]["state"] == "unavailable"
        assert data["dependencies"]["database"]["detail"] == "SCHEMA_INCOMPLETE"
        # Forecasting is independently probed even when storage is unavailable.
        assert data["capabilities"]["forecasting"]["state"] == "ok"
        assert data["capabilities"]["forecasting"]["detail"] == "LOCAL_MODEL_PROBE_OK"
    finally:
        await empty.dispose()


def test_forecasting_probe_marks_non_finite_model_output_unavailable(monkeypatch):
    """A model that returns NaN must never be reported as a healthy capability."""
    from futuris.api.app import _probe_forecasting_capability

    class NonFinitePrediction:
        point_forecast = [float("nan")]

    class NonFiniteModel:
        def fit(self, *_args, **_kwargs):
            return self

        def predict(self, **_kwargs):
            return NonFinitePrediction()

    monkeypatch.setattr(
        "futuris.models.volatility_forecaster.GARCHVolatilityModelAdapter", NonFiniteModel
    )
    cap = _probe_forecasting_capability("2026-12-08T00:00:00+00:00")
    assert cap["state"] == "unavailable"
    assert cap["detail"] == "FORECAST_PROBE_FAILED"
    assert "ValueError" in cap["evidence"]


@pytest.mark.asyncio
async def test_health_database_unreachable_carries_no_raw_exception_text(monkeypatch):
    """Connect failure: DATABASE_UNREACHABLE, and no raw text (DSN) leaks.

    The payload keeps only the exception type name; the full message stays
    server-side in the log (§2.2 rule 8 / criterion 5).
    """

    async def _unreachable():
        return {
            "ready": False,
            "expected": 12,
            "present": 0,
            "missing": ["forecasts"],
            "error": "OperationalError",
        }

    monkeypatch.setattr("futuris.storage.db.verify_schema", _unreachable)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        response = await client.get("/health")
    assert response.status_code == 503
    data = response.json()
    assert data["capabilities"]["storage"]["detail"] == "DATABASE_UNREACHABLE"
    assert data["dependencies"]["database"]["detail"] == "DATABASE_UNREACHABLE"
    assert data["storage"]["error"] == "OperationalError"
    raw = json.dumps(data)
    assert "://" not in raw, "no DSN or URL may appear in a health payload"
    assert "password" not in raw.lower()
    assert "oracle+oracledb" not in raw


@pytest.mark.asyncio
async def test_ready_codes_unchanged(health_storage, tmp_path, monkeypatch):
    """Criterion 6: /ready behaviour is unchanged — 200 ready / 503 not_ready."""
    from sqlalchemy.ext.asyncio import create_async_engine

    from futuris.storage import db as storage_db
    from futuris.storage.db import install_sqlite_pragmas

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        ready = await client.get("/ready")
    assert ready.status_code == 200
    assert ready.json()["status"] == "ready"

    empty = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'uninitialised.db'}")
    install_sqlite_pragmas(empty)
    monkeypatch.setattr(storage_db, "engine", empty)
    try:
        async with AsyncClient(transport=transport, base_url="http://testserver") as client:
            not_ready = await client.get("/ready")
        assert not_ready.status_code == 503
        assert not_ready.json()["status"] == "not_ready"
    finally:
        await empty.dispose()
