import copy

import pytest

from carry_depth import measure


def snapshot():
    return {"received_ms": 10000, "started_ms": 9500, "server_ms": 9000,
            "book": {"lastUpdateId": 1, "T": 9950,
                     "bids": [["99", "5"], ["98", "30"]],
                     "asks": [["101", "5"], ["102", "30"]]}}


def test_quote_hits_depth_on_both_sides_and_charges_four_fees():
    quote = measure("BTCUSDT", snapshot(), snapshot())
    assert quote["coins"] == 25
    assert quote["spot_buy"] == pytest.approx(101.8)
    assert quote["futures_sell"] == pytest.approx(98.2)
    assert quote["spread_depth_usdt"] == pytest.approx(180.)
    assert quote["fees_usdt"] == pytest.approx(7.5)
    assert quote["round_trip_bps"] == pytest.approx(750.)


@pytest.mark.parametrize("case", ["crossed", "too_small", "missing", "repeated",
                                   "stale", "future", "skew", "slow", "nan", "negative"])
def test_no_estimate_for_unusable_pair(case):
    spot, perp = snapshot(), copy.deepcopy(snapshot())
    if case == "crossed":
        spot["book"]["asks"][0][0] = "98"
    if case == "too_small":
        spot["book"]["asks"].pop()
    if case == "missing":
        del perp["book"]["T"]
    if case == "repeated":
        perp["book"]["bids"][1][0] = "99"
    if case == "stale":
        spot["server_ms"] = 5000
    if case == "future":
        perp["book"]["T"] = 20000
    if case == "skew":
        for key in ("started_ms", "received_ms", "server_ms"):
            spot[key] += 2200
    if case == "slow":
        perp["started_ms"] = 1000
    if case == "nan":
        spot["book"]["bids"][0][1] = "NaN"
    if case == "negative":
        spot["book"]["asks"][0][1] = "-1"
    with pytest.raises(ValueError):
        measure("BTCUSDT", spot, perp)


def test_forward_mark_uses_original_quantity_with_signed_funding():
    from carry_forward import mark, INTERVAL
    pair = dict(spot=snapshot(), futures=snapshot())
    end = copy.deepcopy(pair)
    for quote in end.values():
        for k in ("started_ms", "received_ms", "server_ms"):
            quote[k] += INTERVAL
        quote["book"]["T"] += INTERVAL
        for side in ("asks", "bids"):
            for level in quote["book"][side]:
                level[0] = str(float(level[0]) + 25)
    rows = [dict(symbol="BTCUSDT", fundingTime=INTERVAL+4, fundingRate=".001", markPrice="125")]
    result = mark("BTCUSDT", pair, end, rows)
    assert result["coins"] == 25
    assert result["gross"] == pytest.approx(-180)
    assert result["funding"] == pytest.approx(3.125)
    assert result["fees"] == pytest.approx(25*(101.8*.001+98.2*.0005+123.2*.001+126.8*.0005))
    for bad in ([], rows * 2, [dict(rows[0], symbol="BAD")],
                [dict(rows[0], markPrice="0")], [dict(rows[0], fundingTime=INTERVAL-5)]):
        with pytest.raises(ValueError):
            mark("BTCUSDT", pair, end, bad)


def test_forward_rejects_backwards_or_boundary_straddling_quotes():
    from carry_forward import mark, INTERVAL
    pair = dict(spot=snapshot(), futures=snapshot())
    with pytest.raises(ValueError):
        mark("BTCUSDT", pair, pair, [])
    end = copy.deepcopy(pair)
    for quote in end.values():
        quote.update(started_ms=INTERVAL-100, received_ms=INTERVAL+100, server_ms=INTERVAL)
        quote["book"]["T"] = INTERVAL+30
    with pytest.raises(ValueError):
        mark("BTCUSDT", pair, end, [])


def test_no_aggregate_for_missing_market_or_delayed_quotes():
    from carry_forward import report, STEPS, REPLICATION
    baseline = {s: dict(spot=snapshot(), futures=snapshot()) for s in STEPS | REPLICATION}
    later = copy.deepcopy(baseline)
    for pair in later.values():
        for quote in pair.values():
            quote.update(started_ms=10500, received_ms=11000, server_ms=10000)
            quote["book"]["T"] = 10900
    receipt = dict(quotes=later, receipts={s: [] for s in later})
    assert report(baseline, receipt)["mean_usdt_per_10000"] == pytest.approx(-187.5)
    later["LTCUSDT"]["spot"]["received_ms"] += 2000
    result = report(baseline, receipt)
    assert result["status"] == "INCOMPLETE"
    assert "skew" in result["results"]["LTCUSDT"]["unavailable"]
    assert result["mean_usdt_per_10000"] is None


def test_demo_carry_roundtrip_prices_all_four_legs():
    from demo_pair_watch import roundtrip
    a = dict(spot=snapshot(), futures=snapshot())
    b = copy.deepcopy(a)
    for v in b.values():
        v.update(received_ms=20000, started_ms=19500, server_ms=19000)
        v['book']['T'] = 19950
    row = roundtrip("BTCUSDT", a, b, [], 2.)
    assert row["gross"] == pytest.approx(-8.)
    assert row["funding"] == 0.
    assert row["fees"] == pytest.approx(.6)
    assert row["stress_net"] == pytest.approx(-9.32)
    assert row["orders"] == 0


def test_demo_carry_rejects_skipped_and_mismatched_receipts():
    from carry_forward import INTERVAL
    from demo_pair_watch import roundtrip
    a = dict(spot=snapshot(), futures=snapshot())
    b = copy.deepcopy(a)
    for v in b.values():
        for key in ('received_ms', 'started_ms', 'server_ms'):
            v[key] += INTERVAL
        v['book']['T'] += INTERVAL
    payment = dict(fundingTime=INTERVAL, symbol='BTCUSDT', fundingRate=.0001, markPrice=100.)
    valid = roundtrip("BTCUSDT", a, b, [payment], 2.)
    assert valid["funding"] == pytest.approx(.02)
    for bad in [[], [payment, payment], [dict(payment,symbol='XRPUSDT')],
                [dict(payment,markPrice='nan')], [dict(payment,fundingTime=INTERVAL+1000)]]:
        with pytest.raises(ValueError):
            roundtrip("BTCUSDT", a, b, bad, 2.)


def test_demo_replay_validates_saved_data_without_network(tmp_path, monkeypatch):
    import json
    import demo_pair_watch as watch

    def offline(*args, **kwargs):
        pytest.fail("unexpected network request")

    monkeypatch.setattr(watch, "public", offline)
    lot = dict(filterType="LOT_SIZE", minQty="1", maxQty="100", stepSize="1")
    sizes = dict(LOT_SIZE=lot, MARKET_LOT_SIZE=dict(lot, filterType="MARKET_LOT_SIZE"))
    limits = dict(spot=dict(sizes, NOTIONAL=dict(minNotional="1", maxNotional="2000")),
                  futures=dict(sizes, MIN_NOTIONAL=dict(filterType="MIN_NOTIONAL", notional="5")))
    monkeypatch.setattr(watch, "limits", lambda: dict.fromkeys(watch.SYMBOLS, limits))
    pair = dict(spot=snapshot(), futures=snapshot())
    for book in pair.values():
        book["book"]["bids"] = [["100.9", "5"], ["100.8", "30"]]
        book["book"]["asks"] = [["101", "5"], ["101.1", "30"]]
    monkeypatch.setattr(watch, "capture", lambda symbol: pair)
    source = tmp_path / "source"
    source.write_text(json.dumps(watch.begin()))
    for quote in pair.values():
        quote.update(received_ms=20000, started_ms=19500, server_ms=19000)
        quote["book"]["T"] = 19950
    mark = watch.observe(source)
    target = tmp_path / "result"
    target.write_text(json.dumps(mark))
    verified = watch.replay(source, target)
    assert verified["BTCUSDT"]["quantity"] == 12
    assert verified["BTCUSDT"]["gross"] == pytest.approx(-5.2)
    for key in ("net", "fees", "stress_net", "quantity", "orders"):
        bad = copy.deepcopy(mark)
        bad["marks"]["BTCUSDT"]["result"][key] += 1
        target.write_text(json.dumps(bad))
        with pytest.raises(ValueError):
            watch.replay(source, target)
    for bad in (dict(mark, source_sha256="wrong"), dict(mark, mode="other"),
                dict(mark, marks={"BTCUSDT": mark["marks"]["BTCUSDT"]})):
        target.write_text(json.dumps(bad))
        with pytest.raises(ValueError):
            watch.replay(source, target)


def test_leg_delay_uses_trigger_then_next_unwind_and_pays_every_fee():
    from leg_delay import compare

    def pair(t, spot, perp):
        out = {}
        for k, p in (("spot", spot), ("futures", perp)):
            out[k] = dict(started_ms=t-100, received_ms=t, server_ms=t,
                          book=dict(T=t, lastUpdateId=t, bids=[[str(p), "10"]],
                                    asks=[[str(p+.01), "10"]]))
        return out

    a = pair(10000,100,100)
    b = pair(13000,100.05,99.8)
    c = pair(16000,99,99)
    row = compare("BTCUSDT",a,b,c,2.)
    assert row["spot_first"]["aborted"]
    assert row["spot_first"]["net"] == pytest.approx(2*(99-100.01)-2*.001*(99+100.01))
    assert not row["futures_first"]["aborted"]
    assert row["futures_first"]["second_leg_bps"] == pytest.approx(10000*.05/100.01)
    assert row["futures_first"]["net"] == pytest.approx(
        2*(99-100.06+100-99.01)-2*(.001*(100.06+99)+.0005*(100+99.01)))
    assert row["futures_first"]["stress_net"] < row["futures_first"]["net"]
    b = pair(13000,101,100)
    assert compare("BTCUSDT",a,b,c,2.)["futures_first"]["aborted"]
    assert compare("BTCUSDT",a,b,c,2.)["futures_first"]["net"] == pytest.approx(
        2*(100-99.01)-2*.0005*(100+99.01))
    for broken in (a,pair(20000,100,100),pair(13000,100,100)):
        if broken["spot"]["received_ms"] == 13000:
            broken["spot"]["book"]["lastUpdateId"] = 1
        with pytest.raises(ValueError):
            compare("BTCUSDT",a,broken,c,2.)


def test_hedge_stream_never_bridges_missing_or_reordered_pairs():
    import json
    from leg_delay import report, SYMBOLS, VENUES
    head = dict(mode="OBSERVATION_ONLY",venues=VENUES,period_ms=3000,samples=36)
    rows = [dict(index=i,pairs={s:dict(unavailable="timeout") for s in SYMBOLS}) for i in range(36)]
    def data(items):
        return "\n".join(json.dumps(r) for r in [head]+items).encode()
    for item in report(data(rows))["markets"].values():
        assert item["valid"] == 0 and len(item["errors"]) == 34
        assert "spot_first" not in item
    for bad in (rows[:-1], list(reversed(rows)), rows[1:]+[rows[-1]]):
        with pytest.raises(ValueError):
            report(data(bad))


def test_demo_budget_cross_checks_mark_and_entry_and_never_authorizes_orders():
    from stop_budget_audit import audit
    row = dict(t=10000., end=10002., heartbeat=9990., count=2, opening=5000,
               wallet=4950, floating=10, paused=True, breaker=False, alerts=["ledger"],
               positions=[["BTCUSDT","BOTH","2","100","90"],["ETHUSDT","BOTH","-1","80","70"]],
               stops=[["BTCUSDT","BOTH","SELL","60","MARK_PRICE",True,"NEW","STOP_MARKET"],
                      ["ETHUSDT","BOTH","BUY","120","MARK_PRICE","true","NEW","STOP_MARKET"]])
    result = audit(row)
    assert result["equity"] == 4960 and result["downside"] == 120
    assert result["trigger_equity"] == 4840 and result["trigger_daily_loss_pct"] == 3.2
    assert result["stress_equity"] < 4840 and result["headroom"] == 0
    assert result["orders"] == 0
    assert set(result["flags"]) >= {"paused","measurement_alert","aggregate_limit","daily_limit"}
    for bad in (dict(row, count=3), dict(row, stops=row["stops"][:1]),
                dict(row, stops=row["stops"]*2), dict(row, heartbeat=0),
                dict(row, floating=float("nan")),dict(row, opening=0),dict(row,t=99999)):
        with pytest.raises(ValueError):
            audit(bad)
    for i,bad in [(2,"BUY"),(3,"101"),(4,"CONTRACT_PRICE"),(5,False),(6,"CANCELED")]:
        changed = copy.deepcopy(row)
        changed["stops"][0][i] = bad
        with pytest.raises(ValueError):
            audit(changed)


def test_budget_exposes_drift_and_distinguishes_loss_from_outstanding_risk():
    from stop_budget_audit import audit
    row = dict(t=10000., end=10002., heartbeat=9990., count=1, opening=5000,
               wallet=4900, floating=0, paused=False, breaker=False, alerts=[],
               positions=[["BTCUSDT","BOTH","1","100","100"]],
               stops=[["BTCUSDT","BOTH","SELL","60","MARK_PRICE",True,"NEW","STOP_MARKET"]])
    result = audit(row)
    assert result["flags"] == []
    assert result["headroom"] == pytest.approx(9.84)
    assert audit(dict(row, wallet=4890))["flags"] == ["daily_limit"]
    assert audit(dict(row, wallet=4890))["headroom"] == 0
    assert audit(dict(row, floating=1))["flags"] == ["mark_mismatch"]
    assert audit(dict(row, breaker=True))["headroom"] == 0
    with pytest.raises(ValueError):
        audit(dict(row, t=86399., end=86401., heartbeat=86398.))


def test_quarterly_quote_charges_depth_and_cannot_authorize():
    from dated_depth import examine
    book = dict(spot=snapshot(),futures=snapshot())
    row = examine(book,6.)
    assert row["bid_vwap"] == pytest.approx(593/6)
    assert row["ask_vwap"] == pytest.approx(607/6)
    assert row["gross_capture"] == pytest.approx(-14.)
    assert row["orders"] == 0
    with pytest.raises(ValueError):
        examine(book,50.)


def test_drawdown_history_preserves_breach_after_recovery_and_rejects_reset():
    from stop_budget_audit import wallet_path, observed_drawdown

    grant = dict(time=1000, asset="USDT", incomeType="TRANSFER", tranId=0, income=5000)
    cost = dict(grant, time=2000, incomeType="COMMISSION", tranId=1, income=-250)
    gain = dict(grant, time=5000, incomeType="REALIZED_PNL", tranId=2, income=400)

    def snapshot(t, wallet):
        return dict(
            t=t,
            end=t + 1,
            heartbeat=t,
            count=0,
            opening=5000,
            wallet=wallet,
            floating=0,
            paused=True,
            breaker=False,
            alerts=[],
            positions=[],
            stops=[],
        )

    rows = [snapshot(3, 4750), snapshot(6, 5150)]
    ranges = [(r["t"], r["end"]) for r in rows]
    receipts = [grant, cost, gain]
    proof = wallet_path(receipts, 1000, ranges)
    out = observed_drawdown(rows, proof)
    assert out["max_observed_drawdown_pct"] == 5 and out["first_drawdown_breach"] == 4
    assert out["current_drawdown_pct"] == 0 and out["daily_breach_seen"]
    assert not out["coverage_certified"] and not out["entries_authorized"]
    for more in [dict(grant, time=2800, tranId=3), cost, dict(cost, time=3500, tranId=4)]:
        with pytest.raises(ValueError):
            wallet_path(receipts + [more], 1000, ranges)
    for bad in [
        rows[::-1],
        rows[:1],
        [dict(rows[0], wallet=4749), rows[1]],
        [dict(rows[0], opening=4900), rows[1]],
        [dict(rows[0], floating=5), rows[1]],
    ]:
        with pytest.raises(ValueError):
            observed_drawdown(bad, proof)


def test_drawdown_uses_marked_high_and_never_certifies_sparse_observations():
    from stop_budget_audit import wallet_path, observed_drawdown

    grant = dict(time=1000, asset="USDT", incomeType="TRANSFER", tranId=0, income=5000)

    def snap(t, mark):
        return dict(
            t=t,
            end=t + 1,
            heartbeat=t,
            count=1,
            opening=5000,
            wallet=5000,
            floating=mark - 1000,
            paused=True,
            breaker=False,
            alerts=["ledger"],
            positions=[["BTCUSDT", "BOTH", 1, mark, 1000]],
            stops=[["BTCUSDT", "BOTH", "SELL", 500, "MARK_PRICE", True, "NEW", "STOP_MARKET"]],
        )

    rows = [snap(1000, 1300), snap(10000, 1000)]
    proof = wallet_path([grant], 1000, [(1000, 1001), (10000, 10001)])
    result = observed_drawdown(rows, proof)
    assert result["max_observed_drawdown_pct"] == pytest.approx(300 / 5300 * 100)
    assert not result["daily_breach_seen"] and result["first_drawdown_breach"] == 10001
    assert result["longest_gap_seconds"] == 9000
