"""Tests for TASK-STR-USDT-001 (2026-12-15): USDT-only sizing + sleeve reservation.

Defect 1 — sizing read venue-reported equity (~$10,344, which values
the Binance demo faucet BTC/USDC grants) while tradeable equity is
the USDT futures margin balance only ($4,982.64 live 2026-12-15).
Real risk was ~0.21% per trade, double the intended 0.1%. These
tests pin the fix with the live 15 Dec numbers, first-hand, no
venue contact:
  E1  get_venue_trading_equity == USDT wallet + unrealized PnL.
  E2  get_venue_equity still returns the venue-reported total
      (reporting unchanged; only sizing moved).
  E3  get_total_equity + equity_snapshot + get_risk_summary all on
      the trading basis.
  E4  fail-closed: no USDT balance readable -> trading equity 0.0
      (never falls back to the reported total).
  E5  non-Binance venues are untouched (trading == venue equity).

Defect 2 — the v4.5 sleeve starved: every manager pass logged
"0 orders, 5 contention skips" because decl_0044 held all 5 sleeve
symbols and one venue position per symbol means the sleeve manager
skips them. The fix reserves the sleeve symbols for the sleeve
book (reassignment + natural wind-down; no forced closes):
  R1  _execute_signal with a bracket signal for a reserved symbol
      returns False and places no order.
  R2  the same signal on a non-reserved symbol still executes.
  R3  the sleeve shock leg is exempt (its FWD-016 deferred retry
      routes through _execute_signal).
  R4  _sleeve_reserved_symbols() returns the judged 5 from the real
      registry, grows when a sleeve-mode entry is added, and its
      fallback is exactly the judged 5.
  R5  the overlay opens nothing NEW in a reserved symbol ("held"),
      while a close of an existing overlay position still runs.
  R6  the sleeve manager places orders on its symbols once they are
      free (fixed wiring targets) — the reservation unblocks the
      sleeve; its own contention check still skips a held symbol
      (pinned by test_sleeve_v45_daemon D6).
"""
import os
import sys
import time
from types import SimpleNamespace

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
STRATEX = os.path.dirname(HERE)
REPO = os.path.dirname(STRATEX)
sys.path.insert(0, STRATEX)
sys.path.insert(0, REPO)

import autonomy.run_daemon as run_daemon
from autonomy.multi_venue_engine import MultiVenueEngine
from autonomy.run_daemon import StratexTradingEngine

VENUE = "binance_futures"
SYMS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT"]

# Live 2026-12-15 ~12:40 IST probe (Stratex-Server, read-only):
# reported equity $10,344.16, unrealized +$83.86, USDT wallet
# $4,898.78, USDC 5,000, BTC 0.01.
REPORTED = 10344.16
USDT_WALLET = 4898.78
UNREALIZED = 83.86
USDT_ONLY = USDT_WALLET + UNREALIZED  # 4982.64


# ---------------------------------------------------------------------------
# Engine-level fakes (Defect 1)
# ---------------------------------------------------------------------------


class _Bal:
    def __init__(self, total):
        self.total = total


class _FakeBinanceVenue:
    """Binance demo venue stand-in with the live 15 Dec numbers."""

    def __init__(self, usdt_total=USDT_WALLET, unrealized=UNREALIZED,
                 reported=REPORTED, balances=None):
        self._summary = {
            "balance": reported,
            "equity": reported,
            "unrealized_pnl": unrealized,
        }
        if balances is None:
            balances = {
                "USDT": _Bal(usdt_total),
                "BTC": _Bal(0.01),
                "USDC": _Bal(5000.0),
            }
        self._balances = balances

    def get_account_summary(self):
        return dict(self._summary)

    def get_balance(self):
        return dict(self._balances)

    def get_positions(self):
        return []


class _RaisingBalanceVenue(_FakeBinanceVenue):
    def get_balance(self):
        raise RuntimeError("balance read failed")


class _FakeOandaVenue:
    """A non-Binance venue: no faucet assets, plain venue equity."""

    def __init__(self, equity=5000.0):
        self._summary = {"balance": equity, "equity": equity,
                         "unrealized_pnl": 0.0}

    def get_account_summary(self):
        return dict(self._summary)

    def get_balance(self):
        return {}

    def get_positions(self):
        return []


def _engine(venues):
    eng = MultiVenueEngine.__new__(MultiVenueEngine)
    eng.venues = venues
    eng.venue_health = {}
    eng.positions = {}
    eng.position_opened_at = {}
    eng.position_strategy = {}
    eng.position_timeframe = {}
    eng.realized_pnl = 0.0
    eng.daily_realized_pnl = 0.0
    # Seeded for today so _check_daily_reset takes neither branch
    # (and never calls save_state on this bare engine).
    eng.daily_start_equity = USDT_ONLY
    eng.daily_start_date = time.strftime("%Y-%m-%d")
    eng.daily_loss_limit_hit = False
    eng.max_total_positions = 9999
    return eng


# ---------------------------------------------------------------------------
# E1–E5: USDT-only trading equity
# ---------------------------------------------------------------------------


def test_e1_trading_equity_is_usdt_only():
    eng = _engine({VENUE: _FakeBinanceVenue()})
    assert eng.get_venue_trading_equity(VENUE) == pytest.approx(USDT_ONLY)


def test_e2_reported_equity_unchanged():
    eng = _engine({VENUE: _FakeBinanceVenue()})
    assert eng.get_venue_equity(VENUE) == pytest.approx(REPORTED)


def test_e3_totals_snapshot_and_risk_on_trading_basis():
    eng = _engine({VENUE: _FakeBinanceVenue()})
    assert eng.get_total_equity() == pytest.approx(USDT_ONLY)
    snap = eng.equity_snapshot()
    assert snap["total_equity"] == pytest.approx(USDT_ONLY)
    assert snap["venues"][VENUE] == pytest.approx(USDT_ONLY)
    assert snap["venues_reported"][VENUE] == pytest.approx(REPORTED)
    assert snap["excluded_venues"] == []
    risk = eng.get_risk_summary()
    assert risk["total_equity"] == pytest.approx(USDT_ONLY)


def test_e4_fail_closed_without_usdt_balance():
    no_usdt = _FakeBinanceVenue(balances={"BTC": _Bal(0.01)})
    eng = _engine({VENUE: no_usdt})
    assert eng.get_venue_trading_equity(VENUE) == 0.0
    assert eng.get_total_equity() == 0.0
    raising = _RaisingBalanceVenue()
    eng2 = _engine({VENUE: raising})
    assert eng2.get_venue_trading_equity(VENUE) == 0.0


def test_e5_non_binance_venue_untouched():
    eng = _engine({
        VENUE: _FakeBinanceVenue(),
        "oanda": _FakeOandaVenue(5000.0),
    })
    assert eng.get_venue_trading_equity("oanda") == pytest.approx(5000.0)
    assert eng.get_total_equity() == pytest.approx(USDT_ONLY + 5000.0)


# ---------------------------------------------------------------------------
# Daemon-level fakes (Defect 2: _execute_signal reservation)
# ---------------------------------------------------------------------------


class _GateTicker:
    last = 100.0


class _GateAdapter:
    def demo_stop_risk(self, expected, friction):
        return 0.0

    def round_quantity(self, symbol, qty):
        return qty

    def min_notional(self, symbol):
        return 0.0


class _GateEngine:
    """Minimal MultiVenueEngine stand-in for _execute_signal."""

    def __init__(self):
        self.venues = {VENUE: _GateAdapter()}
        self.positions = {}
        self.position_strategy = {}
        self.orders = []

    def can_open_position(self, venue):
        return True, ""

    def has_open_position(self, venue, symbol):
        return False

    def symbol_in_cooldown(self, venue, symbol):
        return False

    def get_ticker(self, venue, symbol):
        return _GateTicker()

    def get_candles(self, venue, symbol, timeframe, limit):
        return [
            {"open": 100.0, "high": 101.0, "low": 99.0, "close": 100.0,
             "volume": 1.0}
            for _ in range(30)
        ]

    def get_venue_equity(self, venue):
        return 10000.0

    def get_venue_trading_equity(self, venue):
        return 10000.0

    def get_risk_summary(self):
        return {"total_equity": 10000.0}

    def get_free_margin(self, venue):
        return 100000.0

    def place_order(self, **kwargs):
        from exchanges.base_exchange import UnifiedOrderResult

        self.orders.append(kwargs)
        return UnifiedOrderResult(
            order_id="USDT-1", symbol=kwargs["symbol"], side=kwargs["side"],
            order_type="MARKET", price=100.0, quantity=kwargs["quantity"],
            status="FILLED", executed_qty=kwargs["quantity"], avg_price=100.0,
        )


def _gate_daemon(engine):
    d = StratexTradingEngine.__new__(StratexTradingEngine)
    d.engine = engine
    d.min_stop_pct = 0.005
    d.max_stop_pct = 0.030
    d.risk_per_trade = 0.005
    d.max_heat_pct = 0.02  # FWD-006 package (the heat cap reads this)
    d.max_position_pct = 0.10
    d.adx_threshold = 0.0
    d.fee_rate_roundtrip = 0.0008
    d.min_expectancy_r = 0.38
    d.strategy_priors = {
        "strategy_bollinger_trend_4h": 0.5,
        "strategy_sleeve_shock_breakout": 0.5,
    }
    return d


@pytest.fixture
def _no_pause(monkeypatch):
    monkeypatch.setattr("trading_pause.is_trading_paused", lambda: False)
    monkeypatch.setattr("panic_state.is_panic_active", lambda: False)
    monkeypatch.setattr("panic_state.is_kill_switch_locked", lambda: False)


# Signal geometry from RD-010: price 100, sl 1%, tp 2%, prior 0.5 ->
# expectancy 0.42R >= 0.38 floor, so the signal WOULD execute but for
# the reservation.
_BRACKET_SIGNAL = {
    "side": "BUY",
    "strategy": "strategy_bollinger_trend_4h",
    "sl_dist": 1.0,
    "tp_dist": 2.0,
}


def test_r1_bracket_entry_blocked_on_reserved_symbol(_no_pause):
    engine = _GateEngine()
    daemon = _gate_daemon(engine)
    assert daemon._execute_signal(
        VENUE, "BTCUSDT", dict(_BRACKET_SIGNAL), "4h"
    ) is False
    assert engine.orders == []


def test_r2_same_signal_executes_on_free_symbol(_no_pause):
    engine = _GateEngine()
    daemon = _gate_daemon(engine)
    assert daemon._execute_signal(
        VENUE, "ADAUSDT", dict(_BRACKET_SIGNAL), "4h"
    ) is True
    assert len(engine.orders) == 1
    assert engine.orders[0]["symbol"] == "ADAUSDT"


def test_r3_sleeve_shock_leg_exempt(_no_pause):
    engine = _GateEngine()
    daemon = _gate_daemon(engine)
    sig = dict(_BRACKET_SIGNAL)
    sig["strategy"] = "strategy_sleeve_shock_breakout"
    assert daemon._execute_signal(VENUE, "BTCUSDT", sig, "1w") is True
    assert len(engine.orders) == 1


# ---------------------------------------------------------------------------
# R4: the reserved set itself
# ---------------------------------------------------------------------------


def test_r4_reserved_symbols_from_real_registry():
    d = StratexTradingEngine.__new__(StratexTradingEngine)
    reserved = d._sleeve_reserved_symbols()
    assert set(reserved) >= set(SYMS)
    assert set(run_daemon.SLEEVE_RESERVED_SYMBOLS_FALLBACK) == set(SYMS)


def test_r4_reservation_grows_with_sleeve_entry(monkeypatch):
    import config_strategy

    real = config_strategy.PRODUCTION_STRATEGY_REGISTRY
    grown = dict(real)
    grown["zzz_test_sleeve"] = {
        "status": "FORWARD_TEST",
        "execution_mode": "sleeve",
        "lane_assets": ["ADAUSDT"],
    }
    monkeypatch.setattr(
        config_strategy, "PRODUCTION_STRATEGY_REGISTRY", grown
    )
    d = StratexTradingEngine.__new__(StratexTradingEngine)
    assert "ADAUSDT" in d._sleeve_reserved_symbols()


# ---------------------------------------------------------------------------
# R5: overlay opens gated, closes untouched
# ---------------------------------------------------------------------------


class _OverlayAdapter:
    def __init__(self):
        self.orders = []

    def place_order(self, symbol, side, order_type, quantity, **kw):
        self.orders.append((symbol, side, order_type, quantity))
        return SimpleNamespace(status="FILLED", order_id="x")


class _OverlayEngine:
    def __init__(self, closes, price=None):
        self.venues = {VENUE: _OverlayAdapter()}
        self.positions = {}
        self.position_strategy = {}
        self.position_timeframe = {}
        self._closes = closes
        self._price = price if price is not None else closes[-1]
        self.opened = []

    def get_candles(self, venue, symbol, timeframe="15m", limit=100):
        now = time.time()
        step = 86400 if timeframe == "1d" else 14400
        start = now - step * (len(self._closes) + 1)
        return [
            {"timestamp": start + step * i, "open": c, "high": c,
             "low": c, "close": c}
            for i, c in enumerate(self._closes)
        ]

    def get_ticker(self, venue, symbol):
        return SimpleNamespace(last=self._price)

    def get_venue_equity(self, venue):
        return 20000.0

    def get_venue_trading_equity(self, venue):
        return 20000.0

    def can_open_position(self, venue):
        return True, ""

    def place_order(self, venue, symbol, side, order_type, quantity,
                    price=None, stop_loss=None, take_profit=None,
                    strategy_name="", timeframe=""):
        self.opened.append((symbol, side, quantity, strategy_name))
        key = f"{venue}:{symbol}"
        self.positions[key] = SimpleNamespace(
            symbol=symbol,
            side="LONG" if side == "BUY" else "SHORT",
            quantity=quantity,
        )
        self.position_strategy[key] = strategy_name
        self.position_timeframe[key] = timeframe
        return SimpleNamespace(status="FILLED", order_id="y")


def _overlay_daemon(engine):
    daemon = StratexTradingEngine.__new__(StratexTradingEngine)
    daemon.engine = engine
    daemon.symbols = {VENUE: ["BTCUSDT"]}
    daemon.strategy_denylist = set()
    daemon.strategy_allowlist = set()
    daemon._last_overlay_exits = 0.0
    daemon._last_overlay_entries = 0.0
    daemon._overlay_entries_blocked = lambda: False
    return daemon


def _trend_closes(n=400, drift=0.004, seed=3):
    rng = np.random.default_rng(seed)
    rets = rng.normal(drift, 0.005, n)
    return list(100.0 * np.cumprod(1.0 + rets))


@pytest.fixture(autouse=True)
def _demo_venues(monkeypatch):
    from strategies.strategy_registry import strategy_registry

    monkeypatch.setattr(
        strategy_registry, "demo_venues",
        lambda: frozenset({VENUE}),
    )
    monkeypatch.setattr("trading_pause.is_trading_paused", lambda: False)
    monkeypatch.setattr("panic_state.is_panic_active", lambda: False)
    monkeypatch.setattr("panic_state.is_kill_switch_locked", lambda: False)


def _only_overlay_config(monkeypatch, key="overlay_tsmom42_vt60_none_1d"):
    """Restrict the manager to one config for deterministic tests."""
    import config_strategy

    real = config_strategy.PRODUCTION_STRATEGY_REGISTRY
    monkeypatch.setattr(
        config_strategy, "PRODUCTION_STRATEGY_REGISTRY",
        {key: real[key]},
    )


def test_r5_overlay_open_blocked_on_reserved_symbol(monkeypatch):
    _only_overlay_config(monkeypatch)
    engine = _OverlayEngine(_trend_closes())
    daemon = _overlay_daemon(engine)
    daemon._manage_overlay_positions(allow_entries=True)
    # The identical setup opens 1 order with the reservation disabled
    # (test_fwd021_overlay_service.test_manager_opens_on_uptrend).
    assert engine.opened == []
    assert engine.venues[VENUE].orders == []


def test_r5_overlay_close_still_runs_on_reserved_symbol(monkeypatch):
    _only_overlay_config(monkeypatch)
    closes = _trend_closes()
    engine = _OverlayEngine(closes)
    key = f"{VENUE}:BTCUSDT"
    engine.positions[key] = SimpleNamespace(
        symbol="BTCUSDT", side="LONG", quantity=0.25)
    engine.position_strategy[key] = "strategy_overlay_tsmom42_vt60_none_1d"
    crash = list(closes[-1] * np.cumprod(1.0 + np.full(80, -0.01)))
    engine._closes = closes + crash
    engine._price = engine._closes[-1]
    daemon = _overlay_daemon(engine)
    daemon._manage_overlay_positions(allow_entries=False)
    adapter_orders = engine.venues[VENUE].orders
    assert len(adapter_orders) == 1
    assert adapter_orders[0][1] == "SELL"  # closing the long
    assert engine.opened == []  # no new open in the exits pass


# ---------------------------------------------------------------------------
# R6: sleeve manager places orders once its symbols are free
# ---------------------------------------------------------------------------


class _SleeveOrderResult:
    status = "FILLED"


class _SleeveAdapter:
    def demo_addition_fits(self, *args):
        # This test isolates sizing on an approved target. Real Binance rejects unbounded adds.
        return True

    def __init__(self):
        self.orders = []
        self.min_notionals = {s: 5.0 for s in SYMS}
        self.min_qtys = {s: 0.0 for s in SYMS}

    def get_ticker(self, symbol):
        return SimpleNamespace(last=100.0)

    def place_order(self, symbol, side, order_type, quantity, **kw):
        self.orders.append((symbol, side, order_type, quantity))
        return _SleeveOrderResult()

    def min_notional(self, symbol):
        return self.min_notionals.get(symbol, 0.0)

    def _symbol_filters(self, symbol):
        return {"minQty": self.min_qtys.get(symbol, 0.0)}


class _SleeveEngine:
    def __init__(self):
        self.venues = {VENUE: _SleeveAdapter()}
        self.positions = {}
        self.position_opened_at = {}
        self.position_strategy = {}
        self.position_timeframe = {}
        self.orders = []

    def get_risk_summary(self):
        return {"daily_loss_limit_hit": False, "total_equity": 100000.0}

    def get_venue_equity(self, venue):
        return 100000.0

    def get_venue_trading_equity(self, venue):
        return 100000.0

    def get_candles(self, venue, symbol, tf, limit):
        # Two closed 4h bars: the manager's forming-bar drop keeps
        # both, and the monkeypatched targets ignore the frames.
        now = int(time.time())
        boundary = (now // 14400) * 14400
        return [
            {"timestamp": boundary - 28800, "open": 100.0, "high": 100.0,
             "low": 100.0, "close": 100.0, "volume": 1.0,
             "quote_volume": 100000.0, "taker_buy_quote_volume": 50000.0},
            {"timestamp": boundary - 14400, "open": 100.0, "high": 100.0,
             "low": 100.0, "close": 100.0, "volume": 1.0,
             "quote_volume": 100000.0, "taker_buy_quote_volume": 50000.0},
        ]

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
        return _SleeveOrderResult()


def _fixed_targets(monkeypatch, weights):
    import autonomy.sleeve_v45_wiring as W45

    def _fixed(frames, sleeve_equity, equity_series=None,
               signal_bar_index=None, current_bar_index=None):
        return {
            "weights": dict(weights),
            "notionals": {s: weights.get(s, 0.0) * sleeve_equity
                          for s in SYMS},
            "stop_distances": {s: 0.05 for s in SYMS},
            "stop_levels": {},
            "heat": {"heat": 0.0, "ok": True, "scale": 1.0, "cap": 0.02},
            "entries_blocked": False,
            "daily_breaker_tripped": False,
            "dd_kill_tripped": False,
            "entry_delay_ok": True,
            "sleeve_equity": float(sleeve_equity),
        }

    monkeypatch.setattr(W45, "sleeve_v45_targets", _fixed)


def _sleeve_daemon(engine):
    d = StratexTradingEngine.__new__(StratexTradingEngine)
    d.engine = engine
    d.symbols = {VENUE: list(SYMS)}
    d.strategy_allowlist = set()
    d.strategy_denylist = set()
    d._last_sleeve_v45_exits = 0.0
    d._last_sleeve_v45_entries = 0.0
    return d


def test_r6_sleeve_opens_when_symbols_free(monkeypatch):
    monkeypatch.setattr(
        run_daemon, "strategy_registry",
        SimpleNamespace(demo_venues=lambda: frozenset({VENUE})),
    )
    _fixed_targets(monkeypatch, {s: 0.01 for s in SYMS})
    engine = _SleeveEngine()
    daemon = _sleeve_daemon(engine)
    daemon._manage_sleeve_v45_positions(allow_entries=True)
    assert engine.orders, "sleeve placed no orders on free symbols"
    assert {o["strategy_name"] for o in engine.orders} == {
        "strategy_sleeve_v45"}
    assert {o["symbol"] for o in engine.orders} == set(SYMS)
    # Sleeve equity is 25% of the fake's TRADING equity ($100,000),
    # so each 1% weight is a $250 notional — above the $5 floor.
    for o in engine.orders:
        assert o["quantity"] == pytest.approx(2.5)
        assert o["stop_loss"] is None


@pytest.mark.parametrize("field,value", [
    ("wallet", False), ("wallet", None), ("wallet", float("inf")),
    ("pnl", None), ("pnl", False), ("pnl", float("nan")), ("observed", False),
])
def test_invalid_usdt_inputs_exclude_venue_from_sizing_and_measurement(field, value):
    venue = _FakeBinanceVenue(usdt_total=value if field == "wallet" else USDT_WALLET)
    if field == "pnl":
        venue._summary["unrealized_pnl"] = value
    if field == "observed":
        venue._summary["unrealized_observed"] = value
    engine = _engine({VENUE: venue})
    assert engine.get_venue_trading_equity(VENUE) == 0
    snapshot = engine.equity_snapshot()
    assert snapshot["venues"][VENUE] is None
    assert snapshot["excluded_venues"] == [VENUE]
    assert snapshot["venues_reported"][VENUE] == REPORTED
    assert VENUE not in snapshot["venues_unrealized"]
    risk = engine.get_risk_summary()
    assert risk["total_equity"] == 0
    assert VENUE in risk["venue_alerts"]
    assert risk["daily_loss_pct"] is None
    assert not risk["daily_loss_limit_hit"]
