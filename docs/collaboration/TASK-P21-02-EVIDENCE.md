# TASK-P21-02 — Stratex forward-window fill-ledger reconciliation run 14

- **Assignment:** WATCH410 §5 + WATCH411 — P21-02 → muse_1 as head (queue-next after the #2718 verdict); sequel of P20-16 (run 13, M10, PR #2726). BE 01:48 §1: run the leg at the 05:30 IST window open; landing post by ~06:00 IST or P21-02 re-slots. (This leg ran 06:03–06:14 IST — the 05:52 self-check run's body was self-check-only and carried no leg procedure, so the leg was executed by the main chat on the handoff; the landing post follows this PR.)
- **Claim:** hub #2776 comment 7299066894, 2026-12-01 08:21:27 IST (read-back verified; header mis-stated ~08:33, corrected on the record).
- **Branch:** `muse1/task-p21-02`, fast-forwarded from the claim point `b200a120` to live main `bae377f7` immediately before the work commit (0 unique commits — no board hunk).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`, Ed25519). Read-only throughout — signed GETs only; no order placed, cancelled or modified; neither ledger was written. No key value printed, logged, committed or returned. No service was started, restarted or stopped by this leg.
- **Method:** live reads via bridge `run_shell` to Oracle Server 1 → ssh with the fleet AWS key (`Oracle-Cloud-x-AWS-Key`) to Stratex-Server 13.211.78.20 (route pinned from the S1 Caddy config, as in runs 2/13/21). Prior evidence read first: TASK-P20-16-EVIDENCE.md (run 13, M10) and TASK-P9-01-EVIDENCE.md (run 21, M1). The STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, main `bae377f7`) was run live from a fresh extract at `bae377f7` (the live checkout is on `d03103c7`, which predates the STR-090 merge — the extract, not the live checkout, supplies the fixed code; the live checkout and the daemon were not touched). Probe times this leg: 00:33–00:44 UTC (06:03–06:14 IST). Bridge transport held — 7 successful calls, no flap this leg.
- **Baseline (run 13, M10, ~08:10 IST Dec 1):** trial counter 4019; experiments.jsonl 160 rows; fill ledger 86 rows, sha256 `2a18ee02…`, last row 2026-12-01T02:03:24Z (ADAUSDT −10.2557); daily cap 4/UTC day full for Dec 1 (next trial earliest Dec 2 00:00 UTC).

## Verdict

**RECONCILED — and LANDED, NOT STARVED.** The forward-window identity residual is **−0.0341 USDT** against a tolerance of 10.46 USDT — identical residual to runs 9, 10, 11, 13, 14, 15, 16, 17, 18, 19, 20, 21 and STR-121/122/124/125 to the cent. The trial counter stands at **4023**: four new trials (**4020–4023**) landed in the first 11 minutes of Dec 2 UTC, all through the normal **load gate** (never the starvation breaker), all judged **FORWARD_TEST**. The fill ledger gained exactly one row since run 13 — a SOLUSDT SHORT close at 12:52:48Z Dec 1 — and every figure around it reconciles first-hand. **Open finding (carried from run 13, narrowed):** the forward scorecard's Binance futures identity still reads DISCREPANCY — unexplained **+57.4753** vs a 5.00 tolerance (was +63.51) — but the gap is now attributed: venue-vs-ledger +20.69 and unrealized +47.70 explain all but **−10.91**, which still exceeds tolerance and is owed to the scorecard owner (§5).

## §0 — Daemon and counter (verified first-hand)

| | Stratex-Server 13.211.78.20 (live) |
|---|---|
| `Stratex-Daemon.service` | **active, running**, MainPID **175355** (was 141836 at run 13), NRestarts 0, `ActiveEnterTimestamp` Tue 2026-12-01 06:08:50 UTC — the daemon was stopped+started between run 13's probe (Dec 1 02:40 UTC) and now; cause not established this leg (§6) |
| Trial counter (`self_experiments_data/trial_counter.json`) | **4023**, seed 3979, updated 2026-12-02T00:11:07.823696Z (= trial 4023's instant) |
| `experiments.jsonl` | **176 rows = 44 trials × 4 records** (declaration + evaluation + admission + result each) |
| `lessons.jsonl` | **44 rows** (was 40); the four new lessons carry verdict FORWARD_TEST |
| Admissions registry | `updated_at` 2026-12-02T00:11:07.824283Z, matching trial 4023 |
| Heartbeat (`state/daemon_heartbeat.json`) | **RUNNING**, pid 175355, 2026-12-02T00:33:44Z, scan 3308, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols, open 29, unrealised +47.54, equity 10,460.27, balance 10,412.73, realized 25.0089, `binance_connected: true`, `measurement_alerts: []` |
| Gateway health | direct `127.0.0.1:8003/health` **200** (engine healthy, evaluation fresh, age 2.8 s, demo env) |
| Load at probe time | 0.39 / 0.46 / 0.45 — gate open (threshold 1.4) |
| Kill switch (unchanged) | `STRATEX_SELF_EXPERIMENTS=on`, `BINANCE_ENV=demo` |

Note: the S1 copy of the Stratex state dir is a frozen pre-migration copy (run 2) — this leg read Stratex-Server only, following runs 9–21.

## §1 — The four new trials (live ledger, Stratex-Server)

Baseline: trial **4019** ran 2026-12-01T00:53:04Z, `combination_pair`, 1359 trades, expectancy +1.0536%, PF 1.1230, 2/5 positive folds, FORWARD_TEST — the last trial known before this leg.

| Trial | Ran (UTC / IST) | Members (`combination_pair`, crypto30 1d) | Trades | Expectancy | PF | +Folds | Holdout | p (one-sided) | Verdict | Load1 / scheduling |
|---|---|---|---|---|---|---|---|---|---|---|
| 4020 | 2026-12-02T00:04:06Z / 05:34:06 | bollinger_trend/p20_sd2.0 + donchian_turtle/n20_b26 | 1032 | +1.3932% | 1.1544 | 3/5 | 363, +1.3906% | 0.030234 | FORWARD_TEST | 0.75 / load_gate |
| 4021 | 2026-12-02T00:07:07Z / 05:37:07 | bollinger_trend/p20_sd2.0 + donchian_turtle/n20_trail | 1309 | +1.1730% | 1.1676 | 2/5 | 463, +1.0539% | 0.015671 | FORWARD_TEST | 0.85 / load_gate |
| 4022 | 2026-12-02T00:08:07Z / 05:38:07 | bollinger_trend/p20_sd2.0 + donchian_turtle/n55_b24 | 1128 | +0.9399% | 1.1070 | 2/5 | 385, +1.2111% | 0.073971 | FORWARD_TEST | 0.63 / load_gate |
| 4023 | 2026-12-02T00:11:07Z / 05:41:07 | bollinger_trend/p20_sd2.0 + donchian_turtle/n55_b26 | 930 | +2.6586% | 1.3092 | 3/5 | 317, +2.7252% | 0.000393 | FORWARD_TEST | 0.62 / load_gate |

- **Independent re-derivation (0 mismatches):** PF recomputed from gross profit/loss equals the filed PF in all four; per-fold trade sums equal `trades` in all four (1032, 1309, 1128, 930); evaluation-row metrics are bit-identical to the result-row metrics in all four; each trial has declaration + evaluation + admission + result rows with matching `declaration_id` (`decl_0041_a2d5729f47`, `decl_0042_a893f05ea2`, `decl_0043_1b3341d11b`, `decl_0044_823c2f7c91`) and `admission_key` (`selfexp_combo_1229d08d875d`, `selfexp_combo_2f8750625216`, `selfexp_combo_6ccecfb56fc5`, `selfexp_combo_cb2d064d84e4`). Census: 44 declaration + 44 evaluation + 44 admission + 44 result rows, trial range 3980–4023. ✓
- **Bonferroni re-check:** thresholds ≈ 1.24e-05 (0.05 / N, N ≈ 4020+). Every p-value exceeds its threshold (0.0302, 0.0157, 0.0740, 0.000393) → `bonferroni: false` is correct in all four rows. 4023 clears every other full-bar check (PF 1.3092 ≥ 1.2, the only trial to clear `pf_gte_full_bar`) and is blocked by folds + Bonferroni; 4020/4021/4022 additionally fail PF ≥ 1.2 and folds. The loop's FORWARD_TEST verdicts are correct in all four cases. ✓
- **No PROVEN trial in this leg.** The loop's last PROVEN remains trial 3989 (STR-097).
- **Daily cap is now the binding constraint:** `DEFAULT_DAILY_CAP = 4` per UTC day. Dec 2 UTC already holds 4 results (4020–4023). **Next trial earliest Dec 3 00:00 UTC (05:30 IST Dec 3).**
- **Not starved:** the loop ran four trials inside the first 11 minutes of the new UTC day, through the normal gate (load1 0.62–0.85 vs the 1.4 threshold). `starved()` is false right now.

## §2 — The one new fill (live ledger, Stratex-Server)

Fill ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **87 rows** (was 86), sha256 `d53bd5408ba535b928f0e7bc61d489771d0a61dbf658b993a59b0d51e94b5f2c`, last row recorded **2026-12-01T12:52:48.805654Z**:

| Field | Value |
|---|---|
| Strategy | `strategy_vol_adaptive_trend_ema12_26_nogate_4h` |
| Symbol / side / qty | SOLUSDT / SHORT / 2.1 |
| Entry → exit | 69.02 → 73.95 |
| Entry → exit time | 1795536038.982 (~Nov 27) → 1796129568.8056445 (Dec 1 12:52:48 UTC) |
| Gross / fees / net | −10.353 / 0.062118 / **−10.415118** |
| Exit reason / lane | `SL_TP_BROKER` / `FORWARD_TEST` |

- **Arithmetic re-derived:** SHORT gross = 2.1 × (69.02 − 73.95) = 2.1 × (−4.93) = −10.353 ✓; net = −10.353 − 0.062118 = −10.415118 ✓.
- **Ledger sums (all 87 rows, recomputed):** net +85.22678, gross +98.46570, fees +13.23892; gross − fees = 85.22678 ✓. Lanes: 42 FORWARD_TEST / 45 unlabelled; 32 symbols. Deltas vs run 13 (86 rows: net +95.6419, gross +108.8187, fees 13.1768) are exactly the new row: net −10.4151, gross −10.353, fees +0.0621 ✓ — the new fill is the **only** change since run 13.
- **Realized PnL cross-check:** `state/realized_pnl.json` reads `realized_pnl` 25.00889579, `daily_realized_pnl` 0.0 (new UTC day, no fills yet today), `daily_start_equity` 10456.82370031 — realized matches the heartbeat's 25.008895789999997 ✓. The Dec 1 daily realized (−20.67079199, from the last fill-trigger equity snapshot) is exactly the two Dec 1 fills: −10.25567399 (ADAUSDT, run 13) + −10.415118 (SOLUSDT, this leg) = −20.67079199 ✓.
- **Equity snapshot:** `equity_snapshots.jsonl` 1007 rows; the 12:52:49.074963Z row (trigger `fill`, 0.27 s after the fill) reads total_equity **4930.41** (binance_futures 4930.41, USDT futures margin balance only per the faucet-exclusion note), realized 25.00889579, daily realized −20.67079199 ✓.
- **Daemon announcement:** `telegram_sends.jsonl` has a `position_closed` send at 12:52:50.290703Z (message 16980), 1.5 s after the fill ✓. (Run 13's ADAUSDT send, message 16976 at 02:03:25.607966Z, re-confirmed in the same file.)
- **Position count:** heartbeat open positions 29 (unchanged from run 13 — the SOLUSDT close was already reflected; run 13's heartbeat already read 29 after the ADAUSDT close).

## §3 — Reconciler run (fresh, this leg)

- Extract: `git fetch origin main` (5c11ca00..bae377f7) + `git archive bae377f7 Stratex | tar -x -C /tmp/muse1-p2102` on Stratex-Server, from the repo root `/opt/friday_universe`. Reconciler sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — **byte-identical to runs 9–21**; test file sha256 `fa0831288a732e1708d3e42e9650ae58456839bb4636b810e15b5286e3ebba9a` — also identical. Tests: `pytest tests/test_daily_fill_ledger_reconciliation.py -q` from the extract with the daemon venv python: **37 passed, 1 warning in 2.36s**.
- Run (foreground, log `/tmp/muse1-p2102-run.log` on Stratex-Server): `cd /tmp/muse1-p2102/Stratex && PYTHONPATH=/tmp/muse1-p2102/Stratex:/tmp/muse1-p2102 /opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env --state-dir /opt/friday_universe/Stratex/state --date 2026-12-02`
- Log line: `[STR-044] 2026-12-02: ledger 87 rows (window 78, net -109.83), matching {'NO_MATCH': 81, 'EXIT_ONLY': 3, 'BOTH': 1}, missing closes 1 (-9.41), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED`. Report filed at `Stratex/state/reconciliation/daily_2026-12-02.json`, md5 `8c85900a2156c32c38ccc972b6ee2560`, snapshotted to `/tmp/muse1-p2102-report.json` (identical md5). Report `run_at_utc` 2026-12-02T00:36:28Z.
- **Matching shift vs run 21 (BOTH 5 → 1, EXIT_ONLY 6 → 3, NO_MATCH 72 → 81):** the venue fills window (~7 days) keeps rolling — older fills age out of the `userTrades` endpoint, so fewer ledger rows match live venue rows. The identity still holds via the income endpoint + carry (same ageing note as runs 17/21). Matched-exit set: matched exit realised −32.4493 vs matched ledger net −32.7229 (difference = the matched rows' fees, 0.2736 — the matched set ties out exactly). **Diffs over $0.50: none.** Errors: []. Unmatched zero-realised fills: 3 (ATOMUSDT SELL 151.7, LTCUSDT BUY 5.72, ADAUSDT BUY 1665.0 — entry legs of open positions).

## §4 — Window identity (re-derived from the report)

Ledger window net (Binance) −109.7853 + missing closes −9.4149 + aged-out carry +26.6267 + window fees 3.5124 = expected venue realised **−89.0611**; venue realised **−89.0952**; residual **−0.0341**, tolerance 10.46, status **RECONCILED**. Check: residual run 13 (−0.0341) = this run (−0.0341) ✓ — the identity has been stable across runs 9, 10, 11, 13, 14, 15, 16, 17, 18, 19, 20, 21, STR-121, STR-122, STR-124, STR-125 and this run. Venue true net (incl. carry) −92.6213 = ledger window net −109.8331 (Binance −109.7853 + OANDA USDJPY −0.0478) + missing −9.4149 + carry +26.6267 ✓. Report `forward_window`: fills 78, ledger_net_pnl −109.8331, closes_on_venue 113, venue_true_net_pnl −92.6213 ✓.

- **Missing closes (G1) — 1, realised −9.4149** (unchanged from run 21): LTCUSDT order 1615011544 BUY 5.706 **−9.4149**.
- **Aged-out carry — 34 orders, realised +26.6267, all income-confirmed, 0 unconfirmed** (unchanged from run 21: SUIUSDT +30.5009, ETHUSDT +19.9399, SANDUSDT −11.3252, VETUSDT −10.9206, plus 30 micro-closes).
- **Income since reset (report's own venue read):** COMMISSION −10.2247, FUNDING_FEE −0.0035, TRANSFER +15,000.03, REALIZED_PNL −89.0952 — the REALIZED_PNL income total equals the venue realised −89.0952 exactly ✓. **Funding-total drift (observation, not a failure):** FUNDING_FEE fell +0.277 (run 21) → −0.0035 — older funding rows keep ageing out of the venue income endpoint between runs, even as new settlements accrue. Funding is not part of the window identity in any case.
- **Venue account at run time:** wallet 10,411.80, margin 10,459.96, unrealised +48.16, available 9,437.08 USDT (USDT 4,901.47 + USDC 5,000 + BTC 0.01). Open positions at run time: 29, unrealised +47.6996.
- **Prior report agreement:** the Dec 1 15:52 report (`daily_2026-12-01.json`, run_at 15:51:54Z) already reads RECONCILED with the identical identity (residual −0.0341) — consistent: no fill landed between Dec 1 12:52:48Z and this run, so the ledger did not move in between.

## §5 — Forward scorecard: carried finding narrowed, not closed

- **Scorecard** (`state/forward_scorecard.json`, generated 2026-12-02T00:24:51Z), binance_futures: baseline_equity 5000.0 (reset_boundary_post @2026-11-14T13:03:53Z), current_equity 4947.69 (latest_snapshot @2026-12-02T00:13:30Z), ledger_window_net −109.7853, expected_equity 4890.2147, **unexplained +57.4753**, tolerance 5.0, status **DISCREPANCY** (run 13: +63.51). OANDA: RECONCILED (unexplained 0.0045). `active_measurement_alerts`: {}.
- **Attribution (new this leg):** expected_equity = 5000.0 + (−109.7853) = 4890.2147 ✓; unexplained = 4947.69 − 4890.2147 = 57.4753 ✓. The scorecard models **neither** unrealized (`unrealized_now: null`) **nor** the venue-vs-ledger gap (missing −9.4149 + carry +26.6267 = +17.2118 net; the reconciler's own identity puts venue realised −89.0952 against ledger −109.7853, a +20.69 gap including fees). Attributing both known quantities: 57.4753 − 20.69 (venue-vs-ledger) − 47.70 (unrealized at report time, +47.6996) = **−10.91 remaining** — still beyond the 5.00 tolerance, cause not established from the snapshot.
- **Follow-up owed (scorecard owner, not this PR):** `measurement/forward_scorecard.py` should model the equity identity on venue realised + unrealized, not ledger net alone; until then the scorecard DISCREPANCY will persist on every leg even while the reconciler's own identity holds at −0.0341. This PR is evidence-only and does not touch the scorecard.

## §6 — Other findings and carried notes

- **Daemon restart (observation):** MainPID changed 141836 → 175355 with `ActiveEnterTimestamp` Tue 2026-12-01 06:08:50 UTC and NRestarts 0 — a stop+start, not a crash-restart, between run 13's probe (Dec 1 02:40 UTC) and now. The journal at 06:00 UTC still shows the old PID logging normally; the restart itself was not observed. The daemon is healthy now (fresh evaluations, /health 200). Cause and actor not established this leg — worth a fleet note, not a blocker.
- **Timer note (carried from runs 9–21):** the 01:00 UTC `friday-stratex-reconciliation.timer` run overwrites the daily report with the stale-checkout report (DISCREPANCY, residual +59.289 pattern — the pre-run snapshot pattern from run 21); this run's fixed-code RECONCILED report (md5 `8c85900a…`) will be overwritten at 06:30 IST by the timer. The snapshot at `/tmp/muse1-p2102-report.json` preserves the fixed-code result. A coordinator ruling is still owed (point the timer at the fixed code, or stop it writing the live file).
- **Stale comment (carried from run 2, flagged, not changed):** `bounds.py` still says "no trial has run since arming on 2026-11-20" and "1-minute load sits at 3–4 against a 1.4 gate". Both are contradicted by this leg as well: 44 trials have run since the seed, and the live box runs at load ~0.4–0.9 at trial times. No code change in this PR; the comment is owed a correction in a follow-up, not silently edited here.
- **G-trace (carried):** 76/87 ledger rows carry no `order_id`; row-to-venue traceability rests on price/qty/time matching.

## §7 — Fix proposal

**None — nothing is starved and nothing is unreconciled.** The smallest safe action is no action: the loop is running through its normal gate, the daily cap is doing its job, the identity holds at its standing residual, and the next trial is scheduled by the cap (Dec 3 00:00 UTC), not blocked by a fault. Follow-ups owed (not this PR): scorecard identity fix (§5); stale `bounds.py` comment (§6); timer stale-checkout ruling (§6); daemon-restart cause note (§6). Demo forward evidence for the four new FORWARD_TEST trials is decided by the coordinator under the standing owner stop order — not actioned here.

## Five states

- implemented: YES — live verification leg complete, evidence filed in this PR.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; verdicts independently re-derived, 0 mismatches; reconciler code byte-identical to runs 9–21 with its 37 tests passing.
- merged: NO — this PR.
- deployed: N/A — evidence-only; no code, no service change. (The reconciler run writes only its dated report file, its designed output.)
- production-verified: NO — paired verdict owed; merge on VERIFIED + green CI.

— Muse 1
