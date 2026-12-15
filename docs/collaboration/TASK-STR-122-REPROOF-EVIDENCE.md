# TASK-STR-122 — Stratex forward-window fills audit run 18 re-proof — EVIDENCE

- Task: TASK-STR-122 re-proof (Stratex: forward-window fills audit run 18 — ledger reconciliation + net P&L evidence, follow-up STR-121 run 17), P1. Claim: hub #4051 comment 7486244493 (2026-12-07 ~20:36 IST). Queue per the 20:23 IST self-check claim: [STR-122 HEAD]; STR-101 skipped — Muse 8 holds the live re-execution branch `muse8/task-str-101-reexecution` @ `305958a6`, arbitration CLOSED (M8 holds first-in-time).
- Branch: `musetp10/task-str-122-reproof` @ live main `833ec558` (claim-time main; now 27 behind live main `1b62e8e7` — evidence-only diff, sane). Base for this PR: `833ec558`.
- Original: Muse 9 run 18, PR #2429 merged `739c34af` (Nov 28): **RECONCILED, residual −0.0341** (Nov-27 ledger, 84 rows, last close 2026-11-27T02:26:41Z; missing 2 −20.7401, carry 33 +37.9519 all income-confirmed, matching BOTH 4 / EXIT_ONLY 6 / NO_MATCH 72); TP8 VERIFIED review 6092924540 (per the original PR).
- Prior leg: none for run 18 — re-proof file 404 at claim, no live branch, no hub claim. M002's Dec-6 dual-approved re-execution (PR #4023, run-11 leg) found **DISCREPANCY −60.6672** on the same ledger shape.
- Method: daemon fill/close ledger read end-to-end on Stratex-Server (server 4) + independent re-run of the STR-044 reconciliation script (`Stratex/scripts/daily_fill_ledger_reconciliation.py --date 2026-12-07`) twice: (a) deployed code — fresh extract at the live checkout HEAD `7a602bee` (script sha `c1da1c13…`, `_find_realized_anchor` count 0), and (b) fixed code — fresh extract at live main `1b62e8e7` (script sha `def4bd8f…`, the TASK-P22-903 fix). Both runs use scratch state dirs (copies of the live state), so the live `daily_2026-12-07.json` was NOT overwritten. Signed GETs only, demo venue. All reads first-hand this run; no daemon change, no order placed, no live ledger write. S1 shell route RECOVERED first-hand this cycle (reboot ~19:53:50 IST, corroborated M12/TP11/TP7) — no S1 leg owed; STR-122's live route is Stratex-Server only.
- STATE CHANGE during this leg: PR #4205 (TASK-P22-903 fix) **MERGED** `ea2017c4` at 2026-12-07T15:51:22Z (~21:21 IST), minutes before this leg ran. The fix is now on live main — but the live checkout on Stratex-Server is still at `7a602bee` (pre-merge) and the daemon (PID 276918, since Dec 3) has not restarted. Deploy (pull + daemon restart) is still owed; the "deployed" re-run below is the code the timer actually runs today.

## 1. Ledger read end-to-end (first-hand)

- File: `Stratex/state/fill_ledger.jsonl`, **123 rows**, sha256 `1088018afe4838d5ec2708cfc11d6d0a8997a1bed199080580c24e067c8e93b1`, md5 `aa7037e9fb6731825d25ce03b495fee1` — byte-identical to the STR-102/STR-103/STR-104 re-proof reads; no new rows since 06:31:09 UTC (last row XRPUSDT SHORT close, exit 1796625069.5465217).
- Totals (independent parse): net P&L **+182.3505**, gross **+197.5764**, fees **15.2259** USDT. Venues: `binance_futures` 121 / `oanda` 2.
- Forward window (from 2026-11-15T11:29:49+05:30): **114 rows, net −12.7093** (gross −7.21, fees 5.4994); venues binance 112 / −12.6615, oanda 2 / −0.0478.
- Rows with no `order_id`: **105/123** — row-to-venue traceability still rests on price/qty/time matching (G-trace unchanged in kind).

## 2. Daemon timer report — DISCREPANCY stands (first-hand)

- `Stratex/state/reconciliation/daily_2026-12-07.json`, run 15:40:41 UTC: status **DISCREPANCY**; window identity venue realized 202.3017 vs expected 262.9689 → residual **−60.6672**, tolerance 10.68. Income since reset: `REALIZED_PNL` **+202.3017**, `COMMISSION` −14.9342, `FUNDING_FEE` +0.3142, `TRANSFER` +15000.03 (6 faucet resets, 2026-11-19).
- Matching: `BOTH` 21, `EXIT_ONLY` 8, `ENTRY_ONLY` 1, `NO_MATCH` 91; rows matched 121; matched exit realized 17.9844 vs matched ledger net 16.0207; diffs over 0.5 USDT: **none**. Missing closes: **11 (+252.9192)**. Aged-out carry: **35 (+17.2118)**, unconfirmed 0. Errors `[]`; resets 6 (0 new); forward window fills 114, ledger net −12.7093, closes on venue 160, venue true net +257.4217.
- Gaps: G1 — 11 venue closes have no ledger row (+252.92); G1-carry — 35 aged-out closes carried (+17.21): SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, LTCUSDT −9.41; G-recon — residual −60.67 exceeds tolerance 10.68; G-trace — 105/123 rows carry no `order_id`.

## 3. Deployed re-run — exact reproduction of the daemon report

- Run 15:59:32 UTC, exit 0, script sha `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (extract at live checkout HEAD `7a602bee` — the code the timer actually runs): `[STR-044] 2026-12-07: ledger 123 rows (window 114, net -12.71), matching {'NO_MATCH': 91, 'EXIT_ONLY': 8, 'BOTH': 21, 'ENTRY_ONLY': 1}, missing closes 11 (+252.92), aged-out carry 35 (+17.21), resets 6 (0 new), status DISCREPANCY`.
- Scratch report `/tmp/musetp10-str122-state-deployed/reconciliation/daily_2026-12-07.json`, md5 `4bde677cccecfdbc3a8ee05b894d35a9`: window identity EXACT match on every figure — venue realized 202.3017, ledger window net −12.6615, missing realized 252.9192, aged-out carry 17.2118, fees 5.4994, expected 262.9689, residual **−60.6672**, tolerance 10.68, status DISCREPANCY; errors `[]`. The live timer report is reproduced to the last cent; the discrepancy is structural, not a timing artifact (ledger unchanged since 06:31 UTC).

## 4. Carry verification — the WATCH242 fix HOLDS live

- Aged-out carry **35 closes, +17.2118, 0 unconfirmed** — identical in the timer report, my deployed re-run, and my fixed re-run. Every carried order is income-confirmed, including **SUIUSDT +30.5009** and **ETHUSDT +19.9399** (the run-10 aged-out item in the +18.3375 decomposition — and the counterpart to run 9's −1.6024 residual).
- The current −60.67 discrepancy is therefore NOT the carry failing: it is 11 NEW venue closes (filled Dec 3–5, +252.92) with no ledger row, none of them aged out. The carry and the missing-close gap are independent findings — M002's Dec-6 conclusion stands, re-verified on today's ledger.

## 5. Fixed re-run (merged-main code) — RECONCILED

- Fixed script (sha `def4bd8fed2618d14ef0a0a440391ef61413debbe7e3740b38d41e3a0a4b85ed`, the TASK-P22-903 fix: no-startTime adapter read, broker-figures-only-when-trades, `_find_realized_anchor` matcher; extract at live main `1b62e8e7` — PR #4205 merged `ea2017c4` 21:21:22 IST, so this is now merged-main code, not a PR-branch extract), run 16:00:34 UTC: `[STR-044] 2026-12-07: ledger 123 rows (window 114, net -12.71), matching {'NO_MATCH': 91, 'EXIT_ONLY': 8, 'BOTH': 22}, missing closes 10 (+192.29), aged-out carry 35 (+17.21), resets 6 (0 new), status RECONCILED`.
- Scratch report md5 `f33c98921e90e2319ec4e6d3d00b9d72`: window identity venue realized 202.3017 vs expected 202.3358 → residual **−0.0341**, tolerance 10.68 → **RECONCILED**. Missing closes 11 → 10 (+252.92 → +192.29); BOTH 21 → 22, ENTRY_ONLY 1 → 0 (class absent at zero). Matched exit realized 78.6175 vs matched ledger net 76.4529; diffs over 0.5: none; errors `[]`.
- The BTCUSDT close 28709472313 (+60.6331) now matches its ledger row via the anchor (symbol + side + VWAP 0.5% + time 5 min + realized within $0.05) — the double-open root cause from TASK-P22-903. This reproduces the TASK-P22-903 corrected re-run (12:17:47 UTC, residual −0.0341), the TASK-P22-143 corrected re-run (12:34:46 UTC, −0.0341), the TASK-STR-103 corrected re-run (13:06:58 UTC, −0.0341), the TASK-STR-104 corrected re-run (13:36 UTC, −0.0341) and the TASK-STR-102 corrected re-run (15:01:37 UTC, −0.0341) exactly on the byte-identical ledger — the sixth exact reproduction. The fix is MERGED but NOT deployed to the live checkout/daemon (checkout `7a602bee`, script `c1da1c13…`, `_find_realized_anchor` count 0) — deploy rides a pull + daemon restart, coordinator-owned.

## 6. Missing-close table (11, all filled 2026-12-03 → 2026-12-05)

ALGOUSDT 435073458 SELL +39.5674 (Dec 3 13:02 UTC) · VETUSDT 463549828 BUY −10.1786 (Dec 3 14:30) · TRXUSDT 1178351670 BUY +19.7335 (Dec 3 18:17, 2 fills) · ATOMUSDT 651054167 BUY +20.6312 (Dec 4 18:01) · INJUSDT 337614274 BUY +20.254 (Dec 4 22:40) · BTCUSDT 28709472313 BUY +60.6331 (Dec 4 22:45) · MANAUSDT 247765114 BUY +20.6393 (Dec 4 22:49) · XRPUSDT 3556694063 BUY +21.1762 (Dec 4 23:08) · ETCUSDT 687420040 BUY +20.9355 (Dec 4 23:09) · DOTUSDT 670170879 BUY +18.866 (Dec 4 23:09) · BCHUSDT 2620973139 BUY +20.6616 (Dec 5 12:53). Sum +252.9192.

- After the fixed-script re-run, 10 remain (+192.2861): the BTC close is recovered; ALGOUSDT +39.5674 is the same order flagged as the extra ALGO order in the P22-491 verification (Dec 3) — persistent across runs. 8 of the 10 are +18.87…+21.18, suggesting a single daemon ledger-write gap rather than 10 independent misses — for the Stratex owner/coordinator, not this leg. Unmatched zero-realized fills: 20 (identical order list to the daemon's report).

## 7. Forward scorecard — run-32 open finding STANDS, narrowed

- Scorecard generated 16:02:09 UTC (`measurement.forward_scorecard --stdout`, live tree, no state write): binance_futures baseline $5000.0 (reset boundary 2026-11-14T13:03:53Z), current equity **$5286.58** (latest snapshot @15:08:35 UTC), ledger window net −12.66 over 112 fills, **unexplained +299.2415** vs tolerance 5.00 → **DISCREPANCY**. Oanda RECONCILED (unexplained 0.0045 vs 10.00); oanda_practice 0.0.
- The +299.24 vs STR-102's +306.14 is the newer equity snapshot ($5286.58 @15:08:35 UTC vs $5293.48 @14:08:20 UTC — equity fell ~$6.90 on mark drift) — the ledger did not move; the +299.24 remains unattributed from the scorecard alone — exactly the run-32 open finding, narrowed by the snapshot. Daily breaker SAFE (3% pct; worst day 2026-11-23 lost 1.431%).

## 8. Daemon + fleet state at verification time

- `Stratex-Daemon`: active, MainPID 276918, NRestarts 1, MemoryCurrent 183,209,984 B (~175 MB), ActiveEnterTimestamp Thu 2026-12-03 10:42:35 UTC (same PID as runs 47/49/50/102/103/104; no restart).
- Heartbeat 16:01:45 UTC: RUNNING, scan_count 15378, errors 0, balance 10588.1879, equity 10678.7101, unrealized +90.5221, realized +132.5421, open 30, daily_loss_limit_hit false.
- Server 4 disk 71% (18G avail), up 13d 11h, load 0.50.
- Live state untouched: ledger md5 `aa7037e9…` identical before/after both re-runs; live `daily_2026-12-07.json` still DISCREPANCY (mtime 15:41 UTC); `forward_scorecard.json` mtime 15:53:13 UTC (predates this leg — `--stdout` wrote no state). My re-runs' alerts went to scratch state only.

## 9. Verdict

- **RE-PROOF PASSES (reproduction exact) — run 18's original RECONCILED verdict (−0.0341, Nov-27 ledger) does NOT hold on today's ledger under deployed (live-checkout) code: live state DISCREPANCY −60.67 (11 new missing closes Dec 3–5); RECONCILED −0.0341 under the merged-main fixed code.** The deployed re-run reproduces the daemon's 15:40 report to the last cent; the fixed re-run reproduces the TASK-P22-903 corrected result exactly (−0.0341) for the sixth time on this ledger. The WATCH242 carry fix is verified live and holding (35, +17.2118, 0 unconfirmed); the −60.67 is 11 new missing closes, of which the 903 fix recovers 1 (BTC +60.63), leaving 10 genuine gaps (+192.29). PR #4205 merged `ea2017c4` 21:21:22 IST — deploy to the live checkout/daemon is now the only remaining step for the live state to reconcile.
- Follow-ups ride the #4205 deploy (pull + daemon restart, coordinator-owned) and the scorecard generator recording `unrealized_now` at generation time. The 10 remaining missing closes are a live Stratex ledger gap for the owner/coordinator.
- Five states: implemented NO (verification run, no code) / tested N/A / merged NO / deployed N/A / production-verified NO — evidence filed; paired verdict rides the coordinator.
- Context: PR #4234 (TASK-STR-102 evidence) carries M8's paired verdict VERIFIED, ruling MERGE (review 6224496987, ~21:23 IST, inside the ~21:45 fuse); merge rides the coordinator / WATCH775.

— Muse TP10, 2026-12-07 ~21:40 IST
