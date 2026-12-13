"""Daemon wiring adapter for the Stratex v4.5 sleeve — ENABLED, demo only.

This module is the ONLY daemon-side code the v4.5 PR adds besides
the call-site in run_daemon.py. It converts the sleeve's desired
weights into daemon-consumable targets (per-symbol notionals +
entry-stop levels) under the full FWD-006 risk package. It contains
no venue/daemon/execution import and no function here can place,
amend or cancel an order: it returns numbers; the daemon owns
execution, and only on attested demo venues, under the registry
allowlist, with the daemon's pause/panic and daily-loss gates.

Fail-closed rules (all raise or refuse, never silently proceed):
  * sleeve DISABLED or ORDER_PATH_ENABLED False -> SleeveDisabledError
    (no targets at all).
  * sleeve_equity missing/<=0 -> ValueError (the registry entry sets
    sleeve_capital_pct 0.25; the daemon supplies sleeve_equity =
    0.25 x venue equity — no allocation is invented here).
  * heat over the 2% cap -> weights are uniformly shrunk by
    apply_heat_cap() (measured heat max for v4.5 is far below the
    cap — this is a guard, not a sizing input).
  * daily breaker (3%) or MTM DD kill (5%) tripped -> targets are
    returned with entries_blocked=True; the caller must not open new
    positions (exits still run — this module does not close anything).
    NOTE: the daemon call-site passes equity_series=None (it holds
    no venue-equity series), so the sleeve's own breaker/kill read
    False there; the operative brakes at the call-site are the
    daemon's daily-loss gate and the forward guard, which run before
    any entry. The wiring checks still bind whenever a series IS
    supplied (proven in the wiring tests).
  * entry delay > 1 bar -> entry_delay_ok False; the caller must
    REJECT the entry, not place it late.
  * stop levels: per nonzero weight, stop = close x (1 - side x
    distance) from the last CLOSED bar, distance from risk_distances()
    (breakout leg live trailing stop, stop-less legs 2 x ATR(14)).
    The daemon's FWD-012 cap check judges the entry stop against the
    registry max_stop_pct (0.15); this module asserts the computed
    distance fits inside it and refuses otherwise.
  * close-exit semantics: the stop levels above are the research
    trailing-stop levels used for the heat math and as diagnostics.
    The daemon does NOT attach them as venue stop-loss orders: the
    judged exit triggers ONLY when a CLOSE crosses the stop, and a
    venue SL would exit intrabar on a wick and then re-enter on the
    next scan (the weights still show the trade open) — churn, not
    the judged model. Exits are daemon-enforced through the desired
    weights (a close-cross drops the breakout component from the
    next bar's targets), exactly like the FWD-002 bracket_time
    exits. See docs/sleeve_v45_gates.md.

Gates (2026-12-13): 1 feed qv/tq PASS, 2 short mapping PASS,
3 STR-126 forward fix PROVEN (historical residual open), 4 heat policy
DEFINED + re-measured for v4.5 (risk_distances), 5 FWD-012 stop-cap
MEASURED (MAX_STOP_PCT 0.15), 6 owner sign-off SUPERSEDED by the
owner order 2026-12-13 09:42 IST (implement every validated
strategy). Demo venues only; live trading prohibited.
"""

from __future__ import annotations

try:  # repo layout: Stratex/ on sys.path, strategies is a package
    from strategies import sleeve_v45 as S
except ImportError:  # port/test layout: sleeve_v45.py on sys.path
    import sleeve_v45 as S

__all__ = ["sleeve_v45_targets", "wiring_status"]


def wiring_status():
    """Diagnostic snapshot of the wiring state (no orders, no I/O)."""
    return {
        "strategy": S.STRATEGY_KEY,
        "spec": S.SPEC_NAME,
        "timeframe": S.TIMEFRAME,
        "enabled": bool(S.ENABLED),
        "order_path_enabled": bool(S.ORDER_PATH_ENABLED),
        "max_stop_pct": float(S.MAX_STOP_PCT),
        "max_heat_pct": float(S.RISK["max_heat_pct"]),
        "risk_per_trade_pct": float(S.RISK["risk_per_trade_pct"]),
        "daily_breaker_pct": float(S.RISK["daily_breaker_pct"]),
        "dd_kill_pct": float(S.RISK["dd_kill_pct"]),
        "max_entry_delay_bars": int(S.RISK["max_entry_delay_bars"]),
        "leverage_max": float(S.RISK["leverage_max"]),
    }


def sleeve_v45_targets(frames, sleeve_equity, equity_series=None,
                       signal_bar_index=None, current_bar_index=None):
    """Daemon-consumable targets for the v4.5 sleeve (numbers only).

    frames: {symbol: candles} (daemon dicts / DataFrames / kline arrays,
    all 5 symbols, >=500 closed 4h bars, qv/tq required).
    sleeve_equity: the sleeve's equity in venue currency (the daemon
    supplies this from the registry's sleeve_capital_pct x venue
    equity — REQUIRED, no default, no invented allocation).
    equity_series: optional venue-equity Series for the daily breaker
    / DD kill checks (omitted -> both reported False, undecidable).
    signal_bar_index / current_bar_index: optional 4h-bar positions
    for the entry-delay check (omitted -> delay reported True,
    undecidable — the daemon must supply them at the call-site).

    Returns dict(weights, notionals, stop_distances, stop_levels, heat,
    entries_blocked, entry_delay_ok). Raises SleeveDisabledError while
    DISABLED or ORDER_PATH_ENABLED is False; ValueError on bad equity
    or a stop distance outside the FWD-012 cap. Never trades.
    """
    if not S.ENABLED:
        raise S.SleeveDisabledError(
            "sleeve_v45 is DISABLED: no daemon targets may be derived "
            "until the coordinator wires the registry + daemon + risk "
            "gates and the owner signs off.")
    if not S.ORDER_PATH_ENABLED:
        raise S.SleeveDisabledError(
            "sleeve_v45 order path is DISABLED (ORDER_PATH_ENABLED=False): "
            "desired weights may be computed, but no daemon targets may "
            "be derived for order placement.")
    if sleeve_equity is None or float(sleeve_equity) <= 0:
        raise ValueError(
            "sleeve_equity must be positive (registry sleeve_capital_pct "
            "is 0.25: the daemon must supply 0.25 x venue equity — an "
            "explicit coordinator-set allocation, never an invented one)")
    weights = S.desired_weights(frames)
    heat = S.check_heat_v45(frames, weights)
    if heat["scale"] < 1.0:
        weights = S.apply_heat_cap(weights, S.risk_distances(frames))
        heat = S.check_heat_v45(frames, weights)
    distances = S.risk_distances(frames)
    for s, d in distances.items():
        if weights.get(s, 0.0) != 0.0 and d > S.MAX_STOP_PCT:
            raise ValueError(
                f"sleeve_v45 stop distance for {s} ({d:.4f}) exceeds the "
                f"FWD-012 cap {S.MAX_STOP_PCT} — refuse, do not trade")
    norm = S.normalize_frames(frames, require_flow=True)
    last_close = {s: float(norm[s].c.iloc[-1]) for s in S.SYMBOLS_V45}
    stop_levels = {}
    for s, w in weights.items():
        if w == 0.0:
            continue
        side = 1 if w > 0 else -1
        stop_levels[s] = last_close[s] * (1.0 - side * distances[s])
    breaker = bool(S.daily_breaker_tripped(equity_series)) \
        if equity_series is not None else False
    kill = bool(S.dd_kill_tripped(equity_series)) \
        if equity_series is not None else False
    if signal_bar_index is not None and current_bar_index is not None:
        delay_ok = bool(S.check_entry_delay(signal_bar_index,
                                            current_bar_index))
    else:
        delay_ok = True
    return {
        "weights": {s: float(w) for s, w in weights.items()},
        "notionals": {s: float(w) * float(sleeve_equity)
                      for s, w in weights.items()},
        "stop_distances": {s: float(d) for s, d in distances.items()},
        "stop_levels": stop_levels,
        "heat": heat,
        "entries_blocked": bool(breaker or kill),
        "daily_breaker_tripped": breaker,
        "dd_kill_tripped": kill,
        "entry_delay_ok": delay_ok,
        "sleeve_equity": float(sleeve_equity),
    }
