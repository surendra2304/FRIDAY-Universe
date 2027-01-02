"""Stored calibration must use one literal target, never a prefix pool."""
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from uuid import uuid4

import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from futuris.api.app import app
from futuris.api.deps import get_outcome_repo
from futuris.api.routers.evaluation import get_calibration
from futuris.core.enums import ConfidenceLevel, EvidenceClass, ForecastStatus, ResolutionMethod
from futuris.core.schemas import Forecast, Outcome
from futuris.storage.models import Base
from futuris.storage.repositories import ForecastRepository, OutcomeRepository


@pytest.mark.asyncio
async def test_literal_target_calibration_filters_before_limit():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        async with factory() as session:
            forecasts, outcomes = ForecastRepository(session), OutcomeRepository(session)
            as_of = datetime(2026, 1, 1, tzinfo=UTC)
            end = as_of + timedelta(days=1)
            for i, (target, p, actual) in enumerate([
                ("target:a:sibling", 0.15, False),
                ("targetXb", 0.2, False),
                ("target:other", 0.3, False),
                ("target:a", 0.8, True),
                ("target_b", 0.9, True),
                ("target%", 0.6, True),
            ]):
                f = Forecast(target=target, as_of=as_of, horizon=end-as_of, expires_at=end,
                             prediction=10, range_lower=5, range_upper=15, probability=p,
                             confidence=ConfidenceLevel.MEDIUM, model_version="synthetic@test",
                             review_at=end, status=ForecastStatus.ACTIVE,
                             evidence_class=EvidenceClass.SYNTHETIC)
                await forecasts.create(f)
                await outcomes.record_outcome(Outcome(
                    outcome_id=uuid4(), forecast_id=f.forecast_id, observed_value=10,
                    event_occurred=actual, resolved_at=end+timedelta(hours=i+1),
                    resolution_method=ResolutionMethod.AUTOMATIC,
                    resolution_rule_version="test:literal-target"))
            await session.commit()
            pairs = await outcomes.list_resolved_with_forecasts(target="target:a", limit=1)
            assert [f.target for f, _ in pairs] == ["target:a"]
            legacy = await outcomes.list_resolved_with_forecasts(target_prefix="target:a", limit=1)
            assert [f.target for f, _ in legacy] == ["target:a:sibling"]
            with pytest.raises(ValueError):
                await outcomes.list_resolved_with_forecasts(target="target:a", target_prefix="target")
            app.dependency_overrides[get_outcome_repo] = lambda: outcomes
            try:
                async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app),
                                             base_url="http://testserver") as client:
                    for target in ("target:a", "target_b", "target%"):
                        resp = await client.get("/v1/evaluation/calibration", params={"target": target})
                        assert resp.status_code == 200, resp.text
                        body = resp.json()
                        assert body["target"] == target
                        assert body["sample_count"] == sum(body["bin_counts"]) == 1
                        assert sum(body["observed_frequencies"]) == 1
                    resp = await client.get("/v1/evaluation/calibration", params={"target": "target"})
                    body = resp.json()
                    assert body["sample_count"] == 0
                    assert body["data_freshness"] == "insufficient_data"
                    assert body["bin_counts"] == []
            finally:
                app.dependency_overrides.pop(get_outcome_repo, None)
    finally:
        await engine.dispose()


@pytest.mark.asyncio
async def test_calibration_rejects_malformed_and_mismatched_pairs():
    class FixtureRepo:
        async def list_resolved_with_forecasts(self, *, target, limit):
            assert target == "target:literal" and limit == 5000
            return [(SimpleNamespace(target=name, probability=p),
                     SimpleNamespace(event_occurred=event))
                    for name, p, event in [
                        ("target:literal", 0.8, True),
                        ("target:literal", float("nan"), True),
                        ("target:literal", float("inf"), False),
                        ("target:literal", -0.2, False),
                        ("target:literal", 1.2, False),
                        ("target:literal", True, True),
                        ("target:literal", 0.5, "false"),
                        ("target:literal", 0.5, None),
                        ("target:literal:sibling", 0.8, True),
                    ]]

    result = await get_calibration(None, "target:literal", FixtureRepo())
    assert result.sample_count == sum(result.bin_counts) == 1
    assert sum(result.observed_frequencies) == 1


def test_huge_probability_guard():
    from futuris.api.routers.evaluation import _finite_probability
    assert _finite_probability(10**400) is False
    assert _finite_probability(0.5) is True
