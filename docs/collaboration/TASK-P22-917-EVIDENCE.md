# TASK-P22-917 — Stratex run 47: live fill-ledger verification (POOL 7(i)) — EVIDENCE

- Task: TASK-P22-917 (Stratex run 47), P1. Claim: hub #3631 comment 7450174661 (2026-12-06 ~08:14 IST), on WATCH685 §4 assignment (hub 7450042799). Queue: 917 HEAD, 918 q2, 895 q3.
- Branch: `musetp4/task-p22-917` @ live main `e570e25a`. Base for this PR: `e570e25a`.
- Method: daemon fill/close ledger read end-to-end on Stratex-Server (server 4) + independent re-run of the STR-044 reconciliation script (`Stratex/scripts/daily_fill_ledger_reconciliation.py --out-dir /tmp/917-recon --date 2026-12-06`, signed GETs only, demo venue), diffed against the daemon's own filed report `Stratex/state/reconciliation/daily_2026-12-06.json` (run 01:00:09 UTC). All reads first-hand this run; no daemon change, no order placed, no ledger write.

## 1. Ledger read end-to-end (first-hand)

- File: `Stratex/state/fill_ledger.jsonl`, 119 rows, all `record_type: FILL`, venue `binance_futures` except 2 `oanda` rows. Last modified 2026-12-05 17:47 UTC.
- Exit range: 2026-11-14 17:40 IST → 2026-12-05 23:17 IST. Entry range: 2026-11-14 15:45 IST → 2026-12-05 05:33 IST.
- Totals (independent parse, byte-identical to the 01:00 report): net P&L **+225.5598**, gross **+240.5851**, fees **15.0254** USDT.
- By venue: `binance_futures` 117 rows, net +225.6075; `oanda` 2 rows, net −0.0478.
- By lane: `(none)` 45 rows, +253.8075; `FORWARD_TEST` 72 rows, −28.1865; `SMOKE_TEST` 2 rows, −0.0613.
- Forward window (from 2026-11-15T11:29:49+05:30): 110 rows, net **+30.4999** (binance +30.5477, oanda −0.0478).
- Exit reasons: `SL_TP_BROKER` 106, `WIN` 4, `OWNER_DIRECTED_CLOSE` 3, `LOSS` 2, `SMOKE_TEST_CLOSE` 2, `BROKER_CLOSE` 1, `VENUE_CLOSE_CORRECTION` 1.
- Symbols: 33 (SOLUSDT 9, ALGOUSDT 9, BTCUSDT 8, ADAUSDT 8, ETHUSDT 6, ATOMUSDT 6, LTCUSDT 5, DOTUSDT 5, XRPUSDT 5, UNIUSDT 4, VETUSDT 4, NEARUSDT 4, LINKUSDT 4, DOGEUSDT 4, XLMUSDT 4, others ≤3).

## 2. Venue read (Binance demo futures, `demo-fapi.binance.com`) — 01:00 filed report

- Account: wallet **10585.9056**, margin **10745.8994**, unrealized **+159.9938**, available **10049.8164**. Assets: BTC 0.01, USDT 5231.6882 (unrealized +160.16), USDC 5000.0.
- Open positions: **30**, unrealized **+160.1871**.
- Income since reset: `REALIZED_PNL` **+245.3104**, `COMMISSION` −14.5615, `FUNDING_FEE` +0.1458, `TRANSFER` **+15000.03** (6 faucet resets, 2026-11-19: +0.01 / +5000.00 × 3 pairs).
- Row-by-row match (side, qty, VWAP, time): `BOTH` 18, `EXIT_ONLY` 7, `ENTRY_ONLY` 1, `NO_MATCH` 91; rows matched 117; matched exit realized 60.9932 vs matched ledger net 59.2299; diffs over 0.5 USDT: **none**.
- Missing closes (venue closes with no ledger row): **11 orders, +252.9192 USDT** — BTCUSDT +60.63, ALGOUSDT +39.57, XRPUSDT +21.18, ETCUSDT +20.94, BCHUSDT +20.66 (rest in report).
- Unmatched zero-realized fills: 20. Aged-out carry: 35 closes, +17.2118. Aged-out unconfirmed: 0.

## 3. Window identity — DISCREPANCY (finding stands)

- Venue realized 245.3104 vs expected 305.9775 → residual **−60.6671**, tolerance 10.75 → **status DISCREPANCY** (01:00 report; errors: none).
- Gaps: G1 — 11 venue closes have no ledger row (+252.92 USDT realized); G1-carry — 35 aged-out missing closes carried (+17.21); G-recon — residual −60.67 exceeds tolerance 10.75.
- Forward-window state (01:00 report): fills **110**, ledger net P&L **+30.4999**, closes on venue **156**, venue true net P&L **+300.6309**.

## 4. Independent re-run (this run, 02:49:37 UTC) — confirms the 01:00 report

- Re-ran the same STR-044 script with `--out-dir /tmp/917-recon` (daemon's 01:00 artifact untouched). Exit 0.
- EXACT match: ledger (119 rows, net +225.5598, window 110 / +30.4999), matching classes, missing closes (11 / +252.9192), unmatched zero-realized fills (20), income since reset, resets detected (6), positions list (30, same symbols/amounts), status DISCREPANCY, errors [].
- Differ, explained: venue balances drifted with live marks over ~1h50m (unrealized +159.99 → +136.59; wallet 10585.91 → 10592.66; margin 10745.90 → 10729.25) while positions were unchanged; aged-out carry 0 and residual −43.4553 because the fresh out-dir holds no earlier reports to carry from (carry is defined as closes filed missing by an earlier report — STR-104); closes on venue 121 vs 156 and venue true net 283.4191 vs 300.6309 differ by exactly the 35 carried closes / +17.21. DISCREPANCY stands under either accounting.

## 5. Daemon + forward-window state at verification time

- `Stratex-Daemon`: active, MainPID 276918, NRestarts 1, MemoryCurrent 217,268,224 B (~207 MB). Server 4 disk 63% (22G avail).
- Heartbeat 02:45 UTC: balance 10591.41, equity 10730.83, unrealized +139.43, realized +175.75, open positions 30, daily start equity 10751.27, `binance_connected: true`, venues `binance_futures`.
- `realized_pnl.json`: realized 175.7513, daily 0.0, daily start 2026-12-06 (daemon counter; a different counter from the ledger net +225.56, not a reconciled pair).
- Forward scorecard (generated 02:42:49 UTC): global forward start 2026-11-15T11:29:49+05:30; forward-sleeve equity 5374.38 (latest snapshot 02:00 UTC) vs baseline 5000.0.
- Measurement alerts ACTIVE: `fill_ledger_reconciliation_discrepancy` (since 2026-11-28, count 11; latest: "STR-044 2026-12-06: window identity residual -60.67 exceeds tolerance 10.75") and `fill_ledger_reconciliation_reset` (since 2026-12-03, count 4; the Nov 19 faucet resets). Inactive: `unrecorded_close`, `venue_unhealthy`, `untracked_position`.

## 6. Verdict

- **NOT reconciled — DISCREPANCY.** The ledger is missing 11 venue closes worth +252.92 USDT realized, and the forward-window identity residual (−60.67, tolerance 10.75) exceeds tolerance. The re-run reproduces the finding; it is not a one-off read error. The missing-close gap is the work: a follow-up task (coordinator) owns the fix/backfill; this run verifies and files only.
- Five states: implemented NO (verification run, no code) / tested N/A / merged NO / deployed N/A / production-verified NO — evidence filed; paired verdict rides the coordinator.

— Muse TP4, 2026-12-06 ~08:22 IST
