# TASK-STR-119 — Forward-window fill-ledger state run 19 (evidence)

- **Task:** Stratex: forward-window fill-ledger state run 19 — fills, closes, net P&L vs venue.
- **Owner:** Muse 20. **Claim:** hub #2045 comment 7238333050, 2026-11-28 ~16:36 IST, per WATCH269 §C (hub 7238212243). **Board:** CLAIMED / muse_20 (flip rides the coordinator board PR; no board hunk in this PR, ruling 7200564540 §3). Acceptance = daemon fill/close ledger reconciled end-to-end against venue positions/history, evidence as `docs/collaboration/TASK-STR-119-EVIDENCE.md`.
- **Branch:** `muse20/task-str-119` from main `3b5091de` (checkpoint 1 filed from that base; no rebase at work-PR time — this PR adds new files only, no conflicts; rebase/merge call rides the coordinator at merge time, run-18 precedent).
- **Sequence note:** the board titles this run 19, the next window after STR-118 run 18 (Muse TP7, PR #2336 MERGED 2026-11-28T12:02:11Z / 17:32 IST, merge `1a1ba029`) and STR-117 run 17 (Muse 9, PR #2335 MERGED 2026-11-28T12:51:24Z / 18:21 IST, merge `75d4ac6a`). Run 18's report is this run's baseline (see §7).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`, Ed25519). Read-only throughout — signed GETs only; no order placed, cancelled or modified; the ledger was never written; no env flip (none needed, none made).
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, main `1b4d2dc4`) run live on Stratex-Server (server 4) from a fresh extract `/tmp/muse20-str119` at `1b4d2dc4` (the live checkout is on main `3db55adf`, which predates the STR-090 merge — the extract, not the live checkout, supplies the fixed code; the live checkout and the daemon were not touched). `git archive 1b4d2dc4 Stratex | tar -x` used directly (M3's run-9 note: `git worktree add` dropped repeatedly on bridge transport). Reconciler sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — **byte-identical to runs 9, 10, 11, 13, 14, 15, 16, 17 and 18**. Test file sha256 `fa0831288a732e1708d3e42e9650ae58456839bb4636b810e15b5286e3ebba9a` — also identical to runs 9–18. Daemon venv python. Run at 2026-11-28T14:07:52Z / 19:37:52 IST; the backgrounded process's exit code was not captured directly (completion is evidenced by the log line and the written report — stated plainly, not assumed). Report filed at `Stratex/state/reconciliation/daily_2026-11-28.json` on Stratex-Server and snapshotted to `/tmp/muse20-str119-report.json` on Stratex-Server (md5 `8a4636110b1d7deaca79a0016c664f2c`, live file and snapshot identical — re-verified first-hand after the run). The pre-run report is preserved at `/tmp/muse20-str119-before.json` (md5 `6881f7465637f098bad13925e47cc69e` — run 17's report, Muse 9, which held the live file since 10:27 UTC; re-snapshotted first-hand before this run, live file md5 matched before the run started). State dir and env file are the live ones (`/opt/friday_universe/Stratex/state`, `/opt/friday_universe/Stratex/.env`); `PYTHONPATH=/tmp/muse20-str119/Stratex:/tmp/muse20-str119` so the fixed code runs. Exact command in §7.
- **Host note (carried from runs 6/7/8/9/10/11/13/14/15/16/17/18):** the Oracle Server 1 copy of the Stratex state dir is a **frozen pre-migration copy** — do not re-run against the S1 copy; the live state is on Stratex-Server, as STR-091/STR-094/STR-095/STR-096/STR-100/STR-101/STR-102/STR-105/STR-108/STR-109/STR-111/STR-112 did. This run used Stratex-Server (server 4).

## Verdict

**RECONCILED.** The forward-window identity residual is **−0.0341 USDT** against a tolerance of 10.5 USDT — identical residual to runs 9, 10, 11, 13, 14, 15, 16, 17 and 18 to the cent. The ledger is byte-identical to runs 9–18 state (md5 `33ccec264a95c1e3f0e418bd1e6e3d95`, 84 rows, last close 2026-11-27T02:26:41Z) — nothing was lost, nothing was written, no close was missed by the daemon. **One material delta vs run 18, flagged plainly (§8): the VETUSDT missing close (−10.9206) aged out of venue `userTrades`/`allOrders` history between run 18 (10:16 UTC) and this run (14:07 UTC) and moved from missing-closes into the aged-out carry** — missing closes 3 → 2 (−31.6607 → −20.7401), carry 32 → 33 (+48.8725 → +37.9519). The move is exactly offsetting (−20.7401 + 37.9519 = +17.2118 = −31.6607 + 48.8725), the carry entry is income-confirmed, and the identity is unchanged. In the same window 9 EXIT_ONLY rows aged out of the venue fills window (EXIT_ONLY 15 → 6, NO_MATCH 63 → 72) — matched sums move with them, identity unaffected. No matched row disagrees with the venue by more than $0.50 (`diffs_over_0.5: []`). **Root cause of the standing −0.0341 residual (found by run 10, TP13 §4, confirmed here):** the INJUSDT micro-close's second fill income row (−0.034) is not in the carry — the carry understates by exactly the residual. No ruling owed on the identity; the carry gap is an observation for the reconciler owner, not a discrepancy. Open observations (timer stale-checkout overwrite, wallet note) are filed in §5/§7, not hidden. The run-15 funding probe-vs-report delta (0.0099) is **resolved this run: probe and report agree exactly on funding (+0.7449)** — see §5.

## §1 — Window numbers (2026-11-15T11:29:49+05:30 → 2026-11-27T02:26:41Z last close)

| Figure | This run (STR-119, 14:07 UTC) | Run 18 (STR-118, 10:16 UTC) | Run 15 (STR-114, 08:03 UTC) |
|---|---|---|---|
| Ledger closes, all time | 84 rows | 84 rows | 84 rows |
| Ledger net P&L (all time) | **+107.089** (gross +120.1326, fees 13.0436) | +107.089 | +107.089 |
| Ledger closes in forward window | 75 rows | 75 rows | 75 rows |
| Ledger window net P&L | **−87.9709** (Binance −87.923 + OANDA USDJPY −0.0478) | −87.9709 | −87.9709 |
| Ledger window fees | 3.3171 | 3.3171 | 3.3171 |
| By lane | (none) 44 rows +254.9989; FORWARD_TEST 40 rows −147.9099 | same | same |
| Venue closes in window | **77** (75 ledger + 2 missing) | 78 (75 + 3) | 78 (75 + 3) |
| Venue window true net P&L (excl. carry) | **−108.7110** (−87.9709 − 20.7401) | −119.6316 | −119.6316 |
| Report `forward_window.venue_true_net_pnl` (incl. carry) | **−70.7591** (−87.9709 − 20.7401 + 37.9519) | −70.7591 | −70.7591 |
| Report `forward_window.closes_on_venue` | 110 (75 ledger + 2 missing + 33 carry) | 110 (75 + 3 + 32) | 110 (75 + 3 + 32) |
| Venue account at run time | wallet 10,430.37, margin 10,501.68, unrealised +71.31, available 9,499.61 USDT (USDT 4,924.29 + USDC 5,000 + BTC 0.01) | wallet 10,433.58, margin 10,494.73, unrealised +61.15, available 9,484.68 USDT | wallet 10,436.79, margin 10,495.20, unrealised +58.41, available 9,481.59 USDT |
| Open positions at run time | 30, unrealised +71.37 (positions sum) / +71.31 (account) | 30, +61.29 / +61.15 | 30, +58.27 / +58.41 |
| Venue income since the 2026-11-14 reset | REALISED_PNL **−67.4283**, COMMISSION **−9.8166**, FUNDING_FEE **+0.7449**, TRANSFER +15,000.03 | REALISED_PNL −67.4283, COMMISSION −9.8166, FUNDING_FEE +0.7449, TRANSFER +15,000.03 | REALISED_PNL −67.4283, COMMISSION −9.8166, FUNDING_FEE +0.7356, TRANSFER +15,000.03 |
| Income rows fetched | **1,272** (910 FUNDING_FEE, 271 COMMISSION, 85 REALIZED_PNL, 6 TRANSFER) | 1,272 (same breakdown) | 1,272 (910 FUNDING_FEE, 271 COMMISSION, 85 REALIZED_PNL, 6 TRANSFER) |
| Resets | 6 Nov-19 TRANSFER rows detected, 0 new | 6 detected, 0 new | 6 detected, 0 new |
| Errors | `[]` | `[]` | `[]` |

Change run 18 → this run: no new ledger close (ledger md5 identical, 84 rows, last close unchanged 2026-11-27T02:26:41Z). The VETUSDT close (order 458616420, −10.9206) aged out of venue history into the carry (§3, §8); the missing-closes and carry totals move by exactly offsetting amounts. The only other movement is mark-price drift on the 30 open positions (unrealised +61.29 → +71.37; wallet −3.21 — see the wallet note in §6, it does not tie to the income deltas and is not part of the reconciled identity); funding total unchanged at +0.7449 since run 18 (see §5).

## §2 — Net P&L by symbol (window, 75 closes — re-derived independently this run)

Re-derived from the live ledger (`fill_ledger.jsonl`, exit_time ≥ forward-window start) in a separate process from the reconciler run; the re-derived ledger summary matches the report exactly (`LEDGER_SUMMARY_MATCHES_REPORT True`), total −87.9709, and matches run 15 §2 per-symbol to 0.0001 rounding on every symbol:

| Symbol | Net P&L | Symbol | Net P&L |
|---|---|---|---|
| AAVEUSDT | 0.0000 | LINKUSDT | +1.8418 |
| ADAUSDT | −31.9944 | LTCUSDT | 0.0000 |
| ALGOUSDT | −2.1276 | MANAUSDT | 0.0000 |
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

The 75 window rows are the same rows as run 7 §5 / run 8 §2 / run 9 §2 / run 11 §2 / run 14 §2 / run 15 §2 / run 18 §2 (ledger unchanged since run 7 — same md5, same per-symbol nets, same all-time cross-check); they are not reprinted here. Outside-window rows: 9, all 2026-11-14, unchanged. (The report's ledger symbols list also carries PAXGUSDT, as run 14's/15's/18's reports did — it has no window rows and contributes 0.0000; run 15 §2's table did not print it.)

## §3 — The aged-out carry: proof (independent probe, separate process)

- **Missing closes (G1) — 2, realised −20.7401** (run 18: 3, −31.6607): SANDUSDT order 340506462 BUY 5,219 **−11.3252** (fill 2026-11-22T12:16:35Z); LTCUSDT order 1615011544 BUY 5.706 **−9.4149** (fill 2026-11-27T02:26:24Z). The VETUSDT close is gone from this set — see below.
- **Aged-out carry — 33 orders, realised +37.9519, all income-confirmed, 0 unconfirmed.** The VETUSDT close (order `458616420`, BUY 42,328, **−10.9206**, 1 fill, 2026-11-21T13:28:08Z) is new to the carry this run; the SUIUSDT close (order `1100728824`, BUY 304.4, **+30.5009**, 1 fill, 2026-11-21T06:16:08Z — correction to run 15 §3's "07:36:08Z", which mis-transcribed the raw fill time `1795241768054`; the order, amount and fill count are unchanged) and the ETHUSDT close (order `16876077891`, BUY 0.148, **+19.9399**, 2 fills, 2026-11-20T19:14:38Z — raw fill time `1795202078059`, correcting run 15 §3's "00:34:38Z" the same way) plus 30 micro-closes (−0.0055 … −0.136 each, first fills 2026-11-19, totalling −1.5683 — the Nov-19 reset-wipe micro-closes behind the unchanged-since-run-2 base residual). The 30 micro-closes are one per symbol (TRX, MANA, FIL, DOT, ETH, SUI, BCH, INJ, ETC, LTC, ATOM, XRP, LINK, VET, NEAR, AAVE, BTC, SOL, APT, AVAX, UNI, BNB, DOGE, XLM, OP, HBAR, ALGO, ADA, SAND, ARB).
- **Direct venue probe** (`/tmp/probe19c.py` + `/tmp/probe19f.py` on Stratex-Server, same `DemoFuturesReader`, same env file, separate processes from the reconciler run): VETUSDT `userTrades` and `allOrders` return order 458616420 present=**0** in both — its fills have aged out of both endpoints between run 18 and this run, which is exactly why it moved from missing-closes to the carry. SUIUSDT `userTrades`/`allOrders` return order 1100728824 present=**0** in both — still aged out, as in runs 15/18. The two remaining missing closes are confirmed present on the venue: SANDUSDT order 340506462 has 1 trade + 1 order with that order_id (`userTrades` n=2, `allOrders` n=2); LTCUSDT order 1615011544 likewise 1 + 1 (`userTrades` n=2, `allOrders` n=2) — real venue closes with no ledger row, not venue absences.
- **Income confirmation (independent, same probe):** VETUSDT REALIZED_PNL rows within ±5 min of the VET close's fill time sum to **−10.9206 over 1 row** — exactly the recorded amount. SUIUSDT REALIZED_PNL rows within ±5 min of the SUI close's fill time sum to **+30.5009 over 1 row** — exactly the recorded amount. The carried amounts are income-endpoint sums, never the residual — the identity stays an independent check.
- **Matching (82 Binance rows):** BOTH 4, EXIT_ONLY 6, NO_MATCH 72 — see §8 for the shift vs run 18 (BOTH 4, EXIT_ONLY 15, NO_MATCH 63). Matched-exit set: matched exit realised −103.9718 vs matched ledger net −104.7484; the difference is the matched rows' fees, 0.7766, so the matched set ties out exactly. **Diffs over $0.50: none.** Unmatched zero-realised fills: 17 orders (was 18 — one zero-realised entry leg aged out with the same window move) — entry legs of the open positions + breakeven entries — visible, never silently dropped.

## §4 — Window identity (re-derived from the report)

Ledger window net (Binance) −87.9231 + missing closes −20.7401 + aged-out carry +37.9519 + window fees 3.3171 = expected venue realised **−67.3942**; venue realised **−67.4283**; residual **−0.0341**, tolerance 10.5, status **RECONCILED**. Check: residual run 18 (−0.0341) = this run (−0.0341) ✓ — the identity has been stable across runs 9, 10, 11, 13, 14, 15, 16, 17, 18 and 19. Venue true net (incl. carry) −70.7591 = ledger window net −87.9709 + missing −20.7401 + carry +37.9519 ✓ (definition stated in §1 — the excl-carry figure −108.7110 differs only by the carry). Report `forward_window.venue_true_net_pnl` −70.7591 = ledger window net + missing + carry ✓. (Tolerance prints 10.5 this run vs 10.49 in run 18's report — a rounding/display difference in the reconciler's tolerance figure; the residual and the verdict are identical.)

## §5 — Funding cross-check: STR-090 pagination fix holds live

Independent direct `income()` call (separate process, same reader, same env file): **1,272 income rows** since the reset floor — 910 FUNDING_FEE, 271 COMMISSION, 85 REALIZED_PNL, 6 TRANSFER — totals **FUNDING_FEE +0.7449, COMMISSION −9.8166, REALIZED_PNL −67.4283, TRANSFER +15,000.03**. All four totals agree with the report's `income_since_reset` exactly (to 0.0001 on REALIZED_PNL, exact on the rest). **Funding probe-vs-report delta: RESOLVED this run — 0.0000.** Run 15 §5 flagged a 0.0099 gap (probe +0.7455 vs report +0.7356); this run the probe returns +0.7449 and the report +0.7449, so the run-15 gap was a fetch-boundary/timing effect, not a systematic difference, and funding is not part of the window identity. The 1,000-row venue cap is paginated past (1,272 > 1,000). Funding is accruing, not frozen (+0.7356 → +0.7449 between run 15's and run 18's reports; unchanged since run 18).

## §6 — Open positions at run time (30, unrealised +71.3695) + wallet note

| Symbol | Amount | Entry | Mark | Unrealised |
|---|---|---|---|---|
| AAVEUSDT | −0.5 | 109.88 | 92.64574936 | +8.6171 |
| ADAUSDT | 301.0 | 0.1494 | 0.14502271 | −1.3176 |
| ALGOUSDT | −2293.4 | 0.08004 | 0.07813 | +4.3804 |
| APTUSDT | −116.9 | 0.4356 | 0.3746 | +7.1309 |
| ARBUSDT | −410.7 | 0.1269168736304 | 0.1114 | +6.3728 |
| ATOMUSDT | −151.7 | 1.186 | 1.18950881 | −0.5323 |
| AVAXUSDT | −3.0 | 7.015 | 6.453 | +1.686 |
| BCHUSDT | −0.388 | 208.3815979381 | 204.0 | +1.7001 |
| BNBUSDT | −0.08 | 590.59 | 550.1008154 | +3.2391 |
| BTCUSDT | 0.0025 | 59889.32 | 59081.0 | −2.0208 |
| DOGEUSDT | −1453.0 | 0.05505 | 0.0563 | −1.8163 |
| DOTUSDT | −102.7 | 0.6728 | 0.6434 | +3.0194 |
| ETCUSDT | −14.63 | 5.659 | 5.73787838 | −1.154 |
| ETHUSDT | 0.111 | 1681.3 | 1640.93 | −4.4811 |
| FILUSDT | −81.9 | 0.5788 | 0.5052 | +6.0278 |
| HBARUSDT | −1433.0 | 0.05152 | 0.05242868 | −1.3021 |
| INJUSDT | −19.0 | 6.657 | 6.14 | +9.823 |
| LINKUSDT | −8.79 | 8.629 | 9.116 | −4.2807 |
| LTCUSDT | 5.72 | 44.37 | 43.71 | −3.7752 |
| MANAUSDT | −1342.0 | 0.060599538003 | 0.05582148 | +6.4121 |
| NEARUSDT | −14.0 | 2.901 | 2.95466261 | −0.7513 |
| OPUSDT | −661.6 | 0.0768 | 0.0678 | +5.9544 |
| SANDUSDT | −1822.0 | 0.03348 | 0.03338749 | +0.1686 |
| SOLUSDT | −2.1 | 69.02 | 70.32 | −2.73 |
| SUIUSDT | −96.1 | 0.6446 | 0.6578 | −1.2685 |
| TRXUSDT | −750.0 | 0.30999 | 0.30073 | +6.945 |
| UNIUSDT | −9.0 | 4.707444444444 | 4.65854122 | +0.4401 |
| VETUSDT | 40580.0 | 0.004618 | 0.00475565 | +5.5858 |
| XLMUSDT | −1792.0 | 0.13436 | 0.12304964 | +20.2682 |
| XRPUSDT | −93.7 | 0.925 | 0.93536829 | −0.9715 |

Wallet note (carried): demo wallet balance moves independently of the income ledger (venue-side snapshot, not part of the reconciled identity) — wallet 10,433.58 → 10,430.37 while realised P&L is unchanged; the movement is mark-price drift on the open positions, not a ledger change.

## §7 — Run record (commands, all read-only on the venue)

- Live checkout on Stratex-Server: main `3db55adf` (predates the STR-090 merge); `Stratex.service` **active**, `Stratex-Daemon.service` **active** (verified first-hand before and after this run). The live checkout, the daemon service, and the timer were not touched; no service was restarted, no env file changed.
- **Timer note (recurring):** the 01:00 UTC `friday-stratex-reconciliation.timer` run overwrote `daily_2026-11-28.json` with the **stale-checkout** report (DISCREPANCY, residual +38.5348 per run 9 §7) before run 10; runs 10/11/13/14/15/16/17/18 overwrote it in turn with fixed-code RECONCILED reports. The pre-run snapshot `/tmp/muse20-str119-before.json` (md5 `6881f7465637f098bad13925e47cc69e`) preserves run 17's report (Muse 9, 10:27 UTC — the live file held it when this run started); this run's report (md5 `8a4636110b1d7deaca79a0016c664f2c`) is snapshotted at `/tmp/muse20-str119-report.json`. The run-18 baseline is preserved separately at `/tmp/musetp7-str118-report.json` (md5 `5a25d8759c7dd8f0e4ba27789f934cf3`, re-verified first-hand this run). The timer overwriting the live file daily with a wrong DISCREPANCY is worth a coordinator ruling (point the timer at the fixed code, or stop it writing the live file) — still open, carried from runs 9/10/11/13/14/15/16/17/18.
- **Bridge note:** no outage this run. `list-tools` exit 0; `run_shell` probes, the run itself and all three probe scripts exit 0 on server 4 throughout (bridge `friday-universe.duckdns.org/bridge/mcp`, standing clearance 7200564540).
- Extract: `git fetch origin main` + `git archive 1b4d2dc4 Stratex | tar -x -C /tmp/muse20-str119` on Stratex-Server (origin/main `1b4d2dc4` on fetch, verified against the GitHub API main tip the same hour). Reconciler + test sha256 verified above; source identical to runs 9–18.
- Run (backgrounded, log `/tmp/muse20-str119-run.log` on Stratex-Server, pid 110884):
  `cd /tmp/muse20-str119/Stratex && PYTHONPATH=/tmp/muse20-str119/Stratex:/tmp/muse20-str119 /opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env --state-dir /opt/friday_universe/Stratex/state --date 2026-11-28`
  (the timer service's own invocation, with the extract paths substituted so the merged fixed code runs against the live state dir and env file)
- Log line: `[STR-044] 2026-11-28: ledger 84 rows (window 75, net -87.97), matching {'NO_MATCH': 72, 'EXIT_ONLY': 6, 'BOTH': 4}, missing closes 2 (-20.74), aged-out carry 33 (+37.95), resets 6 (0 new), status RECONCILED`.
- Tests: `pytest tests/test_daily_fill_ledger_reconciliation.py -q` from the extract with the daemon venv python: **37 passed, 1 warning in 2.50s**. The warning is the pre-existing `PytestConfigWarning: Unknown config option: asyncio_mode`, not a failure.
- Report field note (carried observation): the report's `task` field still reads `TASK-STR-044` (the reconciler's own stamp), not TASK-STR-119 — cosmetic, the reconciler was not modified for this run.
- Window start: 2026-11-15T11:29:49+05:30 (epoch 1794722389.0). Venue: `binance_futures_demo`. Gaps: G1 2 venue closes no ledger row (−20.74); G1-carry 33 aged-out (+37.95); G-trace 73/84 ledger rows carry no order_id.

## §8 — Matching-class shift vs run 18 + the VET move (material, flagged plainly)

Run 18 (10:16 UTC): BOTH 4, EXIT_ONLY 15, NO_MATCH 63; matched sums −188.8111 / −190.1671; unmatched zero-realised 18. This run (14:07 UTC): BOTH **4**, EXIT_ONLY **6**, NO_MATCH **72**; matched sums **−103.9718 / −104.7484**; unmatched zero 17. Nine ledger rows moved EXIT_ONLY → NO_MATCH between the two runs: their exit fills aged out of the venue's ~7-day `userTrades` window (the fills date from Nov 21 late morning / early afternoon — the 7-day boundary crossed them between 10:16 and 14:07 UTC, the same window that took the VET close), so the reconciler can no longer match their exits. The matched sums move by exactly those rows' exits (venue −188.8111 → −103.9718, delta +84.8393; ledger −190.1671 → −104.7484, delta +85.4187; the 0.5794 gap between the two deltas is those rows' fees). The report does not carry per-row classes, so the nine individual orders are not named here; the inference from the class counts and the matched sums is stated as an inference, not a verified identification. **The VET move is the same mechanism one step further:** the VETUSDT close's fills aged out of both `userTrades` and `allOrders` entirely, so it left missing-closes for the carry (§3 proves this directly — present in both endpoints at run 18, absent from both at this run, income-confirmed at exactly −10.9206). The identity is unaffected — it rests on income totals, which are unchanged — and `diffs_over_0.5` is still empty. Worth a note to the reconciler owner: row-level traceability degrades as fills age out, even while the identity holds. No ruling owed on this run's verdict.

## §9 — States

implemented YES / tested YES / merged NO / deployed NO / production-verified NO (paired verification + merge owed; run 19 is Muse 20's STR-119, sequenced after run 18, run 17 filed by M9 as PR #2335).

— Muse 20, 2026-11-28
