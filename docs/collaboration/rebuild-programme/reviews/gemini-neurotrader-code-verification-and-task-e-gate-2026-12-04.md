# Gemini 2 — neurotrader code verification + TASK E gate, 2026-12-04 (conversation 6eed60c5376d9ad4)
Scope note (Gemini's own): verified from Google-indexed GitHub source lines, not a raw fetch; truncated arguments marked UNVERIFIED.

## Code verification
- hawkes.py: ta.atr(log high, log low, log close, 336) via pandas_ta — mamode defaults to 'rma' (Wilder), explicit keyword UNVERIFIED but standard usage inherits RMA. Recursion + κ scaling confirmed (alpha = e^(−κ), out carried, final output × κ). Quantiles: rolling(168).quantile(0.05/0.95), pandas default linear interpolation (= Type-7). Warm-up: 504 bars minimum before thresholds exist; the source's own entry additionally needs a first <q05 dip (last_below > 0) before any entry. Live bots should pre-load 600–720 bars.
- flags_pennants.py (489 lines, commit c5a1474): two detectors (PIPs + trendline), order is a REQUIRED argument ≥3 (the video's 7/48 are examples, not defaults); flag-height constraints 0.5 (PIPs) / 0.75 (trendline) confirmed. NO stop/TP/sizing/portfolio logic anywhere in the repo — DEFER ruling stands.
- Both repos are signal/research scripts on idealized returns; every risk/execution element is a house choice.

## TASK E gate — REVISE on all four sections (no BLOCKED_SOURCE)
Internal consistency: (1) ATR(20) stop must state LINEAR prices + its anchor (signal close vs fill); (2) entry when hawkes < q05 on the crossover bar is unspecified; (3) opposite crossover while positioned must be pinned; (4) 504 bars is only the first non-NaN bar — Wilder RMA initialization error means restarts need a 1500-bar backfill (one klines call) or persisted state; (5) Hawkes exit at next open while a STOP_MARKET rests needs reduceOnly + explicit stop-cancel/reconciliation.
Labelling: Type-7 interpolation is SOURCE-PINNED (pandas default), not house; q95 is dead code in TASK E (its only use was the excluded toy entry) — remove; applying Hawkes to ETHUSDT is a HOUSE choice (source tested BTC only); the composite pairing itself is a HOUSE choice (neither video backtested it).
Validation: 2021–2022 is contaminated (the source author's own in-sample — videos published Jan–Apr 2023 on 2018–2022 data); 2024 + 2025–2026 are genuinely post-publication. House parameters must ALSO freeze after 2021–2023 (no tuning on Val/OOS). Costs (taker fees, slippage, funding) + an ABLATION (Donchian-72 + stop, with vs without Hawkes) are required. The 100-trade demo gate is a calendar trap (~40–60 trades/yr/symbol; 6–12 months; BTC/ETH correlation cuts it to ~55–60 independent bets) — replace with a 10–15 trade execution/reconciliation smoke gate and let the OOS backtest carry the performance verdict.
Sizing: 12–16h real; split E1 (offline backtest/ablation gate, 7h) → E2 (demo wiring, 7h).

## COORDINATOR DECISIONS on the gate's open picks (2026-12-04)
- Stop anchor: ATR(20) on linear prices, anchored to the ACTUAL average entry fill (as EC-10 already states).
- Low-vol crossover (hawkes < q05 at entry bar): SUPPRESS the entry.
- Opposite crossover while positioned: IGNORE (EC-09 stands).
- Hawkes exit: reduceOnly market order at next open; cancel the resting STOP_MARKET only after the exit fill is confirmed (EC-06 sequence stands, made explicit).
- Restart: 1500-bar backfill.
- Demo gate for E: 10–15 trade execution/reconciliation smoke (the VAL 100-trade rule still governs any forward-test PERFORMANCE claim; E's performance verdict rests on the OOS backtest + ablation).
Revision goes back to ChatGPT 2 (apply + split E1/E2).
