"""Real market-data observations for forecast targets with known semantics.

The general telemetry connector is retained for non-market targets. For
market targets, this adapter fetches public OHLCV through Futuris's free
Yahoo/Stooq backbone and turns closes into the metric named by the target.
An unavailable or too-short live series falls back to the configured
connector; provenance then labels that forecast according to the fallback
observations, so synthetic input cannot appear as live market data.
"""

from __future__ import annotations

import logging
import math
import re
from datetime import UTC, datetime, timedelta

from futuris.connectors.base import BaseConnector, Observation
from futuris.market_data.models import MarketDataResult
from futuris.market_data.service import MarketDataBackbone

logger = logging.getLogger(__name__)

_TARGETS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"^trading:([A-Z0-9]{3,20}):price_variance_24h$", re.I), "variance"),
    (re.compile(r"^market:crypto:([A-Z0-9]{3,20}):volatility_24h$", re.I), "volatility"),
    (re.compile(r"^macro:SPY:return_exceedance_24h$", re.I), "return"),
)
_MIN_MARKET_OBSERVATIONS = 4


def _market_target(target: str) -> tuple[str, str] | None:
    """Return the ticker and derived metric only for explicitly supported targets."""
    for pattern, metric in _TARGETS:
        match = pattern.fullmatch(target.strip())
        if match:
            symbol = match.group(1).upper() if match.lastindex else "SPY"
            return symbol, metric
    return None


class MarketTargetConnector(BaseConnector):
    """Prefer real OHLCV for supported market targets; delegate other work."""

    def __init__(
        self,
        fallback: BaseConnector,
        *,
        backbone: MarketDataBackbone | None = None,
    ) -> None:
        self.fallback = fallback
        self.backbone = backbone or MarketDataBackbone.from_settings()

    async def fetch(self, start: datetime, end: datetime) -> list[Observation]:
        """Keep target-agnostic ingestion on its configured connector."""
        return await self.fallback.fetch(start, end)

    async def fetch_for_target(
        self, target: str, start: datetime, end: datetime
    ) -> list[Observation]:
        route = _market_target(target)
        if route is None:
            return await self.fallback.fetch(start, end)

        symbol, metric = route
        start_utc = _utc(start)
        end_utc = _utc(end)
        result = await self.backbone.get_ohlcv(
            symbol=symbol,
            start=start_utc - timedelta(days=2),
            end=end_utc,
            interval="1d",
        )
        observations = _derive_observations(
            result,
            target=target,
            metric=metric,
            start=start_utc,
            end=end_utc,
        )
        if len(observations) >= _MIN_MARKET_OBSERVATIONS:
            return observations

        logger.warning(
            "market_target_data_unavailable_fallback",
            extra={
                "target": target,
                "provider_status": result.status,
                "bar_count": len(result.bars),
                "observation_count": len(observations),
            },
        )
        return await self.fallback.fetch(start_utc, end_utc)


def _derive_observations(
    result: MarketDataResult,
    *,
    target: str,
    metric: str,
    start: datetime,
    end: datetime,
) -> list[Observation]:
    """Derive daily returns, squared returns, or absolute-return volatility."""
    if result.status != "ok" or not result.bars:
        return []

    output: list[Observation] = []
    previous_close: float | None = None
    previous_timestamp: datetime | None = None
    for bar in sorted(result.bars, key=lambda item: item.timestamp):
        observed_at = _utc(bar.timestamp)
        close = float(bar.close)
        if (
            previous_close is not None
            and previous_close > 0.0
            and close > 0.0
            and previous_timestamp != observed_at
            and start <= observed_at <= end
        ):
            return_pct = math.log(close / previous_close) * 100.0
            if metric == "variance":
                value = return_pct * return_pct
                unit = "percent_squared"
            elif metric == "volatility":
                value = abs(return_pct)
                unit = "percent"
            else:
                value = return_pct
                unit = "percent"
            if math.isfinite(value):
                output.append(
                    Observation(
                        observed_at=observed_at,
                        source=bar.source,
                        series_id=target,
                        value=value,
                        unit=unit,
                        tags={
                            "symbol": result.symbol,
                            "provider": bar.provider,
                            "provider_symbol": bar.provider_symbol,
                            "interval": result.interval,
                            "metric": metric,
                            "market_calendar": (
                                "business" if result.symbol == "SPY" else "continuous"
                            ),
                        },
                    )
                )
        previous_close = close
        previous_timestamp = observed_at
    return output


def _utc(value: datetime) -> datetime:
    return value.replace(tzinfo=UTC) if value.tzinfo is None else value.astimezone(UTC)
