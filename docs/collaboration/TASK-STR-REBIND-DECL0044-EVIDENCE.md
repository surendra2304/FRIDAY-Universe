# Stratex forward-runner rebind — decl_0044 union (bollinger p20 + donchian n55)

- **Task:** Stratex rebind leg (WATCH510 §2 APPROVE candidate A decl_0044; BE 22:27 §2 ack filed 22:45 IST, hub 7353015720; WATCH511 §6 lag line is stale on the ack — the execution leg is filed here).
- **Branch:** `musetp8/stratex-rebind-decl0044` — base live main `9b9966fe` (#3173 merged 23:21:42 IST).
- **Scope:** code change + tests + evidence. Deploy + restart is a SEPARATE leg after merge (needs paired review + coordinator merge first; restart under standing clearance 7200564540). Demo only; FORWARD_TEST kill criteria apply.
- **Five states:** implemented YES / tested YES (local, see below) / merged NO / deployed NO / production-verified NO.

## 1. Judged record — decl_0044, verified first-hand on Stratex-Server (server 4, 23:41 IST)

`self_experiments_data/experiments.jsonl`, declaration `decl_0044_823c2f7c91`
(proposal hash `823c2f7c9176950422ec52af5d24a750d58e9c3efcf99412acb9e0784ad28baf`):

- Members: `bollinger_trend/p20_sd2.0@crypto30/1d` + `donchian_turtle/n55_b26@crypto30/1d`; panel crypto30, timeframe 1d.
- Hypothesis (verbatim): "Combining bollinger_trend/p20_sd2.0@crypto30/1d + donchian_turtle/n55_b26@crypto30/1d (@ crypto30 1d) as an equal-standing union of their judged OOS trade streams will clear the frozen bar better than the members' individual records suggest, because the member mechanisms differ (2-stream combination). Judged pooled, pre-declared, on RD-002 OOS folds W1-W5 (2024-07-01..2026-07-01)."
- Trial 4023: **930 trades** (632 bollinger + 298 donchian), wins 327, **win rate 0.351613**, **expectancy +2.6586%/trade**, **PF 1.3092**, gross profit 104.6919 / gross loss 79.9671.
- Folds 3/5 positive (W1 302/+2.70%, W2 158/+2.81%, W3 186/+8.44%, W4 142/−1.41%, W5 142/−1.10%); **holdout 317 trades, expectancy +2.7252%**; t 3.3577, p 0.000393.
- Admission verdict **FORWARD_TEST** (admission key `selfexp_combo_cb2d064d84e4`): expectancy>0 PASS, PF>=1.2 PASS, trades>=200 PASS, folds>=4/5 FAIL, Bonferroni FAIL, holdout expectancy>0 PASS — "second tier cleared (expectancy +2.6586%, PF 1.3092, 930 trades); full bar not met on: folds_gte_4_of_5, bonferroni — demo forward evidence decides it".
- Members' own records (config_strategy.py): bollinger p20_sd2.0 — 632 trades, win 0.3513, PF 1.1474, bracket BR24 (SL 2.0 / TP 4.0 x ATR(14)); donchian n55_b26 — 298 trades, win 0.3523, PF 1.6502, bracket BR26 (SL 2.0 / TP 6.0 x ATR(14)).

## 2. Design decisions (the two forks from the 22:34 checkpoint)

No coordinator ruling on the forks landed in WATCH511, BE 23:00, or WATCH512
(all read in full this run). This PR proceeds on the checkpoint's recommended
design, stated here for the paired verifier and the coordinator to rule on
before merge:

1. **Panel iteration — implemented (not rotation).** The runner now fetches
   and evaluates all 30 `cfg.symbols` each cycle (one pass per symbol), with
   per-symbol `last_processed_candle_ts` / `last_candle_ts` / prices. The
   checkpoint's rotation alternative is NOT used: under the old single global
   bar-gate it would sample ~1 symbol/day; panel iteration samples the
   judged pooled stream every day.
2. **Union signal semantics — LONG if either longs and neither shorts;
   SHORT if either shorts and neither longs; conflict -> no signal
   (fail-closed).** Each member keeps its OWN judged exit bracket
   (BR24 / BR26), carried as distances and re-anchored to the entry price
   by the combo module. There is no single combo bracket in the judged
   record, so none is invented.
3. **Disclosed deviation — both-agree bars.** The judged union counted the
   two members' trade streams independently, so a bar where BOTH fire the
   same direction produced TWO judged trades. The runner takes one signal
   per symbol per cycle, so the combo emits ONE signal for that bar using
   the donchian bracket (higher judged PF 1.6502 vs 1.1474). Stated in the
   module docstring, the config, and here; the coordinator may rule
   otherwise before merge.

## 3. Code changes

| File | Change |
|---|---|
| `Stratex/strategy_bollinger_donchian_union.py` (new, 200 lines) | Combo module. `get_signal(df)` evaluates both members on the last closed 1d bar and returns a `ComboSignal` object (`side` BUY/SELL/None, `sl`/`tp` as ABSOLUTE PRICES anchored at the bar close, `confidence` None, `strategy_type` RULE_BASED, `win_rate_prior` 0.351613). Object shape — not the members' dict shape — because the runner consumes `.side`/`.sl`/`.tp` and the profitability gate reads `.strategy_type`/`.win_rate_prior` via getattr (a dict would read UNKNOWN and be rejected). |
| `Stratex/paper_forward_runner.py` | Frozen constants: `FROZEN_SYMBOLS` = literal CRYPTO30 list (pinned equal to `config_strategy.CRYPTO30_SYMBOLS` by test), `FROZEN_TIMEFRAME` "1d", `FROZEN_STRATEGY` `strategy_bollinger_donchian_union`, `FROZEN_PARAMS` = decl_0044 record + per-member brackets + union rule. `experiment_name` `forward_exp_decl0044_union`; `typical_hold_bars`/`benchmark_hold_bars` 24 -> 1 (unit follows the timeframe: ~1-day hold). `_get_active_signal` imports `FROZEN_STRATEGY` (constant-driven, not a second hardcoded name) and the deleted-strategy RuntimeError is replaced. Main loop restructured to panel iteration (fetch pass -> exits pass -> per-symbol signal pass); `paper_exit_positions` gains a `symbol` filter; `_bar_timedelta` helper for gap detection. |
| `Stratex/config_strategy.py` | New `BOLLINGER_DONCHIAN_UNION_STRATEGY` config dict (decl_0044 record). Forward-runner only — NOT added to `PRODUCTION_STRATEGY_REGISTRY`; the daemon never evaluates the union; the members' daemon lanes are untouched. |
| `Stratex/tests/test_rebind_decl0044_union.py` (new, 23 tests) | Union truth table; bar-by-bar combo-vs-members equivalence on both fwd002 1d fixtures; bracket preservation (single-member + both-agree); runner-shape + `_get_active_signal`; frozen constants + config record; `_bar_timedelta`; exit symbol filter (with a control proving the unfiltered call closes the wrong position). |

### Catches found while writing the code (all verified, none assumed)

- **Fetch limit 250 -> 300.** The members need 260 warmup bars; the old
  `fetch_candles(..., limit=250)` would have starved them to permanent
  NO_SIGNAL. The limit is now 300 (260 + margin for `sanitize_ohlcv` drops).
- **Exit filter is load-bearing.** `paper_exit_positions` checked ALL open
  positions against ONE symbol's bar. Without the new `symbol` filter, a
  BTCUSDT bar would be compared against SOLUSDT's SL/TP levels. Pinned by
  test (unfiltered control closes the wrong position).
- **Negative TP on crashed symbols is handled by the gate, not the combo.**
  A 6x ATR take-profit distance can exceed the entry price (e.g. SOLUSDT
  $11.70, tp_dist $25.02 -> TP -$13.32). The combo returns the judged level
  as computed (clamping would invent a level the harness never judged);
  the profitability gate rejects non-positive levels with
  `INVALID_PRICE_NUMERICS` — verified in the dry run below — so such
  signals fail closed there and are never traded.
- **Pre-existing finding, NOT changed here: position cap 3 vs 5.** The
  experiment preregisters `max_simultaneous_positions=3`, but
  `PaperPortfolio.check_risk_limits` enforces
  `paper_engine/config.py: MAX_SIMULTANEOUS_POSITIONS = 5`. The live cap
  is 5. Changing the portfolio constant would alter the live risk posture
  — coordinator decision, flagged here, not in this PR.

## 4. Tests (local, venv with the repo's runtime deps)

- **New suite `tests/test_rebind_decl0044_union.py`: 23 passed** (truth
  table, fixture equivalence both symbols, bracket preservation,
  both-agree donchian bracket, runner shape, frozen constants, exit
  filter). One real bug caught by the tests during development: an
  over-strict positivity guard in the combo dropped legitimate donchian
  signals on crashed symbols (SOLUSDT bar 307); fixed to finite-checks
  only, re-verified (see §3, negative-TP note).
- **Member suites: 50 passed** (`test_fwd018_bollinger_variants.py` +
  `test_fwd019_donchian_turtle_lane.py` — one transient
  `ModuleNotFoundError: httpx` in this venv, resolved by installing the
  dep; not a code failure).
- **Runner-adjacent suites: 128 passed** (`test_persistence_robustness`,
  `test_paper_unvalidated_experiment`, `test_paper_completed_candles`,
  `test_malformed_market_data`).
- **`test_opportunity_decision_funnel.py`: collection error, pre-existing.**
  Fails on the pristine tree too (missing `flask_cors`, a dashboard
  import) — environmental, unrelated to this PR.
- `python3 -m py_compile` clean on both changed/new modules.

## 5. Dry run — one panel cycle on fixture data (throwaway portfolio)

Exact runner path (`add_features` -> `_get_active_signal` ->
`evaluate_forward_paper_candidate` -> `paper_execute`), both index
shapes (DatetimeIndex and the RangeIndex + timestamp column
`fetch_candles` produces — identical results):

| Case | Signal | Gate | Execute |
|---|---|---|---|
| BTCUSDT bar 276 (bollinger-only LONG) | BUY, bollinger bracket | POSITIVE_EDGE | FILLED |
| BTCUSDT bar 312 (donchian-only SHORT) | SELL, donchian bracket | POSITIVE_EDGE | FILLED |
| BTCUSDT bar 440 (both-agree LONG) | BUY, donchian bracket, members both | POSITIVE_EDGE | FILLED |
| SOLUSDT bar 307 (donchian-only SHORT, TP -$13.32) | SELL, donchian bracket | REJECTED `INVALID_PRICE_NUMERICS` | — (never traded) |
| SOLUSDT bar 306 (both-agree SHORT) | SELL, donchian bracket | POSITIVE_EDGE | REJECTED `RISK_LIMIT` (cap hit by earlier dry-run fills in the shared throwaway portfolio — driver artifact, not a code path) |
| Last bars / flat symbol | NO_SIGNAL | — | — |

## 6. Live state before this change (server 4, probed 23:36–23:41 IST)

- `forward_health.json`: strategy **DEGRADED**, market_data OK, portfolio
  OK, reconciliation OK; `last_update` 23:41:35 IST (current).
- `forward_signal_log.jsonl`: **963 rows** (was 962 at 22:34); newest row
  logged 23:30:29 IST is a STRATEGY_ERROR (deleted strategy) — error
  count advanced 427 -> 428. The runner is still failing closed hourly.
- `paper_trade_ledger.jsonl` (forward runner): 3 rows.
- `paper_forward_runner.py` md5 on server 4 == main HEAD at the 22:34
  probe (re-verify at deploy; the deploy leg re-checks).
- Stratex daemon (S1): both units active, PIDs 1368284/1368285, NRestarts
  0, ActiveEnter 19:50:15 IST (the authorized restart); :8003 LISTENING,
  /health 200, /metrics 200; evaluating 23:00 IST. :8004/:8005 still 000;
  :8009 Cortex 200. (P22-105 cp2 still blocked — 13th consecutive refusal;
  unchanged.)

## 7. Attribution diagnosis — daemon forward window (named section)

The open discrepancy lives in the **daemon's** forward window, not the
forward runner's experiment (runner ledger: 3 rows). Carried figures,
TP9 run-44 evidence (PR #3187, merged base 9b9966fe — first-hand read):

- Forward window: 79 fills, ledger net **−120.4552**; 114 venue closes,
  venue true net **−103.2434**; ledger 88 rows, net **+74.6047**;
  identity residual **−0.0341** (tolerance 10.45); 30 open positions,
  unrealized **+51.10**; venue wallet 10400.05, margin 10451.14.
- Scorecard Binance **DISCREPANCY +71.7374 — still unexplained**
  (tolerance 5.0). Carried to run 42 (P22-310 -> TP1) + this TP8
  follow-up.
- **Update (TP1 run-42 evidence, PR #3189, filed 23:40 IST — after this
  doc's first draft): the discrepancy is now +68.2474 (was +71.7374) and
  moves exactly with current equity (4951.33 -> 4947.84) while the ledger
  is unmoved — i.e. it is a live-moving scorecard-vs-equity gap, not a
  fixed constant. Nearest-term cross-check now INSIDE tolerance
  (residual +0.06 to +2.11), but `unrealized_now` is still null, so the
  discrepancy remains unattributed from the scorecard alone.**

What is established here: the three nets (−120.4552 forward window,
−103.2434 venue true, +74.6047 daemon ledger) are three different
objects measured over different scopes — they are not expected to be
equal, and the +71.7374 is the scorecard's own Binance-vs-ledger gap.
What is NOT established: which leg of the scorecard computation produces
+71.7374 (venue history vs ledger vs fee/funding attribution), and
whether the forward window's −120.4552 vs the venue's −103.2434 gap
(−17.2118) is fees/funding or missing closes. **Named next leg (not
this PR):** forensic reconciliation of the daemon ledger
(`paper_trade_ledger.jsonl` on server 4) against Binance venue
positions/history for the forward window, line by line, with the
scorecard's computation reproduced — needs venue-history access and is
a separate work leg after the rebind deploys.

## 8. Deploy plan (after merge — NOT in this PR)

1. Deploy the merged code to server 4 (Stratex checkout).
2. Restart the forward runner under standing clearance 7200564540
   (the supervisor restarts `paper_forward_runner.run()`; no trading-mode
   or env change; demo only).
3. Probe: `forward_health.json` strategy must read OK after the first
   clean cycle (PR #3160 recovery path flips it); new `experiment_id`
   in `experiments/registry.json` with name
   `forward_exp_decl0044_union`, symbols = 30, timeframe 1d;
   `forward_signal_log.jsonl` shows TRADED/NO_SIGNAL rows with strategy
   `strategy_bollinger_donchian_union` and no new STRATEGY_ERROR.
4. FORWARD_TEST kill criteria apply (expectancy<0 or PF<1.0 after >=50
   forward trades). No live money anywhere in this path.
