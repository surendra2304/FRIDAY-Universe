"""Offline paired-leg cash flow and collateral checks."""
import pandas as pd
import pytest

from carry_stress import evaluate, price_grid, passes


def flat():
    data = pd.DataFrame({"timestamp": pd.date_range("2026-01-01", periods=3, freq="4h", tz="UTC"),
                         "funding_per_unit": [2., 0., .1]})
    for name in ("open", "close", "spot_open", "spot_close", "mark_open", "mark_high", "mark_close"):
        data[name] = 100.
    return data


def test_funding_excludes_entry_and_costs_charge_both_sides():
    out = evaluate(flat(), "BTCUSDT")
    assert out["coins"] == 25
    assert out["funding"] == pytest.approx(2.5)
    assert out["costs"] == pytest.approx(9.5)
    assert out["net"] == pytest.approx(-7)
    assert not passes([out])


def test_stressed_payments_and_no_double_charge():
    d = flat()
    d.loc[2, "funding_per_unit"] = -.1
    out = evaluate(d, "ETHUSDT", stress=True)
    assert out["funding"] == pytest.approx(-5.)
    assert out["costs"] == pytest.approx(13.5)
    assert out["net"] == pytest.approx(-18.5)


def test_same_coin_hedge_and_basis():
    d = flat()
    d.loc[2, ["spot_close", "close"]] = [131., 130.]
    out = evaluate(d, "SOLUSDT")
    assert out["basis"] == pytest.approx(25)
    assert out["net"] == pytest.approx(25 + 2.5 - out["costs"])


def test_adverse_mark_wipes_collateral_even_if_close_recovers():
    d = flat()
    d.loc[1, "mark_high"] = 400.
    out = evaluate(d, "BTCUSDT")
    assert out["exit"] == "MARGIN_BREACH"
    assert out["net"] is None and not passes([out])


def test_unwind_uses_next_open_and_boundary_settlement():
    d = flat()
    d.loc[1, ["mark_high", "mark_close"]] = 251.
    d.loc[2, ["spot_open", "open", "mark_open", "mark_high"]] = 252.
    d.loc[2, "mark_high"] = 500.
    d.loc[2, "spot_close"] = 1.
    out = evaluate(d, "BTCUSDT")
    assert out["exit"] == "DE_RISK"
    assert out["basis"] == 0.
    assert out["funding"] == pytest.approx(2.5)
    assert out["costs"] == pytest.approx(25 * (100 + 252) * .0019)


@pytest.mark.parametrize("key,bad", [("open", 0), ("mark_high", float("nan")),
                                      ("funding_per_unit", float("inf")), ("spot_close", -5)])
def test_invalid_data_rejected(key, bad):
    d = flat()
    d.loc[1, key] = bad
    with pytest.raises(ValueError):
        evaluate(d, "BTCUSDT")


def test_spot_microsecond_conversion_preserves_grid():
    grid = flat().timestamp
    ms = [int(t.timestamp() * 1000) for t in grid]
    for ticks in (ms, [x * 1000 for x in ms]):
        price_grid(pd.Series(ticks), grid)
    for wrong in (ms[:-1], ms[::-1], [ms[0], ms[0], ms[2]], [x * 1000 + 1 for x in ms]):
        with pytest.raises(ValueError):
            price_grid(pd.Series(wrong), grid)


def monthly_bars():
    grid = pd.date_range("2025-01-01", "2025-03-02", freq="4h", tz="UTC")
    frame = pd.concat([flat().iloc[[0]]] * len(grid), ignore_index=True)
    frame["timestamp"] = grid
    frame["funding_per_unit"] = 0.
    return frame


def test_decision_uses_only_settlements_strictly_before_open():
    d = monthly_bars()
    decision = 31 * 6
    d.loc[decision, "funding_per_unit"] = 10.
    out = evaluate(d, "BTCUSDT", policy="filtered")
    assert out["entries"] == 1
    assert out["first_entry"] == d.timestamp.iloc[59 * 6].isoformat()
    assert out["funding"] == 0


def test_inactive_account_is_flat_and_control_pays_costs():
    d = monthly_bars()
    cash = evaluate(d, "BTCUSDT", policy="filtered")
    control = evaluate(d, "BTCUSDT", policy="continuous")
    assert cash["net"] == cash["entries"] == cash["costs"] == 0
    assert control["entries"] == 1 and control["net"] == pytest.approx(-9.5)


def test_filter_exit_receives_settlement_then_exits_before_high():
    d = monthly_bars()
    d.loc[24, "funding_per_unit"] = .2
    d.loc[59*6, "funding_per_unit"] = -.2
    d.loc[59*6, "mark_high"] = 1000.
    out = evaluate(d, "BTCUSDT", policy="filtered", stress=True)
    assert out["funding"] == pytest.approx(-10)
    assert out["net"] == pytest.approx(-23.5)
    assert out["entries"] == 1 and out["exit"] == "FILTER"


def test_de_risk_cannot_reenter_on_another_month():
    d = monthly_bars()
    d.loc[[24, 250], "funding_per_unit"] = .3
    d.loc[210, ["mark_close", "mark_high"]] = 260.
    out = evaluate(d, "BTCUSDT", policy="filtered")
    assert out["entries"] == 1 and out["exit"] == "DE_RISK"
    assert out["bar"] == d.timestamp.iloc[211].isoformat()


def test_replication_requires_complete_matched_panels_and_cash_outperformance():
    from carry_filter import screen, REPLICATION, PERIODS
    rows = [dict(symbol=s, year=y, stress=True, policy=p, net=1, drawdown_pct=1,
                 return_pct=1 if p == "filtered" else .5)
            for s in REPLICATION for y in PERIODS for p in ("filtered", "continuous")]
    assert all(s["qualified"] for s in screen(rows))
    assert not screen(rows[1:])[0]["qualified"]
    assert not screen(rows + [rows[0]])[0]["qualified"]
    for change in ({"net": None}, {"drawdown_pct": 5.1}, {"return_pct": -2}):
        assert not screen([dict(rows[0], **change)] + rows[1:])[0]["qualified"]


def test_entries_and_full_round_trip_costs_repeat_after_an_exit():
    d = monthly_bars()
    grid = pd.date_range("2025-01-01", "2025-04-02", freq="4h", tz="UTC")
    d = d.reindex(range(len(grid))).ffill()
    d["timestamp"] = grid
    d.loc[[24, 400], "funding_per_unit"] = .3
    out = evaluate(d, "BTCUSDT", policy="filtered")
    assert out["entries"] == 2
    assert out["costs"] == pytest.approx((25 + 24.976) * .38)
    assert out["funding"] == 0
    assert out["net"] == pytest.approx(-out["costs"])


def test_replication_report_serializes_real_ledger_numbers():
    import json
    import numpy as np
    from carry_filter import screen, REPLICATION, PERIODS
    rows = [dict(symbol=s, year=y, stress=True, policy=p, net=np.float64(-1),
                 drawdown_pct=np.float64(1), return_pct=np.float64(-.01))
            for s in REPLICATION for y in PERIODS for p in ("filtered", "continuous")]
    assert json.loads(json.dumps(screen(rows), allow_nan=False))[0]["qualified"] is False


def test_slippage_challenge_does_not_change_the_decision_threshold():
    d = monthly_bars()
    d.loc[24, "funding_per_unit"] = .181
    # Trailing forecast of 54.3 bp just clears the 54 bp threshold.
    # Extra slippage charges 1 bp on both entries and both exits.
    base = evaluate(d, "ETHUSDT", True, policy="filtered")
    worse = evaluate(d, "ETHUSDT", True, policy="filtered", extra_bps=1)
    assert base["entries"] == worse["entries"] == 1
    assert base["first_entry"] == worse["first_entry"]
    assert worse["net"] == pytest.approx(base["net"] - 1)
    for bad in [-1, float("nan"), float("inf")]:
        with pytest.raises(ValueError):
            evaluate(d, "ETHUSDT", True, policy="filtered", extra_bps=bad)


def test_december_cash_delta_is_mark_to_market_without_reopening():
    from carry_extension import compare
    d = monthly_bars()
    d.loc[24, "funding_per_unit"] = .2
    d.loc[200, "funding_per_unit"] = .1
    d.loc[310, "funding_per_unit"] = .2
    result = compare(d.iloc[:300], d.iloc[300:], "BTCUSDT", "filtered", 0)
    assert result["previous_net"] == pytest.approx(2.5 - 13.5)
    assert result["incremental_net"] == pytest.approx(5)
    assert result["extended"]["entries"] == 1
    with pytest.raises(ValueError):
        compare(d.iloc[:300], d.iloc[301:], "BTCUSDT", "filtered", 0)


def _rotation_frame():
    from rotation import STEPS
    data = pd.DataFrame({"timestamp": pd.date_range("2024-01-01", periods=190, freq="4h", tz="UTC")})
    for col in ("open", "high", "low", "close", "mark_close"):
        data[col] = 100.
    data["funding_per_unit"] = 0.
    panel = {s: data.copy() for s in STEPS}
    panel["BTCUSDT"].loc[180, ["open", "high"]] = 102.
    panel["ETHUSDT"].loc[180, ["open", "low"]] = 98.
    return panel


def test_rotation_skips_latest_day_and_charges_four_executions():
    from rotation import simulate
    panel = _rotation_frame()
    panel["SOLUSDT"].loc[185, ["open", "high"]] = 200.
    panel["BTCUSDT"].loc[186, "funding_per_unit"] = 100.
    panel["BTCUSDT"].loc[188, "funding_per_unit"] = 1.
    panel["ETHUSDT"].loc[188, "funding_per_unit"] = .5
    assert simulate(panel)["net"] == pytest.approx(-4.5)
    assert simulate(panel, stress=True)["net"] == pytest.approx(-11.5)
    assert simulate(panel, reverse=True)["net"] == pytest.approx(.5)


def test_rotation_gap_and_survivor_close():
    from rotation import simulate
    p = _rotation_frame()
    p["BTCUSDT"].loc[187, ["open", "low"]] = 80.
    p["ETHUSDT"].loc[188, ["open", "high"]] = 105.
    p["ETHUSDT"].loc[188, "funding_per_unit"] = 1.
    p["ETHUSDT"].loc[189, "high"] = 120.
    result = simulate(p)
    assert result["net"] == pytest.approx(-125 + 5 - 1.925)
    assert result["months"][0]["stops"] == 1


def test_rotation_rejects_bad_panels_and_counts_joint_losses():
    from rotation import simulate
    p = _rotation_frame()
    p["BTCUSDT"].loc[186, "low"] = 75.
    p["ETHUSDT"].loc[186, "high"] = 125.
    assert simulate(p)["net"] == pytest.approx(-102.)
    assert simulate(p)["drawdown_pct"] == pytest.approx(1.02)
    p["BTCUSDT"].loc[188, "high"] = float("nan")
    with pytest.raises(ValueError):
        simulate(p)
    del p["BTCUSDT"]
    with pytest.raises(ValueError):
        simulate(p)


def test_rotation_pays_boundary_only_on_the_outgoing_side():
    from rotation import simulate
    p = _rotation_frame()
    for s, frame in p.items():
        extra = pd.concat([frame.iloc[[-1]]] * 172, ignore_index=True)
        extension = pd.concat([frame, extra], ignore_index=True)
        extension["timestamp"] = pd.date_range("2024-01-01", periods=len(extension),
                                                freq="4h", tz="UTC")
        p[s] = extension
    p["BTCUSDT"].loc[354, ["open", "high"]] = 105.
    p["BTCUSDT"].loc[360, "funding_per_unit"] = 1.
    result = simulate(p)
    assert [m["funding"] for m in result["months"]] == [-5., 0.]
    assert result["net"] == pytest.approx(-9)


def _family_bars():
    d = pd.DataFrame({"timestamp": pd.date_range("2024-01-01", periods=240, freq="4h", tz="UTC"),
                      "open": 100., "high": 101., "low": 99., "close": 100.,
                      "volume": 100., "taker_buy_volume": 50., "funding_per_unit": 0.})
    return d


def test_family_no_signal_leakage():
    from family_screen import features
    d = _family_bars()
    d.loc[198, "close"] = 105
    initial = features(d).iloc[200]
    assert initial.momentum == initial.breakout == 1 and initial.reversion == -1
    d.loc[199:, ["close", "funding_per_unit", "volume"]] = 999
    pd.testing.assert_series_equal(initial, features(d).iloc[200])


def test_family_stop_gap_and_boundary_funding():
    from family_screen import episode
    d = _family_bars()
    d.loc[200, "funding_per_unit"] = 100
    d.loc[202, "funding_per_unit"] = .25
    d.loc[202, ["open", "low"]] = 90
    x = episode(d, 200, 1, 2, .01, True)
    assert x["exit_bar"] == 2 and x["price"] == 90
    assert x["net"] == pytest.approx(x["units"] * (-10 - .5 - .002 * 190))
    assert x["net"] == pytest.approx(x["path"][-1])
    assert x["net"] < -10


def test_family_short_no_stop_and_no_terminal_lookahead():
    from family_screen import episode
    d = _family_bars()
    d.loc[218, ["high", "funding_per_unit"]] = [200, .5]
    x = episode(d, 200, -1, 2, .01, True)
    assert x["exit_bar"] == 18 and x["net"] == pytest.approx(.1 * x["units"])


def test_family_selector_ignores_unsettled_and_holdout_rows():
    from family_screen import select, DEV
    month = pd.Timestamp("2026-01-01", tz="UTC")
    rows = [dict(symbol=s, family="momentum", regime="trend", start=month-pd.Timedelta(days=7),
                 end=month-pd.Timedelta(days=4), net=1.) for s in DEV for _ in range(10)]
    assert select(rows, month, "trend") == "momentum"
    for r in rows:
        r["end"] = month
    assert select(rows, month, "trend") == "cash"
    for r in rows:
        r.update(symbol="ADAUSDT", end=month-pd.Timedelta(days=1))
    assert select(rows, month, "trend") == "cash"


def test_family_replication_preserves_panel_and_refuses_double_exposure():
    from family_screen import score, REPLICA
    m = pd.Timestamp("2025-02-01", tz="UTC")
    r = dict(symbol="AVAXUSDT", start=m, net=1., costs=.2, funding=0.,
             path=[1.]*19, lows=[-1.]*19)
    result = score([r], REPLICA)
    assert len(result["markets"]) == 8 and "breadth" in result["failed"]
    assert result["net"] == pytest.approx(1)
    with pytest.raises(ValueError):
        score([r, r], REPLICA)
    with pytest.raises(ValueError):
        score([dict(r, symbol="BTCUSDT")], REPLICA)


def test_forecast_needs_live_point_in_time_intel_and_cannot_manufacture_signal():
    from family_watch import context
    now = pd.Timestamp("2026-12-22T15:00Z")
    data = dict(status="OK", forecast_id="proof", symbol="ADAUSDT", evidence_class="live",
                confidence_status="measured", intelx_context_included=True,
                drawdown_risk=dict(horizon_hours=24, risk_level="LOW"),
                regime_outlook=dict(current="TRENDING_BULL"),
                timestamp=now.isoformat(), received_at=now.timestamp()+1)
    decision = now + pd.Timedelta(seconds=5)
    assert context(data, "ADAUSDT", decision, 1) == "aligned"
    assert context(data, "ADAUSDT", decision, -1) == "opposed"
    assert context(data, "ADAUSDT", decision, 0) == "flat"
    for invalid in [dict(symbol="BTCUSDT"), dict(evidence_class="synthetic"),
                    dict(timestamp=(now+pd.Timedelta(hours=2)).isoformat()),
                    dict(received_at=now.timestamp()+20), dict(intelx_context_included=False),
                    dict(timestamp="2026-12-22"), dict(confidence_status="uncalibrated")]:
        assert context(dict(data, **invalid), "ADAUSDT", decision, 1) == "unverified"
    assert context(data, "ADAUSDT", decision+pd.Timedelta(hours=1), 1) == "unverified"


def test_watch_requests_4h_candles_and_blocks_missing_grid(monkeypatch):
    import family_watch

    def missing(path, symbol, **params):
        assert params["interval"] == "4h" and params["limit"] == 200
        return []

    monkeypatch.setattr(family_watch, "get", missing)
    with pytest.raises(ValueError, match="Missing candles"):
        family_watch.snapshot("ADAUSDT", {})


def test_forward_check_needs_full_future_day_and_all_receipts(monkeypatch):
    import family_watch as w
    start = pd.Timestamp("2026-01-01T00:02:17Z")
    sample = dict(observed=start.isoformat(), bid=99, ask=100,
                  signals={"momentum": 1, "reversion": -1, "flow": 0})
    with pytest.raises(ValueError, match="pending"):
        w.outcome("ADAUSDT", sample, start+pd.Timedelta(hours=23))
    receipts = [dict(symbol="ADAUSDT", fundingTime=int(start.floor("D").timestamp()+h*3600)*1000,
                     markPrice="100", fundingRate=".001") for h in [8,16,24]]

    def get(path, symbol, **params):
        if path == "fundingRate":
            return receipts
        return [[params["startTime"], 105]]

    monkeypatch.setattr(w, "get", get)
    result = w.outcome("ADAUSDT", sample, start+pd.Timedelta(hours=25))
    assert result["momentum"] == pytest.approx(100*(5 - .6 - .002*205)/100)
    assert result["reversion"] == pytest.approx(100*(-6 + .3 - .002*204)/99)
    assert result["flow"] == 0
    receipts.pop()
    with pytest.raises(ValueError, match="funding"):
        w.outcome("ADAUSDT", sample, start+pd.Timedelta(hours=25))


def _roll_pair():
    t = pd.Timestamp("2025-04-01", tz="UTC")
    delta = pd.Timedelta(hours=72)
    a = dict(symbol="ABC", side=1, start=t, end=t+delta, stop=90., price=100.,
             entry=98., units=3., exit_bar=18, stress=True, costs=1.188,
             net=4.812, lows=[0.]*18+[4.812], path=[0.]*18+[4.812])
    b = dict(a, start=t+delta, end=t+2*delta, units=2., entry=100., price=101.,
             net=1.196, costs=.804, path=[0.]*18+[1.196], lows=[0.]*18+[1.196])
    return a, b


def test_roll_saves_only_shared_quantity_and_never_changes_originals():
    from entry_quality import net_orders
    a, b = _roll_pair()
    x, y = net_orders([b, a])
    assert x["costs"] == pytest.approx(1.188-.4)
    assert y["costs"] == pytest.approx(.804-.4)
    assert x["path"][-2] == 0 and y["lows"][0] == pytest.approx(.4)
    assert x["path"][-1] + y["path"][-1] == pytest.approx(6.808)
    assert a["net"] == 4.812 and b["net"] == 1.196


@pytest.mark.parametrize("change", [dict(stop=100.), dict(stop=101.), dict(exit_bar=17),
                                    dict(side=-1), dict(symbol="OTHER"), dict(stress=False),
                                    dict(end=pd.Timestamp("2025-04-03", tz="UTC"))])
def test_no_netting_without_live_contiguous_same_side(change):
    from entry_quality import net_orders
    a, b = _roll_pair()
    a.update(change)
    assert sum(r["net"] for r in net_orders([a, b])) == pytest.approx(6.008)


def test_confirmation_uses_only_closed_delayed_bar():
    from entry_quality import confirmed
    prices = [104, 100, 101, 80, 75]
    assert confirmed(prices, 4, 1) and not confirmed(prices, 4, -1)
    prices[2] = prices[1]
    assert not confirmed(prices, 4, 1) and not confirmed(prices, 4, -1)


def test_netting_crosscheck_rebuilds_actual_cash_flows_and_detects_inflated_savings():
    from entry_quality import net_orders, verify_orders
    a, b = _roll_pair()
    a.update(funding=0.)
    b.update(funding=0.)
    x, y = net_orders([a, b])
    check = verify_orders([x, y])
    assert check["orders"] == 3  # buy 3, sell 1, sell remaining 2
    assert check["campaigns"] == 1
    assert check["turnover"] == pytest.approx(596.)
    assert check["net"] == pytest.approx(6.808)
    with pytest.raises(ValueError):
        verify_orders([dict(x, net=x["net"]+.01), y])


def test_netting_reversal_charges_two_sides_at_boundary():
    from entry_quality import net_orders, verify_orders
    a, b = _roll_pair()
    a.update(funding=0.)
    b.update(funding=0., side=-1, net=-2.804)
    check = verify_orders(net_orders([a, b]))
    assert check["turnover"] == pytest.approx(996)
    assert check["campaigns"] == 2
    assert check["net"] == pytest.approx(2.008)


def test_no_savings_for_a_synthetic_jump_at_roll():
    from entry_quality import net_orders
    a, b = _roll_pair()
    b.update(entry=101.)
    x, y = net_orders([a, b])
    assert y["carried"] == 0 and x["costs"] == a["costs"]
    with pytest.raises(ValueError):
        net_orders([a, a])


def test_flat_inventory_matches_zero_turnover():
    from entry_quality import verify_orders
    assert verify_orders([]) == dict(orders=0, campaigns=0, turnover=0, net=0, costs=0)


def _demo_lots():
    return dict(status="TRADING", filters=[
        dict(filterType="LOT_SIZE", stepSize=".02", minQty=".02", maxQty="100"),
        dict(filterType="MARKET_LOT_SIZE", stepSize=".03", minQty=".03", maxQty="50"),
        dict(filterType="MIN_NOTIONAL", notional="5")])


def test_market_lot_intersection_and_minimum():
    from lot_replay import rules, eligible
    r = rules(_demo_lots())
    assert float(r["step"]) == .06
    assert eligible(r, .06, 100) and not eligible(r, .06, 80)
    assert not eligible(r, .02, 1000) and not eligible(r, 60, 100)
    assert not eligible(r, 0, 100)


@pytest.mark.parametrize("error", ["duplicate", "missing", "nan", "suspended"])
def test_bad_lots_do_not_create_a_trade(error):
    from lot_replay import rules
    x = _demo_lots()
    if error == "duplicate":
        x["filters"].append(x["filters"][0])
    elif error == "missing":
        x["filters"].pop()
    elif error == "nan":
        x["filters"][0]["stepSize"] = "NaN"
    else:
        x["status"] = "BREAK"
    with pytest.raises(ValueError):
        rules(x)


def test_untradeable_difference_loses_cost_credit_but_equal_size_needs_no_order():
    from lot_replay import rules, split_required
    r = rules(_demo_lots())
    assert split_required(r, .18, .12, 80)
    assert not split_required(r, .18, .18, 80)
    assert not split_required(r, .24, .12, 80)


def test_forced_split_is_reconciled_with_four_fills():
    from entry_quality import net_orders, verify_orders
    a, b = _roll_pair()
    a.update(funding=0.)
    b.update(funding=0., force_split=True)
    x = verify_orders(net_orders([a, b]))
    assert x["orders"] == 4 and x["turnover"] == pytest.approx(996)
    assert x["net"] == pytest.approx(6.008)


def test_subminimum_addition_keeps_actual_quantity_and_reprices_paths():
    from lot_replay import shrink
    _, b = _roll_pair()
    b.update(funding=.2, net=1.396, path=[0.]*18+[1.396], lows=[-1.]*19)
    x = shrink(b, 1.)
    assert x["units"] == 1 and x["price"] == b["price"] and x["stop"] == b["stop"]
    assert x["costs"] == pytest.approx(.402) and x["funding"] == .1
    assert x["net"] == x["path"][-1] == pytest.approx(.698)
    assert x["lows"][0] == -.5 and b["units"] == 2.
    for bad in [0., 3., float("nan")]:
        with pytest.raises(ValueError):
            shrink(b, bad)


def test_neutral_basket_cannot_use_current_or_last_bar():
    import numpy as np
    from neutral_lab import ranks
    rng = np.random.default_rng(11)
    price = rng.lognormal(size=(260, 6)).cumsum(axis=0)
    fee = rng.normal(size=price.shape)
    signals = ranks(price, fee, 230)
    for x in (price, fee):
        x[229:] *= 100
    for k, v in ranks(price, fee, 230).items():
        np.testing.assert_allclose(v, signals[k])


def test_neutral_has_two_distinct_legs_each_way_or_abstains():
    import numpy as np
    from neutral_lab import directions
    assert list(directions(np.array([1, 4, 5, 2, 3, 6]))) == [-1, 0, 1, -1, 0, 1]
    assert directions(np.ones(6)) is None
    assert directions(np.array([1, 2, 3, 4, np.nan])) is None


def test_neutral_payments_and_exit_boundary():
    import numpy as np
    from neutral_lab import settle
    p = np.full((4, 4), 100.)
    fee = np.zeros_like(p)
    fee[:, 0] = [1000, .1, .2, .3]
    side = np.array([1., 1., -1., -1.])
    for stress in (False, True):
        r = settle(p, p, p, fee, side, stress)
        assert r['funding'] == pytest.approx(-.6 * (2 if stress else 1))
        assert r['cost'] == pytest.approx(.8 * (2 if stress else 1))
        assert r['net'] == pytest.approx(r['funding'] - r['cost'])


def test_neutral_loss_exit_pays_gap_without_future_funding():
    import numpy as np
    from neutral_lab import settle
    p = np.full((5, 4), 100.)
    low = p.copy()
    low[0, 0] = 40.
    p[1, 0] = 20.
    fee = np.zeros_like(p)
    fee[2:, 0] = 999
    r = settle(p, low, p, fee, np.array([1., 1., -1., -1.]), True)
    assert r['bars'] == 1
    assert r['funding'] == 0
    assert r['net'] < -80
    assert r['low'] <= r['net']


def test_anchor_all_or_nothing():
    from decimal import Decimal
    from neutral_lab import anchor_size
    import numpy as np
    limits = [dict(step=Decimal('.001'), floor=Decimal('5'),
                   low=Decimal('.001'), high=Decimal('10000')) for _ in range(6)]
    p = np.array([90000., 3100., .8, 1., 50., 211.])
    qty = anchor_size(p, limits)
    assert abs(qty @ p) <= 10
    assert all(qty[:2] > 0) and all(qty[2:] < 0)
    assert abs(qty) @ p <= 600
    limits[2]['floor'] = Decimal('100')
    assert anchor_size(p, limits) is None


def test_anchor_regimes_exclude_recent_prices():
    from neutral_lab import anchor_modes
    import numpy as np
    x = np.ones((210, 7))
    x[188:, 2:] = .94
    before = anchor_modes(x, 190)
    assert before == {"always": True, "weak_alts": True, "majors_lead": True}
    x[189:, 2:] = 200.
    assert anchor_modes(x, 190) == before


def test_hedge_resizes_to_rounded_short_notional():
    from decimal import Decimal
    from neutral_lab import anchor_size
    import numpy as np
    limits = [dict(step=Decimal('.001'), floor=Decimal('5'),
                   low=Decimal('.001'), high=Decimal('10000')) for _ in range(6)]
    limits[-1]['step'] = Decimal(1)
    p = np.array([90000., 3100., .8, 1., 50., 51.])
    qty = anchor_size(p, limits)
    assert abs(qty @ p) < 3.11
    assert qty[5] == -1.


def test_slow_trend_uses_closed_history_and_control():
    import numpy as np
    from slow_trend import signals
    price = np.arange(1200, dtype=float)+1
    a = signals(price, 1100)
    assert a["consensus"] == a["channel"] == 1
    price[1099:] = .01
    assert signals(price, 1100) == a
    assert signals(np.arange(1200, 0, -1, dtype=float), 1180)["consensus"] == -1


def test_slow_stop_accounts_for_gap_and_funding():
    from slow_trend import trade
    import numpy as np
    p = np.array([100., 101., 70., 110., 120.])
    pay = np.array([999., .1, .2, .3, .4])
    result = trade(p, p, p, pay, 0, 4, 1., True)
    assert result["end"] == 2
    assert result["funding"] == pytest.approx(-.6)
    assert result["net"] == pytest.approx(-30.94)
    assert result["worst"][-1] <= result["net"]


def test_slow_short_squeeze_guard_and_mark():
    from slow_trend import trade
    import numpy as np
    p = np.full(5, 100.)
    high = p.copy()
    high[1] = 180.
    result = trade(p, p, high, p*0, 0, 4, -1., False)
    assert result["end"] == 1
    assert result["net"] == pytest.approx(-15.215)
    assert result["worst"][-1] == pytest.approx(result["net"])


def test_monthly_signals_wait_for_the_first_day():
    import numpy as np
    from slow_trend import stream
    from decimal import Decimal
    t = pd.date_range("2025-01-01", periods=1600, freq="4h", tz="UTC")
    price = np.linspace(100., 110., len(t))
    data = pd.DataFrame(dict(timestamp=t, open=price, close=price, low=price,
                             high=price, funding_per_unit=0.))
    rule = dict(step=Decimal('.001'), floor=Decimal('5'), low=Decimal('.001'), high=Decimal('10'))
    rows, skips = stream(data, rule, 'monthly_long', True, 2025)
    assert len(rows) == 1 and not skips
    assert str(t[rows[0]['start']]) == "2025-07-01 00:00:00+00:00"


def test_carry_history_requires_complete_profitable_years():
    from carry_years import passes_history
    rows = {str(y): dict(net=1., minimum_buffer=500., drawdown_pct=.2, entries=1)
            for y in range(2022, 2027)}
    assert passes_history(rows)
    for bad in (dict(net=0), dict(minimum_buffer=-1), dict(net=float('nan')),
                dict(drawdown_pct=5.01), dict(entries=0), dict(net=None)):
        assert not passes_history({**rows, "2023": {**rows['2023'], **bad}})
    assert not passes_history(dict(list(rows.items())[:-1]))


def test_carry_forecast_ignores_decision_settlement():
    from carry_years import decision
    import numpy as np
    d = pd.Timestamp("2026-12-01", tz="UTC")
    ts = pd.date_range(end=d, periods=91, freq="8h")
    fees = np.full(91, .00003)
    fees[-1] = -.1
    assert decision(ts, fees, d)["enter"]
    assert not decision(ts, np.zeros(91), d)["enter"]
    with pytest.raises(ValueError):
        decision(ts[1:], fees[1:], d)


def test_reentry_after_margin_exit_needs_fresh_history(monkeypatch):
    import carry_years
    times = pd.date_range('2023-01-01', periods=700, freq='4h', tz='UTC')
    series = pd.DataFrame(dict(timestamp=times))
    seen = []

    def period(frame, symbol, stress, policy, extra, *, capital, trace):
        seen.append((frame.timestamp.iloc[0], capital))
        first = len(seen) == 1
        trace.extend([capital-5, capital+10])
        return dict(exit="DE_RISK" if first else "WINDOW_END", net=10.,
                    entries=1, bar=str(times[200] if first else times[-1]),
                    minimum_buffer=100., costs=1., funding=12., basis=-1.)

    monkeypatch.setattr(carry_years, "_monthly", period)
    r = carry_years.cooled(series, "BTCUSDT", True, 3)
    assert seen == [(times[0], 5000.), (times[201], 5010.)]
    assert r["net"] == 20 and r["cooldowns"] == 1
    assert r["drawdown_pct"] == pytest.approx(.1)


def test_carry_cannot_continue_after_margin_breach(monkeypatch):
    import carry_years
    frame = pd.DataFrame(dict(timestamp=pd.date_range('2023-01-01', periods=700, freq='4h', tz='UTC')))
    monkeypatch.setattr(carry_years, "_monthly", lambda *a, **kw: dict(exit="MARGIN_BREACH", net=None))
    assert carry_years.cooled(frame, "BTCUSDT", True, 0)["net"] is None


def test_rolling_funding_windows_need_a_full_year():
    from carry_years import rolling
    t = pd.date_range("2024-01-01", "2025-01-01", freq="4h", tz="UTC", inclusive="left")
    frame = pd.DataFrame(dict(timestamp=t, open=100., close=100., mark_high=100.,
                              spot_open=100., spot_close=100., mark_open=100.,
                              mark_close=100., funding_per_unit=0.))
    assert rolling(frame.iloc[:-1], "BTCUSDT") == {}
    assert rolling(frame, "BTCUSDT") == {"2024-01": 0.}


def test_independent_carry_skips_entry_and_pays_exit_funding():
    from carry_crosscheck import replay
    t = pd.date_range("2026-01-01", "2026-03-01", freq="4h", tz="UTC")
    d = pd.DataFrame(dict(timestamp=t, open=100., close=100., mark_high=100.,
                          spot_open=100., spot_close=100., mark_open=100.,
                          mark_close=100., funding_per_unit=0.))
    d.loc[t.month == 1, "funding_per_unit"] = .01
    d.loc[t == pd.Timestamp("2026-02-01", tz="UTC"), "funding_per_unit"] = 1.
    d.loc[t[-1] == t, "funding_per_unit"] = -.1
    result = replay(d, "BTCUSDT")
    assert result["entries"] == 1
    assert result["funding"] == pytest.approx(-2.5)
    assert result["costs"] == pytest.approx(8.25)
    assert result["net"] == pytest.approx(-10.75)


def test_independent_carry_requires_recoverable_short():
    from carry_crosscheck import replay
    t = pd.date_range("2026-01-01", "2026-03-01", freq="4h", tz="UTC")
    d = pd.DataFrame(dict(timestamp=t, open=100., close=100., mark_high=100.,
                          spot_open=100., spot_close=100., mark_open=100.,
                          mark_close=100., funding_per_unit=.01))
    d.loc[t.month == 2, "mark_high"] = 450.
    with pytest.raises(ValueError, match="collateral"):
        replay(d, "BTCUSDT")


def test_shock_decisions_exclude_last_and_current_candles():
    from shock_lab import factors
    import numpy as np
    price = np.linspace(100., 110., 210)
    f = pd.DataFrame(dict(open=price, close=price, high=price+1, low=price-1,
                          volume=100., taker_buy_volume=50.))
    expected = factors(f).iloc[200]
    f.loc[199:, :] *= 10
    pd.testing.assert_series_equal(factors(f).iloc[200], expected)


def test_shock_adverse_gap_and_fee_receipts():
    import numpy as np
    from shock_lab import fill
    p = np.array([100., 100., 80., 100.])
    payments = np.array([10., .1, .2, .3])
    r = fill(p, p, p, payments, 1., 5., True)
    assert r['bars'] == 2 and r['stop']
    assert r['net'] == pytest.approx(-20.96)
    assert r['funding'] == pytest.approx(-.6)
    assert r['costs'] == pytest.approx(.36)


def test_shock_short_stop_and_end_open_only():
    import numpy as np
    from shock_lab import fill
    p = np.full(4, 100.)
    high = p.copy()
    high[-1] = 130.
    r = fill(p, p, high, p*0, -1., 5., False)
    assert not r['stop'] and r['net'] == pytest.approx(-.2)
    high[0] = 110.
    r = fill(p, p, high, p*0, -1., 5., False)
    assert r['stop'] and r['net'] == pytest.approx(-5.205)


def test_shock_selector_ignores_transfer_panel():
    from shock_lab import choose
    r = dict(trades=110, net=10., pf=1.4, drawdown=1., worst=1.)
    train = {k: r for k in ('development-2024', 'development-2025',
                            'replication-2024', 'replication-2025')}
    data = {'a': train, 'b': dict(train, **{'development-2024': dict(r, net=-1.)})}
    assert choose(data) == 'a'
    data['b']['unseen-2026'] = dict(r, net=1e8)
    assert choose(data) == 'a'
    assert choose({'b': data['b']}) == 'cash'


def test_curve_signal_ignores_decision_payment():
    import numpy as np
    from curve_lab import signals
    p = np.full(200, 100.)
    c = np.full(200, 103.)
    rate = np.full(200, .00001)
    a = signals(p, c, rate, 180, 360)
    assert a["basis_capture"] == 1
    p[179:] *= 10
    c[179:] *= 50
    rate[180:] *= 5000
    assert a == signals(p, c, rate, 180, 360)


def test_curve_cashflow_direction_and_fees():
    from curve_lab import settle
    import numpy as np
    p = np.full(5, 100.)
    c = np.array([104.,103.,102.,101.,100.])
    fee = np.array([99.,.1,.2,-.1,.1])
    r = settle((p,p,p), (c,c,c), fee, 1., True)
    assert r["funding"] == pytest.approx(-.7)
    assert r["cost"] == pytest.approx(.808)
    assert r["net"] == pytest.approx(4-.7-.808)
    r = settle((p,p,p), (c,c,c), fee, -1., True)
    assert r["funding"] == pytest.approx(.2)
    assert r["net"] == pytest.approx(-4+.2-.808)


def test_curve_does_not_count_gains_on_other_leg_as_margin():
    import numpy as np
    from curve_lab import settle
    p = np.array([100., 400., 400.])
    with pytest.raises(ValueError, match="margin"):
        settle((p,p,p), (p,p,p), p*0, 10., True)


def test_funding_pool_never_uses_next_receipt():
    import numpy as np
    from funding_pool import scores
    rates = np.full(700, .00002)
    before = scores(rates, 540)
    rates[540:] = -1
    assert scores(rates, 540) == before
    assert all(x > 0 for x in before.values())
    rates[:180] = -.01
    assert scores(rates, 540)["floor"] < 0


def test_funding_pool_common_lot_and_notional():
    from funding_pool import pair_size
    q = pair_size("BTCUSDT", 5000, 90000., 90100.)
    assert q > 0 and q*90000 <= 1250
    assert pair_size("BTCUSDT", 4, 90000., 90100.) == 0
    with pytest.raises(ValueError):
        pair_size("BTCUSDT", 5000, float('nan'), 1)


def test_funding_panel_only_collapses_identical_avax_row():
    from funding_pool import clean_spot
    frame = pd.DataFrame(dict(open_time=[1778025600000000]*2, close=[9.56,9.56]))
    assert len(clean_spot(frame, "AVAXUSDT")) == 1
    with pytest.raises(ValueError):
        clean_spot(frame, "BTCUSDT")
    frame.loc[1, "close"] = 8.
    with pytest.raises(ValueError):
        clean_spot(frame, "AVAXUSDT")


def test_union_replication_matches_frozen_module():
    import strategy_bollinger_donchian_union as frozen
    from union_lab import masks
    import numpy as np
    c = np.full(265, 100.)
    c[-1] = 110.
    df = pd.DataFrame(dict(open=c, high=c+1, low=c-1, close=c),
                      index=pd.date_range("2024-01-01", periods=len(c), tz="UTC"))
    a = frozen.get_signal(df)
    r = masks(df, "union").iloc[-1]
    assert a.side == "BUY" and a.bracket_member == "donchian"
    assert r.side == 1 and r.sl == pytest.approx(a.sl) and r.tp == pytest.approx(a.tp)
    assert not masks(df.iloc[:260], "union").side.any()


def test_union_closes_ambiguity_at_stop_and_gaps_worse():
    from union_lab import bracket
    assert bracket(1, 100, 80, 140, 95, 120) == (95, "stop")
    assert bracket(-1, 120, 90, 130, 105, 80) == (120, "stop")
    assert bracket(-1, 81, 79, 85, 105, 80) == (80, "target")


def test_union_never_retroactively_opens_after_crossing_stop():
    from union_lab import in_range
    assert not in_range(1, 95., 98., 110.)
    assert not in_range(-1, 101., 100., 95.)
    assert not in_range(-1, 100., 110., -1.)
    assert in_range(1, 100., 99., 103.)


def test_priority_rotations_preserve_markets_without_mutation():
    from union_stability import rotate
    original = dict(BTC=1, ETH=2, ADA=3)
    book = (object(), original, object(), object())
    assert [list(rotate(book,k)[1]) for k in range(3)] == [
        ["BTC","ETH","ADA"], ["ETH","ADA","BTC"], ["ADA","BTC","ETH"]]
    assert list(original) == ["BTC","ETH","ADA"]
    assert rotate(book,2)[2] is book[2]


def test_stability_rejects_a_losing_rotation_and_breaches():
    from union_stability import summarize
    base = dict(net=5., trades=101, pf=1.3, halt=None, drawdown=1.)
    result = summarize([base, dict(base,net=-2.), dict(base,halt="risk")])
    assert result["profitable"] == 2
    assert result["halted"] == 1
    assert result["worst_net"] == -2
    assert not result["consistent"]


def test_breadth_guards_use_no_future_closes():
    from breadth_lab import regimes
    import numpy as np
    values = np.linspace(100., 200., 320)
    grid = pd.DataFrame({"BTCUSDT":values, "ETHUSDT":values, "XRPUSDT":values})
    before = regimes(grid)
    assert before["aligned"][270] == 1
    grid.loc[271:] *= .1
    after = regimes(grid)
    for key in before:
        np.testing.assert_equal(before[key][:271], after[key][:271])
    assert after["aligned"][271] == -1


def test_extension_rejects_missing_settlement_or_wrong_market():
    from breadth_lab import extension
    import pytest
    k = [[0,1.,2.,.5,1.,1.,14399999]]
    receipt = dict(symbol="BTCUSDT", fundingTime=0, markPrice="1.1", fundingRate=".001")
    for receipts in ([], [dict(receipt,symbol="ETHUSDT")], [receipt,receipt]):
        with pytest.raises(ValueError):
            extension("BTCUSDT",dict(klines=k,fundingRate=receipts),0,14400000)
    d = extension("BTCUSDT",dict(klines=k,fundingRate=[receipt]),0,14400000)
    assert d.funding_per_unit.iloc[0] == pytest.approx(.0011)


def test_response_training_embargo():
    from response_lab import scores
    import numpy as np
    rng = np.random.default_rng(1)
    signed = rng.normal(size=(85, 4))
    change = rng.normal(size=(85, 4))
    a = scores(signed, change, 70)
    signed[70:] *= 500.
    change[70:] *= 500.
    for name, value in scores(signed, change, 70).items():
        np.testing.assert_allclose(a[name], value)
    with pytest.raises(ValueError):
        scores(signed, change, 59)


def test_response_requires_two_opposite_extremes():
    import numpy as np
    from response_lab import select_pair
    assert select_pair(np.array([1.9, 1., 2.1])) is None
    assert select_pair(np.array([1.9, -1.6, 2.1])) == (2, 1)
    assert select_pair(np.array([1.9, -1.6, np.nan])) is None
    assert select_pair(np.array([1.9, -1.6, 1.9])) is None


def test_response_charges_both_legs_and_no_entry_funding():
    from response_lab import book
    import numpy as np
    marks = np.full((3,2), 100.)
    transfers = np.array([[10.,20.],[.1,0.],[0.,.2]])
    r = book(marks, marks, marks, transfers, np.array([1.,-1.]), True)
    assert r["cost"] == pytest.approx(.8)
    assert r["funding"] == pytest.approx(0.)
    assert r["net"] == pytest.approx(-.8)


def test_response_guard_pays_gap_without_future_receipts():
    from response_lab import book
    import numpy as np
    p = np.full((4,2), 100.)
    p[1,0] = 70.
    low = p.copy()
    low[0,0] = 80.
    fees = np.zeros_like(p)
    fees[2:,0] = 20.
    r = book(p, low, p, fees, np.array([1., -1.]), True)
    assert r["bars"] == 1 and r["funding"] == 0 and r["net"] < -30


def test_premium_features_ignore_future_quotes():
    from premium_lab import signals
    import numpy as np
    rng = np.random.default_rng(83)
    quotes = pd.DataFrame(dict(premium=rng.normal(0, .0004, 500),
                               close=rng.uniform(100, 110, 500)))
    quotes.loc[399, "premium"] = -.01
    orig = signals(quotes)
    quotes.loc[400:] = 50.
    changed = signals(quotes)
    assert orig["dislocation"][399] > 0
    for key, values in changed.items():
        np.testing.assert_allclose(orig[key][:400], values[:400])


def test_premium_stop_wins_same_bar_and_charges_both_sides():
    import numpy as np
    from premium_lab import episode
    px = np.array([100.,90.,110.])
    low = np.array([90.,89.,109.])
    high = np.array([110.,91.,111.])
    pay = np.array([999., 20., 20.])
    r = episode(px, low, high, pay, 1., 4., True)
    assert r["reason"] == "stop" and r["hours"] == 0
    assert r["net"] == pytest.approx(-4-.002*196)
    assert not r["funding"]


def test_premium_short_gap_with_funding_and_no_exit_lookahead():
    import numpy as np
    from premium_lab import episode
    px = np.array([100.,120.,100.])
    pay = np.array([999.,-.1,.1])
    r = episode(px, px, px, pay, -1., 4., True)
    assert r["funding"] == pytest.approx(-.2)
    assert r["net"] == pytest.approx(-20-.2-.44)
    r = episode(px[:2],px[:2],px[:2],pay[:2],-1.,4.,True)
    assert r["reason"] == "time" and r["hours"] == 1


def test_premium_daily_breaker_counts_consecutive_losses_and_resets():
    from premium_lab import DailyRisk
    guard = DailyRisk()
    assert not guard.record(100, 5000., 4910.)
    assert guard.record(101, 4910., 4849.)
    assert guard.worst > 3
    assert not guard.record(120, 4850., 4800.)


def test_premium_overnight_still_charges_boundary_settlement():
    import numpy as np
    from premium_lab import DailyRisk, episode
    p = np.full(3, 100.)
    guard = DailyRisk()
    episode(p,p,p,np.array([0., 2., 0.]),1.,10.,True,guard=guard,offset=23)
    assert guard.worst == pytest.approx(400/4999.6)


def test_trade_size_baseline_is_lagged_and_hour_specific():
    import pandas as pd
    from fragmentation_lab import signals
    grid = pd.date_range("2023-01-01", periods=24*16, freq="h", tz="UTC")
    frame = pd.DataFrame(dict(count=800, quote_volume=80000., taker_buy_quote_volume=40000.,
                              open=100., close=100.), index=grid)
    frame.loc[grid.hour == 0] = [100, 10000., 5000., 100., 100.]
    i = 14*24
    frame.iloc[i] = [400, 16000., 12000., 100., 101.]
    frame.iloc[i+1] = [800, 200000., 30000., 100., 99.]
    scores = signals(frame)
    assert scores["split_follow"][i] > 0
    assert scores["split_fade"][i] < 0
    assert scores["large_follow"][i+1] < 0
    assert scores["large_fade"][i+1] > 0
    for key, values in signals(frame.iloc[:i+1]).items():
        assert (values == scores[key][:i+1]).all()
        assert not values[:i].any()
    for bad in (frame.drop(grid[3]), frame.assign(count=0), frame.assign(taker_buy_quote_volume=-1),
                frame.assign(taker_buy_quote_volume=999999.), frame.assign(quote_volume=float("inf"))):
        with pytest.raises(ValueError):
            signals(bad)


def test_activity_tails_require_a_full_past_month_and_never_use_future_counts():
    import pandas as pd
    from fragmentation_lab import signals
    grid = pd.date_range("2023-01-01", periods=24*44, freq="h", tz="UTC")
    x = pd.DataFrame(dict(count=100, quote_volume=10000., taker_buy_quote_volume=5000.,
                          open=100., close=100.), index=grid)
    i = 24*42
    x.iloc[i] = [150, 10000., 5500., 100., 101.]
    x.iloc[i+1] = [75, 10000., 4500., 100., 99.]
    baseline = signals(x)
    assert baseline["count_tail_follow"][i] > 0
    assert baseline["size_tail_follow"][i+1] < 0
    x.iloc[i+2:] = [3, 10000., 0., 100., 97.]
    for k,v in signals(x).items():
        assert (baseline[k][:i+2] == v[:i+2]).all()


def test_fragmentation_flat_suspension_does_not_create_pressure_or_a_fill():
    import pandas as pd
    import numpy as np
    from fragmentation_lab import signals
    from premium_lab import episode
    grid = pd.date_range("2023-01-01", periods=24*44, freq="h", tz="UTC")
    x = pd.DataFrame(dict(count=100, quote_volume=10000., taker_buy_quote_volume=5000.,
                          open=100., close=100., low=100., high=100.), index=grid)
    x.iloc[-1, :3] = 0
    assert all(v[-1] == 0 for v in signals(x).values())
    x.iloc[-1, -1] += 1
    with pytest.raises(ValueError):
        signals(x)
    prices = np.array([100., 100., 80.])
    row = episode(prices,prices,prices,np.zeros(3),1.,5.,True,active=[True,False,True],horizon=1)
    assert row["hours"] == 2 and row["net"] == pytest.approx(-20.36)
    with pytest.raises(ValueError):
        episode(prices,prices,prices,np.zeros(3),1.,5.,True,active=[False,True,True])


def test_ratio_stability_separates_shock_from_formation_and_future():
    import numpy as np
    from ratio_stability import candidates
    rng = np.random.default_rng(177)
    market = rng.normal(0, .04, 102).cumsum()
    spread = .02*np.sin(np.arange(102)*np.pi/6)
    spread[90] = .08
    px = np.exp(np.column_stack((market+spread, market)))
    found = candidates(px, 90)
    assert found["revert"] == (1,0)
    assert found["breakout"] == (0,1)
    assert found["stable"] == (1,0)
    px[91:] *= 100
    assert candidates(px, 90) == found
    px[90] = px[89]
    assert not candidates(px, 90)
    with pytest.raises(ValueError):
        candidates(px, 89)
    assert not candidates(np.ones_like(px),90)


def test_ratio_stability_paired_size_guards_both_legs():
    from decimal import Decimal
    from ratio_stability import size_pair
    lot = dict(low=Decimal("1"),high=Decimal("1000"),step=Decimal("1"),floor=Decimal("10"))
    assert size_pair([5,10],[lot,lot]) == [25., -12.]
    assert size_pair([5,75],[lot,lot]) is None
    assert size_pair([5,150],[lot,lot]) is None


def test_pair_ledger_rejects_unbalanced_or_altered_trade():
    import numpy as np
    import pandas as pd
    from ratio_audit import verify
    grid = pd.date_range("2022-01-01",periods=32,freq="4h",tz="UTC")
    p = np.full((32,2), 100.)
    p[-1,0] = 101.
    payment = np.zeros_like(p)
    payment[1,0] = 999.
    payment[2,0] = 1.
    payment[4,1] = .5
    data = (grid, ["A","B"], None, (p,p,p,payment), None,None)
    row = dict(rule="stable",scenario="stress",detected=str(grid[0]),start=str(grid[1]),
               end=str(grid[-1]),markets=["A","B"],qty=[1.,-1.],bars=30,
               cost=.802,funding=-1.5,net=-1.302,guard=False)
    verify(data, [row])
    for bad in [dict(row,net=0.),dict(row,qty=[1.,1.]),dict(row,start=str(grid[0])),
                dict(row,funding=0.),dict(row,cost=.401),dict(row,guard=True)]:
        with pytest.raises(ValueError):
            verify(data,[bad])
    with pytest.raises(ValueError):
        verify(data,[row,row])


def test_dated_cash_decision_only_uses_finished_session():
    import numpy as np
    from dated_cash import decisions
    spot = np.full(360,100.)
    future = np.full(360,100.)
    future[6:12] = 101.5
    future[11] = 102.1
    one = decisions(spot, future)
    assert one["persistent"] == 12
    assert one["premium"] == 12
    assert one["spike"] == 12
    future[12:] = 150.
    assert decisions(spot,future) == one
    future[:] = 100.
    future[-6:] = 110.
    assert decisions(spot,future)["premium"] is None
    future[0] = np.nan
    with pytest.raises(ValueError):
        decisions(spot,future)


def test_dated_cash_no_funding_four_charges_and_no_final_bar_lookahead():
    import pandas as pd
    from dated_cash import episode
    def bars(x):
        return pd.DataFrame(dict(open=x, high=x, low=x, volume=1.))
    a,b = bars([100.,101.,110.]),bars([103.,104.,110.])
    r = episode(a,b,b,0,2,5000.,True)
    assert r["gross"] == pytest.approx(6.)
    assert r["cost"] == pytest.approx(2*(.0025*210+.002*213))
    assert r["net"] == pytest.approx(6-r["cost"])
    b.loc[2,"high"] = 10000.
    assert episode(a,b,b,0,2,5000.,True) == r
    b.loc[1,"high"] = 10000.
    assert episode(a,b,b,0,2,5000.,True)["min_buffer"] < 0
    b.loc[0,"volume"] = 0
    with pytest.raises(ValueError):
        episode(a,b,b,0,2,5000.,True)


def test_minute_envelope_keeps_real_divergence_without_combining_separate_moves():
    import pandas as pd
    import numpy as np
    from dated_minute import envelope
    base = np.linspace(100.,150.,240)
    def bar(x):
        return pd.DataFrame(dict(open=x,low=x,high=x,close=x))
    def roll(x):
        return pd.DataFrame([dict(open=x[0],low=min(x),high=max(x),close=x[-1])])
    minute = [bar(base) for _ in range(3)]
    original = [roll(base) for _ in range(3)]
    assert envelope(minute, original, lambda a,b:a-b) == pytest.approx((0.,0.))
    minute[2].loc[3,"high"] += 10
    assert envelope(minute,original,lambda a,b:a-b) == pytest.approx((-10.,0.))
    minute[1].loc[4,"high"] = 190.
    with pytest.raises(ValueError):
        envelope(minute,original,lambda a,b:a-b)
    with pytest.raises(ValueError):
        envelope([x.iloc[:-1] for x in minute],original,lambda a,b:a-b)


def test_minute_open_follows_first_print_but_preserves_silent_risk_range():
    import pandas as pd
    from dated_minute import envelope
    d = pd.DataFrame(dict(open=100., high=100., low=100., close=100., volume=1.), index=range(240))
    future = d.copy()
    future.iloc[0] = [101.,101.,101.,101.,0.]
    old = d.iloc[:1].copy()
    old_future = old.assign(high=101.)
    def calc():
        return envelope([d,future,d], [old,old_future,old], lambda a,b:a-b)
    assert calc() == (-1.,0.)
    future.iloc[0,4] = 1.
    with pytest.raises(ValueError):
        calc()


def test_dated_reconciliation_rejects_duplicated_or_altered_flows():
    from dated_minute import reconcile
    row = dict(qty=1.,spot=[100.,100.],dated=[105.,100.],net=4.09,
               contract="ETHUSDT_220325",signal="2022-01-03 00:00:00+00:00",
               entry="2022-01-03 04:00:00+00:00",exit="2022-03-20 00:00:00+00:00")
    def check(rows):
        reconcile(dict(persistent=dict(stress=dict(rows=rows,net=4.09))))
    check([row])
    for bad in [[row,row],[dict(row,net=5.)],[dict(row,qty=2.)],[dict(row,entry=row['signal'])]]:
        with pytest.raises(ValueError):
            check(bad)


def test_dated_volume_checks_both_legs_without_borrowing_future_minutes():
    import pandas as pd
    from dated_execution import window
    spot = pd.DataFrame(dict(open=100.,low=99.,high=101.,close=100.,volume=10.),index=range(5))
    fut = spot.copy()
    fut["volume"] = [0.,0.,0.,0.,10.]
    entry = window(spot,fut,.1,.01,True)
    assert entry["first_complete_minute"] == 5
    assert entry["spot"] == 101. and entry["future"] == 99.
    exit_row = window(spot,fut,.1,.01,False)
    assert exit_row["spot"] == 99. and exit_row["future"] == 101.
    assert window(spot,fut,.11,.01,True)["first_complete_minute"] is None
    spot.loc[4,"volume"] = 0.
    assert window(spot,fut,.1,.01,True)["capacity"] == 0.
    with pytest.raises(ValueError):
        window(spot.iloc[:4],fut,.1,.01,True)
    with pytest.raises(ValueError):
        window(spot,fut.assign(volume=-1.),.1,.01,True)


def test_paced_orders_do_not_use_the_execution_minute_to_plan():
    import pandas as pd
    from dated_pacing import paced
    a = pd.DataFrame(dict(open=100.,close=100.,high=101.,low=99.,volume=30.),index=range(240))
    b = a.assign(volume=0.)
    b.loc[0:2,"volume"] = [10.,20.,20.]
    x = paced(a,b,.2,True)
    assert x["complete"] and [r["minute"] for r in x["fills"]] == [1,2]
    assert x["fills"][0]["units"] == pytest.approx(.1)
    assert x["cash"] == pytest.approx(-.2*(2+101*.0025+99*.002))
    b.loc[1,"volume"] = 0
    y = paced(a,b,.2,True)
    assert not y["complete"] and y["cash"] is None
    b.loc[1,"volume"] = 20.
    a.loc[1,"volume"] = 0.
    assert paced(a,b,.2,False)["reason"] == "unmatched_spot"


def test_paced_hedge_refuses_dust_or_incomplete_history():
    import pandas as pd
    from dated_pacing import paced
    x = pd.DataFrame(dict(open=99.,close=99.,high=99.,low=99.,volume=10.),index=range(240))
    assert not paced(x,x,.04,True)["complete"]
    with pytest.raises(ValueError):
        paced(x,x.iloc[1:],.2,True)
    with pytest.raises(ValueError):
        paced(x,x,.2001,True)


def test_dated_latency_keeps_quantities_and_charges_delayed_spot():
    import pandas as pd
    from dated_latency import reprice
    a = pd.DataFrame(dict(low=100.,high=100.,volume=20.),index=range(240))
    b = a.copy()
    a.loc[4,"high"] = 110.
    orders = [dict(minute=1,units=.1,requested=.1)]
    r = reprice(a,b,orders,.1,True,3)
    assert r["cash"] == pytest.approx(10*.998-11*1.0025)
    assert r["missing"] == 0.
    assert r["peak_unmatched_qty"] == .1
    a.loc[4,"volume"] = 1.
    invalid = reprice(a,b,orders,.1,True,3)
    assert invalid["missing"] == .1 and invalid["cash"] is None
    assert reprice(a,b,[dict(orders[0],minute=239)],.1,False,1)["cash"] is None
    for bad in (orders*2,[dict(orders[0],units=.101)],[dict(orders[0],units=.09)]):
        with pytest.raises(ValueError):
            reprice(a,b,bad,.1,False,0)


def test_positioning_causal_join_rejects_stale_and_conflicting_prints():
    import pandas as pd
    from positioning_lab import align
    grid=pd.date_range("2026-01-01",periods=4,freq="h",tz="UTC")
    d=pd.DataFrame(dict(create_time=grid+pd.Timedelta(minutes=55),symbol="ETHUSDT",
        sum_open_interest=100.,sum_toptrader_long_short_ratio=[1.,1.,2.,10.],
        count_long_short_ratio=1.,count_toptrader_long_short_ratio=1.))
    assert align(d,grid,"ETHUSDT").leader.tolist()==[1.,1.,2.,10.]
    d.loc[1,"create_time"]=grid[1]
    assert pd.isna(align(d,grid,"ETHUSDT").leader.iloc[1])
    d.loc[3,"create_time"]=grid[3]+pd.Timedelta(hours=1)
    assert pd.isna(align(d,grid,"ETHUSDT").leader.iloc[3])
    with pytest.raises(ValueError):
        align(pd.concat([d,d.iloc[[2]].assign(count_long_short_ratio=9.)]),grid,"ETHUSDT")
    with pytest.raises(ValueError):
        align(d,grid,"BTCUSDT")


def test_positioning_signals_use_only_prior_calibration():
    import pandas as pd
    from positioning_lab import signals
    d=pd.DataFrame(dict(leader=1.,crowd=1.,top_count=1.,oi=100.),index=range(200))
    d.loc[185]=[1.25,.9,.87,104.]
    found=signals(d)
    assert found["opposed"][185]>0 and found["fade"][185]<0
    assert found["expansion"][185]>0 and found["size_skew"][185]>0
    assert all(not x[:180].any() for x in found.values())
    d.loc[186:]=[.1,1.8,2.1,300.]
    for k,v in signals(d).items():
        assert (found[k][:186]==v[:186]).all()


def test_independent_family_price_rejects_early_and_direction_errors():
    import pandas as pd
    from forward_cash_check import calculate
    sample=dict(observed="2026-12-28T04:20:36Z",bid=99.,ask=100.,
                order_authorized=False,signals={"long":1,"short":-1,"flat":0})
    end=pd.Timestamp("2026-12-29T04:21Z")
    payments=[dict(symbol="BTCUSDT",fundingTime=int(t.timestamp()*1000),fundingRate=".001",markPrice="100")
              for t in pd.date_range("2026-12-28T08:00Z",periods=3,freq="8h")]
    raw=dict(klines=[[int(end.timestamp()*1000),"102"]],fundingRate=payments)
    now=end+pd.Timedelta(minutes=1)
    r=calculate("BTCUSDT",sample,raw,now)
    assert r["long"]==pytest.approx(2-.6-.404)
    assert r["short"]==pytest.approx(100*(-3+.3-.402)/99)
    assert r["flat"]==0
    for bad,t in [(raw,end),(dict(raw,fundingRate=payments[:2]),now),
                  (dict(raw,fundingRate=payments[::-1]),now),(dict(raw,klines=[[0,"102"]]),now)]:
        with pytest.raises(ValueError):
            calculate("BTCUSDT",sample,bad,t)
    with pytest.raises(ValueError):
        calculate("BTCUSDT",dict(sample,signals={"fake":2}),raw,now)


def test_prospective_control_preserves_watch_and_reprices_bid_ask():
    from prospective_control import controls, readiness
    import pandas as pd
    row=dict(observed="2026-12-29T04:22:58Z",signals={"momentum":-1,"reversion":0},
             order_authorized=False,ask=101.,bid=100.)
    new=controls(row)
    assert new["signals"]==dict(momentum=-1,reversion=0,countertrend=1,long_only=1)
    assert row["signals"]=={"momentum":-1,"reversion":0}
    assert readiness([row])==pd.Timestamp("2026-12-30T04:24Z")
    for bad in [dict(row,order_authorized=True),dict(row,signals={"momentum":2}),
                dict(row,signals={"momentum":1,"countertrend":1})]:
        with pytest.raises(ValueError):
            controls(bad)


def test_countertrend_needs_to_beat_cash_and_long_only():
    import pandas as pd
    from prospective_control import evaluate
    sample=dict(observed="2026-12-29T04:22:58Z",signals={"momentum":-1},
                order_authorized=False,bid=99.,ask=100.)
    t=pd.Timestamp("2026-12-30T04:23Z")
    raw=dict(klines=[[int(t.timestamp()*1000),"110"]],fundingRate=[
        dict(symbol="BTCUSDT",fundingTime=int(tick.timestamp()*1000),fundingRate="0",markPrice="100")
        for tick in pd.date_range("2026-12-29T08:00Z",periods=3,freq="8h")])
    got=evaluate({"BTCUSDT":sample},{"BTCUSDT":raw},t+pd.Timedelta(minutes=1))
    assert got["means"]["countertrend"]>0
    assert got["means"]["countertrend"] < -got["means"]["momentum"]
    assert got["excess_over_long_only"]==0 and got["above_all_controls"] is False
    with pytest.raises(ValueError):
        evaluate({"BTCUSDT":sample},{"BTCUSDT":raw},t)


def test_pressure_uses_only_the_fixed_decision_window_and_no_runner_up():
    from funding_pressure import signals

    d = pd.DataFrame(
        dict(open=[100.0] * 50, close=[101.0] * 50, high=[102.0] * 50, low=[99.0] * 50, rate=[0.0] * 50)
    )
    d.loc[43, "rate"] = -0.001
    other = d.copy()
    other.loc[43, "rate"] = 0.0009
    a = signals([d, other], 49)
    assert a["fade_turn"] == (0, 1, 3.0)
    assert "follow_trend" not in a
    assert a["follow_all"] == (0, -1, 3.0)
    d.loc[48:, ["rate", "close"]] = [1.0, 95.0]
    assert a == signals([d, other], 49)
    d.loc[43, "rate"] = 0.0006
    assert not signals([d], 49)


def test_pressure_daily_risk_uses_marked_equity_and_stops_on_breach():
    from funding_pressure import Risk

    r = Risk()
    assert not r.update(1, 5050, 5050, 5050)
    assert r.update(2, 5050, 5100, 4898)
    assert r.halt == "daily"
    assert r.worst_day >= 3
    r = Risk()
    assert r.update(1, 5000, 5300, 5000)
    assert r.halt == "drawdown"


def test_pressure_interval_events_respect_entry_stop_and_terminal_funding():
    from funding_pressure import Risk, trade
    from types import SimpleNamespace

    def bar(h, **change):
        return SimpleNamespace(
            **(
                dict(
                    timestamp=pd.Timestamp("2026-01-02", tz="UTC") + pd.Timedelta(hours=h),
                    open=100.0,
                    close=100.0,
                    high=101.0,
                    low=99.0,
                    boundary_positive=1.0,
                    boundary_negative=0.0,
                    later_positive=0.5,
                    later_negative=-0.3,
                )
                | change
            )
        )

    r = trade([bar(0), bar(4)], 1, 5, True, Risk())
    assert r["funding"] == pytest.approx(-2.7)
    assert r["net"] == pytest.approx(-3.1)
    r = trade([bar(0), bar(4, high=110.0, open=109.0), bar(8)], -1, 5, True, Risk())
    assert r["stop"] and r["bars"] == 1 and r["price"] == -9
    assert r["funding"] == pytest.approx(0.5 - 0.6 + 1 - 0.6)
    assert r["net"] == pytest.approx(r["price"] + r["funding"] - r["cost"])


def test_pressure_rejects_missing_delay_and_winning_but_sparse_years():
    from funding_pressure import qualifies

    ok = dict(count=100, net=10.0, pf=1.2, dd=4.0, daily=2.9, halt=None)
    assert qualifies({"0": {"2025": ok}, "1": {"2025": ok}})
    assert not qualifies({"0": {"2025": ok}})
    for bad in [dict(count=99), dict(dd=5), dict(daily=3), dict(pf=1.199), dict(net=0.0), dict(halt="daily")]:
        assert not qualifies({"0": {"2025": ok}, "1": {"2025": ok | bad}})


def test_agreement_ranks_families_not_related_candle_variants():
    from agreement_replay import votes

    # Input in alphabetical order. A second HA variant is not a second family.
    assert "agree" not in votes([(1, 1, 0, 0)], [1.0])
    assert "agree" not in votes([(1, 1, 1, -1)], [1.0])
    a = votes([(1, 1, 0, 0), (1, 0, 1, 0), (0, -1, -1, -1)], [1.0, 2.0, 3.0])
    assert a["agree"] == (2, -1, 3.0)
    assert a["fade_agree"] == (2, 1, 3.0)
    assert a["isolated"] == (0, 1, 1.0)
    assert a["fade_isolated"] == (0, -1, 1.0)
    assert a["ha"] == (0, 1, 1.0)
    assert a["donchian"] == (1, 1, 2.0)
    assert "ha" not in votes([(1, -1, -1, 0)], [2.0])


def test_agreement_decisions_have_prefix_invariance():
    from agreement_replay import opportunities
    import numpy as np

    n = 480
    close = np.exp(np.cumsum(np.random.default_rng(151).normal(0, 0.02, n)))
    frame = pd.DataFrame(
        dict(
            open=close * 0.995,
            close=close,
            high=close * 1.01,
            low=close * 0.99,
            volume=100,
            timestamp=pd.date_range("2025-01-01", periods=n, freq="4h", tz="UTC"),
        )
    )
    before = dict(opportunities([frame]))
    assert before and min(before) >= 262
    cut = max(i for i in before if before[i])
    frame.loc[cut - 1 :, ["open", "close", "high", "low"]] *= 1.5
    after = dict(opportunities([frame]))
    assert before[cut] == after[cut]


def test_agreement_does_not_promote_when_two_trades_explain_all_returns():
    from agreement_replay import decide

    def result(net):
        return {
            "stress": {
                str(i): {"2026": dict(count=100, net=net, pf=1.3, daily=1, dd=2, halt=None)} for i in range(2)
            }
        }

    controls = {k: result(0) for k in ["ha", "donchian", "inside"]}
    data = {"new": dict(controls, agree=result(102))}
    rows = [
        dict(panel="new", rule="agree", scenario="stress", delay=lag, net=x)
        for lag in range(2)
        for x in ([100] * 2 + [-1] * 98)
    ]
    assert not decide(data, rows, "agree")["passed"]
    for row in rows:
        row["net"] = 1.02
    assert decide(data, rows, "agree")["passed"]
    with pytest.raises(ValueError):
        decide(data, rows[:-1], "agree")


def test_listing_replay_charges_boundary_funding_and_worse_gap():
    from listing_replay import path
    import numpy as np

    bars = np.array(
        [
            [100.0, 101.0, 99.0, 100.0, 10.0],
            [100.0, 101.0, 99.0, 100.0, -1.0],
            [120.0, 125.0, 118.0, 121.0, 0.5],
            [121.0, 125.0, 119.0, 123.0, 5.0],
        ]
    )
    r = path(bars, -0.5, True)
    assert r["bars"] == 2 and r["stopped"]
    assert r["funding"] == pytest.approx(-0.75)
    assert r["net"] == pytest.approx(-10 - 0.75 - 0.385)
    assert r["marks"][-1][0] == r["net"]
    r = path(bars[:2], 0.5, False)
    assert r["net"] == pytest.approx(0.5 - 0.15)


def test_listing_portfolio_marks_siblings_together_and_latches_daily_loss():
    from listing_replay import aggregate

    def trade(hour):
        return dict(hour=hour, marks=[(0, 5, -25), (3, 3, 3)], bars=1, net=3, funding=0, cost=0, stopped=False)

    entries = [trade(1) for _ in range(9)] + [trade(2), trade(4)]
    result, rows = aggregate(entries)
    assert len(rows) == 8 and result["halt"] == "daily" and result["daily"] == 4
    assert result["net"] == 24
    r, rows = aggregate([trade(1) for _ in range(4)] + [trade(2) for _ in range(5)])
    assert len(rows) == 8 and r["net"] == 24


def test_listing_gates_and_frozen_signal_ignore_future_change():
    import numpy as np
    from decimal import Decimal
    from listing_replay import qualifies, opportunities

    row = dict(count=100, net=101, pf=1.2, excluding_top_two=1, daily=2, drawdown=4, halt=None)
    assert qualifies(row)
    for change in (dict(count=99), dict(pf=1.19), dict(excluding_top_two=0), dict(daily=3), dict(drawdown=5)):
        assert not qualifies(row | change)
    bars = np.tile([100.0, 101.0, 99.0, 100.0, 0.0], (193, 1))
    bars[47, 3] = 101
    rule = dict(low=Decimal(".1"), high=Decimal(1), step=Decimal(".1"), floor=Decimal(10))
    samples = [(0, 0, "S", bars, rule)]
    bars[48:72, 3] = 99
    entries, _ = opportunities(samples, "short_winner", 24, True)
    assert len(entries) == 1 and entries[0]["qty"] == -0.5 and entries[0]["hour"] == 72
    assert opportunities(samples, "short_loser", 24, True) == ([], [])
    rule["floor"] = Decimal(51)
    assert opportunities(samples, "short", 0, True) == ([], ["S"])


def test_listing_invalid_data_never_silently_fills_or_skips():
    from listing_replay import history, read_rows
    from pathlib import Path

    with pytest.raises(ValueError, match="incomplete"):
        history(Path("."), {"klines": {}}, 0)
    with pytest.raises(ValueError, match="supplement mismatch"):
        list(
            read_rows(
                Path("."), "markPriceKlines", {"markPriceKlines": {"@币安人生USDT-markPriceKlines": "wrong"}}
            )
        )


def test_exact_matched_exposure_includes_ties_and_leave_one_market_out():
    from matched_control import compare

    sample = {"a": (1, 3., -3.), "b": (1, 4., -4.), "c": (-1, 1., -1.)}
    result = compare(sample)
    assert result["assignments"] == 3
    assert result["at_least_as_good"] == 1
    assert result["mean_pct"] == 2
    assert result["worst_excess_long_pct"] == -1
    assert not result["robust_excess"]
    tie = compare({"a": (1, 1., 1.), "b": (-1, 1., 1.)})
    assert tie["at_least_as_good"] == tie["assignments"] == 2
    for bad in [(0, 0., 0.), (True, 1., 1.), (1, float("nan"), 2.)]:
        with pytest.raises(ValueError):
            compare(dict(sample, a=bad))


def test_concurrent_carry_cost_recovery_uses_lagged_funding_and_caps_premium():
    import numpy as np
    from concurrent_carry import forecast

    rate = np.full(185, 0.00005)
    rate[0] = -0.1
    rate[-2:] = 0.3
    score = forecast(rate, 183, 0.01)
    assert score["funding"] == pytest.approx(0.018)
    assert score["basis"] == pytest.approx(0.021)
    assert score["persistence"] == pytest.approx(0.021)
    rate[181] = -0.002
    assert forecast(rate, 183, 0.01)["week"] < 0
    assert forecast(rate, 183, 0.01)["persistence"] < 0.0066
    rate[182:] = float("nan")
    assert forecast(rate, 183, 0.01)["week"] < 0
    with pytest.raises(ValueError):
        forecast(rate, 180, 0.01)


def test_concurrent_carry_does_not_count_entry_funding_or_churn_flat_marks():
    from concurrent_carry import replay
    import numpy as np

    n = 600
    d = pd.DataFrame(
        dict(
            timestamp=pd.date_range("2025-01-01", periods=n, freq="4h", tz="UTC"),
            spot_open=100.0,
            spot_high=100.0,
            spot_low=100.0,
            spot_close=100.0,
            open=100.0,
            close=100.0,
            low=100.0,
            high=100.0,
            mark_open=100.0,
            mark_high=100.0,
            funding_per_unit=np.where(np.arange(n) % 2 == 0, 0.01, 0.0),
        )
    )
    d.loc[186, "funding_per_unit"] = 1.0
    d.loc[599, "funding_per_unit"] = -0.04
    result, rows = replay({"ADAUSDT": d}, "basis", True, 0)
    assert len(rows) == 1 and result["count"] == 1 and rows[0]["start"] == 186
    assert rows[0]["units"] == 1
    assert rows[0]["funding"] == pytest.approx(206 * 0.01 - 0.08)
    assert rows[0]["costs"] == pytest.approx(0.66)
    assert result["net"] == pytest.approx(1.32)
    assert not result["halt"]


def test_concurrent_carry_conservative_limits_and_margin_rejection():
    from concurrent_carry import replay

    d = pd.DataFrame(
        dict(
            timestamp=pd.date_range("2025-01-01", periods=210, freq="4h", tz="UTC"),
            spot_open=100.0,
            spot_high=100.0,
            spot_low=100.0,
            spot_close=100.0,
            open=100.0,
            close=100.0,
            low=100.0,
            high=100.0,
            mark_open=100.0,
            mark_high=100.0,
            funding_per_unit=0.01,
        )
    )
    d.loc[194, "high"] = 310.0
    out, rows = replay({"ADAUSDT": d}, "basis", True, 1)
    assert out["halt"] == "daily" and out["daily"] > 3
    assert rows[0]["start"] == 187 and rows[0]["end"] == 195
    assert rows[0]["reason"] == "daily" and out["count"] == 1
    with pytest.raises(ValueError, match="margin breach"):
        replay({"ADAUSDT": d.assign(mark_high=1000.0)}, "basis", True, 1)
    with pytest.raises(ValueError, match="unaligned"):
        replay({"ADAUSDT": d.drop(11)}, "basis", True, 0)


def test_concurrent_carry_holds_at_most_six_and_rejects_missing_annual_evidence():
    from concurrent_carry import replay, verdict

    d = pd.DataFrame(
        dict(
            timestamp=pd.date_range("2025-01-01", periods=210, freq="4h", tz="UTC"),
            spot_open=100.0,
            spot_high=100.0,
            spot_low=100.0,
            spot_close=100.0,
            open=100.0,
            close=100.0,
            low=100.0,
            high=100.0,
            mark_open=100.0,
            mark_high=100.0,
            funding_per_unit=0.01,
        )
    )
    assets = "AVAX ADA DOT ETC NEAR XRP LTC".split()
    out, rows = replay({s + "USDT": d for s in assets}, "passive", True, 0)
    assert out["peak_active"] == out["count"] == 6 and "XRPUSDT" not in [r["symbol"] for r in rows]
    assert not verdict(out, out)
    assert not verdict(dict(halt="margin"), out)


def test_paired_minute_coverage_checks_every_stamp_and_parent_extrema():
    from concurrent_minutes import validate

    base = 1709136000000
    rows = [[base + i * 60000, "2", "3", "1", "2"] for i in range(240)]
    assert validate(rows, base, [2, 3, 1, 2]).shape == (240, 4)
    for bad in [
        rows[:-1],
        rows[::-1],
        rows[:30] + rows[31:] + rows[:1],
        rows[:-1] + [[rows[-1][0], 2, "NaN", 1, 2]],
        rows[:-1] + [[rows[-1][0], 2, 1, 1, 2]],
    ]:
        with pytest.raises(ValueError):
            validate(bad, base, [2, 3, 1, 2])
    with pytest.raises(ValueError):
        validate(rows, base, [2, 4, 1, 2])


def test_paired_minute_extremes_do_not_mix_unrelated_minutes_or_double_pay():
    from concurrent_minutes import bounds
    from types import SimpleNamespace
    import numpy as np

    bars = np.array([[100.0, 100.0, 100.0, 100.0]] * 120 + [[200.0, 200.0, 200.0, 200.0]] * 120)
    prior = dict(units=2.0, spot=100.0, future=100.0, opening=1.0, funding=3.0)
    item = SimpleNamespace(
        open=100.0,
        high=200.0,
        low=100.0,
        close=200.0,
        spot_open=100.0,
        spot_high=200.0,
        spot_low=100.0,
        spot_close=200.0,
    )

    def source(symbol, t, four):
        return bars, bars

    hi, lo = bounds(5000, {"A": prior, "B": prior}, 0, {"A": item, "B": item}, 0.001, 0.002, source)
    assert hi == pytest.approx(5004 - 1.2) and lo == pytest.approx(5004 - 2.4)


def test_intrabar_proof_refines_only_a_wide_candle_and_preserves_boundaries():
    import numpy as np
    from concurrent_carry import replay

    d = pd.DataFrame(
        dict(
            timestamp=pd.date_range("2025-01-01", periods=210, freq="4h", tz="UTC"),
            spot_open=100.0,
            spot_high=100.0,
            spot_low=100.0,
            spot_close=100.0,
            open=100.0,
            close=100.0,
            low=100.0,
            high=100.0,
            mark_open=100.0,
            mark_high=100.0,
            funding_per_unit=0.01,
        )
    )
    d.loc[194, ["high", "spot_high"]] = 300.0
    orig, old = replay({"ADAUSDT": d}, "basis", True, 1)
    assert orig["halt"] == "daily"

    def exact(s, t, b):
        assert s == "ADAUSDT" and t == d.timestamp.iat[194].value // 10**6
        bars = np.full((240, 4), 100.0)
        bars[40:200] = 300.0
        return bars, bars

    res, rows = replay({"ADAUSDT": d}, "basis", True, 1, source=exact)
    assert not res["halt"] and len(res["refined"]) == 1
    assert rows[0]["start"] == old[0]["start"] and rows[0]["end"] == 209
    assert rows[0]["funding"] == pytest.approx(0.22)

    def wrong(s, t, b):
        return np.full((240, 4), 400.0), np.full((240, 4), 100.0)

    with pytest.raises(ValueError, match="invalid refinement"):
        replay({"ADAUSDT": d}, "basis", True, 1, source=wrong)


def test_entry_direction_signed_cost_funding_and_time_alignment():
    from demo_direction import observe, HOUR

    a = dict(symbol="ABCUSDT", owner="rule", time=HOUR, side=-1)
    prices = {i * HOUR: 100 for i in range(1, 80)}
    prices[6 * HOUR] = 90
    payments = {2 * HOUR: 99, 3 * HOUR: 1, 6 * HOUR: -0.2, 7 * HOUR: 99}
    x = observe(a, prices, payments, 4, 0, True)
    assert x["original"] == pytest.approx(1000 + 60 - 38)
    assert x["inverse"] == pytest.approx(-1000 - 180 - 38)
    assert x["cost"] == pytest.approx(38)
    assert x["original_funding"] == pytest.approx(60)
    assert x["gross"] == pytest.approx(1000)
    assert observe(a, prices, payments, 4, 1, False)["gross"] == 0
    for change in (dict(side=0), dict(owner="unattributed"), dict(time=-10)):
        with pytest.raises(ValueError):
            observe(dict(a, **change), prices, payments, 4, 0, False)


def test_entry_direction_rejects_missing_hours_or_funding_and_bad_rows():
    from demo_direction import validate, HOUR

    candles = [[i * HOUR, "100", "102", "99", "101", "1", i * HOUR + HOUR - 1] for i in range(8, 33)]
    payments = [
        dict(symbol="ABCUSDT", fundingTime=i * HOUR + 1, markPrice="110", fundingRate=".001")
        for i in (8, 16, 24, 32)
    ]
    p, f = validate("ABCUSDT", candles, payments, 8 * HOUR, 32 * HOUR)
    assert p[9 * HOUR] == 100 and f[24 * HOUR] == pytest.approx(0.11)
    for bad in (
        payments[:-1],
        payments[:1] + payments[2:],
        payments * 2,
        [dict(payments[0], fundingTime=8 * HOUR + 1000)] + payments[1:],
        [dict(payments[0], symbol="ETHUSDT")] + payments[1:],
        [dict(payments[0], fundingRate="NaN")] + payments[1:],
    ):
        with pytest.raises(ValueError):
            validate("ABCUSDT", candles, bad, 8 * HOUR, 32 * HOUR)
    for broken in (candles[1:], candles + candles[:1], [[*candles[0][:1], "0", *candles[0][2:]]] + candles[1:]):
        with pytest.raises(ValueError):
            validate("ABCUSDT", broken, payments, 8 * HOUR, 32 * HOUR)


def test_entry_direction_dates_and_symbols_are_not_independent_replications():
    from demo_direction import summarize

    rows = [dict(symbol=s, day=d, original=x) for s, d, x in (("A", 1, 6), ("A", 1, 6), ("B", 2, -7))]
    r = summarize(rows, "original")
    assert r["mean"] == pytest.approx(5 / 3)
    assert r["date_mean"] == -0.5 and r["worst_date_removed"] == -7
    assert r["worst_market_removed"] == -7 and not r["robust"]
    assert summarize(rows[:1], "original")["worst_market_removed"] is None


def test_entry_direction_all_scenarios_remain_pairwise_and_unapproved(tmp_path):
    import json
    from demo_direction import compare, HOUR

    rows = [
        dict(owner="a", symbol="ABCUSDT", time=9 * HOUR, side=1, open=True),
        dict(owner="b", symbol="ABCUSDT", time=10 * HOUR, side=-1, open=False),
        dict(owner="V43_GATE2_PROOF", symbol="OTHERUSDT", time=11 * HOUR, side=-1),
    ]
    candles = [[i * HOUR, "50", "51", "49", "50", "1", i * HOUR + HOUR - 1] for i in range(8, 97)]
    rates = [dict(symbol="ABCUSDT", fundingTime=i * HOUR, markPrice=50, fundingRate=0) for i in range(8, 97, 8)]
    for key, data in (("klines", candles), ("fundingRate", rates)):
        (tmp_path / f"ABCUSDT-{key}.json").write_text(json.dumps(data))
    result = compare(rows, tmp_path, 8 * HOUR, 96 * HOUR)
    assert result["entries_authorized"] is False and result["excluded"] == 1
    portfolio = result["groups"]["portfolio"]
    assert portfolio["observations"] == 2 and len(portfolio["cases"]) == 12
    for c in portfolio["cases"]:
        assert c["original"]["mean"] == c["inverse"]["mean"] == (-40 if c["stress"] else -20)
    with pytest.raises(ValueError, match="duplicate"):
        compare(rows + rows[:1], tmp_path, 8 * HOUR, 96 * HOUR)
    with pytest.raises(ValueError, match="immature"):
        compare([dict(rows[0], time=86 * HOUR)], tmp_path, 8 * HOUR, 96 * HOUR)


def test_time_exit_confirmation_must_be_settled_before_fading():
    from ha_time_exits import consider

    choices = consider(260, [1, -1], [1, 0], [2, 2], [100, 100], [100, 100], [100, 100])
    assert choices["one"] == (262, 0, 1, 2, 18)
    assert choices["fade_one"] == (262, 0, -1, 2, 18)
    assert choices["two"] == (262, 0, 1, 2, 1)
    assert "failed" not in choices
    changed = consider(260, [1, -1], [1, 0], [2, 3], [100, 100], [100, 100], [99, 101])
    assert changed["failed"] == (263, 1, 1, 3, 18)
    assert changed["fade_one"] == (262, 1, 1, 3, 18)
    assert consider(259, [1], [1], [2], [100], [100], [99]) == {}


def test_time_exit_qualification_rejects_count_concentration_and_weak_years():
    from ha_time_exits import passes

    row = dict(count=100, net=210, pf=2, dd=2, daily=1, halt=None, years={"2025": 160, "2026": 50}, trim=20)
    assert passes(row, [100, 200])
    assert not passes(row, [210])
    for diff in [
        dict(count=99),
        dict(trim=0),
        dict(pf=1.19),
        dict(dd=5),
        dict(daily=3),
        dict(halt="daily"),
        dict(years={"2025": 210}),
        dict(years={"2025": 210, "2026": 0}),
    ]:
        assert not passes(dict(row, **diff), [0])


def test_june_settlement_gap_requires_independent_matching_history():
    import pandas as pd
    from funding_pressure import verify_june_history

    times = [1782259200005, 1782288000005, 1782302400005]
    frame = pd.DataFrame(
        dict(calc_time=times, last_funding_rate=[0.001, -0.002, 0.003], funding_interval_hours=[4] * 3)
    )
    history = [
        dict(symbol="ALICEUSDT", fundingTime=t, fundingRate=r) for t, r in zip(times, frame.last_funding_rate)
    ]
    verify_june_history("ALICEUSDT", frame, history)
    for wrong in (
        history[:2],
        history + [history[0]],
        [dict(history[0], fundingRate=0.01)] + history[1:],
        [dict(history[0], symbol="BATUSDT")] + history[1:],
    ):
        with pytest.raises(ValueError):
            verify_june_history("ALICEUSDT", frame, wrong)
    with pytest.raises(ValueError):
        verify_june_history("ALICEUSDT", frame.iloc[1:], history)
    with pytest.raises(ValueError):
        verify_june_history("BATUSDT", frame, history)


def test_time_exit_refuses_a_fallback_that_silently_duplicates_both_masks(monkeypatch):
    from ha_time_exits import entries, one

    monkeypatch.setattr(one, "_CFG", {})
    with pytest.raises(ValueError, match="registered"):
        entries([])


def test_time_exit_no_overlap_or_final_boundary_lookahead():
    import pandas as pd
    from decimal import Decimal
    from types import SimpleNamespace
    from ha_time_exits import replay

    bars = [
        SimpleNamespace(
            timestamp=t,
            open=100,
            low=99,
            high=101,
            close=100,
            boundary_positive=0.01,
            boundary_negative=0,
            later_positive=0,
            later_negative=0,
        )
        for t in pd.date_range("2025-01-01", periods=7, freq="4h", tz="UTC")
    ]
    spec = dict(step=Decimal(1), low=Decimal(1), high=Decimal(2), floor=Decimal(5))
    plan = [(i, 0, 1, 1, 1) for i in range(7)]
    result, events = replay(["ABCUSDT"], [bars], [spec], plan, 0, True)
    assert result["count"] == 3 and result["net"] == pytest.approx(-1.26)
    assert result["funding"] == pytest.approx(-0.06)
    assert events[0]["exit"] < events[1]["entry"]
    bars[1].open = 92
    bars[1].low = 91
    row, events = replay(["ABCUSDT"], [bars], [spec], [(0, 0, 1, 1, 3)], 0, True)
    assert row["stop"] == 1 and events[0]["price"] == -8


def test_small_book_weekly_projection_and_premium_use_completed_bars():
    import numpy as np
    from concurrent_carry import forecast

    a = np.full(200, 0.00001)
    scores = forecast(a, 181, 0.003, small=True)
    assert scores["weekly"] == pytest.approx(60 * 6 * 0.00001)
    assert scores["premium"] == scores["persistence"]
    assert forecast(a, 181, 0.00199, small=True)["premium"] == 0
    a[180:] = 100
    assert forecast(a, 181, 0.003, small=True) == scores
    a[12:54] = -0.00001
    assert forecast(a, 181, 0.003, small=True)["weekly"] == pytest.approx(-60 * 6 * 0.00002)
    assert "weekly" not in forecast(a, 181, 0.003)


def test_small_book_cash_cap_filters_and_smaller_isolated_reserve():
    from concurrent_carry import replay, check_buffer

    d = pd.DataFrame(
        dict(
            timestamp=pd.date_range("2025-01-01", periods=210, freq="4h", tz="UTC"),
            spot_open=25.0,
            spot_high=25.0,
            spot_low=25.0,
            spot_close=25.0,
            open=25.0,
            close=25.0,
            low=25.0,
            high=25.0,
            mark_open=25.0,
            mark_high=25.0,
            funding_per_unit=0.005,
        )
    )
    market = {s + "USDT": d for s in "AVAX ADA DOT ETC NEAR XRP LTC UNI TRX".split()}
    out, rows = replay(market, "weekly", True, 0, small=True)
    assert len(rows) == out["peak_active"] == 8 and not out["halt"]
    assert all(0 < r["units"] * r["spot"] <= 75 for r in rows)
    assert replay(market, "premium", True, 0, small=True)[0]["count"] == 0
    with pytest.raises(ValueError, match="unknown"):
        replay(market, "premium", True, 0)
    h = dict(spot=75, future=75, units=1, opening=0.3, funding=0)
    check_buffer(600, h, 0.0014)
    with pytest.raises(ValueError, match="margin"):
        check_buffer(600, h, 0.0014, budget=550)


def test_turnover_holds_only_small_debits_until_month_or_exit_cost_breached():
    from concurrent_carry import funding_exit

    assert funding_exit({"week": -0.0004, "funding": 0.001}, False)
    assert not funding_exit({"week": -0.0004, "funding": 0.001}, True)
    assert funding_exit({"week": 0.0002, "funding": 0}, True)
    assert funding_exit({"week": -0.0033, "funding": 0.003}, True)


def test_turnover_reverses_provisional_exit_cost_and_splits_year_boundary_funding():
    from carry_turnover import attribute

    d = pd.DataFrame(
        dict(
            timestamp=pd.date_range("2025-12-31 16:00", periods=4, freq="4h", tz="UTC"),
            spot_open=[100, 101, 101, 105],
            open=[100, 100, 102, 103],
            spot_close=[101, 102, 105, 99],
            close=[100, 101, 103, 200],
            funding_per_unit=[500, 0.1, -0.2, 0.1],
        )
    )
    row = dict(symbol="S", start=0, end=3, units=1, spot=100, future=100)
    y1 = 1 + 0.1 - (200 + 102 + 101) * 0.0009 - 0.202 - 0.1005
    total = 2 - 0.2 - (200 + 105 + 103) * 0.0009 - 0.205 - 0.1015
    row.update(net=total)
    annual = {"2025": y1, "2026": total - y1}
    r = attribute({"S": d}, [row], annual, True)
    assert r["2025"]["funding"] == pytest.approx(0.1)
    assert r["2026"]["funding"] == pytest.approx(-0.1)
    assert r["2026"]["extra_debit"] == pytest.approx(-0.2)
    assert r["2026"]["fees"] == pytest.approx(-0.004)
    assert r["2026"]["basis"] == pytest.approx(1)
    with pytest.raises(ValueError):
        attribute({"S": d}, [dict(row, net=0)], annual, True)
    with pytest.raises(ValueError):
        attribute({"S": d}, [row], dict(annual, **{"2025": 0}), True)


def test_paper_funding_lagged_receipts_reject_gaps_and_after_cutoff():
    from paper_funding import projection, history_window

    day = 20000 * 86400000
    lo, hi = history_window(day)
    payment = lambda t: dict(symbol="ADAUSDT", fundingTime=t + 1, fundingRate=".0001", markPrice="1")
    rows = [payment(i) for i in range(lo + 4 * 3600000, hi + 1, 8 * 3600000)]
    assert len(rows) == 90
    score = projection("ADAUSDT", day, rows)
    assert score["eligible"] and score["funding_bps"] == pytest.approx(180)
    assert score["week_bps"] == pytest.approx(21)
    for invalid in [
        rows[:-1],
        rows + rows[-1:],
        rows[:-1] + [payment(day)],
        rows[::-1],
        [dict(rows[0], symbol="XRPUSDT")] + rows[1:],
    ]:
        with pytest.raises(ValueError):
            projection("ADAUSDT", day, invalid)
    rows[-1] = dict(rows[-1], fundingRate="-.002")
    assert not projection("ADAUSDT", day, rows)["eligible"]


def test_paper_funding_depth_and_mark_keep_original_quantity_and_all_debits():
    from paper_funding import value

    def pair(t):
        return {
            k: dict(
                started_ms=t,
                received_ms=t + 300,
                server_ms=t,
                book=dict(
                    T=t, lastUpdateId=12, bids=[["99", "1"], ["98", "20"]], asks=[["101", "1"], ["102", "20"]]
                ),
            )
            for k in ("spot", "futures")
        }

    day = 20000 * 86400000
    t = day + 20000
    first = pair(t)
    later = pair(t + 7 * 86400000 + 1000)
    rows = [
        dict(fundingTime=day + i * 8 * 3600000 + 2, markPrice=100, fundingRate=-0.001, symbol="ADAUSDT")
        for i in range(1, 22)
    ]
    r = value("ADAUSDT", first, later, rows, 0.5)
    assert r["gross"] == pytest.approx(-2)
    assert r["funding"] == pytest.approx(-1.05)
    assert r["stress_net"] == pytest.approx(-2 - 2.1 - 0.15 - 0.18)
    for other, bad in [(later, rows[:-1]), (pair(t + 1000), []), (first, [])]:
        with pytest.raises(ValueError):
            value("ADAUSDT", first, other, bad, 0.5)


def test_paper_funding_pinned_quotes_and_no_early_or_substituted_followup(monkeypatch):
    import json
    from pathlib import Path
    import paper_funding as w

    raw = (Path(w.__file__).parent / "research/small_funding/dec30.json").read_bytes()
    summary = w.assess(json.loads(raw))
    assert summary["entries_authorized"] is False and summary["orders"] == 0
    rows = summary["records"]
    assert len(rows) == 18 and all("roundtrip" in r for r in rows.values())
    assert sum(r["eligible"] for r in rows.values()) == 10 and sum(r["covered"] for r in rows.values()) == 9
    assert not rows["NEARUSDT"]["covered"] and rows["NEARUSDT"]["eligible"]
    monkeypatch.setattr(w, "capture", lambda s: pytest.fail("premature quote"))
    monkeypatch.setattr(w.time, "time", lambda: 1798632600)
    with pytest.raises(ValueError, match="changed source"):
        w.follow(raw + b" ")
    with pytest.raises(ValueError, match="not mature"):
        w.follow(raw)


def test_pinned_paper_controls_cannot_relabel_or_backdate_previous_windows(tmp_path, monkeypatch):
    from prospective_control import run, source
    from matched_control import replay
    import json

    path, digest = source("dec30")
    saved = path.with_name("control.json")
    now = pd.Timestamp("2026-12-31T12:00:00Z")
    monkeypatch.setattr("prospective_control._now", lambda: now)
    result = run(replay=saved, window="dec30")
    assert result["source_sha256"] == digest
    assert result["means"]["countertrend"] == result["means"]["long_only"]
    assert result["above_all_controls"] is False
    check = replay(saved, window="dec30")
    assert check["assignments"] == 1 and not check["robust_excess"]
    assert check["excess_pct"] == 0 and check["longs"] == 12
    assert run(window="dec31")["ready_at"] == "2027-01-01T07:33:00+00:00"
    with pytest.raises(ValueError):
        run(replay=saved, window="dec29")
    with pytest.raises(ValueError, match="pending"):
        run(output=tmp_path / "early", window="dec31")
    with pytest.raises(ValueError):
        source("../dec31")
    doc = json.loads(saved.read_text())
    doc["result"]["source_sha256"] = source("dec29")[1]
    bad = tmp_path / "altered.json"
    bad.write_text(json.dumps(doc))
    with pytest.raises(ValueError):
        run(replay=bad, window="dec30")


def test_external_panel_uses_timing_only_and_stops_after_twelfth_market():
    from carry_external import cohort

    universe = [f"C{i:02d}" for i in range(16)]
    expected = (0, 28800000)
    calls = []

    def read(s):
        calls.append(s)
        return [0, 1] if s == universe[1] else [0, 28800999]

    picked, exclusions = cohort(reversed(universe), read, expected)
    assert picked == universe[:1] + universe[2:13] and calls == universe[:13]
    assert list(exclusions) == [universe[1]]
    for bad in [[0], [0, 28801000], [0, 28800000, 28800000], [28800000, 0]]:
        assert not cohort(["S"], lambda s: bad, expected)[0]
    with pytest.raises(OSError):
        cohort(["A", "B"], lambda s: (_ for _ in ()).throw(OSError()), expected)


def test_external_panel_must_clear_both_controls_and_both_delays():
    from carry_external import accepted

    control = dict(net=30, halt=None)
    metrics = dict(
        halt=None,
        net=40,
        annual={"2024": 10, "2025": 20, "2026": 10},
        count=100,
        pf=1.2,
        drawdown=4.99,
        daily=2.99,
        excluding_top_two=10,
    )
    cases = {k: dict(reduced=metrics, original=control, passive=control) for k in ("stress0", "stress1")}
    assert accepted(cases, 8)
    assert not accepted(cases, 7)
    for key, value in [
        ("reduced", dict(metrics, count=99)),
        ("original", dict(control, net=41)),
        ("passive", dict(control, net=40)),
        ("original", dict(control, halt="daily")),
    ]:
        assert not accepted(dict(cases, stress1=dict(cases["stress1"], **{key: value})), 8)


def test_external_panel_checks_explicit_lot_constraints_and_raw_digests(tmp_path):
    import copy
    import json
    from pathlib import Path
    from concurrent_carry import amount
    import carry_external as mod

    meta = json.loads((Path(mod.__file__).parent / "carry_external_filters.json").read_text())
    q = amount("CELRUSDT", 0.1, 0.1002, cap=75, catalog=meta)
    assert 5 <= q * 0.1 <= q * 0.1002 <= 75
    invalid = copy.deepcopy(meta)
    invalid["CELRUSDT"]["perp"]["status"] = "SETTLING"
    with pytest.raises(ValueError):
        amount("CELRUSDT", 0.1, 0.1002, cap=75, catalog=invalid)
    bad = tmp_path / "invalid"
    bad.write_bytes(b"x")
    with pytest.raises(ValueError, match="digest"):
        mod.checked(bad, "0" * 64)


def test_external_cash_independent_decimal_check_rejects_reuse_and_boundary_errors():
    from carry_external import verify_cash

    d = pd.DataFrame(dict(spot_open=[100, 100, 102], open=[100, 100, 101], funding_per_unit=[10, 0.05, -0.01]))
    t = dict(
        symbol="S",
        start=0,
        end=2,
        units=0.5,
        spot=100,
        future=100,
        funding=0.015,
        basis=0.5,
        costs=0.3326,
        net=0.1824,
    )
    frames = {"S": d}
    verify_cash(frames, [t], True, 0.1824)
    for change in (dict(funding=0.02), dict(spot=98), dict(net=0.2), dict(end=3), dict(units=0)):
        with pytest.raises(ValueError):
            verify_cash(frames, [dict(t, **change)], True, 0.1824)
    with pytest.raises(ValueError, match="overlap"):
        verify_cash(frames, [t, t], True, 0.3648)
    with pytest.raises(ValueError, match="total"):
        verify_cash(frames, [t], True, 0.3)


def test_rolling_payback_excludes_entry_includes_midpoint_and_blocks_lookahead():
    from types import SimpleNamespace
    from carry_payback import gate

    rows = [
        SimpleNamespace(spot_open=100, open=100, spot_close=100, close=100, funding_per_unit=0) for i in range(183)
    ]
    rows[0].funding_per_unit = 20
    rows[180].funding_per_unit = 20
    rows[181].spot_close = 1000
    assert not gate(rows, 181, "month")
    rows[89].funding_per_unit = 0.85
    rows[90].funding_per_unit = -0.05
    assert gate(rows, 181, "month")
    assert not gate(rows, 181, "halves")
    rows[90].funding_per_unit = 0.34
    assert gate(rows, 181, "halves")
    rows[89].spot_close = 99
    assert not gate(rows, 181, "halves")
    assert gate(rows, 181, "month")
    with pytest.raises(ValueError):
        gate(rows, 180, "month")
    with pytest.raises(ValueError):
        gate(rows, 181, "other")


def test_rolling_payback_does_not_double_count_shock_or_ignore_exit_prices():
    from types import SimpleNamespace
    from carry_payback import gate

    rows = [
        SimpleNamespace(spot_open=100, open=100, spot_close=100, close=100, funding_per_unit=0) for i in range(181)
    ]
    rows[88].funding_per_unit = 0.81
    rows[179].funding_per_unit = -0.08
    assert not gate(rows, 181, "month")
    rows[179].funding_per_unit = 0
    assert gate(rows, 181, "month")
    rows[179].spot_close = rows[179].close = 200
    assert not gate(rows, 181, "month")


def _hourly_path():
    d = pd.DataFrame(dict(timestamp=pd.date_range("2024-01-01", periods=73, freq="h", tz="UTC")))
    for k in ("open", "high", "low", "close"):
        d[k] = 100.
    d["funding_per_unit"] = 0.
    d["volume"]=1.
    d.loc[[0, 8, 16, 24, 32, 40], "funding_per_unit"] = [100., .1, -.2, .1, .1, .1]
    return d


def test_exit_after_payment_not_at_payment_and_no_entry_credit():
    from ha_payment_exits import settle
    from funding_pressure import Risk
    d = _hourly_path()
    for rule, hours, funding in (("clock", 25, 0), ("debits", 41, -.2), ("day", 24, 0)):
        r = settle(list(d.itertuples()), 1., 5., rule, False, Risk())
        assert r["hours"] == hours and r["funding"] == pytest.approx(funding)
        assert r["net"] == pytest.approx(funding - .2)
    d.loc[32, "funding_per_unit"] = 0.
    assert settle(list(d.itertuples()), 1., 5., "debits", True, Risk())["hours"] == 72


def test_hourly_bracket_gaps_and_ambiguous_price_paths():
    from ha_payment_exits import settle
    from funding_pressure import Risk
    d = _hourly_path()
    d.loc[1, ["high", "low"]] = [111., 89.]
    for side in (1., -1.):
        r = settle(list(d.itertuples()), side, 5., "clock", False, Risk())
        assert r["gross"] == -5 and r["reason"] == "stop"
    d.loc[1, "open"] = 89.
    assert settle(list(d.itertuples()), 1., 5., "clock", False, Risk())["gross"] == -11
    assert settle(list(d.itertuples()), -1., 5., "clock", False, Risk())["gross"] == 10


def test_payment_exit_waits_for_reopening_including_at_cap():
    from ha_payment_exits import settle
    from funding_pressure import Risk
    for rule,deadline in [("bracket",72), ("day",24), ("clock",25)]:
        d = _hourly_path()
        d.loc[73] = d.loc[1]
        d.loc[73,"timestamp"] = d.timestamp.iloc[72] + pd.Timedelta(hours=1)
        d.loc[deadline,"volume"] = 0
        d.loc[deadline+1,["open","high","low","close"]] = 98.
        r = settle(list(d.itertuples()), 1., 5., rule, False, Risk())
        assert r["hours"] == deadline + 1 and r["gross"] == -2


def test_pair_differential_uses_only_prior_prices_and_both_subwindows():
    import numpy as np
    from funding_difference import picks
    prices = np.repeat((100 + np.sin(np.arange(200) / 3))[:, None], 3, axis=1)
    flows = np.zeros_like(prices)
    flows[[156, 178], 2] = .25
    flows[[156, 178], 1] = .1
    assert picks(prices, flows, 186) == {"rank": (0, 2), "covered": (0, 2)}
    prices[186:] = np.nan
    flows[186:] = np.nan
    assert picks(prices, flows, 186)["covered"] == (0, 2)
    flows[156] = 0
    assert not picks(prices, flows, 186)
    with pytest.raises(ValueError):
        picks(prices, flows, 180)


def test_pair_differential_rejects_ties_and_unrelated_markets():
    import numpy as np
    from funding_difference import picks
    prices = np.repeat((100 + np.sin(np.arange(200) / 3))[:, None], 3, axis=1)
    cash = np.zeros_like(prices)
    cash[[156, 178], 2] = .1
    assert not picks(prices, cash, 186)
    prices[:, 1] = 200 - prices[:, 0]
    assert picks(prices, cash, 186) == {"rank": (0, 2)}


def test_differential_decision_requires_full_comparison_and_year_by_year_stress():
    from copy import deepcopy
    from funding_difference import qualifies

    clean = {label: dict(halt=None, count=100, matched=100, pf=1.2, minus_two=1,
                         paired_advantage=2, annual={"2025": 2, "2026": 3})
             for label in ("base", "stress", "delay")}
    assert qualifies(clean, 100)
    for field, value in (("count", 99), ("matched", 98), ("halt", "daily_bound"),
                         ("pf", 1.19), ("paired_advantage", 0), ("minus_two", 0),
                         ("annual", {"2025": -1, "2026": 3})):
        changed = deepcopy(clean)
        changed["delay"][field] = value
        assert not qualifies(changed, 100)


def test_differential_controls_must_reverse_the_same_quantities():
    from funding_difference import compare

    original = dict(start="2025-01-02", markets=["A", "B"], qty=[1.0, -2.0], net=1.)
    control = dict(start="2025-01-02", markets=["B", "A"], qty=[2.0, -1.0], net=-2.)
    assert compare([original], [control]) == 3.
    with pytest.raises(ValueError):
        compare([original], [dict(control, qty=[2.1, -1.0])])


def test_diversified_pair_cannot_reuse_a_reserved_asset():
    import numpy as np
    from funding_diversified import rank

    p = np.repeat((100 + np.sin(np.arange(200) / 3))[:, None], 4, axis=1)
    f = np.zeros_like(p)
    f[[156, 178]] = [0., .1, .5, .9]
    assert rank(p, f, 186, set()) == (0, 3)
    assert rank(p, f, 186, {0, 3}) == (1, 2)
    assert rank(p, f, 186, {2, 3}) is None


def test_diversification_rejects_holes_and_off_grid_settlements():
    from funding_diversified import aligned_calendar
    assert aligned_calendar([0, 14400001, 28800002], [0, 28800000])
    assert not aligned_calendar([0, 14400001], [0, 28800000])
    assert not aligned_calendar([0, 3600000, 28800000], [0, 28800000])
    assert not aligned_calendar([0, 1, 28800000], [0, 28800000])


def _matched_portfolio():
    import numpy as np
    from funding_diversified import portfolio, audit

    grid = pd.date_range("2025-01-01", periods=60, freq="4h", tz="UTC")
    p = np.full((len(grid), 6), 100.)
    dataset = grid, list("ABCDEF"), [], (p, p.copy(), p.copy(), np.zeros_like(p))
    orders = {i*6: ([i*2, i*2+1], np.array([.4, -.4])) for i in range(3)}
    return portfolio, audit, dataset, orders


def test_three_slots_pay_own_costs_and_exclude_entry_in_same_portfolio():
    portfolio, audit, data, orders = _matched_portfolio()
    charges = data[3][3]
    charges[0, 0] = 50.
    charges[30, 0] = 1.
    charges[30, 5] = .5
    args = data, orders, 3, True, False
    r, rows = portfolio(*args)
    assert r["cost"] == pytest.approx(.96)
    assert r["funding"] == pytest.approx(-.6)
    assert r["net"] == pytest.approx(-1.56)
    assert r["count"] == 3 and r["halt"] is None
    audit(*args, r, rows)
    rows[1]["net"] += .01
    with pytest.raises(ValueError):
        audit(*args, r, rows)


def test_combined_adverse_bound_halts_before_any_further_entry():
    portfolio, audit, data, orders = _matched_portfolio()
    data[3][2][7, 1] = 350.
    data[3][2][7, 3] = 350.
    args = data, orders, 3, True, False
    r, rows = portfolio(*args)
    assert r["count"] == 2 and r["halt"] == "daily"
    assert all(x["end"] == 8 and x["reason"] == "halt" for x in rows)
    audit(*args, r, rows)


def test_overlap_in_reversed_control_and_reopening_too_early_are_rejected():
    portfolio, audit, data, orders = _matched_portfolio()
    orders[6] = orders[0]
    with pytest.raises(ValueError):
        portfolio(data, orders, 3, False, True)
    data[3][2][1, 1] = 150.
    args = data, orders, 3, False, False
    r, rows = portfolio(*args)
    assert rows[0]["reason"] == "guard"
    with pytest.raises(ValueError, match="exposure"):
        audit(*args, r, rows)


def test_ichimoku_replay_keeps_stop_gaps_and_both_signs_of_funding():
    from cloud_transfer import bracket
    from funding_pressure import Risk
    d = _hourly_path().iloc[:19].copy()
    d["timestamp"] = pd.date_range("2024-01-01", periods=19, freq="4h", tz="UTC")
    d["funding_per_unit"] = 0.
    d.loc[[0,1,2,3],"funding_per_unit"] = [15., .2, -.3, .1]
    d.loc[3,["open","low"]] = 93.
    row = bracket(list(d.itertuples()), 1., 5., True, Risk())
    assert row["funding"] == pytest.approx(-.3)
    assert row["gross"] == -7 and row["reason"] == "stop"
    assert row["net"] == pytest.approx(-7 - .3 - .002*193)


def test_ichimoku_replay_cannot_award_ambiguous_target_or_exit_bar_extreme():
    from cloud_transfer import bracket
    from funding_pressure import Risk
    d = _hourly_path().iloc[:19].copy()
    d["timestamp"] = pd.date_range("2024-01-01", periods=19, freq="4h", tz="UTC")
    d.loc[18,["low","high"]] = [85., 115.]
    assert bracket(list(d.itertuples()), -1., 5., False, Risk())["reason"] == "cap"
    d.loc[17,["low","high"]] = [85., 115.]
    assert bracket(list(d.itertuples()), -1., 5., False, Risk())["gross"] == -5


def test_registered_ichimoku_masks_do_not_depend_on_future_bars(monkeypatch):
    import numpy as np
    from cloud_transfer import cloud, signals

    close = 100. + np.sin(np.arange(400) / 8)
    d = pd.DataFrame(dict(high=close + 1, low=close - 1, close=close))
    original = signals(d)
    assert np.any(original[0][260:])
    for item in original[:2]:
        assert not np.any(item[:260])
    d.iloc[320:] += 45
    revised = signals(d)
    for before, after in zip(original, revised, strict=True):
        np.testing.assert_array_equal(before[:320], after[:320])
    monkeypatch.setattr(cloud, "signal_masks", lambda df: (df.close > 0, df.close < 0))
    with pytest.raises(ValueError, match="disagreement"):
        signals(d)


def test_demo_signal_union_does_not_inflate_agreement_by_flat_rows():
    from demo_signal_parity import counts

    r = counts([0, 1, 0, -1, 1], [0, 0, 1, -1, -1])
    assert r == dict(active=4, same=1, demo_only=1, reference_only=1, opposite=1)
    with pytest.raises(ValueError):
        counts([0, 1], [1])
    with pytest.raises(ValueError):
        counts([2], [0])


def test_demo_signal_parity_uses_only_the_preceding_closed_candle():
    from demo_signal_parity import prior, END, FOUR

    assert prior(END) == 335 and prior(END - 1) == 334
    assert prior(END - 335 * FOUR) == 0
    for fill in (END - 335 * FOUR - 1, END + FOUR):
        with pytest.raises(ValueError):
            prior(fill)


def test_demo_signal_parity_rejects_bad_source_clocks_and_prices():
    import json
    from demo_signal_parity import FOUR, START, frame

    rows = [[START+i*FOUR, 1, 2, 1, 2, 0, START+(i+1)*FOUR-1, 0, 0, 0, 0, 0] for i in range(934)]
    assert len(frame(json.dumps(rows))) == 934
    for j, value in ((0, START), (6, START), (2, .5), (4, "nan"), (5, -1)):
        bad = [row[:] for row in rows]
        bad[-1][j] = value
        with pytest.raises(ValueError):
            frame(json.dumps(bad))


def test_demo_signal_parity_excludes_open_episodes_and_requires_closed_totals(monkeypatch):
    import demo_signal_parity as feed

    key = "ichimoku_trend_raw"
    test = [dict(owner=key, time=i, side=1, demo=1, reference=i%2, symbol="A",
                 open=(i==2), net=i-10) for i in range(3)]
    monkeypatch.setattr(feed, "private_directions", lambda _, entries: entries)
    result = feed.attribute(None, test, {key:(2,-19)})
    assert result == {"same_net":-9, "reference_mismatch_net":-10,
                      "same_count":1,"reference_mismatch_count":1}
    with pytest.raises(ValueError):
        feed.attribute(None, test, {key:(2,-18)})


def test_demo_agreement_requires_observed_funding_on_every_eight_hour_boundary():
    from demo_agreement import payments

    hours = 3600000
    rows = [dict(symbol="BTCUSDT", fundingTime=n * hours, fundingRate=".0005",
                 markPrice="100") for n in (0,4,8)]
    assert payments("BTCUSDT",rows,{},0,12*hours) == {0:.05,4*hours:.05,8*hours:.05}
    with pytest.raises(ValueError):
        payments("BTCUSDT",rows[:-1],{},0,12*hours)
    with pytest.raises(ValueError):
        payments("ETHUSDT",rows,{},0,12*hours)
    rows[1]["markPrice"] = None
    with pytest.raises(ValueError):
        payments("BTCUSDT",rows,{},0,12*hours)
    assert payments("BTCUSDT",rows,{4*hours:90.},0,12*hours)[4*hours] == pytest.approx(.045)


def test_demo_agreement_cannot_replace_a_rejected_trade():
    from demo_agreement import offer

    choices = [("AAA", 1, 0, .08), ("BBB", -1, -1, .05)]
    assert offer(choices, set()) == ("AAA",1,False)
    assert offer(choices, {"AAA"}) == ("BBB",-1,True)
    assert offer(choices, {"AAA","BBB"}) is None


def test_demo_agreement_utc_settlements_not_relative_to_the_window_start():
    from demo_agreement import payments, HOUR

    x = dict(symbol="AAA", fundingTime=8*HOUR, fundingRate="-.002", markPrice="50")
    assert payments("AAA", [x], {}, 4*HOUR, 16*HOUR) == {8*HOUR: -.1}
    with pytest.raises(ValueError):
        payments("AAA", [x,x], {}, 4*HOUR, 16*HOUR)


def test_filtered_demo_books_omit_rejections_without_replacing_or_changing_cash():
    from demo_agreement import simulate, check
    from types import SimpleNamespace

    bars = [SimpleNamespace(low=99.,high=101.,open=100.,close=100.,funding=.1 if i==8 else 0.)
            for i in range(336)]
    panel = {"AAA":dict(bars=bars),"BBB":dict(bars=bars)}
    orders = {8:dict(sym="AAA",entry=100.,qty=1.,dist=3.,confirmed=True),
              7:dict(sym="BBB",entry=100.,qty=-1.,dist=3.,confirmed=False)}
    full, yes, no = [simulate(panel,orders,kind,True) for kind in ("all","confirmed","discarded")]
    check(full[1],yes[1],no[1])
    assert full[0]["net"] == pytest.approx(-.7)
    assert yes[0]["net"] == pytest.approx(-.4)
    assert no[0]["net"] == pytest.approx(-.3)
    yes[1][0]["end"] += 1
    with pytest.raises(ValueError):
        check(full[1],yes[1],no[1])


def test_inverse_raw_uses_wider_stop_budget_on_every_arm():
    from demo_cross_fade import resize
    from decimal import Decimal

    spec = dict(step=Decimal(".01"),low=Decimal(".01"),high=Decimal("100"),floor=Decimal("5"))
    offer = dict(sym="A",entry=100.,dist=5.,qty=1.,confirmed=True)
    matched = resize(offer,spec)
    assert matched["raw"]["qty"] == .47
    assert matched["mirror"]["qty"] == matched["opposite"]["qty"] == -.47
    assert matched["mirror"]["dist"] == 10. and matched["raw"]["dist"] == 5.
    assert resize(offer,dict(spec,floor=Decimal("50"))) is None


def test_inverse_raw_uses_original_stop_as_target_even_on_gap():
    from demo_agreement import step
    from types import SimpleNamespace

    pos = dict(entry=100.,qty=-.47,dist=10.,funding=0.,reward=.5)
    b = SimpleNamespace(open=93.,low=90.,high=102.,close=102.,funding=0.)
    r = step(pos,1,b,True)[2]
    assert r["reason"]=="target" and r["gross"]==pytest.approx(.47*5)


def test_demo_fade_validation_distinguishes_freeze_from_scoring():
    from demo_fade_validation import timing, FIRST, ASOF, FINAL, HISTORY, WINDOW

    assert timing(ASOF+1, "freeze") is True
    assert timing(FINAL, "score") is True
    for t,phase in ((ASOF-1,"freeze"),(FIRST,"freeze"),(FINAL-1,"score"),(FINAL,"other")):
        with pytest.raises(ValueError):
            timing(t,phase)
    ends=sorted(HISTORY.values())
    assert len(ends)==4 and all(b-a==WINDOW for a,b in zip(ends,ends[1:]))
    assert ends[-1]+2*WINDOW == ASOF


def test_paper_seal_rejects_replacement_and_early_read(tmp_path, monkeypatch):
    import demo_fade_validation as protocol
    import json

    base = protocol.original()
    assert base["record"]["entries_authorized"] is False
    monkeypatch.setattr(protocol.time, "time", lambda: (protocol.FINAL-1)/1000)
    with pytest.raises(ValueError, match="window"):
        protocol.score(tmp_path)
    base["record"]["first"] = "CHANGED"
    base["commitment"] = protocol.digest(base["record"])
    fake = tmp_path / "changed.json"
    fake.write_text(json.dumps(base))
    monkeypatch.setattr(protocol, "SEAL", fake)
    with pytest.raises(ValueError, match="published seal"):
        protocol.original()


def test_year_boundary_controls_keep_the_losing_paper_day_and_next_pin(tmp_path, monkeypatch):
    import json
    from prospective_control import run, source
    from matched_control import replay

    monkeypatch.setattr("prospective_control._now", lambda: pd.Timestamp("2027-01-01T09:00:00Z"))
    control = source("dec31")[0].with_name("control.json")
    result = run(replay=control, window="dec31")
    assert result["orders"] == 0 and result["above_all_controls"] is False
    assert result["means"]["long_only"] < result["means"]["countertrend"] < 0 < result["means"]["momentum"]
    matched = replay(control, window="dec31")
    assert matched == json.loads(control.with_name("matched.json").read_text())
    assert (matched["assignments"], matched["at_least_as_good"]) == (66, 14)
    assert run(window="jan01")["ready_at"] == "2027-01-02T08:16:00+00:00"
    with pytest.raises(ValueError, match="pending"):
        run(output=tmp_path / "too_early", window="jan01")
    assert not (tmp_path / "too_early").exists()
    monkeypatch.setattr("prospective_control._now", lambda: pd.Timestamp("2027-01-03T01:00:00Z"))
    with pytest.raises(ValueError):
        run(replay=control, window="jan01")


def test_closed_crossover_prefix_matches_full_immutable_scheduler():
    from types import SimpleNamespace
    from decimal import Decimal
    from demo_agreement import schedule
    from demo_cross_fade import KEY, resize
    from demo_fade_checkpoint import decisions

    spec = {k: Decimal(v) for k, v in (("step", ".01"), ("low", ".01"), ("high", "10"), ("floor", "5"))}
    panel = {}
    for j, s in enumerate(("A", "B", "C")):
        bars = [SimpleNamespace(open=25 + i / 100, close=25.0, atr=1.0 + j / 4) for i in range(336)]
        mask = [(-1 if i % 2 else 1) if (i + j) % 4 == 0 else 0 for i in range(336)]
        panel[s] = dict(spec=spec, bars=bars, demo={KEY: mask}, reference={KEY: [0] * 336})
    for lag in [0, 1]:
        full = schedule(panel, KEY, lag)
        for n in (1, 2, 3, 4, 10, 99, 314, 333, 336):
            prefix = {s: dict(spec=spec, bars=p["bars"][:n], demo={KEY: p["demo"][KEY][:n]})
                      for s, p in panel.items()}
            result = decisions(prefix, lag)
            expected = {t: resize(info, spec) for t, info in full.items() if t < n}
            assert {r["bar"]: r["arms"] for r in result if r["state"] == "priced"} == expected
            for r in result:
                if r["bar"] >= n:
                    assert r["state"] == "awaiting_open" and "arms" not in r
                    assert r["bar"] < n + 2 + lag
            assert all(x["bar"] <= 317 for x in result)


def test_crossover_checkpoint_rejects_missing_or_revised_prefix_and_premature_receipts():
    from demo_fade_checkpoint import extend, check_times
    from demo_fade_validation import ASOF, FOUR, FINAL

    assert extend({"A": [[1]]}, {"A": [[1], [2]]}) is None
    for changed in ({"A": [[0], [2]]}, {"B": [[1], [2]]}, {"A": []}, {"A": [[1]]}):
        with pytest.raises(ValueError):
            extend({"A": [[1]]}, changed)
    cut = ASOF + 5 * FOUR
    assert check_times(cut + 1, cut + 2, cut + 3) == cut
    for times in [(cut + 1, cut, cut + 2), (cut, cut + 2, cut + 1), (cut - 1, cut, cut),
                  (FINAL, FINAL, FINAL), (ASOF, ASOF, ASOF)]:
        with pytest.raises(ValueError):
            check_times(*times)


def test_pair_features_exclude_the_whole_decision_bar_and_match_regression():
    import numpy as np
    from pair_stress import features, choose

    rng = np.random.default_rng(787)
    r = rng.normal(0, .01, size=(180, 1)) + rng.normal(0, .002, size=(180, 4))
    px = np.vstack([np.ones(4), np.exp(r.cumsum(axis=0)), np.ones((2, 4))])
    hi = np.maximum(px, np.roll(px, -1, axis=0))
    hi[179, 2] *= 1.3
    a = features(px, hi, 181)
    assert a["rejection"][2] < -10
    assert choose(["D", "B", "C", "A"], a, "rejection", set()) == [3, 2]
    assert choose(["D", "B", "C", "A"], a, "rejection", {2}) is None
    med = np.median(r, axis=1)
    X = np.column_stack([np.ones(len(r)), med])
    residual = r - X @ np.linalg.lstsq(X, r, rcond=None)[0]
    idx = med.argsort()
    assert np.allclose(a["resilience"], residual[idx[:18]].mean(0) - residual[idx[-18:]].mean(0))
    px[181:] = 1000
    hi[180:] = 9000
    b = features(px, hi, 181)
    for k in a:
        assert np.array_equal(a[k], b[k])
    with pytest.raises(ValueError):
        features(px, hi, 180)


def test_pair_stress_vetoes_a_single_bad_panel_year_or_concentration():
    from pair_stress import qualifies
    from copy import deepcopy

    candidate = dict(count=100, net=12, halt=None, pf=1.2, minus_two=1, without_worst_case=1,
                     annual={"2024": 3, "2025": 5, "2026": 4}, dd=4.99, daily=2.99)
    panel = {k: dict(test=candidate, reverse=dict(candidate, net=8)) for k in ["base", "stress", "delay"]}
    assert qualifies(panel)
    for bad in [dict(net=8), dict(pf=1.19), dict(daily=3), dict(dd=5), dict(halt="daily"), dict(count=99),
                dict(without_worst_case=0), dict(minus_two=0), dict(annual={"2024": 0, "2025": 3, "2026": 9})]:
        other = deepcopy(panel)
        other["delay"]["test"] = dict(candidate, **bad)
        assert not qualifies(other)
    assert not qualifies({"base": panel["base"]})


def test_extended_carry_requires_intact_receipts_and_strictly_later_marks():
    from carry_progress import extension

    old = [{"symbol": "B", "fundingTime": 123, "fundingRate": "0.1", "markPrice": "25.0"}]
    extension(old, old + [dict(old[0], fundingTime=456)], 1, 2)
    for changed in [[], [dict(old[0], markPrice="26")], [dict(old[0], fundingRate="-0.1")]]:
        with pytest.raises(ValueError, match="revised"):
            extension(old, changed, 1, 2)
    with pytest.raises(ValueError, match="time"):
        extension(old, old, 1, 1)


def test_archived_paired_books_reconcile_all_cash_and_keep_marks_separate():
    import json
    from carry_progress import snapshot, ROOT

    doc = snapshot()
    assert doc == json.loads((ROOT / "jan01_forward" / "carry.json").read_text())
    assert doc["status"] == "OBSERVATION_ONLY"
    for venue, count, payments in (("reference", 6, 31), ("demo", 2, 13)):
        rows = doc[venue]
        assert len(rows) == count
        for row in rows.values():
            assert row["receipts"] == payments
            assert row["net"] == pytest.approx(row["funding"] + row["gross"] - row["fees"])
            assert row["stress_net"] < row["net"] < 0
            assert row["funding_since_prior"] + row["basis_since_prior"] - row["fee_change"] == pytest.approx(
                row["net"] - row["prior_net"])


def _protection_gap():
    from protection_gap import DEMO
    account = dict(t=28710, end=28711, heartbeat=28709, opening=5000, wallet=5000, floating=0,
                   positions=[["AUSDT", "BOTH", "2", "100", "100"], ["BUSDT", "BOTH", "-1", "100", "100"]],
                   stops=[[s, "BOTH", d, k, "MARK_PRICE", True, "NEW", "STOP_MARKET"]
                          for s, d, k in [("AUSDT", "SELL", "95"), ("BUSDT", "BUY", "105")]],
                   paused=True, breaker=False, alerts=[], count=2)
    marks = {}
    for s in ("AUSDT", "BUSDT"):
        marks[s] = dict(bars=[[t, "100", "101", "99", "101", "0", t + 59999, 0, 0, 0, 0, 0]
                              for t in range(28680000, 28860000, 60000)],
                        rates=[dict(symbol=s, fundingTime=28800001, markPrice="100", fundingRate="0.001")])
    return account, dict(start=28680000, cutoff=28860000, marks=marks, source=DEMO)


def test_protection_gap_is_a_stale_scenario_never_verified_cash():
    from protection_gap import review

    account, history = _protection_gap()
    doc = review(account, history)
    assert doc["orders"] == 0 and doc["verified_balance"] is None
    assert doc["scenario"]["estimated_equity"] == pytest.approx(5000.9)
    assert doc["scenario"]["funding"] == pytest.approx(-0.1)
    assert doc["scenario"]["receipts"] == 2
    history["marks"]["AUSDT"]["bars"][0][3] = "95"
    history["marks"]["BUSDT"]["bars"][1][2] = "105"
    doc = review(account, history)
    assert doc["scenario"] is None
    assert doc["rows"]["AUSDT"]["first_touch_ms"] == 28680000
    assert doc["rows"]["BUSDT"]["first_touch_ms"] == 28740000
    assert doc["rows"]["AUSDT"]["initial_minute_ambiguous"]


@pytest.mark.parametrize("defect", ["gap", "missing", "duplicate", "crossed", "wrong", "wrong_symbol",
                                    "old", "funding_mark", "unpaused", "changed_anchor", "future"])
def test_protection_gap_rejects_unreliable_inputs(defect):
    from protection_gap import review

    account, history = _protection_gap()
    asset = history["marks"]["AUSDT"]
    if defect == "gap":
        asset["bars"].pop(1)
    elif defect == "missing":
        asset["rates"].clear()
    elif defect == "duplicate":
        asset["rates"] *= 2
    elif defect == "crossed":
        asset["bars"][1][3] = "110"
    elif defect == "wrong":
        history["source"] = "other"
    elif defect == "wrong_symbol":
        asset["rates"][0]["symbol"] = "BUSDT"
    elif defect == "old":
        history["start"] -= 60000
    elif defect == "funding_mark":
        asset["rates"][0]["markPrice"] = "150"
    elif defect == "unpaused":
        account["paused"] = False
    elif defect == "changed_anchor":
        asset["bars"][0][1:5] = ["110"] * 4
    else:
        history["cutoff"] = 60000000000000
    with pytest.raises(ValueError):
        review(account, history)


def test_demo_mark_capture_pages_without_sending_private_positions(monkeypatch):
    import protection_gap as gap

    seen = []
    monkeypatch.setattr("demo_signal_parity.PANEL", ["AUSDT"])

    class Reply:
        def __init__(self, rows):
            self.rows = rows

        def raise_for_status(self):
            pass

        def json(self):
            return self.rows

    def get(url, *, params, allow_redirects, timeout):
        assert url.startswith(gap.DEMO + "/fapi/v1/") and not allow_redirects and timeout > 0
        assert set(params) <= {"symbol", "startTime", "endTime", "interval", "limit"}
        if url.endswith("markPriceKlines"):
            a, b = params["startTime"], params["endTime"] + 1
            seen.append((a, b))
            return Reply([[t] for t in range(a, b, gap.MINUTE)])
        assert url.endswith("fundingRate")
        return Reply([])

    monkeypatch.setattr(gap.requests, "get", get)
    m = gap.MINUTE
    result = gap.capture(m, 1502*m)
    assert seen == [(m, 1501*m), (1501*m, 1502*m)]
    assert len(result["marks"]["AUSDT"]["bars"]) == 1501


def test_relative_quality_skips_recent_week_and_rounds_hedge_first():
    import numpy as np
    from decimal import Decimal
    from relative_quality import sides, lots

    names = ["BTCUSDT"] + [str(i) for i in range(12)]
    p = np.ones((600, 13))
    p[504, 1:] = np.arange(1, 13)
    p[505:] *= 30
    assert sides(p, names, 546) == ([0, 1, 2, 3, 4, 5], [0, 12, 11, 10, 9, 8])
    p[504, 6] = 5
    assert sides(p, names, 546) is None
    spec = dict(step=Decimal("1"), high=Decimal("200"), low=Decimal("1"), floor=Decimal("5"))
    levels = np.array([46.0] + [1.0] * 5)
    q = lots(levels, [spec]*6)
    assert q.tolist() == [3, -27, -27, -27, -27, -27]
    assert lots(levels, [spec]*5 + [dict(spec, floor=Decimal("50"))]) is None


def test_relative_quality_basket_guard_includes_exit_funding_and_gaps():
    import numpy as np
    from relative_quality import episode

    grid = pd.date_range("2025-03-03", periods=40, freq="4h", tz="UTC")
    p = np.full((40, 6), 10.)
    hi, lo = p.copy(), p.copy()
    q = np.array([15., -3., -3., -3., -3., -3.])
    lo[2, 0] = 8
    p[3, 0] = lo[3, 0] = 7
    f = np.zeros_like(p)
    f[1, 0], f[3, 0], f[3, 1] = 2., .1, .5
    x = episode(grid, (p, lo, hi, f), 1, q, True, 5000., 5000.)
    assert x["end"] == 3 and x["exit"] == "guard" and not x["halt"]
    assert x["gross"] == -45 and x["funding"] == -1.5
    assert x["net"] == pytest.approx(-45 - 1.5 - 555 * .002)
    assert x["dd"] >= -100 * x["net"] / 5000 - 1e-10
    lo[2, 0] = 1
    hi[2, 1] = 60
    y = episode(grid, (p, lo, hi, f), 1, q, True, 5000., 5000.)
    assert y["halt"] and y["dd"] >= 5 and y["daily"] >= 3


def test_weekly_rank_training_embargo_and_funding_dates():
    import numpy as np
    from past_only_ranking import fit, label, ranks

    assert np.allclose(ranks([4., 2., 1., 2., 5.]), [.5, -.25, -1, -.25, 1])
    px = np.full((40, 3), 100.)
    f = np.zeros_like(px)
    f[1, 0], f[37, 1], f[38, 2] = 5., 3., 100.
    px[37, 2] += 1.
    assert np.array_equal(label(px, f, 0, 38), [0., -1., 1.])
    with pytest.raises(ValueError):
        label(px, f, 0, 37)
    rng = np.random.default_rng(8183)
    data = [(i * 42, rng.normal(size=(10, 8)), rng.normal(size=10)) for i in range(54)]
    with pytest.raises(ValueError):
        fit(data[:25], 26*42)
    with pytest.raises(ValueError):
        fit(data, data[-1][0])
    x = np.vstack([row[1] for row in data[-52:]])
    y = np.concatenate([row[2] for row in data[-52:]])
    expected = np.linalg.lstsq(np.vstack([x, np.eye(8)*np.sqrt(.05*len(y))]),
                               np.hstack([y, np.zeros(8)]), rcond=None)[0]
    assert np.allclose(fit(data, 54*42), expected)


def test_weekly_features_and_forecasts_cannot_use_future_or_peer_labels():
    import numpy as np
    from past_only_ranking import features, forecasts, choose

    n = 1600
    rng = np.random.default_rng(183)
    p = np.exp(rng.normal(0,.01,size=(n,10)).cumsum(axis=0))
    grid = pd.date_range("2024-01-01", periods=n, freq="4h", tz="UTC")
    arrays = p.copy(), p*.98, p*1.02, p*.0001
    predictions = forecasts(grid, arrays)
    t = min(predictions)
    assert t == 31*42
    expected = features(arrays, t)
    for a in arrays:
        a[t:] *= 100
    assert np.array_equal(features(arrays,t), expected)
    assert np.array_equal(predictions[t], forecasts(grid,arrays)[t])
    assert np.array_equal(predictions[t], forecasts(grid[:t+1],tuple(a[:t+1] for a in arrays))[t])
    assert choose(list("abcdefgh"), [1,2,3,3,5,6,7,8]) is None
    assert choose(list("abcdefgh"), [1,2,3,4,5,6,7,8]) == [7,6,5,0,1,2]


def test_weekly_whole_lot_reduction_only_shrinks_the_heavier_side():
    import numpy as np
    from decimal import Decimal
    from size_reduction import shrink

    rule = dict(step=Decimal(1), low=Decimal(1), high=Decimal(100), floor=Decimal(5))
    dataset = [None, None, [rule]*6, [np.ones((1, 6))]]
    ids = list(range(6))
    assert shrink(dataset, 0, ids).tolist() == [50, 50, 50, -50, -50, -50]
    dataset[3][0][0, 0] = 30.
    assert shrink(dataset, 0, ids).tolist() == [1, 50, 50, -43, -43, -43]
    assert shrink(dataset, 0, ids[::-1]).tolist() == [43, 43, 43, -50, -50, -1]
    dataset[2][4] = dict(rule, floor=Decimal("45"))
    assert shrink(dataset, 0, ids) is None
    dataset[2][4] = rule
    dataset[3][0][0, 0] = 51.
    assert shrink(dataset, 0, ids) is None


def test_recovered_week_accounting_keeps_missing_late_trades_and_blocks_changes():
    from size_reduction import attribution

    def row(t, net):
        return dict(start=t, end=t+1, exit="cap", qty=[1], markets=["A"],
                    gross=net+1, net=net, cost=1., funding=0., halt=None)
    a, b, c = row(1, -1.), row(3, 4.), row(6, 5.)
    r = attribution([a,c], [a,dict(b,halt="drawdown")])
    assert r["added"] == 1 and r["removed"] == 1 and r["paired"] == 1
    assert r["added_net"] == 4 and r["removed_net"] == 5
    with pytest.raises(ValueError):
        attribution([a,c], [dict(a, gross=-10),c])
    with pytest.raises(ValueError):
        attribution([a,c],[a])


def test_bounded_observer_waits_for_settled_minutes_and_never_backfills():
    from dated_public_observer import plan, FIRST, END, READY, EXPIRES
    from demo_fade_validation import FOUR

    assert pd.Timestamp(FIRST, unit="ms", tz="UTC") == pd.Timestamp("2027-01-01T12:00:00Z")
    assert pd.Timestamp(READY, unit="ms", tz="UTC") == pd.Timestamp("2027-01-02T08:16:00Z")
    assert plan(FIRST-1, set(), False) == ("wait", FIRST+120000)
    assert plan(FIRST+119999, set(), False)[0] == "wait"
    assert plan(FIRST+120000, set(), False) == ("capture", FIRST)
    assert plan(FIRST+120000, {FIRST}, False) == ("wait", FIRST+FOUR+120000)
    assert plan(FIRST+2*FOUR+120000, {FIRST}, False) == ("capture", FIRST+2*FOUR)
    assert plan(END+120000, {END}, False) == ("wait", READY+60000)
    assert plan(READY+60000, set(), False)[0] == "score"
    assert plan(READY+60000, {END}, True)[0] == "incomplete"
    assert plan(READY+60000, set(range(FIRST, END+1, FOUR)), True)[0] == "done"
    assert plan(EXPIRES, set(), False)[0] == "expired"
    with pytest.raises(ValueError):
        plan(FIRST,{END},False)
    with pytest.raises(ValueError):
        plan(FIRST,set(),True)


def test_public_observer_output_is_exclusive_and_offline_before_deadline(tmp_path, monkeypatch):
    import dated_public_observer as o
    import json

    dest = tmp_path / "sealed.json"
    o.publish(dest, {"a": 1})
    with pytest.raises(FileExistsError):
        o.publish(dest, {"a": 2})
    assert json.loads(dest.read_bytes()) == {"a": 1}
    monkeypatch.setattr(o, "now", lambda: o.FIRST-1)
    monkeypatch.setattr(o, "check_history", lambda *_: ({}, []))
    monkeypatch.setattr(o, "capture", lambda *_: pytest.fail("premature capture"))
    monkeypatch.setattr(o, "score", lambda *_: pytest.fail("premature score"))
    assert o.step(tmp_path, tmp_path) == ("wait", o.FIRST+120000)
    with pytest.raises(ValueError):
        o.publish(tmp_path/"bad.json", {"x": float("nan")})
    assert not (tmp_path/"bad.json").exists()


def test_public_observer_restarts_do_not_capture_the_same_close(monkeypatch, tmp_path):
    import dated_public_observer as o

    initial = {"sealed": "initial"}
    calls = []
    def record(doc):
        calls.append(1)
        return dict(closed_through_exclusive=o.FIRST, started=o.FIRST + 120000, received=o.FIRST + 125000,
                    previous=o.digest(doc), entries_authorized=False)
    monkeypatch.setattr(o, "now", lambda: o.FIRST+126000)
    monkeypatch.setattr(o, "capture", record)
    monkeypatch.setattr(o, "verify", lambda _, paths: initial)
    assert o.step(tmp_path, tmp_path) == ("capture", o.FIRST)
    assert o.step(tmp_path, tmp_path) == ("wait", o.FIRST + o.FOUR + 120000)
    assert calls == [1]
    (tmp_path/"bar-123.json").write_text("{}")
    with pytest.raises(ValueError, match="unexpected"):
        o.step(tmp_path, tmp_path)


def test_settled_signal_groups_separate_losses_open_exposure_and_missing_reference():
    from settled_signal_review import partition

    entries = [
        dict(symbol="A", owner="s", time=1, side=1, open=False, net=-100),
        dict(symbol="B", owner="s", time=2, side=-1, open=False, net=25),
        dict(symbol="C", owner="s", time=3, side=-1, open=True, net=50),
    ]
    rows = [dict(e, demo=e["side"], reference=e["side"] if i == 0 else 0) for i, e in enumerate(entries)]
    result = partition(entries, rows)
    assert result["same"]["net"] == -100 and result["same"]["losses"] == 1
    assert result["reference_mismatch"]["net"] == 25
    assert result["pending"] == 1
    for invalid in (rows[:2], rows + [rows[0]], [*rows[:2], dict(rows[2], owner="unknown")]):
        with pytest.raises(ValueError):
            partition(entries, invalid)


def test_settled_private_book_requires_full_cash_match_by_owner():
    from settled_signal_review import validate

    rows = [dict(owner="s", symbol="X", side=1, time=5, open=False, net=-100)]
    totals = dict(residual="0", closed={"s": [1, "-0.000001", "0", "0.000001", "0", 0, 1]}, open={})
    validate(rows, totals)
    for bad in (dict(net=-99), dict(open=True), dict(side=True), dict(net=-100.0), dict(owner="x")):
        with pytest.raises(ValueError):
            validate([dict(rows[0], **bad)], totals)
    with pytest.raises(ValueError):
        validate(rows, dict(totals, residual="0.00000001"))


def test_zero_rate_with_no_credit_is_distinct_from_missing_nonzero_receipt():
    from settled_signal_review import reconcile_rates

    evidence = {"A": [{"fundingTime": 0, "fundingRate": "0", "markPrice": "1", "symbol": "A"},
                      {"fundingTime": 28800000, "fundingRate": "-0.100000009", "markPrice": "1", "symbol": "A"}]}
    receipt = [28800000, "A", "0.10000000"]
    result = reconcile_rates({"A": "1"}, evidence, [receipt], "0.10000000")
    assert result["paid"] == 1 and result["zero"] == 1
    for bad in ([], [receipt, receipt], [[0,"A","0.10000000"]], [[28800000,"A","0.10000001"]]):
        with pytest.raises(ValueError):
            reconcile_rates({"A": "1"}, evidence, bad, "0.10000000")


def test_capacity_replay_treats_exit_and_entry_at_same_time_conservatively():
    from entry_concentration import select

    rows = [dict(time=10, end=30), dict(time=30, end=50), dict(time=31, end=None)]
    assert select(rows, cap=1) == ([10,31], 1)
    assert select(rows, per_bar=True) == ([10], 1)
    rows[0]["end"] = None
    assert select(rows, cap=1) == ([10], 1)
    rows[1]["time"] = 10
    with pytest.raises(ValueError):
        select(rows)


def test_open_marks_do_not_promote_a_losing_closed_subset():
    from entry_concentration import analyze

    entries = [dict(time=10, end=20, open=False, net=-5, symbol="A", owner="trend"),
               dict(time=30, end=None, open=True, net=-1, symbol="B", owner="trend"),
               dict(time=14400001, end=14400002, open=False, net=10, symbol="C", owner="trend"),
               dict(time=14400003, end=14400004, open=False, net=-100, symbol="D", owner="V43_GATE2_PROOF")]
    result = analyze(entries, {"B":100})
    assert result["baseline"]["marked_net"] == 104 and result["baseline"]["count"] == 2
    assert not result["baseline"]["passes"]
    assert result["combined"]["marked_net"] == 5 and result["combined"]["outstanding"] == 0
    assert result["later"]["marked_net"] == 99
    assert result["baseline"]["peak"] == 2
    for bad in ({}, {"B": True}, {"B":100,"C":0}):
        with pytest.raises(ValueError):
            analyze(entries, bad)


def test_capacity_never_discards_losses_as_winners():
    from entry_concentration import analyze

    entries = [dict(time=t, end=t+1, owner="trend", net=-3, open=False, symbol="X") for t in (10,20,30)]
    result = analyze(entries, {})
    assert result["baseline"]["minus_two"] == -9
    assert result["first"]["minus_two"] == -3


def test_crowd_counts_reserved_signals_but_never_reuses_their_positions():
    from crowded_trend import choose

    obs = [("C", 1, .03), ("A", 1, .02), ("B", 1, .02), ("D", -1, .6)]
    assert choose(obs, set()) == ("C", 1)
    assert choose(obs, {"C"}) == ("A", 1)
    assert choose(obs[1:], set()) is None
    assert choose(obs+[("E", -1, .1)], set()) is None
    assert choose([(s, -v, x) for s,v,x in obs], set()) == ("C", -1)
    assert choose(obs, {"A", "B", "C"}) is None


def test_crowd_only_uses_completed_signals_and_reserves_six_slots_including_the_exit():
    from decimal import Decimal
    from types import SimpleNamespace
    from crowded_trend import schedule

    panel = {s:dict(bars=[SimpleNamespace(open=10.,close=10.,atr=.1)]*336, signals=[1]*336,
                    spec=dict(step=Decimal(".01"),low=Decimal(".01"),high=Decimal("200"),floor=Decimal(5)))
             for s in "ABCDEFGH"}
    for lag in (0, 1):
        orders = schedule(panel,lag)
        assert list(orders)[:7] == [2+lag,3+lag,4+lag,5+lag,6+lag,7+lag,11+lag]
        assert orders[2+lag]["sym"] == orders[11+lag]["sym"] == "A"
        assert orders[2+lag]["qty"] > 0
        assert max(orders)+8<336
        assert all(sum(t-8<=x<=t for x in orders)<=6 for t in orders)
    panel["A"]["spec"]["floor"] = Decimal(200)
    assert not schedule(panel,0)


def test_mark_quiet_window_is_past_only_and_requires_trade_confirmation():
    from mark_trigger import breakout
    from types import SimpleNamespace as Bar

    a = [Bar(low=99, high=101, close=100)] * 21
    assert breakout(a, 101) is None
    assert breakout(a+[Bar(low=100,high=150,close=102)], 101) is None
    assert breakout(a+[Bar(low=100,high=150,close=102)], 103) is None
    assert breakout(a+[Bar(low=100,high=150,close=102)], 102) == (0.5,1,2)
    assert breakout(a+[Bar(low=90,high=100,close=98)], 98) == (0.5,-1,2)
    a[-1]=Bar(low=94,high=101,close=100)
    assert breakout(a+[Bar(low=100,high=150,close=102)],102) is None


def test_mark_triggers_do_not_use_traded_wicks_and_charge_once():
    from mark_trigger import step
    from types import SimpleNamespace as Bar

    p=dict(qty=2,entry=100,dist=5,funding=0)
    b=Bar(open=100,high=130,low=70,close=101,funding=.25)
    m=Bar(open=100,high=103,low=98,close=102)
    row=step(p,0,b,m,True,False)[2]
    assert row["reason"] is None and p["funding"]==0 and row["gross"]==4
    row=step(p,1,b,m,True,False)[2]
    assert p["funding"]==-1 and abs(row["net"]-2.192)<1e-8
    m.low,m.high=93,112
    assert step(p,0,b,m,False,False)[2]["gross"]==-10
    assert step(p,0,b,m,False,True)[2]["gross"]==-60
    m.open,b.open=94,92
    assert step(p,1,b,m,False,False)[2]["gross"]==-16
    p["qty"]=-2
    m.open,b.open=100,100
    assert step(p,0,b,m,False,False)[2]["gross"]==-10
    assert step(p,0,b,m,False,True)[2]["gross"]==-60
    assert step(p,8,b,m,False,True)[2]["reason"]=="cap"


def test_mark_grids_reject_shifted_times_and_extremes():
    import json
    import pytest
    from mark_source import parse,FOUR,END

    rows=[[t,1,2,.5,1,0,t+FOUR-1,0,0,0,0,0]for t in range(END-357*FOUR,END,FOUR)]
    assert len(parse(json.dumps(rows),END))==357
    with pytest.raises(ValueError):parse(json.dumps(rows),END+FOUR)
    rows[-1][2]="nan"
    with pytest.raises(ValueError):parse(json.dumps(rows),END)


def test_mark_trigger_qualification_requires_every_panel_delay_and_execution_case():
    import json
    from mark_trigger import HERE, passes

    data = json.loads((HERE / "mark_trigger_results.json").read_text())
    checks = {(group, key): passes(row["candidate"], row["reverse"])
              for group, cases in data["groups"].items()
              for key, row in cases.items() if "candidate" in row}
    assert len(checks) == 18
    assert [k for k, v in checks.items() if v] == [("additional", "lag0_base")]
    assert data["qualified"] == all(checks.values()) is False
    assert all(data["groups"][group][key]["passed"] == ok for (group, key), ok in checks.items())


def test_reserved_score_caps_spikes_doubles_debits_and_reserves_worst_cumulative_drop():
    import numpy as np
    import pytest
    from reserved_funding import reserved

    a = np.zeros(180)
    a[:7] = [1., .0001, -.00015, .00005, -.0001, .00001, .00001]
    assert reserved(a) == pytest.approx(2 * (.00027 - .0005) - .00045)
    a[0] = .0001
    assert reserved(a) == pytest.approx(-.00091)
    with pytest.raises(ValueError): reserved(a[1:])
    a[92] = float('inf')
    with pytest.raises(ValueError): reserved(a)


def test_reserved_ranking_leaves_uncapped_exit_signal_and_observation_embargo_unchanged():
    import numpy as np
    from concurrent_carry import forecast
    from reserved_funding import reserved

    rates = np.full(184, .0002)
    rates[180:] = -.99
    result = forecast(rates, 181, 0, small=True, reserve=reserved)
    assert set(result) - {"reserved"} == set(forecast(rates, 181, 0, small=True))
    assert abs(result.pop("reserved") - .036) < 1e-12
    assert result == forecast(rates, 181, 0, small=True)
    rates[:180] = 0
    rates[179] = -.0002
    assert abs(forecast(rates, 181, 0, small=True, reserve=reserved)["reserved"] + .0012) < 1e-12


def test_discount_gate_uses_seven_distinct_daily_decisions_and_inclusive_boundary():
    from types import SimpleNamespace as Row
    import pytest
    from discount_screen import eligible

    a = [Row(close=100,spot_close=100)] * 180
    bad = Row(close=99.6,spot_close=100)
    for offset in range(43):
        w = a.copy()
        w[-1-offset] = bad
        assert eligible(w, 1) == (offset != 0)
        assert eligible(w, 7) == (offset % 6 != 0 or offset == 42)
    with pytest.raises(ValueError): eligible(a[:-1], 7)
    with pytest.raises(ValueError): eligible(a, 0)
    a[-1] = Row(close=float("nan"),spot_close=100)
    with pytest.raises(ValueError): eligible(a, 1)


def test_discount_witness_ignores_embargo_and_unavailable_execution_prices():
    import pandas as pd
    from discount_screen import excluded

    frame = pd.DataFrame(dict(close=[99.,100.,99.,100.]+[100.]*175+[99.,100.,100.,100.],
                              spot_close=[100.]*183))
    assert excluded(frame, 181, 0, 1)
    assert excluded(frame, 182, 1, 7)
    assert not excluded(frame, 182, 0, 7)
    assert not excluded(frame, 183, 0, 1)


def test_holdout_calendar_marks_the_first_divergence_and_rejects_foreign_symbols():
    from holdout_source import mismatch, BEGIN, BAR, END
    import pytest

    events = [dict(symbol="TEST", fundingTime=t+999, fundingRate="0")for t in range(BEGIN,END,2*BAR)]
    assert not mismatch("TEST",events)
    assert mismatch("TEST",events[:-1])["observed"] is None
    assert mismatch("TEST",events[:3]+events[2:])["index"] == 3
    events[20]["fundingTime"]+=1
    assert mismatch("TEST",events)["index"]==20
    events[30]["symbol"]="OTHER"
    with pytest.raises(ValueError):mismatch("TEST",events)


def test_holdout_pins_exact_candle_coverage_without_silent_repair():
    import pytest
    from holdout_source import prices, BEGIN, END, BAR
    rows = [[t,1,2,.5,1,0,t+BAR-1,0,0,0,0,0] for t in range(BEGIN,END,BAR)]
    assert len(prices(rows))==6576
    with pytest.raises(ValueError):prices(rows[:-1])
    rows[10][6] -= 1
    with pytest.raises(ValueError):prices(rows)


def test_forward_reserve_refuses_missing_cash_and_caps_projection():
    import pytest
    from forward_reserve import DAY, history_window, forecast
    day = 1798761600000
    start, end = history_window(day)
    rows=[dict(symbol="X",fundingTime=t,markPrice="1",fundingRate=".0002")
          for t in range(day-30*DAY,end+1,DAY//3)]
    result=forecast("X",day,rows)
    assert result["forecast_bps"] == pytest.approx(180)
    assert result["eligible"]
    with pytest.raises(ValueError):forecast("X",day,rows[1:])
    rows[-1]["fundingRate"]="-.004"
    assert not forecast("X",day,rows)["eligible"]


def test_forward_reserve_freezes_top_eight_after_depth_and_withholds_incomplete_basket():
    import pytest
    from forward_reserve import select, aggregate

    records={s:dict(eligible=True,excess=10)for s in "JIHGFEDCBA"}
    records["A"]["excess"]=0
    records["B"]["eligible"]=False
    assert select(records)==list("CDEFGHIJ")
    assert aggregate(["C"],{"C":{"unavailable":"missing"}}) is None
    assert aggregate([],{}) is None
    with pytest.raises(ValueError):aggregate(["A"],{"B":{}})


def test_forward_reserve_pinned_start_and_no_pre_maturity_requests(monkeypatch):
    import pytest
    import forward_reserve as study

    raw = (study.HERE / "research/jan01_forward/reserve.json").read_bytes()
    _, summary = study.opening(raw)
    assert len(summary["records"]) == 36
    assert len(summary["selected"]) == 7
    assert summary["earliest_ms"] == 1799438238199
    with pytest.raises(ValueError, match="changed initial"):study.opening(raw+b" ")
    monkeypatch.setattr(study.time,"time_ns",lambda:(summary["earliest_ms"]-1)*1000000)
    monkeypatch.setattr(study,"capture",lambda s:pytest.fail("early capture"))
    with pytest.raises(ValueError,match="outside capture"):study.follow(raw)


def test_forward_reserve_synthetic_followup_requires_all_clocks_symbols_and_transfers():
    import copy
    import pytest
    import forward_reserve as study

    raw = (study.HERE / "research/jan01_forward/reserve.json").read_bytes()
    x,a=study.opening(raw)
    sample=dict(source=study.OPEN_HASH,records={})
    for s in a["selected"]:
        pair=copy.deepcopy(x["records"][s]["pair"])
        for leg,v in pair.items():
            for k in ("started_ms","server_ms","received_ms"):
                v[k]+=7*study.DAY+60000
            if leg=="futures":v["book"]["T"]+=7*study.DAY+60000
        rates=[dict(fundingTime=study.OPEN_DAY+study.DAY+i*study.DAY//3,
                    markPrice="1",fundingRate="-.0001",symbol=s) for i in range(21)]
        sample["records"][s]=dict(pair=pair,rates=rates)
    r=study.outcome(raw,sample)["aggregate"]
    assert r["stressed_funding"]==pytest.approx(2*r["funding"])
    assert r["stress_net"]<r["net"]<0 and r["projected_7d"]>0
    sample["records"][s]["rates"].pop()
    assert study.outcome(raw,sample)["aggregate"] is None
    del sample["records"][s]
    with pytest.raises(ValueError):study.outcome(raw,sample)


def test_exit_price_cost_signs_partial_fills_and_optimistic_accounting():
    from exit_price_audit import summarize
    import pytest

    entries=[dict(symbol=s, side=d, end=2000, net=-200000000, open=False,owner="demo")
             for s,d in [("A",-1),("B",1),("C",1)]]
    events=[["A",0,1,1995,5,"10","2","20.2",".01",2],
            ["B",1,-1,1980,20,"10","1","10.1",".01",1]]
    r=summarize(entries,events)
    assert r["target"]["over_20"]==1 and r["stop"]["over_20"]==0
    assert r["matched"]==2 and r["unmatched"]==1
    assert r["optimistic_net"]==pytest.approx(-5.78)
    assert r["gap"]==pytest.approx(.1)
    for bad in [events*2, [events[0][:2]+[-1]+events[0][3:]], [events[0][:4]+[6]+events[0][5:]]]:
        with pytest.raises(ValueError):summarize(entries,bad)


def test_exit_price_wallet_crosscheck_rejects_new_receipts_after_exit():
    import pytest
    from exit_price_audit import changes
    old=dict(t=100,end=101,heartbeat=99,paused=True,breaker=False,alerts=[],count=1,
             opening=1000,wallet=1000,floating=0,positions=[["AUSDT","BOTH",-1,10,10]],
             stops=[["AUSDT","BOTH","BUY",12,"MARK_PRICE",True,"NEW","STOP_MARKET"]])
    new=dict(old,t=120,end=121,heartbeat=119,count=0,positions=[],stops=[],wallet="1001.89")
    orders=[["AUSDT","BOTH","BUY",8,"MARK_PRICE",True,"NEW","TAKE_PROFIT_MARKET"]]
    events=[["AUSDT",0,1,109999,1,8,1,"8.11",".01",1]]
    fills=[["AUSDT",110000,1,"8.11","1.89",".01","BUY"]]
    prior=dict(income=dict(REALIZED_PNL=0,TRANSFER=1000,COMMISSION=0,FUNDING_FEE=0),trades=1,receipts=2)
    final=dict(income=dict(REALIZED_PNL="1.89",TRANSFER=1000,COMMISSION="-.01",FUNDING_FEE=".01"),trades=2,receipts=5)
    def check(ts):
        return changes(old,new,orders,events,fills,[[ts,"AUSDT",".01"]],prior,final)
    assert check(105000)["wallet_change"] == 1.89
    with pytest.raises(ValueError):check(110001)
    orders[0][3]=7
    with pytest.raises(ValueError):check(105000)
    orders[0][3]=8
    final["receipts"]+=1
    with pytest.raises(ValueError):check(105000)


def test_trigger_cost_repricing_preserves_receipts_and_gross_price_when_cost_changes():
    from momentum_transfer import pricing
    from types import SimpleNamespace as Bar
    import pytest

    b = Bar(open=100, high=120, low=90, close=105, funding=.03)
    m = Bar(open=100, high=111, low=97, close=105)
    panel={"X":dict(marks=[m]*357)}
    def run(n):
        p=dict(qty=2,entry=100,dist=5,funding=0,sym="X")
        return pricing(panel,n)(p,1,b,True,1)
    x,y=run(20),run(80)
    assert x[2]["gross"]==y[2]["gross"]==20
    assert x[2]["net"]-y[2]["net"]==pytest.approx(2*110*.006)
    assert y[2]["net"]==pytest.approx(20-.12-.4-1.76)
    assert y[0]<x[0] and y[1]<x[1]


def test_inside_and_dual_momentum_cannot_see_future_candles():
    from momentum_transfer import signals
    import pandas as pd
    import numpy as np

    c=100+np.sin(np.arange(934)/10)
    d=pd.DataFrame(dict(close=c,open=c,high=c+1,low=c-1))
    d.loc[597,["high","low"]]=[c[597]+.5,c[597]-.5]
    d.loc[598,["high","close"]]=[112,110]
    x=signals(d)
    assert x["inside"][0]==x["aligned"][0]==1
    d.loc[599:,["close","open","high","low"]]*=5
    assert all(signals(d)[name][0]==x[name][0] for name in x)


def test_paired_venue_forecast_omits_embargo_and_constrains_premium():
    import numpy as np
    from perpetual_transfer import forecast
    import pytest

    a=np.zeros((2,100))
    a[0,:84]=.0001
    a[1,84:]=1.
    assert forecast(a,85,1.2,1)==pytest.approx((.0198,-1))
    assert forecast(a[::-1],85,1,1.2)==pytest.approx((.0198,1))
    assert forecast(a,85,.8,1)==pytest.approx((.0138,-1))
    a[0,42:84]=-.00001
    assert forecast(a,85,1,1) is None
    with pytest.raises(ValueError):forecast(a,84,1,1)


def test_paired_venue_cash_counts_outgoing_settlement_and_stresses_only_debits():
    from perpetual_transfer import simulate
    import numpy as np
    import pytest

    data=np.ones((2,171,5))*10
    data[:,:,4]=0
    data[:,1,4]=100
    data[0,2:170,4]=.003
    data[1,2:170,4]=.001
    offered={1:("X",-2.)}
    a,rows=simulate({"X":data},offered,True,False)
    assert a["count"]==1 and a["halt"] is None
    assert rows[0]["end"]==169
    assert a["net"]==pytest.approx(2*168*(.003-.00125)-2*40*.0015)
    b,_=simulate({"X":data},offered,False,True)
    assert b["net"]==pytest.approx(2*168*(.001-.003)-2*40*.001)


def test_paired_venue_never_nets_collateral_across_exchanges():
    import numpy as np
    from perpetual_transfer import simulate

    data=np.ones((2,171,5))*10
    data[:,:,4]=0
    data[:,2,1]=300
    summary,_=simulate({"X":data},{1:("X",-2.)},True,False)
    assert summary["halt"]=="margin"


def test_breadth_closed_windows_and_true_range_include_overnight_gaps():
    import numpy as np
    from market_breadth import measure
    import pytest

    a=np.ones((200,3))*100
    a[172,0]=110
    a[172,1:]=[111,109]
    mom,week,rng=measure(a,174)
    assert mom==pytest.approx(.1) and week==pytest.approx(.1) and rng==pytest.approx(11/14)
    a[173:]=2000
    assert measure(a,174)==(mom,week,rng)


def test_breadth_counts_all_names_and_rejects_single_market_moves():
    from market_breadth import pick

    cross={"A":(.12,.01,1,100),"B":(-.04,-.01,1,100),"C":(.11,.01,1,100)}
    assert pick(cross,{},True)==("A",1,1)
    assert pick(cross,{"A":999},True)==("C",1,1)
    cross["C"]=(-.03,.01,1,100)
    assert pick(cross,{},True)==("B",-1,1)
    cross["B"]=(0,0,1,100)
    assert pick(cross,{},True) is None
    assert pick(cross,{},False)==("A",1,1)


def test_short_relabeling_keeps_entry_clock_and_uses_alternative_market_range():
    import numpy as np
    from short_selection import remap
    from decimal import Decimal
    from types import SimpleNamespace as Bar

    spec=dict(step=Decimal(".1"),low=Decimal(".1"),high=Decimal("100"),floor=Decimal(5))
    panel={s:dict(spec=spec,a=np.array([[100,100+i,100-i]]*200),bars=[Bar(open=100)]*200)
           for i,s in enumerate("ABC",1)}
    choices={174:dict(sym="A",entry=100,qty=-1,dist=3),180:dict(sym="C",entry=100,qty=-.4,dist=9)}
    rotated=remap(panel,choices,0,1)
    assert set(rotated)=={174,180}
    assert rotated[174]["sym"]=="B" and rotated[174]["dist"]==6
    assert rotated[180]["sym"]=="A" and rotated[180]["dist"]==3
    assert all(x["qty"]<0 for x in rotated.values())


def test_short_cost_model_only_charges_the_larger_exit_on_a_filled_target():
    from mark_trigger import step
    from types import SimpleNamespace as Bar
    import pytest

    pos=dict(qty=-1,entry=100,dist=5,funding=0)
    b=Bar(open=100,low=89,high=102,close=92,funding=0)
    def fill():
        return step(pos,0,b,b,True,False,exit_bps=20,target_bps=80)[2]
    assert fill()["cost"]==pytest.approx(.2+.008*90)
    b.high=106
    assert fill()["reason"]=="stop"
    assert fill()["cost"]==pytest.approx(.2+.002*105)


def test_public_short_history_rejects_future_time_revision_and_tampered_capture():
    import pytest
    import dated_short as w

    t=w.OPEN-w.BAR
    assert w.cutoff(t+120000)==t
    assert w.cutoff(t+30000)==t-w.BAR
    old={"A":[[1],[2]]}
    assert w.suffix(old,{"A":[[1],[2],[3]]})=={"A":[[3]]}
    with pytest.raises(ValueError):w.suffix(old,{"A":[[1],[4],[3]]})
    with pytest.raises(ValueError):w.suffix(old,{"B":[[1],[2],[3]]})
    with pytest.raises(ValueError):w.suffix(old,old)
    assert w.timing(w.OPEN,[w.OPEN-1])=="observed_before_open"
    assert w.timing(w.OPEN,[w.OPEN])=="reconstructed_later"
    assert w.timing(w.OPEN,[w.OPEN-w.BAR-1,w.OPEN+1])=="reconstructed_later"


def test_public_shadow_cannot_count_an_unfinished_trade_as_closed():
    import pytest
    from dated_short import finalize
    with pytest.raises(ValueError):finalize({},False)


def test_dated_short_replays_sealed_decisions_and_rejects_resealed_anchor(tmp_path):
    import gzip
    import json
    import pytest
    import dated_short as w

    root=w.HERE/"research/jan02_forward"
    report=w.report(root)
    assert report["through"]==w.OPEN-w.BAR and report["final"] is None
    assert all(len(rows)==1 and rows[0]["status"]=="pending_price" for rows in report["decisions"].values())
    assert w.next_boundary(w.OPEN-w.BAR)==w.OPEN+w.BAR
    assert w.next_boundary(w.OPEN+w.BAR)==w.OPEN+5*w.BAR
    p=next(root.glob('short-*.json.gz'))
    a=json.loads(gzip.decompress(p.read_bytes()))
    a.pop("sha")
    a["received"]-=1
    a["sha"]=w.digest(a)
    (tmp_path/p.name).write_bytes(gzip.compress(json.dumps(a).encode()))
    with pytest.raises(ValueError):w.history(tmp_path)


def test_dated_short_full_synthetic_replay_has_no_early_exits_or_orders():
    import dated_short as w
    from types import SimpleNamespace as Bar
    import numpy as np
    from decimal import Decimal

    n=(w.FINISH-w.BEGIN)//w.BAR
    base=np.linspace(100.,70.,n)
    bars=[Bar(open=x,high=x+1,low=x-1,close=x,funding=0.)for x in base]
    spec=dict(step=Decimal(".01"),low=Decimal(".01"),high=Decimal("50"),floor=Decimal(5))
    panel={k:dict(bars=bars,marks=bars,a=np.column_stack((base,base+1,base-1)),spec=spec)
           for k in "ABCDEF"}
    signals,orders=w.decide(panel,[w.OPEN-1])
    assert len(signals)==56 and signals[-1]["evidence"]=="reconstructed_later"
    assert len(orders)>0 and max(orders)+42<n
    result=w.finalize({"test":(panel,orders)},True)["test"]
    assert not result["missing_controls"]
    for k in ("mixed","severe"):
        rows=result[k]["paper"]["trades"]
        assert len(rows)==len(orders) and all(r["end"]-r["start"]==42 for r in rows)


def test_previous_cycle_regime_excludes_execution_day_and_keeps_reserved_clock():
    import numpy as np
    from previous_cycle import bearish, filtered
    import pytest

    p=np.full(600,100.)
    p[544]=98
    p[545:]=1000
    assert bearish(p,546)
    with pytest.raises(ValueError):bearish(p,535)
    assert not bearish(np.full(600,100.),546)
    old={529:dict(qty=-1),547:dict(qty=-1),553:dict(qty=-1),559:dict(qty=1)}
    assert set(filtered(old,p,1,False))=={547,553}
    assert set(filtered(old,p,1,True))=={547}


def test_prior_calendar_has_no_leap_day_in_three_years_and_uses_exact_clock():
    from holdout_source import mismatch,BEGIN,BAR
    from previous_source import EARLY

    times=list(range(EARLY,BEGIN,2*BAR))
    rows=[dict(symbol="BTCUSDT",fundingRate="0",fundingTime=t)for t in times]
    assert len(rows)==3285
    assert not mismatch("BTCUSDT",rows,start=EARLY,stop=BEGIN)
    assert mismatch("BTCUSDT",rows[:-1],start=EARLY,stop=BEGIN)["index"]==3284


def test_settled_gate_embargo_direction_and_stale_or_incomplete_samples():
    from settled_direction import gate
    import pytest

    items=[dict(start=1100+i,end=1140+i,qty=-1,net=1.)for i in range(30)]
    assert gate(items,1200,-1)["allow"]
    assert gate(items,1200,1)["count"]==0
    assert not gate(items[:-1],1200,-1)["allow"]
    assert not gate(items,2300,-1)["allow"]
    items[0].update(start=1170,end=1198)
    assert gate(items,1200,-1)["count"]==30
    items[0]["end"]=1199
    assert gate(items,1200,-1)["count"]==29
    items[0]["end"]=1198
    items[1]["net"]=float("nan")
    with pytest.raises(ValueError):gate(items,1200,-1)


def test_settled_gate_removes_best_and_uses_last_thirty_in_settlement_order():
    from settled_direction import gate

    sample=[dict(start=i+1060,end=1100+i,qty=1,net=-1.)for i in range(31)]
    sample[0]["net"]=1e6
    sample[1]["net"]=50
    a=gate(sample[::-1],1200,1)
    assert a["count"]==30 and a["net"]==21 and not a["allow"]
    sample[2]["net"]=50
    assert gate(sample,1200,1)["allow"]
    sample[1]["net"]=sample[2]["net"]=16
    assert not gate(sample,1200,1)["allow"]


def test_settled_shadow_matches_portfolio_cash_and_has_no_unsettled_exit():
    from settled_direction import shadow
    from market_breadth import run
    from collections import namedtuple

    bar=namedtuple("bar","open high low close funding")
    b=bar(100,101,99,100,.1)
    panel={"X":dict(bars=[b]*110,marks=[b]*110)}
    slots={0:dict(sym="X",qty=-1,entry=100,dist=3),45:dict(sym="X",qty=1,entry=100,dist=3)}
    rows=shadow(panel,slots)
    assert rows==run(panel,slots,True,False,mixed=True)[1]
    assert [x["end"]for x in rows]==[42,87]
