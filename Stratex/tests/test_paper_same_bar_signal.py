"""An additional signal cannot erase a closed demo trade from a candle."""

from types import SimpleNamespace

import pandas as pd
import pytest

import paper_shadow_processor as processor


@pytest.mark.parametrize("stop", [99.0, None])
def test_same_bar_fills_survive_next_signal(monkeypatch, stop):
    key = ("adx_ema", "BTCUSDT", "4h")
    engine = processor.ShadowPaperProcessor()
    engine.pending_entries[key] = {
        "signal_id": "opening-signal", "side": "BUY", "stop": 95.0, "target": 105.0,
    }
    frame = pd.DataFrame([{
        "timestamp": pd.Timestamp("2026-12-21T04:00:00Z"), "open": 100.0,
        "high": 106.0, "low": 98.0, "close": 104.0, "volume": 10.0,
    }])
    monkeypatch.setattr(processor, "_add_strategy_features", lambda _, candles: candles)
    monkeypatch.setattr(processor, "_get_signal", lambda *_: SimpleNamespace(side="BUY", stop=stop, tp=109.0))
    out = engine.process_closed_candle(*key, frame)
    assert out["decision"] == "PAPER_ENTRY_AND_EXIT"
    assert out["trade"]["signal_id"] == "opening-signal"
    assert out["entry_fill"] > 0 and out["trade"]["exit_fill"] > 0
    assert key not in engine.positions
    if stop is None:
        assert out["next_signal_rejection"] == "MISSING_OR_INVALID_STOP"
        assert key not in engine.pending_entries
    else:
        assert out["next_signal"] == engine.pending_entries[key]
    assert engine.process_closed_candle(*key, frame)["decision"] == "DUPLICATE_OR_OUT_OF_ORDER"


def test_first_valid_signal_still_queues_for_next_open(monkeypatch):
    key = ("adx_ema", "BTCUSDT", "4h")
    engine = processor.ShadowPaperProcessor()
    frame = pd.DataFrame([{
        "timestamp": pd.Timestamp("2026-12-21T04:00:00Z"), "open": 100.0,
        "high": 103.0, "low": 98.0, "close": 101.0, "volume": 10.0,
    }])
    monkeypatch.setattr(processor, "_add_strategy_features", lambda _, candles: candles)
    monkeypatch.setattr(processor, "_get_signal", lambda *_: SimpleNamespace(side="BUY", stop=95.0, tp=109.0))
    out = engine.process_closed_candle(*key, frame)
    assert out["decision"] == "SIGNAL_QUEUED_NEXT_OPEN"
    assert engine.pending_entries[key]["stop"] == 95.0
