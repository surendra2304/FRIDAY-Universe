"""Actual async repos/tracker and re-opened disposable SQL score evidence."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import socket
import tempfile
import unittest
from unittest.mock import patch

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine

from futuris.core.enums import ConfidenceLevel, EvidenceClass, ResolutionMethod
from futuris.core.schemas import Forecast, Outcome
from futuris.services.forecast_tracker import ForecastTracker
from futuris.storage.models import Base
from futuris.storage.repositories import ForecastRepository, OutcomeRepository
from futuris.storage.score_repository import ForecastScoreRepository


START = datetime(2026, 12, 10, tzinfo=timezone.utc)
END = START + timedelta(hours=24)


def sample(name):
    return Forecast(target=f"owned-fixture:{name}", as_of=START, horizon=END-START, expires_at=END,
                    prediction=100.0, range_lower=90.0, range_upper=110.0, confidence=ConfidenceLevel.LOW,
                    review_at=END, model_version="owned-offline-fixture", evidence_class=EvidenceClass.DEMO,
                    evidence_source="owned synthetic staging control")


class OfflineScoreReceiptReopen(unittest.IsolatedAsyncioTestCase):
    async def test_numeric_score_survives_reopen_without_duplication(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(
            socket.socket, "connect", side_effect=AssertionError("offline stage")
        ):
            uri = f"sqlite+aiosqlite:///{(Path(temp) / 'owned-scores.db').as_posix()}"
            numeric, event_only, unobserved = (sample(s) for s in ("observed", "event-only", "pending"))
            engine = create_async_engine(uri)
            try:
                async with engine.begin() as conn:
                    await conn.run_sync(Base.metadata.create_all)
                async with AsyncSession(engine) as db:
                    for forecast in (numeric, event_only, unobserved):
                        await ForecastRepository(db).create(forecast)
                    for forecast, value in ((numeric, 98.0), (event_only, None)):
                        await OutcomeRepository(db).record_outcome(Outcome(
                            forecast_id=forecast.forecast_id, observed_value=value,
                            event_occurred=None if value is not None else False,
                            resolved_at=END + timedelta(hours=1), resolution_method=ResolutionMethod.AUTOMATIC,
                            resolution_rule_version="fixture-only-v1",
                        ))
                    await db.commit()
                async with AsyncSession(engine) as db:
                    first = await ForecastTracker(db).score_resolved()
                    self.assertEqual(first["considered"], 1)
                    self.assertEqual(first["scored"], 1)
                    self.assertEqual(first["event_only_resolved"], 1)
                    await db.commit()
            finally:
                await engine.dispose()

            engine = create_async_engine(uri)
            try:
                async with AsyncSession(engine) as db:
                    replay = await ForecastTracker(db).score_resolved()
                    self.assertEqual(replay["scored"], 0)
                    self.assertEqual(replay["event_only_resolved"], 1)
                    repo = ForecastScoreRepository(db)
                    self.assertEqual(await repo.count_scores(), 1)
                    accepted = await repo.get_for_forecast(numeric.forecast_id)
                    self.assertIsNotNone(accepted)
                    self.assertEqual((accepted.observed_value, accepted.abs_error, accepted.evidence_class),
                                     (98.0, 2.0, "demo"))
                    self.assertIsNone(await repo.get_for_forecast(event_only.forecast_id))
                    self.assertIsNone(await repo.get_for_forecast(unobserved.forecast_id))
                    live = await ForecastTracker(db).calibration_report(evidence_class="live")
                    self.assertEqual(live["n_scored"], 0)
                    self.assertEqual(live["status"], "insufficient_data")
            finally:
                await engine.dispose()
