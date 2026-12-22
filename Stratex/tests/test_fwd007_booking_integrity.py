"""TASK-STR-FWD-007 — forward-ledger booking integrity fixes.

From the FWD-005 untracked-position verification (live evidence
2026-11-16, OANDA trade 470 — a sleeve-owned USDJPY long the daemon
had adopted): four defects that could lose or double-count a forward
fill, or misreport its protection (items 1 and 4 covered the OANDA
sleeve runner and adapter; their tests were removed in TASK-REL-054
with the venue — the daemon-side items 2 and 3 remain pinned here):

  2. The daemon reconciler booked closes for positions it had ADOPTED
     (never opened) as strategy "unknown" — possibly from a ticker
     estimate — and accrued them into realized_pnl, double-counting
     closes the owning engine books itself. Now: no attribution in
     position_strategy -> no ledger rows, no accrual.
  3. The untracked_position alert latched active forever (nothing
     ever called clear_alert). Now: a complete sweep that finds zero
     untracked positions clears it; an incomplete sweep (a venue read
     failed) must NOT clear it.
"""

from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime, timezone

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from measurement import fill_ledger  # noqa: E402


@pytest.fixture(autouse=True)
def _isolated_state_dir(tmp_path, monkeypatch):
    """All fill-ledger / alert writes land in a tmp state dir."""
    monkeypatch.setenv("STRATEX_STATE_DIR", str(tmp_path / "mstate"))
    yield


# ---------------------------------------------------------------------------
# 2 + 3. Daemon reconciler: adopted positions are not booked; sweep clearing
# ---------------------------------------------------------------------------

class _StubPos:
    def __init__(self, symbol, side="LONG", quantity=15.0,
                 entry_price=159.691, mark_price=160.0, position_id="470"):
        self.symbol = symbol
        self.side = side
        self.quantity = quantity
        self.entry_price = entry_price
        self.mark_price = mark_price
        self.position_id = position_id


class _StubAdapter:
    def __init__(self, live=None, pnl=None):
        self._live = live
        self._pnl = pnl
        self.base_url = "https://api-fxpractice.oanda.com"

    def get_positions_or_none(self):
        return self._live

    def get_realized_pnl(self, symbol, since_ms=None):
        return self._pnl


class _StubEngine:
    def __init__(self, adapter):
        self.positions = {}
        self.venues = {"oanda": adapter}
        self.position_opened_at = {}
        self.position_strategy = {}
        self.position_timeframe = {}
        self.realized_pnl = 100.0
        self.daily_realized_pnl = 10.0
        self.telegram_bot = None
        self.breaker_checks = 0
        self.exits = []

    def _check_daily_loss_limit(self):
        self.breaker_checks += 1

    def save_state(self):
        pass

    def get_ticker(self, venue, symbol):
        return None

    def equity_snapshot(self, trigger=None):
        return {"trigger": trigger}

    def mark_exit(self, venue, symbol):
        self.exits.append((venue, symbol))


def _make_daemon(engine, tmp_path, monkeypatch, reconcile_pass=0):
    from autonomy import run_daemon

    # Redirect the legacy testnet ledger into tmp (path derives from
    # run_daemon.__file__).
    monkeypatch.setattr(
        run_daemon, "__file__", str(tmp_path / "autonomy" / "run_daemon.py")
    )
    daemon = object.__new__(run_daemon.StratexTradingEngine)
    daemon.engine = engine
    daemon._reconcile_pass = reconcile_pass
    return daemon


_PNL = {"net": 5.0, "gross": 5.5, "fees": 0.5, "trades": 1, "last_price": 160.1}
_KEY = "oanda:USDJPY"


def _engine_with_flat_position(strategy_marker):
    adapter = _StubAdapter(live=[], pnl=dict(_PNL))
    engine = _StubEngine(adapter)
    engine.positions[_KEY] = _StubPos("USDJPY")
    engine.position_opened_at[_KEY] = int(time.time() * 1000) - 60_000
    if strategy_marker is not None:
        engine.position_strategy[_KEY] = strategy_marker
        engine.position_timeframe[_KEY] = "1d"
    return engine


def test_reconciler_does_not_book_adopted_position(tmp_path, monkeypatch):
    engine = _engine_with_flat_position(strategy_marker=None)  # adopted
    daemon = _make_daemon(engine, tmp_path, monkeypatch)

    daemon._reconcile_positions()

    assert _KEY not in engine.positions  # tracking cleanup still happens
    assert engine.realized_pnl == 100.0, "no realized accrual for foreign closes"
    assert engine.daily_realized_pnl == 10.0
    assert engine.breaker_checks == 0
    assert fill_ledger.read_fills() == [], "no measurement-ledger row"
    assert not (tmp_path / "testnet_trade_ledger.jsonl").exists(), \
        "no legacy-ledger row either"


def test_reconciler_books_daemon_opened_position(tmp_path, monkeypatch):
    engine = _engine_with_flat_position(strategy_marker="strategy_test_alpha")
    daemon = _make_daemon(engine, tmp_path, monkeypatch)

    daemon._reconcile_positions()

    assert _KEY not in engine.positions
    assert engine.realized_pnl == pytest.approx(105.0)
    assert engine.daily_realized_pnl == pytest.approx(15.0)
    assert engine.breaker_checks == 1
    rows = fill_ledger.read_fills()
    assert len(rows) == 1
    assert rows[0]["strategy"] == "strategy_test_alpha"
    assert rows[0]["engine"] == "daemon"
    legacy = (tmp_path / "testnet_trade_ledger.jsonl").read_text().strip().splitlines()
    assert len(legacy) == 1
    assert json.loads(legacy[0])["strategy"] == "strategy_test_alpha"


_ZEROS_PNL = {"net": 0.0, "gross": 0.0, "fees": 0.0, "trades": 0,
              "last_price": 0.0, "last_time": 0}


def test_reconciler_never_books_zero_gross_on_empty_venue_read(tmp_path, monkeypatch):
    """TASK-P22-903: the adapter's zeros dict (no fills found) must not be
    booked as broker truth. A daemon-opened SHORT whose venue read comes
    back empty falls through to the ticker estimate — nonzero gross,
    labelled estimate — instead of a $0 row (the Dec-3..5 zero-gross
    bookings that pushed missing closes 3 -> 11)."""
    adapter = _StubAdapter(live=[], pnl=dict(_ZEROS_PNL))
    engine = _StubEngine(adapter)
    engine.positions[_KEY] = _StubPos(
        "USDJPY", side="SHORT", quantity=15.0,
        entry_price=159.691, mark_price=160.0,
    )
    engine.position_opened_at[_KEY] = int(time.time() * 1000) - 60_000
    engine.position_strategy[_KEY] = "strategy_test_alpha"
    engine.position_timeframe[_KEY] = "1d"
    daemon = _make_daemon(engine, tmp_path, monkeypatch)

    daemon._reconcile_positions()

    assert _KEY not in engine.positions
    rows = fill_ledger.read_fills()
    assert len(rows) == 1
    assert rows[0]["gross_pnl"] == pytest.approx(-4.635)
    assert rows[0]["net_pnl"] == pytest.approx(-4.635)
    assert rows[0]["fees"] == pytest.approx(0.0)
    assert rows[0]["fees_source"] == "estimate"
    assert engine.realized_pnl == pytest.approx(100.0 - 4.635)


def test_clean_sweep_clears_latched_untracked_alert(tmp_path, monkeypatch):
    fill_ledger.raise_alert("untracked_position", "stale latch from an earlier raise")
    assert "untracked_position" in fill_ledger.active_alerts()
    adapter = _StubAdapter(live=[])  # venue read succeeds, nothing open
    engine = _StubEngine(adapter)
    daemon = _make_daemon(engine, tmp_path, monkeypatch, reconcile_pass=19)

    daemon._reconcile_positions()

    assert "untracked_position" not in fill_ledger.active_alerts()


def test_sweep_with_untracked_position_keeps_alert(tmp_path, monkeypatch):
    adapter = _StubAdapter(live=[_StubPos("USDJPY")])  # open, not tracked
    engine = _StubEngine(adapter)
    daemon = _make_daemon(engine, tmp_path, monkeypatch, reconcile_pass=19)

    daemon._reconcile_positions()

    assert "untracked_position" in fill_ledger.active_alerts()


def test_incomplete_sweep_does_not_clear_alert(tmp_path, monkeypatch):
    fill_ledger.raise_alert("untracked_position", "stale latch from an earlier raise")
    adapter = _StubAdapter(live=None)  # venue read failed -> state unknown
    engine = _StubEngine(adapter)
    daemon = _make_daemon(engine, tmp_path, monkeypatch, reconcile_pass=19)

    daemon._reconcile_positions()

    assert "untracked_position" in fill_ledger.active_alerts(), \
        "a sweep that could not read a venue must not clear the alert"


def _demo_pair():
    common = dict(symbol="XYZUSDT", positionSide="BOTH", commissionAsset="USDT")
    return [
        dict(common, time=1000, id=101, orderId=11, side="SELL", qty="3", price="100",
             commission=".3", realizedPnl="0"),
        dict(common, time=2100, id=102, orderId=12, side="BUY", qty="1", price="102",
             commission=".1", realizedPnl="-2"),
        dict(common, time=2200, id=103, orderId=12, side="BUY", qty="2", price="103",
             commission=".2", realizedPnl="-6"),
    ]


def test_demo_entry_is_not_a_flat_close(tmp_path, monkeypatch):
    adapter = _StubAdapter(live=[], pnl=dict(_PNL, gross=0., net=-.3))
    trades = _demo_pair()
    snapshot = trades[:1]
    adapter.get_user_trades = lambda symbol, limit: snapshot
    engine = _StubEngine(adapter)
    key = "binance_futures:XYZUSDT"
    engine.venues = {"binance_futures": adapter}
    pos = _StubPos("XYZUSDT", "SHORT", 3., entry_price=100., position_id=None)
    pos.entry_order_id = "11"
    engine.positions[key] = pos
    engine.position_opened_at[key] = 1001
    engine.position_strategy[key] = "strategy_test_alpha"
    engine.position_timeframe[key] = "4h"
    daemon = _make_daemon(engine, tmp_path, monkeypatch)
    for i in [1, 2]:
        snapshot = trades[:i]
        daemon._reconcile_positions()
        assert key in engine.positions and not fill_ledger.read_fills()
        assert engine.daily_realized_pnl == 10.
    snapshot = [trades[2], trades[1], trades[0], trades[1]]
    daemon._reconcile_positions()
    daemon._reconcile_positions()
    assert key not in engine.positions
    assert engine.breaker_checks == 1
    assert engine.daily_realized_pnl == pytest.approx(1.4)
    row, = fill_ledger.read_fills()
    assert row["gross_pnl"] == -8. and row["fees"] == pytest.approx(.6)
    assert row["exit_price"] == pytest.approx(308 / 3)
    assert row["exit_time"] == pytest.approx(2.2)
    assert (row["entry_order_id"], row["order_id"]) == ("11", "12")


@pytest.mark.parametrize("change", [
    {"id": 102}, {"orderId": 13}, {"side": "SELL"}, {"positionSide": "LONG"},
    {"commissionAsset": "BNB"}, {"qty": "NaN"}, {"price": "0"}, {"time": 999},
    {"realizedPnl": "inf"}, {"commission": "-1"}, {"symbol": "OTHER"},
])
def test_unprovable_demo_exits_stay_pending(change):
    from measurement.demo_exit import verified_close
    rows = _demo_pair()
    rows[-1].update(change)
    assert verified_close(rows, "XYZUSDT", "11", "SHORT", 3.) is None


def test_older_demo_entry_requires_exact_receipt_and_excludes_later_roundtrip():
    from measurement.demo_exit import read_close
    rows = _demo_pair()
    calls = []

    class Adapter:
        def get_user_trades(self, symbol, limit):
            return rows[1:] + [dict(rows[0], orderId=13, id=104, time=3100)]

        def demo_entry_fills(self, symbol, order):
            calls.append((symbol, order))
            return rows[:1]

    result = read_close(Adapter(), "XYZUSDT", "11", "SHORT", 3.)
    assert calls == [("XYZUSDT", "11")]
    assert result["gross"] == -8 and result["order_id"] == "12"


def test_missing_demo_entry_never_uses_an_unrelated_order():
    from measurement.demo_exit import read_close
    rows = _demo_pair()

    class Adapter:
        def get_user_trades(self, symbol, limit):
            return rows[1:]

        def demo_entry_fills(self, symbol, order):
            return [dict(rows[0], orderId=999)]

    assert read_close(Adapter(), "XYZUSDT", "11", "SHORT", 3.) is None


def _legacy_demo():
    return dict(venue="binance_futures", symbol="XYZUSDT", strategy="test", qty=3,
                entry_time=1.1, exit_time=3., entry_order_id="11", order_id="",
                exit_reason="SL_TP_BROKER", side="SHORT", gross_pnl=0, fees=.3, net_pnl=-.3)


def test_demo_reset_replay_separates_pre_reset_and_uses_both_commissions():
    from measurement.demo_replay import replay
    f = _legacy_demo()
    old = dict(f, entry_time=.1, entry_order_id="")
    result = replay([old, f], {"XYZUSDT": _demo_pair()}, 500)
    assert result["cross_reset"] == 1 and result["recovered"] == 1
    stats = result["strategies"]["test"]
    assert stats["trades"] == 1 and stats["net_pnl"] == pytest.approx(-8.6)
    assert f == _legacy_demo()


@pytest.mark.parametrize("change", [dict(exit_time=65), dict(entry_order_id="999"),
                                    dict(entry_order_id=""), dict(entry_time=9, exit_time=10)])
def test_demo_replay_quarantines_unproven_exits(change):
    from measurement.demo_replay import replay
    result = replay([dict(_legacy_demo(), **change)], {"XYZUSDT": _demo_pair()}, 500)
    assert result["unresolved"] == {"test": 1} and not result["strategies"]


def test_entry_fee_is_not_a_closed_trade():
    from measurement.demo_replay import replay
    result = replay([_legacy_demo()], {"XYZUSDT": _demo_pair()[:1]}, 500)
    assert result["unresolved"] == {"test": 1} and result["recovered"] == 0


@pytest.mark.parametrize("other", [dict(), dict(order_id="12", entry_order_id="19")])
def test_replay_cannot_double_count_order_pairs(other):
    from measurement.demo_replay import replay
    f = _legacy_demo()
    with pytest.raises(ValueError):
        replay([f, dict(f, **other)], {"XYZUSDT": _demo_pair()}, 500)


def test_only_expired_legacy_records_can_lack_entry_time():
    from measurement.demo_replay import replay
    legacy = dict(_legacy_demo(), entry_time=0, exit_time=.4)
    assert not replay([legacy], {}, 500)["strategies"]
    with pytest.raises(ValueError):
        replay([dict(legacy, exit_time=.6)], {}, 500)


def test_replay_preserves_proven_close_and_other_symbol_order_namespace():
    from measurement.demo_replay import replay
    f = _legacy_demo()
    other = dict(f, symbol="ABCUSDT", order_id="12", net_pnl=5., gross_pnl=5.3)
    result = replay([f, other, dict(f, venue="other")], {"XYZUSDT": _demo_pair()}, 500)
    stats = result["strategies"]["test"]
    assert stats["trades"] == 2 and stats["net_pnl"] == pytest.approx(-3.6)
    assert stats["profit_factor"] == pytest.approx(5 / 8.6)


def test_no_loss_sample_does_not_emit_infinite_profit_factor():
    import json
    from measurement.demo_replay import replay
    result = replay([dict(_legacy_demo(), order_id="12", net_pnl=1.)], {}, 500)
    assert result["strategies"]["test"]["profit_factor"] is None
    json.dumps(result, allow_nan=False)
