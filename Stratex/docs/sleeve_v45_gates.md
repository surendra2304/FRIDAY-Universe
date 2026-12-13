# Sleeve v4.5 — gates record (Stratex)

v4.5 = v4.3 with `vol_target` 0.175 (was 0.25) and sleeve weights 70/30
breakout/trend (was 50/50). XS legs, weights, rebalance and the
breakout leg are unchanged. Research implementation
(`~/workspace/stratex/vela/stratex_sleeve.py`, sha256
`11491d0e2d8ceb9bae7c57304bfc91dfd3b512f27791d8b294e4e039c2d3f705`,
644 lines) is ported verbatim into `Stratex/strategies/sleeve_v43.py`
(the shared research core) and exposed thinly through
`Stratex/strategies/sleeve_v45.py`. Lane GJ adopted 2026-12-13.

Published walk-forward stats (research module, full history, eval
window 2021-09-05+; reproduced by `test_sleeve_v45.py` T7 to the
printed precision): Sharpe **3.179**, return **+13.66%**, max DD
**-0.41%**, 9/9 folds, IS 3.11 / OOS 3.28, annualised vol 0.77%
(v4.3: 0.87%).

## Gate 1 — Binance feed: PASS

`get_historical_data` returns `quote_volume` and
`taker_buy_quote_volume` from the kline (fields 7 and 10).
`normalize_frames` requires all seven columns and raises
`MissingFeedColumnsError` otherwise; the daemon call-site fails
closed when the feed lacks flow columns (daemon test D5).

## Gate 2 — short mapping: PASS

Adapter's `_symbol_filters` reads live `exchangeInfo` for `minQty` /
`minNotional`; `desired_weights` on the common index is recon'd
maxdiff 0.0 against the research module (T1), and the synthetic
frozen references (T8) pin the port. The daemon drops the forming
bar and only trades closed 4h bars.

## Gate 3 — STR-126: FORWARD FIX PROVEN, historical residual open

The reconciliation task (2026-12-12 20:33 UTC) was a DISCREPANCY:
the forward fix is proven, the historical residual is not closable
(14/139 backfilled). No profit figure is reportable for live
trading until STR-126 lands. The v4.5 sleeve is demo-only and runs
alongside decl_0044; it does not claim any live P&L.

## Gate 4 — heat: DEFINED + re-measured for v4.5

Stop-less legs use 2 x ATR(14)/close as the risk distance; the
breakout leg uses its live trailing-stop distance while a trade is
open, else 2 x ATR. A symbol's distance is the |weight|-blend of
its legs' distances (`risk_distances`); heat = sum |weight| x
distance, capped at 2% with proportional shrink (`check_heat_v45`).
Per-bar heat over the 11,540-bar eval window under the true policy
(T9): median **0.077%**, p95 **0.18%**, p99 0.24%, max **0.48%**
— always scale 1.0. At the 25% sleeve allocation that is at most
0.12% of venue equity against the 2% cap.

## Gate 5 — FWD-012 stop cap: MEASURED 0.15

Judged entry stops (2 x ATR at breakout entry bars) and trailing
distances (3 x ATR) recomputed from the research replay over the
eval window (T10): 227 entries, entry-stop max **9.44%**, trailing
max **14.15%** — both below the registry override `MAX_STOP_PCT`
0.15, which the daemon's `_max_stop_pct_for_strategy` returns for
`strategy_sleeve_v45`.

## Gate 6 — owner sign-off: SUPERSEDED

Owner order 2026-12-13 09:42 IST (angry, explicit): implement every
validated strategy into Stratex, stop leaving them as code only.
This supersedes the gate-6 hold. The sleeve is ENABLED in the
wiring (`ENABLED=True`, `ORDER_PATH_ENABLED=True`) and the daemon
call-site is live in this PR; merging is the remaining step, and
live deploy + probe is a separate step after merge.

## Allocation: 25% of demo venue equity (`sleeve_capital_pct` 0.25)

At ~$10,389 demo equity (2026-12-11) the sleeve runs on ~$2,597.
Median nonzero notionals at 25%: BTC $5.44 / ETH $13.17 / SOL $8.28
/ BNB $9.07 / XRP $7.45; at 10% they would be $2–5 and the sleeve
would almost never clear venue minimums — code-only in practice.
At 25%: max gross exposure 1.49% of venue equity, max heat 0.12%
(cap 2%), WF max DD 0.10% of venue equity, annualised-vol
contribution 0.19%. The BTC leg is structurally blocked by the
venue minimum (MIN_NOTIONAL ~$50, minQty 0.001 BTC; max historical
BTC weight 1.66% -> $43 max notional at 25%): the live sleeve is
the paper sleeve minus the BTC breakout component when blocked,
bounded by BTC's ~10% share of the gross book; the XS edge lives
on the alts. The daemon enforces a venue-true per-symbol open
floor (MIN_NOTIONAL and minQty x price, $10 fallback) and skips
orders below it.

## Call-site design (`run_daemon._manage_sleeve_v45_positions`)

Two passes per scan, after the overlay passes: exits
(`allow_entries=False`), then entries (`allow_entries=True`).
Guards: registry FORWARD_TEST + `execution_mode` "sleeve" +
forward protocol + lane assets; wiring ENABLED +
ORDER_PATH_ENABLED; allocation None -> warn + skip; allowlist
mirror (`strategy_sleeve_v45`); demo venues only; entries blocked
by the exits pass, `_overlay_entries_blocked()`, the forward-guard
denylist, wiring `entries_blocked`, or an entry delay > 1 bar;
contention skip on symbols held by other strategies; $5
rebalance tolerance; closes/reductions via `adapter.place_order`;
opens via `engine.place_order(..., stop_loss=None,
take_profit=None, strategy_name="strategy_sleeve_v45",
timeframe="4h")`.

No venue stop-loss on sleeve entries, by design: the trailing
stop is judged only when a CLOSE crosses it; a venue SL would
exit intrabar on a wick and re-enter next scan (weights still
show the trade open) — churn. Exits are daemon-enforced through
desired weights (precedent: FWD-002 bracket_time exits). The
adapter only places SL/TP when `stop_loss or take_profit` is
truthy, so `None` skips the bracket.

## What remains after merge

- Live deploy to Stratex-Server (separate step, owner-gated).
- Post-deploy probe: sleeve positions appear, heat stays under
  the cap, BTC leg blocked as documented, decl_0044 untouched.
- STR-126 reconciliation (no P&L claim until it lands).
