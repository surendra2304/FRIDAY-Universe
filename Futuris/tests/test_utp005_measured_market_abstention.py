"""UTP-005 regression: measured market forecasts and explicit abstention."""

from __future__ import annotations

from datetime import timedelta
from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException

from futuris.market_data.models import MarketDataResult, OHLCVBar


class FixtureBackbone:
    source = "market_data:fixture:BTC-USD"
    provider = "fixture"

    @classmethod
    def from_settings(cls):
        return cls()

    async def get_ohlcv(self, symbol, start, end, interval):
        bars = [
            OHLCVBar(
                symbol=symbol,
                provider_symbol="BTC-USD",
                timestamp=end - timedelta(hours=hour),
                open=100.0,
                high=101.0,
                low=99.0,
                close=100.0 + (200 - hour) * 0.05,
                provider=self.provider,
                source=self.source,
            )
            for hour in range(200, -1, -1)
        ]
        return MarketDataResult(
            status="ok",
            symbol=symbol,
            interval=interval,
            provider=self.provider,
            source=self.source,
            bars=bars,
            fetched_at=end,
        )


class SyntheticFixtureBackbone(FixtureBackbone):
    source = "synthetic:fixture:BTC-USD"
    provider = "synthetic_fixture"


@pytest.mark.asyncio
async def test_measured_forecast_exposes_matching_api_provenance(monkeypatch) -> None:
    from futuris.api.routers import market as market_module

    dispatch = AsyncMock(return_value=None)
    monkeypatch.setattr(market_module, "MarketDataBackbone", FixtureBackbone)
    monkeypatch.setattr(
        market_module.ecosystem_adapter,
        "dispatch_market_forecast_to_stratex",
        dispatch,
    )

    result = await market_module._generate_market_prediction(
        symbol="BTCUSDT",
        horizon_hours=24,
        include_intelx=False,
        include_calendar=False,
        include_inference=False,
        forecast_repo=None,
    )

    assert result.status == "OK"
    assert result.target == "market:crypto:BTCUSDT:volatility_24h"
    assert result.horizon_hours == 24
    assert result.unit == "annualized_volatility_fraction"
    assert result.volatility_forecast.horizon_hours == result.horizon_hours
    assert result.volatility_forecast.expected_volatility is not None

    provenance = result.observation_provenance
    assert provenance.status == "measured"
    assert provenance.source == "market_data:fixture:BTC-USD"
    assert provenance.provider == "fixture"
    assert provenance.interval == "1h"
    assert provenance.unit == "USD"
    assert provenance.sample_size == 201
    assert provenance.observed_at is not None
    dispatch.assert_awaited_once()


@pytest.mark.asyncio
async def test_synthetic_only_input_abstains_without_numeric_or_dispatch(monkeypatch) -> None:
    from futuris.api.routers import market as market_module

    dispatch = AsyncMock(return_value=None)
    monkeypatch.setattr(
        market_module, "MarketDataBackbone", SyntheticFixtureBackbone
    )
    monkeypatch.setattr(
        market_module.ecosystem_adapter,
        "dispatch_market_forecast_to_stratex",
        dispatch,
    )

    with pytest.raises(HTTPException) as caught:
        await market_module._generate_market_prediction(
            symbol="BTCUSDT",
            horizon_hours=24,
            include_intelx=False,
            include_calendar=False,
            include_inference=False,
            forecast_repo=None,
        )

    assert caught.value.status_code == 503
    detail = caught.value.detail
    assert detail["status"] == "abstained"
    assert detail["reason"] == "synthetic_input_not_eligible"
    assert detail["target"] == "market:crypto:BTCUSDT:volatility_24h"
    assert detail["horizon_hours"] == 24
    assert detail["unit"] == "annualized_volatility_fraction"
    assert detail["prediction"] is None
    assert detail["probability"] is None
    assert detail["observation_provenance"] == {
        "status": "synthetic_rejected",
        "source": "synthetic:fixture:BTC-USD",
        "provider": "synthetic_fixture",
        "observed_at": detail["observation_provenance"]["observed_at"],
        "sample_size": 201,
        "interval": "1h",
        "unit": "USD",
    }
    dispatch.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "field,value,reason",
    [
        ("timestamp", "future", "invalid_measured_market_data"),
        ("source", "synthetic:fixture:BTC-USD", "synthetic_input_not_eligible"),
        ("close", float("inf"), "invalid_measured_market_data"),
    ],
)
async def test_bad_bar_cannot_be_labeled_measured(monkeypatch, field, value, reason):
    from futuris.api.routers import market as market_module

    class BadBarBackbone(FixtureBackbone):
        async def get_ohlcv(self, symbol, start, end, interval):
            result = await super().get_ohlcv(symbol, start, end, interval)
            result.bars[-1] = result.bars[-1].model_copy(
                update={field: end + timedelta(hours=1) if value == "future" else value}
            )
            return result

    dispatch = AsyncMock(return_value=None)
    monkeypatch.setattr(market_module, "MarketDataBackbone", BadBarBackbone)
    monkeypatch.setattr(market_module.ecosystem_adapter, "dispatch_market_forecast_to_stratex", dispatch)
    with pytest.raises(HTTPException) as caught:
        await market_module._generate_market_prediction(
            symbol="BTCUSDT", horizon_hours=24, include_intelx=False,
            include_calendar=False, include_inference=False, forecast_repo=None,
        )
    assert caught.value.status_code == 503
    assert caught.value.detail["reason"] == reason
    assert caught.value.detail["prediction"] is None
    dispatch.assert_not_awaited()
