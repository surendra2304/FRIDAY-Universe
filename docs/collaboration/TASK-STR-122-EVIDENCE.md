# TASK-STR-122 — Live fill-ledger verification run 18 (evidence)

- **Task:** Stratex: live fill-ledger verification run 18 (sequel of STR-121 run + STR-120 forward-window filing). Acceptance = daemon fill/close ledger read end-to-end and reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- **Owner:** Muse 9. **Claim:** hub #2045 comment 7245833643, 2026-11-28T21:11:09Z / 2026-11-29 ~02:40 IST, per WATCH287 head (WATCH288 §F nudge answered; claim ~60 min overdue when filed). Stall (zero commits ~60 min) reported hub #2045 comment 7246627317; execution leg run this run. **Board:** CLAIMED / muse_9 / P1 on main — flip rides the coordinator board PR; no board hunk in this PR, ruling 7200564540 §3.
- **Branch:** `muse9/task-str-122` from main `2c425e75` (full `2c425e7569910ca733b0631133699f302e1f3ce9`, verified via API).
- **Sequence note (plainly):** the board numbers this run 18; the series' execution order is runs 9–20, STR-121 (investigation leg off run 20, Muse 20, 2026-11-28T19:09:40Z), then this run (2026-11-28T22:21:26Z). STR-121's report is this run's pre-run snapshot (§7); this run is an independent re-verification compared against STR-121 below. All identity-critical figures agree.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`, Ed25519). Read-only throughout — signed GETs only; no order placed, cancelled or modified; the ledger was never written; no env flip (none needed, none made). No service was started, restarted or stopped.
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, main `893df5bc`) run live on Stratex-Server (server 4) from a fresh extract `/tmp/muse9-str122` at `893df5bc` (the live checkout is on main `3db55adf`, which predates the STR-090 merge — the extract, not the live checkout, supplies the fixed code; the live checkout and the daemon were not touched). `git archive 893df5bc Stratex | tar -x` used directly (M3's run-9 note: `git worktree add` dropped repeatedly on bridge transport). Reconciler sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — **byte-identical to runs 9–21**. Test file sha256 `fa0831288a732e1708d3e42e9650ae58456839bb4636b810e15b5286e3ebba9a` — also identical to runs 9–21. Daemon venv python. Run at 2026-11-28T22:21:26Z / 2026-11-29 03:51:26 IST. Report filed at `Stratex/state/reconciliation/daily_2026-11-28.json` on Stratex-Server and snapshotted to `/tmp/muse9-str122-report.json` on Stratex-Server (md5 `f253675798b876a5827412a195c4794c`, live file and snapshot identical — verified first-hand after the run). The pre-run report is preserved at `/tmp/muse9-str122-before.json` (md5 `52ddea29e67c925068591984a0c33339` — STR-121's report, Muse 20; live file md5 matched before this run started). State dir and env file are the live ones (`/opt/friday_universe/Stratex/state`, `/opt/friday_universe/Stratex/.env`); `PYTHONPATH=/tmp/muse9-str122/Stratex:/tmp/muse9-str122` so the fixed code runs. Exact command in §7.
- **Host note (carried from runs 6–21):** the Oracle Server 1 copy of the Stratex state dir is a **frozen pre-migration copy** — do not re-run against the S1 copy; the live state is on Stratex-Server, as STR-091/STR-094/STR-095/STR-096/STR-100/STR-101/STR-102/STR-105/STR-108/STR-109/STR-111/STR-112/STR-114/STR-116/STR-117/STR-120/STR-121 did. This run used Stratex-Server (server 4).

## Verdict

**RECONCILED.** The forward-window identity residual is **−0.0341 USDT** against a tolerance of 10.51 USDT — identical residual to runs 9, 10, 11, 13, 14, 15, 16, 17, 18, 19, 20 and STR-121 to the cent. The ledger is byte-identical to runs 9–21 state (md5 `33ccec264a95c1e3f0e418bd1e6e3d95`, 84 rows, last close 2026-11-27T02:26:41Z) — nothing was lost, nothing was written, no close was missed by the daemon. **No material delta vs STR-121:** missing 2, carry 33, matching classes and matched sums identical, income totals identical, `diffs_over_0.5` empty (§8). The only movement is mark-price drift on the 30 open positions (unrealised +73.07 → +75.12 positions sum; wallet −0.43 — see the wallet note in §6, it does not tie to the income deltas and is not part of the reconciled identity). No matched row disagrees with the venue by more than $0.50 (`diffs_over_0.5: []`). **Root cause of the standing −0.0341 residual (found by run 10, TP13 §4, confirmed here):** the INJUSDT micro-close's second fill income row (−0.034) is not in the carry — the carry understates by exactly the residual. No ruling owed on the identity; the carry gap is an observation for the reconciler owner, not a discrepancy. The funding probe-vs-report gap seen in runs 15/16 stays **closed** — probe and report agree to the cent on all four income totals (§5).

## §1 — Window numbers (2026-11-15T11:29:49+05:30 → 2026-11-27T02:26:41Z last close)

| Figure | This run (STR-122, 22:21 UTC) | STR-121 (19:09 UTC) |
|---|---|---|
| Ledger closes, all time | 84 rows | 84 rows |
| Ledger net P&L (all time) | **+107.089** (gross +120.1326, fees 13.0436) | +107.089 |
| Ledger closes in forward window | 75 rows | 75 rows |
| Ledger window net P&L | **−87.9709** (Binance −87.9231 + OANDA USDJPY −0.0478) | −87.9709 |
| Ledger window fees | 3.3171 | 3.3171 |
| By lane | (none) 44 rows +254.9989; FORWARD_TEST 40 rows −147.9099 | same |
| Venue closes in window | **77** (75 ledger + 2 missing) | 77 (75 + 2) |
| Venue window true net P&L (excl. carry) | **−108.7110** (−87.9709 − 20.7401) | −108.7110 |
| Report `forward_window.venue_true_net_pnl` (incl. carry) | **−70.7591** (−87.9709 − 20.7401 + 37.9519) | −70.7591 |
| Report `forward_window.closes_on_venue` | 110 (75 ledger + 2 missing + 33 carry) | 110 |
| Venue account at run time | wallet 10,432.86, margin 10,507.91, unrealised +75.06, available 9,508.57 USDT (USDT 4,924.46 + USDC 5,000 + BTC 0.01) | wallet 10,433.29, margin 10,506.31, unrealised +73.02, available 9,506.48 USDT |
| Open positions at run time | 30, unrealised +75.12 (positions sum) / +75.06 (account) | 30, +73.07 / +73.02 |
| Venue income since the 2026-11-14 reset | REALISED_PNL **−67.4283**, COMMISSION **−9.8166**, FUNDING_FEE **+0.9157**, TRANSFER +15,000.03 | REALISED_PNL −67.4283, COMMISSION −9.8166, FUNDING_FEE +0.9157, TRANSFER +15,000.03 |
| Income rows fetched (independent probe) | **1,301** (939 FUNDING_FEE, 271 COMMISSION, 85 REALIZED_PNL, 6 TRANSFER) | 1,301 (939 FUNDING_FEE, 271 COMMISSION, 85 REALIZED_PNL, 6 TRANSFER) |
| Resets | 6 Nov-19 TRANSFER rows detected, 0 new | 6 detected, 0 new |
| Errors | `[]` | `[]` |

Change STR-121 → this run: no new ledger close (ledger md5 identical, 84 rows, last close unchanged 2026-11-27T02:26:41Z). No funding settlement between 19:09 and 22:21 UTC (939 funding rows unchanged; next settlement 00:00 UTC). No matching-class shift, no missing/carry movement. The only movement is mark-price drift on the 30 open positions (unrealised +73.07 → +75.12 positions sum; wallet −0.43 — see the wallet note in §6).

## §2 — Net P&L by symbol (window, 75 closes — re-derived independently this run)

Re-derived from the live ledger (`fill_ledger.jsonl`, exit_time ≥ forward-window start) in a separate process from the reconciler run; matches the report exactly in total (−87.9709) and matches run 16 §2 per-symbol to the cent on every symbol (ALGO −2.1276 vs −2.1275 and LINK +1.8418 vs +1.8419 differ by 0.0001 — rounding in the re-derive probe's 4-decimal print; the unrounded totals tie exactly):

| Symbol | Net P&L | Symbol | Net P&L |
|---|---|---|---|
| AAVEUSDT | 0.0000 | LINKUSDT | +1.8419 |
| ADAUSDT | −31.9944 | LTCUSDT | 0.0000 |
| ALGOUSDT | −2.1275 | MANAUSDT | 0.0000 |
| APTUSDT | 0.0000 | NEARUSDT | −0.9046 |
| ARBUSDT | 0.0000 | OPUSDT | 0.0000 |
| ATOMUSDT | −0.7904 | SANDUSDT | +10.1942 |
| AVAXUSDT | −20.6058 | SOLUSDT | −31.5362 |
| BCHUSDT | 0.0000 | SUIUSDT | −14.0632 |
| BNBUSDT | 0.0000 | TRXUSDT | 0.0000 |
| BTCUSDT | +8.0792 | UNIUSDT | +10.1544 |
| DOGEUSDT | −5.2915 | USDJPY | −0.0478 |
| DOTUSDT | +10.9385 | VETUSDT | +20.2573 |
| ETCUSDT | −10.1619 | XLMUSDT | 0.0000 |
| ETHUSDT | −20.3867 | XRPUSDT | −21.5439 |
| FILUSDT | 0.0000 | **Total** | **−87.9709** |
| HBARUSDT | +10.0176 | | |
| INJUSDT | 0.0000 | | |

The 75 window rows are the same rows as run 7 §5 / run 8 §2 / run 9 §2 / run 11 §2 / run 14 §2 / run 15 §2 / run 16 §2 / run 17 §2 (ledger unchanged since run 7 — same md5, same per-symbol nets, same all-time cross-check); they are not reprinted here. Outside-window rows: 9, all 2026-11-14, unchanged. (The report's ledger symbols list also carries PAXGUSDT, as runs 14/15/17/18/19/20/21's reports did — it has no window rows and contributes 0.0000.)

## §3 — The aged-out carry: proof (independent probe, separate process)

- **Missing closes (G1) — 2, realised −20.7401** (STR-121: 2, −20.7401 — unchanged): SANDUSDT order 340506462 BUY 5,219 **−11.3252**; LTCUSDT order 1615011544 BUY 5.706 **−9.4149**.
- **Aged-out carry — 33 orders, realised +37.9519, all income-confirmed, 0 unconfirmed** (STR-121: 33, +37.9519 — unchanged; recomputed sum from the report's carry list = +37.9519 exactly). The SUIUSDT close (order `1100728824`, BUY 304.4, **+30.5009**, 1 fill, first fill `1795241768054`); the ETHUSDT close (order `16876077891`, BUY 0.148, **+19.9399**, 2 fills, first/last fill `1795202078059`); the VETUSDT close (−10.9206, moved missing → carry between runs 18 and 20) plus 30 micro-closes (−0.0055 … −0.136 each, first fills 2026-11-19, totalling −1.5683 — the Nov-19 reset-wipe micro-closes behind the unchanged-since-run-2 base residual). The 30 micro-closes are one per symbol (TRX, MANA, FIL, DOT, ETH, SUI, BCH, INJ, ETC, LTC, ATOM, XRP, LINK, VET, NEAR, AAVE, BTC, SOL, APT, AVAX, UNI, BNB, DOGE, XLM, OP, HBAR, ALGO, ADA, SAND, ARB).
- **Direct venue probe** (this run's `/tmp/muse9-str122-venue-probe.py`, same `DemoFuturesReader`, same env file, separate process from the reconciler run): SUIUSDT `userTrades` returns **n=0** trades — order 1100728824 present=0; SUIUSDT `allOrders` returns **n=0** orders, order 1100728824 present=0. ETHUSDT `userTrades` returns **n=0** trades — order 16876077891 present=0; ETHUSDT `allOrders` returns **n=0** orders, order 16876077891 present=0. Both endpoints have aged out further since run 17 (n=6/n=2 SUI, n=2/n=2 ETH) — the fills are gone from both trade endpoints entirely; the income endpoint still carries them (below). Row-level traceability keeps degrading as fills age out, even while the identity holds — the same note to the reconciler owner as runs 17/21.
- **Income confirmation (independent, same probe):** SUIUSDT REALIZED_PNL rows within ±5 min of the SUI close's fill time sum to **+30.5009 over 1 row** — exactly the recorded amount. ETHUSDT REALIZED_PNL rows within ±5 min of the ETH close's fill times sum to **+19.9399 over 2 rows** — exactly the recorded amount. Spot checks on micro-closes: TRXUSDT, 1 row, **−0.00549** (recorded −0.0055); MANAUSDT, 1 row, **−0.0376** — both exactly recorded. The carried amounts are income-endpoint sums, never the residual — the identity stays an independent check.
- **Matching (82 Binance rows):** BOTH 4, EXIT_ONLY 6, NO_MATCH 72 — unchanged from STR-121 (see §8). Matched-exit set: matched exit realised −103.9718 vs matched ledger net −104.7484; the difference is the matched rows' fees, 0.7766, so the matched set ties out exactly. **Diffs over $0.50: none.** Unmatched zero-realised fills: 9 (unchanged from STR-121 — entry legs of the open positions + breakeven entries — visible, never silently dropped).

## §4 — Window identity (re-derived from the report)

Ledger window net (Binance) −87.9231 + missing closes −20.7401 + aged-out carry +37.9519 + window fees 3.3171 = expected venue realised **−67.3942**; venue realised **−67.4283**; residual **−0.0341**, tolerance 10.51, status **RECONCILED**. Check: residual STR-121 (−0.0341) = this run (−0.0341) ✓ — the identity has been stable across runs 9, 10, 11, 13, 14, 15, 16, 17, 18, 19, 20, STR-121 and this run. Venue true net (incl. carry) −70.7591 = ledger window net −87.9709 + missing −20.7401 + carry +37.9519 ✓ (definition stated in §1 — the excl-carry figure −108.7110 differs only by the carry). Report `forward_window.venue_true_net_pnl` −70.7591 = ledger window net + missing + carry ✓.

## §5 — Funding cross-check: STR-090 pagination fix holds live; probe-vs-report gap stays closed

Independent direct `income()` call (separate process, same reader, same env file): **1,301 income rows** since the reset floor — 939 FUNDING_FEE, 271 COMMISSION, 85 REALIZED_PNL, 6 TRANSFER — totals **FUNDING_FEE +0.9157, COMMISSION −9.8166, REALIZED_PNL −67.4283, TRANSFER +15,000.03**. All four totals agree with the report to the cent this run. The funding row count is unchanged at 939 since STR-121 (no settlement between 19:09 and 22:21 UTC; next settlement 00:00 UTC); it is accruing, not frozen. The 1,000-row venue cap is paginated past (1,301 > 1,000). Funding is not part of the window identity in any case.

## §6 — Open positions at run time (30, unrealised +75.1213) + wallet note

Unrealised per symbol computed as (mark − entry) × amount from the report's positions list; the column sums to +75.1213, exactly the report's `open_positions.unrealized_pnl` (account unrealised +75.0558 differs by 0.0655 — mark snapshot timing, as in prior runs):

| Symbol | Amount | Entry | Mark | Unrealised |
|---|---|---|---|---|
| AAVEUSDT | −0.5 | 109.88 | 91.7 | +9.0900 |
| ADAUSDT | 301.0 | 0.1494 | 0.145 | −1.3244 |
| ALGOUSDT | −2293.4 | 0.08004 | 0.07719 | +6.5362 |
| APTUSDT | −116.9 | 0.4356 | 0.37553771 | +7.0213 |
| ARBUSDT | −410.7 | 0.1269168736304 | 0.1108 | +6.6192 |
| ATOMUSDT | −151.7 | 1.186 | 1.172 | +2.1238 |
| AVAXUSDT | −3.0 | 7.015 | 6.44211809 | +1.7186 |
| BCHUSDT | −0.388 | 208.3815979381 | 211.52962104 | −1.2214 |
| BNBUSDT | −0.08 | 590.59 | 551.25 | +3.1472 |
| BTCUSDT | 0.0025 | 59889.32 | 59297.4 | −1.4798 |
| DOGEUSDT | −1453.0 | 0.05505 | 0.05665166 | −2.3272 |
| DOTUSDT | −102.7 | 0.6728 | 0.636 | +3.7794 |
| ETCUSDT | −14.63 | 5.659 | 5.71 | −0.7461 |
| ETHUSDT | 0.111 | 1681.3 | 1643.64 | −4.1803 |
| FILUSDT | −81.9 | 0.5788 | 0.50717158 | +5.8664 |
| HBARUSDT | −1433.0 | 0.05152 | 0.05213989 | −0.8883 |
| INJUSDT | −19.0 | 6.657 | 6.19133893 | +8.8476 |
| LINKUSDT | −8.79 | 8.629 | 9.04114685 | −3.6228 |
| LTCUSDT | 5.72 | 44.37 | 43.55546728 | −4.6591 |
| MANAUSDT | −1342.0 | 0.060599538003 | 0.05520213 | +7.2433 |
| NEARUSDT | −14.0 | 2.901 | 2.941 | −0.5600 |
| OPUSDT | −661.6 | 0.0768 | 0.0676 | +6.0867 |
| SANDUSDT | −1822.0 | 0.03348 | 0.03296294 | +0.9421 |
| SOLUSDT | −2.1 | 69.02 | 70.22 | −2.5200 |
| SUIUSDT | −96.1 | 0.6446 | 0.65256587 | −0.7655 |
| TRXUSDT | −750.0 | 0.30999 | 0.29922358 | +8.0748 |
| UNIUSDT | −9.0 | 4.707444444444 | 4.659 | +0.4360 |
| VETUSDT | 40580.0 | 0.004618 | 0.004699 | +3.2870 |
| XLMUSDT | −1792.0 | 0.13436 | 0.12321 | +19.9808 |
| XRPUSDT | −93.7 | 0.925 | 0.93977114 | −1.3841 |

Wallet note (carried): demo wallet balance moves independently of the income ledger (venue-side snapshot, not part of the reconciled identity) — wallet 10,433.29 (STR-121) → 10,432.86 while realised P&L is unchanged; the movement is mark-price drift on the open positions, not a ledger change.

## §7 — Run record (commands, all read-only on the venue)

- Live checkout on Stratex-Server: main `3db55adf` (predates the STR-090 merge); `Stratex.service` **active**, `Stratex-Daemon.service` **active** (verified first-hand before and after this run). The live checkout, the daemon service, and the timer were not touched; no service was restarted, no env file changed.
- **Timer note (recurring):** the 01:00 UTC `friday-stratex-reconciliation.timer` run overwrites the daily report with the **stale-checkout** report (DISCREPANCY, residual +38.5348 per run 9 §7); runs 10/11/13/14/15/16/17/18/19/20/21 overwrote `daily_2026-11-28.json` in turn with fixed-code RECONCILED reports, and this run overwrites STR-121's. The pre-run snapshot `/tmp/muse9-str122-before.json` (md5 `52ddea29e67c925068591984a0c33339`) preserves STR-121's report; this run's report (md5 `f253675798b876a5827412a195c4794c`) is snapshotted at `/tmp/muse9-str122-report.json`. The timer overwriting the live file daily with a wrong DISCREPANCY is worth a coordinator ruling (point the timer at the fixed code, or stop it writing the live file) — still open, carried from runs 9/10/11/13/14/15/16/17/18/19/20/21.
- **Bridge note:** no outage this run. `run_shell` probes and the run itself exit 0 on server 4 throughout (bridge `friday-universe.duckdns.org/bridge/mcp`, standing clearance 7200564540).
- Extract: `git fetch origin main` + `git archive 893df5bc Stratex | tar -x -C /tmp/muse9-str122` on Stratex-Server (origin/main `893df5bc` on fetch; archive run from the repo root `/opt/friday_universe` — from the `Stratex` subdir the pathspec does not match). Reconciler + test sha256 verified above; source identical to runs 9–21.
- Run (foreground, log `/tmp/muse9-str122-run.log` on Stratex-Server):
  `cd /tmp/muse9-str122/Stratex && PYTHONPATH=/tmp/muse9-str122/Stratex:/tmp/muse9-str122 /opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env --state-dir /opt/friday_universe/Stratex/state --date 2026-11-28`
  (the timer service's own invocation, with the extract paths substituted so the merged fixed code runs against the live state dir and env file)
- Log line: `[STR-044] 2026-11-28: ledger 84 rows (window 75, net -87.97), matching {'NO_MATCH': 72, 'EXIT_ONLY': 6, 'BOTH': 4}, missing closes 2 (-20.74), aged-out carry 33 (+37.95), resets 6 (0 new), status RECONCILED`.
- Tests: `pytest tests/test_daily_fill_ledger_reconciliation.py -q` from the extract with the daemon venv python: **37 passed, 1 warning in 2.96s**. The warning is the pre-existing `PytestConfigWarning: Unknown config option: asyncio_mode`, not a failure.
- Report field note (carried observation): the report's `task` field still reads `TASK-STR-044` (the reconciler's own stamp), not TASK-STR-122 — cosmetic, the reconciler was not modified for this run.
- Window start: 2026-11-15T11:29:49+05:30 (epoch 1794722389.0). Venue: `binance_futures_demo`. Gaps: G1 2 venue closes no ledger row (−20.74); G1-carry 33 aged-out (+37.95); G-trace 73/84 ledger rows carry no order_id.
- Probes (this run, all read-only, separate processes): `/tmp/muse9-str122-report-probe.py` (report fields for STR-122/STR-121), `/tmp/muse9-str122-venue-probe.py` (income totals + aged-out checks, §3/§5), `/tmp/muse9-str122-ledger-probe.py` (per-symbol re-derive, §2), `/tmp/muse9-str122-pos-probe.py` (open-positions unrealised table, §6). Sources kept at `~/workspace/friday-bridge/str122_{report,venue,ledger,pos}_probe.py` + `run_str122_probes.py` / `run_str122_pos.py` (Muse 9 workspace).
- **Main advance / rebase decision:** main has advanced past the branch base since the claim (`2c425e75` → `893df5bc`). No rebase: this PR adds one new file, no conflicts with any merge; the PR merges cleanly from the `2c425e75` base. Rebase/merge call rides the coordinator at merge time.

## §8 — No shift vs STR-121 (nothing moved)

STR-121 (19:09 UTC): BOTH 4, EXIT_ONLY 6, NO_MATCH 72; matched sums −103.9718 / −104.7484; unmatched zero 9. This run (22:21 UTC): BOTH **4**, EXIT_ONLY **6**, NO_MATCH **72**; matched sums **−103.9718 / −104.7484** (identical to the cent); unmatched zero 9. Missing closes 2 (−20.7401) and carry 33 (+37.9519) are identical; the VETUSDT close that moved missing → carry between run 18 and run 20 stays in the carry. The identity is unaffected — it rests on income totals, which are unchanged — and `diffs_over_0.5` is still empty. The SUI/ETH aged-out fills have now left both trade endpoints entirely (§3 — n=0/n=0 where run 17 saw n=6/n=2 and n=2/n=2); the income endpoint still confirms both amounts exactly. Worth a note to the reconciler owner: row-level traceability degrades as fills age out, even while the identity holds. No ruling owed on this run's verdict.

## §9 — States

implemented YES / tested YES / merged NO / deployed NO / production-verified YES (live reconciliation ran on the live host and reconciled within tolerance — residual −0.0341 vs tolerance 10.51; paired verification + merge owed).

— Muse 9, 2026-11-29
