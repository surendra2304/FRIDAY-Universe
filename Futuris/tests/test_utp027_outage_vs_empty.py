"""UTP-027: tell an upstream outage from a genuinely empty window.

A quiet window (IntelX intake alive, scored category absent) is a
measured zero with complete coverage. An outage window (intake stamps
stop days ago) must end at the ingestion watermark with incomplete
coverage and the forecast must abstain -- never zero-fill the outage
into fresh measured zeros, and never replace an unavailable watermark
with the current time.
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone

# futuris.infra.config validates the database backend at import time;
# same mock-Oracle DSN pattern as test_fut013. Set before futuris imports.
os.environ.setdefault(
    "DATABASE_URL", "oracle+oracledb://mock:mock@localhost:1521/MOCK"
)

from futuris.core.enums import ForecastStatus  # noqa: E402
from futuris.core.series_providers import (  # noqa: E402
    CoveredSeries,
    bucket_observed_daily_counts,
)
from futuris.core.universe_forecasting import generate_universe_forecast  # noqa: E402

UTC = timezone.utc
NOW = datetime(2026, 12, 24, 12, 0, tzinfo=UTC)
YESTERDAY = (NOW - timedelta(days=1)).date()
PROVIDER_TARGET = "intelx:research:finding_volume_24h"


def test_quiet_window_is_measured_zero_with_complete_coverage():
    global_stamps = [NOW - timedelta(days=i, hours=3) for i in range(40)]
    series = bucket_observed_daily_counts(
        [], days=28, now=NOW, observed_since=global_stamps
    )
    assert series[-1][0] == YESTERDAY
    assert all(value == 0.0 for _, value in series)
    assert series.coverage_complete is True
    assert series.coverage_through == series[-1][0]
    assert series.ingestion_watermark == max(global_stamps)


def test_outage_window_ends_at_watermark_with_incomplete_coverage():
    outage_stamps = [NOW - timedelta(days=10 + i, hours=3) for i in range(30)]
    series = bucket_observed_daily_counts(
        outage_stamps[::3], days=28, now=NOW, observed_since=outage_stamps
    )
    assert series[-1][0] == max(outage_stamps).date()
    assert series.coverage_complete is False
    assert series.coverage_through == series[-1][0]
    # The watermark is preserved, never replaced by the current time.
    assert series.ingestion_watermark == max(outage_stamps)
    assert any(value > 0 for _, value in series)


def test_unavailable_watermark_is_not_fabricated():
    series = bucket_observed_daily_counts([], days=28, now=NOW, observed_since=[])
    assert series == []
    assert series.ingestion_watermark is None
    assert series.coverage_complete is False


def _covered_fetcher(*, complete: bool, values: list[float]):
    async def fetch(_session, *, days, now):
        end = now.date() - timedelta(days=1 if complete else 11)
        points = [
            (end - timedelta(days=len(values) - 1 - i), float(v))
            for i, v in enumerate(values)
        ]
        watermark = datetime(end.year, end.month, end.day, 9, tzinfo=UTC)
        if complete:
            watermark = now - timedelta(hours=3)
        return CoveredSeries(
            points,
            ingestion_watermark=watermark,
            coverage_through=end,
            coverage_complete=complete,
        )

    return fetch


async def test_quiet_window_forecast_reports_measured_zero():
    forecast = await generate_universe_forecast(
        PROVIDER_TARGET,
        session=None,
        skip_intelx=True,
        series_fetcher=_covered_fetcher(complete=True, values=[0.0] * 28),
    )
    assert forecast.status is ForecastStatus.ACTIVE
    assert forecast.prediction == 0.0
    assert forecast.model_metadata["measured_zero"] is True
    assert forecast.model_metadata["coverage_status"] == "complete"
    assert (
        forecast.model_metadata["coverage_through"]
        == forecast.model_metadata["series_end"]
    )
    assert forecast.model_metadata["ingestion_watermark"] is not None


async def test_outage_window_forecast_abstains_incomplete_coverage():
    calls = []

    def selector(*args, **kwargs):
        calls.append(1)
        raise AssertionError("an outage window must be refused before any fit")

    forecast = await generate_universe_forecast(
        PROVIDER_TARGET,
        session=None,
        skip_intelx=True,
        selector=selector,
        series_fetcher=_covered_fetcher(
            complete=False, values=[1.0, 2.0] * 14
        ),
    )
    assert forecast.status is ForecastStatus.INSUFFICIENT_DATA
    assert "incomplete coverage" in forecast.model_metadata["error"]
    assert forecast.model_metadata["coverage_status"] == "incomplete"
    assert (
        forecast.model_metadata["coverage_through"]
        == forecast.model_metadata["series_end"]
    )
    assert (
        forecast.model_metadata["coverage_through"]
        < forecast.model_metadata["expected_coverage_through"]
    )
    assert calls == []


async def test_all_zero_without_coverage_proof_still_refuses():
    async def fetch(_session, *, days, now):
        end = now.date() - timedelta(days=1)
        return [(end - timedelta(days=27 - i), 0.0) for i in range(28)]

    forecast = await generate_universe_forecast(
        PROVIDER_TARGET,
        session=None,
        skip_intelx=True,
        series_fetcher=fetch,
    )
    assert forecast.status is ForecastStatus.INSUFFICIENT_DATA
    assert "no observed events" in forecast.model_metadata["error"]
    assert forecast.model_metadata["coverage_status"] == "unknown"
    assert forecast.model_metadata["ingestion_watermark"] is None


def test_future_watermark_and_bad_days_are_incomplete() -> None:
    """UTP-027 regression: future stamps / bad days never prove coverage."""
    from futuris.core.series_providers import bucket_observed_daily_counts

    now = datetime(2026, 12, 24, 8, 0, tzinfo=UTC)
    future = bucket_observed_daily_counts(
        [now + timedelta(days=2)], days=28, now=now
    )
    assert list(future) == []
    assert future.coverage_complete is False
    for bad_days in (0, -1, True, "28"):
        result = bucket_observed_daily_counts(
            [now - timedelta(days=1)], days=bad_days, now=now
        )
        assert list(result) == []
        assert result.coverage_complete is False
