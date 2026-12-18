"""Synthetic accounting and split invariants only."""
from types import SimpleNamespace

import pandas as pd
import pytest

import demo_validation as demo
import strategy_adx_ema as adx


@pytest.fixture
def bars(monkeypatch):
    monkeypatch.delitem(demo.STRATEGIES, "donchian20")
    monkeypatch.setattr(adx, "get_signal", lambda history: SimpleNamespace(
        side="BUY", sl=98, tp=float(history.close.iloc[-1])))
    return pd.DataFrame({
        "timestamp": pd.date_range("2025-01-01", periods=320, freq="h", tz="UTC"),
        "open": 100., "high": 102., "low": 99., "close": 101., "volume": 1000.,
    })


def run(frame):
    return demo.validate(frame, folds=2, test_bars=20, holdout_bars=20)


def test_holdout_cannot_change_selection_or_folds(bars):
    good = run(bars)
    assert all(c["strategy"] != "compression_break" for c in good["holdout"]["candidates"])
    assert good["passed"]
    assert [w["test"] for w in good["folds"]] == [[260, 280], [280, 300]]
    assert good["holdout"]["selected"]["risk_fraction"] == .01
    bars.loc[300:, "low"] = 97.
    bad = run(bars)
    assert bad["folds"] == good["folds"]
    assert bad["holdout"]["selected"] == good["holdout"]["selected"]
    assert bad["holdout"]["candidates"] == good["holdout"]["candidates"]
    score = bad["holdout"]["scores"]["taker"]
    assert score["trade_count"] == 19
    assert "drawdown" in score["failures"]
    assert not bad["passed"]


def test_stress_veto_and_cost_reconciliation(bars):
    bars.loc[300:, "close"] = 100.4
    result = run(bars)
    assert result["costs"]["taker"]["total_friction_bps"] == pytest.approx(32)
    assert result["costs"]["stress"]["total_friction_bps"] == pytest.approx(56)
    scores = result["holdout"]["scores"]
    assert not scores["taker"]["failures"]
    assert "nonpositive_net" in scores["stress"]["failures"]
    assert not result["passed"]
    for score in scores.values():
        assert score["net_pnl"] == pytest.approx(
            score["gross_pnl"] - score["fees"] - score["slippage"] - score["spread"])


def test_abstain_when_no_evidence(bars, monkeypatch):
    monkeypatch.setattr(adx, "get_signal", lambda history: None)
    result = run(bars)
    assert not result["passed"]
    assert result["holdout"]["selected"] is None
    assert "insufficient_trades" in result["holdout"]["candidates"][0]["failures"]


@pytest.mark.parametrize("column,value", [
    ("open", float("inf")), ("low", 0), ("high", 99), ("volume", -1),
    ("timestamp", pd.NaT),
])
def test_invalid_market_data(bars, column, value):
    bars.loc[0, column] = value
    with pytest.raises(ValueError):
        run(bars)


def test_invalid_windows(bars):
    with pytest.raises(ValueError):
        run(bars.iloc[:310])
    with pytest.raises(ValueError):
        run(bars.iloc[::-1])


def test_stress_losses_disqualify_before_selection(bars, monkeypatch):
    original = demo._score
    calls = []

    def score(frame, start, strategy, risk, costs):
        calls.append(start)
        result = original(frame, start, strategy, risk, costs)
        if costs.entry_slip > demo._scenarios()["taker"].entry_slip:
            result.update(failures=["nonpositive_net"], net_pnl=-1)
        return result

    monkeypatch.setattr(demo, "_score", score)
    result = run(bars)
    assert result["holdout"]["selected"] is None
    assert set(calls) == {0}


def test_profitable_candidate_with_overrun_is_ineligible(bars, monkeypatch):
    original = demo.evaluate_candidate

    def breach(*args, **kwargs):
        report = original(*args, **kwargs)
        report.update(over_budget_trades=1, largest_overrun=.01)
        return report

    monkeypatch.setattr(demo, "evaluate_candidate", breach)
    result = run(bars)
    assert result["holdout"]["selected"] is None
    assert all("budget_overrun" in c["failures"] for c in result["holdout"]["candidates"])
