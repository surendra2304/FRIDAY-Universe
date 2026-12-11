"""Exercise actual Futuris scenario routes against a disposable stored forecast."""
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import httpx
import pytest
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from futuris.api.app import app
from futuris.core.enums import ConfidenceLevel, EvidenceClass, ForecastStatus
from futuris.core.schemas import Forecast
from futuris.infra.auth import AuthUser, require_analyst
from futuris.storage import db
from futuris.storage.models import Base, ScenarioModel
from futuris.storage.repositories import ForecastRepository


@pytest.mark.parametrize("case, expected", [
    ("missing_id", 404),
    ("bad_id", 422),
    ("conflicting_aliases", 422),
    ("wrong_target", 409),
    ("target_only", 200),
    ("refused_quick", 409),
    ("refused_latest", 409),
    ("measured_zero_control", 200),
    ("refused_run", 409),
    ("refused_compare", 409),
    ("valid_control", 200),
])
@pytest.mark.asyncio
async def test_scenarios_follow_exact_usable_baseline(tmp_path, monkeypatch, case, expected):
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path / 'scenario.db'}")
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    monkeypatch.setattr(db, "async_session_factory", sessions)
    monkeypatch.setitem(app.dependency_overrides, require_analyst, lambda: AuthUser(
        label="isolated-fixture", role="analyst",
    ))
    now = datetime.now(timezone.utc)

    def forecast(target, number, *, minutes, status=ForecastStatus.ACTIVE):
        as_of = now - timedelta(minutes=minutes)
        return Forecast(
            target=target, prediction=number, range_lower=number, range_upper=number,
            as_of=as_of, horizon=timedelta(days=1),
            expires_at=as_of + timedelta(days=1), review_at=as_of + timedelta(hours=6),
            confidence=ConfidenceLevel.LOW, model_version="controlled-fixture",
            evidence_class=EvidenceClass.DEMO, status=status,
        )

    desired = forecast("owned:desired", 100.0, minutes=3)
    unrelated = forecast("owned:unrelated", 400.0, minutes=2)
    refused = forecast("owned:unavailable", 0.0, minutes=1, status=ForecastStatus.INSUFFICIENT_DATA)
    actual_zero = forecast("owned:zero", 0.0, minutes=5)
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        async with sessions() as session:
            for row in (desired, unrelated, refused, actual_zero):
                await ForecastRepository(session).create(row)
            await session.commit()

        quick = {"assumption_overrides": {"demand": 1.5}}
        target_path = "/simulate"
        if case == "missing_id":
            quick["forecast_id"] = str(uuid4())
        elif case == "bad_id":
            quick["forecast_id"] = "not-a-uuid"
        elif case == "conflicting_aliases":
            quick.update(forecast_id=str(desired.forecast_id), base_forecast_id=str(unrelated.forecast_id))
        elif case == "wrong_target":
            quick.update(forecast_id=str(unrelated.forecast_id), target=desired.target)
        elif case == "target_only":
            quick["target"] = desired.target
        elif case == "refused_quick":
            quick["forecast_id"] = str(refused.forecast_id)
        elif case == "refused_latest":
            quick["target"] = refused.target
        elif case == "measured_zero_control":
            quick["target"] = actual_zero.target
        elif case == "valid_control":
            quick.update(forecast_id=str(desired.forecast_id), target=desired.target)
        else:
            target_path = f"/v1/forecasts/{refused.forecast_id}/scenarios"
            if case == "refused_compare":
                target_path += "/compare"
            quick = {"scenarios": [{
                "name": "owned fixture", "scenario_type": "stress",
                "assumption_overrides": {"demand": 1.5}, "rationale": "controlled fixture",
            }], "use_monte_carlo": False}
        transport = httpx.ASGITransport(app=app, raise_app_exceptions=False)
        async with httpx.AsyncClient(transport=transport, base_url="http://isolated") as client:
            response = await client.post(target_path, json=quick)
        assert response.status_code == expected, response.text
        if expected == 200:
            expected_base = actual_zero if case == "measured_zero_control" else desired
            assert response.json()["base_forecast_id"] == str(expected_base.forecast_id)
            assert response.json()["perturbed_prediction"] == expected_base.prediction * 1.5
        else:
            assert "perturbed_prediction" not in response.json()
            async with sessions() as session:
                count = await session.scalar(select(func.count()).select_from(ScenarioModel))
                assert count == 0
    finally:
        await engine.dispose()
