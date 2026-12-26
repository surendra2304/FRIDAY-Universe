"""UTP-039 probe: one persisted score per forecast after a replay.

Disposable file-backed score store; two resolved + one unresolved.
Persistence only — no accuracy claim. Run from Futuris/.
"""
import asyncio, sys, tempfile
from datetime import UTC, datetime, timedelta
from uuid import uuid4

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from futuris.core.enums import ConfidenceLevel, EvidenceClass, ResolutionMethod
from futuris.core.schemas import Forecast, Outcome
from futuris.services.forecast_tracker import ForecastTracker
from futuris.storage.models import Base
from futuris.storage.repositories import ForecastRepository, OutcomeRepository
from futuris.storage.score_repository import ForecastScoreRepository

AS_OF = datetime(2026, 12, 1, tzinfo=UTC)
RESULTS = []
def check(name, ok, detail=""):
    RESULTS.append(bool(ok)); print(("PASS " if ok else "FAIL ") + name + (f" :: {detail}" if detail else ""))

def forecast(prediction):
    return Forecast(target="utp039:fixture", as_of=AS_OF, horizon=timedelta(hours=24),
                    expires_at=AS_OF + timedelta(hours=24), prediction=prediction,
                    range_lower=prediction - 10, range_upper=prediction + 10,
                    probability=None, confidence=ConfidenceLevel.MEDIUM,
                    model_version="utp039-fixture:v1", review_at=AS_OF + timedelta(hours=24),
                    predictive_distribution={}, evidence_class=EvidenceClass.SYNTHETIC,
                    evidence_source="utp039 fixture")

async def main():
    tmp = tempfile.mkdtemp(prefix="utp039_")
    engine = create_async_engine(f"sqlite+aiosqlite:///{tmp}/scores.db")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(bind=engine, expire_on_commit=False)

    f1, f2, f3 = forecast(100.0), forecast(200.0), forecast(300.0)
    async with factory() as s:
        for f, observed in [(f1, 105.0), (f2, 180.0)]:
            await ForecastRepository(s).create(f)
            await OutcomeRepository(s).record_outcome(Outcome(
                outcome_id=uuid4(), forecast_id=f.forecast_id, observed_value=observed,
                event_occurred=None, resolved_at=AS_OF + timedelta(hours=25),
                resolution_method=ResolutionMethod.AUTOMATIC, ambiguity_note=None,
                resolution_rule_version="utp039:v1"))
        await ForecastRepository(s).create(f3)  # unresolved: no outcome
        await s.commit()
        first = await ForecastTracker(s).score_resolved()
        await s.commit()
    print("first sweep:", first)
    check("first sweep: 2 new writes", first["scored"] == 2 and first["considered"] == 2)

    async def readback():
        async with factory() as s:
            repo = ForecastScoreRepository(s)
            rows = {str(r.forecast_id): r for r in await repo.list_scores()}
            return rows, await repo.count_scores()

    rows, total = await readback()  # fresh session
    check("fresh session: exactly one score per resolved forecast",
          total == 2 and set(rows) == {str(f1.forecast_id), str(f2.forecast_id)}, f"total={total}")
    check("unresolved forecast has no score", str(f3.forecast_id) not in rows)
    check("score values match fixture outcomes",
          rows[str(f1.forecast_id)].observed_value == 105.0 and rows[str(f1.forecast_id)].abs_error == 5.0
          and rows[str(f2.forecast_id)].observed_value == 180.0 and rows[str(f2.forecast_id)].abs_error == 20.0)
    before = {k: (r.score_id, r.abs_error, r.winkler) for k, r in rows.items()}

    # Replay after reinitializing the worker against the same store.
    async with factory() as s:
        replay = await ForecastTracker(s).score_resolved()
        await s.commit()
    print("replay sweep:", replay, "existing writes: 2, new writes:", replay["scored"])
    check("replay: zero new writes, nothing reconsidered",
          replay["scored"] == 0 and replay["considered"] == 0)
    rows2, total2 = await readback()
    after = {k: (r.score_id, r.abs_error, r.winkler) for k, r in rows2.items()}
    check("replay: same two score rows, identical ids/values (no duplicates/conflicts)",
          total2 == 2 and after == before)
    await engine.dispose()
    print(f"\n{sum(RESULTS)}/{len(RESULTS)} PASS")
    return 0 if all(RESULTS) else 1

sys.exit(asyncio.run(main()))
