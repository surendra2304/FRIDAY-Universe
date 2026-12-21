"""Safety and accounting tests for the isolated historical paper lab."""

import hashlib
import json

import pandas as pd
import pytest

from stratex_paper_lab import STRATEGIES, _load_verified_candles, _validate_output_dir, evaluate_candidate


def candles():
    return pd.DataFrame({
        "timestamp": pd.date_range("2026-01-01", periods=4, freq="h", tz="UTC"),
        "open": [100.0, 101.0, 103.0, 104.0],
        "high": [100.5, 103.0, 105.0, 106.0],
        "low": [99.5, 100.5, 102.0, 103.0],
        "close": [100.0, 102.0, 104.0, 105.0],
        "volume": [10.0] * 4,
    })


def signal_on_first_bar(history):
    if len(history) == 1:
        return type("Signal", (), {"side": "BUY", "sl": 99.0, "tp": 110.0})()
    return type("Signal", (), {"side": None, "sl": None, "tp": None})()


def test_candidate_uses_next_open_and_accounts_for_all_taker_costs():
    result = evaluate_candidate(candles(), "test", signal_fn=signal_on_first_bar)
    trade = result["trades"][0]
    assert trade["entry_price"] == 101.0
    assert trade["entry_timestamp"] == "2026-01-01T01:00:00+00:00"
    assert trade["exit_price"] == 105.0
    assert trade["exit_reason"] == "END_OF_DATA"
    assert trade["fees"] > 0
    assert trade["slippage"] > 0
    assert trade["spread"] > 0
    assert trade["net_pnl"] == pytest.approx(
        trade["gross_pnl"] - trade["fees"] - trade["slippage"] - trade["spread"]
    )


def test_evaluation_start_uses_earlier_bars_only_as_indicator_context():
    result = evaluate_candidate(
        candles(), "test", signal_fn=signal_on_first_bar, evaluation_start=2
    )
    assert result["trade_count"] == 0
    with pytest.raises(ValueError, match="evaluation_start"):
        evaluate_candidate(candles(), "test", signal_fn=signal_on_first_bar, evaluation_start=4)


def test_stop_wins_when_stop_and_target_touch_same_candle():
    data = candles()
    data.loc[2, ["high", "low"]] = [111.0, 98.0]
    result = evaluate_candidate(data, "test", signal_fn=signal_on_first_bar)
    assert result["trades"][0]["exit_reason"] == "STOP"
    assert result["trades"][0]["exit_price"] == 99.0


def test_verified_input_rejects_hash_mismatch_and_fixture_source(tmp_path):
    path = tmp_path / "real.csv"
    candles().to_csv(path, index=False)
    sidecar = tmp_path / "real.json"
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    meta = {"sha256": digest, "source": "BINANCE_PUBLIC", "symbol": "BTCUSDT", "timeframe": "1h", "fetched_at_utc": "2026-01-01T00:00:00Z"}
    sidecar.write_text(json.dumps(meta), encoding="utf-8")
    frame, provenance = _load_verified_candles(path, sidecar)
    assert len(frame) == 4
    assert provenance["sha256"] == digest
    meta["source"] = "fixture"
    sidecar.write_text(json.dumps(meta), encoding="utf-8")
    with pytest.raises(ValueError, match="real market-data source"):
        _load_verified_candles(path, sidecar)
    meta["source"] = "BINANCE_PUBLIC"
    meta["sha256"] = "0" * 64
    sidecar.write_text(json.dumps(meta), encoding="utf-8")
    with pytest.raises(ValueError, match="SHA-256"):
        _load_verified_candles(path, sidecar)


def test_lab_output_path_is_isolated_and_forward_paths_are_rejected(tmp_path):
    isolated = _validate_output_dir(tmp_path / "lab-output")
    assert isolated == (tmp_path / "lab-output").resolve()
    with pytest.raises(ValueError, match="forward experiment directories"):
        _validate_output_dir(tmp_path / "experiments" / "oops")


def test_all_research_candidates_dispatch_without_promising_trades():
    expected = {"donchian20", "adx_ema", "efficiency_trend", "volume_rejection", "trend_reclaim", "compression_break"}
    assert set(STRATEGIES) == expected
    for strategy in sorted(expected):
        result = evaluate_candidate(candles(), strategy)
        assert result["evidence_status"] == "HISTORICAL_PAPER_RESEARCH_ONLY"
        assert result["trade_count"] == 0


def test_research_signals_are_causal_and_directional():
    from paper_signals import add_features, efficiency_trend, volume_rejection

    close = [100 + i % 2 for i in range(24)] + [120, 1]
    bars = pd.DataFrame(dict(close=close, open=close, high=[v + 1 for v in close],
                             low=[v - 1 for v in close], volume=100))
    prefix = add_features(bars.iloc[:-1])
    pd.testing.assert_frame_equal(prefix, add_features(bars).iloc[:-1])
    assert efficiency_trend(prefix).side == "BUY"
    assert volume_rejection(prefix) is None
    bars.loc[24, ["high", "volume"]] = [130, 220]
    signal = volume_rejection(add_features(bars.iloc[:-1]))
    assert signal.side == "SELL"
    assert signal.stop > 120 > signal.tp


@pytest.mark.parametrize("direction", [1, -1])
def test_trend_reclaim_waits_for_recross(direction):
    from paper_signals import add_features, trend_reclaim

    close = pd.Series([500 + direction * i for i in [*range(130), 110, 131]])
    bars = pd.DataFrame(dict(close=close, high=close+1, low=close-1, volume=100))
    history = add_features(bars)
    assert trend_reclaim(history.iloc[:-1]) is None
    trade = trend_reclaim(history)
    assert trade.side == ("BUY" if direction == 1 else "SELL")
    assert (trade.tp - close.iloc[-1]) * direction == 6


def test_funding_excludes_entry_and_charges_carried_position():
    frame = candles()
    bare = evaluate_candidate(frame, "test", signal_fn=signal_on_first_bar)
    frame["funding_per_unit"] = [0., 2., .25, -.10]
    paid = evaluate_candidate(frame, "test", signal_fn=signal_on_first_bar)
    quantity = paid["trades"][0]["quantity"]
    assert paid["funding_cost"] == pytest.approx(.15 * quantity)
    assert bare["net_pnl"] - paid["net_pnl"] == pytest.approx(paid["funding_cost"])
    frame.loc[1, "funding_per_unit"] = float("nan")
    with pytest.raises(ValueError):
        evaluate_candidate(frame, "test", signal_fn=signal_on_first_bar)


def test_settlement_alignment_rejects_gaps_and_bad_rates():
    from funding_replay import attach_funding

    marks = pd.DataFrame({"open_time": [0, 14400000, 28800000], "open": [100., 99., 110.]})
    rates = pd.DataFrame({"calc_time": [8, 28800026], "funding_interval_hours": [8, 8],
                          "last_funding_rate": [.001, -.002]})
    out = attach_funding(marks, marks, rates)
    assert out.funding_per_unit.tolist() == pytest.approx([.1, 0, -.22])
    with pytest.raises(ValueError):
        attach_funding(marks, marks.iloc[:-1], rates)
    for invalid in [rates.iloc[:1], rates.assign(calc_time=[0, 0]),
                    rates.assign(last_funding_rate=float("nan"))]:
        with pytest.raises(ValueError):
            attach_funding(marks, marks, invalid)


def test_short_receives_positive_funding_before_end_of_data():
    def sell(history):
        assert "funding_per_unit" not in history
        if len(history) == 1:
            return type("Signal", (), {"side": "SELL", "sl": 109., "tp": 80.})()

    frame = candles().assign(funding_per_unit=[0., 1., .05, 0.])
    out = evaluate_candidate(frame, "test", signal_fn=sell)
    assert out["funding_cost"] == pytest.approx(-.05 * out["trades"][0]["quantity"])


@pytest.mark.parametrize("side", ["BUY", "SELL"])
@pytest.mark.parametrize("scenario", ["taker", "stress"])
def test_stop_budget_includes_round_trip_friction(side, scenario):
    from demo_validation import _scenarios
    from types import SimpleNamespace

    frame = candles()
    stop = 99. if side == "BUY" else 103.
    frame.loc[1, ["high", "low"]] = [104., 98.]

    def once(history):
        if len(history) == 1:
            return SimpleNamespace(side=side, sl=stop, tp=110. if side == "BUY" else 90.)

    result = evaluate_candidate(frame, "test", signal_fn=once, starting_capital=10000,
                                risk_fraction=.005, cost_engine=_scenarios()[scenario])
    trade = result["trades"][0]
    assert trade["exit_reason"] == "STOP"
    assert trade["net_pnl"] == pytest.approx(-50)
    assert trade["budget_overrun"] == pytest.approx(0, abs=1e-8)


def test_stop_gap_records_real_loss_beyond_budget():
    frame = candles()
    frame.loc[2, ["open", "low"]] = [93., 92.]
    result = evaluate_candidate(frame, "test", signal_fn=signal_on_first_bar,
                                starting_capital=10000, risk_fraction=.005)
    trade = result["trades"][0]
    assert trade["exit_price"] == 93
    assert trade["net_pnl"] < -50
    assert trade["budget_overrun"] == pytest.approx(-trade["net_pnl"] - 50)


@pytest.mark.parametrize("move,expected", [(4, "BUY"), (-4, "SELL")])
def test_compression_breakout_excludes_signal_bar(move, expected):
    from compression_paper import breakout, features

    width = pd.Series([2.] * 54 + [.4] * 6 + [6., 500.])
    bars = pd.DataFrame(dict(high=100+width, low=100-width, close=100., volume=100.))
    bars.loc[60, ["close", "volume"]] = [100+move, 160.]
    before = features(bars.iloc[:61])
    pd.testing.assert_frame_equal(before, features(bars).iloc[:61])
    assert breakout(before).side == expected
    bars.loc[60, "volume"] = 120
    assert breakout(features(bars.iloc[:61])) is None


@pytest.mark.parametrize("side,price", [("BUY", 103), ("SELL", 97)])
def test_compression_break_requires_range_and_volume(side, price):
    from paper_signals import add_features, compression_break

    bars = pd.DataFrame(dict(high=[102]*20+[100.5]*6+[104],
                             low=[98]*20+[99.5]*6+[96], close=[100]*26+[price],
                             volume=[100]*26+[151]))
    assert compression_break(add_features(bars)).side == side
    bars.loc[26, "volume"] = 100
    assert compression_break(add_features(bars)) is None
    bars.loc[26, "volume"] = 151
    bars.loc[20:25, ["high", "low"]] = [102, 98]
    assert compression_break(add_features(bars)) is None


@pytest.mark.parametrize("low,high,close,expected", [
    (97, 101, 100, "BUY"), (99, 103, 100, "SELL"),
    (97, 103, 100, None), (97, 101, 97, None), (98, 102, 100, None),
])
def test_failed_range_requires_single_sweep_and_reentry(low, high, close, expected):
    from reversal_replay import reversal
    prior = dict(low=98, high=102, close=100)
    frame = pd.DataFrame([prior] * 24 + [dict(low=low, high=high, close=close)])
    assert reversal(frame.iloc[1:]) is None
    signal = reversal(frame)
    assert (signal.side if signal else None) == expected
    if signal:
        assert signal.stop == (97 if expected == "BUY" else 103)
        assert signal.tp == (106 if expected == "BUY" else 94)


@pytest.mark.parametrize("price,side,stop,target", [
    (103, "BUY", 87, 151), (97, "SELL", 113, 49),
])
def test_monthly_break_only_after_utc_close(price, side, stop, target):
    from monthly_replay import monthly_break
    bars = pd.DataFrame({
        "timestamp": pd.date_range(end="2026-02-01 20:00", periods=181, freq="4h", tz="UTC"),
        "high": 102., "low": 98., "close": 100.,
    })
    assert monthly_break(bars) is None
    bars.loc[180, ["close", "high", "low"]] = [price, max(price, 102), min(price, 98)]
    assert monthly_break(bars.iloc[1:]) is None
    signal = monthly_break(bars)
    assert (signal.side, signal.stop, signal.tp) == (side, stop, target)
    bars["timestamp"] -= pd.Timedelta(hours=4)
    assert monthly_break(bars) is None


def test_monthly_continuous_rejects_repeated_period(monkeypatch):
    import monthly_replay
    chunk = pd.DataFrame({"timestamp": pd.date_range("2024-01-01", periods=3, freq="4h", tz="UTC")})
    monkeypatch.setattr(monthly_replay, "load_archive", lambda *args: chunk)
    with pytest.raises(ValueError, match="Non-contiguous"):
        next(monthly_replay.continuous("unused"))


def test_reserve_sizes_before_funding_and_never_caps_gap_loss():
    data = candles()
    data.loc[2, "low"] = 98.
    data["funding_per_unit"] = 0.

    def run(reserve=0., stress=1.):
        return evaluate_candidate(data, "test", signal_fn=signal_on_first_bar,
                                  funding_reserve_bps=reserve,
                                  funding_debit_multiplier=stress)["trades"][0]

    normal = run()
    reserved = run(21)
    assert reserved["quantity"] < normal["quantity"]
    data.loc[2, "funding_per_unit"] = .15
    assert run()["budget_overrun"] > 0
    assert run(21)["budget_overrun"] == 0
    assert run(21, 2)["budget_overrun"] > 0
    assert run(21, 2)["quantity"] == reserved["quantity"]
    data.loc[2, "funding_per_unit"] = -.15
    assert run(21, 2)["funding_cost"] == run(21)["funding_cost"] < 0
    data.loc[2, ["open", "low"]] = [93., 92.]
    assert run(21)["budget_overrun"] > 0


@pytest.mark.parametrize("reserve,stress", [(-1, 1), (float("nan"), 1), (0, .9), (0, float("inf"))])
def test_reject_invalid_funding_stress(reserve, stress):
    with pytest.raises(ValueError):
        evaluate_candidate(candles(), "test", signal_fn=signal_on_first_bar,
                           funding_reserve_bps=reserve, funding_debit_multiplier=stress)


@pytest.mark.parametrize("direction", [1, -1])
def test_paid_funding_only_tightens_next_bar_protection(direction):
    from paper_signals import Signal
    from research_phase9.cost_engine import CostEngine
    costs = CostEngine.get_binance_taker_config()
    stop = 100 - direction * 2
    signal = Signal("BUY" if direction == 1 else "SELL", stop, 100 + direction * 10)
    bars = candles()
    bars[["open", "close", "low", "high"]] = [100., 100., 99., 101.]
    # A stop tightened on bar 2 would be hit there. That would be lookahead.
    bars.loc[2:, ["low", "high"]] = [98.1, 101.9]
    bars["funding_per_unit"] = [0., 9.*direction, .5*direction, -.5*direction]

    def replay(enabled):
        return evaluate_candidate(
            bars, "test", signal_fn=lambda h: signal if len(h) == 1 else None,
            cost_engine=costs, funding_stop=enabled,
        )["trades"][0]

    fixed = replay(False)
    assert fixed["exit_reason"] == "END_OF_DATA"
    adjusted = replay(True)
    assert adjusted["exit_reason"] == "STOP"
    assert adjusted["exit_timestamp"] == bars.timestamp.iloc[-1].isoformat()
    exit_cost = costs.exit_fee + costs.exit_slip + costs.spread
    assert adjusted["exit_price"] == pytest.approx(stop + direction*.5/(1-direction*exit_cost))
    assert adjusted["quantity"] == fixed["quantity"]
    assert adjusted["funding_cost"] == 0
    bars.loc[3, "funding_per_unit"] = 0.
    paid = replay(True)
    assert paid["net_pnl"] == pytest.approx(-paid["risk_budget"])
    bars.loc[3, ["open", "high", "low"]] = [100-direction*4, 105, 95]
    gap = replay(True)
    assert gap["exit_price"] == 100-direction*4
    assert gap["budget_overrun"] > 0
    bars.loc[2, "funding_per_unit"] = 3*direction
    bars.loc[3, "open"] = 100.
    assert replay(True)["exit_reason"] == "FUNDING_EXIT"
    assert replay(True)["exit_price"] == 100.


def test_funding_stop_requires_history_and_cannot_rewrite_a_same_bar_stop():
    with pytest.raises(ValueError, match="settlement history"):
        evaluate_candidate(candles(), "test", signal_fn=signal_on_first_bar, funding_stop=True)
    data = candles()
    data["funding_per_unit"] = [0., 0., .25, 0.]
    data.loc[2, "low"] = 98
    trade = evaluate_candidate(data, "test", signal_fn=signal_on_first_bar, funding_stop=True)["trades"][0]
    assert trade["exit_price"] == 99
    assert trade["budget_overrun"] > 0


def test_earlier_breakout_history_is_complete_and_separate(monkeypatch):
    import monthly_replay
    stamps = pd.date_range("2022-01-01", "2024-01-01", freq="4h", tz="UTC", inclusive="left")
    frame = pd.DataFrame({"timestamp": stamps})
    calls = []

    def load(root, symbol, path):
        calls.append((symbol, path.name))
        return frame

    monkeypatch.setattr(monthly_replay, "load_archive", load)
    assert monthly_replay.earlier_history(None, "ETHUSDT") is frame
    assert calls == [("ETHUSDT", "earlier.json")]
    for bad in (stamps[1:], stamps[:-1], stamps + pd.Timedelta(days=1), stamps[::-1]):
        frame = pd.DataFrame({"timestamp": bad})
        with pytest.raises(ValueError, match="2022"):
            monthly_replay.earlier_history(None, "ETHUSDT")


def test_headerless_candles_keep_first_price(tmp_path):
    from funding_replay import _price_chunk
    path = tmp_path / "prices.csv"
    path.write_text("1640995200000,10,11,9,10,1,1,0,1,0,0,0\n1641009600000,11,12,10,11,1,1,0,1,0,0,0\n")
    assert _price_chunk(path).open.tolist() == [10, 11]


def test_unresolved_funding_never_produces_earlier_returns(monkeypatch):
    import monthly_replay
    from funding_replay import UnsupportedFundingInterval

    def fail(*args):
        raise UnsupportedFundingInterval("requires fixed interval")

    monkeypatch.setattr(monthly_replay, "load_archive", fail)
    rows = list(monthly_replay.continuous(None, history=monthly_replay.earlier_history))
    assert len(rows) == 3
    assert all(row["evidence_status"] == "UNSUPPORTED" and "net_pnl" not in row for row in rows)
    with pytest.raises(UnsupportedFundingInterval):
        next(monthly_replay.continuous(None))


def test_ha_next_open_distances_and_costs():
    from ha_validation import Bracket
    candles = pd.DataFrame({"open": [90., 100., 100.], "high": [95., 104., 101.],
                            "low": [87., 99., 97.], "close": [92., 102., 100.],
                            "volume": [1., 1., 1.]})
    result = evaluate_candidate(candles, "ha", signal_fn=lambda h: Bracket("BUY", 2., 4.)
                                if len(h) == 1 else None)
    trade, = result["trades"]
    assert trade["entry_price"] == 100
    assert trade["exit_price"] == 104
    assert trade["net_pnl"] < trade["gross_pnl"]


@pytest.mark.parametrize("variant", ["one", "two"])
def test_ha_future_candles_do_not_change_prior_signals(variant):
    from ha_validation import prepare
    close = pd.Series(range(100, 450), dtype=float)
    data = pd.DataFrame({"open": close - .5, "high": close + 1., "low": close - 1.,
                         "close": close, "volume": 1.})
    for filtered in (True, False):
        before = prepare(data.iloc[:300], variant, filtered)
        assert before and min(before) >= 260
        data.loc[300:, "high"] *= 20
        after = prepare(data, variant, filtered)
        assert before == {i: signal for i, signal in after.items() if i < 300}


def test_ha_filter_uses_only_trailing_direction():
    from ha_validation import prepare
    close = pd.Series([500. - i for i in range(270)] + list(range(231, 251)))
    data = pd.DataFrame({"open": close - .5, "high": close + 1., "low": close - 1.,
                         "close": close, "volume": 1.})
    assert prepare(data, "one", False)[289].side == "BUY"
    assert 289 not in prepare(data, "one", True)


def test_ha_short_distances_and_adverse_gap():
    from ha_validation import Bracket
    bars = pd.DataFrame({"open": [110., 100., 106.], "high": [113., 101., 107.],
                         "low": [109., 99., 93.], "close": [110., 100., 104.],
                         "volume": 1.})
    result = evaluate_candidate(bars, "ha", signal_fn=lambda h: Bracket("SELL", 2., 4.)
                                if len(h) == 1 else None)
    trade, = result["trades"]
    assert trade["exit_price"] == 106
    assert trade["budget_overrun"] > 0


def test_ha_acceptance_requires_every_gate():
    from ha_validation import rejection_reasons
    base = dict(trade_count=50, net_pnl=1, profit_factor=1.1, max_drawdown_pct=5)
    assert rejection_reasons(base) == []
    for key, value in dict(trade_count=49, net_pnl=0, profit_factor=None,
                           max_drawdown_pct=5.001).items():
        assert rejection_reasons({**base, key: value})
