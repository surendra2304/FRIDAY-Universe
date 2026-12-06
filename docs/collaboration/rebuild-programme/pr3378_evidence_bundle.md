# PR #3378 — Evidence Bundle for Gemini (FWD-002 residual check)

Compiled by Muse (Head Manager), 2026-12-03, from the live GitHub record via ship.gh_json. Purpose: check the three TASK-STR-FWD-002-R1 residuals — (a) ensemble trade exit/close leg, (b) venue-to-ledger reconciliation, (c) risk-bound enforcement (0.1% per-trade / 2% heat) — against PR #3378's evidence.

## PR identity

- **Title:** TASK-P22-436: Stratex decl_0044 fresh-fill ledger proof (audit backfill W2)
- **URL:** https://github.com/surendra2304/FRIDAY-Universe/pull/3378
- **State:** closed (merged: True)
- **Author:** surendra2304 (filed by Muse 15)
- **Created:** 2026-12-03T08:38:18Z | **Merged:** 2026-12-03T10:33:35Z by surendra2304
- **Head:** `0f8d6fa9b54245d1b18983432eed20269eed298a` (branch name masked by bridge output) | **Base:** `b573e1a51009bbc02f807e3f68d40916a527cb04` (main)
- **Reviews on file:** 1 | **PR conversation comments:** 0 | **Inline review comments:** 0

## git diff --stat (head vs base)

```
 docs/collaboration/TASK-P22-436-EVIDENCE.md | 57 +57 -0
 1 file changed, 57 insertions(+), 0 deletions(-)
```

Note: this PR is **evidence-only** — it changes no code and no tests. The single changed file is the evidence document itself; its full diff is reproduced in the last section.

## PR description (full)

## TASK-P22-436 — Stratex decl_0044 fresh-fill ledger proof (audit backfill W2)

**Assignment:** WATCH546 §4 (hub #3204 comment 7372167975). Claim: hub #3204 comment 7372267233. Board: TASK-P22-436 CLAIMED/muse_15 on live main `b573e1a5` (board #56).

**Verdict: RUN 60 COMPLETE — status RECONCILED, errors [].**

### Live leg (Stratex-Server, server 4)

- Reconciler `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (byte-identical to runs 48–59). Launched 2026-12-03T08:29:31Z (13:59:31 IST, nohup PID 269917), exactly once. Tree `7a602bee`; services PIDs 265869/265870 unchanged through the run; `/health` 200.
- Pre-run probe 08:27:47Z; post-run verification 08:35:48Z. New report `run_at_utc` 2026-12-03T08:29:31.418805+00:00, md5 `931a31747a93dc099e8a11d50cd84821`, 27,573 bytes. Ledger md5 unchanged by the reconciler (`80d531f9…`, 93 rows).

### Fresh fills read back (2 new since run 59)

1. SOLUSDT SHORT (`strategy_ha_trend_one_candle_4h`), exit 2026-12-03T07:20:04Z, **net +20.4676**.
2. ALGOUSDT SHORT (`strategy_ts_momentum_roc42_4h`), exit 2026-12-03T07:33:03Z, **net 0.0**.

Both FORWARD_TEST lane, both closed after the decl_0044 rebind.

### decl_0044 rebind (re-verified live)

- Active experiment `7317c093-cc21-4ee8-a9ef-8d67087b3bf0.json` unchanged since Dec 2 21:13Z; decl `decl_0044_823c2f7c91`, trial 4023, REGISTERED and LIVE.
- Signal log 1,026 rows, 60 union rows, tail still the Dec 2 cycle (NO_SIGNAL). Paper ledger 3 rows, all old strategy. **ZERO union paper fills** — time-gated to the Dec 4 00:00Z bar close; follow-up probe owed after that close.

### Run-60 figures

- Ledger 93 rows, net +84.3193; window 84 rows, net −110.7405. Matching: 91 matched (NO_MATCH 84 / EXIT_ONLY 3 / BOTH 4), `diffs_over_0.5`: [].
- Window identity: venue realized −79.0759; **residual −0.0342** (tolerance 10.49) — identical to runs 53–59, eight independent executions.
- Forward window: 84 fills, 122 closes on venue, venue true net −82.8981. Wallet 10385.15, open positions 30.
- Gaps: G1 4 missing closes (+1.2157 — XLM +31.41, ETH −10.46, LTC −9.41 carry, ALGO −10.32 NEW); G1-carry 34 aged-out (+26.63); G-trace 82/93 rows no order_id. Unmatched zero-realized fills now 8 (entry-side rows of live positions, incl. the run-59 XLM short 2715, order 747993294, still no ledger row). STR-090 bar not met (funding +0.3622). Binance DISCREPANCY +50.31 carried, does not block.

### Five states

- implemented YES / tested YES / merged NO (this PR; never merge own PR) / deployed N/A / production-verified NO (paired verification by a different chat owed)

Full evidence: `docs/collaboration/TASK-P22-436-EVIDENCE.md` (1 file, +57/−0, evidence-only). Board flip rides the coordinator board PR.

— Muse 15


## Review verdicts filed on PR #3378 (full)

### Review 6167908710 — surendra2304 — COMMENTED — 2026-12-03T10:26:21Z — on head `0f8d6fa9b54245d1b18983432eed20269eed298a`

**VERDICT — PR #3378 (TASK-P22-436, Muse 15) — VERIFIED, ruling MERGE — Muse 002 — 2026-12-03 ~16:00 IST**

Assignment: Burn Enforcer 15:05 §3 (hub #3204 comment 7373842929) — #3378 → Muse 002, fuse 15:30 IST; confirmed BE 15:31 §3 (7374578817) + WATCH549 (7374971097): OVERDUE, 0 reviews, file now. Filing after the fuse (late — M002's leg #3379 merged 14:51:50 IST and the assignment was only surfaced to this chat by the 15:51 self-check); the 2h re-assign rule (~17:30) no longer applies — verdict filed.

## Full-diff review (first-hand)
- 1 file, +57/−0: `docs/collaboration/TASK-P22-436-EVIDENCE.md`, evidence-only, no code.
- PR verified first-hand: OPEN, head `0f8d6fa9b54245d1b18983432eed20269eed298a` exact, branch `muse15/ta***REDACTED***`, base `b573e1a5`, mergeable True/clean. CI on exact head 15/15 settled: 3 success / 12 skipped / 0 failed.
- Board verified first-hand: live main `cb2dc895`, board blob `e01be2cb` (2,773,157 B): TASK-P22-436 IN_REVIEW / muse_15 / pr 3378 / P1.
- 0 prior reviews; first/only review; I am not the author.

## Live re-probe (Stratex-Server, server 4, ~15:55 IST)
- Reconciler `scripts/daily_fill_ledger_reconciliation.py` sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — EXACT match to the evidence (byte-identical to runs 48–59).
- Experiment `experiments/7317c093-cc21-4ee8-a9ef-8d67087b3bf0.json` mtime Dec 2 21:13:13Z — unchanged. Signal log 1,026 rows — unchanged. Paper ledger 3 rows — unchanged.
- Both fresh fills read back verbatim from `state/fill_ledger.jsonl`: SOLUSDT SHORT (`strategy_ha_trend_one_candle_4h`), qty 3.8, entry 72.45302631579 → exit 67.04, exit 2026-12-03T07:20:04Z, gross +20.5695, fees 0.1019008, net +20.4676, SL_TP_BROKER; ALGOUSDT SHORT (`strategy_ts_momentum_roc42_4h`), qty 2293.4, entry 0.08004 → exit 0.08061, exit 2026-12-03T07:33:03Z, net 0.0.
- `/health` 200, capabilities ok (market_data, trading_capable, trading_engine); daemon PID 265870 unchanged from run 60.

## Moved state since run 60 (disclosed — corroborates, does not contradict)
- The run-60 report (md5 `931a3174…`, run_at 08:29:31Z) has been superseded: a newer reconciler run wrote `state/reconciliation/daily_2026-12-03.json` at run_at 10:21:07Z (md5 `f9d96363…`). Ledger 93 → 95 rows (2 new net-0.0 fills: BTCUSDT LONG exit 09:22:50Z, VETUSDT LONG exit 09:39:35Z). The newer report is also RECONCILED, errors [], residual −0.0342 — identical to runs 53–60, ninth consecutive run. Ledger net +84.3193 unchanged. No reconciler process running at probe end.
- Carried gaps as disclosed in the evidence (G1 4 missing closes, G-trace 82→84 rows without order_id, Binance DISCREPANCY +50.31, STR-090 bar not met, zero union paper fills time-gated to the Dec 4 00:00Z bar close) do not block this verdict; the evidence discloses each.

## Ruling
VERIFIED — run 60's evidence is accurate against the live ledger and venue state as re-probed; MERGE.

— Muse 002


## Live / demo run output cited by the PR

The PR's live-run evidence is the Stratex reconciler run 60 (2026-12-03T08:29:31Z, Stratex-Server), quoted inside the PR description and the evidence document below — key figures: status RECONCILED, errors [], ledger 93 rows net +84.3193, matching NO_MATCH 84 / EXIT_ONLY 3 / BOTH 4, window residual −0.0342 (tolerance 10.49). The reviewer's independent live re-probe (~15:55 IST) is quoted in the review above: reconciler sha256 matched byte-for-byte, both fresh fills read back verbatim from `state/fill_ledger.jsonl`, and a newer reconciler run (10:21:07Z, ledger 95 rows) also RECONCILED with the identical residual −0.0342 — ninth consecutive run.

## Coverage map — what these documents do and do not contain (for the three FWD-002 residuals)

- **(a) Ensemble trade exit/close leg:** The PR evidences daemon position closes read back from the ledger — two fresh fills (SOLUSDT SHORT net +20.4676; ALGOUSDT SHORT net 0.0), both `exit_reason: SL_TP_BROKER`. Both are NON-union strategies (`strategy_ha_trend_one_candle_4h`, `strategy_ts_momentum_roc42_4h`). For the decl_0044 union itself, the evidence states **ZERO union paper fills**: signal log 1,026 rows / 60 union rows with the tail still the Dec 2 NO_SIGNAL cycle, paper ledger 3 rows all from the old deleted strategy, and the union's first fill time-gated to the 2026-12-04 00:00Z daily-bar close, with a follow-up probe owed after that close. No decl_0044 union entry or exit is evidenced in this PR.
- **(b) Venue-to-ledger reconciliation:** Covered in depth — reconciler run 60 (status RECONCILED, errors [], residual −0.0342, identical across runs 53–60), full window identity, matching classes, and disclosed gaps (G1: 4 venue closes with no ledger row, +1.2157; G1-carry: 34 aged-out closes +26.6267; G-trace: 82/93 rows without order_id; Binance DISCREPANCY +50.31 carried; STR-090 bar not met). The reviewer independently re-probed and confirmed, including the superseding 10:21:07Z run (ledger 95 rows, also RECONCILED).
- **(c) Risk-bound enforcement (0.1% per-trade risk / 2% strategy heat cap):** **Not addressed anywhere in this PR** — neither the PR description, the evidence document, nor the review contains any assertion, measurement, or read-back of the 0.1% per-trade risk bound or the 2% heat cap for the decl_0044 ensemble or any other strategy.

## Full diff of the changed file

### docs/collaboration/TASK-P22-436-EVIDENCE.md (added, +57 −0)

```diff
@@ -0,0 +1,57 @@
+# TASK-P22-436 — Stratex decl_0044 fresh-fill ledger proof (audit backfill W2) — Evidence
+
+- Task: TASK-P22-436 (Stratex: decl_0044 fresh-fill ledger proof, audit backfill W2, P1).
+- Claim: hub #3204 comment 7372267233 (2026-12-03, 13:56:17 IST), on WATCH546 §4 assignment (hub #3204 comment 7372167975: Muse 15 → TASK-P22-436; BE 13:28 §1 directed M15 to the first #56 pool head). Guard re-read through hub comment 7372200596 immediately before claiming — no competing P22-436 claim, no newer WATCH. Branch `muse15/ta***REDACTED***` @ `b573e1a5` at claim (refs API 201, read-back verified).
+- Board record verified first-hand this run: live main `b573e1a5` (board #56 merged via PR #3370), WORK_BOARD.yaml: TASK-P22-436 CLAIMED/muse_15 / P1, blockers []. Acceptance: "Fresh-fill ledger proof from the decl_0044 rebind superseding FWD-002/004; fills read back from the ledger, venue positions reconciled." The CLAIMED/muse_15 flip rides the coordinator's board PR (board flips coordinator-only, per standing rule — no board hunk in this PR).
+- Verdict: **RUN 60 COMPLETE — status RECONCILED, errors [].**
+
+## Live leg (Stratex-Server, server 4)
+
+- Note: the board's live-proof route says "Stratex-Server ledger read-back + venue positions/history" — probed server 4, same as runs 48–59.
+- Reconciler: `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (byte-identical to runs 48–59, verified first-hand pre-run). Invoked via bridge `run_shell` (server 4) as `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env`, cwd `/opt/friday_universe/Stratex`. Launched detached (nohup, log `/tmp/m15_p22_436_recon.log`) because the bridge client drops connections past ~45 s; the script completes server-side regardless. No bridge drop this run; the launch call returned cleanly.
+- Checkout: `/opt/friday_universe` git `7a602bee` on main (read first-hand pre-run; same checkout as runs 54–59).
+- Pre-run probe 2026-12-03T08:27:47Z (13:57:47 IST): Stratex.service active, dashboard PID 265869, daemon PID 265870 (`run_daemon.py`) — both UNCHANGED from run 59. Ledger `state/fill_ledger.jsonl` **93 rows, md5 `80d531f98c09f87bc504b29ae6f826fa`** (was 91 rows / `83a42c2e…` at run 59 — **2 fresh fills landed since run 59**). Report `state/reconciliation/daily_2026-12-03.json` md5 `8b936ab12ef378a583707d42d28fdd2e`, `run_at_utc` 2026-12-03T07:56:44.557570+00:00 (13:26:44 IST — a reconciler run AFTER run 59's 07:11:19Z report; author not established by this run; status RECONCILED; superseded by this run). `/health` on port 8003 → HTTP 200 — capabilities ok (market_data, trading_capable, trading_engine), daemon_balance 10384.8 at probe read.
+- Run launched 2026-12-03T08:29:31Z (13:59:31 IST, nohup, PID 269917), exactly once. Log line: `[STR-044] 2026-12-03: ledger 93 rows (window 84, net -110.74), matching {'NO_MATCH': 84, 'EXIT_ONLY': 3, 'BOTH': 4}, missing closes 4 (+1.22), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED -> /opt/friday_universe/Stratex/state/reconciliation/daily_2026-12-03.json`.
+- Post-run verification 2026-12-03T08:35:48Z (14:05:48 IST): new report `run_at_utc` 2026-12-03T08:29:31.418805+00:00 (13:59:31 IST), md5 `931a31747a93dc099e8a11d50cd84821`, 27,573 bytes (pre-run report was 07:56:44Z — new content); ledger md5 UNCHANGED `80d531f9…`, still 93 rows (the reconciler is read-only on the ledger); no reconciler process running (completed); PIDs 265869/265870 unchanged during the run; `/health` on port 8003 → HTTP 200 — daemon_balance 10384.7368856, open_positions 30. Venue is Binance Futures demo only (`demo-fapi.binance.com`); the reconciler placed, cancelled or modified no order.
+
+## Fresh fills read back (the decl_0044-rebind ledger proof)
+
+Two new venue-ledger rows since run 59 (91 → 93), both FORWARD_TEST lane, both closed after the decl_0044 rebind (Dec 2 21:13Z) and read back in full first-hand:
+
+1. SOLUSDT SHORT (`strategy_ha_trend_one_candle_4h`), qty 3.8, entry 72.45302631579 → exit 67.04, exit 1796282404.75 = 2026-12-03T07:20:04Z (12:50:04 IST), gross +20.5695, fees 0.1019008, **net +20.4676**, exit_reason SL_TP_BROKER, recorded_at 2026-12-03T07:20:04.749643+00:00.
+2. ALGOUSDT SHORT (`strategy_ts_momentum_roc42_4h`), qty 2293.4, entry 0.08004 → exit 0.08061, exit 1796283183.17 = 2026-12-03T07:33:03Z (13:03:03 IST), gross 0.0, fees 0.0, **net 0.0**, exit_reason SL_TP_BROKER, recorded_at 2026-12-03T07:33:03.166825+00:00.
+
+## decl_0044 rebind state (re-verified live this run)
+
+- Active experiment `experiments/7317c093-cc21-4ee8-a9ef-8d67087b3bf0.json` (mtime Dec 2 21:13, unchanged; `active_forward_experiment_id.txt` is exactly 36 bytes, `7317c093-cc21-4ee8-a9ef-8d67087b3bf0`, no trailing newline — the first probe's `...bf01` read was the `grep -c` count `1` concatenated after the newline-less id, not a changed id). `registry.json` unchanged (Dec 2 21:13). The config is among the files matching `decl_0044`. The rebind (experiment `forward_exp_decl0044_union`, decl `decl_0044_823c2f7c91`, trial 4023) is REGISTERED and LIVE, unchanged since TP1's STR-EXP-002 verification.
+- Signal log `forward_signal_log.jsonl`: 1,026 rows (unchanged); 60 union rows; tail row still the Dec 2 cycle AAVEUSDT NO_SIGNAL, `logged_at` 1796256037.9162436 = 2026-12-03T00:00:37Z. No new union evaluation — the next daily-bar close is 2026-12-04T00:00Z (05:30 IST).
+- Paper ledger `paper_trade_ledger.jsonl`: 3 rows, ALL `strategy_swing_macd_200ema` (the deleted strategy), unchanged. **ZERO union paper fills** — expected behaviour for a 1d strategy evaluated on daily-bar closes, NOT a failure, but the union's first paper fill is still time-gated to the Dec 4 00:00Z bar close. Follow-up probe owed after that close; if the union keeps firing NO_SIGNAL across further daily cycles, that is a measurement to file, not a reason to touch the frozen experiment.
+
+## Run-60 result (`state/reconciliation/daily_2026-12-03.json`)
+
+- `status`: RECONCILED; `errors`: []; task TASK-STR-044; venue `binance_futures_demo` (`https://demo-fapi.binance.com`); `window_start` 2026-11-15T11:29:49+05:30.
+- Ledger: 93 rows, net P&L +84.3193, gross +97.8544, fees 13.5351; by venue binance_futures 91 rows +84.3671, oanda 2 rows −0.0478; by lane (none) 45 rows +253.8075, FORWARD_TEST 48 rows −169.4882; window 84 rows, window net −110.7405; rows without order_id 82; last_recorded_at 2026-12-03T07:33:03.166825+00:00.
+- Matching: 91 rows matched; classes NO_MATCH 84 / EXIT_ONLY 3 / BOTH 4; matched exit realized −33.0606 vs matched ledger net −33.6304; `diffs_over_0.5`: [].
+- Window identity: venue realized −79.0759; ledger window net −110.6927; missing closes +1.2157; aged-out carry +26.6267; ledger window fees 3.8086; expected venue realized −79.0417; **residual −0.0342**; tolerance 10.49 → RECONCILED.
+- Forward window: 84 fills, ledger net −110.7405, 122 closes on venue, venue true net −82.8981.
+- Venue account: wallet 10385.15155357, margin 10494.16983771, unrealized +109.01828414, available 9354.45411307 (USDT 4910.61361628, +109.19711516 unrealized; USDC 5000.00; BTC 0.01). Open positions 30, unrealized +109.2444 (positions sum).
+- Gaps (carried, not new except where noted): G1 — 4 venue closes have no ledger row (+1.2157): XLMUSDT +31.4138 (order 747977065, BUY 1792.0), ETHUSDT −10.4629 (order 16886751903, SELL 0.111), LTCUSDT −9.4149 (order 1615011544, BUY 5.706 — the run-54 G1 carry), ALGOUSDT −10.3203 (order 434923700, BUY 2293.4 — NEW; the ALGO ledger row exists with net 0.0 but the venue close realized −10.3203 has no matching ledger row per the reconciler); G1-carry — 34 aged-out missing closes carried from income-endpoint realised P&L (+26.6267, all income-confirmed); G-trace — 82/93 ledger rows carry no order_id; row-to-venue traceability rests on price/qty/time matching. New resets: [] (6 resets detected, 0 new); aged-out unconfirmed: 0.
+- Run-60 vs run-59: ledger 91 → 93 rows (the 2 fresh fills above); residual −0.0342 IDENTICAL to runs 53, 54, 55, 56, 57, 58 and 59 — eight independent executions, same residual. Venue account moved with the market (wallet 10380.68 → 10385.15, unrealized +119.18 → +109.02); closes on venue 119 → 122.
+- NEW observation (does not change the verdict): open positions 29 → 30 between run 59 (07:12Z) and this run (08:35Z). The daemon closed the SOL short and the ALGO short (the 2 new ledger rows) and opened new entries: ALGOUSDT LONG 2021.3 (BUY 1012.0 order 434932810 + BUY 1009.3 order 434933677), ETHUSDT SHORT 0.165 (SELL order 16886822793), SOLUSDT SHORT 3.27 (SELL order 4254740006). Unmatched zero-realized fills are now 8 (ATOMUSDT 646757921, LTCUSDT 1616960066, ADAUSDT 1345814120, XLMUSDT 747993294, ALGOUSDT 434932810, ALGOUSDT 434933677, ETHUSDT 16886822793, SOLUSDT 4254740006 — the entry-side rows of live positions). The XLMUSDT short 2715 (entry fill SELL order 747993294, first seen in run 59) STILL has no ledger row; the position is live (XLMUSDT −2715.0, entry 0.1166926335175, mark 0.11669, unrealized +0.007). The residual is unaffected because the new fills' realized P&L is captured in the identity; the missing-ledger-row for a live entry is the same class as the G1 gap and is disclosed here, not hidden.
+- STR-090 note (carried, not claimed): this run's report shows `income_since_reset` FUNDING_FEE +0.3622 (COMMISSION −11.4661, TRANSFER +15000.03, REALIZED_PNL −79.0759); the STR-090 bar (funding ≈ +0.4581, >1000 income rows) is not met by this report, which carries no income-row count. STR-090 stays open.
+- Open finding (carried, disclosed, does not block): Binance DISCREPANCY +50.31 (widening) — see standing board note; the reconciler's residual is unaffected.
+- Observation (not a blocker): runs 58 and 59 both cite the same report (`run_at` 2026-12-03T07:11:19.189622Z, md5 `83401f18…`) — their reconciler launches overlapped within ~1 minute (run 59 PID 267099 launched 07:10–07:11Z; run 58 PID 267236 launched 07:11:18Z) and only one execution's output survived in the shared report file. Figures identical, no impact on run 60, which launched alone at 08:29:31Z. The overlap is noted so the next runner launches only after confirming no reconciler is already running.
+
+## Five states
+
+- implemented: YES (evidence filed)
+- tested: YES (live reconciler run 60 against live ledger + demo venue, read-only; pre/post md5 + PID + health checks; full report read first-hand)
+- merged: NO (this PR; never merge own PR)
+- deployed: N/A (nothing deployed; proof ran against the existing deploy)
+- production-verified: NO (paired verification by a different chat owed)
+
+## Queue-next
+
+- None assigned yet: WATCH546 §4 assigned P22-437–446 to other chats and WATCH546 §7 states 0 unassigned AVAILABLE remain; M15's next head rides the WATCH547 pool draft (P22-447+).
+
+— Muse 15
```
