"""Backtest request boundaries: reject invalid windows before any work."""

import asyncio
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from futuris.evaluation import backtest


@pytest.mark.parametrize(
    ("stride", "horizon", "day_offset", "error"),
    [
        (0, 24, 1, "stride_hours"),
        (-1, 24, 1, "stride_hours"),
        (True, 24, 1, "stride_hours"),
        (1.5, 24, 1, "stride_hours"),
        (24, 0, 1, "horizon"),
        (24, -1, 1, "horizon"),
        (24, 24, -1, "end_date"),
    ],
)
def test_invalid_window_rejected_before_fetch_or_orchestration(
    monkeypatch, stride, horizon, day_offset, error
):
    def unexpected_connector(**kwargs):
        pytest.fail("invalid request touched the telemetry connector")

    monkeypatch.setattr(backtest, "SyntheticTelemetryConnector", unexpected_connector)
    engine = SimpleNamespace(orchestrate=AsyncMock(return_value=[]))
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)

    with pytest.raises(ValueError, match=error):
        asyncio.run(backtest.BacktestEngine(engine=engine).run_backtest(
            "fixture", start, start + timedelta(days=day_offset),
            stride_hours=stride, horizon=timedelta(hours=horizon),
        ))
    engine.orchestrate.assert_not_awaited()


def test_valid_window_keeps_inclusive_origins(monkeypatch):
    fetch = AsyncMock(return_value=[])
    monkeypatch.setattr(
        backtest, "SyntheticTelemetryConnector", lambda **_: SimpleNamespace(fetch=fetch)
    )
    engine = SimpleNamespace(orchestrate=AsyncMock(return_value=[]))
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    end = start + timedelta(days=1)
    report = asyncio.run(backtest.BacktestEngine(engine=engine).run_backtest(
        "fixture", start, end, stride_hours=12
    ))
    assert [entry.kwargs["as_of"] for entry in engine.orchestrate.await_args_list] == [
        start, start + timedelta(hours=12), end
    ]
    fetch.assert_awaited_once()
    assert report.total_forecasts == 0
    assert "Metrics unavailable" in report.summary_text
