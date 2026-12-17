"""UTP-020 durable demo loss-breaker acceptance checks."""
from __future__ import annotations

import json
import sys
import time
import types
from pathlib import Path
from unittest.mock import Mock

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from autonomy.multi_venue_engine import MultiVenueEngine  # noqa: E402


class _OfflineVenue:
    def __init__(self):
        self.place_order = Mock()

    def get_balance(self):
        return {"USDT": types.SimpleNamespace(free=10_000.0)}

    def get_positions(self):
        return []


def _state(path: Path, **updates):
    payload = {
        "realized_pnl": 0.0,
        "daily_realized_pnl": 0.0,
        "daily_start_date": time.strftime("%Y-%m-%d"),
        "daily_start_equity": 10_000.0,
        "daily_loss_limit_hit": False,
        "daily_loss_reason": "",
    }
    payload.update(updates)
    path.mkdir(parents=True, exist_ok=True)
    (path / "realized_pnl.json").write_text(json.dumps(payload))


def _engine(monkeypatch, state_dir: Path):
    monkeypatch.setenv("STRATEX_STATE_DIR", str(state_dir))
    engine = MultiVenueEngine(max_daily_loss_pct=0.03, execution_mode="offline")
    venue = _OfflineVenue()
    engine.venues["fixture"] = venue
    return engine, venue


def test_threshold_latch_survives_restart_and_replay(monkeypatch, tmp_path):
    _state(tmp_path)
    first, _ = _engine(monkeypatch, tmp_path)
    first.update_realized_pnl("fixture", "SYNTH", -300.0)
    assert first.daily_loss_limit_hit is True

    restarted, venue = _engine(monkeypatch, tmp_path)
    for _ in range(2):
        assert restarted.place_order(
            "fixture", "SYNTH", "BUY", "MARKET", 1.0, request_id="signal-001"
        ) is None

    trace = restarted.get_daily_loss_trace()
    assert trace == {
        "risk_state_verified": True,
        "breaker_active": True,
        "threshold": 300.0,
        "daily_realized_pnl": -300.0,
        "reason": "realized_loss_threshold_exceeded",
    }
    assert restarted.last_entry_rejection["request_id"] == "signal-001"
    assert "threshold=300.00" in restarted.last_entry_rejection["reason"]
    venue.place_order.assert_not_called()
    assert restarted.order_history == []


def test_missing_state_blocks_pending_reconciliation(monkeypatch, tmp_path):
    engine, venue = _engine(monkeypatch, tmp_path)

    assert engine.place_order(
        "fixture", "SYNTH", "BUY", "MARKET", 1.0, request_id="signal-missing"
    ) is None
    assert engine.get_daily_loss_trace()["reason"] == "risk_state_missing_or_invalid"
    assert "reconciliation required" in engine.last_entry_rejection["reason"]
    venue.place_order.assert_not_called()
    assert not (tmp_path / "realized_pnl.json").exists()


def test_live_mode_rejected_before_adapter_initialization(monkeypatch, tmp_path):
    adapter = Mock()
    module = types.ModuleType("exchanges.binance_futures_adapter")
    module.BinanceFuturesAdapter = adapter
    monkeypatch.setitem(sys.modules, "exchanges.binance_futures_adapter", module)
    monkeypatch.setenv("STRATEX_STATE_DIR", str(tmp_path))
    monkeypatch.setenv("BINANCE_API_KEY", "fixture-key")

    with pytest.raises(ValueError, match="before adapter initialization"):
        MultiVenueEngine(execution_mode="live")

    adapter.assert_not_called()
