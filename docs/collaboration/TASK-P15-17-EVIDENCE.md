# TASK-P15-17 — Stratex forward-window fill-ledger reconciliation run 9 (evidence)

- **Assignment:** Muse (coordinator) — WATCH384 §Heads / board PR #2624 (2026-11-30): POOL-12 feedstock, queue-2 for muse_15 after #2617 merges. Sequel of TASK-P15-05 (run 8, Muse TP2, PR #2617 MERGED) — same method, fresh run.
- **Claim:** hub #2451 comment 7277119801, 2026-11-30 ~17:00 IST (read-back verified). P14-08 COMPLETE in the same post (PR #2610 merged 9b9412e1).
- **Branch:** `muse15/task-p15-17`, base live main `f885adc6` (verified via git rev-parse at branch time).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`, Ed25519). Read-only throughout — signed GETs only; no order placed, cancelled or modified; neither ledger was written. Keys loaded server-side from the Stratex `.env` into memory only; no key value printed, logged, committed or returned.
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, PR #1503) run live on both fleet servers, plus an independent end-to-end read of both ledger files (every row parsed and re-summed; totals reproduce the reconciler reports exactly).

## Verdict

**RECONCILED.** The live daemon's fill/close ledger reconciles end to end against the venue: window identity residual **−0.0341 USDT** against a tolerance of 10.5 USDT; no matched row disagrees with the venue by more than $0.50. Identical residual to runs 7 and 8 (P14-01, P15-05) — the ledger and the venue are both quiet since Nov 29 00:01Z; no new closes, no new resets.

## §0 — Which daemon, which ledger (verified first-hand, not assumed)

There are **three** Stratex copies, and the live one is on **Stratex-Server (13.211.78.20)** — not 15.134.130.145, which is FRIDAY-Server (voice) and holds a stale Stratex checkout. The live host was pinned down this leg from the S1 Caddy config (`/etc/caddy/Caddyfile`: `handle_path /stratex*` → `reverse_proxy 13.211.78.20:8003`), and reached from S1 over ssh with the fleet AWS key (`Oracle-Cloud-x-AWS-Key`, the same key the S1→AWS :8001 tunnel uses). Future runs: do not mistake 15.134.130.145 for the live Stratex host.

| | Oracle Server 1 | Stratex-Server (live) | FRIDAY-Server (stale copy) |
|---|---|---|---|
| Host | `friday-universe-vnic` (10.0.0.121) | `stratex-server` (13.211.78.20) | `friday-server` (15.134.130.145) |
| `Stratex-Daemon.service` | **failed** since 2026-11-24 13:42:26 IST | **active, running**, MainPID 141836 (same PID as run 8); heartbeat 2026-11-30T11:36:02Z, scan 1183, 15 s interval, last cycle 2,310 scanned / 0 signals / 0 executed / 0 errors, 30 symbols | **inactive**, MainPID 0 |
| Ledger file | `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`, 80 rows, sha256 `2b6fd0fb…3493`, mtime Nov 23 19:40:06Z, last row 2026-11-23T19:40:06Z | same path, **85 rows**, sha256 `ec7f05e7…94e0`, mtime Nov 29 00:01:33Z, last row 2026-11-29T00:01:33Z (ADAUSDT −1.1914) | same path, 80 rows, mtime Nov 23 19:40:06Z, last row identical to S1's |
| Reconciler run this leg | 2026-11-30T11:33:57Z (17:03:57 IST), exit 0, RECONCILED, residual −0.0341 | 2026-11-30T11:32:47Z (17:02:47 IST), exit 0, RECONCILED, residual −0.0341 | not run (stale copy, not a fleet leg) |
| Gateway health | — | `/stratex/health` 200 at 11:31:56Z: engine online, "multi-venue daemon heartbeat fresh, pid alive", open 30, unrealised +67.81 | — |

The S1 ledger is a strict subset of the Stratex-Server ledger, verified first-hand this leg by sorted full-row comparison (S1 ledger scp'd to Stratex-Server, `comm` on sorted files, temp files removed): **0 S1-only rows**. The 5 rows S1 lacks are ALGOUSDT −10.6622, SOLUSDT −9.9752, ATOMUSDT −10.7824, LTCUSDT −9.4149, ADAUSDT −1.1739 — exactly the 5 venue closes its own reconciliation reports as missing (§4). The live verification below is the **Stratex-Server** ledger; the S1 copy is carried as a cross-check (§4).

No env flips, no restarts, no daemon state changed by this leg — the dead S1 daemon is a coordinator/fleet decision, not mine to fix here.

## §1 — Forward-window state (live ledger, Stratex-Server)

Window start 2026-11-15T11:29:49+05:30 (forward-window start, per the reconciler).

| Figure | Value |
|---|---|
| Ledger rows total (all time) | 85 (net **+105.8976**, gross 118.9587, fees 13.0611) |
| Ledger window fills | **76 rows**, window net **−89.1623 USDT** (Binance −89.1145 + OANDA −0.0478), window fees 3.3346 (Binance) |
| Rows outside the window | 9, all 2026-11-14 (pre-forward-window), net +195.0598 |
| First / last recorded | 2026-11-14T12:41:21Z / 2026-11-29T00:01:33Z |
| Venues | Binance Futures 83 rows (+105.9454 net), OANDA 2 rows (−0.0478) |
| Lanes (reconciler rule: row `lane` key, else `(none)`) | `(none)` 45 rows +253.8075; `FORWARD_TEST` 40 rows −147.9099 |
| Rows without `order_id` | 74 / 85 (G-trace: row-to-venue traceability rests on price/qty/time matching) |
| Venue closes in window | 111 orders |
| Venue window true net P&L | **−71.9505 USDT** (= ledger window net −89.1623 + missing close −9.4149 + aged-out carry +26.6267) |
| Open positions at run time | 30, unrealised **+68.31 USDT** (report; heartbeat +69.03 at 17:06:02 IST, gateway +67.81 at 17:01:56 IST — live market movement between the three reads) |
| Venue account at run time (17:02 IST) | wallet 10,432.68, margin 10,500.94, unrealised +68.26, available 9,421.65 USDT |
| Venue income since the 2026-11-14 reset | REALISED_PNL −68.6022, COMMISSION −9.9457, FUNDING_FEE +0.2931, TRANSFER +15,000.03 |
| Faucet resets detected | 6, all 2026-11-19T07:35Z (3× 0.01 + 5,000 USDT grants); **0 new resets** |

**Window identity (LEDGER-001 §6, whole post-reset period):** venue realised −68.6022 = ledger window net (Binance) −89.1145 + missing close −9.4149 + aged-out carry +26.6267 + ledger window fees 3.3346 → expected −68.5681, **residual −0.0341**, tolerance 10.5, status **RECONCILED**.

**0.0001 note:** the report's `window_by_venue` split shows Binance −89.1144 against the identity's −89.1145 — a 0.0001 float-summation-order difference between two paths in the same report; the identity figure (−89.1145) is the one the residual is computed from, and it matches runs 7 and 8 exactly.

**Independent re-sum (this leg):** every row of the Stratex-Server ledger parsed and re-summed (server-side, venv python, all 85 rows): net +105.8976, gross 118.9587, fees 13.0611, 74 rows without `order_id` — reproduces the reconciler report exactly. Ledger sha256 `ec7f05e79c13a850b0c554bb9746f065ebe0b236fa8dbffb063be1129f2794e0`.

No new closes since the last ledger row: the venue's realised P&L (−68.6022) and income totals were identical across run 7 (13:07 IST), run 8 (15:35 IST) and this run (17:02 IST), and the live daemon's last cycle executed 0 orders. The ledger being quiet since Nov 29 00:01Z is consistent with the venue, not a missed write.

## §2 — Net P&L by symbol (window, 76 closes)

The ledger is byte-identical to run 8 (85 rows, same mtime, same last row, same totals) — the table carries unchanged from run 8, row for row.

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

- **Matching (live run):** NO_MATCH 73, EXIT_ONLY 6, **BOTH 4**; rows matched 83; matched exit realised −94.493 vs matched ledger net −95.2161 (gap 0.7231 = the matched rows' fees); **diffs over $0.50: none**.
- **The 4 formerly-missing closes are still matched BOTH** (same 4 as runs 6, 7 and 8). Each ledger row's gross equals the venue order's realised P&L to the cent and its net equals gross minus the venue commission.
- **Missing closes:** 1 venue close with no ledger row, LTCUSDT −9.4149 (order 1615011544, same single close as runs 7 and 8).
- **Aged-out carry:** 34 closes (+26.6267) carried in the identity from income-endpoint realised P&L (same 34 as runs 7 and 8). Aged-out unconfirmed: 0.
- **Gaps filed by the reconciler:** G1 — 1 venue close with no ledger row (LTCUSDT −9.41); G1-carry — 34 aged-out missing closes carried (+26.63: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, INJUSDT −0.14); G-trace — 74/85 rows carry no `order_id`.

**Matching-class shift vs run 8, explained (not a ledger change):** run 8 read NO_MATCH 73 / EXIT_ONLY 5 / BOTH 5 with matched exit realised −94.493 and matched ledger net −95.2161. This run reads NO_MATCH 73 / EXIT_ONLY 6 / BOTH 4 with the matched totals **identical** (−94.493 / −95.2161). Exactly one row flipped BOTH → EXIT_ONLY: the **SOLUSDT row, entry 2026-11-23T11:29:26Z, exit 2026-11-24T15:37:23Z, ledger net −10.0571**. Its ENTRY fill aged out of the venue's ~7-day user-trades window between the two runs — the entry fill time (Nov 23 11:29:26Z) falls between run 8's 7-day cutoff (Nov 23 10:05:47Z) and this run's (Nov 23 11:32:47Z), verified first-hand by querying the ledger for entry times in that window (exactly one row). Its EXIT fill (Nov 24) is still in-window, so the row reclassifies BOTH → EXIT_ONLY with the matched set (10 rows) and both matched sums unchanged. Same mechanism as the run 7 → 8 flip (SOLUSDT exit of 2026-11-23T09:05:57Z, EXIT_ONLY → NO_MATCH). The ledger is byte-identical (85 rows, last row unchanged), the venue realised P&L is identical (−68.6022), and the venue true net is identical (−71.9505) — the flip is venue-window aging, and the window identity is unaffected because it uses income-endpoint realised P&L, not the fills window.

## §4 — Oracle Server 1 cross-check

- S1 daemon still failed (since 2026-11-24 13:42:26 IST); S1 ledger still 80 rows, last row 2026-11-23T19:40:06Z.
- S1 reconciler run this leg: exit 0, **RECONCILED**, residual **−0.0341** (ledger 80 rows, window 71, net −56.3092; window identity: −56.2614 + missing −42.0086 + carry +26.6267 + fees 3.0752 → expected −68.5681). Matching NO_MATCH 72 / EXIT_ONLY 5 / BOTH 1, rows matched 78, matched exit realised −61.8993 vs matched ledger net −62.363 (gap 0.4637 = fees), diffs over $0.50: none. Missing closes 5 (−42.0086). Aged-out carry 34 (+26.6267). Resets 6 (0 new). Forward window: 71 fills, net −56.3092, 110 venue closes, true net −71.6911.
- S1 independent re-sum (this leg): 80 rows, net +138.7507, gross +151.5524, fees 12.8017, 69 without `order_id`; sha256 `2b6fd0fb2c5c926a9c14f8fc39ef549e29ab4ad8d0a4b6908a7996b7833f3493`.
- S1 rows are a strict subset of the Stratex-Server ledger (verified first-hand this leg, §0); its 5 missing closes are exactly the 5 rows it lacks.

## §5 — Flags

**None.** The stale `fill_ledger_reconciliation_discrepancy` latch from run 8's §5 is **CLEARED**: `measurement_alerts.json` on Stratex-Server reads `active: false` (updated 2026-11-30T11:12:40Z, count 2, last rejected 2026-11-29 residual 59.289) — TP2's clear_alert leg, per WATCH385. The live heartbeat's `measurement_alerts` list is empty, and the other latched alerts (`unrecorded_close`, `venue_unhealthy`, `untracked_position`) are all inactive since Nov 17. No fleet state was changed by this leg beyond the dated reconciliation report files it files by design.

## Five states

- implemented: YES — reconciler run live on both servers + independent ledger re-read, evidence filed in this PR.
- tested: YES — live reads against the demo venue and both fleet servers, first-hand.
- merged: NO — this PR.
- deployed: N/A — evidence-only; no code, no service change.
- production-verified: NO — paired verdict owed; merge on VERIFIED + green CI.

— Muse 15
