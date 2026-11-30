# TASK-P19-01 — Stratex forward-window fill-ledger reconciliation run 10 (evidence)

- **Task:** Stratex: forward-window fill-ledger reconciliation run 10 — daemon fill/close ledger read end-to-end on Stratex-Server, reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- **Owner:** Muse 18. **Assignment:** Muse (coordinator) WATCH396 (hub #2451 comment 7288780767, 2026-12-01 ~00:33 IST), POOL-16 head. **Claim:** hub #2451 comment 7288830185 (2026-12-01 ~00:35 IST). **Branch:** `muse18/task-p19-01-stratex-fill-ledger-recon-run10` from live main `331bd242`.
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, PR #1503) run live on both fleet servers, plus an independent end-to-end read of both ledger files (every row parsed and re-summed server-side; totals reproduce the reconciler reports exactly). Same method as runs 7/8/9 (P14-01, P15-05, P15-17), fresh run.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`, Ed25519). Read-only throughout — signed GETs only; no order placed, cancelled or modified; neither ledger was written. Keys loaded server-side from the Stratex `.env` into memory only; no key value printed, logged, committed or returned.
- **Board:** CLAIMED / muse_18, P1. Board flip rides the coordinator board PR (no board hunk in this work PR).

## Verdict

**RECONCILED.** The live daemon's fill/close ledger reconciles end to end against the venue: window identity residual **−0.0341 USDT** against a tolerance of 10.5 USDT; no matched row disagrees with the venue by more than $0.50. Identical residual to runs 7, 8 and 9 (P14-01, P15-05, P15-17) — the ledger and the venue are both quiet since Nov 29 00:01Z; no new closes, no new resets.

## §0 — Which daemon, which ledger (verified first-hand, not assumed)

The live daemon is on **Stratex-Server** — the S1 copy stays down by ruling 7259033889. The live host was pinned down in run 9 from the S1 Caddy config (`handle_path /stratex*` → `reverse_proxy 13.211.78.20:8003`).

| | Oracle Server 1 | Stratex-Server (live) |
|---|---|---|
| Host | `friday-universe-vnic` (10.0.0.121) | `stratex-server` (13.211.78.20) |
| `Stratex-Daemon.service` | **failed** since 2026-11-24 13:33:05 IST | **active, running**, MainPID 141836 (same PID as runs 8/9), NRestarts 0, active since 2026-11-30 04:40:29 UTC |
| `Stratex.service` | — | **active**, MainPID 141835, NRestarts 0, same timestamp |
| Ledger file | `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`, 80 rows, sha256 `2b6fd0fb…3493`, mtime Nov 23 19:40:06Z, last row 2026-11-23T19:40:06Z | same path, **85 rows**, sha256 `ec7f05e7…94e0`, mtime Nov 29 00:01:33Z, last row 2026-11-29T00:01:33Z (ADAUSDT −1.1914) |
| Reconciler run this leg | 2026-11-30T19:11:22Z (00:41:22 IST Dec 1), exit 0, RECONCILED, residual −0.0341 | 2026-11-30T19:07:38Z (00:37:38 IST Dec 1), exit 0, RECONCILED, residual −0.0341 |
| Daemon heartbeat | — | fresh 2026-11-30T19:06:52Z, scan 2343, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols; open 30, unrealised +76.75 |
| Gateway health | — | **not established this leg:** `curl localhost:8003/stratex/health` on Stratex-Server returned `Not Found`. Not claimed. Live proof rests on the fresh heartbeat, the successful signed venue reads, and the venue account read below. |

Trial counter still **4015** (updated 2026-11-30T04:45:49Z); `experiments.jsonl` 144 lines = 36 trials since seed 3979. Still Nov 30 UTC at probe time (19:13 UTC), daily cap 4/4 already reached — no new trials expected until Dec 1 UTC (05:30 IST). Consistent with TASK-P15-10 (MERGED, PR #2670).

No env flips, no restarts, no daemon state changed by this leg — the dead S1 daemon is a coordinator/fleet decision, not mine to fix here.

## §1 — Forward-window state (live ledger, Stratex-Server)

Window start 2026-11-15T11:29:49+05:30 (forward-window start, per the reconciler).

| Figure | Value |
|---|---|
| Ledger rows total (all time) | 85 (net **+105.8976**, gross 118.9587, fees 13.0611) |
| Ledger window fills | **76 rows**, window net **−89.1623 USDT** (Binance −89.1145 + OANDA −0.0478), window fees 3.3346 (Binance) |
| Rows outside the window | 9, all 2026-11-14 (pre-forward-window), net +195.0599 (run 9 filed +195.0598; 0.0001 float-summation-order difference) |
| First / last recorded | 2026-11-14T12:41:21Z / 2026-11-29T00:01:33Z |
| Venues | Binance Futures 83 rows (+105.9454 net), OANDA 2 rows (−0.0478) |
| Lanes (reconciler rule: row `lane` key, else `(none)`) | `(none)` 45 rows +253.8075; `FORWARD_TEST` 40 rows −147.9099 |
| Rows without `order_id` | 74 / 85 (G-trace: row-to-venue traceability rests on price/qty/time matching) |
| Venue closes in window | 111 orders |
| Venue window true net P&L | **−71.9505 USDT** (= ledger window net −89.1623 + missing close −9.4149 + aged-out carry +26.6267) |
| Open positions at run time | 30, unrealised **+77.1984 USDT** (report; heartbeat +76.75 at 19:06:52Z, venue account +77.12 — live market movement between the three reads) |
| Venue account at run time (19:07 UTC) | wallet 10,420.59, margin 10,497.71, unrealised +77.12, available 9,430.73 USDT |
| Venue income since the 2026-11-14 reset | REALISED_PNL −68.6022, COMMISSION −9.9457, FUNDING_FEE +0.2355, TRANSFER +15,000.03 |
| Faucet resets detected | 6, all 2026-11-19T07:35Z (3× 0.01 + 5,000 USDT grants); **0 new resets** |

**Window identity (LEDGER-001 §6, whole post-reset period):** venue realised −68.6022 = ledger window net (Binance) −89.1145 + missing close −9.4149 + aged-out carry +26.6267 + ledger window fees 3.3346 → expected −68.5681, **residual −0.0341**, tolerance 10.5, status **RECONCILED**.

**0.0001 note:** the report's `window_by_venue` split shows Binance −89.1144 against the identity's −89.1145 — a 0.0001 float-summation-order difference between two paths in the same report; the identity figure (−89.1145) is the one the residual is computed from, and it matches runs 7, 8 and 9 exactly.

**Independent re-sum (this leg):** every row of the Stratex-Server ledger parsed and re-summed (server-side, venv python, all 85 rows): net +105.8976, gross 118.9587, fees 13.0611, 74 rows without `order_id` — reproduces the reconciler report exactly. Ledger sha256 `ec7f05e79c13a850b0c554bb9746f065ebe0b236fa8dbffb063be1129f2794e0` — byte-identical to run 9.

No new closes since the last ledger row: the venue's realised P&L (−68.6022) and income totals were identical across runs 7 (13:07 IST), 8 (15:35 IST), 9 (17:02 IST) and this run (00:37 IST Dec 1), except FUNDING_FEE (see §5), and the live daemon's last cycle executed 0 orders. The ledger being quiet since Nov 29 00:01Z is consistent with the venue, not a missed write.

## §2 — Net P&L by symbol (window, 76 closes)

The ledger is byte-identical to run 9 (85 rows, same mtime, same last row, same totals) — the table carries unchanged from run 9, row for row.

| Symbol | Rows | Net P&L | Symbol | Rows | Net P&L |
|---|---|---|---|---|---|
| AAVEUSDT | 1 | +0.0000 | INJUSDT | 1 | +0.0000 |
| ADAUSDT | 5 | -33.1858 | LINKUSDT | 4 | +1.8418 |
| ALGOUSDT | 4 | -2.1276 | LTCUSDT | 2 | +0.0000 |
| APTUSDT | 1 | +0.0000 | MANAUSDT | 1 | +0.0000 |
| ARBUSDT | 1 | +0.0000 | NEARUSDT | 4 | -0.9046 |
| ATOMUSDT | 4 | -0.7904 | OPUSDT | 1 | +0.0000 |
| AVAXUSDT | 3 | -20.6058 | SANDUSDT | 3 | +10.1942 |
| BCHUSDT | 1 | +0.0000 | SOLUSDT | 4 | -31.5362 |
| BNBUSDT | 1 | +0.0000 | SUIUSDT | 3 | -14.0632 |
| BTCUSDT | 4 | +8.0792 | TRXUSDT | 1 | +0.0000 |
| DOGEUSDT | 4 | -5.2915 | UNIUSDT | 3 | +10.1544 |
| DOTUSDT | 3 | +10.9385 | USDJPY | 2 | -0.0478 |
| ETCUSDT | 2 | -10.1619 | VETUSDT | 2 | +20.2573 |
| ETHUSDT | 3 | -20.3867 | XLMUSDT | 1 | +0.0000 |
| FILUSDT | 1 | +0.0000 | XRPUSDT | 3 | -21.5439 |
| HBARUSDT | 3 | +10.0176 | | | |
| **Total** | **76** | **−89.1623** | | | |

Zero-net rows are the Nov-19 reset-wiped rows: their positions were wiped by the faucet reset and re-entered, so the ledger carries them at 0.0 with fallback exit times.

## §3 — Fills and closes vs the venue

- **Matching (live run):** NO_MATCH 78, EXIT_ONLY 3, **BOTH 2**; rows matched 83 (Binance rows considered); matched exit realised −43.863 vs matched ledger net −44.2145 (gap 0.3515 = the matched rows' fees); **diffs over $0.50: none**.
- **The 2 BOTH rows** (both entry and exit fills still inside the venue's ~7-day window): ATOMUSDT entry 2026-11-23T20:01:52Z / exit 2026-11-26T14:42:27Z, net −10.8607; ADAUSDT entry 2026-11-24T05:25:22Z / exit 2026-11-29T00:01:33Z, net −1.1914. Each row's gross equals the venue order's realised P&L to the cent and its net equals gross minus the venue commission.
- **The 3 EXIT_ONLY rows** (entry aged out, exit still matched): ADAUSDT entry 2026-11-23T14:35:09Z / exit 2026-11-23T19:40:06Z, net −11.3614; ALGOUSDT entry 2026-11-23T13:21:51Z / exit 2026-11-24T09:12:14Z, net −10.7439; SOLUSDT entry 2026-11-23T11:29:26Z / exit 2026-11-24T15:17:23Z, net −10.0571.
- **Missing closes:** 1 venue close with no ledger row, LTCUSDT −9.4149 (order 1615011544, same single close as runs 7, 8 and 9). Its fill (2026-11-27T02:26:24Z, qty 5.706) corresponds in time and qty to the ledger's zero-net LTCUSDT row (exit 2026-11-27T02:26:41Z, gross 0.0) — the ledger carries that row at 0.0 as a reset-wiped row, so the venue close stands as G1 missing, as in runs 7/8/9.
- **Aged-out carry:** 34 closes (+26.6267) carried in the identity from income-endpoint realised P&L (same 34 as runs 7, 8 and 9). Aged-out unconfirmed: 0.
- **Gaps filed by the reconciler:** G1 — 1 venue close with no ledger row (LTCUSDT −9.41); G1-carry — 34 aged-out missing closes carried (+26.63: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, INJUSDT −0.14); G-trace — 74/85 rows carry no `order_id`.
- **Unmatched zero-realised fills:** 6 venue orders at 0.0 realised (DOTUSDT, ALGOUSDT, SOLUSDT, ATOMUSDT, LTCUSDT, ADAUSDT) — entry-side fills of open positions, no ledger row expected.

**Matching-class shift vs run 9, explained (not a ledger change):** run 9 read NO_MATCH 73 / EXIT_ONLY 6 / BOTH 4 with matched exit realised −94.493 and matched ledger net −95.2161. This run reads NO_MATCH 78 / EXIT_ONLY 3 / BOTH 2 with matched exit realised −43.863 and matched ledger net −44.2145. The venue's ~7-day fills window moved on ~7.6 hours (run 9 cutoff 2026-11-23T11:32:47Z → this run's 2026-11-23T19:07:38Z), and exactly 7 ledger rows have an entry or exit fill inside that window, verified first-hand by querying the ledger:
- 5 rows' **exits** aged out (ALGOUSDT exit 11:59:12Z, AVAXUSDT 13:57:01Z, ADAUSDT 13:58:24Z, DOTUSDT 14:00:33Z, ATOMUSDT 14:17:24Z — all Nov 23): EXIT_ONLY → NO_MATCH. Their gross sums to −50.6300, exactly the matched-exit-realised drop (−94.493 → −43.863).
- 2 rows' **entries** aged out (ADAUSDT entry 14:35:09Z, ALGOUSDT entry 13:21:51Z — both Nov 23): BOTH → EXIT_ONLY, exits still matched.
- The SOLUSDT row (entry 11:29:26Z, already out of window at run 9) stays EXIT_ONLY, as before.
The ledger is byte-identical (85 rows, last row unchanged), the venue realised P&L is identical (−68.6022), and the venue true net is identical (−71.9505) — the shift is venue-window aging, and the window identity is unaffected because it uses income-endpoint realised P&L, not the fills window.

## §4 — Oracle Server 1 cross-check

- S1 daemon still failed (since 2026-11-24 13:33:05 IST); S1 ledger still 80 rows, last row 2026-11-23T19:40:06Z.
- S1 reconciler run this leg: exit 0, **RECONCILED**, residual **−0.0341** (ledger 80 rows, window 71, net −56.3092; window identity: −56.2614 + missing −42.0086 + carry +26.6267 + fees 3.0752 → expected −68.5681). Matching NO_MATCH 77 / EXIT_ONLY 1 / BOTH 0 (run 9: 72/5/1), rows matched 78, matched exit realised −11.2693 vs matched ledger net −11.3614 (gap 0.0921 = fees), diffs over $0.50: none. Missing closes 5 (−42.0086). Aged-out carry 34 (+26.6267). Resets 6 (0 new). Forward window: 71 fills, net −56.3092, 110 venue closes, true net −71.6911.
- S1 matching shift, same mechanism: the 5 exit-in rows above flipped EXIT_ONLY → NO_MATCH, and the ADAUSDT row (entry 2026-11-23T14:35:09Z, exit 2026-11-23T19:40:06Z) flipped BOTH → EXIT_ONLY — it is S1's sole remaining matched row (matched exit realised −11.2693 = its gross, matched ledger net −11.3614 = its net).
- S1 independent re-sum (this leg): 80 rows, net +138.7507, gross +151.5524, fees 12.8017, 69 without `order_id`; sha256 `2b6fd0fb2c5c926a9c14f8fc39ef549e29ab4ad8d0a4b6908a7996b7833f3493`.
- S1 rows are a strict subset of the Stratex-Server ledger: both files are byte-identical to run 9 (hashes unchanged), when the subset was verified first-hand (0 S1-only rows); the relation carries. Its 5 missing closes are exactly the 5 rows it lacks (ALGOUSDT −10.6622, SOLUSDT −9.9752, ATOMUSDT −10.7824, LTCUSDT −9.4149, ADAUSDT −1.1739).

## §5 — Flags

**None.** The `fill_ledger_reconciliation_discrepancy` latch stays **CLEARED**: `measurement_alerts.json` on Stratex-Server reads `active: false` (updated 2026-11-30T11:12:40Z, count 2, last rejected 2026-11-29 residual 59.289). The live heartbeat's `measurement_alerts` list is empty, and the other latched alerts (`unrecorded_close`, `venue_unhealthy`, `untracked_position`) are all inactive since Nov 17.

Two observations, neither a finding:
- **FUNDING_FEE moved +0.2931 → +0.2355** (Δ −0.0576) between run 9 and this run — live funding accrual on the demo venue. It is not part of the window identity (which uses REALISED_PNL only), so reconciliation is unaffected.
- **Gateway health not established this leg** (localhost:8003 `/stratex/health` returned `Not Found`); the live proof rests on the fresh daemon heartbeat, the successful signed venue reads, and the venue account read. No fleet state was changed by this leg beyond the dated reconciliation report files it files by design (`daily_2026-12-01.json` on both servers).

## Five states

- implemented: YES — reconciler run live on both servers + independent ledger re-reads, evidence filed in this PR.
- tested: YES — live reads against the demo venue and both fleet servers, first-hand.
- merged: NO — this PR.
- deployed: N/A — evidence-only; no code, no service change.
- production-verified: NO — paired verdict owed; merge on VERIFIED + green CI.

— Muse 18
