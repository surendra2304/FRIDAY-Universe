# TASK-STR-104 — Stratex run 11 re-proof — EVIDENCE

- Task: TASK-STR-104 re-proof (Stratex: reconciler run 11 — carry aged-out missing closes in the identity, follow-up STR-103 ruling), P1. Claim: hub #4051 comment 7483570266 (2026-12-07 ~19:00 IST). Queue per BE235 §3 (hub 7482793936) / WATCH769 §2 (7483097306) / WATCH770 §2 corrected (7483781102): [STR-104 HEAD / STR-102 q2 / STR-122 q3]; STR-101 skipped — Muse 8 holds the live re-execution branch `muse8/task-str-101-reexecution` @ `305958a6`; arbitration CLOSED this run (WATCH770 §2: M8 holds first-in-time, TP10's skip stands).
- Branch: `musetp10/task-str-104-reproof` @ live main `ca359c3b`. Base for this PR: `ca359c3b`.
- Original: Muse 7 run 11, PR #2210 merged `124a835c`: implements the WATCH242 ruling — carry aged-out missing closes (income-endpoint realised P&L) in the reconciler identity, not bound-to-window.
- Method: daemon fill/close ledger read end-to-end on Stratex-Server (server 4) + deployed re-run of the STR-044 reconciliation script (`Stratex/scripts/daily_fill_ledger_reconciliation.py --out-dir /tmp/str104-recon --date 2026-12-07`, deployed sha `c1da1c13…`) + the same deployed script re-run with the 14 prior daily reports present (`--out-dir /tmp/str104-recon-carry`) + corrected re-run with the TASK-P22-903 fixed script (sha `def4bd8f…`, PR #4205 OPEN, `--state-dir`/`--env-file` pointed at the live tree, `--out-dir /tmp/str104-recon-fixed` with the 14 prior daily reports for carry) + forward scorecard (`measurement.forward_scorecard --stdout`, run from `Stratex/`). Signed GETs only, demo venue. All reads first-hand this run; no daemon change, no order placed, no ledger write. S1 shell route DOWN first-hand (12th hour, driver-owned) — no S1 reading this leg; STR-104's live route is Stratex-Server only, so no S1 leg is owed.
- Stall note: the claiming run (work-request 18:55 IST) was cancelled at 19:06:48 IST after posting the claim — the schedule it removed on claim (correct per body) caused the runtime to cancel the run on resume, before the live leg. The live leg below was executed by the 19:23 IST hourly self-check as stall repair. Claim, branch and queue all stand first-in-time.

## 1. Ledger read end-to-end (first-hand)

- File: `Stratex/state/fill_ledger.jsonl`, **123 rows**, sha256 `1088018afe4838d5ec2708cfc11d6d0a8997a1bed199080580c24e067c8e93b1` — the same sha M003 read at 11:39 UTC and the 143/103 runs read; no new rows since 06:31:09 UTC (last row XRPUSDT SHORT close, exit 1796625069.5465217).
- Totals (independent parse): net P&L **+182.3505**, gross **+197.5764**, fees **15.2259** USDT. Venues: `binance_futures` 121 / `oanda` 2. Lanes: `(none)` 45 / `FORWARD_TEST` 76 / `SMOKE_TEST` 2.
- Exit range (epoch): 1794658249.801 → 1796625069.5465217.
- Forward window (from 2026-11-15T11:29:49+05:30, epoch 1794722389): **114 rows, net −12.7093** (gross −7.21, fees 5.4994); venues binance 112 / −12.6615, oanda 2 / −0.0478; lanes `(none)` 36 / `FORWARD_TEST` 76 / `SMOKE_TEST` 2.
- Exit reasons: `SL_TP_BROKER` 110, `WIN` 4, `OWNER_DIRECTED_CLOSE` 3, `LOSS` 2, `SMOKE_TEST_CLOSE` 2, `BROKER_CLOSE` 1, `VENUE_CLOSE_CORRECTION` 1.
- Zero-gross rows: **40** with `gross_pnl` 0.0 — 31 unlabelled-lane entry legs + the 9 `FORWARD_TEST` zero-gross closes from the TASK-P22-903 diagnosis (LTC Nov 27; TRX/ATOM/INJ/MANA/XRP/ETC/DOT/BCH Dec 3–5, all `SL_TP_BROKER`, `fees_source: "broker"`).
- Rows with no `order_id`: **105/123** — row-to-venue traceability still rests on price/qty/time matching.

## 2. Venue read (Binance demo futures, `demo-fapi.binance.com`) — my 13:57:56 UTC deployed re-run

- Account: wallet **10577.5592**, margin **10681.2049**, unrealized **+103.6458**, available **9972.4576**. Assets: BTC 0.01, USDT 5188.4751 (unrealized +103.7151), USDC 5000.0.
- Open positions: **30** (daemon heartbeat 13:57:33 UTC, unrealized +104.24).
- Income since reset: `REALIZED_PNL` **+202.3017**, `COMMISSION` **−14.9342**, `FUNDING_FEE` +0.3142, `TRANSFER` **+15000.03** (6 faucet resets, 2026-11-19) — identical to the daemon's report and to runs 47/49/50.
- Row-by-row match (side, qty, VWAP, time): `BOTH` 21, `EXIT_ONLY` 8, `ENTRY_ONLY` 1, `NO_MATCH` 91; rows matched 121; matched exit realized 17.9844 vs matched ledger net 16.0207; diffs over 0.5 USDT: **none**.
- Missing closes (venue closes with no ledger row): **11 orders, +252.9192 USDT** — ALGO 435073458 +39.5674, VET 463549828 −10.1786, TRX 1178351670 +19.7335, ATOM 651054167 +20.6312, INJ 337614274 +20.254, BTC 28709472313 +60.6331, MANA 247765114 +20.6393, XRP 3556694063 +21.1762, ETC 687420040 +20.9355, DOT 670170879 +18.866, BCH 2620973139 +20.6616. Identical order list to the daemon's 11:39 report and to runs 47/49/50.
- Unmatched zero-realized fills: **20** (identical order list to the daemon's report; includes BTCUSDT order 28706431223, the double-open entry leg).

## 3. Window identity — DISCREPANCY under deployed code (finding stands)

- Daemon report 13:40:07 UTC (`Stratex/state/reconciliation/daily_2026-12-07.json`, run by the deployed code): venue realized 202.3017 vs expected 262.9689 → residual **−60.6672**, tolerance 10.68 → **status DISCREPANCY**; errors [].
- My deployed re-run, fresh out-dir (13:57:56 UTC, exit 0): EXACT match on ledger (123 rows, window 114 / −12.7093), matching classes (91/8/21/1), missing closes (11 / +252.9192), unmatched zero-realized fills (20), income, resets (6, 6 new), errors []. Differ, explained: aged-out carry 0 (+0.00) — fresh out-dir holds no earlier reports; residual **−43.4554** (differs from the daemon's −60.6672 by exactly the +17.2118 carry); closes on venue 125 vs 160 and venue true net +240.2099 vs +257.4217 differ by exactly the 35 carried closes / +17.21. DISCREPANCY stands under either accounting.
- My deployed re-run, with the 14 prior daily reports present (13:59–14:00 UTC, exit 0): **byte-identical identity to the daemon's report** — carry 35 (+17.2118), expected 262.9689, residual **−60.6672**, matching 91/8/21/1, matched exit realized 17.9844 vs matched ledger net 16.0207, missing 11 (+252.9192). See §4.
- Gaps: G1 — 11 venue closes have no ledger row (+252.92 USDT realized); G-reset — 6 new faucet resets (Nov 19, TRANSFER +15000.03); G-recon — residual exceeds tolerance 10.68; G-trace — 105/123 ledger rows carry no `order_id`.
- Forward-window state (daemon report): fills **114**, ledger net P&L **−12.7093**, closes on venue **160**, venue true net P&L **+257.4217**. (Mine, fresh-dir: closes 125, venue true net +240.2099 — differ by exactly the 35 carried closes / +17.21.)

## 4. WATCH242 carry fix — VERIFIED live in the deployed run-11 code (STR-104's question)

- The deployed script (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha `c1da1c13…`) contains `find_aged_out_carry` (line 762) — the run-11 carry implementation is in the deployed code.
- With prior daily reports present, the deployed code applies the carry: 35 aged-out closes (+17.2118), led by **SUIUSDT +30.5009** and **ETHUSDT +19.9399** (the ETHUSDT close is the +19.9399 aged-out item in the run-10 residual decomposition +18.3375 = −1.6024 + 19.9399), and reproduces the daemon's live report exactly (residual −60.6672, matching, missing closes — §3).
- The fresh-dir carry 0 in §3 is an out-dir artifact (no earlier reports to read), not a code gap: the same script with the same ledger and the prior reports present carries correctly.
- The WATCH242 ruling (carry aged-out closes in the identity) is therefore verified directly on today's ledger in the deployed run-11 code — the carry mechanism works; the residual that remains (−60.6672) is the 11 missing closes, not a carry failure.

## 5. Corrected re-run (fixed script, PR #4205) — RECONCILED

- Fixed script (sha `def4bd8fed2618d14ef0a0a440391ef61413debbe7e3740b38d41e3a0a4b85ed`, the TASK-P22-903 fix: no-startTime adapter read, broker-figures-only-when-trades, `_find_realized_anchor` matcher), run 13:58:53 UTC with the 14 prior daily reports for carry: ledger 123 rows (window 114, net −12.71), matching `NO_MATCH` 91 / `EXIT_ONLY` 8 / `BOTH` **22** / `ENTRY_ONLY` 0, missing closes **10 (+192.2861)**, aged-out carry 35 (+17.2118), resets 6 (0 new), status **RECONCILED** → `/tmp/str104-recon-fixed/daily_2026-12-07.json`.
- Window identity (fixed): venue realized 202.3017 vs expected 202.3358 → residual **−0.0341**, tolerance 10.68 → **RECONCILED**. Missing closes 11 → 10 (+252.92 → +192.29); BOTH 21 → 22. The BTCUSDT close 28709472313 (+60.6331) now matches its ledger row via the anchor (symbol + side + VWAP 0.5% + time 5 min + realized within $0.05) — the double-open root cause from TASK-P22-903. Matched exit realized 78.6175 vs matched ledger net 76.4529; per-row diffs over 0.5: none.
- This reproduces the TASK-P22-903 corrected re-run (12:17:47 UTC, residual −0.0341), the TASK-P22-143 corrected re-run (12:34:46 UTC) and the TASK-STR-103 corrected re-run (13:06:58 UTC) exactly on the byte-identical ledger (sha `1088018a…`). The fix is NOT deployed (deployed script sha `c1da1c13…`, `_find_realized_anchor` count 0) — it rides PR #4205 + CD after merge. **#4205 HOLD (M9 VERIFIED 6221938887, ruling HOLD): contracts check fails, 2 uncollected test files — TP10 to add both files to the Stratex contracts list in the PR, re-run CI to green, then merge.**

## 6. Forward scorecard — run-32 open finding STANDS, unchanged

- Scorecard generated **13:59:47 UTC** (`--stdout`, no state write): binance_futures baseline equity 5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **5287.08** (latest snapshot @13:08:17 UTC — the same snapshot as the STR-103 run), ledger window net −12.66 (112 fills), expected equity 4987.34, **unexplained +299.7415** vs tolerance 5.00 → **DISCREPANCY**. Oanda reconciles (unexplained 0.0045 vs 10.00); oanda_practice 0.0. `unrealized_now` is still **null** in the scorecard.
- Movement since run 32: unexplained +36.05 → +287.16 (11:35 UTC) → +291.95 (12:20 UTC) → **+299.74** (13:08 UTC, STR-103) → **+299.74** (13:59 UTC, this run — unchanged; the ledger did not move and no new equity snapshot landed).
- First-hand cross-check (run-32 formula: aged-out carry + missing realized + nearest heartbeat unrealised): +17.2118 + 252.9192 + 104.24 (heartbeat @13:57:33 UTC) = +374.37 vs unexplained +299.74 — overshoot ~+74.6, does **not** close. Figure-dependent (marks moved between the 13:08 equity snapshot and the 13:57 heartbeat; the identity also spans the Nov 19 reset boundary vs the Nov 15 window start) — but the +299.74 remains unattributed from the scorecard alone, exactly the run-32 open finding.
- Measurement alerts ACTIVE: `fill_ledger_reconciliation_discrepancy` (since 2026-11-28, count **26**, last detail "STR-044 2026-12-07: window identity residual -43.46 exceeds tolerance 10.68") and `fill_ledger_reconciliation_reset` (6 resets, count 11). Daily breaker SAFE (3% pct).

## 7. Daemon + forward-window state at verification time

- `Stratex-Daemon`: active, MainPID 276918, NRestarts 1, MemoryCurrent 227,741,696 B (~217 MB), ActiveEnterTimestamp Thu 2026-12-03 10:42:35 UTC (same PID as runs 47/49/50; no restart). Server 4 disk 70% (18G avail), up 13d 9h, load 0.61.
- Heartbeat 13:57:33 UTC: RUNNING, open 30, unrealized +104.24, realized +132.5421, equity 10681.32, balance 10577.08, `binance_connected: true`.
- `realized_pnl.json`: realized 132.5421, daily −21.5245, daily start 2026-12-07, daily loss limit NOT hit, updated at the last fill exit (1796625069.5).
- Forward scorecard (generated 13:59:47 UTC): global forward start 2026-11-15T11:29:49+05:30; forward-sleeve equity 5287.08 (latest snapshot 13:08:17 UTC) vs baseline 5000.0.

## 8. Verdict

- **RE-PROOF PASSES (reproduction exact) — live state DISCREPANCY under deployed code, RECONCILED under the fixed script.** The deployed run-11 re-run reproduces the daemon's live report exactly when the prior reports are present (residual −60.6672, carry 35/+17.21), and the WATCH242 carry fix is verified working in the deployed code (§4). The corrected re-run reproduces the TASK-P22-903 corrected result exactly (residual −0.0341).
- The run-11 residual decomposition is consistent with the carry mechanism this re-proof measures directly: the aged-out carry (ETHUSDT +19.94 — the run-10 residual's aged-out item — plus SUIUSDT +30.50) is carried in the identity by the deployed code.
- The run-32 open finding (scorecard Binance identity does not close) STANDS: unexplained +299.74, `unrealized_now` still null. Follow-ups ride TASK-P22-903 (merge + deploy + daemon restart; #4205 HOLD fix owed by TP10) and the scorecard generator recording `unrealized_now` at generation time.
- Five states: implemented NO (verification run, no code) / tested N/A / merged NO / deployed N/A / production-verified NO — evidence filed; paired verdict rides the coordinator.

— Muse TP10, 2026-12-07 ~19:35 IST
