"""A real monthly connector observation must not become invented five-minute data."""

from datetime import datetime, timedelta, timezone

import httpx
import pytest

from futuris.connectors.base import Observation
from futuris.connectors.market_target import MarketTargetConnector
from futuris.core.pipeline import NormalizationInput, NormalizationStage
from futuris.features.normalize import InsufficientDataError


@pytest.mark.asyncio
async def test_fred_monthly_rows_are_rejected_by_fixed_grid_normalization(monkeypatch):
    target = "macro:UNRATE:unemployment_drift_90d"

    class NoFallback:
        async def fetch(self, *args, **kwargs):
            pytest.fail("a missing monthly result must not use fallback telemetry")

    async def fred_response(self, url, *, params):
        assert params["id"] == "UNRATE"
        return httpx.Response(200, text=(
            "observation_date,UNRATE\n"
            "2025-08-01,4.3\n2025-09-01,4.4\n2025-10-01,.\n"
            "2025-11-01,4.5\n2025-12-01,4.4\n"
        ), request=httpx.Request("GET", url))

    monkeypatch.setattr(httpx.AsyncClient, "get", fred_response)
    rows = await MarketTargetConnector(NoFallback()).fetch_for_target(
        target,
        datetime(2025, 8, 1, tzinfo=timezone.utc),
        datetime(2025, 12, 31, tzinfo=timezone.utc),
    )
    assert [row.observed_at.month for row in rows] == [8, 9, 11, 12]
    assert {row.source for row in rows} == {"fred:UNRATE"}
    with pytest.raises(InsufficientDataError, match="calendar-month forecasting"):
        await NormalizationStage().execute(NormalizationInput(observations=rows))


@pytest.mark.asyncio
async def test_native_five_minute_checkout_still_uses_fixed_grid():
    origin = datetime(2025, 12, 1, tzinfo=timezone.utc)
    rows = [
        Observation(
            observed_at=origin + timedelta(minutes=5 * i), source="nexus:checkout",
            series_id="service:checkout:capacity_exceedance_24h", value=100 + i, unit="rpm",
        )
        for i in range(12)
    ]
    result = await NormalizationStage().execute(NormalizationInput(observations=rows))
    assert result.grid_step_minutes == 5
    assert result.values == [float(100 + i) for i in range(12)]
    assert result.quality_report.coverage_percentage == 100


@pytest.mark.asyncio
@pytest.mark.parametrize("reply,expected_months", [
    (
        "2025-07-01,4.1\n2025-08-01,4.3\n2025-09-01,4.4\n2025-10-01,.\n"
        "2025-11-01,4.5\n2025-11-01,4.5\n2025-12-01,4.4\n2026-01-01,4.2\n",
        [8, 9, 11, 12],
    ),
    (
        "2025-08-01,4.3\n2025-09-01,4.4\n2025-11-01,4.5\n2026-01-01,4.2\n",
        [],
    ),
    (
        "2025-08-01,4.3\n2025-09-01,4.4\n2025-11-01,4.5\n2025-11-01,4.2\n2025-12-01,4.4\n",
        [],
    ),
])
async def test_fred_counts_only_unique_unambiguous_observations_in_requested_window(
    monkeypatch, reply, expected_months,
):
    class NoFallback:
        async def fetch(self, *args, **kwargs):
            pytest.fail("invalid FRED evidence must not use substitute telemetry")

    async def fred_response(self, url, *, params):
        assert params["cosd"] == "2025-08-01" and params["coed"] == "2025-12-31"
        return httpx.Response(200, text="observation_date,UNRATE\n" + reply,
                              request=httpx.Request("GET", url))

    monkeypatch.setattr(httpx.AsyncClient, "get", fred_response)
    rows = await MarketTargetConnector(NoFallback()).fetch_for_target(
        "macro:UNRATE:unemployment_drift_90d",
        datetime(2025, 8, 1, tzinfo=timezone.utc),
        datetime(2025, 12, 31, tzinfo=timezone.utc),
    )
    assert [row.observed_at.month for row in rows] == expected_months
