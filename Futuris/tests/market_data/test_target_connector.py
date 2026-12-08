"""Target-aware market observations preserve metric meaning and provenance."""

import math
from datetime import UTC, datetime, timedelta

import pytest

from futuris.connectors.base import BaseConnector, Observation
from futuris.connectors.market_target import MarketTargetConnector, _market_target
from futuris.connectors.provenance import resolve_provenance
from futuris.core.enums import EvidenceClass
from futuris.core.pipeline import IngestionInput, IngestionStage
from futuris.market_data.models import MarketDataResult, OHLCVBar

START = datetime(2026, 1, 1, tzinfo=UTC)
END = START + timedelta(days=8)


class _Fallback(BaseConnector):
    def __init__(self):
        self.calls = []

    async def fetch(self, start, end):
        self.calls.append((start, end))
        return [Observation(
            observed_at=start, source="telemetry:synthetic", series_id="fallback",
            value=1.0, unit="count",
        )]


class _Backbone:
    def __init__(self, status="ok", count=8):
        self.status = status
        self.count = count
        self.calls = []

    async def get_ohlcv(self, symbol, start, end, interval="1d"):
        self.calls.append((symbol, start, end, interval))
        bars = []
        for index in range(self.count):
            at = START + timedelta(days=index)
            price = 100.0 * (1.01 ** index)
            bars.append(OHLCVBar(
                symbol=symbol, provider_symbol="BTC-USD", timestamp=at,
                open=price, high=price, low=price, close=price, volume=1,
                provider="yahoo_chart", source="market_data:yahoo_chart:BTC-USD",
            ))
        return MarketDataResult(
            status=self.status, symbol=symbol, interval=interval,
            provider="yahoo_chart" if self.status == "ok" else None,
            source="market_data:yahoo_chart:BTC-USD" if self.status == "ok" else None,
            bars=bars if self.status == "ok" else [], fetched_at=END,
        )


@pytest.mark.parametrize(("target", "route"), [
    ("trading:BTCUSDT:price_variance_24h", ("BTCUSDT", "variance")),
    ("market:crypto:ETHUSDT:volatility_24h", ("ETHUSDT", "volatility")),
    ("macro:SPY:return_exceedance_24h", ("SPY", "return")),
    ("macro:UNRATE:unemployment_drift_90d", None),
])
def test_market_target_routing_is_explicit(target, route):
    assert _market_target(target) == route


@pytest.mark.parametrize(("target", "expected"), [
    ("trading:BTCUSDT:price_variance_24h", "variance"),
    ("market:crypto:BTCUSDT:volatility_24h", "volatility"),
    ("macro:SPY:return_exceedance_24h", "return"),
])
async def test_market_target_uses_real_bars_and_derives_requested_metric(target, expected):
    fallback, backbone = _Fallback(), _Backbone()
    connector = MarketTargetConnector(fallback, backbone=backbone)
    observations = await connector.fetch_for_target(target, START, END)

    assert not fallback.calls
    assert backbone.calls[0][0] in target
    assert len(observations) == 7
    assert all(item.series_id == target for item in observations)
    assert all(item.source.startswith("market_data:yahoo_chart:") for item in observations)
    assert resolve_provenance(connector, observations).evidence_class is EvidenceClass.LIVE
    first_return = math.log(1.01) * 100.0
    if expected == "variance":
        assert observations[0].value == pytest.approx(first_return**2)
        assert observations[0].unit == "percent_squared"
    elif expected == "volatility":
        assert observations[0].value == pytest.approx(abs(first_return))
        assert observations[0].unit == "percent"
    else:
        assert observations[0].value == pytest.approx(first_return)
        assert observations[0].unit == "percent"


async def test_unavailable_or_too_short_market_data_falls_back_honestly():
    fallback = _Fallback()
    connector = MarketTargetConnector(fallback, backbone=_Backbone(status="unavailable"))
    observations = await connector.fetch_for_target(
        "trading:BTCUSDT:price_variance_24h", START, END
    )
    assert observations[0].source == "telemetry:synthetic"
    assert resolve_provenance(connector, observations).evidence_class is EvidenceClass.SYNTHETIC
    assert len(fallback.calls) == 1

    fallback = _Fallback()
    connector = MarketTargetConnector(fallback, backbone=_Backbone(count=3))
    await connector.fetch_for_target("trading:BTCUSDT:price_variance_24h", START, END)
    assert len(fallback.calls) == 1


async def test_non_market_targets_delegate_and_ingestion_passes_target():
    fallback = _Fallback()
    stage = IngestionStage(connector=MarketTargetConnector(fallback, backbone=_Backbone()))
    result = await stage.execute(IngestionInput(
        target="macro:UNRATE:unemployment_drift_90d", start_time=START, end_time=END
    ))
    assert result[0].series_id == "fallback"
    assert len(fallback.calls) == 1
