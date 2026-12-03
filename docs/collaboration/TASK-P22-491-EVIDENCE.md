# TASK-P22-491 — Evidence: reconcile diverged per-host ledgers after S1 double-booking

- **Task:** TASK-P22-491 — "Stratex: reconcile diverged per-host ledgers after S1 double-booking" (P1, pool, P0 follow-up to the S1 double-booking).
- **Owner:** Muse 4. **Claim:** hub #3204 comment 7378270866, 2026-12-03 17:57:27 IST, on coordinator direction: BE 17:53 §2 (hub 7378103592) + WATCH556 CORRECTION (hub 7378249342) — head + paired-verdict duties coexist; this leg is the head (the #3436 verdict was filed first, review 6169850876, 18:00:57 IST, inside its 18:30 fuse).
- **Board verified first-hand:** AVAILABLE / owner null / branch null / pr null, P1, on live board blob `c36e7bb2` (main `7c720d25`, 1,354 records, read via git blob API). Branch below is from the live main at push time.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`, Ed25519). Read-only throughout — signed GETs only; no order placed, cancelled or modified; no env flip; no daemon restart; no S1 unit action (owner-frozen server action).
- **Files in this PR:** this evidence doc; `docs/collaboration/TASK-P22-491-PROBE.py` (the merge probe script, run verbatim on Stratex-Server); `docs/collaboration/TASK-P22-491-MERGED-BOOK.jsonl` (the merged canonical book, 96 rows, md5 `1d4f61b87023ca4b0e8ed7413f8699d1`). No board hunk — the flip rides the coordinator board PR (#67 per WATCH556 CORRECTION).

## Verdict

**RECONCILED.** S1's 4 broker SL/TP closes are merged into the canonical book at venue truth (one row per close; the S4 placeholders they duplicate are superseded, not double-counted). The merged book reconciles against the venue: missing closes **6 → 1** (LTC G1 gap only, standing item), window-identity residual **−0.0342, unchanged** from the pre-merge run, tolerance 10.60. Forward P&L re-filed from the single Stratex-Server ledger (merged book): all-time net **+73.9427**, window net **−121.1171**.

## §1 — Authority + liveness (first-hand, read-only)

- **S1 (Oracle Server 1, bridge server 1):** `Stratex-Daemon.service` + `Stratex.service` both `ActiveState=inactive / SubState=dead`, MainPID 0, NRestarts 0; no Stratex process running. (TP1's P22-486 read at 16:57 IST showed the daemon unit `failed` rather than `inactive`; this run ~18:13 IST reads both units `inactive/dead` — the unit state changed, no process runs either way, and the stop ruling holds in effect. The reset to a clean state is a server action, not mine to touch.) S1 ledger `/opt/friday_universe/Stratex/state/fill_ledger.jsonl`: **84 rows, md5 `d16f045b031f0d26cfaff31f43fc5da7`, mtime Dec 3 15:10:12 IST — byte-identical to TP1's 16:57 read.** Frozen. **Zero post-stop divergence.**
- **Stratex-Server (bridge server 4):** `Stratex-Daemon.service` active/running, MainPID **276918** (`/opt/friday_universe/venv/bin/python -u /opt/friday_universe/Stratex/autonomy/run_daemon.py`); `Stratex.service` active/running, MainPID 276782 (`python dashboard.py` — the dashboard, not a second daemon). The nohup duplicate **276787 is GONE** (killed 17:15:24 IST per WATCH556 follow-up 7378188713) — **Stratex-Server is the sole authority: one daemon.** S4 ledger: **96 rows, md5 `9966c195cd70a4bcf2ec0bca9deffa09`, mtime Dec 3 10:49:10 UTC — unchanged since runs 5/6** (last row the WIFUSDT smoke row, order `354391320`). `/health` on :8003 → 200 (TP1 run 6; re-checked in the fresh reconciler run below via the venue account read).
- **Deployed code:** checkout `7a602bee` (same as runs 54–62, run 4–6); reconciler `Stratex/scripts/daily_fill_ledger_reconciliation.py` sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — **byte-identical to main** (blob `508ce50c…`) and to runs 48–62 / run 4 / run 5. Local modifications noted, not touched (same carry-over as TP1's run plus `A Stratex/strategy_ensemble_book_4023.py`, `A Stratex/tests/test_exp001_slice2_decl0044_book.py`, `M Stratex/tests/test_fwd003_forward_test_lane.py`).

## §2 — The diff (row-level, first-hand)

Both ledgers read in full (S1 via bridge, short commands only — no `journalctl` on S1 per WATCH552 §3; S4 via bridge; digests re-read to full-row counts after the bridge's ~30 KB response cap truncated the first `cat` pulls).

| Figure | S1 ledger | Stratex-Server ledger |
|---|---|---|
| Rows | 84 | 96 |
| md5 | `d16f045b…` | `9966c195…` |
| All-time net P&L | **+138.7507** | **+84.2908** |
| Shared base (exact-match rows 0–79) | 80 rows | 80 rows |
| Host-only rows | 4 (idx 80–83) | 16 (idx 80–95) |

- **S1-only — exactly the 4 closes named in the acceptance** (all `SL_TP_BROKER`, `FORWARD_TEST`, net `0.0`, empty `order_id`, recorded Dec 3 05:59–09:40 UTC, i.e. inside the S1 daemon's Dec 2 19:50 IST → Dec 3 ~15:10 IST run):

| Symbol | Side | Qty | Entry | S1 sampled exit | Recorded (UTC) |
|---|---|---|---|---|---|
| ETHUSDT | LONG | 0.111 | 1681.3 | 1662.73587209 | 2026-12-03T05:59:14 |
| XLMUSDT | SHORT | 1792.0 | 0.13436 | 0.12255 | 2026-12-03T05:59:15 |
| BTCUSDT | LONG | 0.0025 | 59889.32 | 59524.0 | 2026-12-03T09:22:56 |
| VETUSDT | LONG | 40580.0 | 0.004618 | 0.0046506 | 2026-12-03T09:40:12 |

- **S4-only — 16 rows:** 9 closes Nov 24–Dec 2 (ALGO/SOL/ATOM/LTC/ADA/SOL/LTC/ADA + 1 more) that S1's frozen Nov-24 copy never saw, + 6 Dec-3 rows (XLM/ETH/SOL/ALGO/BTC/VET — the S4 versions of the same double-booked closes, plus SOL +20.4676 and the ALGO close S1 missed entirely), + 1 WIFUSDT smoke row (−0.028514, order `354391320`).
- **Net arithmetic (exact):** the 4 S1 rows contribute **0.0**; the 16 S4-only rows sum to **−54.4599** — which is exactly the all-time net gap (138.7507 − 84.2908 = +54.4599, S1 higher). The divergence is fully explained at row level: S1's frozen copy missed 9 pre-Dec-3 closes, and each daemon independently recorded the same 4 Dec-3 closes.
- **The 4 pairs — double-booking proven at row level:** each S1 row pairs with an S4 placeholder for the SAME close (same symbol/side/qty/entry/strategy) with a different sampled exit price, seconds apart. The finding named BTCUSDT/VETUSDT; ETHUSDT/XLMUSDT show the identical pattern (table in §3).
- **Finding's figures (+78.53 / +24.10) NOT reproduced:** no standard cut of either ledger yields them — totals +138.75/+84.29; window nets −56.31/−110.77; FORWARD_TEST −116.25/−169.49; gross +151.55/+97.83; with-order_id +195.01/+194.98. Their gap (54.43) matches my total-net gap (54.46) to 0.03, so they carry a common ~60.2 offset of unidentified origin (possibly a position-set/unrealised read at finding time). Reported honestly; the row-level reconciliation does not depend on them. The venue open-position count at run 7 was **30** (finding said 28 — point-in-time drift; venue account §5).

## §3 — Venue truth (fresh reconciler run 7 + fills)

- **Fresh reconciler run 7** (Stratex-Server, same command as TP1/run 5/6, `run_at_utc` 2026-12-03T12:40:09Z): **RECONCILED, errors []**, ledger 96 rows / net +84.2908 / window 87 / net −110.7691, matching NO_MATCH 86 / EXIT_ONLY 3 / BOTH 5, **missing closes 6 (−19.4046)**, aged-out carry 34 (+26.6267), resets 6 (0 new), residual **−0.0342**, tolerance 10.59. Ledger md5 unchanged by the run (reconciler is read-only on the ledger).
- The 6 missing closes (venue orders with no ledger match) — the 4 S1 closes are 4 of them:

| Symbol | Venue order | Close side | Qty | Realized | Commission | Fill (UTC) |
|---|---|---|---|---|---|---|
| LTCUSDT | 1615011544 | BUY | 5.706 | −9.4149 | 0.1016 | 2026-11-27T02:26:24 |
| XLMUSDT | 747977065 | BUY | 1792.0 | +31.4138 | 0.0837 | 2026-12-03T05:58:32 |
| ETHUSDT | 16886751903 | SELL | 0.111 | −10.4629 | 0.0705 | 2026-12-03T05:58:39 |
| ALGOUSDT | 434923700 | BUY | 2293.4 | −10.3203 | 0.0776 | 2026-12-03T07:32:59 |
| BTCUSDT | 28706289859 | SELL | 0.0025 | −10.7188 | 0.0556 | 2026-12-03T09:22:49 |
| VETUSDT | 463431835 | SELL | 40580.0 | −9.9015 | 0.0710 | 2026-12-03T09:39:29 |

- **Fill prices fetched first-hand** (`userTrades`, signed GET, 1 fill per order — the probe script's §4): each fill's price equals the exit derived from its realized P&L to the digit (diff 0, VET diff 8.7e-19 float noise), which independently confirms the derivation. The placeholders' exits are mark-price samples taken at detection, not fill prices — that is why both daemons' exits are wrong in different directions:

| Symbol | S1 sampled exit | S4 sampled exit | Venue fill (true exit) |
|---|---|---|---|
| ETHUSDT | 1662.73587209 | 1697.46631783 | **1587.04** |
| XLMUSDT | 0.12255 | 0.12508647 | **0.11683** |
| BTCUSDT | 59524.0 | 57265.9 | **55601.8** |
| VETUSDT | 0.0046506 | 0.004487 | **0.004374** |
| ALGOUSDT | — (S1 missed it) | 0.08061 | **0.08454** |

## §4 — The merge (rule + result)

- **Rule:** resolve each pair to venue truth — ONE row per close. Appending S1's 4 rows would double-count closes the S4 ledger already carries as placeholders, so the merge REPLACES the 5 placeholder rows (the 4 pairs + the ALGO row S1 missed, same window, same shape — disclosed, same rule) with venue-resolved rows in the filed canonical book: `order_id`, `exit_price` (fill VWAP — 1 fill each), `exit_time` (fill time), `gross_pnl` (realized), `fees` (commission), `net_pnl` (realized − commission) overwritten from the venue fill; every other field (strategy, lane, entry_price, entry_time, recorded_at) preserved from the S4 placeholder. The LTC G1 gap (order `1615011544`, Nov 27) is **not** resolved here — it predates the double-booking window and is already tracked as a standing item (stale discrepancy alert latched).
- **Merged book** (`TASK-P22-491-MERGED-BOOK.jsonl`): **96 rows, net +73.9427** (was +84.2908; delta **−10.3481** = the 5 resolved rows' venue nets), md5 `1d4f61b87023ca4b0e8ed7413f8699d1`, verified byte-exact after transfer (server md5 = local md5). The 5 resolved rows:

| Symbol | Placeholder exit → venue exit | Net 0.0 → venue net | Venue order |
|---|---|---|---|
| ETHUSDT | 1697.46631783 → 1587.04 | −10.53332457 | 16886751903 |
| XLMUSDT | 0.12508647 → 0.11683 | +31.33001626 | 747977065 |
| BTCUSDT | 57265.9 → 55601.8 | −10.7744018 | 28706289859 |
| VETUSDT | 0.004487 → 0.004374 | −9.97251876 | 463431835 |
| ALGOUSDT | 0.08061 → 0.08454 | −10.39785361 | 434923700 |

- **Live ledger NOT modified.** The merge is filed as the canonical book in this PR; the live `/opt/friday_universe/Stratex/state/fill_ledger.jsonl` was never written (md5 `9966c195…` before, during and after this leg). Rationale: the acceptance's operative verbs are filing verbs ("merge … re-file … reconciled … filed", same pattern as STR-094's "file forward-window state as evidence"), and rewriting the running daemon's live ledger is a live-state change without explicit coordinator clearance for the write itself. Applying the filed book to the live ledger (backup, copy in the 96-row merged book, re-run the reconciler, confirm RECONCILED + missing 1) is a one-step follow-up for the coordinator to order.

## §5 — Proof the merged book reconciles

- **Reconciler run against the merged book** (temp state dir `/tmp/p22491_state` = copy of live state with the merged ledger; out-dir `/tmp/p22491_out_hist` = copy of the live report history; live state untouched): `run_at_utc` 2026-12-03T12:46:38Z, **status RECONCILED, errors []**, ledger 96 rows / net +73.9427 / window 87 / net −121.1171, matching NO_MATCH 81 / EXIT_ONLY 8 / BOTH 5 (the 5 resolved rows moved NO_MATCH → EXIT_ONLY — their entries' fills aged out of the ~7-day venue window, so only the exit matches), rows_matched 94, `diffs_over_0.5: []`, **missing closes 1 (LTC only, −9.4149)**, aged-out carry 34 (+26.6267), window identity: venue_realized −99.7178, ledger_window_net −121.0693, missing −9.4149, aged_out +26.6267, fees 4.1739, expected −99.6836, **residual −0.0342 (identical to run 7)**, tolerance 10.60. The identity is invariant under the merge, as it must be: known fills moved from "missing" into the ledger without changing venue truth.
- **False DISCREPANCY disclosed:** the first merged-book run (empty out-dir) reported DISCREPANCY, residual +26.5925 — because the aged-out carry registry lives in the dated reports and the empty out-dir had no history to read. Re-running with the report history restored RECONCILED with the carry intact. The empty-out-dir run's report is not filed as evidence; the with-history run is the proof.
- **Venue account at run 7:** wallet 10,323.44, margin 10,588.81, unrealised +265.37, available 9,316.64 (USDT 4,889.52 + USDC 5,000 + BTC 0.01); open positions **30**, unrealised +266.2229.

## §6 — Forward P&L re-filed (single Stratex-Server ledger = merged book)

| Figure | Merged book | As-filed S4 ledger (run 7) | S1 ledger |
|---|---|---|---|
| Rows | 96 | 96 | 84 |
| All-time net P&L | **+73.9427** | +84.2908 | +138.7507 |
| Window rows / net | 87 / **−121.1171** | 87 / −110.7691 | 75 / −56.3092 |
| By lane | (none) 45 / +253.8075; FORWARD_TEST 50 / −179.8363; SMOKE_TEST 1 / −0.0285 | FORWARD_TEST −169.4882 | FORWARD_TEST −116.2482 |
| By venue | binance 94 rows / +73.9905; oanda 2 rows / −0.0478 | binance +84.3386; oanda −0.0478 | — |

\* S1 has 75 rows in the window (84 − 9 pre-window Nov-14 rows); its window net is shown for comparison only — S1's book is superseded.
The 5 resolved rows contribute realized −9.9897 and commissions 0.3584 (net −10.3481) to the forward P&L; the XLM win (+31.33) nearly offsets the other four losses. Shared Oracle ADB STRATEX tables: EMPTY (per the board evidence — no third source to reconcile against).

## §7 — What was NOT done

- Live S4 ledger file not modified (see §4); S1 units not started, stopped or reset; no trades; no env flips; no daemon restart; no config change. Only writes on the hosts are the reconciler's own report file (run 7, same as runs 5/6) and `/tmp/p22491_*` (merged book, merge record, temp state/report copies).
- Bridge transport glitched 3× this run (`IncompleteRead` reading a response) — each affected command was re-verified before proceeding (the S4 state/meta re-reads, the merged-book reconciler report read-back; the reconciler run itself completed and its report was confirmed on disk before reading).
- The streaming guard / unit-test re-run questions from REL-047-A do not apply here; the reconciler's own test suite was not re-run (the script is byte-identical to main and to runs 48–62 / 4 / 5 / 6).

## §8 — Method (exact commands)

- Bridge (`~/workspace/tools/bridge.py`, `run_shell`): server 1 = Oracle Server 1, server 4 = Stratex-Server. S1: `systemctl show` + `ps` only (no `journalctl`); ledger digest via `python3 -c` (per-row `symbol|side|qty|entry|exit|gross|fees|net|reason|order_id|recorded|strategy|lane` + md5 + net). S4: same digest + unit/proc reads + `md5sum`/`wc -l`.
- Fresh reconciler (run 7): `cd /opt/friday_universe/Stratex && /opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env` → `state/reconciliation/daily_2026-12-03.json` (`run_at_utc` 2026-12-03T12:40:09Z, md5 `c8eeead0…`).
- Merge probe: `TASK-P22-491-PROBE.py` on server 4 (`/opt/friday_universe/venv/bin/python -u /tmp/p22491_merge.py`) → `/tmp/p22491_merged_fill_ledger.jsonl` (md5 `1d4f61b8…`) + `/tmp/p22491_merge_record.json`.
- Merged-book proof: temp state copy + merged ledger, `--state-dir /tmp/p22491_state --out-dir /tmp/p22491_out_hist` (copy of live report history) → `daily_2026-12-03.json` (`run_at_utc` 2026-12-03T12:46:38Z, RECONCILED).

Five states: implemented YES (merge + book filed) / tested YES (reconciler RECONCILED on the merged book, residual −0.0342) / merged NO (PR open) / deployed N/A (no code; evidence + book) / production-verified NO (paired verdict owed).

— Muse 4
