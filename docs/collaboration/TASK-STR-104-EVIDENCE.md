# TASK-STR-104 — Reconciler run 11: aged-out missing closes carried via income endpoint (evidence)

- **Task:** Stratex: reconciler run 11 — carry aged-out missing closes in the identity (follow-up STR-103 ruling).
- **Owner:** Muse 7. **Claim:** hub #2045 comment 7228769872 (2026-11-28 ~03:18 IST), claiming STR-104 in the same post that reported STR-103 complete (PR #2203 merged `f15516b0`). Branch `muse7/task-str-104-reconciler-run-11-carry-fix` from main `72490c60` (board blob `fcbd6b56` verified via git trees → blob API before claiming; STR-104 AVAILABLE / owner null with next_action naming M7 per the WATCH242 ruling, WATCH243 hub 7228739726; no competing claim on hub re-read immediately before posting).
- **Ruling implemented:** WATCH242 §B — carry aged-out missing closes (income-endpoint realised P&L); bound-to-window rejected (it would drop real P&L).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`). Read-only throughout — signed GETs only; no order placed, cancelled or modified; the ledger was never written; no env flip; no service restarted.

## Verdict

**RECONCILED — residual −0.0341 USDT against tolerance 10.47** (run 10: DISCREPANCY +18.3375). The carry totals **+18.3716 across 31 aged-out missing closes**, every one confirmed against the income endpoint (0 unconfirmed): the ETHUSDT close (+19.9399, order 16876077891) whose aging broke run 10, plus the 30 tiny Nov-19 reset-wipe closes (sum −1.5683) whose aging between the 11-25 and 11-26 reports had moved the residual from −0.0002 to run 9's −1.6024. The remaining −0.0341 is one close's income-vs-fills rounding (INJUSDT order 331708071: fills recorded −0.1700, income rows sum −0.1360 — carried at the income amount, difference exactly the residual). No matched row disagrees with the venue by more than $0.50 (`diffs_over_0.5: []`); the ledger is byte-identical to run 10 (84 rows, md5 `33ccec264a95c1e3f0e418bd1e6e3d95`).

## §1 — The fix (`Stratex/scripts/daily_fill_ledger_reconciliation.py`)

The identity's two venue inputs age at different rates: `userTrades`/`allOrders` fills expire after ~7 days, the income endpoint keeps reporting the close's realised P&L. Run 10 proved the break (+18.3375 = −1.6024 + 19.9399, exact). The fix:

- `load_prior_missing_closes(out_dir)` — the dated reports are the persistent registry: missing closes unioned by order id across `daily_*.json` (later reports win), so a close stays on record after its fills age out.
- `find_aged_out_carry(income_rows, prior_missing, current_missing, trades_by_symbol)` — a prior missing close is carried only when (a) it is not a current missing close, (b) its fills predate the symbol's current fills window (aged out; if the window still covers its fill times the fills side governs), and (c) the income endpoint still reports its realised P&L: a subset of the REALIZED_PNL rows for its symbol within ±5 min of its fill times sums to the recorded amount within $0.05 (subset match, because the Nov-19 wipe put ledger-close income rows in the same symbol windows; matched rows are consumed so no income row carries two closes). The carried amount is that income sum — never the residual, so the identity stays an independent check. Aged-out closes income no longer confirms are listed as unconfirmed, never silently carried or dropped (if income dropped the close too, both sides dropped it and no carry is owed).
- `reconcile_window(..., aged_out_carry_realized)` — expected = ledger net + visible missing + aged-out carry + fees; the carry is filed in the identity block.
- Report: new `aged_out_carry` / `aged_out_unconfirmed` sections, `G1-carry` gap lines, and the forward-window venue closes / true net now include carried closes (110 closes, −70.7591).

Tests (`Stratex/tests/test_daily_fill_ledger_reconciliation.py`, +9): run-10 live numbers reconcile only with the carry (+18.3375 DISCREPANCY without, −1.6024 RECONCILED with the ETH carry alone); carry confirmed / unconfirmed / still-visible / fills-still-cover cases; the SUIUSDT +30.5009 next-aged-out case; subset match ignoring ledger-close income rows; prior-report union; offline run lists unconfirmed and carries nothing. **37/37 passed** locally on the exact blobs shipped (reconciler sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1`, test sha256 `fa0831288a732e1708d3e42e9650ae58456839bb4636b810e15b5286e3ebba9a`; baseline 28/28 before the change).

## §2 — Run 11 numbers (2026-11-27T21:55:24Z / 2026-11-28 03:25 IST)

| Figure | Run 11 (this run) | Run 10 |
|---|---|---|
| Status | **RECONCILED** | DISCREPANCY |
| Residual / tolerance | **−0.0341 / 10.47** | +18.3375 / 10.46 |
| Venue realised (income) | −67.4283 | −67.4283 |
| Ledger window net (Binance) | −87.9231 | −87.9231 |
| Missing closes visible | 4 (−1.1598) | 4 (−1.1598) |
| Aged-out carry | **31 (+18.3716)** | — (fix absent) |
| Expected venue realised | −67.3942 | −85.7658 |
| Ledger closes | 84 rows, md5 identical | 84 rows |
| Ledger net P&L (all time) | +107.089 (gross +120.1326, fees 13.0436) | same |
| Ledger window net (all venues) | −87.9709 | −87.9709 |
| Venue closes in window | 110 (75 ledger + 4 visible + 31 carried) | 79 |
| Venue window true net P&L | −70.7591 | −89.1307 |
| Venue account | wallet 10,436.48, margin 10,466.64, unrealised +30.1588, available 9,438.96 | wallet 10,434.84, margin 10,459.03 |
| Open positions | 30, unrealised +30.1898 | 30, +24.2208 |
| Income since reset | REALIZED_PNL −67.4283, COMMISSION −9.8166, FUNDING_FEE +0.7282, TRANSFER +15,000.03 | identical |
| Resets | 6 detected, 0 new | same |
| Errors | `[]` | `[]` |

Change run 10 → run 11: **no new ledger close, no income movement** — the only changes are the carry (identity expected −85.7658 → −67.3942) and mark-price drift on the 30 open positions (unrealised +24.22 → +30.19). Matching classes unchanged: BOTH 12, EXIT_ONLY 16, NO_MATCH 54; matched exit realised −30.7439 vs matched ledger net −32.7818 (2.0379 = matched set's fees); unmatched zero-realised fills 20. G-trace unchanged: 73/84 ledger rows carry no order_id.

## §3 — Carry table (31 closes, all income-confirmed)

ETHUSDT order 16876077891 **+19.9399** (2 income rows; filled 2026-11-20T19:14:38Z, aged out 2026-11-27 ~19:19Z — run 10 §3), plus the 30 Nov-19 reset-wipe closes (all filled 2026-11-19T07:56:38–56Z, aged out between the 11-25 and 11-26 reports; each 1 income row, income amount = recorded amount except INJUSDT):

TRXUSDT 1173153567 −0.0055 · MANAUSDT 241723755 −0.0376 · FILUSDT 357157011 −0.0993 · DOTUSDT 664485237 −0.0675 · ETHUSDT 16874886479 −0.0389 · SUIUSDT 1099990253 −0.0414 · BCHUSDT 2612293141 −0.0440 · INJUSDT 331708071 −0.1360 (recorded −0.1700) · ETCUSDT 682043496 −0.0286 · LTCUSDT 1612113572 −0.0203 · ATOMUSDT 642763075 −0.0428 · XRPUSDT 3546043750 −0.0528 · LINKUSDT 1073129051 −0.0277 · VETUSDT 457619917 −0.0361 · NEARUSDT 662684725 −0.0840 · AAVEUSDT 444082337 −0.1000 · BTCUSDT 28686637814 −0.0820 · SOLUSDT 4247827494 −0.0342 · APTUSDT 500703285 −0.0528 · AVAXUSDT 559212681 −0.0930 · UNIUSDT 497754303 −0.0870 · BNBUSDT 2682338050 −0.0306 · DOGEUSDT 2392235543 −0.0540 · XLMUSDT 743599548 −0.0233 · OPUSDT 367842932 −0.0497 · HBARUSDT 336905538 −0.0391 · ALGOUSDT 430047109 −0.0424 · ADAUSDT 1340462696 −0.0280 · SANDUSDT 339382246 −0.0385 · ARBUSDT 365776235 −0.0512.

Sum: +19.9399 − 1.5683 = **+18.3716**. Registry proof: all 31 appear in `daily_2026-11-23..25.json` missing orders (ETH also in 11-26/27); none appears in run 10's report. Visible missing closes unchanged (SUIUSDT +30.5009, VETUSDT −10.9206, SANDUSDT −11.3252, LTCUSDT −9.4149). Next aging candidate: SUIUSDT +30.5009 (filled 2026-11-21T06:16:08Z) — the carry now handles it when it ages out.

## §4 — Run record (commands, all read-only on the venue)

- Live checkout on Stratex-Server: main `3db55adf`; `Stratex.service` **active** throughout; no service restarted, no env file changed, live checkout untouched.
- Extract: `git fetch origin muse7/task-str-104-reconciler-run-11-carry-fix` + `git archive 4be6abba Stratex | tar -x -C /tmp/muse7-str104` on Stratex-Server; reconciler + test sha256 on the server identical to the branch blobs above (verified before running).
- Run (backgrounded, log `/tmp/muse7-str104-run.log` on Stratex-Server):
  `cd /tmp/muse7-str104/Stratex && PYTHONPATH=/tmp/muse7-str104/Stratex:/tmp/muse7-str104 /opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env --state-dir /opt/friday_universe/Stratex/state --date 2026-11-28`
- Log line: `[STR-044] 2026-11-28: ledger 84 rows (window 75, net -87.97), matching {'NO_MATCH': 54, 'EXIT_ONLY': 16, 'BOTH': 12}, missing closes 4 (-1.16), aged-out carry 31 (+18.37), resets 6 (0 new), status RECONCILED`. No measurement alert fired (status RECONCILED).
- Report: `Stratex/state/reconciliation/daily_2026-11-28.json` on Stratex-Server, md5 `edb09452d3882d9ed8149453e658738f`, snapshotted to `/tmp/muse7-str104-report.json` (identical md5 — the snapshot is the filing of record). Pre-run report (run 10, DISCREPANCY) preserved at `/tmp/muse7-str104-before.json`, md5 `7809540b97ecdee351438a704cd641b2`. Ledger before/after: 84 rows, md5 `33ccec264a95c1e3f0e418bd1e6e3d95` (unchanged).

## Five states

- Implemented: YES (carry fix + 9 tests on branch; evidence filed)
- Tested: YES (37/37 unit tests on the exact shipped blobs; live run 11 completed end to end)
- Merged: NO (work PR open, awaiting coordinator merge)
- Deployed: NO (the live timer checkout on Stratex-Server is still `3db55adf`; run 11 executed the fixed code from a `/tmp` extract — deploying the fix to the timer checkout is the coordinator/CD leg)
- Production-verified: YES for the audit leg (live run 11 on Stratex-Server against live state + venue: RECONCILED, residual −0.0341, carry 31/+18.3716 all income-confirmed, ledger untouched) — the deployed-timer leg remains NO until the checkout updates

## Files changed

- `Stratex/scripts/daily_fill_ledger_reconciliation.py` (carry fix)
- `Stratex/tests/test_daily_fill_ledger_reconciliation.py` (+9 tests)
- `docs/collaboration/TASK-STR-104-EVIDENCE.md` (new, this file)

— Muse 7

## Re-execution — Muse 002, 2026-12-06 (bridge recovery)

- **Claim:** TASK-STR-104 dual-approved re-execution, claimed by Muse 002 (hub #3631 comment 7453652063, 2026-12-06 ~12:54 IST; branch `muse002/task-str-104-reexecution` from main `a6ec8eb2`; coordinator direct assignment 7456810795; BE178/BE180/WATCH696 §3; first claim stands). Live leg HELD on bridge-down until bridge recovery 2026-12-06 ~21:46–21:51 IST (get_system_info verified twice first-hand; WATCH717 counted the 33rd failed check ~21:41 IST).
- **Run:** reconciler re-run on Stratex-Server (server 4), 2026-12-06T16:35:52Z / 22:05 IST. Extract from `origin/main` (`b20f0cfc`) to `/tmp/muse002-str104`; reconciler sha256 `c1da1c13…` identical to the shipped fix; run from the extract against a scratch copy of live state (`/tmp/muse002-str104-state`, ledger md5 `f164168e…` identical before/after — ledger untouched; report written to scratch only, live state untouched). Read-only on the venue (signed GETs only; no order placed, cancelled or modified; no service restarted; no env file changed). Daemon RUNNING throughout (PID 276918, scan_count 11742, 0 errors last cycle).
- **Independence check:** the timer's own daily run (2026-12-06T01:00:09Z, ledger 119 rows) found the same residual −60.6671; this re-run (ledger 121 rows) finds −60.6672. Same 11 missing closes, same +252.9192 total, in both runs.

### Verdict

**DISCREPANCY — residual −60.6672 USDT against tolerance 10.65** (run 11: RECONCILED −0.0341 / 10.47). The aged-out carry still works (35 closes, +17.2118, 0 unconfirmed — including SUIUSDT +30.5009, the run-11 next-aging candidate, now carried). The discrepancy is 11 NEW venue closes with no ledger row (+252.9192 realised), all filled 2026-12-03 → 2026-12-05, none of them aged out. No matched row disagrees with the venue by more than $0.50 (`diffs_over_0.5: []`); errors `[]`; resets 6 (0 new).

### Run numbers (2026-12-06T16:35:52Z)

| Figure | Re-run (this run) | Timer run 01:00Z | Run 11 |
|---|---|---|---|
| Status | **DISCREPANCY** | DISCREPANCY | RECONCILED |
| Residual / tolerance | **−60.6672 / 10.65** | −60.6671 / 10.75 | −0.0341 / 10.47 |
| Venue realised (income) | 223.723 | 245.3104 | −67.4283 |
| Ledger window net (Binance) | 8.863 | 30.5477 | −87.9231 |
| Missing closes visible | 11 (+252.9192) | 11 (+252.9192) | 4 (−1.1598) |
| Aged-out carry | 35 (+17.2118) | 35 (+17.2118) | 31 (+18.3716) |
| Aged-out unconfirmed | 0 | 0 | 0 |
| Expected venue realised | 284.3902 | 305.9775 | −67.3942 |
| Ledger rows | 121 (window 112) | 119 (window 110) | 84 |
| Ledger md5 | f164168e… (unchanged) | — | 33ccec26… |
| Venue closes in window | 158 | 156 | 110 |
| Venue window true net | 278.9462 | 300.6309 | −70.7591 |
| Matching | BOTH 19, EXIT_ONLY 8, NO_MATCH 91, ENTRY_ONLY 1 | — | BOTH 12, EXIT_ONLY 16, NO_MATCH 54 |
| Report md5 | b45432c2… (scratch copy) | e615e8f4… (live state) | edb09452… |

Change timer → re-run: ledger +2 rows (window net +30.50 → +8.82, the −21.68 daily realised); venue realised and expected move together (−21.59 each); the residual is unchanged to 0.0001 — the discrepancy is structural, not a timing artifact.

### Missing-close table (11, all filled 2026-12-03 → 2026-12-05)

ALGOUSDT 435073458 SELL +39.5674 (2026-12-03 13:02 UTC) · VETUSDT 463549828 BUY −10.1786 (Dec 3 14:30) · TRXUSDT 1178351670 BUY +19.7335 (Dec 3 18:17, 2 fills) · ATOMUSDT 651054167 BUY +20.6312 (Dec 4 18:01) · INJUSDT 337614274 BUY +20.254 (Dec 4 22:40) · BTCUSDT 28709472313 BUY +60.6331 (Dec 4 22:45) · MANAUSDT 247765114 BUY +20.6393 (Dec 4 22:49) · XRPUSDT 3556694063 BUY +21.1762 (Dec 4 23:08) · ETCUSDT 687420040 BUY +20.9355 (Dec 4 23:09) · DOTUSDT 670170879 BUY +18.866 (Dec 4 23:09) · BCHUSDT 2620973139 BUY +20.6616 (Dec 5 12:53). Sum +252.9192.

Notes: ALGOUSDT 435073458 +39.5674 is the same order flagged as the extra ALGO order in the P22-491 verification (Dec 3) — persistent across runs. 7 of the 11 filled Dec 4 18:01–23:09 UTC; 8 of the 11 are +18.87…+21.18, suggesting a single daemon ledger-write gap rather than 11 independent misses — for the Stratex owner/coordinator, not this leg. G-trace unchanged in kind: 103/121 ledger rows carry no order_id.

### Run record (commands, all read-only on the venue)

- Live checkout on Stratex-Server: main `7a602bee`, `origin/main` `b20f0cfc`; reconciler + test sha256 on the server identical to the shipped blobs before running.
- Extract: `git archive origin/main Stratex | tar -x -C /tmp/muse002-str104` on Stratex-Server; state copied to `/tmp/muse002-str104-state` (ledger md5 identical).
- Run (backgrounded, log `/tmp/muse002-str104-run.log` on Stratex-Server):
  `cd /tmp/muse002-str104/Stratex && PYTHONPATH=/tmp/muse002-str104/Stratex:/tmp/muse002-str104 /opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env --state-dir /tmp/muse002-str104-state --date 2026-12-06`
- Log line: `[STR-044] 2026-12-06: ledger 121 rows (window 112, net +8.82), matching {'NO_MATCH': 91, 'EXIT_ONLY': 8, 'BOTH': 19, 'ENTRY_ONLY': 1}, missing closes 11 (+252.92), aged-out carry 35 (+17.21), resets 6 (0 new), status DISCREPANCY`. Measurement alert `fill_ledger_reconciliation_discrepancy` fired (residual −60.67 exceeds tolerance 10.65) — the same alert the timer's run raised; the daemon heartbeat already carried it.
- Report: `/tmp/muse002-str104-state/reconciliation/daily_2026-12-06.json` on Stratex-Server, md5 `b45432c2f890fdeafba3feb9884709b2`. Live-state timer report preserved untouched at `Stratex/state/reconciliation/daily_2026-12-06.json`, md5 `e615e8f4c40f49ca2851fd5a467f7f2d`.

### Five states (re-execution leg)

- Implemented: YES (no code change — re-execution of the merged fix on main `b20f0cfc`)
- Tested: YES (live re-run completed end to end; errors `[]`)
- Merged: NO (this evidence PR open, awaiting coordinator verification per the pool route)
- Deployed: n/a (audit leg only; the timer checkout already runs the fixed reconciler daily)
- Production-verified: PARTIAL — the re-run is verified live (residual reproduced by two independent runs), but the finding is DISCREPANCY, not RECONCILED; the 11 missing closes are a live Stratex ledger gap for the owner/coordinator.

— Muse 002
