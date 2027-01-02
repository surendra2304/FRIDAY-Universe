"""UTP-039: one persisted score per forecast after a replay (Futuris).

Disposable file-backed score store, two resolved numeric forecast
fixtures and one unresolved forecast. A scoring cycle runs, scores are
read back in a fresh session, then the worker is reinitialised against
the same store and the cycle replays with the same IDs.

Pass bar: each resolved forecast ID maps to exactly one persisted score
whose outcome matches the fixture, the unresolved ID maps to none,
after replay the IDs and score values match the first result, and new
versus existing writes are reported separately. Persistence is reported
separately from forecast skill: a successful scoring job is not proof
of accuracy.
"""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from futuris.core.enums import ConfidenceLevel, EvidenceClass, ResolutionMethod
from futuris.core.schemas import Forecast, Outcome
from futuris.services.forecast_tracker import ForecastTracker
from futuris.storage.models import Base, ForecastScoreModel
from futuris.storage.repositories import ForecastRepository, OutcomeRepository
from futuris.storage.score_repository import ForecastScoreRepository

AS_OF = datetime(2026, 12, 1, 0, 0, tzinfo=UTC)


def _forecast(prediction: float) -> Forecast:
    return Forecast(
        target="utp039:fixture:price_24h",
        as_of=AS_OF,
        horizon=timedelta(hours=24),
        expires_at=AS_OF + timedelta(hours=24),
        prediction=prediction,
        range_lower=prediction - 10.0,
        range_upper=prediction + 10.0,
        probability=None,
        confidence=ConfidenceLevel.MEDIUM,
        model_version="utp039-fixture@v1",
        review_at=AS_OF + timedelta(hours=24),
        predictive_distribution={"p5": prediction - 10.0, "p95": prediction + 10.0},
        evidence_class=EvidenceClass.LIVE,
        evidence_source="utp039 test fixture",
    )


def _outcome(forecast: Forecast, observed: float) -> Outcome:
    return Outcome(
        outcome_id=uuid4(),
        forecast_id=forecast.forecast_id,
        observed_value=observed,
        event_occurred=None,
        resolved_at=AS_OF + timedelta(hours=25),
        resolution_method=ResolutionMethod.AUTOMATIC,
        ambiguity_note=None,
        resolution_rule_version="utp039-test:v1",
    )


def _session_factory(db_path):
    engine = create_async_engine(f"sqlite+aiosqlite:///{db_path}", echo=False)
    return engine, async_sessionmaker(
        bind=engine, class_=AsyncSession, expire_on_commit=False
    )


async def _seed_and_score(db_path, resolved, unresolved):
    """Seed fixtures and run one scoring cycle in a fresh worker."""
    engine, factory = _session_factory(db_path)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with factory() as session:
        for forecast, observed in resolved:
            await ForecastRepository(session).create(forecast)
            await OutcomeRepository(session).record_outcome(
                _outcome(forecast, observed)
            )
        await ForecastRepository(session).create(unresolved)
        await session.commit()
    async with factory() as session:
        result = await ForecastTracker(session).score_resolved()
        await session.commit()
    await engine.dispose()
    return result


async def _read_back(db_path, forecast_ids):
    """Read scores in a fresh session: {forecast_id: [score rows]}."""
    engine, factory = _session_factory(db_path)
    async with factory() as session:
        rows = {}
        for forecast_id in forecast_ids:
            stmt = select(ForecastScoreModel).where(
                ForecastScoreModel.forecast_id == forecast_id
            )
            rows[forecast_id] = list((await session.execute(stmt)).scalars().all())
        total = int(
            (
                await session.execute(
                    select(func.count(ForecastScoreModel.score_id))
                )
            ).scalar_one()
        )
        report = await ForecastTracker(session).calibration_report()
    await engine.dispose()
    return rows, total, report


@pytest.mark.asyncio
async def test_one_persisted_score_per_forecast_after_replay(tmp_path) -> None:
    db_path = tmp_path / "utp039_scores.db"
    resolved = [(_forecast(100.0), 95.0), (_forecast(200.0), 230.0)]
    unresolved = _forecast(300.0)
    ids = [f.forecast_id for f, _ in resolved] + [unresolved.forecast_id]

    first = await _seed_and_score(db_path, resolved, unresolved)
    assert first["considered"] == 2
    assert first["new_writes"] == 2
    assert first["existing_writes"] == 0
    assert first["concurrent_writes"] == 0
    assert first["total_after"] == 2

    rows, total, _ = await _read_back(db_path, ids)
    assert total == 2
    first_values = {}
    for forecast, observed in resolved:
        scores = rows[forecast.forecast_id]
        assert len(scores) == 1
        assert scores[0].observed_value == pytest.approx(observed)
        assert scores[0].signed_error == pytest.approx(
            observed - forecast.prediction
        )
        first_values[forecast.forecast_id] = (
            scores[0].score_id,
            scores[0].observed_value,
            scores[0].signed_error,
            scores[0].winkler,
        )
    assert rows[unresolved.forecast_id] == []

    # Replay: reinitialise the worker against the same store, same IDs.
    engine, factory = _session_factory(db_path)
    async with factory() as session:
        replay = await ForecastTracker(session).score_resolved()
        await session.commit()
    await engine.dispose()
    assert replay["considered"] == 0
    assert replay["new_writes"] == 0
    assert replay["existing_writes"] == 2
    assert replay["concurrent_writes"] == 0
    assert replay["total_after"] == 2

    rows, total, report = await _read_back(db_path, ids)
    assert total == 2
    for forecast, _ in resolved:
        scores = rows[forecast.forecast_id]
        assert len(scores) == 1
        assert (
            scores[0].score_id,
            scores[0].observed_value,
            scores[0].signed_error,
            scores[0].winkler,
        ) == first_values[forecast.forecast_id]
    assert rows[unresolved.forecast_id] == []

    # Persistence is not skill: two persisted scores are far below the
    # minimum sample, so the report must not claim accuracy.
    assert report["status"] == "insufficient_data"
    assert report["n_scored"] == 2


@pytest.mark.asyncio
async def test_score_read_back_by_forecast_id(tmp_path) -> None:
    db_path = tmp_path / "utp039_readback.db"
    resolved = [(_forecast(100.0), 100.0), (_forecast(50.0), 40.0)]
    unresolved = _forecast(10.0)
    await _seed_and_score(db_path, resolved, unresolved)

    engine, factory = _session_factory(db_path)
    async with factory() as session:
        repo = ForecastScoreRepository(session)
        for forecast, observed in resolved:
            row = await repo.get_for_forecast(forecast.forecast_id)
            assert row is not None
            assert row.observed_value == pytest.approx(observed)
        assert await repo.get_for_forecast(unresolved.forecast_id) is None
        assert await repo.count_scores() == 2
    await engine.dispose()


@pytest.mark.asyncio
async def test_m16_limit_validated(tmp_path) -> None:
    engine, factory = _session_factory(tmp_path / "limit.db")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with factory() as session:
        with pytest.raises(ValueError):
            await ForecastTracker(session).score_resolved(limit=-1)
    await engine.dispose()


@pytest.mark.asyncio
async def test_m16_calibration_min_samples_validated(tmp_path) -> None:
    engine, factory = _session_factory(tmp_path / "min_samples.db")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with factory() as session:
        with pytest.raises(ValueError):
            await ForecastTracker(session).calibration_report(min_samples=0)
    await engine.dispose()


@pytest.mark.asyncio
async def test_concurrent_writes_accounting_sums() -> None:
    """Rows inserted by another sweep mid-run are neither new nor
    existing for this run; they surface as concurrent_writes so
    existing + new + concurrent == total_after always."""

    class _Savepoint:
        async def __aenter__(self):
            return None

        async def __aexit__(self, *exc):
            return False

    class _Session:
        def begin_nested(self):
            return _Savepoint()

    class _Repo:
        def __init__(self, counts):
            self._counts = iter(counts)

        async def count_scores(self):
            return next(self._counts)

        async def list_unscored_resolved(self, limit):
            forecast = _forecast(100.0)
            return [(forecast, _outcome(forecast, 95.0))]

        async def record_score(self, model):
            return None

        async def count_event_only_resolved(self):
            return 0

    # Verdict scenario: 2 existing, 1 new here, 3 concurrent, total 6.
    tracker = ForecastTracker.__new__(ForecastTracker)
    tracker.session = _Session()
    tracker.score_repo = _Repo([2, 6])
    result = await tracker.score_resolved()
    assert result["existing_writes"] == 2
    assert result["new_writes"] == 1
    assert result["concurrent_writes"] == 3
    assert result["total_after"] == 6
    assert (
        result["existing_writes"]
        + result["new_writes"]
        + result["concurrent_writes"]
        == result["total_after"]
    )

    # Net removal during the sweep: identity still sums (signed).
    tracker.score_repo = _Repo([5, 5])
    result = await tracker.score_resolved()
    assert result["concurrent_writes"] == -1
    assert (
        result["existing_writes"]
        + result["new_writes"]
        + result["concurrent_writes"]
        == result["total_after"]
    )


def test_m16_hostile_observed_and_secret_target_never_scored() -> None:
    from futuris.services.forecast_tracker import score_forecast

    forecast = _forecast(100.0)
    for observed in [float("nan"), float("inf"), True, "95", 10 ** 400]:
        outcome = _outcome(forecast, 95.0)
        outcome.observed_value = observed
        assert score_forecast(forecast, outcome) is None
    secret = "sk-" + "A" * 24
    forecast.target = secret
    assert score_forecast(forecast, _outcome(forecast, 95.0)) is None


def test_muse11_residual_target_variants():
    from futuris.services.forecast_tracker import score_forecast
    for bad in ("akia123", "aiza123"):
        forecast = _forecast(100.0)
        object.__setattr__(forecast, "target", bad)
        assert score_forecast(forecast, _outcome(forecast, 105.0)) is None
    forecast = _forecast(100.0)
    object.__setattr__(forecast, "target", "secretary-1")
    assert score_forecast(forecast, _outcome(forecast, 105.0)) is not None
