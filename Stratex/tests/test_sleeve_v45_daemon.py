"""Tests for the v4.5 daemon call-site (run_daemon._manage_sleeve_v45_positions).

Proves, first-hand, with a fake engine/adapter and the REAL registry
entry + wiring module (no orders reach any venue):
  D1  entries pass with fresh synthetic 4h frames (qv/tq included):
      opens for every symbol whose target notional clears the
      venue-true minimum, via engine.place_order with
      strategy_name= strategy_sleeve_v45, timeframe 4h, stop_loss None
      (no venue SL — close-only exits are daemon-enforced).
  D2  exits pass (allow_entries=False) with no positions: no orders.
  D3  non-demo venue: no orders (demo attestation is the boundary).
  D4  non-empty allowlist without strategy_sleeve_v45: no orders.
  D5  feed without qv/tq: targets fail closed, no orders.
  D6  contention: a symbol held by another strategy is skipped.
  D7  exits pass closes a held sleeve position when its target is
      zero (monkeypatched targets) — closes run even with entries
      blocked; denylist blocks entries but not exits.
  D8  entry_delay_ok False: no opens.
  D9  helpers: _sleeve_v45_drop_forming_bar drops only the forming
      bar; _sleeve_v45_min_open_notional reads the venue-true floor
      (MIN_NOTIONAL + minQty x price) and falls back to $10.
  D10 registry entry: sleeve_v45 FORWARD_TEST, execution_mode sleeve,
      sleeve_capital_pct 0.25, max_stop_pct 0.15, module
      strategies.sleeve_v45.

The synthetic frames end at the latest closed 4h bar so the
entry-delay check passes (signal 1 bar old); stale frames would
rightly refuse entries — that is the delay guard working, not a
test artifact.
"""
import os
import sys
import time

import numpy as np
import pandas as pd
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
STRATEX = os.path.dirname(HERE)
REPO = os.path.dirname(STRATEX)
sys.path.insert(0, STRATEX)
sys.path.insert(0, REPO)

import autonomy.run_daemon as run_daemon
from autonomy.run_daemon import (
    StratexTradingEngine,
    _sleeve_v45_drop_forming_bar,
    _sleeve_v45_min_open_notional,
)

SYMS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT"]
VENUE = "binance_futures"


# ---------------------------------------------------------------------------
# Fakes
# ---------------------------------------------------------------------------


class _FakeOrderResult:
    status = "FILLED"


class _FakePos:
    def __init__(self, side, quantity):
        self.side = side
        self.quantity = quantity


class _FakeTicker:
    def __init__(self, last):
        self.last = last


class _FakeAdapter:
    def demo_addition_fits(self, *args):
        # Isolate manager routing from the real adapter's stop-budget tests.
        return True


    def __init__(self, closes):
        self.closes = closes  # {symbol: last close}
        self.orders = []  # (symbol, side, order_type, qty)
        self.min_notionals = {s: 5.0 for s in SYMS}
        self.min_qtys = {s: 0.0 for s in SYMS}

    def get_ticker(self, symbol):
        return _FakeTicker(self.closes.get(symbol, 100.0))

    def place_order(self, symbol, side, order_type, quantity, **kw):
        self.orders.append((symbol, side, order_type, quantity))
        return _FakeOrderResult()

    def min_notional(self, symbol):
        return self.min_notionals.get(symbol, 0.0)

    def _symbol_filters(self, symbol):
        return {"minQty": self.min_qtys.get(symbol, 0.0)}


class _FakeEngine:
    """MultiVenueEngine stand-in: records every place_order call."""

    def __init__(self, candles, closes):
        self.venues = {VENUE: _FakeAdapter(closes)}
        self.positions = {}
        self.position_opened_at = {}
        self.position_strategy = {}
        self.position_timeframe = {}
        self._candles = candles
        self.orders = []  # engine.place_order kwargs

    def get_risk_summary(self):
        return {"daily_loss_limit_hit": False, "total_equity": 100000.0}

    def get_venue_equity(self, venue):
        return 100000.0

    def get_venue_trading_equity(self, venue):
        # TASK-STR-USDT-001: the daemon sizes on TRADING
        # equity; this fake has no faucet assets, so trading
        # equity == venue equity.
        return 100000.0

    def get_candles(self, venue, symbol, tf, limit):
        return list(self._candles.get(symbol, []))

    def get_ticker(self, venue, symbol):
        return self.venues[venue].get_ticker(symbol)

    def can_open_position(self, venue):
        return True, "OK"

    def place_order(self, venue, symbol, side, order_type, quantity,
                    stop_loss=None, take_profit=None, strategy_name="",
                    timeframe=""):
        self.orders.append({
            "venue": venue, "symbol": symbol, "side": side,
            "order_type": order_type, "quantity": quantity,
            "stop_loss": stop_loss, "take_profit": take_profit,
            "strategy_name": strategy_name, "timeframe": timeframe,
        })
        return _FakeOrderResult()


class _FakeRegistry:
    """strategy_registry stand-in: demo-venue attestation only."""

    def __init__(self, demo):
        self._demo = frozenset(demo)

    def demo_venues(self):
        return self._demo


# ---------------------------------------------------------------------------
# Synthetic feed (fresh: last bar is the latest closed 4h bar)
# ---------------------------------------------------------------------------


def _synthetic_candles(seed=7, n=600):
    """{symbol: [candle dicts]} ending at the latest closed 4h bar."""
    rng = np.random.default_rng(seed)
    now = int(time.time())
    boundary = (now // 14400) * 14400  # latest closed 4h boundary
    last_open = boundary - 14400  # open time of the last closed bar
    idx = pd.date_range(end=pd.Timestamp(last_open, unit="s", tz="UTC"),
                        periods=n, freq="4h", tz="UTC")
    candles = {}
    closes = {}
    for j, s in enumerate(SYMS):
        lr = rng.normal(0.0004 + 0.0002 * j, 0.012 + 0.002 * j, size=n)
        lr = lr + 0.004 * np.sin(np.arange(n) / 97.0 + j)
        close = 100.0 * (1.0 + 0.05 * j) * np.exp(np.cumsum(lr))
        o = np.empty(n)
        o[0] = close[0] * (1 + rng.normal(0, 0.001))
        o[1:] = close[:-1] * (1 + rng.normal(0, 0.001, n - 1))
        h = np.maximum(o, close) * (1 + np.abs(rng.normal(0, 0.002, n)))
        l = np.minimum(o, close) * (1 - np.abs(rng.normal(0, 0.002, n)))
        v = np.abs(rng.normal(1000.0, 200.0, size=n)) + 10.0
        qv = v * close * (0.9 + 0.2 * rng.random(n))
        tq = qv * (0.45 + 0.1 * np.sin(np.arange(n) / 53.0 + j)
                   + 0.02 * rng.normal(0, 1, size=n))
        tq = np.clip(tq, qv * 0.05, qv * 0.95)
        recs = []
        for k, ts in enumerate(idx):
            recs.append({
                "timestamp": int(ts.timestamp()),
                "open": float(o[k]), "high": float(h[k]),
                "low": float(l[k]), "close": float(close[k]),
                "volume": float(v[k]),
                "quote_volume": float(qv[k]),
                "taker_buy_quote_volume": float(tq[k]),
            })
        candles[s] = recs
        closes[s] = float(close[-1])
    return candles, closes


def _daemon(engine, allowlist=None, denylist=None):
    d = StratexTradingEngine.__new__(StratexTradingEngine)
    d.engine = engine
    d.symbols = {VENUE: list(SYMS)}
    d.strategy_allowlist = set(allowlist or ())
    d.strategy_denylist = set(denylist or ())
    d._last_sleeve_v45_exits = 0.0
    d._last_sleeve_v45_entries = 0.0
    return d


@pytest.fixture
def env(monkeypatch):
    monkeypatch.setattr(run_daemon, "strategy_registry",
                        _FakeRegistry([VENUE]))
    monkeypatch.setattr("trading_pause.is_trading_paused", lambda: False)
    monkeypatch.setattr("panic_state.is_panic_active", lambda: False)
    monkeypatch.setattr("panic_state.is_kill_switch_locked", lambda: False)
    candles, closes = _synthetic_candles()
    engine = _FakeEngine(candles, closes)
    return _daemon(engine), engine


def _open_names(engine):
    return {o["strategy_name"] for o in engine.orders}


# ---------------------------------------------------------------------------
# D1/D2: entries open, exits pass does not open
# ---------------------------------------------------------------------------


def test_d1_entries_open_with_real_targets(env):
    daemon, engine = env
    daemon._manage_sleeve_v45_positions(allow_entries=True)
    assert engine.orders, "no orders placed on the entries pass"
    assert _open_names(engine) == {"strategy_sleeve_v45"}
    for o in engine.orders:
        assert o["timeframe"] == "4h"
        # No venue stop-loss: close-only exits are daemon-enforced.
        assert o["stop_loss"] is None, o
        assert o["take_profit"] is None, o
    symbols = {o["symbol"] for o in engine.orders}
    # At $25,000 sleeve equity every synthetic target clears the $5 floor.
    assert symbols == set(SYMS), symbols
    print(f"  D1 opens: {sorted(symbols)} "
          f"({len(engine.orders)} engine orders, "
          f"{len(engine.venues[VENUE].orders)} adapter orders)")
    return "PASS"


def test_d2_exits_pass_opens_nothing(env):
    daemon, engine = env
    daemon._manage_sleeve_v45_positions(allow_entries=False)
    assert engine.orders == []
    assert engine.venues[VENUE].orders == []
    return "PASS"


# ---------------------------------------------------------------------------
# D3/D4: demo attestation + allowlist
# ---------------------------------------------------------------------------


def test_d3_non_demo_venue_opens_nothing(monkeypatch):
    monkeypatch.setattr(run_daemon, "strategy_registry", _FakeRegistry([]))
    monkeypatch.setattr("trading_pause.is_trading_paused", lambda: False)
    monkeypatch.setattr("panic_state.is_panic_active", lambda: False)
    monkeypatch.setattr("panic_state.is_kill_switch_locked", lambda: False)
    candles, closes = _synthetic_candles()
    engine = _FakeEngine(candles, closes)
    daemon = _daemon(engine)
    daemon._manage_sleeve_v45_positions(allow_entries=True)
    assert engine.orders == []
    return "PASS"


def test_d4_allowlist_without_sleeve_opens_nothing(env):
    daemon, engine = env
    daemon.strategy_allowlist = {"strategy_bollinger_trend"}
    daemon._manage_sleeve_v45_positions(allow_entries=True)
    assert engine.orders == []
    return "PASS"


def test_d4b_allowlist_with_sleeve_opens(env):
    daemon, engine = env
    daemon.strategy_allowlist = {"strategy_sleeve_v45"}
    daemon._manage_sleeve_v45_positions(allow_entries=True)
    assert engine.orders, "allowlisted sleeve placed no orders"
    return "PASS"


# ---------------------------------------------------------------------------
# D5: feed without qv/tq fails closed
# ---------------------------------------------------------------------------


def test_d5_no_flow_columns_opens_nothing(env):
    daemon, engine = env
    for s in SYMS:
        for c in engine._candles[s]:
            c.pop("taker_buy_quote_volume", None)
    daemon._manage_sleeve_v45_positions(allow_entries=True)
    assert engine.orders == []
    return "PASS"


# ---------------------------------------------------------------------------
# D6: contention
# ---------------------------------------------------------------------------


def test_d6_contention_skips_foreign_symbol(env):
    daemon, engine = env
    key = f"{VENUE}:SOLUSDT"
    engine.positions[key] = _FakePos("LONG", 1.0)
    engine.position_strategy[key] = "strategy_ensemble_book_4023"
    daemon._manage_sleeve_v45_positions(allow_entries=True)
    symbols = {o["symbol"] for o in engine.orders}
    assert "SOLUSDT" not in symbols, symbols
    assert symbols == set(SYMS) - {"SOLUSDT"}, symbols
    return "PASS"


# ---------------------------------------------------------------------------
# D7/D8: exits + delay, via monkeypatched targets
# ---------------------------------------------------------------------------


def _zero_targets(monkeypatch):
    import autonomy.sleeve_v45_wiring as W45

    def _zero(frames, sleeve_equity, equity_series=None,
              signal_bar_index=None, current_bar_index=None):
        return {
            "weights": {s: 0.0 for s in SYMS},
            "notionals": {s: 0.0 for s in SYMS},
            "stop_distances": {s: 0.05 for s in SYMS},
            "stop_levels": {},
            "heat": {"heat": 0.0, "ok": True, "scale": 1.0, "cap": 0.02},
            "entries_blocked": False,
            "daily_breaker_tripped": False,
            "dd_kill_tripped": False,
            "entry_delay_ok": True,
            "sleeve_equity": float(sleeve_equity),
        }

    monkeypatch.setattr(W45, "sleeve_v45_targets", _zero)


def test_d7_exits_close_held_position(env, monkeypatch):
    daemon, engine = env
    key = f"{VENUE}:SOLUSDT"
    engine.positions[key] = _FakePos("LONG", 2.0)
    engine.position_strategy[key] = "strategy_sleeve_v45"
    _zero_targets(monkeypatch)
    daemon._manage_sleeve_v45_positions(allow_entries=False)
    adapter_orders = engine.venues[VENUE].orders
    assert adapter_orders == [("SOLUSDT", "SELL", "MARKET", 2.0)], adapter_orders
    return "PASS"


def test_d7b_denylist_blocks_entries_not_exits(env, monkeypatch):
    daemon, engine = env
    key = f"{VENUE}:SOLUSDT"
    engine.positions[key] = _FakePos("LONG", 2.0)
    engine.position_strategy[key] = "strategy_sleeve_v45"
    daemon.strategy_denylist = {"strategy_sleeve_v45"}
    _zero_targets(monkeypatch)
    # Exits pass still closes.
    daemon._manage_sleeve_v45_positions(allow_entries=False)
    assert engine.venues[VENUE].orders == [
        ("SOLUSDT", "SELL", "MARKET", 2.0)]
    # Entries pass opens nothing new (denylisted).
    engine.venues[VENUE].orders = []
    engine.positions = {}
    engine.position_strategy = {}
    daemon._last_sleeve_v45_entries = 0.0
    daemon._manage_sleeve_v45_positions(allow_entries=True)
    assert engine.orders == []
    return "PASS"


def test_d8_stale_signal_opens_nothing(env, monkeypatch):
    daemon, engine = env
    import autonomy.sleeve_v45_wiring as W45

    real = W45.sleeve_v45_targets

    def _stale(frames, sleeve_equity, equity_series=None,
               signal_bar_index=None, current_bar_index=None):
        t = real(frames, sleeve_equity, equity_series=equity_series,
                 signal_bar_index=signal_bar_index,
                 current_bar_index=current_bar_index)
        t["entry_delay_ok"] = False
        return t

    monkeypatch.setattr(W45, "sleeve_v45_targets", _stale)
    daemon._manage_sleeve_v45_positions(allow_entries=True)
    assert engine.orders == []
    return "PASS"


# ---------------------------------------------------------------------------
# D9: helpers
# ---------------------------------------------------------------------------


def test_d9_drop_forming_bar():
    now = 1_700_000_000
    closed = {"timestamp": now - 14400 * 2, "close": 100.0}
    forming = {"timestamp": now - 3600, "close": 101.0}
    assert _sleeve_v45_drop_forming_bar([closed, forming], now) == [closed]
    assert _sleeve_v45_drop_forming_bar([closed], now) == [closed]
    assert _sleeve_v45_drop_forming_bar([], now) is None
    # A bar that closed exactly now is closed, not forming.
    edge = {"timestamp": now - 14400, "close": 102.0}
    assert _sleeve_v45_drop_forming_bar([closed, edge], now) == [closed, edge]
    return "PASS"


def test_d9_min_open_notional():
    adapter = _FakeAdapter({})
    adapter.min_notionals = {"BTCUSDT": 50.0}
    adapter.min_qtys = {"BTCUSDT": 0.001}
    # 0.001 BTC x $90,000 = $90 > $50 notional -> $90 floor.
    assert _sleeve_v45_min_open_notional(adapter, "BTCUSDT", 90000.0) == 90.0
    # $5 notional, no minQty -> $5 floor.
    adapter.min_notionals = {"SOLUSDT": 5.0}
    adapter.min_qtys = {"SOLUSDT": 0.0}
    assert _sleeve_v45_min_open_notional(adapter, "SOLUSDT", 150.0) == 5.0
    # Adapter that cannot answer -> $10 overlay floor.
    assert _sleeve_v45_min_open_notional(object(), "BTCUSDT", 90000.0) == 10.0
    return "PASS"


# ---------------------------------------------------------------------------
# D10: registry entry
# ---------------------------------------------------------------------------


def test_d10_registry_entry():
    from config_strategy import PRODUCTION_STRATEGY_REGISTRY

    e = PRODUCTION_STRATEGY_REGISTRY["sleeve_v45"]
    assert e["status"] == "FORWARD_TEST"
    assert e["execution_mode"] == "sleeve"
    assert e["sleeve_capital_pct"] == 0.25
    assert e["max_stop_pct"] == 0.15
    assert e["module"] == "strategies.sleeve_v45"
    assert e["forward_protocol"] is True
    assert e["lane_assets"] == SYMS
    assert e["timeframe"] == "4h"
    assert e["risk_per_trade_pct"] == 0.001
    assert e["max_heat_pct"] == 0.02
    # v4.3 stays DISABLED and unwired: this PR does not touch it.
    v43 = PRODUCTION_STRATEGY_REGISTRY["sleeve_v43"]
    assert v43["sleeve_capital_pct"] is None
    assert "execution_mode" not in v43 or v43.get("execution_mode") != "sleeve"


def test_sleeve_entries_respect_venue_budget(env):
    daemon, engine = env
    calls = []
    engine.venues[VENUE].demo_addition_fits = lambda *a: calls.append(a) or False
    daemon._manage_sleeve_v45_positions(allow_entries=True)
    assert calls and not engine.orders and not engine.venues[VENUE].orders


def test_binance_sleeve_without_proposed_stop_stays_flat(env):
    from exchanges.binance_futures_adapter import BinanceFuturesAdapter
    daemon, engine = env
    adapter = engine.venues[VENUE]
    adapter._hedge_mode = False
    adapter.demo_addition_fits = BinanceFuturesAdapter.demo_addition_fits.__get__(adapter)
    daemon._manage_sleeve_v45_positions(allow_entries=True)
    assert not engine.orders and not adapter.orders
