# Stratex sleeve v4.3 — enablement gates (2026-12-13)

Sleeve v4.3 (SPEC_V43): 0.85·v4.2 + 0.00313275168254836·tqem exBTC XS leg,
4h, BTC/ETH/SOL/BNB/XRP, rebalance 18 bars, posdelay1. Walk-forward
(lane EV, 9 folds): Sharpe 2.961, +14.59%, DD −0.47%, 9/9 folds,
IS 2.84 / OOS 3.15 — research evidence only, NOT a live-trading claim.

**The sleeve is DISABLED.** `strategies/sleeve_v43.py` has `ENABLED=False`
and no order path; `autonomy/sleeve_v43_wiring.py` refuses while disabled;
the registry entry is FORWARD_TEST and is NOT on the daemon allowlist.
Nothing in this PR can trade. The daemon call-site is a separate
follow-up PR after a paired verdict + CI + owner sign-off.

## Gates

1. **Venue feed kline fields 7 + 10 — PASS** (2026-12-13, server).
   The daemon Binance adapter now surfaces `quote_volume` and
   `taker_buy_quote_volume`; live-verified against demo-fapi klines
   (exact match, e.g. bar 1797076800) and end-to-end through
   `normalize_frames(require_flow=True)` → `positions_v43()`.
2. **Venue/short mapping — PASS** (2026-12-13, demo).
   WLDUSDT short open (order 565046888) + close (565046897), venue flat
   after; ledger reconciled exactly (venue net −0.013066). SELL opens a
   SHORT and BUY closes it on Binance USD-M demo perps.
3. **STR-126 order_id traceability — FORWARD FIX PROVEN; historical
   residual NOT closable.** Root causes fixed in `multi_venue_engine`
   (entry_order_id resolution + open-leg commission) and `run_daemon`
   (SL_TP path uses the closing trade's orderId); proven live with an
   exact 4-figure match (order_id/entry_order_id/fees/net). Backfill
   matched 14/139 empty-order_id rows; the rest are unrecoverable
   (demo userTrades retention holds ~70 trades). Post-reset residual
   +0.004028, fully explained by the fixed open-leg commission defect.
   The ledger file was NOT rewritten — the mapping is the artifact.
4. **Heat policy for XS/trend legs — DEFINED + MEASURED** (2026-12-13).
   Stop-less legs (trend + all ten XS legs): risk distance =
   2 x ATR(14)/price at the current bar; breakout leg: live
   trailing-stop distance while a trade is open, else 2 x ATR/close;
   a symbol's distance is the |weight|-blend of its legs
   (`sleeve_v43.risk_distances`, `check_heat_v43`). Calibration:
   per-XS-leg MAE over 18-bar holdings p50 2.3–2.7%, p95 13–15%,
   p99 25–31%. Heat over the 11,540-bar eval window: median 0.086%,
   max 0.47% — never above the 2% cap, scale always 1.0.
5. **FWD-012 stop-cap — MEASURED, override 0.15** (2026-12-13).
   Judged entry stops (2 x ATR(14), 227 breakout entries, eval window):
   median 3.25%, p95 5.92%, p99 8.65%, max 9.44%; 59.0% above the 0.03
   global cap — without an override most judged entries would be
   silently rejected (the sleeve_shock failure mode). Trailing
   (3 x ATR) max 14.15%. `MAX_STOP_PCT = 0.15` covers both maxima.
   Pinned in the adapter, the registry entry, and test T10.
6. **Owner sign-off — OPEN.** Do not enable without it.

## This PR

- `Stratex/strategies/sleeve_v43.py` — v4.3 adapter (verbatim research
  core sha256 `a4437f66…`, DISABLED, no order path).
- `Stratex/tests/test_sleeve_v43.py` — T1–T10, 12/12 pass locally
  (recon maxdiff 0.0, published stats reproduced, T9 heat policy,
  T10 FWD-012). T8 frozen synthetic refs also run on the server.
- `Stratex/autonomy/sleeve_v43_wiring.py` — daemon wiring adapter
  (targets only: weights, notionals, stop levels, heat, breaker/DD
  kill, entry delay). No venue/daemon imports, no orders.
- `Stratex/tests/test_sleeve_v43_wiring.py` — W1–W6, 6/6 pass.
- `Stratex/config_strategy.py` — `sleeve_v43` registry entry
  (FORWARD_TEST, max_stop_pct 0.15, sleeve_capital_pct None — no
  allocation decided; the wiring module refuses without one).

## Verify (paired verdict)

- `python3 Stratex/tests/test_sleeve_v43.py` → 12/12.
- `python3 Stratex/tests/test_sleeve_v43_wiring.py` → 6/6.
- `python3 -c` registry import: `sleeve_v43` FORWARD_TEST,
  `runtime_priors_nulled` False, `ENABLED` False.
- Confirm: `sleeve_v43` is NOT in `STRATEX_STRATEGY_ALLOWLIST`,
  `run_daemon.py` is untouched by this PR, and no live process was
  restarted for it.
