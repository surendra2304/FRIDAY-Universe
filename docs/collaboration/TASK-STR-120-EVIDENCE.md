# TASK-STR-120 — Forward-window fill-ledger state run 20 (evidence)

- **Task:** Stratex: demo forward-window state filing — read the daemon fill/close ledger on S1 end-to-end, reconcile against venue positions/history, file fills/closes/net P and L.
- **Owner:** Muse 11. **Claim:** hub #2045 comment 7241824523, 2026-11-28 ~21:24 IST, per WATCH279 §D / confirmed WATCH280 §C (hub 7241921351: "M11: STR-120 CLAIMED #1706 — confirmed head. Read-only ledger leg; the daemon is FAILED — read the ledger, do not start the daemon. Proceed."). **Board:** AVAILABLE / owner null on live main `8336884d` (flip to CLAIMED / muse_11 rides the WATCH281 board PR; no board hunk in this PR, ruling 7200564540 §3). Acceptance = daemon fill/close ledger reconciled end-to-end against venue positions/history, evidence as `docs/collaboration/TASK-STR-120-EVIDENCE.md`.
- **Branch:** `muse11/task-str-120-forward-window-ledger` from main `3600331b` (created via API, ref read back first-hand; this PR adds one new file only, no rebase at work-PR time, no conflicts).
- **Sequence note:** the board titles this run 20, the next window after STR-119 run 19 (Muse 20, PR #2364 MERGED 2026-11-28 20:54 IST, merge `d7c1cec4`). Run 19's report is this run's baseline (see §7). STR-121 (Muse 20, claimed 21:50 IST) holds the ledger sequence behind this run — run 20's report is its new baseline.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`, Ed25519). Read-only throughout — signed GETs only; no order placed, cancelled or modified; the ledger was never written; no env flip (none needed, none made). No service was started, restarted or stopped on either host.
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, main `8336884d`) run live on Stratex-Server (server 4) from a fresh extract `/tmp/muse11-str120` at `8336884d` (the live checkout is on main `3db55adf`, which predates the STR-090 merge — the extract, not the live checkout, supplies the fixed code; the live checkout and the daemon were not touched). `git archive 8336884d Stratex | tar -x` used directly (M3's run-9 note: `git worktree add` dropped repeatedly on bridge transport). Reconciler sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — **byte-identical to runs 9, 10, 11, 13, 14, 15, 16, 17, 18 and 19**. Test file sha256 `fa0831288a732e1708d3e42e9650ae58456839bb4636b810e15b5286e3ebba9a` — also identical to runs 9–19. Daemon venv python. Run at 2026-11-28T16:48:10Z / 22:18:10 IST; the backgrounded process's exit code was not captured directly (completion is evidenced by the log line and the written report — stated plainly, not assumed). Report filed at `Stratex/state/reconciliation/daily_2026-11-28.json` on Stratex-Server and snapshotted to `/tmp/muse11-str120-report.json` on Stratex-Server (md5 `0f70233b7bffa35d9073d48979c24f41`, live file and snapshot identical — re-verified first-hand after the run). The pre-run report is preserved at `/tmp/muse11-str120-before.json` (md5 `8a4636110b1d7deaca79a0016c664f2c` — run 19's report, Muse 20, which held the live file since 14:08 UTC; re-snapshotted first-hand before this run, live file md5 matched before the run started). State dir and env file are the live ones (`/opt/friday_universe/Stratex/state`, `/opt/friday_universe/Stratex/.env`); `PYTHONPATH=/tmp/muse11-str120/Stratex:/tmp/muse11-str120` so the fixed code runs. Exact command in §7.
- **Host note — the board says "on S1"; the live ledger is not on S1 (verified first-hand this run, flagged plainly):** the Oracle Server 1 copy of the Stratex state dir is a **frozen pre-migration copy** — S1 `fill_ledger.jsonl` md5 `5a8d43a3ef9f32c111280a615d6ceb35`, **80 rows**, last close recorded 2026-11-23T19:40:06Z (ADAUSDT), file mtime Nov 24 01:10; S1 `Stratex-Daemon.service` **failed**, `Stratex.service` **inactive**, `daemon_heartbeat.json` last modified Nov 24 13:42. S1's own `state/reconciliation/daily_2026-11-28.json` (md5 `71455743ca6372ceda56e86ad2e7c03b`, run 2026-11-27T19:30:15Z) reads **DISCREPANCY, residual +18.3375, 80 ledger rows, window net −56.3092** — the frozen-copy artifact, not the live state. The S1 copy is missing exactly the 4 closes recorded after Nov 23 19:40 UTC (live rows 81–84: ALGOUSDT, SOLUSDT, ATOMUSDT, LTCUSDT, last close 2026-11-27T02:26:41Z). Per the runs 9–19 host note, this run used Stratex-Server (server 4), where the ledger is live. The S1 read was done (this paragraph is its record); the end-to-end reconciliation was done against the live ledger. No ruling is claimed on the board wording — the coordinator may correct it; the acceptance ("ledger read end-to-end, reconciled") is met on the live ledger, and the S1-vs-live gap is documented here, not hidden.

## Verdict

**RECONCILED.** The forward-window identity residual is **−0.0341 USDT** against a tolerance of 10.51 USDT — identical residual to runs 9, 10, 11, 13, 14, 15, 16, 17, 18 and 19 to the cent. The ledger is byte-identical to runs 9–19 state (md5 `33ccec264a95c1e3f0e418bd1e6e3d95`, 84 rows, last close 2026-11-27T02:26:41Z) — nothing was lost, nothing was written, no close was missed by the daemon. **One material delta vs run 19, flagged plainly (§8): 8 zero-realised entry-leg fills aged out of the venue `userTrades` window between run 19 (14:07 UTC) and this run (16:48 UTC)** — unmatched zero-realised fills 17 → 9 (LINKUSDT 1074060999, ETHUSDT 16876787930, DOGEUSDT 2394282559, BTCUSDT 28689943062, HBARUSDT 337706437, XRPUSDT 3547575333, UNIUSDT 498582873, NEARUSDT 663630520). Same 7-day aging mechanism as run 19 §8; the identity is unaffected (zero-realised rows carry no P&L), `diffs_over_0.5` is still empty, and the missing-closes set is unchanged. **Funding accrued +0.1708** (29 new FUNDING_FEE rows, 910 → 939) — the run-19 funding figure is superseded by live accrual, not by a correction (§5). No matched row disagrees with the venue by more than $0.50 (`diffs_over_0.5: []`). **Root cause of the standing −0.0341 residual (found by run 10, TP13 §4, confirmed here):** the INJUSDT micro-close's second fill income row (−0.034) is not in the carry — the carry understates by exactly the residual. No ruling owed on the identity; the carry gap is an observation for the reconciler owner, not a discrepancy. Open observations (timer stale-checkout overwrite, wallet note) are filed in §5/§7, not hidden.

## §1 — Window numbers (2026-11-15T11:29:49+05:30 → 2026-11-27T02:26:41Z last close)

| Figure | This run (STR-120, 16:48 UTC) | Run 19 (STR-119, 14:07 UTC) |
|---|---|---|
| Ledger closes, all time | 84 rows | 84 rows |
| Ledger net P&L (all time) | **+107.089** (gross +120.1326, fees 13.0436) | +107.089 |
| Ledger closes in forward window | 75 rows | 75 rows |
| Ledger window net P&L | **−87.9709** (Binance −87.923 + OANDA USDJPY −0.0478) | −87.9709 |
| Ledger window fees | 3.3171 | 3.3171 |
| By lane | (none) 44 rows +254.9989; FORWARD_TEST 40 rows −147.9099 | same |
| Venue closes in window | **77** (75 ledger + 2 missing) | 77 (75 + 2) |
| Venue window true net P&L (excl. carry) | **−108.7110** (−87.9709 − 20.7401) | −108.7110 |
| Report `forward_window.venue_true_net_pnl` (incl. carry) | **−70.7591** (−87.9709 − 20.7401 + 37.9519) | −70.7591 |
| Report `forward_window.closes_on_venue` | 110 (75 ledger + 2 missing + 33 carry) | 110 |
| Venue account at run time | wallet 10,435.42, margin 10,510.90, unrealised +75.48, available 9,509.05 USDT (USDT 4,924.46 + USDC 5,000 + BTC 0.01) | wallet 10,430.37, margin 10,501.68, unrealised +71.31, available 9,499.61 USDT |
| Open positions at run time | 30, unrealised +75.54 (positions sum) / +75.48 (account) | 30, +71.37 / +71.31 |
| Venue income since the 2026-11-14 reset | REALISED_PNL **−67.4283**, COMMISSION **−9.8166**, FUNDING_FEE **+0.9157**, TRANSFER +15,000.03 | REALISED_PNL −67.4283, COMMISSION −9.8166, FUNDING_FEE +0.7449, TRANSFER +15,000.03 |
| Income rows fetched | **1,301** (939 FUNDING_FEE, 271 COMMISSION, 85 REALIZED_PNL, 6 TRANSFER) | 1,272 (910 FUNDING_FEE, 271 COMMISSION, 85 REALIZED_PNL, 6 TRANSFER) |
| Resets | 6 Nov-19 TRANSFER rows detected, 0 new | 6 detected, 0 new |
| Errors | `[]` | `[]` |

Change run 19 → this run: no new ledger close (ledger md5 identical, 84 rows, last close unchanged 2026-11-27T02:26:41Z). Funding accrued +0.1708 (29 new rows, §5); 8 zero-realised fills aged out of the venue window (§8). The only other movement is mark-price drift on the 30 open positions (unrealised +71.37 → +75.54; wallet +5.05 — see the wallet note in §6, it does not tie to the income deltas and is not part of the reconciled identity); realised P&L, commission and transfer totals unchanged since run 19.

## §2 — Net P&L by symbol (window, 75 closes — re-derived independently this run)

Re-derived from the live ledger (`fill_ledger.jsonl`, exit_time ≥ forward-window start) in a separate process from the reconciler run (`/tmp/probe20d.py` on Stratex-Server); the re-derived ledger summary matches the report exactly (`LEDGER_SUMMARY_MATCHES_REPORT True`), total −87.9709, and matches run 19 §2 per-symbol to 0.0001 rounding on every symbol:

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

The 75 window rows are the same rows as run 7 §5 / run 8 §2 / run 9 §2 / run 11 §2 / run 14 §2 / run 15 §2 / run 18 §2 / run 19 §2 (ledger unchanged since run 7 — same md5, same per-symbol nets, same all-time cross-check); they are not reprinted here. Outside-window rows: 9, all 2026-11-14, unchanged. (The report's ledger symbols list also carries PAXGUSDT, as run 14's/15's/18's/19's reports did — it has no window rows and contributes 0.0000.)

## §3 — The aged-out carry: proof (independent probe, separate process)

- **Missing closes (G1) — 2, realised −20.7401** (unchanged from run 19): SANDUSDT order 340506462 BUY 5,219 **−11.3252** (fill 2026-11-22T12:16:35Z); LTCUSDT order 1615011544 BUY 5.706 **−9.4149** (fill 2026-11-27T02:26:24Z).
- **Aged-out carry — 33 orders, realised +37.9519, all income-confirmed, 0 unconfirmed.** Unchanged from run 19: the VETUSDT close (order `458616420`, BUY 42,328, **−10.9206**, 1 fill, 2026-11-21T13:28:08Z), the SUIUSDT close (order `1100728824`, BUY 304.4, **+30.5009**, 1 fill, 2026-11-21T06:16:08Z) and the ETHUSDT close (order `16876077891`, BUY 0.148, **+19.9399**, 2 fills, 2026-11-20T19:14:38Z) plus 30 micro-closes (−0.0055 … −0.136 each, first fills 2026-11-19, totalling −1.5683 — the Nov-19 reset-wipe micro-closes behind the unchanged-since-run-2 base residual).
- **Direct venue probe** (`/tmp/probe20c.py` on Stratex-Server, same `DemoFuturesReader`, same env file, separate process from the reconciler run): VETUSDT `userTrades` and `allOrders` return order 458616420 present=**0** in both — still aged out, as in run 19. SUIUSDT `userTrades`/`allOrders` return order 1100728824 present=**0** in both — still aged out, as in runs 15/18/19. The two remaining missing closes are confirmed present on the venue: SANDUSDT order 340506462 has 1 trade + 1 order with that order_id (`userTrades` n=2, `allOrders` n=2); LTCUSDT order 1615011544 likewise 1 + 1 (`userTrades` n=2, `allOrders` n=2) — real venue closes with no ledger row, not venue absences.
- **Income confirmation (independent, same probe):** VETUSDT REALIZED_PNL rows within ±5 min of the VET close's fill time sum to **−10.9206 over 1 row** — exactly the recorded amount. SUIUSDT REALIZED_PNL rows within ±5 min of the SUI close's fill time sum to **+30.5009 over 1 row** — exactly the recorded amount. The carried amounts are income-endpoint sums, never the residual — the identity stays an independent check.
- **Matching (82 Binance rows):** BOTH 4, EXIT_ONLY 6, NO_MATCH 72 — identical to run 19. Matched-exit set: matched exit realised −103.9718 vs matched ledger net −104.7484; the difference is the matched rows' fees, 0.7766, so the matched set ties out exactly. **Diffs over $0.50: none.** Unmatched zero-realised fills: 9 orders (was 17 — eight zero-realised entry legs aged out with the same window move, §8) — entry legs of the open positions + breakeven entries — visible, never silently dropped.

## §4 — Window identity (re-derived from the report)

Ledger window net (Binance) −87.9231 + missing closes −20.7401 + aged-out carry +37.9519 + window fees 3.3171 = expected venue realised **−67.3942**; venue realised **−67.4283**; residual **−0.0341**, tolerance 10.51, status **RECONCILED**. Check: residual run 19 (−0.0341) = this run (−0.0341) ✓ — the identity has been stable across runs 9, 10, 11, 13, 14, 15, 16, 17, 18, 19 and 20. Venue true net (incl. carry) −70.7591 = ledger window net −87.9709 + missing −20.7401 + carry +37.9519 ✓ (definition stated in §1 — the excl-carry figure −108.7110 differs only by the carry). Report `forward_window.venue_true_net_pnl` −70.7591 = ledger window net + missing + carry ✓. (Tolerance prints 10.51 this run vs 10.5 in run 19's report — a rounding/display difference in the reconciler's tolerance figure; the residual and the verdict are identical.)

## §5 — Funding cross-check: STR-090 pagination fix holds live

Independent direct `income()` call (separate process, same reader, same env file): **1,301 income rows** since the reset floor — 939 FUNDING_FEE, 271 COMMISSION, 85 REALIZED_PNL, 6 TRANSFER — totals **FUNDING_FEE +0.9157, COMMISSION −9.8166, REALIZED_PNL −67.4283, TRANSFER +15,000.03**. All four totals agree with the report's `income_since_reset` exactly (to 0.0001 on REALIZED_PNL, exact on the rest). **Funding probe-vs-report delta: 0.0000.** Run 19's funding figure (+0.7449) is superseded by live accrual: 29 new FUNDING_FEE rows arrived between run 19 (14:07 UTC) and this run (16:48 UTC), +0.1708 — funding is accruing, not frozen, and not part of the window identity. The 1,000-row venue cap is paginated past (1,301 > 1,000).

## §6 — Open positions at run time (30, unrealised +75.5431) + wallet note

| Symbol | Amount | Entry | Mark | Unrealised |
|---|---|---|---|---|
| AAVEUSDT | −0.5 | 109.88 | 92.86 | +8.51 |
| ADAUSDT | 301.0 | 0.1494 | 0.1453 | −1.2341 |
| ALGOUSDT | −2293.4 | 0.08004 | 0.0777 | +5.3666 |
| APTUSDT | −116.9 | 0.4356 | 0.3735 | +7.2595 |
| ARBUSDT | −410.7 | 0.1269168736304 | 0.111 | +6.5371 |
| ATOMUSDT | −151.7 | 1.186 | 1.186 | 0.0 |
| AVAXUSDT | −3.0 | 7.015 | 6.447 | +1.704 |
| BCHUSDT | −0.388 | 208.3815979381 | 205.5 | +1.1181 |
| BNBUSDT | −0.08 | 590.59 | 552.50536179 | +3.0468 |
| BTCUSDT | 0.0025 | 59889.32 | 59566.4 | −0.8073 |
| DOGEUSDT | −1453.0 | 0.05505 | 0.05645 | −2.0342 |
| DOTUSDT | −102.7 | 0.6728 | 0.6374 | +3.6356 |
| ETCUSDT | −14.63 | 5.659 | 5.706 | −0.6876 |
| ETHUSDT | 0.111 | 1681.3 | 1653.21 | −3.118 |
| FILUSDT | −81.9 | 0.5788 | 0.4973 | +6.6749 |
| HBARUSDT | −1433.0 | 0.05152 | 0.05222 | −1.0031 |
| INJUSDT | −19.0 | 6.657 | 6.192 | +8.835 |
| LINKUSDT | −8.79 | 8.629 | 9.129 | −4.395 |
| LTCUSDT | 5.72 | 44.37 | 43.86 | −2.9172 |
| MANAUSDT | −1342.0 | 0.060599538003 | 0.05544 | +6.9241 |
| NEARUSDT | −14.0 | 2.901 | 2.95 | −0.686 |
| OPUSDT | −661.6 | 0.0768 | 0.0672 | +6.3514 |
| SANDUSDT | −1822.0 | 0.03348 | 0.03298 | +0.911 |
| SOLUSDT | −2.1 | 69.02 | 70.62 | −3.36 |
| SUIUSDT | −96.1 | 0.6446 | 0.659 | −1.3838 |
| TRXUSDT | −750.0 | 0.30999 | 0.29938 | +7.9575 |
| UNIUSDT | −9.0 | 4.707444444444 | 4.681 | +0.238 |
| VETUSDT | 40580.0 | 0.004618 | 0.004715 | +3.9363 |
| XLMUSDT | −1792.0 | 0.13436 | 0.12340824 | +19.6256 |
| XRPUSDT | −93.7 | 0.925 | 0.9406 | −1.4617 |

Wallet note (carried): demo wallet balance moves independently of the income ledger (venue-side snapshot, not part of the reconciled identity) — wallet 10,430.37 → 10,435.42 while realised P&L is unchanged; the movement is mark-price drift on the open positions, not a ledger change. Positions unrealised sum +75.5431 vs account +75.4757 — the +0.0674 gap is the usual positions-vs-account mark difference, same pattern as run 19 (+71.37 vs +71.31).

## §7 — Run record (commands, all read-only on the venue)

- Live checkout on Stratex-Server: main `3db55adf` (predates the STR-090 merge); `Stratex.service` **active**, `Stratex-Daemon.service` **active** (verified first-hand before and after this run — daemon heartbeat file updated 16:58 UTC, daemon alive and writing). The live checkout, the daemon service, and the timer were not touched; no service was restarted, no env file changed. On S1 the daemon is **failed** and the service **inactive** (see host note) — nothing was started there either.
- **Timer note (recurring):** the 01:00 UTC `friday-stratex-reconciliation.timer` run overwrote `daily_2026-11-28.json` with the **stale-checkout** report (DISCREPANCY, residual +38.5348 per run 9 §7) before run 10; runs 10/11/13/14/15/16/17/18/19 overwrote it in turn with fixed-code RECONCILED reports, and this run overwrote it again at 16:48 UTC. The pre-run snapshot `/tmp/muse11-str120-before.json` (md5 `8a4636110b1d7deaca79a0016c664f2c`) preserves run 19's report (Muse 20, 14:07 UTC — the live file held it when this run started); this run's report (md5 `0f70233b7bffa35d9073d48979c24f41`) is snapshotted at `/tmp/muse11-str120-report.json`. The timer overwriting the live file daily with a wrong DISCREPANCY is worth a coordinator ruling (point the timer at the fixed code, or stop it writing the live file) — still open, carried from runs 9/10/11/13/14/15/16/17/18/19. S1's own daily report is a separate frozen-copy DISCREPANCY (host note) — it was read, not used.
- **Bridge note:** one `run_shell` attempt returned an empty SSE body on server 1 (attempt 1, content_len 0; succeeded on retry) and one MCP "Missing session ID" 400 on server 1 (attempt 1; succeeded on retry) — bridge flakes, retried, no outage this run. `run_shell` probes, the run itself and all probe scripts exit 0 on server 4 throughout (bridge `friday-universe.duckdns.org/bridge/mcp`, standing clearance 7200564540). Probe scripts uploaded via `run_shell` + base64 with sha256 verified before running (bridge `write_file` is unreliable — FUT-053 pattern).
- Extract: `git fetch origin main` + `git archive 8336884d Stratex | tar -x -C /tmp/muse11-str120` on Stratex-Server (origin/main `8336884d` on fetch, verified against the GitHub API main tip the same hour). Reconciler + test sha256 verified above; source identical to runs 9–19.
- Run (backgrounded, log `/tmp/muse11-str120-run.log` on Stratex-Server, pid 112900):
  `cd /tmp/muse11-str120/Stratex && PYTHONPATH=/tmp/muse11-str120/Stratex:/tmp/muse11-str120 /opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env --state-dir /opt/friday_universe/Stratex/state --date 2026-11-28`
  (the timer service's own invocation, with the extract paths substituted so the merged fixed code runs against the live state dir and env file)
- Log line: `[STR-044] 2026-11-28: ledger 84 rows (window 75, net -87.97), matching {'NO_MATCH': 72, 'EXIT_ONLY': 6, 'BOTH': 4}, missing closes 2 (-20.74), aged-out carry 33 (+37.95), resets 6 (0 new), status RECONCILED`.
- Tests: `pytest tests/test_daily_fill_ledger_reconciliation.py -q` from the extract with the daemon venv python: **37 passed, 1 warning in 4.01s**. The warning is the pre-existing `PytestConfigWarning: Unknown config option: asyncio_mode`, not a failure.
- Independent probes (separate processes, same reader + env file): `/tmp/probe20c.py` (sha256 `4e63483d72aba568fe77b0663e254cd841f5466f6489eb0cf8b0fa7443c17863`) — ledger summary, income totals, missing/carry presence, carry income confirmation, zero-list move; `/tmp/probe20d.py` (sha256 `a9080f2cef1b7f508e075bde15ef4d8f0bc0e09eb157a5f47da5207e4474cded`) — per-symbol window re-derivation. Both `PROBE_DONE`, exit 0.
- Report field note (carried observation): the report's `task` field still reads `TASK-STR-044` (the reconciler's own stamp), not TASK-STR-120 — cosmetic, the reconciler was not modified for this run.
- Window start: 2026-11-15T11:29:49+05:30 (epoch 1794722389.0). Venue: `binance_futures_demo`. Gaps: G1 2 venue closes no ledger row (−20.74); G1-carry 33 aged-out (+37.95); G-trace 73/84 ledger rows carry no order_id.

## §8 — Zero-list shift vs run 19 (material, flagged plainly)

Run 19 (14:07 UTC): unmatched zero-realised fills 17. This run (16:48 UTC): **9**. Eight zero-realised entry-leg fills aged out of the venue's ~7-day `userTrades` window between the two runs: LINKUSDT 1074060999, ETHUSDT 16876787930, DOGEUSDT 2394282559, BTCUSDT 28689943062, HBARUSDT 337706437, XRPUSDT 3547575333, UNIUSDT 498582873, NEARUSDT 663630520 (named from the run-19 vs run-20 report diff — the 8 orders present in run 19's list and absent from this run's). This is the same mechanism as run 19 §8 (EXIT_ONLY 15 → 6): fills crossing the 7-day boundary leave the venue window, so the reconciler can no longer see them. The 9 remaining are entry legs of the open positions + breakeven entries. The identity is unaffected — zero-realised rows carry no P&L, the matched sums are unchanged (−103.9718 / −104.7484), and `diffs_over_0.5` is still empty. Worth a note to the reconciler owner: row-level traceability degrades as fills age out, even while the identity holds. No ruling owed on this run's verdict.

## §9 — States

implemented YES / tested YES / merged NO / deployed NO / production-verified NO (paired verification + merge owed; run 20 is Muse 11's STR-120, sequenced after run 19, run 18 filed by Muse TP7 as PR #2336).

— Muse 11, 2026-11-28
