"""Futuris provider refresh publishes IntelX-sourced advisories to Memora."""

from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone

import pytest

os.environ.setdefault("DATABASE_URL", "oracle+oracledb://mock:mock@localhost:1521/FREE")

from futuris.core.enums import ConfidenceLevel, ForecastStatus  # noqa: E402
from futuris.core.schemas import Forecast  # noqa: E402
from futuris.infra.scheduler import (  # noqa: E402
    ForecastScheduler,
    _latest_intelx_correlations,
)

UTC = timezone.utc


class _Result:
    def __init__(self, payloads):
        self._payloads = payloads

    def scalars(self):
        return self

    def all(self):
        return self._payloads


class _Session:
    def __init__(self, payloads):
        self._payloads = payloads

    async def execute(self, _query):
        return _Result(self._payloads)


def _forecast(target: str, status: ForecastStatus = ForecastStatus.ACTIVE) -> Forecast:
    from uuid import uuid4

    now = datetime.now(UTC)
    return Forecast(
        forecast_id=uuid4(),
        target=target,
        as_of=now,
        horizon=timedelta(hours=24),
        expires_at=now + timedelta(hours=24),
        review_at=now + timedelta(hours=6),
        prediction=3.0,
        range_lower=1.0,
        range_upper=5.0,
        probability=None,
        confidence=ConfidenceLevel.LOW,
        drivers=[],
        evidence=[],
        assumptions=[],
        model_version="test",
        status=status,
    )


async def test_latest_correlations_maps_category_and_latest_overall():
    payloads = [
        {"correlation_id": "corr-new-world", "relevance": {"category": "world_events"}},
        {"correlation_id": "corr-new-macro", "relevance": {"category": "macro_economics"}},
        {"correlation_id": "corr-old-macro", "relevance": {"category": "macro_economics"}},
        {"correlation_id": "", "relevance": {"category": "ai_tech"}},
    ]
    by_category, latest = await _latest_intelx_correlations(_Session(payloads))
    assert latest == "corr-new-world"
    assert by_category["macro_economics"] == "corr-new-macro"
    assert by_category["world_events"] == "corr-new-world"
    assert "ai_tech" not in by_category


async def test_provider_refresh_publishes_active_intelx_advisory_with_correlation(monkeypatch):
    import futuris.core.universe_forecasting as uf
    import futuris.integrations.memora_forecast_publisher as publisher

    payloads = [
        {"correlation_id": "corr-macro-1", "relevance": {"category": "macro_economics"}},
        {"correlation_id": "corr-world-1", "relevance": {"category": "world_events"}},
    ]
    fake_session = _Session(payloads)

    async def fake_generate(target, context=None, session=None, **_kw):
        if target == "intelx:signals:macro_economics_volume_24h":
            return _forecast(target)
        if target == "intelx:signals:world_events_volume_24h":
            return _forecast(target, ForecastStatus.INSUFFICIENT_DATA)
        return _forecast(target, ForecastStatus.INSUFFICIENT_DATA)

    published = []

    async def fake_publish(forecast, confidence, *, correlation_id=None, **_kw):
        published.append((forecast.target, str(forecast.forecast_id), confidence, correlation_id))
        return "memora-event-123"

    monkeypatch.setattr(uf, "generate_universe_forecast", fake_generate)
    monkeypatch.setattr(publisher, "publish_forecast_advisory", fake_publish)

    class _Repo:
        session = fake_session

    scheduler = ForecastScheduler(forecast_repo=_Repo())
    refreshed = await scheduler.universe_provider_refresh_job()

    assert any(f.target == "intelx:signals:macro_economics_volume_24h" for f in refreshed)
    assert published == [
        (
            "intelx:signals:macro_economics_volume_24h",
            published[0][1],
            0.5,
            "corr-macro-1",
        )
    ]
