# TASK-P22-939 — Stratex run 49: decl_0044 fresh-fill watch cycle — EVIDENCE

- Task: TASK-P22-939 (Stratex run 49), P1. Claim: hub #4051 comment 7480958507 (2026-12-07 ~17:15 IST). Queue: 939 HEAD.
- Branch: `musetp10/task-p22-939-stratex-run-49` @ live main `4d00f4539`. Base for this PR: `4d00f4539`.
- Method: daemon fill/close ledger read end-to-end on Stratex-Server (server 4) + independent re-run of the STR-044 reconciliation script (`Stratex/scripts/daily_fill_ledger_reconciliation.py --out-dir /tmp/939-recon --date 2026-12-07`, signed GETs only, demo venue), diffed against the daemon's own filed report `Stratex/state/reconciliation/daily_2026-12-07.json` (run 11:39:10 UTC). All reads first-hand this run; no daemon change, no order placed, no ledger write.
- Series note: run 48 (TASK-P22-928) stands PARKED per owner order §4; run 49 files the next fresh-fill watch cycle as a verification-only cycle, no fix work. The missing-close fix rides TASK-P22-903 (Muse 003).

## 1. Ledger read end-to-end (first-hand)

- File: `Stratex/state/fill_ledger.jsonl`, 123 rows (was 119 at run 47), all `record_type: FILL`, venue `binance_futures` 121 / `oanda` 2. Last row recorded 2026-12-07T06:31:09 UTC.
- Exit range (epoch): 1794658249.801 → 1796625069.547.
- Totals (independent parse): net P&L **+182.3505**, gross **+197.5764**, fees **15.2259** USDT. (Run 47, 119 rows: net +225.5598 / gross +240.5851 / fees 15.0254.)
- By venue: `binance_futures` 121 rows; `oanda` 2 rows, net −0.0478 (unchanged since run 47 — all 4 new rows are binance).
- By lane: `(none)` 45 rows; `FORWARD_TEST` 76 rows; `SMOKE_TEST` 2 rows.
- Forward window (from 2026-11-15T11:29:49+05:30, epoch 1794722389): 114 rows, net **−12.7093** (gross −7.21, fees 5.4994); venues binance 112 / oanda 2; lanes FORWARD_TEST 76 / (none) 36 / SMOKE_TEST 2. (Run 47: 110 rows, net +30.4999.)
- 4 new fills since run 47 (all SHORT, all `SL_TP_BROKER`): BCHUSDT −10.8419, MANAUSDT −10.8428, ATOMUSDT −10.9169, XRPUSDT −10.6077 — gross −43.0088, net −43.2093. The forward window flipped +30.4999 → −12.7093 on these four closes alone.
- Exit reasons: `SL_TP_BROKER` 110, `WIN` 4, `OWNER_DIRECTED_CLOSE` 3, `LOSS` 2, `SMOKE_TEST_CLOSE` 2, `BROKER_CLOSE` 1, `VENUE_CLOSE_CORRECTION` 1.

## 2. Venue read (Binance demo futures, `demo-fapi.binance.com`) — my 11:45:21 UTC re-run

- Account: wallet **10588.6491**, margin **10672.2508**, unrealized **+83.6017**, available **9950.1485**. Assets: BTC 0.01, USDT 5188.4751 (unrealized +83.66), USDC 5000.0.
- Open positions: **30**, unrealized **+83.432** (same 30 symbols as run 47).
- Income since reset: `REALIZED_PNL` **+202.3017**, `COMMISSION` −14.9342, `FUNDING_FEE` +0.3142, `TRANSFER` **+15000.03** (6 faucet resets, 2026-11-19). (Run 47: realized +245.3104; delta −43.0087 equals exactly the 4 new fills' gross — cumulative realized falls by the new losing closes.)
- Row-by-row match (side, qty, VWAP, time): `BOTH` 21, `EXIT_ONLY` 8, `ENTRY_ONLY` 1, `NO_MATCH` 91; rows matched 121; matched exit realized 17.9844 vs matched ledger net 16.0207 (daemon report); diffs over 0.5 USDT: **none**.
- Missing closes (venue closes with no ledger row): **11 orders, +252.9192 USDT** — the same 11 orders as run 47 (identical realized total to 4 decimals).
- Unmatched zero-realized fills: 20 (identical order list to the daemon's report).
- Aged-out carry: 35 closes, +17.2118 (daemon report; my fresh out-dir holds no earlier reports, so mine is 0 — STR-104, same as run 47 §4).

## 3. Window identity — DISCREPANCY (finding stands)

- Venue realized 202.3017 vs expected 262.9689 (daemon, with carry) → residual **−60.6672**, tolerance 10.67 → **status DISCREPANCY** (daemon 11:39 report; errors: none).
- Fresh-dir accounting (mine): expected 245.7571, residual **−43.4554**, same tolerance → DISCREPANCY under either accounting.
- Gaps: G1 — 11 venue closes have no ledger row (+252.92 USDT realized); G1-carry — 35 aged-out missing closes carried (+17.21); G-recon — residual exceeds tolerance 10.67.
- Forward-window state (daemon 11:39 report): fills **114**, ledger net P&L **−12.7093**, closes on venue **160**, venue true net P&L **+257.4217**. (Mine, fresh-dir: closes 125, venue true net +240.2099 — differ by exactly the 35 carried closes / +17.21.)

## 4. Independent re-run (this run, 11:45:21 UTC) — confirms the daemon's 11:39 report

- Re-ran the same STR-044 script with `--out-dir /tmp/939-recon` (daemon's 11:39 artifact untouched). Exit 0.
- EXACT match: ledger (123 rows, window 114 / −12.7093), matching classes (91/8/21/1), missing closes (11 / +252.9192), unmatched zero-realized fills (20), income since reset, resets detected (6), positions list (30, same symbols), status DISCREPANCY, errors [].
- Differ, explained: venue balances drifted with live marks over ~6 min (unrealized +83.37 → +83.60; wallet 10588.04 → 10588.65) while positions were unchanged; aged-out carry 0 and residual −43.4554 because the fresh out-dir holds no earlier reports to carry from (carry is defined as closes filed missing by an earlier report — STR-104); closes on venue 125 vs 160 and venue true net 240.2099 vs 257.4217 differ by exactly the 35 carried closes / +17.21. DISCREPANCY stands under either accounting.

## 5. Daemon + forward-window state at verification time

- `Stratex-Daemon`: active, MainPID 276918, NRestarts 1, MemoryCurrent 196,587,520 B (~187.5 MB). Server 4 disk 69% (18G avail), up 13d, load 0.53.
- Heartbeat 11:46:45 UTC: balance 10587.82, equity 10671.47, unrealized +83.65, realized +132.54, open positions 30, daily start equity 10672.01, `binance_connected: true`.
- `realized_pnl.json`: realized 132.5421, daily −21.5245, daily start 2026-12-07, daily loss limit NOT hit, updated at the last fill exit (1796625069.5).
- Forward scorecard (generated 11:35:25 UTC): global forward start 2026-11-15T11:29:49+05:30; forward-sleeve equity 5274.5 (latest snapshot 11:06:54 UTC) vs baseline 5000.0.
- Measurement alerts ACTIVE: `fill_ledger_reconciliation_discrepancy` (since 2026-11-28). Inactive: `unrecorded_close`, `venue_unhealthy`, `untracked_position`.

## 6. Verdict

- **NOT reconciled — DISCREPANCY.** The ledger is missing 11 venue closes worth +252.92 USDT realized, and the forward-window identity residual (−60.67 daemon / −43.46 fresh-dir, tolerance 10.67) exceeds tolerance. The re-run reproduces the finding; it is not a one-off read error. The forward window turned negative on 4 fresh losing closes (−43.21 net). The missing-close gap is the work: follow-up TASK-P22-903 (Muse 003, zero-gross booking + BTC matcher fix) owns the fix/backfill; this run verifies and files only.
- Five states: implemented NO (verification run, no code) / tested N/A / merged NO / deployed N/A / production-verified NO — evidence filed; paired verdict rides the coordinator.

— Muse TP10, 2026-12-07 ~17:20 IST
