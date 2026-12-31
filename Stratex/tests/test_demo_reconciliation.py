import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest

from measurement.demo_reconciliation import DAY, assess, freeze

START = 19000 * DAY
CLI = Path(__file__).resolve().parents[2] / "Sentinel/scripts/verify_demo_forward.py"


def fixture(n=100):
    book = freeze("ichimoku_trend", START, 1000000)
    rows, marks = [], []
    balance = book["equity"]
    for i in range(56 * DAY // 30 + 1):
        ts = START + 30 * i
        if 0 < i <= 2 * n:
            gross = 0 if i % 2 else 10
            rows.append(
                dict(
                    strategy=book["strategy"],
                    mode="demo",
                    config_hash=book["config_hash"],
                    ts=ts,
                    symbol="BTCUSDT",
                    quantity=1,
                    price=100,
                    execution_id=str(i),
                    trade_id=str((i + 1) // 2),
                    event="open" if i % 2 else "close",
                    gross_pnl=gross,
                    fees=2,
                    funding=1,
                    slippage=1,
                    net_pnl=gross - 2,
                )
            )
            balance += gross - 2
        marks.append([ts, 0, balance])
    export = dict(book=book, end=ts, complete=True, fills=rows, marks=marks)
    return book, dict(export, fills=[r.copy() for r in reversed(rows)]), export


def test_sentinel_stress(tmp_path):
    book, local, venue = fixture(10000)
    files = [tmp_path / name for name in ("book", "local", "venue")]
    for path, obj in zip(files, (book, local, venue)):
        path.write_text(json.dumps(obj))
    command = [sys.executable, CLI, "verify", *files]
    result = json.loads(subprocess.check_output(command))
    assert result["closed"] == 10000 and result["net_micro_usd"] == 60000
    files[2].write_text('{"complete":true,"complete":false}')
    blocked = subprocess.run(command, capture_output=True)
    assert blocked.returncode == 1 and json.loads(blocked.stdout)["blocked"]


def test_reconciliation():
    book, local, venue = fixture()
    assert assess(book, local, venue)["closed"] == 100
    row = local["fills"][0]
    for key in row.copy():
        original = row.pop(key)
        with pytest.raises(ValueError):
            assess(book, local, venue)
        row[key] = original
    for key, value in dict(
        execution_id="x", fees=3, funding=2, slippage=2, price=101, strategy="other", mode="live", config_hash="bad"
    ).items():
        local["fills"][0] = dict(row, **{key: value})
        with pytest.raises(ValueError):
            assess(book, local, venue)
    local["fills"][0] = row
    venue["fills"].append(venue["fills"][0])
    with pytest.raises(ValueError, match="duplicate"):
        assess(book, local, venue)
    venue["fills"] = venue["fills"][:-2]
    with pytest.raises(ValueError, match="set mismatch"):
        assess(book, local, venue)


def test_gates():
    book, local, venue = fixture(99)
    with pytest.raises(ValueError, match="insufficient"):
        assess(book, local, venue)
    venue["end"] -= 1
    with pytest.raises(ValueError, match="window"):
        assess(book, local, venue)
    venue["end"] += 1
    venue["marks"].pop(1)
    with pytest.raises(ValueError, match="scan"):
        assess(book, local, venue)
    book["equity"] += 1
    with pytest.raises(ValueError, match="drift"):
        assess(book, local, venue)
    with pytest.raises(KeyError):
        freeze("unknown", START, 1)


@pytest.mark.parametrize("loss,reason", [(30000, "daily"), (50000, "drawdown")])
def test_transient_stop(loss, reason):
    book, local, venue = fixture()
    venue["marks"][1] = [START + 30, 2 - loss, 1000000 - loss]
    with pytest.raises(ValueError, match=reason):
        assess(book, local, venue)


def test_drawdown_across_days():
    book, local, venue = fixture()
    # Keep the first trade open across two midnights, defer all later fills.
    for source in (local, venue):
        for row in source["fills"]:
            if row["event"] != "open" or row["trade_id"] != "1":
                row["ts"] += 2 * DAY
    marks = venue["marks"]
    marks[2:] = [
        [START + i * 30, 2 - loss, 1000000 - loss]
        for i in range(2, 5762)
        for loss in [20000 if i <= 2880 else 40000 if i <= 5760 else 50000]
    ] + [[ts + 2 * DAY, u, e] for ts, u, e in marks[2:-5760]]
    with pytest.raises(ValueError, match="drawdown"):
        assess(book, local, venue)


def test_midnight_loss_cannot_reset_before_check():
    book, local, venue = fixture()
    for source in (local, venue):
        for fill in source["fills"]:
            if fill["execution_id"] != "1":
                fill["ts"] += DAY
    marks = venue["marks"]
    marks[2:] = [
        [START + i * 30, 2 - loss, 1000000 - loss]
        for i in range(2, 2882)
        for loss in [29000 if i < 2880 else 30000]
    ] + [[ts + DAY, u, e] for ts, u, e in marks[2:-2880]]
    with pytest.raises(ValueError, match="daily breaker"):
        assess(book, local, venue)


def _settlement_inputs():
    def fill(i, side, qty, pnl):
        return dict(symbol="BTCUSDT", id=i, orderId=100+i, side=side, qty=str(qty),
                    realizedPnl=str(pnl), commissionAsset="USDT", commission=".01",
                    time=i*1000+200, positionSide="BOTH")
    def inc(i, kind, val, trade=""):
        return dict(symbol="BTCUSDT",asset="USDT",incomeType=kind, time=i*1000,
                    income=str(val),tranId=100+i,tradeId=str(trade))
    grant=dict(inc(1,"TRANSFER",5000),tranId=0,symbol="")
    trades=[fill(2,"BUY",2,0),fill(4,"SELL",1,3),fill(5,"SELL",1,-1),fill(6,"SELL",2,0)]
    income=[grant,inc(3,"FUNDING_FEE",-.04),inc(4,"REALIZED_PNL",3,4),
            inc(5,"REALIZED_PNL",-1,5),inc(7,"FUNDING_FEE",.02)]
    income.extend(inc(t["id"],"COMMISSION",-.01,t["id"]) for t in trades)
    tags=[dict(symbol="BTCUSDT",order_id=100+i,strategy=k,ts=i+.3,venue="binance_futures",
               venue_env="https://demo-fapi.binance.com",side="LONG" if i==2 else "SHORT")
          for i,k in [(2,"alpha"),(6,"beta")]]
    return dict(income=income,trades=trades,tags=tags,wallet="5001.94",start=1000,
                positions=[dict(symbol="BTCUSDT",positionAmt="-2",positionSide="BOTH")])


def test_settlement_joins_partial_fills_and_funding_without_closing_open_inventory():
    from measurement.demo_settled_book import reconcile
    data=_settlement_inputs()
    result=reconcile(**data)
    assert result["closed"]["alpha"]["net"] == "1.93"
    assert result["closed"]["alpha"]["count"] == 1
    assert result["open"]["beta"]["net"] == "0.01"
    assert result["residual"] == "0.00"
    assert result["entries_authorized"] is False
    data["tags"]=[]
    assert reconcile(**data)["closed"]["unattributed"]["count"] == 1


def test_settlement_rejects_ambiguous_or_unverified_cash():
    import pytest
    from measurement.demo_settled_book import reconcile
    for case in range(11):
        x=_settlement_inputs()
        if case==0: x["income"].append(x["income"][1])
        if case==1: x["wallet"]="5001.93"
        if case==2: x["positions"]=[]
        if case==3: x["trades"][0]["qty"]="nan"
        if case==4: x["trades"][1]["realizedPnl"]="2"
        if case==5: x["trades"].pop()
        if case==6: x["income"][2]["tradeId"]="9"
        if case==7: x["income"][1]["time"]=2000
        if case==8: x["trades"][0]["commissionAsset"]="BNB"
        if case==9: x["trades"][0]["qty"]=".5"
        if case==10: x["income"][0]["tranId"]=1
        with pytest.raises(ValueError):
            reconcile(**x)


def test_settlement_reader_refuses_live_saturated_or_moving_book():
    from measurement.demo_settled_book import collect, reconcile
    x=_settlement_inputs()
    class Reader:
        base_url="https://demo-fapi.binance.com"
        def account(self):
            return {"assets":[{"asset":"USDT","walletBalance":next(self.balances)}]}
        def income(self,start):
            return x["income"]
        def signed_get(self,path,params):
            assert path=="/fapi/v1/userTrades"
            assert params==dict(symbol="BTCUSDT",fromId=2,limit=1000)
            return x["trades"]*self.n
        def open_positions(self):
            return x["positions"]
    r=Reader()
    r.n=1
    r.balances=iter([x["wallet"]]*2)
    assert collect(r,x["tags"],1000)==reconcile(**x)
    r.balances=iter([x["wallet"],"4999"])
    with pytest.raises(ValueError):
        collect(r,x["tags"],1000)
    r.n=250
    r.balances=iter([x["wallet"]])
    with pytest.raises(ValueError):
        collect(r,x["tags"],1000)
    r.base_url="https://fapi.binance.com"
    with pytest.raises(ValueError):
        collect(r,x["tags"],1000)


def test_preentry_replay_waits_for_known_closes_and_keeps_sibling_entries():
    from measurement.preentry_study import simulate
    def episode(t,u,p,name="A"):
        return dict(start=t*1000,end=u*1000 if u else None,net=str(p),owner=name)
    rows=[episode(1,10,-27),episode(3,110,4),episode(70,115,-2),episode(71,180,7),
          episode(71,140,9,"B"),episode(80,None,-3),episode(90,None,3,"C")]
    result=simulate(rows,"budget")
    assert result["closed"]==4 and result["closed_net"]=="-16"
    assert result["open"]==1 and result["blocked"]==2
    assert simulate(list(reversed(rows)),"budget")==result
    assert simulate(rows,"control")["closed_net"]=="-9"
    assert simulate(rows,"control")["blocked"]==0
    assert simulate(rows,"streak")["blocked"]==0


def test_preentry_replay_ignores_proofs_and_rejects_unknown_owners():
    from measurement.preentry_study import simulate
    rows=[dict(start=1,end=2,net="-1",owner="V43_GATE2_PROOF")]
    assert simulate(rows,"control")["closed"]==0
    with pytest.raises(ValueError):
        simulate([dict(rows[0],owner="unattributed")],"control")
    with pytest.raises(ValueError):
        simulate(rows,"unregistered")


def test_settlement_episode_times_come_from_trade_records():
    from measurement.demo_settled_book import reconcile
    out=reconcile(**_settlement_inputs(),include_episodes=True)
    assert out["episodes"]==[
        dict(start=2200,end=5200,owner="alpha",net="1.93"),
        dict(start=6200,end=None,owner="beta",net="0.01")]


def test_preentry_cluster_gate_bounds_concurrency_without_future_closes():
    from measurement.preentry_study import simulate
    def trade(t,u):
        return dict(start=t*1000,end=u*1000 if u else None,net="-1",owner="A")
    rows=[trade(1,10),trade(2,20),trade(70,90),trade(71,None),trade(100,200)]
    r=simulate(rows,"one_active")
    assert (r["closed"],r["blocked"],r["open"]) == (1,3,1)
    assert simulate(rows,"one_daily")["blocked"] == 4
    # With simultaneous openings there is no basis to select a winner.
    clash=[trade(100,130),trade(100,120)]
    assert simulate(clash,"one_active")["blocked"] == 2
    assert simulate(clash,"control")["closed"] == 2


def _booked_close():
    return dict(
        venue="binance_futures",
        symbol="BTCUSDT",
        side="LONG",
        strategy="alpha",
        entry_order_id="102",
        order_id="105",
        entry_time=2.3,
        exit_time=5.3,
        gross_pnl=2,
        fees=0.03,
        net_pnl=1.97,
        qty="2",
    )


def test_book_bridge_splits_stale_rows_open_costs_and_closed_funding():
    from measurement.demo_settled_book import reconcile

    row = _booked_close()
    rows = [
        row,
        dict(row, entry_time=0.9),
        dict(row, exit_time=0.9),
        dict(row, venue="spot"),
        dict(row, record_type="VOID"),
    ]
    report = reconcile(**_settlement_inputs(), booked_rows=rows)
    b = report["bridge"]
    assert b["rows"] == {"stale": 1, "matched": 1}
    assert b["closed_funding"] == "-0.04"
    assert b["open_cash"] == "0.01"
    assert b["stale_net"] == "1.97"
    assert b["local_net"] == "3.94"
    assert b["settled_net"] == "1.94"
    assert b["unlinked_closed"] == 0
    assert report["entries_authorized"] is False
    assert "102" not in str(b)
    assert "bridge" not in reconcile(**_settlement_inputs())


def test_book_bridge_diagnoses_unbooked_exits_without_creating_fills():
    from measurement.demo_settled_book import reconcile

    row = _booked_close()
    for change, reason in [
        (dict(order_id="", gross_pnl=0, fees=0.01, net_pnl=-0.01), "entry_only"),
        (dict(entry_order_id=""), "exit_only"),
        (dict(order_id="999"), "identity_conflict"),
        (dict(order_id="", entry_order_id=""), "no_link"),
        (dict(entry_order_id="106", order_id=""), "still_open"),
        (dict(side="SHORT"), "metadata_conflict"),
        (dict(qty="1"), "metadata_conflict"),
        (dict(strategy="beta"), "metadata_conflict"),
        (dict(gross_pnl=0, net_pnl=-0.03), "cash_mismatch"),
        (dict(net_pnl=2), "cash_mismatch"),
    ]:
        b = reconcile(**_settlement_inputs(), booked_rows=[dict(row, **change)])["bridge"]
        assert b["rows"] == {reason: 1}
        assert b["unlinked_closed"] == int(reason in ("identity_conflict", "no_link", "still_open"))
        assert b["settled_net"] == "1.94"
    b = reconcile(**_settlement_inputs(), booked_rows=[row, row])["bridge"]
    assert b["rows"] == {"duplicate": 2}
    assert b["unlinked_closed"] == 1
    assert b["unlinked_net"] == "1.93"
    for change in [dict(fees="NaN"), dict(exit_time=1.5), dict(entry_time=0)]:
        with pytest.raises(ValueError):
            reconcile(**_settlement_inputs(), booked_rows=[dict(row, **change)])


def test_bridge_rejects_split_references_and_reports_costs_by_evidence_level():
    from measurement.demo_settled_book import reconcile

    row = _booked_close()
    claim = dict(row, order_id="", gross_pnl=0, net_pnl=-0.01, fees=0.01, exit_time=3.0)
    result = reconcile(**_settlement_inputs(), booked_rows=[claim])["bridge"]
    assert result["cash_correction_by_link"] == {"entry_only": "1.98"}
    assert result["linked_issues"] == {"early_exit": 1, "cash": 1}
    clash = dict(row, entry_order_id="106")
    for rows in ([clash, row], [row, clash]):
        b = reconcile(**_settlement_inputs(), booked_rows=rows)["bridge"]
        assert b["rows"] == {"duplicate": 1, "identity_conflict": 1}
        assert b["unlinked_closed"] == 1
    data = _settlement_inputs()
    data["trades"][1]["orderId"] = 0
    with pytest.raises(ValueError, match="order identity"):
        reconcile(**data, booked_rows=[row])


def test_demo_profit_proof_rejects_padded_book_and_includes_both_fills():
    book, local, venue = fixture()
    out = assess(book, local, venue)
    assert out["numeric_targets_met"] is False
    assert out["entries_authorized"] is False
    assert out["shortfalls"] == ["short_execution_span"]
    assert out["profit_factor"] is None and out["losing_micro_usd"] == 0
    assert out["winning_micro_usd"] == 600 and out["execution_span_seconds"] == 199 * 30
    assert 0 < out["max_drawdown_pct"] < 0.01
    assert 0 < out["max_daily_loss_pct"] < 0.01


def test_forward_exact_profit_factor_one_micro_below_and_at_boundary():
    from measurement.demo_reconciliation import performance

    day = 86400
    huge = 10**16
    # Both ratios round to the same float. The gate must use exact money.
    nets = [6 * huge] + [-5 * huge] + [0] * 98
    assert performance(nets, 56 * day)["numeric_targets_met"]
    nets[0] -= 1
    assert performance(nets, 56 * day)["shortfalls"] == ["profit_factor_below_1_2"]
    assert "insufficient_closes" in performance(nets[:-1], 56 * day)["shortfalls"]
    assert "short_execution_span" in performance([1] * 100, 56 * day - 1)["shortfalls"]
    for net in ([0] * 100, [-1] * 100, [1, -1] * 50):
        r = performance(net, 56 * day)
        assert "nonpositive_net" in r["shortfalls"] and not r["numeric_targets_met"]


def test_profitable_demo_criteria_need_a_real_last_fill():
    book, local, venue = fixture()
    for source in (local, venue):
        source["end"] += 30
        for fill in source["fills"]:
            if fill["execution_id"] == "200":
                fill["ts"] = source["end"]
    marks = venue["marks"]
    for mark in marks[200:]:
        mark[2] -= 8
    marks.append([venue["end"], 0, 1000600])
    out = assess(book, local, venue)
    assert out["numeric_targets_met"] and out["shortfalls"] == []
    assert out["research_only"] and not out["entries_authorized"]


def test_reconciled_losing_strategy_never_passes_performance():
    book, local, venue = fixture()
    for source in (local, venue):
        for row in source["fills"]:
            if row["event"] == "close":
                row.update(gross_pnl=0, net_pnl=-2)
    for i, mark in enumerate(venue["marks"]):
        mark[2] = 1_000_000 - min(i, 200) * 2
    result = assess(book, local, venue)
    assert result["net_micro_usd"] == -400
    assert result["losing_micro_usd"] == 400 and result["profit_factor"] == 0
    assert not result["numeric_targets_met"] and "nonpositive_net" in result["shortfalls"]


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


def _gap_case():
    data = _settlement_inputs()
    for trade, price in zip(data["trades"], ("100", "103", "99", "102")):
        trade["price"] = price

    def order(i, kind, target):
        return dict(
            symbol="BTCUSDT",
            algoStatus="FINISHED",
            orderType=kind,
            positionSide="BOTH",
            closePosition=True,
            side="SELL",
            workingType="MARK_PRICE",
            actualOrderId=str(100 + i),
            triggerTime=i * 1000,
            actualQty="1",
            actualPrice=data["trades"][i - 3]["price"],
            triggerPrice=target,
        )

    return data, [order(4, "TAKE_PROFIT_MARKET", "102.50"), order(5, "STOP_MARKET", "100.00")]


def test_bracket_cost_splits_favorable_and_adverse_exits_and_retains_cash():
    from measurement.demo_bracket_cost import diagnose

    data, orders = _gap_case()
    result = diagnose(**data, brackets=orders)
    assert result["entries_authorized"] is False
    assert result["closed_episodes"] == 1 and result["matched_episodes"] == 1
    assert result["orders"] == 2 and result["unlinked_orders"] == 0
    assert float(result["actual"]) == 1.93
    assert float(result["gap"]) == 0.5
    assert float(result["at_trigger"]) == 2.43
    assert float(result["groups"]["STOP_MARKET"]["gap"]) == 1
    assert float(result["groups"]["TAKE_PROFIT_MARKET"]["gap"]) == -0.5
    # A missing bracket leaves the execution price untouched.
    partial = diagnose(**data, brackets=orders[:1])
    assert partial["unlinked_orders"] == 1 and partial["matched_episodes"] == 0
    assert float(partial["at_trigger"]) == 1.43


def test_bracket_identity_never_inferred_from_a_nearby_trigger():
    from measurement.demo_bracket_cost import diagnose

    data, orders = _gap_case()
    for diff in [
        dict(side="BUY"),
        dict(actualQty="2"),
        dict(triggerTime=6000),
        dict(triggerPrice="0"),
        dict(actualPrice="99"),
        dict(workingType="CONTRACT_PRICE"),
        dict(positionSide="SHORT"),
        dict(closePosition=False),
    ]:
        with pytest.raises(ValueError):
            diagnose(**data, brackets=[dict(orders[0], **diff)])
    with pytest.raises(ValueError):
        diagnose(**data, brackets=orders + orders[:1])
    other = diagnose(**data, brackets=[dict(orders[0], symbol="ETHUSDT")])
    assert other["unlinked_orders"] == 2
    assert float(other["gap"]) == 0


def test_bracket_short_partial_fill_uses_exact_trade_values_over_rounded_display():
    from measurement.demo_bracket_cost import diagnose

    data, orders = _gap_case()
    for t in data["trades"][:3]:
        t["side"] = "BUY" if t["side"] == "SELL" else "SELL"
    data["trades"][1].update(price="97.0000", orderId=105)
    data["trades"][2].update(price="101.000007")
    stop = dict(orders[1], side="BUY", actualQty="2", triggerTime=4000, actualPrice="99.00000")
    result = diagnose(**data, brackets=[stop])
    assert result["orders"] == 1 and result["matched_episodes"] == 1
    assert float(result["gap"]) == -1.999993
    assert float(result["at_trigger"]) == -0.069993
    for bad in ("98.99999", "99.00001", "99.000000"):
        with pytest.raises(ValueError, match="price mismatch"):
            diagnose(**data, brackets=[dict(stop, actualPrice=bad)])


def test_bracket_history_has_bounded_windows_and_rejects_truncated_pages():
    from measurement.demo_bracket_cost import fetch_brackets

    data, orders = _gap_case()

    class Reader:
        base_url = "https://demo-fapi.binance.com"

        def signed_get(self, path, params):
            assert path == "/fapi/v1/allAlgoOrders"
            assert params["endTime"] - params["startTime"] == 6 * 86400000 - 1
            assert params["symbol"] == "BTCUSDT" and params["limit"] == 100
            self.starts.append(params["startTime"])
            return self.response

    r = Reader()
    r.starts = []
    r.response = orders + [dict(orders[0], algoStatus="CANCELED")]
    t = data["trades"][0]
    samples = [t, t, dict(t, time=1000 + 6 * 86400000)]
    assert fetch_brackets(r, samples, 1000) == orders * 2
    assert r.starts == [1000, 1000 + 6 * 86400000]
    for bad in [orders * 50, [dict(orders[0], symbol="XRPUSDT")]]:
        r.response = bad
        with pytest.raises(ValueError, match="incomplete"):
            fetch_brackets(r, samples, 1000)
    r.base_url = "https://fapi.binance.com"
    with pytest.raises(ValueError, match="demo reader"):
        fetch_brackets(r, samples, 1000)


def _funding_book():
    from measurement.demo_funding_exit import HOUR

    data, _ = _gap_case()
    stamp = {1: 1, 2: 2, 3: 3, 4: 5, 5: 6, 6: 7, 7: 8}
    data["start"] = HOUR
    for t in data["trades"]:
        t["time"] = stamp[t["id"]] * HOUR + 200
    for t in data["income"]:
        t["time"] = stamp[t["time"] // 1000] * HOUR
    for t in data["tags"]:
        t["ts"] = stamp[int(t["ts"])] * 3600 + 0.3
    data["income"][1]["income"] = "-.5"
    rate = data["income"][4]
    rate["income"] = "-.01"
    for n, fee in ((9, "-.02"), (10, "-.03")):
        data["income"].append(dict(rate, time=n * HOUR, tranId=200 + n, income=fee))
    data["wallet"] = "5001.40"
    data["positions"][0].update(entryPrice="102", notional="-200", unrealizedProfit="4")
    data["observed"] = 13 * HOUR
    data["floating"] = "4"
    data["quotes"] = {
        ("BTCUSDT", i * HOUR): [i * HOUR, p, i * HOUR + 59999] for i, p in ((4, "101"), (11, "100"), (12, "101"))
    }
    return data


def test_demo_funding_exit_preserves_cash_does_not_skip_open_or_race_an_order():
    from measurement.demo_funding_exit import compare

    data = _funding_book()
    r = compare(**data)
    assert r["entries_authorized"] is False and r["episodes"] == 2
    assert float(r["actual"]) == 5.4 and float(r["open_net"]) == 3.93
    budget = r["results"]["budget"]["first20"]
    assert budget["closed"] == 1 and budget["open"] == 0
    assert float(budget["delta"]) == pytest.approx(1.086 - 1.47)
    second = r["results"]["budget"]["later20"]
    assert second["superseded"] == 1 and float(second["delta"]) == 0
    streak = r["results"]["streak"]["first20"]
    assert streak["open"] == 1 and float(streak["delta"]) == pytest.approx(-0.4)
    union = r["results"]["either"]["first40"]
    assert union["closed"] == union["open"] == 1 and float(union["open_effect"]) == pytest.approx(-0.8)
    assert not any(r["robust"].values())


def test_demo_funding_exit_rejects_unreconciled_marks_wrong_candles_or_fee_inputs():
    from measurement.demo_funding_exit import compare

    for i in range(7):
        data = _funding_book()
        candle = next(iter(data["quotes"].values()))
        if i == 0:
            data["wallet"] = "5001.41"
        if i == 1:
            data["positions"][0]["notional"] = "-199"
        if i == 2:
            data["floating"] = "0"
        if i == 3:
            candle[0] += 1
        if i == 4:
            candle[1] = "NaN"
        if i == 5:
            candle[2] += 10
        if i == 6:
            data["quotes"] = {}
        with pytest.raises(ValueError):
            compare(**data)


def test_funding_exit_pending_snapshot_and_superseded_debits_need_no_candle():
    from measurement.demo_funding_exit import HOUR, compare, needed

    x = _funding_book()
    x["observed"] = 10 * HOUR + 59999
    requests = needed(x["income"], x["trades"], x["positions"], x["observed"])
    assert requests == [("BTCUSDT", 4 * HOUR)]
    x["quotes"] = {k: x["quotes"][k] for k in requests}
    report = compare(**x)
    assert report["results"]["streak"]["first20"]["pending"] == 1
    assert report["results"]["either"]["later20"]["superseded"] == 1
    assert not any(report["robust"].values())
    x["observed"] = 9 * HOUR
    with pytest.raises(ValueError, match="unsynchronized"):
        compare(**x)


def test_funding_exit_credit_breaks_the_debit_streak_and_no_double_intervention():
    from measurement.demo_funding_exit import compare

    x = _funding_book()
    x["income"][-2]["income"] = ".02"
    x["wallet"] = "5001.44"
    report = compare(**x)
    assert report["results"]["streak"]["first20"]["open"] == 0
    x = _funding_book()
    x["income"][-1]["income"] = "-1"
    x["wallet"] = "5000.43"
    r = compare(**x)
    assert r["results"]["either"]["first20"]["open"] == 1
    assert r["results"]["budget"]["first20"]["open_effect"] == r["results"]["streak"]["first20"]["open_effect"]


def test_funding_exit_timing_control_detects_identical_interventions_without_credit():
    from measurement.demo_funding_exit import compare

    data = _funding_book()
    result = compare(**data, timing_control=True)
    assert result["results"]["third"] == result["results"]["streak"]
    assert not result["direction_supported"]
    for entry in result["paired"].values():
        assert float(entry["delta"]) == 0
        assert entry["differences"] == 0


def test_funding_exit_third_payment_uses_credits_and_keeps_untraded_counterpart():
    from measurement.demo_funding_exit import compare, needed, HOUR

    data = _funding_book()
    data["income"][-2]["income"] = ".02"
    data["wallet"] = "5001.44"
    keys = needed(data["income"], data["trades"], data["positions"], data["observed"], timing_control=True)
    assert ("BTCUSDT", 11 * HOUR) in keys
    result = compare(**data, timing_control=True)
    assert result["results"]["third"]["first20"]["open"] == 1
    assert result["results"]["streak"]["first20"]["open"] == 0
    pair = result["paired"]["first20"]
    assert pair["differences"] == 1
    assert float(pair["delta"]) == pytest.approx(0.4)
    assert float(pair["without_best"]) == 0
    assert not result["direction_supported"]
    assert "paired" not in compare(**data)


def _settlement_watch():
    from measurement.funding_observation import freeze

    target = 1798704000000
    p = {"AAAUSDT": "2", "BBBUSDT": "-1"}
    quotes = [
        dict(symbol=s, time=target - 301000, markPrice="100", lastFundingRate=".003", nextFundingTime=target)
        for s in p
    ]
    raw = dict(positions=p, quotes=quotes, asof=target - 300000, wallet="5010", target=target)
    digest = freeze(**raw)
    pay = [
        dict(symbol=s, tranId=i + 1, asset="USDT", incomeType="FUNDING_FEE", income=v, time=target + 1)
        for i, (s, v) in enumerate([("AAAUSDT", "-.61"), ("BBBUSDT", ".32")])
    ]
    return raw, digest, dict(positions=p.copy(), observed=target + 10000, wallet="5009.71", income=pay)


def test_forward_funding_freeze_sign_and_wallet_cash_against_receipts():
    from measurement.funding_observation import compare

    raw, digest, later = _settlement_watch()
    r = compare(raw, digest, **later)
    assert not r["entries_authorized"] and r["complete"] and not r["missing"]
    assert float(r["projected"]) == -0.3 and float(r["actual"]) == -0.29
    assert float(r["signed_error"]) == 0.01 and float(r["absolute_error"]) == 0.03
    assert r["projected_over_20"] == 1 and r["projected_over_40"] == 0
    assert r["wrong_sign"] == 0
    later["income"].pop()
    later["wallet"] = "5009.39"
    partial = compare(raw, digest, **later)
    assert not partial["complete"] and partial["missing"] == ["BBBUSDT"]
    assert partial["signed_error"] is None


def test_forward_funding_rejects_after_the_fact_and_unreconciled_data():
    from measurement.funding_observation import compare, freeze

    for i in range(10):
        raw, digest, later = _settlement_watch()
        if i == 0:
            raw["quotes"][0]["lastFundingRate"] = "-.03"
        if i == 1:
            later["positions"]["AAAUSDT"] = "-2"
        if i == 2:
            later["wallet"] = "5009.72"
        if i == 3:
            later["income"].append(later["income"][0])
        if i == 4:
            later["income"][1]["incomeType"] = "TRANSFER"
        if i == 5:
            later["income"][0]["time"] -= 10000
        if i == 6:
            later["observed"] = raw["target"] - 100
        if i == 7:
            raw["quotes"][0]["time"] -= 60000
        if i == 8:
            raw["quotes"][1]["nextFundingTime"] += 28800000
        if i == 9:
            raw["asof"] = raw["target"]
        with pytest.raises(ValueError):
            if i >= 7:
                freeze(**raw)
            else:
                compare(raw, digest, **later)


def test_delayed_funding_receipts_are_pending_until_cash_and_all_positions_match():
    from copy import deepcopy
    from measurement.funding_observation import progression

    raw, digest, last = _settlement_watch()
    first = dict(last, observed=last["observed"] - 2000, income=[])
    second = dict(last, observed=last["observed"] - 1000, income=last["income"][:1])
    assert progression(raw, digest, [first, second])["score"] is None
    replay = progression(raw, digest, [first, second, last])
    assert replay["score"]["complete"] and replay["score"]["receipts"] == 2
    assert [s["count"] for s in replay["samples"]] == [0, 1, 2]
    assert replay["samples"][1]["residual"] == "0.32"
    for i in range(5):
        path = [deepcopy(sample) for sample in (first, second, last)]
        if i == 0:
            path[1]["income"][0]["income"] = "-.60"
            path[2]["income"][0]["income"] = "-.61"
        if i == 1:
            path[1]["positions"]["AAAUSDT"] = "1"
        if i == 2:
            path[2]["income"] = path[2]["income"][1:]
        if i == 3:
            path[2]["wallet"] = "5010"
        if i == 4:
            path.reverse()
        with pytest.raises(ValueError):
            progression(raw, digest, path)
