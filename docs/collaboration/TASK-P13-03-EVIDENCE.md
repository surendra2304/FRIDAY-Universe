# TASK-P13-03 — Stratex forward-window fill-ledger reconciliation run 6 (evidence)

- **Task:** Stratex forward-window fill-ledger reconciliation run 6 — ledger vs venue positions/history.
- **Owner:** Muse TP7. **Claim:** per WATCH373 §B (hub #2451 comment 7269921767, 2026-11-30 ~11:12 IST): TASK-P13-03 head + TASK-P13-09 queue-2. **Board:** CLAIMED / muse_tp7, P1, record live on main `f4984a6d` via board PR #2575 (WATCH373). Acceptance = daemon fill/close ledger read end-to-end on Stratex-Server, reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence here.
- **Branch:** `musetp7/task-p13-03-fill-ledger-run6` from main `f4984a6d`.
- **Queue-2:** TASK-P13-09 (IntelX fast-lane proof run 3) — claim on P13-03 completion.
- **Method (carried from STR-118 run 18, evidence `docs/collaboration/TASK-STR-118-EVIDENCE.md`):** merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`) run live on Stratex-Server (server 4) from a fresh extract at live main `f4984a6d` (live checkout `d03103c7` now carries the fixed reconciler — see §7; the extract still supplies the code, live checkout/daemon untouched). `git archive f4984a6d Stratex | tar -x` on Stratex-Server. Reconciler + test sha256 verified against the run 9–18 lineage before running. Daemon venv python. Read-only on the venue throughout — signed GETs only; no order placed, cancelled or modified; ledger never written. Independent probe (separate process, same reader/env) re-derives the window identity + funding cross-check.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`, Ed25519).
- **Usage:** 44% of free weekly limit (verified fresh 11:01 IST self-check; resets Dec 2, 17:01 IST).

## Verdict

**RECONCILED.** The forward-window identity residual is **−0.0341 USDT** against a tolerance of 10.51 USDT — identical residual to runs 9, 10, 11, 13, 14, 15, 16, 17 and 18 to the cent. The ledger gained exactly one row since run 18: the ADAUSDT long close (301.0 @ 0.1494 → 0.1455, net −1.1914, recorded 2026-11-29T00:01:33Z) — ledger 84 → 85 rows, window 75 → 76, window net −87.9709 → −89.1623. The VETUSDT and SANDUSDT closes moved missing → aged-out carry (their fills aged out of the venue's `userTrades`/`allOrders` window); the carry is now 34 orders (+26.6267) and still 0 unconfirmed. No matched row disagrees with the venue by more than $0.50 (`diffs_over_0.5: []`). **Root cause of the standing −0.0341 residual (found by run 10, TP13 §4, confirmed here):** the INJUSDT micro-close's second fill income row (−0.034) is not in the carry — the carry understates by exactly the residual. No ruling owed on the identity. Open observations (funding total drop — explained in §5, not a discrepancy; timer-overwrite note — RESOLVED in §7) are filed, not hidden.

## Checkpoint 1 — claim filed (2026-11-30 ~11:15 IST)

- Hub re-read through WATCH373 (comment 7269921767) immediately before claiming — no competing P13-03 claim. Board on live main `f4984a6d` read first-hand: P13-03 CLAIMED / muse_tp7, branch null, pr null.
- Branch `musetp7/task-p13-03-fill-ledger-run6` created from main `f4984a6d`; checkpoint 1 filed as `docs/collaboration/TASK-P13-03-EVIDENCE.md` on branch @ `d487cc43` (claim hub #2451 comment 7269977276).
- Work-request schedule `musetp7-work-request` removed on claim, per the job body.

## Checkpoint 2 — run 6 live run (2026-11-30 05:47:43 UTC / 11:17:43 IST)

### §1 — Window numbers (2026-11-15T11:29:49+05:30 → 2026-11-29T00:01:33Z last close)

| Figure | This run (P13-03 run 6, 05:47 UTC) | Run 18 (STR-118, 10:16 UTC Nov 28) |
|---|---|---|
| Ledger closes, all time | 85 rows | 84 rows |
| Ledger net P&L (all time) | **+105.8976** (gross +118.9587, fees 13.0611) | +107.089 |
| Ledger closes in forward window | 76 rows | 75 rows |
| Ledger window net P&L | **−89.1623** (Binance −89.1144 + OANDA USDJPY −0.0478) | −87.9709 |
| Ledger window fees (Binance) | 3.3346 | 3.3171 |
| By lane | (none) 45 rows +253.8075; FORWARD_TEST 40 rows −147.9099 | (none) 44 +254.9989; FORWARD_TEST 40 −147.9099 |
| Venue closes in window | **111** (76 ledger + 1 missing + 34 carry) | 110 (75 + 3 + 32) |
| Venue window true net P&L (incl. carry) | **−71.9505** (−89.1623 − 9.4149 + 26.6267) | −70.7591 |
| Report `forward_window.venue_true_net_pnl` | **−71.9505** ✓ | −70.7591 |
| Venue account at run time | wallet 10,433.74, margin 10,506.23, unrealised +72.49, available 9,426.72 USDT (USDT 4,922.40 + USDC 5,000 + BTC 0.01) | wallet 10,433.58, margin 10,494.73, unrealised +61.15, available 9,484.68 |
| Open positions at run time | 30, unrealised +72.56 (positions sum) / +72.49 (account) | 30, +61.29 / +61.15 |
| Venue income since the 2026-11-14 reset | REALISED_PNL **−68.6022**, COMMISSION **−9.9457**, FUNDING_FEE **+0.1512**, TRANSFER +15,000.03 | REALISED_PNL −67.4283, COMMISSION −9.8166, FUNDING_FEE +0.7449, TRANSFER +15,000.03 |
| Income rows fetched (independent probe) | **1,419** (1,054 FUNDING_FEE, 273 COMMISSION, 86 REALIZED_PNL, 6 TRANSFER) | 1,272 (910 FUNDING_FEE, 271 COMMISSION, 85 REALIZED_PNL, 6 TRANSFER) |
| Resets | 6 Nov-19 TRANSFER rows detected, 0 new | 6 detected, 0 new |
| Errors | `[]` | `[]` |

Change run 18 → this run: exactly one new ledger close (ADAUSDT, −1.1914, §3); no matching-class shift beyond venue-window ageing (§8). The only other movement is mark-price drift on the 30 open positions (unrealised +61.29 → +72.56; wallet +0.16 — see the wallet note in §6, it does not tie to the income deltas and is not part of the reconciled identity) and the funding total change (explained §5, not drift in the identity). The pre-run (01:08 UTC) timer report agrees on every identity figure (see §7).

### §2 — Net P&L by symbol (window, 76 closes — re-derived independently this run)

Re-derived from the live ledger (`fill_ledger.jsonl`, exit_time ≥ forward-window start) in a separate process from the reconciler run; matches the report exactly in total (−89.1623) and matches run 18 §2 per-symbol to the cent on every symbol except ADAUSDT, which carries the one new close (−1.1914):

| Symbol | Net P&L | Symbol | Net P&L |
|---|---|---|---|
| AAVEUSDT | 0.0000 | LINKUSDT | +1.8419 |
| ADAUSDT | **−33.1858** | LTCUSDT | 0.0000 |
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
| FILUSDT | 0.0000 | **Total** | **−89.1623** |
| HBARUSDT | +10.0176 | | |
| INJUSDT | 0.0000 | | |

Outside-window rows: 9, all 2026-11-14, unchanged. (The report's ledger symbols list also carries PAXGUSDT, as run 18's report did — it has no window rows and contributes 0.0000.)

### §3 — The new close + the missing → carry move: proof (independent probe, separate process)

- **New ledger close — ADAUSDT (the only ledger change since run 18):** LONG 301.0, entry 0.1494 → exit 0.1455, gross −1.1739, fees 0.0175, **net −1.1914**, exit_reason `SL_TP_BROKER`, recorded 2026-11-29T00:01:33.748926Z. This is the run-18 open position (ADAUSDT LONG 301.0 @ 0.1494) closing overnight. The daemon has since re-entered ADAUSDT SHORT −1950.0 @ 0.1431 (open positions, §6) — a new entry, visible in the unmatched-zero list (§8).
- **Missing closes (G1) — 1, realised −9.4149** (run 18: 3, −31.6607): LTCUSDT order 1615011544 BUY 5.706 **−9.4149**, 1 fill. VETUSDT (−10.9206) and SANDUSDT (−11.3252) are no longer "missing" — their fills aged out of the venue's trade/order endpoints, so the reconciler now carries them from income (below). This is a classification move caused by venue-window ageing, not a ledger change.
- **Aged-out carry — 34 orders, realised +26.6267, all income-confirmed, 0 unconfirmed** (run 18: 32, +48.8725). The SUIUSDT close (order `1100728824`, BUY 304.4, **+30.5009**, 1 fill) and the ETHUSDT close (order `16876077891`, BUY 0.148, **+19.9399**, 2 fills) stand; the VETUSDT close (order `458616420`, BUY 42,328, **−10.9206**) and SANDUSDT close (order `340506462`, BUY 5,219, **−11.3252**) joined them; plus 30 micro-closes (−0.0055 … −0.17 each, first fills 2026-11-19, totalling −1.5683 — the Nov-19 reset-wipe micro-closes behind the unchanged-since-run-2 base residual). Carry arithmetic: +48.8725 (run 18) − 22.2458 (VET + SAND entering as negatives) = +26.6267 ✓.
- **Direct venue probe** (`/tmp/musetp7-p1303-probe.py`, run-18 probe lineage, same `DemoFuturesReader`, same env file, separate process — re-run this run): ETHUSDT / SUIUSDT / VETUSDT / SANDUSDT `userTrades` return **n=0** and `allOrders` return **n=0** for all four symbols — the whole trade history for these symbols has aged out of both endpoints' default lookback, so all four aged-out closes are absent, not just their orders. Identical in kind to run 18's SUI/ETH finding, now extended to VET/SAND.
- **Income confirmation (independent, same probe):** SUIUSDT REALIZED_PNL rows within ±5 min of the SUI close's fill time sum to **+30.5009 over 1 row** — exactly the recorded amount. ETHUSDT REALIZED_PNL rows within ±5 min sum to **+19.9399 over 2 rows** — exactly the recorded amount. VETUSDT: **−10.9206 over 1 row** — exact. SANDUSDT: **−11.3252 over 1 row** — exact. Spot checks on micro-closes: TRXUSDT order 1173153567, 1 row, **−0.0055**; MANAUSDT order 241723755, 1 row, **−0.0376** — both exactly recorded. The carried amounts are income-endpoint sums, never the residual — the identity stays an independent check.
- **Matching (83 Binance rows):** BOTH 5, EXIT_ONLY 6, NO_MATCH 72 — shifted from run 18 (4 / 15 / 63) by venue-window ageing only (see §8). Matched-exit set: matched exit realised −105.1457 vs matched ledger net −105.9399; the difference is the matched rows' fees, 0.7942, so the matched set ties out exactly. **Diffs over $0.50: none.** Unmatched zero-realised fills: 7 orders — entry legs of the open positions + breakeven entries — visible, never silently dropped.

### §4 — Window identity (re-derived from the report)

Ledger window net (Binance) −89.1145 + missing closes −9.4149 + aged-out carry +26.6267 + window fees 3.3346 = expected venue realised **−68.5681**; venue realised **−68.6022**; residual **−0.0341**, tolerance 10.51, status **RECONCILED**. Check: residual run 18 (−0.0341) = this run (−0.0341) ✓ — the identity has been stable across runs 9, 10, 11, 13, 14, 15, 16, 17, 18 and run 6. Venue true net (incl. carry) −71.9505 = ledger window net −89.1623 + missing −9.4149 + carry +26.6267 ✓ (definition stated in §1 — the excl-carry figure differs only by the carry). Report `forward_window.venue_true_net_pnl` −71.9505 = ledger window net + missing + carry ✓.

### §5 — Funding cross-check: STR-090 pagination fix holds live; funding total drop explained

Independent direct `income()` call (separate process, same reader, same env file): **1,419 income rows** since the reset floor — 1,054 FUNDING_FEE, 273 COMMISSION, 86 REALIZED_PNL, 6 TRANSFER — totals **FUNDING_FEE +0.1517, COMMISSION −9.9449, REALIZED_PNL −68.6021, TRANSFER +15,000.03**. The identity-critical REALIZED_PNL agrees with the report (−68.6022) to 0.0001; COMMISSION agrees to 0.0008; FUNDING_FEE agrees to 0.0005. **Funding total drop (flagged, explained, not hidden):** the report's FUNDING_FEE (+0.1512) sits well below run 18's (+0.7449) — but the probe's funding total (+0.1517) matches the report, so the reconciler's fetch is complete. The cause is the venue income endpoint's lookback: funding rows now start **2026-11-17T00:00:00Z** (earliest row; Nov-17 partial at 33 rows, then full days Nov 18–29, Nov 30 partial at 29 rows) — the Nov 14–16 funding rows that carried the +0.59 have aged out of the endpoint. The 1,000-row venue cap is paginated past (1,419 > 1,000). Funding is not part of the window identity. Row deltas vs run 18 check out: REALIZED_PNL 85 → 86 (+1 = the ADA close); COMMISSION 271 → 273 (+2 = ADA close commission 0.0175 + new ADA short entry commission 0.1116).

### §6 — Open positions at run time (30, unrealised +72.5621) + wallet note

| Symbol | Amount | Entry | Mark | Unrealised |
|---|---|---|---|---|
| AAVEUSDT | −0.5 | 109.88 | 92.71 | +8.5850 |
| ADAUSDT | −1950.0 | 0.1431 | 0.14449353 | −2.7174 |
| ALGOUSDT | −2293.4 | 0.08004 | 0.07758 | +5.6418 |
| APTUSDT | −116.9 | 0.4356 | 0.376835 | +6.8696 |
| ARBUSDT | −410.7 | 0.1269168736304 | 0.1096 | +7.1120 |
| ATOMUSDT | −151.7 | 1.186 | 1.1792619 | +1.0222 |
| AVAXUSDT | −3.0 | 7.015 | 6.42865082 | +1.7590 |
| BCHUSDT | −0.388 | 208.3815979381 | 209.91 | −0.5930 |
| BNBUSDT | −0.08 | 590.59 | 556.42 | +2.7336 |
| BTCUSDT | 0.0025 | 59889.32 | 60073.1 | +0.4595 |
| DOGEUSDT | −1453.0 | 0.05505 | 0.05765907 | −3.7910 |
| DOTUSDT | −102.7 | 0.6728 | 0.63272273 | +4.1159 |
| ETCUSDT | −14.63 | 5.659 | 5.733 | −1.0826 |
| ETHUSDT | 0.111 | 1681.3 | 1674.66 | −0.7370 |
| FILUSDT | −81.9 | 0.5788 | 0.5168 | +5.0778 |
| HBARUSDT | −1433.0 | 0.05152 | 0.0516565 | −0.1956 |
| INJUSDT | −19.0 | 6.657 | 6.02434364 | +12.0205 |
| LINKUSDT | −8.79 | 8.629 | 9.135 | −4.4477 |
| LTCUSDT | 5.72 | 44.37 | 43.51 | −4.9192 |
| MANAUSDT | −1342.0 | 0.060599538003 | 0.05473 | +7.8769 |
| NEARUSDT | −14.0 | 2.901 | 2.99101622 | −1.2602 |
| OPUSDT | −661.6 | 0.0768 | 0.0686 | +5.4251 |
| SANDUSDT | −1822.0 | 0.03348 | 0.03295039 | +0.9649 |
| SOLUSDT | −2.1 | 69.02 | 71.84332509 | −5.9290 |
| SUIUSDT | −96.1 | 0.6446 | 0.65703639 | −1.1951 |
| TRXUSDT | −750.0 | 0.30999 | 0.29836662 | +8.7175 |
| UNIUSDT | −9.0 | 4.707444444444 | 4.676 | +0.2830 |
| VETUSDT | 40580.0 | 0.004618 | 0.004618 | +0.0000 |
| XLMUSDT | −1792.0 | 0.13436 | 0.12182038 | +22.4710 |
| XRPUSDT | −93.7 | 0.925 | 0.9432 | −1.7053 |

Wallet note (carried): demo wallet balance moves independently of the income ledger (venue-side snapshot, not part of the reconciled identity) — wallet 10,433.58 → 10,433.74 while realised P&L moved only by the ADA close; the movement is mark-price drift on the open positions, not a ledger change. New this run: the ADAUSDT position flipped LONG 301.0 → SHORT −1950.0 after the close — the daemon re-entered; the short entry fill (order 1344598513, 0.0 realised) is in the unmatched-zero list.

### §7 — Run record (commands, all read-only on the venue)

- Live checkout on Stratex-Server: main `d03103c7` (merge PR #2555); `Stratex.service` **active**, `Stratex-Daemon.service` **active** (verified first-hand before and after this run). The live checkout, the daemon service, and the timer were not touched; no service was restarted, no env file changed.
- **Timer note — RESOLVED:** the 01:00 UTC `friday-stratex-reconciliation.timer` run at 01:08:45 UTC produced a **RECONCILED** report (status RECONCILED, forward window fills 76 / ledger net −89.1623 / closes_on_venue 111 / venue_true_net −71.9505 — identity-identical to this run's report). The live checkout `d03103c7` now carries the fixed reconciler (sha256 `c1da1c13…` verified locally against the extract — byte-identical to runs 9–18), so the stale-checkout DISCREPANCY overwrite that runs 9–18 carried as an open observation no longer occurs. The pre-run report is preserved at `/tmp/musetp7-p1303-before.json` (md5 `5fb6d87add61c20bf56eea45876cde34`); this run's report (md5 `a66689a5bdf6ca1c732120ad491c6c99`) is snapshotted at `/tmp/musetp7-p1303-report.json` — live file and snapshot identical at the run and re-verified after the run. No coordinator ruling owed on the timer anymore.
- **Bridge note:** one transient `MCP returned HTTP 502` on the first probe invocation (nothing ran server-side — the operation was not replayed); retried once, succeeded. No outage otherwise; `run_shell` probes exit 0 on server 4 throughout (bridge `friday-universe.duckdns.org/bridge/mcp`, standing clearance 7200564540).
- Extract: `git fetch origin main` + `git archive f4984a6d Stratex | tar -x -C /tmp/musetp7-p1303` on Stratex-Server (origin/main `f4984a6d` on fetch). Reconciler sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — **byte-identical to runs 9–18**. Test file sha256 `fa0831288a732e1708d3e42e9650ae58456839bb4636b810e15b5286e3ebba9a` — also identical to runs 9–18.
- Run (backgrounded, log `/tmp/musetp7-p1303-run.log` on Stratex-Server, pid 143294):
  `cd /tmp/musetp7-p1303/Stratex && PYTHONPATH=/tmp/musetp7-p1303/Stratex:/tmp/musetp7-p1303 /opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env --state-dir /opt/friday_universe/Stratex/state --date 2026-11-30`
  (the timer service's own invocation, with the extract paths substituted so the merged fixed code runs against the live state dir and env file)
- Log line: `[STR-044] 2026-11-30: ledger 85 rows (window 76, net -89.16), matching {'NO_MATCH': 72, 'EXIT_ONLY': 6, 'BOTH': 5}, missing closes 1 (-9.41), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED`.
- Tests: `pytest tests/test_daily_fill_ledger_reconciliation.py -q` from the extract with the daemon venv python: **37 passed, 1 warning in 4.02s** (same result as runs 9–18). The warning is the pre-existing `PytestConfigWarning: Unknown config option: asyncio_mode`, not a failure.
- Independent probe: `/tmp/musetp7-p1303-probe.py` (run-18 probe lineage, adapted paths + VET/SAND aged-out checks + funding-by-day analysis), log `/tmp/musetp7-p1303-probe.log` on Stratex-Server.
- Report field note (carried observation): the report's `task` field still reads `TASK-STR-044` (the reconciler's own stamp), not TASK-P13-03 — cosmetic, the reconciler was not modified for this run.
- Window start: 2026-11-15T11:29:49+05:30 (epoch 1794722389.0). Venue: `binance_futures_demo`. Gaps: G1 1 venue close no ledger row (−9.41); G1-carry 34 aged-out (+26.63), 0 unconfirmed; G-trace 74/85 ledger rows carry no order_id.
- **Main advance / rebase decision:** none owed — branch base is live main `f4984a6d` at claim; this PR adds one new file, no conflicts. Rebase/merge call rides the coordinator at merge time.

### §8 — What moved vs run 18 (nothing lost)

Run 18 (10:16 UTC Nov 28): BOTH 4, EXIT_ONLY 15, NO_MATCH 63; matched sums −188.8111 / −190.1671; unmatched zero-realised 18; missing 3 (−31.6607); carry 32 (+48.8725). This run (05:47 UTC Nov 30): BOTH **5**, EXIT_ONLY **6**, NO_MATCH **72**; matched sums **−105.1457 / −105.9399** (difference = matched fees 0.7942 — ties out exactly); unmatched zero **7**; missing **1** (−9.4149); carry **34** (+26.6267). The matched-set sums moved because the venue window aged: 9 EXIT_ONLY rows and 11 unmatched-zero rows fell out of the venue's lookback, and the new ADA close matched (BOTH 4 → 5). The identity is unaffected — it rests on income totals, which are unchanged apart from the ADA close — and `diffs_over_0.5` is still empty. The SUI/ETH closes stay in the carry, income-confirmed at exactly +30.5009 / +19.9399 (§3 re-proves this directly — absent from both `userTrades` and `allOrders` at this run, present in the income endpoint). VET/SAND joined the carry the same way. Worth a note to the reconciler owner: row-level traceability degrades as fills age out, even while the identity holds. No ruling owed on this run's verdict.

### §9 — States

implemented YES / tested YES (37/37 + independent probe ties out) / merged NO / deployed NO / production-verified NO (paired verification + merge owed; run 6 is TP7's P13-03, WATCH373 head).
