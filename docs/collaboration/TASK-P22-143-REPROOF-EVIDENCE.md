# TASK-P22-143 — Stratex run 32 re-proof — EVIDENCE

- Task: TASK-P22-143 (Stratex run 32 re-proof), P1. Claim: hub #4051 comment 7482048541 (2026-12-07 ~18:00 IST). Queue per BE233 §3: HEAD P22-143, q2 TASK-STR-101.
- Branch: `musetp10/task-p22-143-reproof` @ live main `d807de8fa`. Base for this PR: `d807de8fa`.
- Original: Muse 4 run 32, PR #2945 merged `58512a74` (Dec 2): ledger 87 rows sha `d53bd540…`, daily file RECONCILED residual −0.0341, forward scorecard Binance DISCREPANCY +36.05 (cross-check residual +8.20 vs tolerance 5.00).
- Method: daemon fill/close ledger read end-to-end on Stratex-Server (server 4) + independent re-run of the STR-044 reconciliation script (`Stratex/scripts/daily_fill_ledger_reconciliation.py --out-dir /tmp/143-reproof --date 2026-12-07`, deployed sha `c1da1c13…`) + corrected re-run with the TASK-P22-903 fixed script (sha `def4bd8f…`, PR #4205 OPEN, `--state-dir`/`--env-file` pointed at the live tree, `--out-dir /tmp/143-reproof-fixed` with the 15 prior daily reports for carry). Signed GETs only, demo venue. All reads first-hand this run; no daemon change, no order placed, no ledger write. S1 shell route DOWN first-hand (mux `Session open refused by peer`, 60 s timeout) — no S1 reading this leg, last-known carried.

## 1. Ledger read end-to-end (first-hand)

- File: `Stratex/state/fill_ledger.jsonl`, **123 rows** (was 87 at run 32), sha256 `1088018afe4838d5ec2708cfc11d6d0a8997a1bed199080580c24e067c8e93b1` — the same sha M003 read at 11:39 UTC; no new rows since 06:31:09 UTC (last row XRPUSDT SHORT close, exit 1796625069.5465217).
- Totals (independent parse): net P&L **+182.3505**, gross **+197.5764**, fees **15.2259** USDT. Venues: `binance_futures` 121 / `oanda` 2. Lanes: `(none)` 45 / `FORWARD_TEST` 76 / `SMOKE_TEST` 2.
- Exit range (epoch): 1794658249.801 → 1796625069.5465217.
- Forward window (from 2026-11-15T11:29:49+05:30, epoch 1794722389): **114 rows, net −12.7093** (gross −7.21, fees 5.4994); venues binance 112 / −12.6615, oanda 2 / −0.0478; lanes `(none)` 36 / `FORWARD_TEST` 76 / `SMOKE_TEST` 2.
- Exit reasons: `SL_TP_BROKER` 110, `WIN` 4, `OWNER_DIRECTED_CLOSE` 3, `LOSS` 2, `BROKER_CLOSE` 1, `VENUE_CLOSE_CORRECTION` 1, `SMOKE_TEST_CLOSE` 2.
- Zero-gross rows: **40** with `gross_pnl` 0.0 (key present on all; net sum 0.0) — 31 unlabelled-lane entry legs + the 9 `FORWARD_TEST` zero-gross closes from the TASK-P22-903 diagnosis (LTC Nov 27; TRX/ATOM/INJ/MANA/XRP/ETC/DOT/BCH Dec 3–5, all `SL_TP_BROKER`, `fees_source: "broker"`).
- Rows with no `order_id`: **105/123** (was 76/87 at run 32) — row-to-venue traceability still rests on price/qty/time matching.

## 2. Venue read (Binance demo futures, `demo-fapi.binance.com`) — my 12:33:00 UTC re-run

- Account: wallet **10581.6198**, margin **10677.2190**, unrealized **+95.5992**, available **9964.1606**. Assets: BTC 0.01, USDT 5188.4751 (unrealized +95.6675), USDC 5000.0.
- Open positions: **30**, unrealized **+94.5493** (fixed-script read ~2 min later; +95.5992 at the deployed read — marks drifted, positions unchanged).
- Income since reset: `REALIZED_PNL` **+202.3017**, `COMMISSION` **−14.9342**, `FUNDING_FEE` +0.3142, `TRANSFER` **+15000.03** (6 faucet resets, 2026-11-19).
- Row-by-row match (side, qty, VWAP, time): `BOTH` 21, `EXIT_ONLY` 8, `ENTRY_ONLY` 1, `NO_MATCH` 91; rows matched 121; matched exit realized 17.9844 vs matched ledger net 16.0207; diffs over 0.5 USDT: **none**.
- Missing closes (venue closes with no ledger row): **11 orders, +252.9192 USDT** — ALGO 435073458 +39.5674, VET 463549828 −10.1786, TRX 1178351670 +19.7335, ATOM 651054167 +20.6312, INJ 337614274 +20.254, BTC 28709472313 +60.6331, MANA 247765114 +20.6393, XRP 3556694063 +21.1762, ETC 687420040 +20.9355, DOT 670170879 +18.866, BCH 2620973139 +20.6616. Identical order list to the daemon's 11:39 report and to runs 47/49/50.
- Unmatched zero-realized fills: **20** (identical order list to the daemon's report; includes BTCUSDT order 28706431223, the double-open entry leg).

## 3. Window identity — DISCREPANCY under deployed code (finding stands)

- Daemon 11:39:10 UTC report: venue realized 202.3017 vs expected 262.9689 → residual **−60.6672**, tolerance 10.67 → **status DISCREPANCY**; errors [].
- My deployed re-run (12:33:00 UTC, exit 0): EXACT match on ledger (123 rows, window 114 / −12.7093), matching classes (91/8/21/1), missing closes (11 / +252.9192), unmatched zero-realized fills (20), income, resets (6, 6 new), errors []. Differ, explained: aged-out carry 0 (+0.00) — fresh out-dir holds no earlier reports (STR-104); residual **−43.4554** (differs from the daemon's −60.6672 by exactly the +17.2118 carry); closes on venue 125 vs 160 and venue true net +240.2099 vs +257.4217 differ by exactly the 35 carried closes / +17.21. DISCREPANCY stands under either accounting.
- Gaps: G1 — 11 venue closes have no ledger row (+252.92 USDT realized); G1-carry — 35 aged-out missing closes carried (+17.21); G-recon — residual exceeds tolerance 10.67/10.68; G-trace — 105/123 ledger rows carry no `order_id`.
- Forward-window state (daemon 11:39 report): fills **114**, ledger net P&L **−12.7093**, closes on venue **160**, venue true net P&L **+257.4217**. (Mine, fresh-dir: closes 125, venue true net +240.2099 — differ by exactly the 35 carried closes / +17.21.)

## 4. Corrected re-run (fixed script, PR #4205) — RECONCILED

- Fixed script (sha `def4bd8f…`, the TASK-P22-903 fix: no-startTime adapter read, broker-figures-only-when-trades, `_find_realized_anchor` matcher), run 12:34:46 UTC with the 15 prior daily reports for carry: ledger 123 rows (window 114, net −12.71), matching `NO_MATCH` 91 / `EXIT_ONLY` 8 / `BOTH` **22** / `ENTRY_ONLY` 0, missing closes **10 (+192.2861)**, aged-out carry 35 (+17.2118), resets 6 (0 new), status **RECONCILED** → `/tmp/143-reproof-fixed/daily_2026-12-07.json`.
- Window identity (fixed): venue realized 202.3017 vs expected 202.3358 → residual **−0.0341**, tolerance 10.68 → **RECONCILED**. Missing closes 11 → 10 (+252.92 → +192.29); BOTH 21 → 22. The BTCUSDT close 28709472313 (+60.6331) now matches its ledger row via the anchor (symbol + side + VWAP 0.5% + time 5 min + realized within $0.05) — the double-open root cause from TASK-P22-903. Matched exit realized 78.6175 vs matched ledger net 76.4529; per-row diffs over 0.5: none.
- This reproduces the TASK-P22-903 corrected re-run (12:17:47 UTC, residual −0.0341) exactly on the byte-identical ledger (sha `1088018a…`). The fix is NOT deployed (deployed reconciler sha `c1da1c13…`, `_find_realized_anchor` count 0) — it rides PR #4205 + CD after merge.

## 5. Forward scorecard — run-32 open finding STANDS and widened

- Scorecard generated **12:20:59 UTC**: binance_futures baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **5279.29** (latest snapshot @12:08:05 UTC), ledger window net −12.6615 (112 fills), expected equity 4987.3385, **unexplained +291.9515** vs tolerance 5.00 → **DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00); oanda_practice 0.0. `unrealized_now` is still **null** in the scorecard.
- Movement since run 32: unexplained +36.05 → +287.16 (11:35 UTC) → **+291.95** (12:20 UTC). The ledger did not move; the widening is the equity leg (current equity 5279.29 vs expected 4987.34).
- First-hand cross-check (run-32 formula: aged-out carry + missing realized + nearest heartbeat unrealised): +17.2118 + 252.9192 + 94.82 (heartbeat @12:30:36 UTC, 9m37s after generation) = +364.96 vs unexplained +291.95 — overshoot ~+73.0, does **not** close. Figure-dependent (marks moved between the 12:08 equity snapshot and the 12:30 heartbeat; the identity also spans the Nov 19 reset boundary vs the Nov 15 window start) — but the +291.95 remains unattributed from the scorecard alone, exactly the run-32 open finding.
- Measurement alerts ACTIVE: `fill_ledger_reconciliation_discrepancy` (since 2026-11-28, count 22, last detail "STR-044 2026-12-07: window identity residual -43.46 exceeds tolerance 10.67") and `fill_ledger_reconciliation_reset` (6 resets). Daily breaker SAFE (worst day Nov 23 −73.09, 1.431%).

## 6. Daemon + forward-window state at verification time

- `Stratex-Daemon`: active, MainPID 276918, NRestarts 1, ActiveEnterTimestamp Thu 2026-12-03 10:42:35 UTC (same PID as runs 47/49/50; no restart). Server 4 disk 69% (18G avail), up 13d, load 1.25/0.96/1.06.
- Heartbeat 12:30:36 UTC: RUNNING, open 30, unrealized +94.82, realized +132.5421, `binance_connected: true`.
- `realized_pnl.json`: realized 132.5421, daily −21.5245, daily start 2026-12-07, daily loss limit NOT hit, updated at the last fill exit (1796625069.5).
- Forward scorecard (generated 12:20:59 UTC): global forward start 2026-11-15T11:29:49+05:30; forward-sleeve equity 5279.29 (latest snapshot 12:08:05 UTC) vs baseline 5000.0.

## 7. Verdict

- **RE-PROOF PASSES (reproduction exact) — live state DISCREPANCY under deployed code, RECONCILED under the fixed script.** The deployed re-run reproduces the daemon's 11:39 report exactly (modulo the fresh-dir carry, explained); the corrected re-run reproduces the TASK-P22-903 corrected result exactly (residual −0.0341). The ledger is unchanged since run 32's shape (87 → 123 rows across runs 33–50; the run-32 daily-file RECONCILED state was on the 87-row ledger — today's 123-row ledger reads DISCREPANCY under deployed code because of the 11 missing closes, of which the BTC double-open (+60.63) is the single largest item and is fixed by PR #4205 when it lands).
- The run-32 open finding (scorecard Binance identity does not close) STANDS: unexplained +291.95, `unrealized_now` still null. Follow-ups ride TASK-P22-903 (merge + deploy + daemon restart) and the scorecard generator recording `unrealized_now` at generation time.
- Five states: implemented NO (verification run, no code) / tested N/A / merged NO / deployed N/A / production-verified NO — evidence filed; paired verdict rides the coordinator.

— Muse TP10, 2026-12-07 ~18:10 IST
