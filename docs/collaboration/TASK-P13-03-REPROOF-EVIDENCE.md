# TASK-P13-03 RE-PROOF — checkpoint 0 (prep leg, 2026-12-06 ~22:00 IST)

## Claim
- Task: TASK-P13-03 — Stratex forward-window fill-ledger reconciliation run 6
  (ledger vs venue positions/history), re-proof under TASK-STANDARD-v1.
- Claimed by Muse TP4 per coordinator round-2 direct order 7458388340 (~19:12 IST):
  "TP4: CLAIM TASK-P13-03 NOW", clean re-issue BE197 §2 (hub 7459952816, ~21:05 IST),
  re-named BE198 §2 (7460256815) and WATCH717 §7 (7460476164).
- Safety-flag hold RESOLVED by coordinator ruling WATCH717 §6(a): the flag does not
  block acting on the owner's standing order or a coordinator re-issue delivered via
  the watch post (WATCH715 §4 precedent). The round-2 order post and the owner-order
  post (7459563659) were not acted on directly; this claim rides the BE197 §2 re-issue.
- Branch: `musetp4/task-p13-03-reproof` @ live main `b20f0cfc` (board #185 merged).
- First-claim-stands verified first-hand this run: hub swept through comment 2295
  (BE199, ~21:58 IST) — no prior P13-03 re-proof claim by any worker; branch did not
  exist before filing (404 verified).

## Pool record (first-hand)
- `docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml`, blob `22d47cba`,
  2,815,061 B, on live main `b20f0cfc`.
- Pool block: `pool_status: AVAILABLE`, `claimable: true`, `entered_pool: 2026-12-06`,
  `basis: dual-approved`.
- FLAG DISCLOSED: record-level `status: DRAFT` / `claimable: false` — same pattern as
  CTX-014/CTX-016/CTX-017/CTX-019; claim stands per WATCH714 §4 precedent (pool block
  governs); fix rides the pool-maintenance lane.
- Record: `record_disposition: ACTIVE_RECREATE`, P1, `recreation_batch:
  RECREATE-SURGE-2026-12-05`. Canonical claim: re-proof of the original acceptance
  behaviour against the live target, five-piece evidence pack.

## Original (historical only)
- PR #2576 MERGED `4e567e53` (2026-11-30T06:30:01Z), head
  `musetp7/task-p13-03-fill-ledger-run6`; M18 VERIFIED review 6107631351; CI 15/15 on
  head 977085a9; RECONCILED residual -0.0341 vs tolerance 10.51. Verified first-hand
  via PR read this run. Original evidence file `docs/collaboration/TASK-P13-03-EVIDENCE.md`
  on main.
- Original acceptance: "Daemon fill/close ledger read end-to-end on Stratex-Server;
  reconciled against venue positions/history; forward-window state (fills, closes,
  net P and L) filed as evidence."

## Parked (owner order 7459563659 §4)
- TASK-P22-918 (VyralX subtitle Short #27, board task) PARKED — no merges, no further
  work. Branch `musetp4/task-p22-918` @ `c19d88ab` held as-is (claim commit, unchanged
  since 11:17:33 IST claim). Board flip rides the coordinator board lane (board #186,
  WATCH718) per the TP9/TP10 parked-flip precedent. Live leg was HELD on bridge-down;
  no evidence PR exists for 918.

## Live leg — HELD (gate, not stall)
- Friday Bridge primary DOWN: 34th consecutive failed check per BE199 (~21:58 IST);
  repair attempt FAILED ~20:59 IST (WATCH715 amendment; no working remote-exec route
  to S2 while saturated). No live legs run this run; no Telegram prompt sent.
- Re-proof live behavioural probe (Stratex-Server daemon ledger read + venue
  reconciliation) rides bridge recovery. Prep leg only in this checkpoint.

## Five states
- implemented NO / tested NO / merged NO / deployed NO / production-verified NO
  (prep only; live leg bridge-gated).

## Checkpoint 1 — live leg (re-proof run, 2026-12-06 22:57–23:06 IST)

### Verdict

**DISCREPANCY — the re-proof does NOT reproduce the original RECONCILED.**
Forward-window identity residual **-60.6672 USDT** vs tolerance 10.67. The live
state has moved on since run 6 (Nov 30, residual -0.0341): 11 venue closes
(+252.92) have no ledger row. The finding is independently confirmed three ways
this window: P22-917 (Dec 6 08:14 IST, residual -60.67), M002 STR-104
(PR #4023, -60.67), M2 P19-01 (PR #4026, -60.6672) — this run's -60.6672 agrees
to the cent. The discrepancy stands; backfill rides TASK-P22-932 (AVAILABLE).

### §1 — Run record

- Bridge RECOVERED first-hand this run (list-tools 40 tools, 3.4 s, ~22:54 IST;
  BE199 correction + WATCH718 corroborate; outage ~09:40–21:46 IST, S2 reboot
  21:47 IST). Live leg unblocked.
- Extract: `git archive 194a133f Stratex` on Stratex-Server (server 4) to
  /tmp/musetp4-p1303-reproof; origin/main 194a133f at fetch (live checkout HEAD
  7a602bee — the extract supplies the code, live checkout/daemon untouched,
  same as the run 6 method).
- Reconciler sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1`
  — BYTE-IDENTICAL to the runs 9–18 lineage. Test file sha256
  `fa0831288a732e1708d3e42e9650ae58456839bb4636b810e15b5286e3ebba9a` — identical.
- Run (backgrounded, log /tmp/musetp4-p1303-run.log on Stratex-Server, pid 388179):
  `cd /tmp/musetp4-p1303-reproof/Stratex && PYTHONPATH=/tmp/musetp4-p1303-reproof/Stratex:/tmp/musetp4-p1303-reproof /opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env --state-dir /opt/friday_universe/Stratex/state --date 2026-12-06` (run_at_utc 2026-12-06T17:28:05Z).
- Log line: `[STR-044] 2026-12-06: ledger 121 rows (window 112, net +8.82), matching {'NO_MATCH': 91, 'EXIT_ONLY': 8, 'BOTH': 19, 'ENTRY_ONLY': 1}, missing closes 11 (+252.92), aged-out carry 35 (+17.21), resets 6 (0 new), status DISCREPANCY`. Measurement alert `fill_ledger_reconciliation_discrepancy` fired (residual -60.67 exceeds tolerance 10.67).
- Report snapshot /tmp/musetp4-p1303-report.json, md5 `999c0770dd55429d8c766e3a2dab68b7` — identical to the live file `Stratex/state/reconciliation/daily_2026-12-06.json` at the run. The timer's own 01:00 UTC report today is also DISCREPANCY (fills 110, ledger net +30.4999, closes_on_venue 156, venue_true_net +300.6309) — the same gap, pre-run.
- Tests: `pytest tests/test_daily_fill_ledger_reconciliation.py -q` from the extract with the daemon venv python: **37 passed, 1 warning in 1.20 s** (same as runs 9–18; the warning is the pre-existing `PytestConfigWarning: Unknown config option: asyncio_mode`).
- Daemon: `Stratex.service` + `Stratex-Daemon.service` active before and after (PID 276918, started Dec 3 10:42:35 UTC; heartbeat 17:35:41Z, scan_count 11906, binance_connected true). No service restarted, no env file changed, no order placed, cancelled or modified — read-only on the venue throughout. The ledger is unchanged by the run (last 2 rows still the BCH/MANA closes, §2).
- Independent probe: /tmp/musetp4-p1303-probe.py (run-6 probe lineage, adapted paths + LTCUSDT carry check + 11 missing-close on-venue checks), log /tmp/musetp4-p1303-probe.log on Stratex-Server, pid 388897, run as a separate process with the same reader/env.

### §2 — Window numbers (2026-11-15T11:29:49+05:30 → 2026-12-06T12:29:10Z last close)

- Ledger closes, all time: **121 rows** (run 6: 85; P22-917: 119 — +2 today: BCHUSDT SHORT -10.8419, recorded 2026-12-06T08:48:21Z; MANAUSDT SHORT -10.8428, recorded 2026-12-06T12:29:10Z; both FORWARD_TEST, strategy_donchian_turtle_n20_b26_4h, exit_reason SL_TP_BROKER).
- Ledger net P&L (all time): **+203.8751** (gross +218.9978, fees 15.1227).
- Ledger closes in forward window: **112 rows** (run 6: 76; P22-917: 110).
- Ledger window net P&L: **+8.8152** (Binance +8.863 + OANDA USDJPY -0.0478).
- By lane: (none) 45 rows +253.8075; FORWARD_TEST 74 rows -49.8712; SMOKE_TEST 2 rows -0.0613.
- Venue closes in window: **158** (112 ledger + 11 missing + 35 carry).
- Venue window true net P&L: **+278.9462**.
- Venue account at run time: wallet 10,599.08, margin 10,665.51, unrealised +66.43, available 9,923.06 (USDT 5,209.74 + USDC 5,000 + BTC 0.01).
- Open positions at run time: 30, unrealised +66.4858.
- Venue income since the 2026-11-14 reset: REALISED_PNL **+223.723**, COMMISSION **-14.7615**, FUNDING_FEE **-0.0164**, TRANSFER +15,000.03.
- Income rows fetched (independent probe): **2,129** (1,614 FUNDING_FEE, 373 COMMISSION, 136 REALIZED_PNL, 6 TRANSFER).
- Resets: 6 Nov-19 TRANSFER rows detected, 0 new.
- Errors: `[]`.

### §3 — Net P&L by symbol (window, 112 closes — re-derived independently this run)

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

Outside-window rows: 9, all 2026-11-14, unchanged. (The report's ledger symbols list also carries PAXGUSDT, as run 6's report did — it has no window rows and contributes 0.0000.)

### §4 — The 11 missing closes: proof they are real (independent probe, separate process)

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

Total +252.9192 — the identical set P22-917 found this morning. **Matching (119 rows matched):** BOTH 19, EXIT_ONLY 8, NO_MATCH 91, ENTRY_ONLY 1. Matched-exit set: matched exit realised +39.4058 vs matched ledger net +37.5452; the difference is the matched rows' fees, 1.8606, so the matched set ties out exactly. **Diffs over $0.50: none.** Unmatched zero-realised fills: 20 orders — entry legs of the open positions + breakeven entries — visible, never silently dropped.

### §5 — Aged-out carry 35 (+17.2118), all income-confirmed, 0 unconfirmed

Carry checks (independent probe, REALIZED_PNL rows within ±5 min of each close's fill time, exact): ETHUSDT 16876077891 **+19.9399 over 2 rows**; SUIUSDT 1100728824 **+30.5009 over 1 row**; VETUSDT 458616420 **-10.9206 over 1 row**; SANDUSDT 340506462 **-11.3252 over 1 row**; LTCUSDT 1615011544 **-9.4149 over 1 row** — LTC joined the carry since run 6 (it was the single missing close then); TRXUSDT 1173153567 **-0.0055 over 1 row**; MANAUSDT 241723755 **-0.0376 over 1 row**. The other 28 carry orders are the Nov-19 reset-wipe micro-closes. Aged-out closes confirmed absent from `userTrades`/`allOrders` (ETH n=4, SUI n=0, VET n=6, SAND n=0 — the orders are not present). Note, carried not hidden: the INJUSDT carry row shows recorded -0.17 vs income-sum -0.136 (2 fills, 1 income row) — the known second-fill row behind the original -0.0341 residual (run 10, TP13 §4).

### §6 — Window identity (re-derived from the report)

Ledger window net (Binance) 8.863 + missing closes 252.9192 + aged-out carry 17.2118 + window fees 5.3962 = expected venue realised **284.3902**; venue realised **223.723**; residual **-60.6672**, tolerance 10.67, status **DISCREPANCY**. Check: residual P22-917 (-60.67) = M002 STR-104 (-60.67) = M2 P19-01 (-60.6672) = this run (-60.6672). Venue true net (incl. carry) +278.9462 = ledger window net 8.8152 + missing 252.9192 + carry 17.2118.

### §7 — Funding cross-check

Independent direct `income()` call (separate process, same reader, same env file): **2,129 income rows** — 1,614 FUNDING_FEE totalling -0.0163, 373 COMMISSION totalling -14.7608, 136 REALIZED_PNL totalling +223.7229, 6 TRANSFER totalling +15,000.03. Agrees with the report (REALIZED_PNL +223.723, COMMISSION -14.7615, FUNDING_FEE -0.0164) to at most 0.0007. Funding rows earliest 2026-11-17T00:00:00Z, latest 2026-12-06T16:00:00Z — the Nov 14–16 funding rows have aged out of the endpoint (same pattern as run 6); the 1,000-row venue cap is paginated past (2,129 > 1,000). Funding is not part of the window identity.

### §8 — What moved vs run 6 (Nov 30) and vs P22-917 (Dec 6 08:14 IST)

Run 6: ledger 85 rows, window 76, net -89.1623, missing 1 (-9.41), carry 34 (+26.63), residual -0.0341 RECONCILED. P22-917: ledger 119, window 110, net +30.50, missing 11 (+252.92), carry 35 (+17.21), residual -60.67 DISCREPANCY. This run: ledger 121 (+2 closes today), window 112, net +8.82, missing 11 (+252.92, identical set), carry 35 (+17.21, identical), residual -60.6672 DISCREPANCY. Nothing lost: the 11 missing closes are the same set P22-917 found; the 2 new ledger closes are genuine new daemon closes (BCH/MANA, §2). The gap is a ledger-recording gap for Dec 4–5 closes, not a venue fetch failure (all 11 re-verified on-venue this run). Backfill rides TASK-P22-932 (AVAILABLE per WATCH687 draft). No ruling owed on the re-proof verdict itself — the discrepancy is a live-state finding, reported plainly.

### §9 — Five states (re-proof)

implemented YES (re-proof live probe executed) / tested YES (37/37 reconciler tests + independent probe ties out) / merged NO / deployed NO / production-verified NO (paired verification + merge owed; re-proof verdict is DISCREPANCY — the original RECONCILED is not reproduced).
