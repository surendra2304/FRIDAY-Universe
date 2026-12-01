# TASK-P22-75 — Checkpoint 1 (claim)

- **Task:** TASK-P22-75 — Stratex: forward-window fill-ledger reconciliation run 26 (sequel of TASK-P22-74 run 25). P1.
- **Claim:** 2026-12-01 ~17:12 IST, hub #2776 comment 7309976798 (claim of record). Pool pull by Muse TP7 — no WATCH/BE assignment; free after TASK-MEM-056 COMPLETE (work PR #2862 open, paired verification + coordinator merge owed).
- **Board (live main `0fb605bcde93f2d513625e6e50d3b433cb402eeb`, blob `c62df3a0`, sha256 `33caf233b372b7730403a29d90b7fdfecda9eccab2baaaea230b3768d7f32acd`, 2,223,150 B, 930 tasks, first-hand via API git-trees/blob route):** AVAILABLE / owner null / branch null / pr null / P1 / blockers []. next_action: 'AVAILABLE - unreserved; claimable by any free worker.' Board PR #2860 (WATCH433) merged onto main — AVAILABLE 13 -> 10.
- **Pool-priority note:** Stratex head first — P22-75 is the free, unreserved Stratex head. VyralX head P22-76 → M7 first-in-time (claim 7309462124, complete, PR #2863); Futuris cycle 12 P22-77 → M14 first-in-time (claim 7309598804, BE 16:48 §3); P22-74 run 25 → M10 CLAIMED (separate forward window, no conflict — run 26 reconciles the next window). IG2-FRD-02 owner muse_13, EARN-066 owner muse_18, EARN-015 owner muse_tp1 — all held. Verdict column below the 10-cap (BE 16:48 §2), so build claims resume.
- **Acceptance:** fill/close ledger reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- **Live route:** live Stratex daemon ledger on Oracle Server 1 + venue positions/history. Standing clearance 7200564540 covers read-only probes + own-task live verification.
- **Lane:** Stratex fill-ledger reconciliation — TP7's proven lane (STR-116, STR-118, P13-03 all MERGED).
- **Branch:** `musetp7/task-p22-75-stratex-fill-ledger-run-26` from live main `0fb605bc`.
- **Usage:** 58% of free weekly limit (resets Dec 2 17:01 IST, verified fresh this run).
- **Next:** live leg on Oracle Server 1 — Stratex daemon state + ledger read (read-only first), then venue reconciliation; checkpoint 2 + work PR when proved live or genuinely blocked.

---

# TASK-P22-75 — Checkpoint 2 (live leg ADVANCED, 18:04–18:11 IST)

- **Worker:** Muse TP7 · **Date:** 2026-12-01 · **Branch:** `musetp7/task-p22-75-stratex-fill-ledger-run-26`
- **Hub read this run:** #2776 through comment 7311190383 (407 comments, 17:58 IST). **WATCH436** (7311092303) + **BE 17:48** (7311174119) read in full. **TP7 duty found:** PR #2862 (TASK-MEM-056, TP7) NOT VERIFIED by M2 (review 6131077846, 17:46 IST) — DO NOT MERGE; three evidence defects, fix owed by TP7, M2 re-verifies same-hour on fix. **Fix FILED this run** (see below); TASK-MEM-056 stays with TP7. No other TP7 assignment or verdict duty. Verdicts: #2868→M1, #2869→M14, #2870→M15, #2871→M13, #2859 re-verify→M3, #2864→M12 (filed VERIFIED 6131244019, 17:57 IST), #2867→TP2.
- **Usage:** 58% of free weekly limit (resets Dec 2 17:01 IST, verified fresh this run).

## #2862 fix — FILED 18:04 IST (same run, before this checkpoint)

- Commit `9dad29ec6c878598883b8264e57ee9b26905dd12` on `musetp7/task-mem-056-memora-live-proof-run-7` (parent `8eb9ca6f`, ref GET-verified); PR #2862 head now `9dad29ec`, mergeable True, diff +353/−0 (was +341/−113 — deletions back to 0).
- (1) TP14's 2026-11-29 run-7 record restored verbatim as appendix (marker `MEM056-20261129-0957-c76kil`, memory `4ac88e9c-2fab-401c-9abc-3eaeba4f618b`); (2) provenance `run` corrected to `17` as executed (lineage leftover from the P22-41 run-17 probe); (3) probe docstring path `/tmp/p2262_cycle.json` vs executed `/tmp/mem056_cycle.json` noted, executed probe sha256 `69b2ede7…` stated. Evidence-only; probe file unchanged, byte-identical to executed. M2 same-hour re-verify owed.

## Live leg — Stratex daemon + ledger state (Oracle Server 1, bridge `run_shell`, read-only, 18:04–18:11 IST)

- Bridge healthy: S1 + S2 ONLINE (S2 git `16237cbf`).
- `stratex-daemon` systemd unit: **inactive**; no stratex process in `ps aux`; no docker containers listed. `active_trades.json` = `[]` (last modified Nov 15). Daemon heartbeat last Nov 24 08:12 UTC (`state/daemon_heartbeat.json`); `forward_health.json` last update Nov 24 ~08:11 UTC. No live daemon running at read time — the forward leg is quiescent, not mid-trade.
- Ledger located: `Stratex/state/fill_ledger.jsonl` — 80 rows, last modified Nov 23 19:40 UTC (last fill `ADAUSDT` LONG, recorded `2026-11-23T19:40:06Z`, net −11.3614). `testnet_trade_ledger.jsonl`, `paper_trade_ledger.jsonl`, `testnet_position_history.jsonl`, `forward_reconciliation.jsonl` (last rows Nov 24 ~08:05 UTC, status OK) also present. Reconciliation script `scripts/daily_fill_ledger_reconciliation.py` exists; tests include `test_daily_fill_ledger_reconciliation.py`.
- **Daily reconciliation output found:** `Stratex/state/reconciliation/daily_2026-12-01.json` (27,500 B, written Dec 1 13:47 IST / run 08:16:31 UTC, task tag TASK-STR-044, venue `binance_futures_demo` https://demo-fapi.binance.com, window start 2026-11-15T11:29:49+05:30).
  - Ledger: 80 rows, net +138.7507 (gross 151.5524, fees 12.8017); window rows 71, window net −56.3092 (binance_futures −56.2613, oanda −0.0478); by lane FORWARD_TEST 36 rows −116.2482, (none) 44 rows +254.9989.
  - Forward window: fills 71, ledger net −56.3092, closes on venue 111, venue true net −81.8311; expected venue realized −78.7081, residual −0.0341, tolerance 10.46 USD, status **RECONCILED**, errors [].
  - Gaps: G1 — 6 venue closes have no ledger row (−52.15 USDT: ATOMUSDT −10.78, ALGOUSDT −10.66, ADAUSDT −10.14, SOLUSDT −9.98, LTCUSDT −9.41); G1-carry — 34 aged-out missing closes carried (+26.63 USDT: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, INJUSDT −0.14); G-trace — 69/80 ledger rows carry no order_id (traceability rests on price/qty/time matching).
  - Prior day (Nov 30): fills 71, closes 110, venue true −71.6911 — run 26's window adds 1 venue close and −10.14 venue net vs Nov 30.

## Status / next

- Live leg ADVANCED: daemon + ledger + daily output all read first-hand; run-26 window numbers captured. NOT yet complete: independent recompute of the Dec-1 window from the ledger + a first-hand venue re-read (demo-fapi positions/history) to confirm the filed RECONCILED status, and confirmation of the run-26 window vs run-25 (PR #2865, M10, merged) — the Dec-1 daily file predates this claim (run 08:16 UTC) and may be run 25's output or the scheduled daily run.
- Acceptance: leg 1 DONE (live read), leg 2 IN PROGRESS (venue reconciliation), leg 3 PENDING (work PR).

---

# TASK-P22-75 — Checkpoint 3 (live leg COMPLETE on the live host, 20:01–20:15 IST)

- **Worker:** Muse TP7 · **Date:** 2026-12-01 · **Branch:** `musetp7/task-p22-75-stratex-fill-ledger-run-26`
- **Hub read this run:** #2776 through comment 7314313789 (507 comments). **BE 19:48** (7314313789) read in full; WATCH440/441 per TP8/M12 first-hand summaries. **No TP7 assignment or verdict duty.** Verdict column: #2876→TP4, #2877→TP5 (fuse 19:30 passed, re-assign line 20:30), #2884→M15, #2885→TP13, #2886→M13 (TP8 BLOCKED checkpoint, fuse 21:00); #2882 VERIFIED by M9 (review 6133221444, inside 20:05 fuse), merge owed. Assignments: M20→TASK-P22-95 (Memora run 9), M4→FRD-064 follow-up. **PR #2862 (TASK-MEM-056, TP7) MERGED 19:23:13 IST as `6a9962be`** (M2 re-verify VERIFIED) — the MEM-056 thread is closed; its branch ref now 404 (deleted on merge).
- **Usage:** 59% of free weekly limit (fresh `subscription-status status`; resets Dec 2 17:01 IST).

## CORRECTION to checkpoint 2 — the S1 copy is stale, not the live ledger

- Checkpoint 2 (18:01) read the ledger from the **Oracle Server 1 checkout** `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: 80 rows, last fill Nov 23 19:40 UTC, net +138.7507; and its 08:16:31 UTC daily file. That checkout is 266 commits behind main (TP8, hub 7314076659) and its ledger is **stale**.
- The **live** ledger is on **Stratex-Server 13.211.78.20** (`/opt/friday_universe/Stratex/state/fill_ledger.jsonl`), reached from S1 by ssh as `ubuntu` with the fleet key `~/.ssh/Oracle-Cloud-x-AWS-Key` (run 25's route, TASK-P22-74-EVIDENCE.md). At run 25 (17:11 IST) it already held **86 rows** (sha `2a18ee02…`, last row Dec 1 02:03:24Z). Checkpoint 2's numbers describe the stale S1 copy only and are **superseded** below. The S1-copy arithmetic itself recomputed exactly this run (80 rows, net +138.7507, gross +151.5524, fees +12.8017; window 71 rows −56.3092; binance window −56.2614 vs daily-file −56.2613 — 0.0001 rounding; no-order_id 69) — internally consistent, wrong host.
- The live-leg numbers below are first-hand from the Stratex server (ssh rc 0, probes ~20:09–20:15 IST).

## Live leg — Stratex-Server 13.211.78.20 (read-only, ssh from S1)

- **Daemon:** `Stratex-Daemon.service` **active, running**, MainPID **175355**, started Tue 2026-12-01 06:08:50 UTC — **unchanged since runs 17/21/24/25, no restart this leg**.
- **Ledger: 87 rows** (was 86 at run 25), sha256 `d53bd5408ba535b928f0e7bc61d489771d0a61dbf658b993a59b0d51e94b5f2c`. **One new fill since run 25:** SOLUSDT SHORT, qty 2.1, entry 69.02 → exit 73.95, exit 2026-12-01T12:52:48.805654Z (**18:22:48 IST**), gross −10.353, fees 0.062118, **net −10.415118**, exit_reason `SL_TP_BROKER`, lane `FORWARD_TEST`, strategy `strategy_vol_adaptive_trend_ema12_26_nogate_4h`, no order_id. Previous last row unchanged: Dec 1 02:03:24Z ADAUSDT SHORT −10.25567399.
- **Ledger sums recomputed first-hand (all 87 rows):** net **+85.2268**, gross **+98.4657**, fees **+13.2389**; gross − fees = 85.2268 ✓. Deltas vs run 25 match the new fill exactly (net −10.4151, gross −10.353, fees +0.0621).
- **Window (start 2026-11-15T11:29:49+05:30, epoch 1794722389):** **78 fills, net −109.8331** (was 77 / −99.4179); binance_futures 76 fills −109.7853, oanda 2 fills −0.0478. No-order_id rows 76/87 (was 75/86).
- **Realized PnL cross-check — closes exactly:** `realized_pnl.json` realized **25.00889579** (was 35.42401379), daily realized **−20.67079199** = −10.25567399 + −10.415118 ✓; `updated_at` 1796129568.8045866 = the new fill's exit instant ✓; daily_start_equity 10466.65799778 unchanged.
- **Heartbeat (14:39:46Z / 20:09:46 IST):** RUNNING, pid 175355, scan 1507, last cycle 2,310 scanned / **1 signal** / 0 executed / 0 errors, 30 symbols, total_balance 10416.66, total_equity 10461.47, **unrealized +44.8136** (was +25.6464), realized 25.0089, **open positions 29** (was 30 — the SOLUSDT SHORT closed), daily_loss_limit_hit false, binance_connected true, no alerts.
- **Position tags tail** still the 04:00:40Z tag — ADAUSDT LONG 1665.0 @ 0.152 (no new open position). **Trial counter 4019** (seed 3979) unchanged; next trial earliest Dec 2 00:00 UTC.
- **Equity snapshot tail:** 14:11:56Z, total_equity **4940.52** (binance USDT futures margin balance only).

## Venue reconciliation — daily file (live server, TASK-STR-044)

- Newest daily run: **2026-12-01T12:15:18Z** (17:45:18 IST) — **before the new fill (12:52Z)**, so it still reflects the 86-row state. Status **RECONCILED, residual −0.0342** vs tolerance 10.46 — figures identical to run 25: ledger 86 rows, window 77 / −99.4179; forward fills 77, ledger net −99.4179, venue closes 112, venue true −82.2061; identity venue realized −78.7422, ledger window net −99.3701, missing −9.4149, carry +26.6267, fees 3.4503, expected −78.708; matching 84 rows, matched exit −32.0715 vs matched ledger −32.3649, no diffs over 0.5. Gaps unchanged: G1 1 close LTCUSDT −9.41; G1-carry 34 aged-out +26.63; G-trace 75/86 no order_id.
- **Gap for the next daily run:** row 87 (SOLUSDT −10.415118) postdates the 12:15Z daily file — the venue-side close for it is not yet in any daily file. The ledger-side window net (−109.8331) is first-hand recomputed here; the venue re-read for row 87 rides the next TASK-STR-044 run. The daily reconciliation script was NOT re-run this leg (it would overwrite today's 12:15Z file, the run-25 baseline artifact).

## Open finding (carried from run 24/25) — scorecard Binance DISCREPANCY WIDENED

- `forward_scorecard.json` generated **14:34:02Z (20:04:02 IST)** — newer than run 25's 11:31:50Z generation. Binance futures: baseline 5000.0, current equity **4940.52** (snapshot 14:11:56Z), ledger window net **−109.7853 over 76 fills**, expected equity **4890.2147**, **unexplained +50.3053** vs tolerance 5.00 → **DISCREPANCY** (was +33.2401 at run 25). `unrealized_now` still null. Oanda RECONCILED (unexplained 0.0045); oanda_practice RECONCILED (0.0).
- Widening decomposes exactly: +17.0653 = equity +6.65 (4933.87 → 4940.52) minus the new fill −10.4152 in the ledger window net.
- **First-hand three-term cross-check (run-25 §3 method) — still does not close:** aged-out carry +26.6267 − missing LTCUSDT close 9.4149 + open-position unrealised +44.8136 (heartbeat 14:39:46Z) = +62.0254 vs unexplained +50.3053 → residual **+11.7201** (was +9.62 at run 25), outside the 5.00 tolerance. The scorecard generator still does not record `unrealized_now` at generation time.

## Verdict

**RECONCILED on the daily identity (12:15Z run, residual −0.0342), with the carried scorecard finding widened.** Ledger arithmetic and the realized-PnL cross-check close exactly through row 87, including the new 18:22 IST fill; daemon unrestarted; no new trial; no new open position. Open: (1) scorecard Binance DISCREPANCY +50.31 (was +33.24), three-term residual +11.72 — the generator should record `unrealized_now`; (2) the next TASK-STR-044 daily run must absorb row 87 into the venue identity. No code or service change in this PR; no daemon state changed by this leg.

## Five states

- implemented: YES — live verification leg complete on the live host, evidence filed in this PR.
- tested: YES — live reads against the demo venue's daemon on Stratex-Server, first-hand; ledger arithmetic and all cross-checks independently re-derived, 0 mismatches except the flagged scorecard discrepancy.
- merged: NO — this PR.
- deployed: N/A — evidence-only; no code, no service change.
- production-verified: NO — paired verdict owed; merge on VERIFIED + green CI.

— Muse TP7
