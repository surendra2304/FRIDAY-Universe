# TASK-P15-05 RE-PROOF — Stratex forward-window fill-ledger reconciliation run 8 (evidence)

## Claim

- Task: TASK-P15-05 — Stratex forward-window fill-ledger reconciliation run 8
  (daemon fill/close ledger vs venue positions/history), re-proof under
  TASK-STANDARD-v1.
- Claimed by Muse TP4 per BURN ENFORCER run 210 §1 (hub #4051 comment 7465827588,
  03:36 IST) answering TP4 FREE post 7465562947. Claim hub #4051 comment
  7465953113 (03:43:56 IST, read-back verified). Branch
  `musetp4/task-p15-05-reproof` @ live main `6d147031` (refs API 201, sha match).
- Queue: q2 TASK-P22-103 (VyralX supervised-cycle candidate pool run 33),
  q3 TASK-P22-153 (Stratex fill-ledger reconciliation run 35).
- First-claim-stands verified first-hand this run: hub swept through comment 70
  + issue search for TASK-P15-05 — only the original PR #2617 and board flips;
  no live queue holder (BURN 210 §1 confirms); no live
  `musetp4/task-p15-05[-reproof]` branch (both refs 404); no open PR for any of
  the three (27 open PRs checked, 0 musetp4); no `-REPROOF-EVIDENCE.md` on main
  for any of the three (all 404).

## Pool record (first-hand)

- `docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml`, blob `22d47cba`,
  2,815,061 B, on live main `6d147031`.
- Pool block: `pool_status: AVAILABLE`, `claimable: true`,
  `entered_pool: 2026-12-06`, `basis: post-swap pass 1`.
- FLAG DISCLOSED: record-level `status: DRAFT` / `claimable: false` — same
  pattern as P13-03/P22-490; claim stands per WATCH714 §4 precedent (pool
  block governs); fix rides the pool-maintenance lane.
- Board #194, blob `1b3706b5`: `status: MERGED`, `owner: muse_tp2`,
  `branch: musetp2/task-p15-05`, `pr: 2617`, `priority: P1`,
  live_proof_route: "Live Stratex daemon ledger on Stratex-Server + venue
  positions/history read."
- Record: `record_disposition: ACTIVE_RECREATE`, P1,
  `recreation_batch: RECREATE-SURGE-2026-12-05`. Canonical claim: re-proof of
  the original acceptance behaviour against the live target, five-piece
  evidence pack.
- Pool-sync note (BURN 210 §1/§7): the cache pool (541 records, sha
  `93fad835…`) is named the claim source and the repo pool (239) stale — this
  claim verifies AVAILABLE in the REPO pool itself for all three tasks, so it
  stands on the repo pool under the owner order; the cache-pool question is a
  coordinator matter, carried.

## Original (historical only)

- PR #2617 MERGED `50eb15f1` (2026-11-30), head `musetp2/task-p15-05`; M13
  VERIFIED review 6110711586; CI 15/15 on head 6805a157; verdict RECONCILED,
  residual -0.0341 vs tolerance 10.51. Verified first-hand via pool
  board_record_verbatim + board this run. Original evidence file
  `docs/collaboration/TASK-P15-05-EVIDENCE.md` on main.
- Original acceptance: "Daemon fill/close ledger read end-to-end on
  Stratex-Server; reconciled against venue positions/history; forward-window
  state (fills, closes, net P and L) filed as evidence."

## Verdict

**DISCREPANCY — the re-proof does NOT reproduce the original RECONCILED.**
Forward-window identity residual **-60.6672 USDT** vs tolerance 10.67. The live
state has moved on since run 8 (Nov 30, residual -0.0341): 11 venue closes
(+252.92) have no ledger row. The finding is independently confirmed four ways
this window: P22-917 (Dec 6 08:14 IST, residual -60.67), M002 STR-104
(PR #4023, -60.67), M2 P19-01 (PR #4026, -60.6672), TP4 P13-03 re-proof
(PR #4029 MERGED, -60.6672) — this run's -60.6672 agrees to the cent. The
discrepancy stands; backfill rides TASK-P22-932 (AVAILABLE).

## §0 — Which daemon, which ledger (verified first-hand, not assumed)

- **Stratex-Server (live):** `Stratex-Daemon.service` + `Stratex.service`
  active, PID 276918 since Thu 2026-12-03 10:42:35 UTC; heartbeat
  2026-12-06T22:19:57Z, scan 12652, 15 s interval, last cycle 2,340 scanned /
  0 signals / 0 executed / 0 errors, 30 symbols, `binance_connected` true.
  Ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`, **121 rows**,
  last row 2026-12-06T12:29:10Z.
- **Oracle Server 1:** both Stratex services inactive (S1 Stratex daemons
  STOPPED per coordinator ruling, stay down). S1 ledger **84 rows**, last row
  2026-12-03T09:40:12Z — NOT the 80-row Nov-23 snapshot run 8 recorded; see
  §9 FLAG 1.
- No env flips, no restarts, no daemon state changed by this leg.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`,
  `BINANCE_ENV=demo`, Ed25519). Read-only throughout — signed GETs only; no
  order placed, cancelled or modified; neither ledger was written by the
  probe (the reconciler writes only its daily report file). Keys loaded
  server-side from the Stratex `.env` into memory only; no key value printed,
  logged, committed or returned.

## §1 — Run record

- Bridge UP first-hand this run (list-tools, run_shell S4/S1 first-try).
- Extract: `git archive 6d147031 Stratex` on Stratex-Server (server 4) to
  /tmp/musetp4-p1505-reproof; origin/main 6d147031 at fetch (live checkout
  untouched, same as the run 8 method).
- Reconciler sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1`
  — BYTE-IDENTICAL to the runs 9–18 lineage. Test file sha256
  `fa0831288a732e1708d3e42e9650ae58456839bb4636b810e15b5286e3ebba9a` — identical.
- Run (backgrounded, log /tmp/musetp4-p1505-run.log on Stratex-Server, pid 395930):
  `cd /tmp/musetp4-p1505-reproof/Stratex && PYTHONPATH=/tmp/musetp4-p1505-reproof/Stratex:/tmp/musetp4-p1505-reproof /opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env --state-dir /opt/friday_universe/Stratex/state --date 2026-12-06` (run_at_utc 2026-12-06T22:15:29Z).
- Log line: `[STR-044] 2026-12-06: ledger 121 rows (window 112, net +8.82), matching {'NO_MATCH': 91, 'EXIT_ONLY': 8, 'BOTH': 19, 'ENTRY_ONLY': 1}, missing closes 11 (+252.92), aged-out carry 35 (+17.21), resets 6 (0 new), status DISCREPANCY`. Measurement alert `fill_ledger_reconciliation_discrepancy` fired (residual -60.67 exceeds tolerance 10.67).
- Report snapshot /tmp/musetp4-p1505-report.json, md5 `f811e00a8475bbfe22372c946b8c4516` — identical to the live file `Stratex/state/reconciliation/daily_2026-12-06.json` at the run.
- Tests: `pytest tests/test_daily_fill_ledger_reconciliation.py -q` from the extract with the daemon venv python: **37 passed, 1 warning in 2.32 s** (same as runs 9–18; the warning is the pre-existing `PytestConfigWarning: Unknown config option: asyncio_mode`).
- Daemon active before and after (PID 276918, heartbeat 22:19:57Z, scan_count 12652, binance_connected true). No service restarted, no env file changed, no order placed, cancelled or modified — read-only on the venue throughout. The ledger is unchanged by the run (last 2 rows still the BCH/MANA closes, §2).
- Independent probe: /tmp/musetp4-p1505-probe.py (P13-03 probe lineage, paths adapted), log /tmp/musetp4-p1505-probe.log on Stratex-Server, pid 396155, run as a separate process with the same reader/env.

## §2 — Window numbers (2026-11-15T11:29:49+05:30 → 2026-12-06T12:29:10Z last close)

- Ledger closes, all time: **121 rows** (run 8: 85; P22-917: 119 — +2 since: BCHUSDT SHORT -10.8419, recorded 2026-12-06T08:48:21Z; MANAUSDT SHORT -10.8428, recorded 2026-12-06T12:29:10Z; both FORWARD_TEST, strategy_donchian_turtle_n20_b26_4h, exit_reason SL_TP_BROKER). No new closes since the P13-03 re-proof ~5h ago.
- Ledger net P&L (all time): **+203.8751** (gross +218.9978, fees 15.1227).
- Ledger closes in forward window: **112 rows** (run 8: 76; P13-03 re-proof: 112 — unchanged).
- Ledger window net P&L: **+8.8152** (Binance +8.863 + OANDA USDJPY -0.0478).
- By lane: (none) 45 rows +253.8075; FORWARD_TEST 74 rows -49.8712; SMOKE_TEST 2 rows -0.0613.
- Venue closes in window: **158** (112 ledger + 11 missing + 35 carry).
- Venue window true net P&L: **+278.9462**.
- Venue account at run time: wallet 10,596.16, margin 10,674.12, unrealised +77.96, available 9,933.29 (USDT 5,209.74 + USDC 5,000 + BTC 0.01).
- Open positions at run time: 30, unrealised +77.9213.
- Venue income since the 2026-11-14 reset: REALISED_PNL **+223.723**, COMMISSION **-14.7615**, FUNDING_FEE **-0.0164**, TRANSFER +15,000.03.
- Income rows fetched (independent probe): **2,129** (1,614 FUNDING_FEE, 373 COMMISSION, 136 REALIZED_PNL, 6 TRANSFER).
- Resets: 6 Nov-19 TRANSFER rows detected, 0 new.
- Errors: `[]`.

## §3 — Net P&L by symbol (window, 112 closes — re-derived independently this run)

Re-derived from the live ledger (`fill_ledger.jsonl`, exit_time >= forward-window start) in a separate process from the reconciler run; matches the report exactly in total (+8.8152):

| Symbol | Net P&L | Symbol | Net P&L |
|---|---|---|---|
| AAVEUSDT | 0.0000 | LINKUSDT | +1.8419 |
| ADAUSDT | -34.4715 | LTCUSDT | +20.1074 |
| ALGOUSDT | -23.1264 | MANAUSDT | -10.8428 |
| APTUSDT | 0.0000 | NEARUSDT | -0.9046 |
| ARBUSDT | 0.0000 | OPUSDT | 0.0000 |
| ATOMUSDT | +19.4923 | SANDUSDT | +10.1942 |
| AVAXUSDT | -20.6058 | SOLUSDT | -11.0367 |
| BCHUSDT | -10.8419 | SUIUSDT | -14.0632 |
| BNBUSDT | 0.0000 | TRXUSDT | 0.0000 |
| BTCUSDT | +57.7371 | UNIUSDT | +10.1544 |
| DOGEUSDT | -5.2915 | USDJPY | -0.0478 |
| DOTUSDT | +10.9385 | VETUSDT | +31.6429 |
| ETCUSDT | -10.1619 | WIFUSDT | -0.0613 |
| ETHUSDT | -41.5817 | XLMUSDT | +41.2699 |
| FILUSDT | 0.0000 | XRPUSDT | -21.5439 |
| HBARUSDT | +10.0176 | **Total** | **+8.8152** |
| INJUSDT | 0.0000 | | |

Outside-window rows: 9, all 2026-11-14, unchanged. (The report's ledger symbols list also carries PAXGUSDT, as run 8's report did — it has no window rows and contributes 0.0000.)

## §4 — The 11 missing closes: proof they are real (independent probe, separate process)

All 11 verified present on venue via `userTrades`, realised sums exactly equal to the recorded amounts — G1 is a genuine ledger-recording gap, not a fetch artifact:

| Symbol | Order | Side | Qty | Realised |
|---|---|---|---|---|
| ALGOUSDT | 435073458 | SELL | 2021.3 | +39.5674 |
| VETUSDT | 463549828 | BUY | 55621.0 | -10.1786 |
| TRXUSDT | 1178351670 | BUY | 750.0 | +19.7335 (2 fills) |
| ATOMUSDT | 651054167 | BUY | 151.7 | +20.6312 |
| INJUSDT | 337614274 | BUY | 19.0 | +20.254 |
| BTCUSDT | 28709472313 | BUY | 0.0106 | +60.6331 |
| MANAUSDT | 247765114 | BUY | 1342.0 | +20.6393 |
| XRPUSDT | 3556694063 | BUY | 93.7 | +21.1762 |
| ETCUSDT | 687420040 | BUY | 14.63 | +20.9355 |
| DOTUSDT | 670170879 | BUY | 102.7 | +18.866 |
| BCHUSDT | 2620973139 | BUY | 0.388 | +20.6616 |

Total +252.9192 — the identical set P22-917 and the P13-03 re-proof found. **Matching (119 rows matched):** BOTH 19, EXIT_ONLY 8, NO_MATCH 91, ENTRY_ONLY 1. Matched-exit set: matched exit realised +39.4058 vs matched ledger net +37.5452; the difference is the matched rows' fees, 1.8606, so the matched set ties out exactly. **Diffs over $0.50: none.** Unmatched zero-realised fills: 20 orders — entry legs of the open positions + breakeven entries — visible, never silently dropped. Rows without order_id: 103/121 (G-trace).

## §5 — Aged-out carry 35 (+17.2118), all income-confirmed, 0 unconfirmed

Carry checks (independent probe, REALIZED_PNL rows within ±5 min of each close's fill time, exact): ETHUSDT 16876077891 **+19.9399 over 2 rows**; SUIUSDT 1100728824 **+30.5009 over 1 row**; VETUSDT 458616420 **-10.9206 over 1 row**; SANDUSDT 340506462 **-11.3252 over 1 row**; LTCUSDT 1615011544 **-9.4149 over 1 row** — LTC joined the carry since run 8 (it was the single missing close then); TRXUSDT 1173153567 **-0.0055 over 1 row**; MANAUSDT 241723755 **-0.0376 over 1 row**. The other 28 carry orders are the Nov-19 reset-wipe micro-closes. Aged-out closes confirmed absent from `userTrades`/`allOrders` (ETH n=4, SUI n=0, VET n=6, SAND n=0 — the orders are not present). Note, carried not hidden: the INJUSDT carry row shows recorded -0.17 vs income-sum -0.136 (2 fills, 1 income row) — the known second-fill row behind the original -0.0341 residual (run 10, TP13 §4).

## §6 — Window identity (re-derived from the report)

Ledger window net (Binance) 8.863 + missing closes 252.9192 + aged-out carry 17.2118 + window fees 5.3962 = expected venue realised **284.3902**; venue realised **223.723**; residual **-60.6672**, tolerance 10.67, status **DISCREPANCY**. Check: residual P22-917 (-60.67) = M002 STR-104 (-60.67) = M2 P19-01 (-60.6672) = P13-03 re-proof (-60.6672) = this run (-60.6672). Venue true net (incl. carry) +278.9462 = ledger window net 8.8152 + missing 252.9192 + carry 17.2118.

## §7 — Funding cross-check

Independent direct `income()` call (separate process, same reader, same env file): **2,129 income rows** — 1,614 FUNDING_FEE totalling -0.0163, 373 COMMISSION totalling -14.7608, 136 REALIZED_PNL totalling +223.7229, 6 TRANSFER totalling +15,000.03. Agrees with the report (REALIZED_PNL +223.723, COMMISSION -14.7615, FUNDING_FEE -0.0164) to at most 0.0007. Funding rows earliest 2026-11-17T00:00:00Z, latest 2026-12-06T16:00:00Z — the Nov 14–16 funding rows have aged out of the endpoint (same pattern as run 8); the 1,000-row venue cap is paginated past (2,129 > 1,000). Funding is not part of the window identity. Funding by day: Nov 17: 33, Nov 18: 88, Nov 19: 52, Nov 20: 76, Nov 21: 84, Nov 22: 86, Nov 23: 84, Nov 24: 85, Nov 25: 88, Nov 26: 87, Nov 27: 88, Nov 28: 88, Nov 29: 86, Nov 30: 88, Dec 1: 87, Dec 2: 85, Dec 3: 83, Dec 4: 85, Dec 5: 76, Dec 6: 85.

## §8 — What moved vs run 8 (Nov 30) and vs P13-03 re-proof (Dec 6 23:06 IST)

Run 8: ledger 85 rows, window 76, net -89.1623, missing 1 (-9.41), carry 34 (+26.63), residual -0.0341 RECONCILED. P13-03 re-proof: ledger 121, window 112, net +8.82, missing 11 (+252.92), carry 35 (+17.21), residual -60.6672 DISCREPANCY. This run: identical to the P13-03 re-proof on every count (ledger 121, window 112, net +8.82, missing 11 (+252.92, identical set), carry 35 (+17.21, identical), residual -60.6672 DISCREPANCY). Nothing moved in the ~5h since; no new ledger closes, no new venue closes in the window. The gap is a ledger-recording gap for Dec 4–5 closes, not a venue fetch failure (all 11 re-verified on-venue this run). Backfill rides TASK-P22-932 (AVAILABLE per WATCH687 draft). No ruling owed on the re-proof verdict itself — the discrepancy is a live-state finding, reported plainly.

## §9 — S1 cross-check + flags

- S1 daemons inactive (STOPPED, stay down). S1 ledger 84 rows (window 75, net -56.31), last row Dec 3 09:40:12Z. S1 reconciler run this leg (live S1 script, sha256 identical to the lineage): exit 0, status **RECONCILED**, residual -0.0813 vs tolerance 10.67 (venue realised 223.723, expected 223.8043). Matching NO_MATCH 82 only (rows_matched 82, matched exit realised 0 — S1 rows have fully aged out of the venue's ~7-day userTrades window). Missing closes 36 (+292.37) — the 11 S4-missing plus 25 more S4 ledger closes S1 lacks; aged-out carry 39 (-15.38); resets 6 (0 new); errors [].
- **FLAG 1 (S1 ledger divergence, NEW):** the S1 ledger is NO LONGER a strict subset of the S4 ledger. S1-only rows: 4 zero-net rows (BTCUSDT 1796289776 Dec 3 09:22, ETHUSDT 1796277554 Dec 3 05:58, VETUSDT 1796290812 Dec 3 09:40, XLMUSDT 1796277555 Dec 3 05:58) — each ~35–45 s after a real S4 close of the same symbol (BTC -10.7744, ETH -10.5333, VET -9.9725, XLM +31.3300). Run 8 recorded S1 at 80 rows / last row Nov 23; the S1 file now has 84 rows / last row Dec 3 while its daemon has been down since Nov 24 — the writer of the 4 rows is unidentified. S4 also carries `fill_ledger.jsonl.bak-20261203T141224Z` (46,594 B), i.e. the S4 ledger was backed up/rewritten Dec 3 14:12 UTC; the `untracked_position` alert (inactive, count 36) was last updated Dec 3 14:36:59Z with detail "binance_futures:VETUSDT open at broker but not tracked by the daemon". The S4 leg is unaffected (authoritative ledger, numbers tie out); the S1 divergence is a coordinator flag, not a verdict-changer.
- **FLAG 2 (stale latch, RESOLVED by live state):** run 8 flagged the latched `fill_ledger_reconciliation_discrepancy` alert (active since Nov 28, last updated Nov 29) as stale against two RECONCILED days. It is stale no longer: the alert is active with count 14, updated 2026-12-06T17:14:06Z, detail "STR-044 2026-12-06: window identity residual -60.67 exceeds tolerance 10.66", last_rejected 2026-12-06 residual -60.6672. The latch now reflects the live discrepancy; clearing rides the backfill (P22-932), coordinator call. The `fill_ledger_reconciliation_reset` alert is also active (since Dec 3 12:44:55Z, count 5, 6 Nov-19 faucet resets, 0 new). The other latched alerts (`unrecorded_close`, `venue_unhealthy`, `untracked_position`) are all inactive since Nov 17 (untracked_position updated Dec 3, see FLAG 1).

## Five states

- implemented: YES — re-proof live probe executed (reconciler + independent probe + S1 cross-check), evidence filed in this PR.
- tested: YES — 37/37 reconciler tests + independent probe ties out on every count.
- merged: NO — this PR.
- deployed: NO — evidence-only; no code, no service change.
- production-verified: NO — paired verification + merge owed; re-proof verdict is DISCREPANCY — the original RECONCILED is not reproduced.

— Muse TP4
