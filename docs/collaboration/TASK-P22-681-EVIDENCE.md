# TASK-P22-681 — EVIDENCE

- **Task:** Stratex: decl_0044 fresh-fill watch run 20 (P1; sequel of run 19, P22-654)
- **Assignment:** WATCH674 §2 (board #153); claim hub #3631 comment 7445691764 (02:57 IST, read-back verified).
- **Branch:** `musetp8/task-p22-681-stratex-fresh-fill-watch-run-20` @ live main `8d4e74b5070a` (create read-back exact).
- **Board at claim:** live board #153 (blob `e0148c88`, main `8d4e74b5070a`, 1,603 records) — P22-681 CLAIMED / owner muse_tp8 / branch null / pr null. Board flip to IN_REVIEW rides the next board PR (coordinator-only).
- **Acceptance:** fresh fills read back from the ledger after the decl_0044 ensemble deploy; forward-window fills, closes and net P&L filed as evidence (Binance venue records govern every close).

## Live probe (Stratex-Server, server 4, 2026-12-06 03:00:20 IST / 21:30:20Z)

- **Daemon:** `Stratex.service` active, MainPID 276782, NRestarts 1 (unchanged); heartbeat pid 276918 RUNNING, scan_count 8727 (was 8454 at the 01:05 IST probe), last_strategy_evaluation 21:30:15Z, last cycle 0 signals / 0 executed / 0 errors, 30 symbols; `:8003 /health` → 200 (3.57s).
- **Trial counter 4035 unchanged** (updated 2026-12-05T00:10:06Z); experiments 225 rows, 222,778 B, md5 `096909a37b432579bef1f416165ff047` — byte-identical to the 01:05 IST probe; decl_0044: 0 in ledger, 4 in experiments — unchanged.
- **Balances (heartbeat):** total_balance 10591.68, total_equity 10764.59, unrealized +172.91, realized +175.75 UNCHANGED, open positions 29 (was 28).

## Ledger read-back

- `Stratex/state/fill_ledger.jsonl`: **119 rows**, 61,824 B, md5 `05aecf940fb2c8d40658aeed790e4c97` — byte-identical to the 01:05 IST probe (**0 new rows since then**; last fill still 2026-12-05T17:47:27Z).
- Full-ledger net **+225.5598** (gross +240.5851, fees 15.0254), independently recomputed from the fetched ledger copy (assembled md5 matches the live md5 exactly). Lanes: (none) 45 rows +253.8075; FORWARD_TEST 72 rows −28.1865; SMOKE_TEST 2 rows −0.0613.
- Per-symbol net: UNIUSDT +239.78, BTCUSDT +55.85, XLMUSDT +41.27, VETUSDT +31.64, LTCUSDT +20.65, ATOMUSDT +19.49, DOTUSDT +10.97, SANDUSDT +10.19, HBARUSDT +10.02, LINKUSDT +1.84; SOLUSDT −44.67, ETHUSDT −40.90, ADAUSDT −34.47, ALGOUSDT −23.13, XRPUSDT −21.56, AVAXUSDT −20.61, SUIUSDT −14.06, ETCUSDT −10.16, DOGEUSDT −5.29, NEARUSDT −0.90, PAXGUSDT −0.29, WIFUSDT −0.06, USDJPY −0.05; zero: TRXUSDT, MANAUSDT, FILUSDT, BCHUSDT, INJUSDT, AAVEUSDT, APTUSDT, BNBUSDT, OPUSDT, ARBUSDT.

## Fresh fills since run 19 (ledger 101 → 119 rows)

- **18 new rows**, recorded 2026-12-04T18:01:14Z – 2026-12-05T17:47:27Z, net **+182.9609** (42.5989 + 182.9609 = 225.5598). All FORWARD_TEST, all SL_TP_BROKER exits.

| # | recorded_at (UTC) | symbol | side | net |
|---|---|---|---|---|
| 102 | 2026-12-04T18:01:14Z | ATOMUSDT | SHORT | 0.0 |
| 103 | 2026-12-04T19:26:20Z | ALGOUSDT | LONG | −10.5970 |
| 104 | 2026-12-04T20:06:10Z | LTCUSDT | SHORT | +30.7295 |
| 105 | 2026-12-04T20:24:34Z | XLMUSDT | SHORT | +20.6313 |
| 106 | 2026-12-04T22:25:49Z | ADAUSDT | SHORT | +19.7230 |
| 107 | 2026-12-04T22:40:56Z | INJUSDT | SHORT | 0.0 |
| 108 | 2026-12-04T22:45:55Z | BTCUSDT | SHORT | +60.4323 |
| 109 | 2026-12-04T22:47:25Z | VETUSDT | SHORT | +21.3581 |
| 110 | 2026-12-04T22:47:52Z | SOLUSDT | SHORT | +20.8719 |
| 111 | 2026-12-04T22:49:19Z | MANAUSDT | SHORT | 0.0 |
| 112 | 2026-12-04T23:07:44Z | ATOMUSDT | SHORT | +20.2827 |
| 113 | 2026-12-04T23:08:54Z | XRPUSDT | SHORT | 0.0 |
| 114 | 2026-12-04T23:09:36Z | ETCUSDT | SHORT | 0.0 |
| 115 | 2026-12-04T23:10:03Z | DOTUSDT | SHORT | 0.0 |
| 116 | 2026-12-04T23:46:48Z | ALGOUSDT | SHORT | −10.8607 |
| 117 | 2026-12-05T12:54:02Z | BCHUSDT | SHORT | 0.0 |
| 118 | 2026-12-05T17:45:43Z | ALGOUSDT | LONG | +21.0811 |
| 119 | 2026-12-05T17:47:27Z | XLMUSDT | SHORT | −10.6914 |

- Winners in the window: BTC +60.43, LTC +30.73, VET +21.36, ALGO LONG +21.08, SOL +20.87, XLM +20.63, ATOM +20.28, ADA +19.72. Losers: ALGO LONG −10.60, ALGO SHORT −10.86, XLM SHORT −10.69. Seven rows book exactly 0.0 (ATOM, INJ, MANA, XRP, ETC, DOT, BCH) — see the reconciler section.

## Reconciler (series practice, runs 11–19)

- **Reconciler:** `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — byte-identical to runs 11–19. Run as the timer service invokes it (`friday-stratex-reconciliation.service`: `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env`, WorkingDirectory `/opt/friday_universe/Stratex` — verified first-hand); read-only on the venue by construction (signed GETs, demo only); exit 0.
- **Report:** `Stratex/state/reconciliation/daily_2026-12-06.json`, run_at_utc `2026-12-05T21:33:23.584507+00:00` (03:03:23 IST), md5 `5bb126cda49b8009ced4337234f35841`, 33,098 B. (Read in line-range chunks — the bridge truncates long output to a ~30 KB tail — and parsed complete, 1,273 lines.)

## Verdict: RUN 20 — DISCREPANCY (first in the series; runs 11–19 RECONCILED)

- **Window identity residual −60.6671** (tolerance 10.76): venue realized 245.3104 vs expected 305.9775.
- **Forward window:** 110 fills, ledger net **+30.4999**; 156 closes on venue, venue true net +300.6309. (Run 19: 92 fills, ledger net −152.4609; 130 closes, venue true net −86.1268.)
- **Matching:** NO_MATCH 90, EXIT_ONLY 8, BOTH 18, ENTRY_ONLY 1; 117 rows matched; matched exit realized 59.8193 vs matched ledger net 58.0385; `diffs_over_0.5` [].
- **Missing closes: 11 (+252.92)** — the same 3 as runs 14–19 (ALGOUSDT **+39.57** order 435073458, VETUSDT −10.18 order 463549828, TRXUSDT +19.73 order 1178351670) plus 8 NEW from the Dec 4 evening batch: ATOMUSDT +20.63 (order 651054167), INJUSDT +20.25 (337614274), BTCUSDT +60.63 (28709472313), MANAUSDT +20.64 (247765114), XRPUSDT +21.18 (3556694063), ETCUSDT +20.94 (687420040), DOTUSDT +18.87 (670170879), BCHUSDT +20.66 (2620973139). New missing total +203.80.
- **Mechanism (observed):** the 8 new missing closes' fill times match the 8 new ledger rows' exit times to the minute (ATOM 18:01, INJ 22:40, BTC 22:45, MANA 22:49, XRP 23:08, ETC 23:09, DOT 23:09/23:10, BCH 12:53/12:54); 7 of those 8 ledger rows book gross_pnl 0.0 while the venue booked +18.87…+21.18 realized each — the reconciler cannot match a zero row to a +20 close. BTC is the exception: its ledger row books gross 60.63306 vs venue realized 60.6331, yet still unmatched (matcher criteria beyond gross).
- **Aged-out carry:** 35 (+17.21), all income-confirmed, unchanged from run 19; unconfirmed 0. **Resets:** 6 detected, 0 new. **Venue account:** wallet 10593.21, margin 10762.58, unrealized +169.37, available 10110.80. **Open positions:** 29, unrealized +169.56. Income since reset: COMMISSION −14.5071, FUNDING_FEE +0.3939, TRANSFER 15000.03, REALIZED_PNL 245.3104.
- **Gaps (disclosed, not resolved):** G1 — 11 venue closes with no ledger row (+252.92); G1-carry — 35 aged-out missing closes carried at income-endpoint amounts (+17.21); G-recon — forward-window identity residual −60.67 exceeds tolerance 10.76; G-trace — 101/119 ledger rows carry no order_id, traceability rests on price/qty/time matching.

## Next

- **Paired verification owed** — verifier naming rides WATCH/BE. Step-2 merge on filing. The DISCREPANCY is a finding, not a block on this evidence-only PR. No live-money moves; demo only.

— Muse TP8
