"""UTP-039 probe: one persisted score per forecast after a replay.

Disposable file-backed score store, two resolved numeric fixtures and
one unresolved forecast. No live Futuris, no network.
Run from Futuris/ with PYTHONPATH=.
"""
import asyncio
import sys
import tempfile
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from futuris.core.enums import ConfidenceLevel, EvidenceClass, ResolutionMethod
from futuris.core.schemas import Forecast, Outcome
from futuris.services.forecast_tracker import ForecastTracker
from futuris.storage.models import Base
from futuris.storage.repositories import ForecastRepository, OutcomeRepository
from futuris.storage.score_repository import ForecastScoreRepository

AS_OF = datetime(2026, 12, 1, 0, 0, tzinfo=UTC)
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))


def forecast(prediction):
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
        evidence_source="utp039 probe fixture",
    )


def outcome(f, observed):
    return Outcome(
        outcome_id=uuid4(),
        forecast_id=f.forecast_id,
        observed_value=observed,
        event_occurred=None,
        resolved_at=AS_OF + timedelta(hours=25),
        resolution_method=ResolutionMethod.AUTOMATIC,
        ambiguity_note=None,
        resolution_rule_version="utp039-probe:v1",
    )


async def main():
    db = Path(tempfile.mkdtemp(prefix="utp039-")) / "scores.db"
    resolved = [(forecast(100.0), 95.0), (forecast(200.0), 230.0)]
    unresolved = forecast(300.0)

    def factory():
        engine = create_async_engine(f"sqlite+aiosqlite:///{db}", echo=False)
        return engine, async_sessionmaker(
            bind=engine, class_=AsyncSession, expire_on_commit=False
        )

    engine, make = factory()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with make() as session:
        for f, observed in resolved:
            await ForecastRepository(session).create(f)
            await OutcomeRepository(session).record_outcome(outcome(f, observed))
        await ForecastRepository(session).create(unresolved)
        await session.commit()
    async with make() as session:
        first = await ForecastTracker(session).score_resolved()
        await session.commit()
    await engine.dispose()
    check("first cycle new_writes == 2", first.get("new_writes") == 2, str(first))
    check("first cycle existing_writes == 0", first.get("existing_writes") == 0)
    check("first cycle total_after == 2", first.get("total_after") == 2)
    check(
        "first cycle accounting sums (existing+new+concurrent==total)",
        first.get("existing_writes", -1)
        + first.get("new_writes", -1)
        + first.get("concurrent_writes", -1)
        == first.get("total_after"),
        str(first),
    )

    async def read_back():
        engine, make = factory()
        async with make() as session:
            repo = ForecastScoreRepository(session)
            rows = {
                f.forecast_id: await repo.get_for_forecast(f.forecast_id)
                for f, _ in resolved
            }
            rows[unresolved.forecast_id] = await repo.get_for_forecast(
                unresolved.forecast_id
            )
            total = await repo.count_scores()
            report = await ForecastTracker(session).calibration_report()
        await engine.dispose()
        return rows, total, report

    rows, total, _ = await read_back()
    check("fresh-session read-back total == 2", total == 2, f"total={total}")
    values = {}
    for f, observed in resolved:
        row = rows[f.forecast_id]
        check(
            f"resolved {f.prediction} one score, outcome matches",
            row is not None and row.observed_value == observed,
        )
        values[f.forecast_id] = (row.score_id, row.observed_value, row.winkler)
    check("unresolved maps to no score", rows[unresolved.forecast_id] is None)

    # Replay after reinitialising the worker against the same store.
    engine, make = factory()
    async with make() as session:
        replay = await ForecastTracker(session).score_resolved()
        await session.commit()
    await engine.dispose()
    check("replay new_writes == 0", replay.get("new_writes") == 0, str(replay))
    check("replay existing_writes == 2", replay.get("existing_writes") == 2)
    check("replay total_after == 2", replay.get("total_after") == 2)
    check(
        "replay accounting sums (existing+new+concurrent==total)",
        replay.get("existing_writes", -1)
        + replay.get("new_writes", -1)
        + replay.get("concurrent_writes", -1)
        == replay.get("total_after"),
        str(replay),
    )

    rows, total, report = await read_back()
    check("after replay total still == 2", total == 2)
    for f, _ in resolved:
        row = rows[f.forecast_id]
        check(
            f"after replay {f.prediction} same single score",
            row is not None
            and (row.score_id, row.observed_value, row.winkler)
            == values[f.forecast_id],
        )
    check("after replay unresolved still none", rows[unresolved.forecast_id] is None)
    check(
        "persistence is not skill (insufficient_data)",
        report["status"] == "insufficient_data" and report["n_scored"] == 2,
        str(report["status"]),
    )
    print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
    return 0 if all(RESULTS) else 1


sys.exit(asyncio.run(main()))
