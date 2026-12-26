# sleeve_v45.py — Stratex v4.5 live sleeve (ENABLED, demo only).
#
# ENABLED. This is the live sleeve: the daemon call-site
# (autonomy/run_daemon.py _manage_sleeve_v45_positions, via
# autonomy/sleeve_v45_wiring.py) derives target weights from it and
# places demo orders. Demo venues only (Binance Futures USD-M demo
# perps, attested by the daemon); live trading prohibited.
#
# What v4.5 is (lane GJ, ADOPTED 2026-12-13 — the best valid sleeve):
#   v4.3 with base-sleeve vol_target 0.175 (was 0.25) + sleeve weights
#   70/30 breakout/trend (was 50/50). XS legs/weights/rebalance
#   unchanged. Walk-forward (9 folds): Sharpe 3.179, +13.66%,
#   DD -0.41%, 9/9 folds, IS 3.11 / OOS 3.28 (vs v4.3 +14.59% /
#   -0.47% / 2.961, IS 2.84 / OOS 3.15). Return falls -0.93pp on the
#   smaller sizing (annvol 0.77% vs 0.87%) — accepted per the v4.3
#   adoption precedent (return fell at adoption for Sharpe/OOS
#   gains); vol-matched MC governs (96.8/97.8, med +1.05/+1.09).
#   Neighbours vt 0.15-0.225 and weights 55-80 are plateaus.
#   (Recomputed from the research module in the recon test; see
#   tests/test_sleeve_v45.py. No profit figure is claimed for live
#   trading — STR-126 reconciliation 2026-12-12 20:33 UTC was
#   DISCREPANCY and no profit figure is reportable.)
#
# Implementation: this module is THIN. The verbatim research core
# lives in strategies/sleeve_v43.py (same file, updated to the
# current research module, sha256 11491d0e2d8ceb9bae7c57304bfc91dfd3
# b512f27791d8b294e4e039c2d3f705 — it carries SPEC_V45 and the
# sleeve_returns v4.5 branch). The v4.3 adapter layer is
# parameterised (vol_target/weights, defaults = v4.3); this module
# calls it with the v4.5 parameters and nothing else differs:
# the breakout/trend split and the vol-target factor are the only
# v4.3 -> v4.5 changes, and the XS blend coefficients after the
# base are identical. No code is duplicated, no research line is
# re-typed: a typo in a re-typed constant would silently change
# the strategy (the v4.3 port's recon test exists for exactly
# that failure mode).
#
# Gates (2026-12-13, see docs/sleeve_v45_gates.md): 1 feed qv/tq
# PASS (server; repo adapter patched in this PR), 2 short mapping
# PASS (WLDUSDT demo short, ledger-reconciled), 3 STR-126 forward
# fix PROVEN (historical residual open), 4 heat policy DEFINED +
# re-measured for v4.5 (risk_distances, check_heat_v45), 5 FWD-012
# stop-cap MEASURED (MAX_STOP_PCT 0.15, re-measured for v4.5),
# 6 owner sign-off SUPERSEDED by the owner order 2026-12-13 09:42
# IST: implement every validated strategy, stop leaving them as
# code only. Since TASK-STR-USDT-001 (2026-12-15) decl_0044 keeps
# its existing positions in the sleeve's 5 symbols but opens nothing
# new in them — the symbols are reserved for the sleeve book.
#
# Risk (FWD-006 package, same as v4.3): 0.1% per-trade risk on
# venue TRADING equity (USDT-only for Binance demo — TASK-STR-USDT-001), 2% aggregate heat cap, 3% daily breaker, 5% MTM
# drawdown kill, max entry delay 1 bar, leverage pinned 3x.
# Close-exit semantics only: exits trigger when a CLOSE crosses
# the trailing stop; intrabar wicks do NOT exit. Registry
# allocation: sleeve_capital_pct 0.25 (25% of demo venue equity;
# justification in the registry entry + gates doc). Demo treated
# as real money (owner order).
#
# Order-path guard: ENABLED=True answers desired_weights(), but
# the daemon may place orders ONLY through sleeve_v45_wiring,
# which additionally requires ORDER_PATH_ENABLED=True, and only
# on attested demo venues, under the registry allowlist, with the
# daemon's pause/panic and daily-loss gates. Flipping ENABLED
# alone never arms an order path.

from __future__ import annotations

try:  # repo layout: Stratex/ on sys.path, strategies is a package
    from strategies import sleeve_v43 as V43
except ImportError:  # port/test layout: sleeve_v43.py on sys.path
    import sleeve_v43 as V43

# --- Identity / gating ---------------------------------------------------
STRATEGY_KEY = "sleeve_v45"
SPEC_NAME = "v4.5 (SPEC_V45)"
TIMEFRAME = "4h"
SYMBOLS_V45 = V43.SYMBOLS_V43
BASE_SYMBOLS = V43.BASE_SYMBOLS
ALTS = V43.ALTS
WARMUP_BARS = V43.WARMUP_BARS
MIN_BARS = V43.MIN_BARS
COST = V43.COST

# v4.5 parameters (SPEC_V45, lane GJ): the ONLY differences from v4.3.
VOL_TARGET = 0.175
WEIGHTS = (0.7, 0.3)
SPEC_V45 = V43.SPEC_V45

# ENABLED: the live sleeve. ORDER_PATH_ENABLED: the daemon call-site
# may place orders through sleeve_v45_wiring (which checks this flag
# again, fail-closed). Both must be True for any order; either False
# refuses. See the module header — flipping one flag never arms the
# path on its own.
ENABLED = True
ORDER_PATH_ENABLED = True

# FWD-006 decided sizing package (identical to v4.3).
RISK = dict(V43.RISK)

# FWD-012 stop-cap override for this sleeve, re-MEASURED for v4.5
# (tests/test_sleeve_v45.py T10): the breakout leg is unchanged
# from v4.3 (same SPEC_V29 trades), so the judged entry-stop max
# (9.44%) and trailing max (14.15%) over the same 227 entries are
# unchanged; 0.15 covers both. Registry entry must declare this
# exact value.
MAX_STOP_PCT = 0.15

# --- Re-exported research core + risk hooks (spec-independent) -----------
# The research functions and the pure risk hooks do not depend on
# vol_target/weights; re-export them so callers use one module.
SleeveDisabledError = V43.SleeveDisabledError
MissingFeedColumnsError = V43.MissingFeedColumnsError
InsufficientHistoryError = V43.InsufficientHistoryError
SPEC_V43 = V43.SPEC_V43
SPEC_V29 = V43.SPEC_V29
SPEC_V23 = V43.SPEC_V23
SPEC_V30 = V43.SPEC_V30
SPEC_V31 = V43.SPEC_V31
SPEC_V32 = V43.SPEC_V32
SPEC_V33 = V43.SPEC_V33
SPEC_V35 = V43.SPEC_V35
SPEC_V36 = V43.SPEC_V36
SPEC_V37 = V43.SPEC_V37
SPEC_V38 = V43.SPEC_V38
SPEC_V39 = V43.SPEC_V39
SPEC_V40 = V43.SPEC_V40
SPEC_V41 = V43.SPEC_V41
SPEC_V42 = V43.SPEC_V42

normalize_frames = V43.normalize_frames
breakout_state_at_close = V43.breakout_state_at_close
risk_package = V43.risk_package
size_for_risk = V43.size_for_risk
check_heat = V43.check_heat
apply_heat_cap = V43.apply_heat_cap
daily_breaker_tripped = V43.daily_breaker_tripped
dd_kill_tripped = V43.dd_kill_tripped
check_entry_delay = V43.check_entry_delay


# --- v4.5 return / position paths ----------------------------------------
def sleeve_returns_v45(frames):
    """v4.5 sleeve return series via the VERBATIM research path.

    Returns (returns, trades, tot, tu) exactly as
    research sleeve_returns(frames, spec='v4.5'). The recon test
    asserts maxdiff 0.0 against the research module on the same data.
    """
    norm = normalize_frames(frames, require_flow=True)
    return V43.sleeve_returns(norm, spec="v4.5")


def positions_v45(frames):
    """Per-symbol v4.5 positions (fraction of SLEEVE equity) per bar.

    The v4.3 blend tree with the v4.5 base (vol_target 0.175,
    weights 70/30 breakout/trend); every XS leg identical to v4.3.
    Row t is the position effective DURING bar t.
    """
    return V43.positions_v43(frames, vol_target=VOL_TARGET,
                             weights=WEIGHTS)


def leg_positions_v45(frames):
    """Per-leg v4.5 positions (fraction of SLEEVE equity) per bar.

    Decomposes positions_v45() into its legs; sum(legs) ==
    positions_v45() (the test proves maxdiff < 1e-12). Used by
    risk_distances() for the heat blend.
    """
    return V43.leg_positions_v43(frames, vol_target=VOL_TARGET,
                                 weights=WEIGHTS)


def desired_weights(frames):
    """Target weights for the NEXT bar (fractions of sleeve equity).

    Computed from all CLOSED 4h bars through the last bar in `frames`
    (the caller must drop the still-forming bar first). FAILS CLOSED
    while ENABLED is False. This function never trades: it returns
    numbers; the daemon (not this module) owns execution, risk
    checks and the order path — via sleeve_v45_wiring, which
    additionally requires ORDER_PATH_ENABLED.
    """
    return V43.desired_weights(frames, vol_target=VOL_TARGET,
                               weights=WEIGHTS, enabled=ENABLED)


def risk_distances(frames):
    """Per-symbol risk distance (fraction of price) at the last CLOSED bar.

    Gate-4 heat policy, re-measured for v4.5: breakout leg live
    trailing-stop distance while a trade is open, else 2 x ATR(14) /
    close; every other leg 2 x ATR(14)/close; a symbol's distance
    is the |weight|-blend of its legs' distances.
    """
    return V43.risk_distances(frames, vol_target=VOL_TARGET,
                              weights=WEIGHTS)


def check_heat_v45(frames, weights=None):
    """Heat check for the v4.5 sleeve under the gate-4 policy.

    weights defaults to the desired next-bar weights. Returns the
    check_heat() dict (heat, ok, scale, cap). Measured on the full
    history: heat never exceeded the 2% cap (see T9).
    """
    return V43.check_heat_v43(frames, weights=weights,
                              vol_target=VOL_TARGET,
                              base_weights=WEIGHTS)


__all__ = [
    "STRATEGY_KEY", "SPEC_NAME", "TIMEFRAME", "SYMBOLS_V45",
    "WARMUP_BARS", "MIN_BARS", "ENABLED", "ORDER_PATH_ENABLED", "RISK",
    "VOL_TARGET", "WEIGHTS", "SPEC_V45",
    "SleeveDisabledError", "MissingFeedColumnsError",
    "InsufficientHistoryError",
    "normalize_frames", "sleeve_returns_v45", "breakout_state_at_close",
    "positions_v45", "leg_positions_v45", "desired_weights",
    "risk_package", "size_for_risk", "check_heat", "apply_heat_cap",
    "daily_breaker_tripped", "dd_kill_tripped", "check_entry_delay",
    "MAX_STOP_PCT", "risk_distances", "check_heat_v45",
    # verbatim research core (re-exported for the recon test):
    "SPEC_V43", "SPEC_V29",
]
