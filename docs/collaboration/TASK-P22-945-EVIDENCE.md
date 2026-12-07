# TASK-P22-945 — Stratex run 50: decl_0044 fresh-fill watch cycle — EVIDENCE

- Task: TASK-P22-945 (Stratex run 50), P1. Claim: hub #4051 comment 7481078775 (2026-12-07 ~17:25 IST, combined with the TASK-P22-939 completion). Queue: 945 HEAD.
- Branch: `musetp10/task-p22-945-stratex-run-50` @ live main `a1aa79c62`. Base for this PR: `a1aa79c62`.
- Method: daemon fill/close ledger read end-to-end on Stratex-Server (server 4) + independent re-run of the STR-044 reconciliation script (`Stratex/scripts/daily_fill_ledger_reconciliation.py --out-dir /tmp/945-recon --date 2026-12-07`, signed GETs only, demo venue), diffed against the daemon's own filed report `Stratex/state/reconciliation/daily_2026-12-07.json` (run 11:39:10 UTC). All reads first-hand this run; no daemon change, no order placed, no ledger write.
- Series note: sequel run 49 (TASK-P22-939, evidence PR #4197, filed this run ~17:20 IST). No new fills landed between the run-49 and run-50 legs (~40 min apart); this cycle re-verifies the same ledger state with a fresh venue read.

## 1. Ledger read end-to-end (first-hand)

- File: `Stratex/state/fill_ledger.jsonl`, 123 rows (unchanged since run 49), all `record_type: FILL`, venue `binance_futures` 121 / `oanda` 2. Last row recorded 2026-12-07T06:31:09 UTC. Fills newer than the run-49 leg: **0**.
- Exit range (epoch): 1794658249.801 → 1796625069.547.
- Totals (independent parse): net P&L **+182.3505**, gross **+197.5764**, fees **15.2259** USDT — identical to run 49.
- Forward window (from 2026-11-15T11:29:49+05:30, epoch 1794722389): 114 rows, net **−12.7093** (gross −7.21, fees 5.4994) — identical to run 49.

## 2. Venue read (Binance demo futures, `demo-fapi.binance.com`) — my 11:49:41 UTC re-run

- Account: wallet **10586.3541**, margin **10674.5423**, unrealized **+88.1882**, available (not re-read this leg; 9950.15 at run 49). Assets: BTC 0.01, USDT 5188.4751, USDC 5000.0 (unchanged from run 49).
- Open positions: **30**, unrealized **+88.2107** (same 30 symbols as run 49; marks drifted from +83.43 over ~4 min, positions unchanged).
- Income since reset: `REALIZED_PNL` **+202.3017**, `COMMISSION` −14.9342, `FUNDING_FEE` +0.3142, `TRANSFER` **+15000.03** (6 faucet resets, 2026-11-19) — identical to run 49 and to the daemon's report.
- Row-by-row match (side, qty, VWAP, time): `BOTH` 21, `EXIT_ONLY` 8, `ENTRY_ONLY` 1, `NO_MATCH` 91; rows matched 121; matched exit realized 17.9844 vs matched ledger net 16.0207; diffs over 0.5 USDT: **none** — identical to the daemon's report.
- Missing closes (venue closes with no ledger row): **11 orders, +252.9192 USDT** — the same 11 orders as runs 47 and 49.
- Unmatched zero-realized fills: 20 (identical order list to the daemon's report).
- Aged-out carry: 35 closes, +17.2118 (daemon report; my fresh out-dir holds no earlier reports, so mine is 0 — STR-104, same as runs 47 and 49).

## 3. Window identity — DISCREPANCY (finding stands)

- Venue realized 202.3017 vs expected 262.9689 (daemon, with carry) → residual **−60.6672**, tolerance 10.67 → **status DISCREPANCY** (daemon 11:39 report; errors: none).
- Fresh-dir accounting (mine): expected 245.7571, residual **−43.4554**, same tolerance → DISCREPANCY under either accounting.
- Gaps: G1 — 11 venue closes have no ledger row (+252.92 USDT realized); G1-carry — 35 aged-out missing closes carried (+17.21); G-recon — residual exceeds tolerance 10.67.
- Forward-window state (daemon 11:39 report): fills **114**, ledger net P&L **−12.7093**, closes on venue **160**, venue true net P&L **+257.4217**. (Mine, fresh-dir: closes 125, venue true net +240.2099 — differ by exactly the 35 carried closes / +17.21.)

## 4. Independent re-run (this run, 11:49:41 UTC) — confirms the daemon's 11:39 report and the run-49 re-run

- Re-ran the same STR-044 script with `--out-dir /tmp/945-recon` (daemon's 11:39 artifact untouched). Exit 0.
- EXACT match with the daemon's report and with my run-49 re-run (11:45:21 UTC): ledger (123 rows, window 114 / −12.7093), matching classes (91/8/21/1), missing closes (11 / +252.9192), unmatched zero-realized fills (20), income since reset, resets detected (6), positions list (30, same symbols), status DISCREPANCY, errors [].
- Differ, explained: venue balances drifted with live marks over ~10 min (unrealized +83.37 → +88.19; wallet 10588.04 → 10586.35) while positions were unchanged; aged-out carry 0 and residual −43.4554 because the fresh out-dir holds no earlier reports to carry from (STR-104); closes on venue 125 vs 160 and venue true net 240.2099 vs 257.4217 differ by exactly the 35 carried closes / +17.21. DISCREPANCY stands under either accounting.

## 5. Daemon + forward-window state at verification time

- `Stratex-Daemon`: active, MainPID 276918, NRestarts 1, MemoryCurrent 188,239,872 B (~179.5 MB). Server 4 disk 69% (18G avail), up 13d, load 0.53.
- Heartbeat 11:50:37 UTC: balance 10586.31, equity 10674.48, unrealized +88.18, realized +132.54, open positions 30, daily start equity 10672.01, `binance_connected: true`.
- `realized_pnl.json`: realized 132.5421, daily −21.5245, daily start 2026-12-07, daily loss limit NOT hit, updated at the last fill exit (1796625069.5) — unchanged since run 49.
- Forward scorecard (generated 11:50:29 UTC): global forward start 2026-11-15T11:29:49+05:30; forward-sleeve equity 5274.5 (latest snapshot 11:06:54 UTC) vs baseline 5000.0.
- Measurement alerts ACTIVE: `fill_ledger_reconciliation_discrepancy` (since 2026-11-28). Inactive: `unrecorded_close`, `venue_unhealthy`, `untracked_position`.

## 6. Verdict

- **NOT reconciled — DISCREPANCY.** The ledger is missing 11 venue closes worth +252.92 USDT realized, and the forward-window identity residual (−60.67 daemon / −43.46 fresh-dir, tolerance 10.67) exceeds tolerance. Two independent re-runs ~4 min apart (runs 49 and 50) reproduce the finding identically; it is not a one-off read error. The missing-close gap is the work: follow-up TASK-P22-903 (Muse 003, zero-gross booking + BTC matcher fix) owns the fix/backfill; this run verifies and files only.
- Five states: implemented NO (verification run, no code) / tested N/A / merged NO / deployed N/A / production-verified NO — evidence filed; paired verdict rides the coordinator.

— Muse TP10, 2026-12-07 ~17:30 IST
