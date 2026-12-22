"""
tests/test_binance_futures_live_gate.py — TASK-TRUST-001 regression coverage.

Locks in the fail-closed live-trading contract for BinanceFuturesAdapter,
which (unlike the adapters in exchange_implementations.py, TASK-STR-001) had
NO code-level live gate: live vs demo/testnet was purely an env decision, so
BINANCE_ENV unset + BINANCE_TESTNET=false resolved the adapter to the live
fapi.binance.com endpoint silently.

Contract now enforced:
1. TRADING_MODE=LIVE / LIVE_TRADING_ENABLED=1 is permanently blocked
   (construction and every order/cancel path).
2. A live-endpoint adapter (fapi.binance.com) cannot even be CONSTRUCTED
   without BOTH explicit ALLOW_LIVE_TRADING=true AND the code-level
   LIVE_TRADING_ENABLED invariant in config.py (TASK-STR-SAFETY-001) —
   environment alone never unlocks it — before any network activity.
3. demo construction is unaffected; testnet construction is refused (the
   classic-testnet venue was retired by owner decision 2026-11-15,
   TASK-STR-RETIRE-001, and excised in TASK-STR-FWD-032).
4. place_order / cancel_order / cancel_algo_order re-check the gate
   (defense in depth) so a post-construction live flip cannot trade.

No production exchange is contacted: network calls are patched out.
"""

import pytest

import config  # imported at collection (clean env) — config validates the
# environment at import time, so tests must not first-import it mid-test.
from exchanges.binance_futures_adapter import BinanceFuturesAdapter

_ENV_KEYS = (
    "TRADING_MODE",
    "LIVE_TRADING_ENABLED",
    "ALLOW_LIVE_TRADING",
    "BINANCE_ENV",
    "BINANCE_TESTNET",
    "BINANCE_API_KEY",
    "BINANCE_API_SECRET",
)


def _clear_env(monkeypatch):
    for key in _ENV_KEYS:
        monkeypatch.delenv(key, raising=False)


@pytest.fixture
def adapter_cls(monkeypatch):
    """BinanceFuturesAdapter with all network activity patched out."""
    _clear_env(monkeypatch)
    monkeypatch.setattr(BinanceFuturesAdapter, "_sync_time", lambda self: None)
    monkeypatch.setattr(BinanceFuturesAdapter, "_ensure_position_mode", lambda self: None)
    return BinanceFuturesAdapter


def test_env_unset_refuses_retired_venue(adapter_cls, monkeypatch):
    """An unset BINANCE_ENV used to default to the retired testnet venue."""
    with pytest.raises(PermissionError, match="retired"):
        adapter_cls()


def test_binance_env_testnet_refused_retired_venue(adapter_cls, monkeypatch):
    """BINANCE_ENV=testnet resolves to the retired venue and is refused."""
    monkeypatch.setenv("BINANCE_ENV", "testnet")
    with pytest.raises(PermissionError, match="retired"):
        adapter_cls()


def test_binance_env_live_refused_without_optin(adapter_cls, monkeypatch):
    monkeypatch.setenv("BINANCE_ENV", "live")
    with pytest.raises(PermissionError, match="ALLOW_LIVE_TRADING=true"):
        adapter_cls()


def test_trading_mode_live_permanently_blocked(adapter_cls, monkeypatch):
    monkeypatch.setenv("TRADING_MODE", "LIVE")
    with pytest.raises(PermissionError, match="permanently blocked"):
        adapter_cls()


def test_live_trading_enabled_flag_blocked(adapter_cls, monkeypatch):
    monkeypatch.setenv("LIVE_TRADING_ENABLED", "1")
    with pytest.raises(PermissionError, match="permanently blocked"):
        adapter_cls()


def test_live_construction_refused_with_env_optin_alone(adapter_cls, monkeypatch):
    """TASK-STR-SAFETY-001: ALLOW_LIVE_TRADING=true ALONE must NOT unlock
    live construction. The environment can never authorize live trading by
    itself — the code-level invariant in config.py must also be flipped."""
    monkeypatch.setenv("BINANCE_ENV", "live")
    monkeypatch.setenv("ALLOW_LIVE_TRADING", "true")
    with pytest.raises(PermissionError, match="ALLOW_LIVE_TRADING=true"):
        adapter_cls()


def test_live_construction_allowed_only_with_both_gates(adapter_cls, monkeypatch):
    """With BOTH gates open — the owner's env opt-in AND the code-level
    LIVE_TRADING_ENABLED invariant in config.py flipped by a human code
    edit — a live-endpoint adapter may exist (construction only; the
    endpoint resolution is auditable, never silent)."""
    monkeypatch.setenv("BINANCE_ENV", "live")
    monkeypatch.setenv("ALLOW_LIVE_TRADING", "true")
    monkeypatch.setattr(config, "LIVE_TRADING_ENABLED", True)
    adapter = adapter_cls()
    assert adapter.environment == "live"
    assert adapter.base_url == "https://fapi.binance.com"


def test_demo_construction_unchanged(adapter_cls, monkeypatch):
    monkeypatch.setenv("BINANCE_ENV", "demo")
    adapter = adapter_cls()
    assert adapter.environment == "demo"
    assert adapter.base_url == "https://demo-fapi.binance.com"


def test_testnet_construction_refused_retired_venue(adapter_cls, monkeypatch):
    """TASK-STR-FWD-032: the retired classic-testnet venue can no longer be
    constructed. BINANCE_ENV=testnet is refused fail-closed."""
    monkeypatch.setenv("BINANCE_ENV", "testnet")
    with pytest.raises(PermissionError, match="retired"):
        adapter_cls()


def _demo_adapter(adapter_cls, monkeypatch):
    monkeypatch.setenv("BINANCE_ENV", "demo")
    return adapter_cls()


def test_place_order_refuses_post_construction_live_flip(adapter_cls, monkeypatch):
    """Defense in depth: flipping .environment to live after construction
    cannot route orders to the live endpoint."""
    adapter = _demo_adapter(adapter_cls, monkeypatch)
    adapter.environment = "live"
    with pytest.raises(PermissionError, match="live-endpoint order refused"):
        adapter.place_order("BTCUSDT", "BUY", "MARKET", 0.01)


def test_cancel_paths_refuse_post_construction_live_flip(adapter_cls, monkeypatch):
    adapter = _demo_adapter(adapter_cls, monkeypatch)
    adapter.environment = "live"
    with pytest.raises(PermissionError, match="live-endpoint order refused"):
        adapter.cancel_order("BTCUSDT", "1")
    with pytest.raises(PermissionError, match="live-endpoint order refused"):
        adapter.cancel_algo_order(12345)


def test_order_path_rechecks_trading_mode(adapter_cls, monkeypatch):
    """TRADING_MODE can change after construction; every order path re-checks."""
    adapter = _demo_adapter(adapter_cls, monkeypatch)
    monkeypatch.setenv("TRADING_MODE", "LIVE")
    with pytest.raises(PermissionError, match="permanently blocked"):
        adapter.place_order("BTCUSDT", "BUY", "MARKET", 0.01)
    with pytest.raises(PermissionError, match="permanently blocked"):
        adapter.cancel_order("BTCUSDT", "1")


@pytest.mark.parametrize("mode", [
    "rounded", "rounded_bad_quote", "rounded_bad_average", "rounded_missing",
    "recovered", "long", "existing", "timeout", "wrong_qty", "changed_entry",
    "later_position", "disappeared", "unknown_orders", "conflict", "retry_rejected",
    "readback_missing", "target_only", "crossed", "repeat_4509",
])
def test_demo_bracket_recovery_does_not_repeat_entry(adapter_cls, monkeypatch, mode):
    from types import SimpleNamespace
    from urllib.parse import urlsplit, parse_qs
    import trading_pause

    monkeypatch.setenv("BINANCE_ENV", "demo")
    adapter = adapter_cls("test", "fixture")
    monkeypatch.setattr(adapter, "_ensure_leverage", lambda s: True)
    monkeypatch.setattr(adapter, "_format_price", lambda s,p: str(p))
    monkeypatch.setattr(adapter, "_format_quantity", lambda s,q: str(q))
    pauses, submits, orders = [], [], []
    monkeypatch.setattr(trading_pause, "set_trading_paused", lambda paused, actor: pauses.append(paused))
    side = "BUY" if mode == "long" else "SELL"
    stop, target = (95, 110) if side == "BUY" else (105, 90)

    def request(method, url, **kwargs):
        path = urlsplit(url).path
        params = {k:v[0] for k,v in parse_qs(urlsplit(url).query).items()}
        assert urlsplit(url).hostname == "demo-fapi.binance.com"

        def reply(data, status=200):
            return SimpleNamespace(status_code=status, json=lambda: data, text=str(data))

        if path == "/fapi/v1/order":
            assert method == "POST"
            submits.append("ENTRY")
            if mode.startswith("rounded"):
                fill = dict(status="FILLED", orderId=1, symbol="XYZUSDT", side=side,
                            avgPrice="100.1233" if mode == "rounded_bad_average" else "100.1234",
                            executedQty="2", updateTime=10000)
                if mode != "rounded_missing":
                    fill["cumQuote"] = "200.24683" if mode == "rounded_bad_quote" else "200.24682"
                return reply(fill)
            return reply(dict(status="FILLED", orderId=1, symbol="XYZUSDT", side=side,
                              avgPrice="100", executedQty="2", updateTime=10000))
        if path == "/fapi/v2/positionRisk":
            assert method == "GET"
            pos = dict(positionAmt="2" if side == "BUY" else "-2", symbol="XYZUSDT",
                       positionSide="BOTH", entryPrice="100", markPrice="100", updateTime=10000)
            if mode.startswith("rounded"):
                pos["entryPrice"] = "100.12341000000"
            if mode == "wrong_qty":
                pos["positionAmt"] = "-3"
            if mode == "changed_entry":
                pos["entryPrice"] = "99"
            if mode == "later_position":
                pos["updateTime"] = 30000
            if mode == "crossed":
                pos["markPrice"] = "106"
            return reply([] if mode == "disappeared" else [pos])
        if path == "/fapi/v1/openAlgoOrders":
            assert method == "GET"
            return reply(None if mode == "unknown_orders" else list(orders))
        assert path == "/fapi/v1/algoOrder" and method == "POST"
        kind = params["type"]
        submits.append(kind)
        assert params["side"] == ("SELL" if side == "BUY" else "BUY")
        assert params["closePosition"] == "true"
        leg = dict(params, orderType=kind, algoStatus="NEW", positionSide="BOTH", algoId=77)
        if kind == "TAKE_PROFIT_MARKET":
            if mode == "target_only":
                return reply({"code": -1000}, 400)
            orders.append(leg)
            return reply(leg)
        if mode == "timeout":
            raise TimeoutError()
        if submits.count(kind) == 1 or mode == "repeat_4509":
            if mode == "existing":
                orders.append(leg)
            if mode == "conflict":
                orders.append(dict(leg, triggerPrice="107"))
            return reply({"code": -4509}, 400)
        if mode == "retry_rejected":
            return reply({"code": -1000}, 400)
        if mode != "readback_missing":
            orders.append(leg)
        return reply(leg)

    monkeypatch.setattr(adapter.session, "request", request)
    result = adapter.place_order("XYZUSDT", side, "MARKET", 2,
                                 stop_loss=stop, take_profit=target)
    assert result.status == "FILLED"
    assert submits.count("ENTRY") == 1
    recovered = mode in ("rounded", "recovered", "long", "existing", "target_only")
    retry = mode in ("rounded", "recovered", "long", "retry_rejected", "readback_missing", "target_only", "repeat_4509")
    assert submits.count("STOP_MARKET") == (2 if retry else 1)
    assert result.stop_confirmed is recovered
    assert result.target_confirmed is (recovered and mode != "target_only")
    assert submits.count("TAKE_PROFIT_MARKET") == int(recovered)
    assert pauses == ([] if recovered else [True])


def test_unconfirmed_levels_never_disguise_a_filled_demo_order(monkeypatch):
    from types import SimpleNamespace
    from autonomy.multi_venue_engine import MultiVenueEngine
    from measurement import fill_ledger

    tags = []
    monkeypatch.setattr(fill_ledger, "append_position_tag", tags.append)
    fill = SimpleNamespace(status="FILLED", executed_qty=2, avg_price=100,
                           order_id="1", stop_confirmed=False, target_confirmed=False)
    engine = MultiVenueEngine.__new__(MultiVenueEngine)
    engine.venues = {"binance_futures": SimpleNamespace(place_order=lambda **kw: fill)}
    engine.can_open_position = lambda venue: (True, "")
    engine.telegram_bot = None
    engine.order_history = []
    engine.positions, engine.position_strategy = {}, {}
    engine.position_opened_at, engine.position_timeframe = {}, {}
    result = engine.place_order("binance_futures", "XYZUSDT", "SELL", "MARKET", 2,
                                stop_loss=105, take_profit=90, strategy_name="paper")
    assert result is fill and tags[0]["order_id"] == "1"
    pos = engine.positions["binance_futures:XYZUSDT"]
    assert pos.quantity == 2 and pos.stop_loss == pos.take_profit == 0
    assert engine.order_history[0]["stop_loss"] is None


@pytest.mark.parametrize("bad", [
    "none", "lost", "missing_stop", "crossed", "duplicate", "foreign", "side",
    "partial", "stale", "price_type", "bad_qty", "unknown", "different_size",
])
def test_demo_book_risk_demands_all_protection(adapter_cls, monkeypatch, bad):
    monkeypatch.setenv("BINANCE_ENV", "demo")
    adapter = adapter_cls("test", "fixture")
    positions = [dict(symbol=s, positionAmt=q, positionSide="BOTH", markPrice="100")
                 for s, q in [("AAA", "3"), ("BBB", "-2")]]
    orders = [dict(symbol=s, algoId=i, side=side, positionSide="BOTH",
                   algoStatus="NEW", workingType="MARK_PRICE", closePosition=True,
                   orderType="STOP_MARKET", triggerPrice=price)
              for i, s, side, price in [(1, "AAA", "SELL", "90"), (2, "BBB", "BUY", "115")]]
    if bad == "lost":
        positions = []
    if bad == "missing_stop":
        orders.pop()
    if bad == "crossed":
        orders[-1]["triggerPrice"] = "99"
    if bad == "duplicate":
        orders.append(dict(orders[-1]))
    if bad == "foreign":
        orders[-1]["symbol"] = "CCC"
    if bad == "side":
        orders[-1]["side"] = "SELL"
    if bad == "partial":
        orders[-1]["closePosition"] = False
    if bad == "stale":
        orders[-1]["algoStatus"] = "CANCELED"
    if bad == "price_type":
        orders[-1]["workingType"] = "CONTRACT_PRICE"
    if bad == "bad_qty":
        positions[-1]["positionAmt"] = "NaN"
    if bad == "different_size":
        positions[-1]["positionAmt"] = "-1"
    if bad == "unknown":
        orders = None

    def get(path, signed):
        assert signed
        return {"/fapi/v2/positionRisk": positions, "/fapi/v1/openAlgoOrders": orders}[path]

    monkeypatch.setattr(adapter, "_get", get)
    risk = adapter.demo_stop_risk({"AAA": 3, "BBB": -2}, .002)
    if bad == "none":
        assert risk == pytest.approx(61.06)
    else:
        assert risk == float("inf")


@pytest.fixture
def demo_exit_adapter(adapter_cls, monkeypatch):
    monkeypatch.setenv("BINANCE_ENV", "demo")
    a = adapter_cls("test", "fixture")
    monkeypatch.setattr(a, "_symbol_filters", lambda symbol: {"stepSize": .01, "tickSize": .01})
    monkeypatch.setattr(a, "_ensure_leverage", lambda symbol: pytest.fail("exit changed leverage"))
    return a


def _exit_ack(params):
    return dict(params, orderId=100, executedQty=params["quantity"], status="FILLED",
                avgPrice="105", positionSide="BOTH", reduceOnly=True)


@pytest.mark.parametrize("side", ["SELL", "BUY"])
def test_stale_exit_cannot_reverse_flat_demo_book(demo_exit_adapter, monkeypatch, side):
    calls = []

    def post(path, signed, params):
        assert signed and path == "/fapi/v1/order"
        calls.append(params.copy())
        assert params["reduceOnly"] == "true" and params["side"] == side
        assert params["type"] == "MARKET" and "positionSide" not in params
        return _exit_ack(params) if len(calls) == 1 else None

    monkeypatch.setattr(demo_exit_adapter, "_post", post)
    def exit_order():
        return demo_exit_adapter.place_order("BTCUSDT", side, "MARKET", 2, reduce_only=True)
    assert exit_order().executed_qty == 2
    with pytest.raises(RuntimeError):
        exit_order()
    assert len(calls) == 2  # no fallback to an unrestricted order


@pytest.mark.parametrize("bad", [
    {"status": "PARTIALLY_FILLED"}, {"executedQty": "1"}, {"executedQty": "NaN"},
    {"status": "NEW"}, {"symbol": "OTHER"}, {"side": "BUY"}, {"positionSide": "SHORT"},
    {"reduceOnly": False}, {"orderId": None}, {"type": "LIMIT"},
])
def test_unconfirmed_reduction_never_reports_filled(demo_exit_adapter, monkeypatch, bad):
    monkeypatch.setattr(demo_exit_adapter, "_post",
                        lambda path, signed, params: dict(_exit_ack(params), **bad))
    with pytest.raises(RuntimeError):
        demo_exit_adapter.place_order("BTCUSDT", "SELL", "MARKET", 2, reduce_only=True)


@pytest.mark.parametrize("options", [{"stop_loss": 90}, {"take_profit": 110}, {"price": 100},
                                     {"stop_price": 90}, {"reduce_only": "false"}])
def test_invalid_reduce_contract_never_submits(demo_exit_adapter, monkeypatch, options):
    monkeypatch.setattr(demo_exit_adapter, "_post", lambda *a, **kw: pytest.fail("submitted"))
    with pytest.raises(ValueError):
        demo_exit_adapter.place_order("BTCUSDT", "SELL", "MARKET", 2,
                                      **dict({"reduce_only": True}, **options))


def test_hedge_mode_cannot_turn_exit_into_entry(demo_exit_adapter, monkeypatch):
    demo_exit_adapter._hedge_mode = True
    monkeypatch.setattr(demo_exit_adapter, "_post", lambda *a, **kw: pytest.fail("submitted"))
    with pytest.raises(ValueError):
        demo_exit_adapter.place_order("BTCUSDT", "SELL", "MARKET", 2, reduce_only=True)


@pytest.mark.parametrize("qty", [1.001, 1.009, 0, float("inf"), float("nan")])
def test_full_exit_never_silently_rounds(demo_exit_adapter, monkeypatch, qty):
    monkeypatch.setattr(demo_exit_adapter, "_post", lambda *a, **kw: pytest.fail("submitted"))
    with pytest.raises(ValueError):
        demo_exit_adapter.place_order("BTCUSDT", "BUY", "MARKET", qty, reduce_only=True)


def test_partial_trim_floors_and_uses_executed_quote(demo_exit_adapter, monkeypatch):
    def post(path, signed, params):
        assert params["quantity"] == "1.01" and params["reduceOnly"] == "true"
        return dict(_exit_ack(params), avgPrice="0", cumQuote="101")
    monkeypatch.setattr(demo_exit_adapter, "_post", post)
    result = demo_exit_adapter.place_order("BTCUSDT", "SELL", "MARKET", 1.019,
                                          reduce_only=True, allow_trim=True)
    assert result.avg_price == 100 and result.executed_qty == 1.01


@pytest.mark.parametrize("price", ["0", "NaN", "-1", "inf"])
def test_exit_does_not_substitute_a_quote_for_missing_fill(demo_exit_adapter, monkeypatch, price):
    monkeypatch.setattr(demo_exit_adapter, "_post",
                        lambda path, signed, params: dict(_exit_ack(params), avgPrice=price))
    with pytest.raises(RuntimeError):
        demo_exit_adapter.place_order("BTCUSDT", "SELL", "MARKET", 1, reduce_only=True)


@pytest.mark.parametrize("equity,qty,trigger,expected", [
    (10000, .5, 90, True), (10000, 1, 90, False), (10000, .5, 102, False),
    (10000, .5, None, False), (0, .5, 90, False), (float("nan"), .5, 90, False),
    (10000, .995, 90.1, False),
])
def test_secondary_budget_uses_rounded_size_and_requires_stop(
        demo_exit_adapter, monkeypatch, equity, qty, trigger, expected):
    monkeypatch.setattr(demo_exit_adapter, "_get", lambda path, signed: [])
    assert demo_exit_adapter.demo_addition_fits(
        {}, .002, equity, "NEW", "BUY", qty, 100, trigger) is expected


def test_secondary_increase_uses_actual_stop_and_portfolio(demo_exit_adapter, monkeypatch):
    positions = [dict(symbol="ABC", positionAmt="-1", positionSide="BOTH", markPrice="100")]
    stops = [dict(symbol="ABC", algoId=1, algoStatus="NEW", workingType="MARK_PRICE",
                  positionSide="BOTH", closePosition=True, side="BUY", orderType="STOP_MARKET",
                  triggerPrice="110")]
    monkeypatch.setattr(demo_exit_adapter, "_get",
                        lambda path, signed: positions if path.endswith("positionRisk") else stops)

    def fits(side="SELL", qty=.5):
        return demo_exit_adapter.demo_addition_fits(
            {"ABC": -1}, .002, 10000, "ABC", side, qty, 100, None)

    assert fits()
    assert not fits("BUY") and not fits(qty=1)
    stops[0]["triggerPrice"] = "250"
    assert not fits()
    stops[0]["triggerPrice"] = "299"
    assert not fits(qty=.01)  # 199.598 committed plus 1.99598 exceeds 200
    stops.clear()
    assert not fits()
