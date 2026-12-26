"""UTP-039: one persisted score per forecast after a replay (persistence only)."""
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from futuris.core.enums import ConfidenceLevel, EvidenceClass, ResolutionMethod
from futuris.core.schemas import Forecast, Outcome
from futuris.services.forecast_tracker import ForecastTracker
from futuris.storage.models import Base
from futuris.storage.repositories import ForecastRepository, OutcomeRepository
from futuris.storage.score_repository import ForecastScoreRepository

AS_OF = datetime(2026, 12, 1, tzinfo=UTC)


def _forecast(prediction):
    return Forecast(
        target="utp039:fixture", as_of=AS_OF, horizon=timedelta(hours=24),
        expires_at=AS_OF + timedelta(hours=24), prediction=prediction,
        range_lower=prediction - 10, range_upper=prediction + 10,
        probability=None, confidence=ConfidenceLevel.MEDIUM,
        model_version="utp039-fixture:v1", review_at=AS_OF + timedelta(hours=24),
        predictive_distribution={}, evidence_class=EvidenceClass.SYNTHETIC,
        evidence_source="utp039 fixture")


@pytest_asyncio.fixture
async def factory(tmp_path):
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp_path}/scores.db")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield async_sessionmaker(bind=engine, expire_on_commit=False)
    await engine.dispose()


@pytest.mark.asyncio
async def test_one_persisted_score_per_forecast_after_replay(factory):
    f1, f2, f3 = _forecast(100.0), _forecast(200.0), _forecast(300.0)
    async with factory() as s:
        for f, observed in [(f1, 105.0), (f2, 180.0)]:
            await ForecastRepository(s).create(f)
            await OutcomeRepository(s).record_outcome(Outcome(
                outcome_id=uuid4(), forecast_id=f.forecast_id,
                observed_value=observed, event_occurred=None,
                resolved_at=AS_OF + timedelta(hours=25),
                resolution_method=ResolutionMethod.AUTOMATIC,
                ambiguity_note=None, resolution_rule_version="utp039:v1"))
        await ForecastRepository(s).create(f3)
        await s.commit()
        first = await ForecastTracker(s).score_resolved()
        await s.commit()
    assert first["scored"] == 2 and first["considered"] == 2  # new writes

    async def readback():
        async with factory() as s:
            repo = ForecastScoreRepository(s)
            return ({str(r.forecast_id): r for r in await repo.list_scores()},
                    await repo.count_scores())

    rows, total = await readback()
    assert total == 2
    assert set(rows) == {str(f1.forecast_id), str(f2.forecast_id)}
    assert rows[str(f1.forecast_id)].abs_error == 5.0
    assert rows[str(f2.forecast_id)].abs_error == 20.0
    before = {k: (r.score_id, r.abs_error, r.winkler) for k, r in rows.items()}

    async with factory() as s:  # replay with reinitialized worker
        replay = await ForecastTracker(s).score_resolved()
        await s.commit()
    assert replay["scored"] == 0 and replay["considered"] == 0  # no new writes
    rows2, total2 = await readback()
    assert total2 == 2  # existing writes unchanged
    assert {k: (r.score_id, r.abs_error, r.winkler) for k, r in rows2.items()} == before
