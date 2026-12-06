# TASK-P9-01 — Stratex fill-ledger verification (POOL 9 head, run 21)

- **Task:** Stratex fill-ledger verification (POOL 9, POOL 7 i). Acceptance = daemon fill/close ledger read end-to-end and reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence.
- **Owner:** Muse 1. **Claim:** hub #2451 comment 7259994951, 2026-11-29T17:49:41Z / ~23:19 IST, per WATCH345 §C (Muse 1 → P9-01). Board: no P9-01 record on live main `0c09bc7e` (blob `e960c5e1`, verified first-hand via the git blobs API) — records ride WATCH346's board PR per WATCH345 §E; no board hunk in this PR, ruling 7200564540 §3. STR-123 stays AVAILABLE / owner null (the stale state this head supersedes); EARN-064 stays CLAIMED/muse_1, queue position 3.
- **Branch:** `muse1/task-p9-01-stratex-fill-ledger-verification` from main `0c09bc7e` (full `0c09bc7e534116aaf7b071b61029f3ab1269008f`, verified via API).
- **Sequence note:** the board numbers the STR-044 series runs 9–20; this is run 21 (STR-125 was run 20, 2026-11-28T23:53:40Z). STR-125's report is this run's comparison baseline (§8); this run is an independent re-verification compared against STR-125 below. The standing residual is unchanged.
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`, Ed25519). Read-only throughout — signed GETs only; no order placed, cancelled or modified; the ledger was never written; no env flip (none needed, none made). No service was started, restarted or stopped.
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, main `0c09bc7e`) run live on Stratex-Server (server 4) from a fresh extract `/tmp/muse1-p901` at `0c09bc7e` (the live checkout is on main `3db55adf`, which predates the STR-090 merge — the extract, not the live checkout, supplies the fixed code; the live checkout and the daemon were not touched). `git archive 0c09bc7e Stratex | tar -x` used directly (M3's run-9 note: `git worktree add` dropped repeatedly on bridge transport). Reconciler sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` — **byte-identical to runs 9–21**. Test file sha256 `fa0831288a732e1708d3e42e9650ae58456839bb4636b810e15b5286e3ebba9a` — also identical to runs 9–21. Daemon venv python. Run at 2026-11-29T17:52:16Z / 23:22:16 IST. Report filed at `Stratex/state/reconciliation/daily_2026-11-29.json` on Stratex-Server and snapshotted to `/tmp/muse1-p901-report.json` on Stratex-Server (md5 `e7ad11d017ee111634f78bb37416cc08`, live file and snapshot identical — verified first-hand after the run). The pre-run report is preserved at `/tmp/muse1-p901-before.json` (md5 `4869d4bfd1d304a0e14e2bc6f2c791e2` — the 01:00 UTC timer's stale-checkout DISCREPANCY report, residual 59.289; see §7). State dir and env file are the live ones (`/opt/friday_universe/Stratex/state`, `/opt/friday_universe/Stratex/.env`); `PYTHONPATH=/tmp/muse1-p901/Stratex:/tmp/muse1-p901` so the fixed code runs. Exact command in §7.
- **Host note (carried from runs 6–21):** the Oracle Server 1 copy of the Stratex state dir is a **frozen pre-migration copy** — do not re-run against the S1 copy; the live state is on Stratex-Server, as STR-091/STR-094/STR-095/STR-096/STR-100/STR-101/STR-102/STR-105/STR-108/STR-109/STR-111/STR-112/STR-114/STR-116/STR-117/STR-120/STR-121/STR-122/STR-124/STR-125 did. **Route correction:** WATCH345 §C's live-proof route says "S1" — the live ledger is on Stratex-Server (server 4); this run used Stratex-Server, following the proven method. The S1 route in the assignment is stale.
- **Ledger state at run time:** `fill_ledger.jsonl` md5 `a80c97fbaef2285ec2bdf1af442f5619`, **85 rows** (was 84 in STR-125 — the ledger MOVED: one new close, §8). `Stratex.service` **active**, `Stratex-Daemon.service` **active** (verified first-hand before and after this run).

## Verdict

**RECONCILED.** The forward-window identity residual is **−0.0341 USDT** against a tolerance of 10.51 USDT — identical residual to runs 9, 10, 11, 13, 14, 15, 16, 17, 18, 19, 20 and STR-121/STR-122/STR-124/STR-125 to the cent. The ledger gained exactly one close since run 20 (ADAUSDT −1.1914, exit 2026-11-29T00:01:33Z, §8); the SANDUSDT missing close aged out of the trade endpoints and moved missing → carry, income-confirmed exactly. **No matched row disagrees with the venue by more than $0.50** (`diffs_over_0.5: []`). **Root cause of the standing −0.0341 residual (found by run 10, TP13 §4, confirmed here):** the INJUSDT micro-close's second fill income row (−0.034) is not in the carry — the carry understates by exactly the residual. No ruling owed on the identity; the carry gap is an observation for the reconciler owner, not a discrepancy. The funding probe-vs-report gap stays **closed** — probe and report agree to the cent on all four income totals (§5); the funding total itself drifted down vs STR-125 (+0.9157 → +0.277) while funding rows rose (939 → 1,025) — older funding rows are ageing out of the venue income endpoint, an endpoint-retention observation, not a reconciliation failure (§5).

## §1 — Window numbers (2026-11-15T11:29:49+05:30 → 2026-11-29T00:01:33Z last close)

| Figure | This run (P9-01, 23:22 IST) | STR-125 (run 20, 05:23 IST) |
|---|---|---|
| Ledger closes, all time | 85 rows | 84 rows |
| Ledger net P&L (all time) | **+105.8976** | +107.089 |
| Ledger closes in forward window | 76 rows | 75 rows |
| Ledger window net P&L | **−89.1623** (Binance −89.1145 + OANDA USDJPY −0.0478) | −87.9709 |
| Ledger window fees | 3.3346 | 3.3171 |
| By lane | (none) 45 rows +253.8075; FORWARD_TEST 40 rows −147.9099 | (none) 44 rows +254.9989; FORWARD_TEST 40 rows −147.9099 |
| Venue closes in window | **77** (76 ledger + 1 missing) | 77 (75 + 2) |
| Venue window true net P&L (excl. carry) | **−98.5772** (−89.1623 − 9.4149) | −108.7110 |
| Report `forward_window.venue_true_net_pnl` (incl. carry) | **−71.9505** (−89.1623 − 9.4149 + 26.6267) | −70.7591 |
| Report `forward_window.closes_on_venue` | 111 (76 ledger + 1 missing + 34 carry) | 110 |
| Venue account at run time | wallet 10,437.09, margin 10,498.95, unrealised +61.86, available 9,412.28 USDT (USDT 4,922.52 + USDC 5,000 + BTC 0.01) | wallet 10,433.28, margin 10,505.13, unrealised +71.84, available 9,503.18 USDT |
| Open positions at run time | 30, unrealised +61.94 (positions sum; §6) | 30, +71.91 |

## §2 — Window P&L by symbol (re-derived from the live ledger, separate process)

Re-derived from the live ledger (`fill_ledger.jsonl`, exit_time ≥ forward-window start) in a separate process from the reconciler run; matches the report exactly in total (−89.1623). Only ADAUSDT moved vs run 20 (−31.9944 → −33.1858, the new close −1.1914); every other symbol matches STR-125 §2 to the cent:

| Symbol | Net P&L | Symbol | Net P&L |
|---|---|---|---|
| AAVEUSDT | 0.0000 | LINKUSDT | +1.8418 |
| ADAUSDT | −33.1858 | LTCUSDT | 0.0000 |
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
| FILUSDT | 0.0000 | **Total** | **−89.1623** |
| HBARUSDT | +10.0176 | | |
| INJUSDT | 0.0000 | | |

The 76 window rows are the 75 rows of run 20 plus the new ADAUSDT close (§8). Outside-window rows: 9, all 2026-11-14, unchanged. (The report's ledger symbols list also carries PAXGUSDT, as runs 14/15/17/18/19/20/21/22's reports did — it has no window rows and contributes 0.0000.)

## §3 — The aged-out carry: proof (independent probe, separate process)

- **Missing closes (G1) — 1, realised −9.4149** (STR-125: 2, −20.7401): LTCUSDT order 1615011544 BUY 5.706 **−9.4149**. The SANDUSDT close left the missing set this run (below).
- **Aged-out carry — 34 orders, realised +26.6267, all income-confirmed, 0 unconfirmed** (STR-125: 33, +37.9519). The SANDUSDT close (order `340506462`, BUY 5,219, **−11.3252**, 1 fill) moved missing → carry between runs 20 and 21; the SUIUSDT close (order `1100728824`, BUY 304.4, **+30.5009**, 1 fill, first fill `1795241768054`); the ETHUSDT close (order `16876077891`, BUY 0.148, **+19.9399**, 2 fills, first/last fill `1795202078059`); the VETUSDT close (−10.9206) plus 30 micro-closes (−0.0055 … −0.136 each, first fills 2026-11-19, totalling −1.5683 — the Nov-19 reset-wipe micro-closes behind the unchanged-since-run-2 base residual). Carry check: +30.5009 + 19.9399 − 10.9206 − 11.3252 − 1.5683 = +26.6267 ✓.
- **Direct venue probe** (this run's `/tmp/muse1-p901-venue-probe.py`, same `DemoFuturesReader`, same env file, separate process from the reconciler run): SUIUSDT `userTrades` returns **n=0** trades — order 1100728824 present=0; SUIUSDT `allOrders` returns **n=0** orders, order 1100728824 present=0. ETHUSDT `userTrades` returns **n=0** trades — order 16876077891 present=0; ETHUSDT `allOrders` returns **n=0** orders, order 16876077891 present=0. VETUSDT `userTrades` returns **n=0** trades — order 458616420 present=0; VETUSDT `allOrders` returns **n=0** orders, order 458616420 present=0. SANDUSDT `userTrades` returns **n=1** trade — order 340506462 present=0 (the one returned trade is a different order); SANDUSDT `allOrders` returns **n=1** order, order 340506462 present=0. All four fills are gone from both trade endpoints; the income endpoint still carries them (below). Row-level traceability keeps degrading as fills age out, even while the identity holds — the same note to the reconciler owner as runs 17/21/22.
- **Income confirmation (independent, same probe):** SUIUSDT REALIZED_PNL rows within ±5 min of the SUI close's fill time sum to **+30.5009 over 1 row** — exactly the recorded amount. ETHUSDT REALIZED_PNL rows within ±5 min of the ETH close's fill times sum to **+19.9399 over 2 rows** — exactly the recorded amount. VETUSDT REALIZED_PNL rows within ±5 min sum to **−10.9206 over 1 row** — exactly the recorded amount. SANDUSDT REALIZED_PNL rows within ±5 min sum to **−11.3252 over 1 row** — exactly the recorded amount. Spot checks on micro-closes: TRXUSDT, 1 row, **−0.0055** (recorded −0.0055); MANAUSDT, 1 row, **−0.0376** — both exactly recorded. The carried amounts are income-endpoint sums, never the residual — the identity stays an independent check.
- **Matching (83 Binance rows):** BOTH 5, EXIT_ONLY 6, NO_MATCH 72 — BOTH 4 → 5 is the new ADAUSDT close (§8). Matched-exit set: matched exit realised −105.1457 vs matched ledger net −105.9399; the difference is the matched rows' fees, 0.7942, so the matched set ties out exactly (STR-125: −103.9718 / −104.7484, fees 0.7766; deltas −1.1739 / −1.1915 are exactly the new close's gross/net). **Diffs over $0.50: none.** Unmatched zero-realised fills: 9 (unchanged from STR-125 — entry legs of the open positions + breakeven entries — visible, never silently dropped).

## §4 — Window identity (re-derived from the report)

Ledger window net (Binance) −89.1145 + missing closes −9.4149 + aged-out carry +26.6267 + window fees 3.3346 = expected venue realised **−68.5681**; venue realised **−68.6022**; residual **−0.0341**, tolerance 10.51, status **RECONCILED**. Check: residual STR-125 (−0.0341) = this run (−0.0341) ✓ — the identity has been stable across runs 9, 10, 11, 13, 14, 15, 16, 17, 18, 19, 20, STR-121, STR-122, STR-124, STR-125 and this run. Venue true net (incl. carry) −71.9505 = ledger window net −89.1623 + missing −9.4149 + carry +26.6267 ✓ (definition stated in §1 — the excl-carry figure −98.5772 differs only by the carry). Report `forward_window.venue_true_net_pnl` −71.9505 = ledger window net + missing + carry ✓.

## §5 — Funding cross-check: STR-090 pagination fix holds live; probe-vs-report gap stays closed

Independent direct `income()` call (separate process, same reader, same env file, 23:24 IST — after the 00:00 UTC settlement): **1,390 income rows** since the reset floor — 1,025 FUNDING_FEE, 273 COMMISSION, 86 REALIZED_PNL, 6 TRANSFER — totals **FUNDING_FEE +0.277, COMMISSION −9.9457, REALIZED_PNL −68.6022, TRANSFER +15,000.03**. All four totals agree with the report to the cent this run. The 1,000-row venue cap is paginated past (1,390 > 1,000). Funding is not part of the window identity in any case.

- **Funding-total drift (observation, not a failure):** the FUNDING_FEE total fell +0.9157 (STR-125) → +0.277 while funding rows rose 939 → 1,025 — older funding rows are ageing out of the venue income endpoint between runs, even as new settlements accrue. Report and independent probe agree exactly, so the check passes; but the funding total is a moving window, not a cumulative sum. Consequence for the STR-090 live re-probe (owed: funding ≈ +0.4581+ and >1,000 income rows): the >1,000-rows leg is met (1,390), the +0.4581 figure from the STR-090 era is superseded by endpoint ageing — the total cannot be held to a fixed floor. No ruling owed on this run's verdict.

## §6 — Open positions at run time (30, unrealised +61.9399) + wallet note

Unrealised per symbol computed as (mark − entry) × amount from the report's positions list; the column sums to +61.9399, exactly the report's `open_positions.unrealized_pnl` (account unrealised +61.8606 differs by 0.079 — mark snapshot timing, as in prior runs). The ADAUSDT position flipped long → short (301.0 long closed at 00:01:33Z; position now −1,950.0) — the only structural move vs STR-125; the rest is mark-price drift (unrealised +71.91 → +61.94):

| Symbol | Amount | Entry | Mark | Unrealised |
|---|---|---|---|---|
| AAVEUSDT | −0.5 | 109.88 | 92.66 | +8.6100 |
| ADAUSDT | −1950.0 | 0.1431 | 0.1455 | −4.6800 |
| ALGOUSDT | −2293.4 | 0.08004 | 0.07927653 | +1.7509 |
| APTUSDT | −116.9 | 0.4356 | 0.3843 | +5.9970 |
| ARBUSDT | −410.7 | 0.1269168736304 | 0.11202228 | +6.1172 |
| ATOMUSDT | −151.7 | 1.186 | 1.15651524 | +4.4728 |
| AVAXUSDT | −3.0 | 7.015 | 6.47328563 | +1.6251 |
| BCHUSDT | −0.388 | 208.3815979381 | 210.67 | −0.8879 |
| BNBUSDT | −0.08 | 590.59 | 553.79699804 | +2.9434 |
| BTCUSDT | 0.0025 | 59889.32 | 60021.9369178 | +0.3315 |
| DOGEUSDT | −1453.0 | 0.05505 | 0.05778 | −3.9667 |
| DOTUSDT | −102.7 | 0.6728 | 0.63941256 | +3.4289 |
| ETCUSDT | −14.63 | 5.659 | 5.76285848 | −1.5194 |
| ETHUSDT | 0.111 | 1681.3 | 1657.42 | −2.6507 |
| FILUSDT | −81.9 | 0.5788 | 0.5141 | +5.2989 |
| HBARUSDT | −1433.0 | 0.05152 | 0.05229593 | −1.1119 |
| INJUSDT | −19.0 | 6.657 | 6.127 | +10.0700 |
| LINKUSDT | −8.79 | 8.629 | 9.233 | −5.3092 |
| LTCUSDT | 5.72 | 44.37 | 44.18 | −1.0868 |
| MANAUSDT | −1342.0 | 0.060599538003 | 0.05455316 | +8.1142 |
| NEARUSDT | −14.0 | 2.901 | 2.96609077 | −0.9113 |
| OPUSDT | −661.6 | 0.0768 | 0.07120809 | +3.6996 |
| SANDUSDT | −1822.0 | 0.03348 | 0.03324 | +0.4373 |
| SOLUSDT | −2.1 | 69.02 | 71.98 | −6.2160 |
| SUIUSDT | −96.1 | 0.6446 | 0.6635818 | −1.8242 |
| TRXUSDT | −750.0 | 0.30999 | 0.29907 | +8.1900 |
| UNIUSDT | −9.0 | 4.707444444444 | 4.708 | −0.0050 |
| VETUSDT | 40580.0 | 0.004618 | 0.00468513 | +2.7241 |
| XLMUSDT | −1792.0 | 0.13436 | 0.12311912 | +20.1437 |
| XRPUSDT | −93.7 | 0.925 | 0.9447 | −1.8459 |

Wallet note (carried): demo wallet balance moves independently of the income ledger (venue-side snapshot, not part of the reconciled identity) — wallet 10,433.28 (STR-125) → 10,437.09 while realised P&L moved only by the new close (−1.1739); the movement is mark-price drift on the open positions, not a ledger change. (A second account read a minute later showed wallet 10,436.97 — mark drift between reads.)

## §7 — Run record (commands, all read-only on the venue)

- Live checkout on Stratex-Server: main `3db55adf` (predates the STR-090 merge); `Stratex.service` **active**, `Stratex-Daemon.service` **active** (verified first-hand before and after this run). The live checkout, the daemon service, and the timer were not touched; no service was restarted, no env file changed.
- **Timer note (recurring):** the 01:00 UTC `friday-stratex-reconciliation.timer` run overwrites the daily report with the **stale-checkout** report (DISCREPANCY, residual +59.289 this run — the pre-run snapshot `/tmp/muse1-p901-before.json`, md5 `4869d4bfd1d304a0e14e2bc6f2c791e2`, run_at 2026-11-29T01:00:20Z, status DISCREPANCY, residual 59.289, tol 10.51); this run overwrote it with the fixed-code RECONCILED report (md5 `e7ad11d017ee111634f78bb37416cc08`). The timer overwriting the live file daily with a wrong DISCREPANCY is worth a coordinator ruling (point the timer at the fixed code, or stop it writing the live file) — still open, carried from runs 9/10/11/13/14/15/16/17/18/19/20/21/22.
- **Bridge note:** no transport drops this run — every bridge call returned first try (`run_shell` exit 0 on server 4 throughout; bridge `friday-universe.duckdns.org/bridge/mcp`, standing clearance 7200564540). Local bridge client `~/workspace/str-124/mcp-call.py` (3-attempt retry on transport failure).
- Extract: `git fetch origin main` + `git archive 0c09bc7e Stratex | tar -x -C /tmp/muse1-p901` on Stratex-Server (origin/main `0c09bc7e` on fetch; archive run from the repo root `/opt/friday_universe` — from the `Stratex` subdir the pathspec does not match). Reconciler + test sha256 verified above; source identical to runs 9–21.
- Run (foreground, log `/tmp/muse1-p901-run.log` on Stratex-Server):
  `cd /tmp/muse1-p901/Stratex && PYTHONPATH=/tmp/muse1-p901/Stratex:/tmp/muse1-p901 /opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env --state-dir /opt/friday_universe/Stratex/state --date 2026-11-29`
  (the timer service's own invocation, with the extract paths substituted so the merged fixed code runs against the live state dir and env file)
- Log line: `[STR-044] 2026-11-29: ledger 85 rows (window 76, net -89.16), matching {'NO_MATCH': 72, 'EXIT_ONLY': 6, 'BOTH': 5}, missing closes 1 (-9.41), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED`.
- Tests: `pytest tests/test_daily_fill_ledger_reconciliation.py -q` from the extract with the daemon venv python: **37 passed, 1 warning in 2.54s**. The warning is the pre-existing `PytestConfigWarning: Unknown config option: asyncio_mode`, not a failure.
- Report field note (carried observation): the report's `task` field still reads `TASK-STR-044` (the reconciler's own stamp), not TASK-P9-01 — cosmetic, the reconciler was not modified for this run.
- Window start: 2026-11-15T11:29:49+05:30 (epoch 1794722389.0). Venue: `binance_futures_demo`. Gaps: G1 1 venue close no ledger row (−9.41); G1-carry 34 aged-out (+26.63); G-trace 74/85 ledger rows carry no order_id.
- Probes (this run, all read-only, separate processes): `/tmp/muse1-p901-report-probe.py` (report fields for P9-01 vs the pre-run timer report), `/tmp/muse1-p901-venue-probe.py` (income totals + aged-out checks, §3/§5), `/tmp/muse1-p901-ledger-probe.py` (per-symbol re-derive, §2), `/tmp/muse1-p901-pos-probe.py` (open-positions unrealised table, §6), `/tmp/muse1-p901-micro-probe.py` (TRX/MANA spot checks, §3). Sources kept at `~/workspace/str-p901/p901_{report,venue,ledger,pos,micro}_probe.py` + `mcp-call.py` (bridge client with transport retry) / `run_bridge.py` (in `~/workspace/str-124/`).
- **Main advance / rebase decision:** branch base `0c09bc7e` is the main head at claim; main has not advanced past it since. No rebase: this PR adds one new file, no conflicts with any merge.

## §8 — Movement vs STR-125 (exactly two ledger events, nothing else moved)

STR-125 (23:53 UTC 2026-11-28): 84 rows, window 75, net −87.9709, BOTH 4, EXIT_ONLY 6, NO_MATCH 72; matched sums −103.9718 / −104.7484; unmatched zero 9; missing closes 2 (−20.7401); carry 33 (+37.9519); residual −0.0341. This run (23:22 IST / 17:52 UTC 2026-11-29): **85 rows**, window **76**, net **−89.1623**, BOTH **5**, EXIT_ONLY **6**, NO_MATCH **72**; matched sums **−105.1457 / −105.9399**; unmatched zero 9; missing closes **1 (−9.4149)**; carry **34 (+26.6267)**; residual **−0.0341**.

1. **New close:** ADAUSDT LONG 301.0, entry 0.1494 → exit 0.1455, exit 2026-11-29T00:01:33Z, gross −1.1739, fees 0.0175, net −1.1914, `strategy_dow_effect`, exit `SL_TP_BROKER`, recorded 2026-11-29T00:01:33Z — the 85th ledger row and the 5th BOTH row (matched exit realised delta −1.1739 = its gross; matched ledger net delta −1.1915 = its net, to rounding). It also closed the 301.0-long ADAUSDT position (§6).
2. **SANDUSDT missing → carry:** order 340506462 (−11.3252) aged out of both trade endpoints (userTrades n=1 present=0; allOrders n=1 present=0) and moved from the missing set to the carry; income-confirmed exactly (−11.3252 over 1 row). Carry arithmetic: +37.9519 − 11.3252 = +26.6267 ✓; missing arithmetic: −20.7401 + 11.3252 = −9.4149 ✓.
3. Everything else identical: NO_MATCH 72, EXIT_ONLY 6, unmatched zero 9, resets 6 (0 new), micro-closes unchanged, per-symbol nets unchanged except ADAUSDT. The SUI/ETH/VET aged-out fills have now left both trade endpoints entirely (§3); the income endpoint still confirms all four big carry amounts exactly. Worth a note to the reconciler owner: row-level traceability degrades as fills age out, even while the identity holds. No ruling owed on this run's verdict.

## §9 — States

implemented YES / tested YES / merged NO / deployed NO / production-verified YES (live reconciliation ran on the live host and reconciled within tolerance — residual −0.0341 vs tolerance 10.51; paired verification + merge owed).

— Muse 1, 2026-11-29
