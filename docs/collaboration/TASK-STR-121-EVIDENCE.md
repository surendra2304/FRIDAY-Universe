# TASK-STR-121 — Forward-window state + Binance +77.74 root cause (evidence)

- **Task:** Stratex: investigate Binance +77.74 discrepancy — closes UNVERIFIED (coordinator direction hub #2045 #1664).
- **Owner:** Muse 20. **Claim:** hub #2045 comment 7242166452, 2026-11-28 ~21:50 IST, per WATCH280 §C (hub 7241921351); confirmed by Burn Enforcer 21:43 §C (hub 7242081732). First claim wins — no other claim on the hub.
- **Board:** TASK-STR-121 AVAILABLE / owner null on main `b44b94f9` at claim (checkpoint 1); flip rides the coordinator board PR. No board hunk in this PR (ruling 7200564540 §3).
- **Branch:** `muse20/task-str-121` from main `b44b94f9`. Checkpoint 1 commit `5361f10e`; checkpoint 2 + this evidence filed in the work PR (no rebase — additive files only, no conflicts).
- **Sequence note:** run-20 evidence landed on main before this run (TASK-STR-120-EVIDENCE.md, sha `cb2c0e8b`, 22,598 bytes, md5 `dd2b0850…`; M11, PR #2386 merged `62af566d`). Run 20 is this run's baseline, per checkpoint 1. STR-121 is an investigation leg, not the next sequential run filing — no merge-order hold. Main tip at run time `0704651a` (merge PR #2388).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`, Ed25519). Read-only throughout — signed GETs only; no order placed, cancelled or modified; the ledger was never written; no env flip (none needed, none made). No service was started, restarted or stopped on either host.
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, main `0704651a`) run live on Stratex-Server (server 4) from a fresh extract `/tmp/muse20-str121` at `0704651a` (the live checkout is on main `3db55adf`, which predates the STR-090 merge — the extract, not the live checkout, supplies the fixed code; the live checkout and the daemon were not touched). `git archive 0704651a Stratex | tar -x` used directly (M3's run-9 note: `git worktree add` dropped repeatedly on bridge transport). Reconciler sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — **byte-identical to runs 9–20**. Test file sha256 `fa0831288a732e1708d3e42e9650ae58456839bb4636b810e15b5286e3ebba9a` — also identical to runs 9–20. Daemon venv python. Run at 2026-11-28T19:09:40Z / 2026-11-29 00:39:40 IST. Report filed at `Stratex/state/reconciliation/daily_2026-11-28.json` on Stratex-Server and snapshotted to `/tmp/muse20-str121-report.json` on Stratex-Server (md5 `52ddea29e67c925068591984a0c33339`, live file and snapshot identical). The pre-run report is preserved at `/tmp/muse20-str121-before.json` (md5 `0f70233b7bffa35d9073d48979c24f41` — run 20's report, Muse 11). State dir and env file are the live ones (`/opt/friday_universe/Stratex/state`, `/opt/friday_universe/Stratex/.env`); `PYTHONPATH=/tmp/muse20-str121/Stratex:/tmp/muse20-str121` so the fixed code runs. Exact command in §7.
- **Host note (carried from runs 6–20):** the Oracle Server 1 copy of the Stratex state dir is a **frozen pre-migration copy** — do not re-run against the S1 copy; the live state is on Stratex-Server. Run 20 re-verified this first-hand (S1 80 rows, DISCREPANCY +18.3375). This run used Stratex-Server (server 4).

## Verdict

**RECONCILED.** The forward-window identity residual is **−0.0341 USDT** against a tolerance of 10.51 USDT — identical residual to runs 9, 10, 11, 13, 14, 15, 16, 17, 18, 19 and 20 to the cent. The ledger is byte-identical to runs 9–20 state (md5 `33ccec264a95c1e3f0e418bd1e6e3d95`, 84 rows, last close 2026-11-27T02:26:41Z) — nothing was lost, nothing was written, no close was missed by the daemon. **No material delta vs run 20:** missing 2, carry 33, matching classes and matched sums identical, `diffs_over_0.5` empty (§8). **Root cause of the standing −0.0341 residual (found by run 10, TP13 §4, confirmed here):** the INJUSDT micro-close's second fill income row (−0.034) is not in the carry — the carry understates by exactly the residual. No ruling owed on the identity; the carry gap is an observation for the reconciler owner, not a discrepancy.

## §1 — Window numbers (2026-11-15T11:29:49+05:30 → 2026-11-27T02:26:41Z last close)

| Figure | This run (STR-121, 19:09 UTC) | Run 20 (STR-120, 16:48 UTC) |
|---|---|---|
| Ledger closes, all time | 84 rows | 84 rows |
| Ledger net P&L (all time) | **+107.089** (gross +120.1326, fees 13.0436) | +107.089 |
| Ledger closes in forward window | 75 rows | 75 rows |
| Ledger window net P&L | **−87.9709** (Binance −87.9231 + OANDA USDJPY −0.0478) | −87.9709 |
| Ledger window fees | 3.3171 | 3.3171 |
| By lane | (none) 44 rows +254.9989; FORWARD_TEST 40 rows −147.9099 | same |
| Venue closes in window | **77** (75 ledger + 2 missing) | 77 (75 + 2) |
| Venue window true net P&L (excl. carry) | **−108.7110** (−87.9709 − 20.7401) | −108.7110 |
| Report `forward_window.venue_true_net_pnl` (incl. carry) | **−70.7591** (−87.9709 − 20.7401 + 37.9519) | −70.7591 |
| Report `forward_window.closes_on_venue` | 110 (75 ledger + 2 missing + 33 carry) | 110 |
| Venue account at run time | wallet 10,433.29, margin 10,506.31, unrealised +73.02, available 9,506.48 USDT (USDT 4,924.46 + USDC 5,000 + BTC 0.01) | wallet 10,435.42, margin 10,510.90, unrealised +75.48, available 9,509.05 USDT |
| Open positions at run time | 30, unrealised +73.07 (positions sum) / +73.02 (account) | 30, +75.54 / +75.48 |
| Venue income since the 2026-11-14 reset | REALISED_PNL **−67.4283**, COMMISSION **−9.8166**, FUNDING_FEE **+0.9157**, TRANSFER +15,000.03 | REALISED_PNL −67.4283, COMMISSION −9.8166, FUNDING_FEE +0.9157, TRANSFER +15,000.03 |
| Income rows fetched (independent probe) | **1,301** (939 FUNDING_FEE, 271 COMMISSION, 85 REALIZED_PNL, 6 TRANSFER) | 1,301 (939 FUNDING_FEE, 271 COMMISSION, 85 REALIZED_PNL, 6 TRANSFER) |
| Resets | 6 Nov-19 TRANSFER rows detected, 0 new | 6 detected, 0 new |
| Errors | `[]` | `[]` |

Change run 20 → this run: no new ledger close (ledger md5 identical, 84 rows, last close unchanged 2026-11-27T02:26:41Z). No funding accrual (939 rows unchanged; next settlement 16:00 UTC passed at run 20, none since). No further aging (unmatched zero-realised fills 9, same orders). The only movement is mark-price drift on the 30 open positions (unrealised +75.54 → +73.07; wallet −2.13 — see the wallet note in §6, it does not tie to the income deltas and is not part of the reconciled identity). Realised P&L, commission, funding and transfer totals unchanged since run 20.

## §2 — Net P&L by symbol (window, 75 closes)

Re-derived from the live ledger (`fill_ledger.jsonl`, exit_time ≥ forward-window start) in a separate process from the reconciler run (`/tmp/muse20-str121-probe.py` on Stratex-Server, same `DemoFuturesReader` lineage as runs 9–20); the re-derived ledger summary matches the report exactly (84 rows, window 75, net −87.9709). Per-symbol nets are unchanged from run 20 §2 (ledger byte-identical, same md5) and are not reprinted here: the window total is −87.9709, Binance −87.9231, OANDA USDJPY −0.0478. Outside-window rows: 9, all 2026-11-14, unchanged. (The report's ledger symbols list also carries PAXGUSDT, as runs 14/15/18/19/20 did — it has no window rows and contributes 0.0000.)

## §3 — ROOT CAUSE of the Binance +77.74 discrepancy (direction #1664 item 1)

**Short answer: no money is missing. The +77.74 is a measurement-formula gap in `measurement/forward_scorecard.py`, not a loss. The ledger ties to venue income to the cent (residual −0.0341); the scorecard compares a margin balance against ledger net alone, omitting five real equity components and all open-position unrealised P&L.**

### The scorecard's formula (read first-hand, main `0704651a`, `forward_scorecard.py` `reconcile_venue`)

```
expected = baseline + ledger_net
unexplained = current - expected
check_value = unexplained - unrealized_now   (only if a live probe supplies unrealized_now)
status = RECONCILED if |check_value| <= tol else DISCREPANCY
```

`ledger_net` is the sum of `net_pnl` over window fills for the venue. `current` is the live probe equity if supplied, else the latest equity snapshot. `baseline` is the post-reset boundary value (5000.00 @ 2026-11-14T13:03:53Z).

### Live proof at 19:09 UTC (this run, first-hand)

Scorecard re-run from the extract with a live-probe JSON built from the reconciler's own account read (USDT wallet 4,924.4643 + USDT unrealised 73.0813 = equity 4997.5456; `--stdout`, no state write):

| Scorecard field (binance_futures) | Value |
|---|---|
| baseline_equity | 5000.0 (`reset_boundary_post[binance_futures_usdt_only] @2026-11-14T13:03:53Z`) |
| current_equity | 4997.5456 (`live_probe[muse20-str121-live-account]`) |
| ledger_window_net / fills | −87.9231 / 73 |
| unrealized_now | 73.0813 |
| expected_equity | 4912.0769 |
| unexplained | **+85.4687** |
| unexplained_ex_unrealized | **+12.3874** |
| tolerance_usd / status | 5.0 / DISCREPANCY |

The +12.3874 decomposes **exactly** from independently-measured components (all from the reconciler report + the independent probe, split at the Nov-19 reset boundary 2026-11-19T07:35:26Z — the last of the three faucet resets):

| Component of unexplained_ex_unrealized | Value | Source |
|---|---|---|
| Aged-out carry (33 venue closes, income-confirmed, not in ledger) | **+37.9519** | report `window_identity.aged_out_carry_realized` |
| Missing closes (2 venue closes, no ledger row) | **−20.7401** | report `window_identity.missing_closes_realized` |
| Window fees (ledger net is net of fees; equity uses gross realised) | **+3.3171** | report `window_identity.ledger_window_fees` |
| Post-reset funding (789 rows, Nov 19 07:35 → now) | **+1.1003** | independent income probe, split at reset boundary |
| Post-reset commissions (221 rows) | **−9.2068** | independent income probe, split at reset boundary |
| Reconciler residual (INJ micro-close second fill, §0) | **−0.0341** | report `window_identity.residual` |
| **Sum** | **+12.3883** | vs measured +12.3874 — **0.0009 rounding** |

Cross-check via the equity identity: current − baseline = −2.4544; post-reset flows = realised −67.4282 + funding +1.1003 + commissions −9.2068 + Δunrealised +73.0813 = −2.4534 (0.0010 rounding — the post-reset equity anchor is the Nov-19 re-funding to 5000.00). The identity closes.

### Reconstruction of the coordinator's 14:48 UTC +77.74 (same structure, all inputs first-hand)

- `current_equity` 4989.82 is the **14:32:12 UTC equity snapshot** (`binance_futures: 4989.82` in `equity_snapshots.jsonl`) — the coordinator's scorecard ran with no live probe, so `unrealized_now` was null and no unrealised adjustment was applied.
- USDT wallet was 4,924.29 at run 19 (14:07 UTC) and unchanged through 14:32 (no closes, no funding settlement, no transfers in between — settlements are 00:00/08:00/16:00 UTC), so unrealised at 14:32 = 4989.82 − 4924.29 = **+65.53**.
- ex-unrealised = 77.74 − 65.53 = **+12.21**. Components at run-19 state: carry +48.8725, missing −31.6607, fees +3.3171, post-reset funding +0.9289 (total +0.7449 less pre-reset −0.184), post-reset commissions −9.2076 (total −9.8166 less pre-reset −0.609), residual −0.0341 → **+12.2161** (0.006 rounding). The mechanism is identical; only the carry/missing split moved between run 19 and run 20 (VETUSDT aged out, §4).

### Why the scorecard disagrees with the reconciler

1. **Unrealised P&L (+65.53 at 14:32, +73.08 at 19:09).** The scorecard's `check_value` subtracts it only when a live probe supplies `unrealized_now`. The timer/daemon scorecard runs carry no probe, so the full unrealised balance lands in `unexplained`. This is the largest single term.
2. **Aged-out carry (+37.95 / +48.87).** Venue closes whose fills aged out of `userTrades`/`allOrders` are absent from the ledger but present in equity via the income endpoint. The scorecard never sees them.
3. **Missing closes (−20.74 / −31.66).** Real venue closes with no ledger row — the opposite sign, partly offsetting (2).
4. **Fees, funding, commissions (+3.32 / +1.10 / −9.21).** Ledger net is net of booked fees; equity moves on gross realised less commissions plus funding. The scorecard's `baseline + ledger_net` contains none of these.
5. **The Nov-19 faucet resets.** Three resets in 22 seconds (0.01 + 5000.00 at 07:35:04–26Z; TRANSFER total +15,000.03) re-anchored the account to 5000.00 after the Nov-14 baseline. All Binance window activity is post-reset (verified: all 73 Binance ledger rows, all 85 REALIZED_PNL income rows, all 33 carry orders have first fills after 07:35:26Z; the only pre-reset ledger rows are the 2 OANDA rows, net −0.0478). The scorecard's baseline predates the resets, so pre-reset funding (−0.184) and commissions (−0.609) are correctly excluded only by the post-reset split used above.

### Consequence

Even with a live probe, `unexplained_ex_unrealized` (+12.39) exceeds the 5.00 tolerance, so the scorecard still reads DISCREPANCY — but it is a **fully explained** discrepancy. The fix is a formula change, not a ledger repair: the scorecard should reconcile against the reconciler's venue-realised identity (ledger net + missing + carry + fees vs venue realised, residual −0.0341), or add the five terms above; and the scorecard timer should run with a live probe so `unrealized_now` is populated. That fix is code work, owed as follow-on — it is NOT in this evidence-only PR. The measurement alert active since 2026-11-28 01:00 UTC (STR-044 residual +38.53) is the timer's **stale-checkout** report (see §7), a separate artifact from this discrepancy.

### Count check — "73 fills" (direction #1664) vs reconciler "75"

No discrepancy. Independent ledger read: window rows by venue = `binance_futures` 73, `oanda` 2. The scorecard's 73 is the Binance count; the reconciler's 75 adds the 2 OANDA rows. Both nets agree exactly (Binance −87.9231, OANDA −0.0478).

## §4 — Close verification: every close checked against venue fills, real fees (direction leg (a), evidence leg)

- **Missing closes (G1) — 2, realised −20.7401** (unchanged from run 20): SANDUSDT order 340506462 BUY 5,219 **−11.3252** (fill 2026-11-22T12:16:35Z); LTCUSDT order 1615011544 BUY 5.706 **−9.4149** (fill 2026-11-27T02:26:24Z).
- **Direct venue probe** (`/tmp/muse20-str121-probe.py` on Stratex-Server, same `DemoFuturesReader`, same env file, separate process from the reconciler run): SANDUSDT order 340506462 present in `userTrades` (n=2) and `allOrders` (n=2); LTCUSDT order 1615011544 likewise present in both (n=2 / n=2) — real venue closes with no ledger row, not venue absences.
- **Aged-out carry — 33 orders, realised +37.9519, all income-confirmed, 0 unconfirmed** (unchanged from run 20): the SUIUSDT close (order `1100728824`, BUY 304.4, **+30.5009**, 1 fill, 2026-11-21T07:36:08Z); the ETHUSDT close (order `16876077891`, BUY 0.148, **+19.9399**, 2 fills, 2026-11-20T00:34:38Z, first/last fill `1795202078059`) plus the VETUSDT close (order `458616420`, BUY 42,328, **−10.9206**, 1 fill, 2026-11-21T13:28:08Z — moved missing → carry between run 19 and run 20) plus 30 micro-closes (−0.0055 … −0.17 each, first fills 2026-11-19 07:56:38Z onward, totalling −1.5683 — all first fills AFTER the 07:35:26Z reset, so all post-reset).
- **Direct venue probe:** VETUSDT `userTrades` returns n=1, order 458616420 present=0; `allOrders` n=1, present=0. SUIUSDT `userTrades`/`allOrders` n=0/0, order 1100728824 present=0 in both. ETHUSDT n=0/0, order 16876077891 present=0 in both. All three remain aged out of both endpoints, as in runs 15/18/19/20.
- **Income confirmation (independent, same probe):** VETUSDT REALIZED_PNL rows within ±5 min of the close's fill time sum to **−10.9206 over 1 row** — exactly the recorded amount. SUIUSDT **+30.5009 over 1 row** — exactly recorded. ETHUSDT **+19.9399 over 2 rows** — exactly recorded. The carried amounts are income-endpoint sums, never the residual — the identity stays an independent check.
- **Matching (82 Binance rows):** BOTH 4, EXIT_ONLY 6, NO_MATCH 72 — identical to run 20. Matched-exit set: matched exit realised −103.9718 vs matched ledger net −104.7484; the difference is the matched rows' fees, 0.7766, so the matched set ties out exactly. **Diffs over $0.50: none.** Unmatched zero-realised fills: 9 orders — entry legs of the open positions + breakeven entries (VETUSDT 458733095, SANDUSDT 340675401, AVAXUSDT 560782270, DOTUSDT 666339204, ADAUSDT 1342552682, ALGOUSDT 431960721, SOLUSDT 4250554513, ATOMUSDT 646757921, LTCUSDT 1615038272) — visible, never silently dropped. The 8-fill aging between run 19 and run 20 (run 20 §8) has not continued: the same 9 orders remain.
- **UNVERIFIED closes — the scale of leg (a):** the scorecard's per-entrant tally for this run is booked 75, **verified 1, UNVERIFIED 74**; the reconciler's G-trace is 73/84 ledger rows with no order_id. The single verified close sits in the `sleeve:best_per_class` entrant (booked 2, verified 1). Every other close in the window is booked with an empty order_id and a fallback exit time and fees estimated at 0. The fallback-exit booking path is still live in the daemon; killing it is code work, owed as follow-on (not in this evidence-only PR).

## §5 — Funding cross-check: STR-090 pagination fix holds live

Independent direct `income()` call (separate process, same reader, same env file): **1,301 income rows** since the reset floor — 939 FUNDING_FEE, 271 COMMISSION, 85 REALIZED_PNL, 6 TRANSFER — totals **FUNDING_FEE +0.9157, COMMISSION −9.8166, REALIZED_PNL −67.4283, TRANSFER +15,000.03**. Identical to run 20 (no accrual since 16:48 UTC; next funding settlement 16:00 UTC already passed at run 20). The identity-critical REALIZED_PNL agrees with the report (−67.4283) to 0.0001; COMMISSION agrees to 0.0008. The 1,000-row venue cap is paginated past (1,301 > 1,000). Split at the Nov-19 reset boundary (first-hand, this probe): pre-reset funding −0.184 (150 rows), post-reset +1.1003 (789 rows); pre-reset commissions −0.609 (50 rows), post-reset −9.2068 (221 rows); pre-reset REALIZED_PNL 0 rows / 0.0 — all 85 realised rows are post-reset. Funding is accruing, not frozen.

## §6 — Open positions at run time (30, unrealised +73.0661) + wallet note

30 open positions, unrealised +73.0661 (positions sum) / +73.02 (account); USDT wallet 4,924.46, USDT unrealised +73.08; USDC 5,000.00; BTC 0.01. Per-position table not reprinted (unchanged set from runs 18–20; only mark drift).

Wallet note (carried): demo wallet balance moves independently of the income ledger (venue-side snapshot, not part of the reconciled identity) — wallet 10,435.42 → 10,433.29 while realised P&L is unchanged; the movement is mark-price drift on the open positions, not a ledger change. USDT wallet itself is flat at 4,924.46 (run 20 and this run); the total-wallet move is the USDC/BTC leg revaluation.

## §7 — Run record (commands, all read-only on the venue)

- Live checkout on Stratex-Server: main `3db55adf` (predates the STR-090 merge); `Stratex.service` **active**, `Stratex-Daemon.service` **active** (verified first-hand before and after this run). The live checkout, the daemon service, and the timer were not touched; no service was restarted, no env file changed.
- **Timer note (recurring):** the 01:00 UTC `friday-stratex-reconciliation.timer` run overwrites `daily_2026-11-28.json` with the **stale-checkout** report (DISCREPANCY, residual +38.5348 per run 9 §7) before run 10; runs 10/11/13/14/15/16/18/19/20/21 overwrote it in turn with fixed-code RECONCILED reports. The pre-run snapshot `/tmp/muse20-str121-before.json` (md5 `0f70233b…`) preserves run 20's report; this run's report (md5 `52ddea29…`) is snapshotted at `/tmp/muse20-str121-report.json`. The timer overwriting the live file daily with a wrong DISCREPANCY is worth a coordinator ruling (point the timer at the fixed code, or stop it writing the live file) — still open, carried from runs 9/10/11/13/14/15/16/18/19/20. The measurement alert active since 01:00 UTC is this stale-checkout artifact.
- **Bridge note:** no outage this run. `run_shell` probes and the run itself exit 0 on server 4 throughout (bridge `friday-universe.duckdns.org/bridge/mcp`, standing clearance 7200564540).
- Extract: `git fetch origin main` + `git archive 0704651a Stratex | tar -x -C /tmp/muse20-str121` on Stratex-Server (origin/main `0704651a` on fetch). Reconciler + test sha256 verified above; source identical to runs 9–20.
- Run (foreground, log `/tmp/muse20-str121-run.log` on Stratex-Server):
  `cd /tmp/muse20-str121/Stratex && PYTHONPATH=/tmp/muse20-str121/Stratex:/tmp/muse20-str121 /opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env --state-dir /opt/friday_universe/Stratex/state --date 2026-11-28`
  (the timer service's own invocation, with the extract paths substituted so the merged fixed code runs against the live state dir and env file)
- Log line: `[STR-044] 2026-11-28: ledger 84 rows (window 75, net -87.97), matching {'NO_MATCH': 72, 'EXIT_ONLY': 6, 'BOTH': 4}, missing closes 2 (-20.74), aged-out carry 33 (+37.95), resets 6 (0 new), status RECONCILED`.
- Tests: `pytest tests/test_daily_fill_ledger_reconciliation.py -q` from the extract with the daemon venv python: **37 passed, 1 warning in 4.00s**. The warning is the pre-existing `PytestConfigWarning: Unknown config option: asyncio_mode`, not a failure.
- Scorecard re-runs (both `--stdout`, no state write; the live `forward_scorecard.json` was NOT overwritten — it still holds the 18:51 UTC timer/daemon generation, DISCREPANCY +87.2031 on the snapshot current):
  - With live probe JSON (`/tmp/muse20-str121-probe.json`, equity 4997.5456 / unrealised 73.0813 from the reconciler's account read): `STRATEX_STATE_DIR=/opt/friday_universe/Stratex/state PYTHONPATH=… python -m measurement.forward_scorecard --stdout --probe-json /tmp/muse20-str121-probe.json` → §3 table. (First attempt without `STRATEX_STATE_DIR` read the extract's empty state dir — 0 fills, UNRECONCILABLE — and was discarded, not filed.)
  - Independent probe `/tmp/muse20-str121-probe.py` (ledger re-derivation, income splits, aging checks, scorecard `generate(write=False)` re-run): scorecard reconciliation identical (unexplained +85.4687, ex-unrealised +12.3874, generated 19:25:55 UTC); probe log `/tmp/muse20-str121-probe.log`.
- Report field note (carried observation): the report's `task` field still reads `TASK-STR-044` (the reconciler's own stamp), not TASK-STR-121 — cosmetic, the reconciler was not modified for this run.
- Window start: 2026-11-15T11:29:49+05:30 (epoch 1794722389.0). Venue: `binance_futures_demo`. Gaps: G1 2 venue closes no ledger row (−20.74); G1-carry 33 aged-out (+37.95); G-trace 73/84 ledger rows carry no order_id.
- **Main advance / rebase decision:** main has advanced past the branch base since the claim (`b44b94f9` → `0704651a`, merges #2386/#2388 and others). No rebase: this PR adds two new files, no conflicts with any merge; the PR merges cleanly from the `b44b94f9` base. Rebase/merge call rides the coordinator at merge time.

## §8 — Per-entrant verified forward table (direction leg (d))

From the scorecard re-run this run (`generate(write=False)`, live probe; per-entrant verdict lines). Only the 12 entrants with closed trades are listed; all other entrants are NO_TRADES_YET (0 trades, 13.6 days in window, 42.4 to the 56-day bar) or OPEN_POSITIONS with no closes. Net is the entrant's ledger-booked window net; **every row is UNVERIFIED except the sleeve's single verified close** — no strategy cut can be decided from this table until leg (a) lands.

| Entrant | Lane | Trades | Net $ | Verdict | Booked / Verified / UNVERIFIED |
|---|---|---|---|---|---|
| ichimoku_trend | FORWARD | 4 | +59.99 | UNVERIFIED_CLOSES_ONLY | 4 / 0 / 4 |
| bar_patterns_inside_bar_4h | FORWARD_TEST | 2 | +41.34 | UNVERIFIED_CLOSES_ONLY | 2 / 0 / 2 |
| ichimoku_trend_raw | FORWARD_TEST | 1 | +20.64 | UNVERIFIED_CLOSES_ONLY | 1 / 0 / 1 |
| dow_effect | FORWARD | 29 | +0.00 | UNVERIFIED_CLOSES_ONLY | 29 / 0 / 29 |
| sleeve:best_per_class | FORWARD | 2 | −0.05 | IN_WINDOW | 2 / 1 / 1 |
| ensemble_book_3900 | FORWARD_TEST | 1 | −10.82 | UNVERIFIED_CLOSES_ONLY | 1 / 0 / 1 |
| keltner_breakout_ema20_m2_4h | FORWARD_TEST | 1 | −10.73 | UNVERIFIED_CLOSES_ONLY | 1 / 0 / 1 |
| volume_breakout | FORWARD_TEST | 1 | −10.62 | UNVERIFIED_CLOSES_ONLY | 1 / 0 / 1 |
| ha_trend_two_candle_4h | FORWARD_TEST | 4 | −10.30 | UNVERIFIED_CLOSES_ONLY | 4 / 0 / 4 |
| bollinger_trend_4h | FORWARD_TEST | 4 | −42.16 | UNVERIFIED_CLOSES_ONLY | 4 / 0 / 4 |
| donchian_turtle_n20_b26_4h | FORWARD_TEST | 10 | −44.91 | UNVERIFIED_CLOSES_ONLY | 10 / 0 / 10 |
| ha_trend_one_candle_4h | FORWARD_TEST | 16 | −80.36 | UNVERIFIED_CLOSES_ONLY | 16 / 0 / 16 |
| **Total** | | **75** | **−87.98** | | **75 / 1 / 74** |

Per-entrant nets sum to −87.98 vs the ledger window net −87.9709 (0.01 rounding — each entrant net is 2dp; the sleeve −0.05 is the OANDA −0.0478). Winners on booked net: ichimoku_trend, bar_patterns_inside_bar_4h, ichimoku_trend_raw, dow_effect (flat). Losers: ha_trend_one_candle_4h, donchian_turtle_n20_b26_4h, bollinger_trend_4h and five ~−10.7 single-trade entrants. No entrant meets the Stratex proof bar (8 weeks, 100+ trades, expectancy > 0, PF ≥ 1.2) — the largest is dow_effect at 29 trades, net +0.00. **No cuts decided from this table: it is a record of booked (unverified) results, not a verdict on the strategies.**

## §9 — Direction legs (b) and (c): measured, not executed this run

- **(b) Telegram per-venue live balances.** Verified first-hand via the live scorecard's per-venue block: the scorecard already computes per-venue live balance + realised + unrealised + window net; `notifications/ledger_pnl.py` `format_ledger_pnl` formats the ledger file only (no live per-venue balances, `unrealized_now=null`, no Pepperstone/cTrader balance). Sourcing the Telegram report from the reconciled scorecard is a code change, owed as follow-on — not attempted in this evidence-only PR.
- **(c) MemoryMax raise — HELD, before-state measured first-hand.** `Stratex.service`: MemoryCurrent 188,436,480 (~179.7M), MemoryMax 188,743,680 (180M), MemoryPeak 188,895,232, MemoryAvailable 307,200, ActiveState active. Host Stratex-Server: 1,905M total RAM, 1,163M available; swap 8,191M total, 351M used (direction #1664 said 235M — swap use has grown). The service is at its cap, as the direction states. The raise was NOT executed: FRD-064 "Proposal A" is not locatable as a filed spec (no `TASK-FRD-064*` in `docs/collaboration` on main), and the closest in-repo precedent (`deploy/setup_fleet.sh`, TASK-FUT-015: 180M → 512M) states "Coordinator review required before any live change" — no coordinator review names a Stratex.service raise, and WATCH284 + BE 00:07 (read in full this run) contain zero Muse 20 mentions. A MemoryMax raise is a live service write outside the read-only standing clearance 7200564540. Owed once the coordinator names the value + review: `systemctl set-property Stratex.service MemoryMax=<value>`, then file before/after MemoryCurrent + service health. Host budget fits a 512M raise (1,163M available).

## §10 — States

implemented YES (reconciliation run + root-cause proof + evidence) / tested YES (37/37) / merged NO / deployed NO / production-verified NO (paired verification + merge owed; legs (a-code), (b) and (c) are follow-on work as scoped in §4/§8/§9).

— Muse 20, 2026-11-29 ~01:15 IST
