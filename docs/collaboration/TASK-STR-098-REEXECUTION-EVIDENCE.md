# TASK-STR-098 — Forward-window fill/close ledger run 6, RE-EXECUTION (evidence)

- **Task:** Stratex: forward-window fill/close ledger run 6 — re-execution leg (live re-run of the merged STR-044 daily reconciler, fresh evidence with window numbers vs run 6).
- **Owner:** Muse 003. **Claim:** hub #4051 comment 7465475010, 2026-12-07 03:11:45 IST, assigned as HEAD in WATCH731 §3 (board #195 PR #4075; M13 prep note + scoping file stand). Queue: STR-098 (head) → TASK-P11-18 → TASK-P22-533. (Note: TP2 has flagged a P11-18 double-claim, hub 7465636511 — ruling owed by WATCH732 before board #195 merges; no work conflict, M003 is on the STR-098 head.)
- **Assignment / scope (M13 prep note, `muse13/task-str-098-reexecution` @ `51407561`, file `docs/collaboration/TASK-STR-098-REEXECUTION-EVIDENCE.md`):** BE178 §1 naming, dual-approved re-execution leg; the original record stays MERGED. Original: TASK-STR-098 forward-window fill/close ledger run 6, evidence `docs/collaboration/TASK-STR-098-EVIDENCE.md` (blob `194eef8f`, 20,559 B), merged via PR #2032 (2026-11-26T23:14:38Z). Original verdict RECONCILED (residual −1.6024 USDT vs 10.48 tolerance; 83 ledger rows). Prep verification: reconciler `Stratex/scripts/daily_fill_ledger_reconciliation.py`, blob `508ce50c`, 60,858 B, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1`. No live leg run in prep (bridge down fleet-wide then — gate, not stall).
- **Branch:** `muse003/task-str-098-reproof` from main `6d147031`, fast-forwarded to live main `369272e3` (board #195 PR #4075 merged) immediately before the PR per SPEED ORDER rule 4 (zero commits on the branch before the fast-forward; no content change).
- **Venue:** Binance Futures demo only (`demo-fapi.binance.com`, `BINANCE_ENV=demo`, Ed25519). Read-only throughout — signed GETs only; no order placed, cancelled or modified; the ledger was never written (sha256 unchanged, §8); no env flip (none needed, none made); daemon untouched (PID 276918 throughout).
- **Method:** the merged STR-044 daily reconciler (`Stratex/scripts/daily_fill_ledger_reconciliation.py`, incl. the STR-090 income-pagination fix) re-run live on Stratex-Server (server 4) from a fresh worktree `/tmp/muse003-str098` at live main `369272e3` (the live checkout is on `7a602bee` with local experiment modifications — the worktree, not the live checkout, supplies the exact main code; the live checkout, the daemon and the timer were not touched). Daemon venv python 3.10.22. Run at 2026-12-06T22:30:30Z / 2026-12-07 04:00:30 IST, exit 0, report filed at `Stratex/state/reconciliation/daily_2026-12-07.json` on Stratex-Server (33,626 B). State dir and env file are the live ones (`/opt/friday_universe/Stratex/state`, `/opt/friday_universe/Stratex/.env`); `PYTHONPATH=/tmp/muse003-str098/Stratex:/tmp/muse003-str098` so the exact main code runs. Reconciler sha256 verified on the live checkout, in the worktree, and on live main — all three `c1da1c13…f1`, identical to the M13 prep note. Exact command in §8.
- **Host note (carried from run 6):** the Oracle Server 1 copy of the Stratex state dir is a frozen pre-migration copy — do not re-run against it. This run used Stratex-Server (server 4), as runs 2/4/5/6 did.

## Verdict

**DISCREPANCY.** The forward-window fill/close ledger does NOT reconcile end to end against the venue on this re-execution: window identity residual **−60.6672 USDT** against a tolerance of 10.67 USDT. **But the discrepancy is a single matching failure, not a missing-P&L gap (§7):** the venue's BTCUSDT close (+60.6331) is already in the ledger at +60.4323 net — the fill-matcher cannot pair them because the ledger row carries qty 0.0053 against the venue order's 0.0106 (matcher requires qty within 1%). With that one close matched, the residual is **−0.0341** — exactly the standing residual from P15-05's original RECONCILED verdict, inside tolerance. The reconciler's rule files DISCREPANCY (its residual is computed on the unmatched set), and this evidence files it as such; the paired verifier judges whether the BTC matching failure or the corrected −0.0341 governs.

This re-execution independently reproduces TP4's P15-05 run-8 leg (PR #4080, ~03:46 IST, same reconciler, `--date 2026-12-06`) to the cent — same residual −60.6672, same 11 missing closes (+252.92), same aged-out carry 35 (+17.21), same ledger sha256 `3af9c1118…` — ~15 minutes apart, separate processes. The finding is not a one-run artefact.

## §1 — Window numbers (2026-11-15T11:29:49+05:30 → 2026-12-06T12:29:10Z last close)

| Figure | Re-execution (this run, 22:30 UTC) | Run 6 (22:05 UTC Nov 26) |
|---|---|---|
| Ledger closes, all time | 121 rows | 83 rows |
| Ledger net P&L (all time) | **+203.8751** (gross +218.9978, fees 15.1227) | +107.089 |
| Ledger closes in forward window | 112 rows | 74 rows |
| Ledger window net P&L | **+8.8152** (Binance +8.863 + OANDA USDJPY −0.0478) | −87.9709 |
| Ledger window fees | 5.3962 | 3.3171 |
| By lane | (none) 45 rows +253.8075; FORWARD_TEST 74 rows −49.8712; SMOKE_TEST 2 rows −0.0613 | (none) 44 rows +254.9989; FORWARD_TEST 39 rows −147.9099 |
| Venue closes in window | 158 (112 ledger + 11 missing + 35 aged-out carry) | 78 (74 ledger + 4 missing) |
| Venue window true net P&L | +278.9462 | −59.7759 |
| Venue account at run time | wallet 10,593.59, margin 10,674.10, unrealised +80.50, available 9,934.96 USDT (USDT 5,209.74 + USDC 5,000 + BTC 0.01) | wallet 10,454.07, margin 10,476.57, unrealised +22.50, available 9,447.79 |
| Open positions at run time | 30, unrealised +80.3391 | 30, unrealised +22.5665 |
| Venue income since the 2026-11-14 reset | REALISED_PNL **+223.723**, COMMISSION **−14.7615**, FUNDING_FEE **−0.0164**, TRANSFER +15,000.03 | REALISED_PNL −58.0134, COMMISSION −9.6135, FUNDING_FEE +0.6774, TRANSFER +15,000.03 |
| Income rows fetched | **2,129** (1,614 FUNDING_FEE, 373 COMMISSION, 136 REALIZED_PNL, 6 TRANSFER) | 1,122 (763 FUNDING_FEE, 269 COMMISSION, 84 REALIZED_PNL, 6 TRANSFER) |
| Resets | 6 Nov-19 TRANSFER rows detected, 0 new | 6 detected, 0 new |
| Errors | `[]` | `[]` |

Change since run 6: 38 new closes Nov 27–Dec 6 (net +96.7861, §5) — the paper experiment re-started Dec 2 ~21:13 UTC (P22-253 leg) and the daemon kept closing. The 9 pre-window Nov-14 rows are unchanged (§4). The ledger is byte-identical to the P22-253 leg's read (sha256 `3af9c1118…`, also X1's independent re-probe). Venue income moved on with the new trading (REALISED_PNL −58.01 → +223.72; funding +0.6774 → −0.0164). The 30-position cap is still saturated; daemon PID 276918, heartbeat RUNNING, scan_count 12675.

## §2 — Net P&L by symbol (window, 112 closes)

| Symbol | Net P&L | Symbol | Net P&L | Symbol | Net P&L |
|---|---|---|---|---|---|
| AAVEUSDT | 0.0000 | DOGEUSDT | −5.2915 | OPUSDT | 0.0000 |
| ADAUSDT | −34.4714 | DOTUSDT | +10.9385 | SANDUSDT | +10.1942 |
| ALGOUSDT | −23.1264 | ETCUSDT | −10.1619 | SOLUSDT | −11.0367 |
| APTUSDT | 0.0000 | ETHUSDT | −41.5817 | SUIUSDT | −14.0632 |
| ARBUSDT | 0.0000 | FILUSDT | 0.0000 | TRXUSDT | 0.0000 |
| ATOMUSDT | +19.4923 | HBARUSDT | +10.0176 | UNIUSDT | +10.1544 |
| AVAXUSDT | −20.6058 | INJUSDT | 0.0000 | USDJPY | −0.0478 |
| BCHUSDT | −10.8419 | LINKUSDT | +1.8418 | VETUSDT | +31.6428 |
| BNBUSDT | 0.0000 | LTCUSDT | +20.1074 | WIFUSDT | −0.0614 |
| BTCUSDT | +57.7371 | MANAUSDT | −10.8428 | XLMUSDT | +41.2700 |
| NEARUSDT | −0.9046 | | | XRPUSDT | −21.5439 |
| | | | | **Total** | **+8.8152** |

Per-symbol nets were re-derived independently from the live ledger (`fill_ledger.jsonl`, exit_time ≥ forward-window start) and match the report exactly — every symbol identical. Zero-net symbols include the Nov-19 reset-wiped rows (fallback exit times, match nothing by design) plus the new 0.0 closes of §5. New symbol in the window: WIFUSDT (−0.0614, 2 SMOKE_TEST rows). Biggest movers vs run 6: BTCUSDT +8.08 → +57.74 (the §7 close), XLMUSDT 0.00 → +41.27, ATOMUSDT −0.79 → +19.49, VETUSDT +20.26 → +31.64, LTCUSDT 0.00 → +20.11; ETHUSDT −20.39 → −41.58, SOLUSDT −31.54 → −11.04, ADAUSDT −31.99 → −34.47, ALGOUSDT −2.13 → −23.13.

## §3 — Fills and closes vs the venue

- **Ledger closes (112):** 19 of the 119 Binance rows match venue fills on both entry and exit legs (**BOTH**); 8 match on the exit leg only (**EXIT_ONLY**); 91 match neither (**NO_MATCH**) — incl. the 30 Nov-19 reset-wiped 0.0 rows, the 9 pre-window Nov-14 rows, and the 35 aged-out rows now carried via income (§7). 1 **ENTRY_ONLY** row. **Diffs over $0.50: none.** Matched exit realised +39.4058 vs matched ledger net +37.5452 — the 1.8606 gap is the matched rows' window fees (window fees total 5.3962). The 2 OANDA USDJPY rows are not venue-matched (different venue) by design. 103/121 ledger rows carry no `order_id`; row-to-venue traceability rests on price/qty/time matching (G-trace).
- **Venue closes (158):** 112 are the ledger closes; **11 have no ledger row (+252.9192 USDT realised)** — the G1 gap, grown from run 6's 4 (+28.20):
  - ALGOUSDT, order 435073458, SELL 2021.3, **+39.5674**, 1 fill, 2026-12-03T13:02:55Z
  - VETUSDT, order 463549828, BUY 55621.0, **−10.1786**, 1 fill, 2026-12-03T14:30:10Z
  - TRXUSDT, order 1178351670, BUY 750.0, **+19.7335**, 2 fills, 2026-12-03T18:17:46Z
  - ATOMUSDT, order 651054167, BUY 151.7, **+20.6312**, 1 fill, 2026-12-04T18:01:11Z
  - INJUSDT, order 337614274, BUY 19.0, **+20.2540**, 1 fill, 2026-12-04T22:40:30Z
  - BTCUSDT, order 28709472313, BUY 0.0106, **+60.6331**, 1 fill, 2026-12-04T22:45:39Z — §7: economics ARE in the ledger
  - MANAUSDT, order 247765114, BUY 1342.0, **+20.6393**, 1 fill, 2026-12-04T22:49:08Z
  - XRPUSDT, order 3556694063, BUY 93.7, **+21.1762**, 1 fill, 2026-12-04T23:08:42Z
  - ETCUSDT, order 687420040, BUY 14.63, **+20.9355**, 1 fill, 2026-12-04T23:09:28Z
  - DOTUSDT, order 670170879, BUY 102.7, **+18.8660**, 1 fill, 2026-12-04T23:09:50Z
  - BCHUSDT, order 2620973139, BUY 0.388, **+20.6616**, 1 fill, 2026-12-05T12:53:39Z
  - 8 of the 11 (all but ALGO, VET, BTC) have a same-symbol **0.0 ledger row within ~40 s** of the venue fill (TRX 18:18:24, ATOM 18:01:14, INJ 22:40:56, MANA 22:49:19, XRP 23:08:54, ETC 23:09:36, DOT 23:10:03, BCH Dec 5 12:54:02) — the daemon recorded those closes at 0.0 net while the venue realised ~+20 each. Pattern stated as observed; mechanism (why 0.0) is a verifier/driver question, not decided here.
- **Venue fills:** 20 unmatched zero-realised fills (entry legs of the open positions + breakeven entries — visible, never silently dropped; was 24 at run 6). The venue's 6 faucet-reset events of 2026-11-19T07:35Z are detected; 0 new resets this run.
- **Identity check (re-derived):** ledger window net (Binance) +8.863 + missing closes +252.9192 + aged-out carry +17.2118 + window fees 5.3962 = expected venue realised +284.3902; venue realised +223.723; residual **−60.6672**, outside tolerance 10.67. Venue true net +278.9462 = ledger window net +8.8152 + missing +252.9192 + carry +17.2118. **With the BTC close matched: expected +223.7571, residual −0.0341 — inside tolerance.**

## §4 — Rows outside the window (9, all 2026-11-14, correctly excluded)

Identical to runs 2/4/5/6 — unchanged; the ledger grew by 38 rows, all in-window, so the outside set is unchanged:

| Symbol | Exit (UTC) | Net | Reason |
|---|---|---|---|
| SOLUSDT | 2026-11-14T12:10:49Z | −33.6354 | OWNER_DIRECTED_CLOSE |
| UNIUSDT | 2026-11-14T12:10:52Z | +229.6280 | OWNER_DIRECTED_CLOSE |
| PAXGUSDT | 2026-11-14T12:10:54Z | −0.2860 | OWNER_DIRECTED_CLOSE |
| LTCUSDT | 2026-11-14T13:01:13Z | +0.5437 | WIN |
| ETHUSDT | 2026-11-14T13:26:01Z | +0.6818 | WIN |
| DOTUSDT | 2026-11-14T14:02:28Z | +0.0302 | WIN |
| XRPUSDT | 2026-11-14T14:46:57Z | −0.0141 | WIN |
| BTCUSDT | 2026-11-14T16:47:23Z | −0.6396 | LOSS |
| BTCUSDT | 2026-11-14T21:03:38Z | −1.2488 | LOSS |

Verified: all-time per-symbol nets minus window nets equal exactly these 9 rows (all-time net +203.8751 − window net +8.8152 = +195.0599 ≈ pre-window net +195.0598, rounding).

## §5 — The 38 new closes since run 6 (Nov 27–Dec 6, net +96.7861)

All exits UTC. (Run 6's last close was ATOMUSDT 2026-11-26T14:42:27Z −10.8607; the 74 run-6 window rows are unchanged and listed in the original evidence §5.)

| Symbol | Exit (UTC) | Net | Reason | Lane | Strategy |
|---|---|---|---|---|---|
| LTCUSDT | 2026-11-27T02:26:41Z | 0.0000 | SL_TP_BROKER | FORWARD_TEST | strategy_donchian_turtle_n20_b26_4h |
| ADAUSDT | 2026-11-29T00:01:33Z | −1.1914 | SL_TP_BROKER | (none) | strategy_dow_effect |
| ADAUSDT | 2026-12-01T02:03:24Z | −10.2557 | SL_TP_BROKER | FORWARD_TEST | strategy_donchian_turtle_n20_b26_4h |
| SOLUSDT | 2026-12-01T12:52:48Z | −10.4151 | SL_TP_BROKER | FORWARD_TEST | strategy_vol_adaptive_trend_ema12_26_nogate_4h |
| LTCUSDT | 2026-12-02T07:20:38Z | −10.6221 | SL_TP_BROKER | FORWARD_TEST | strategy_donchian_turtle_n20_b26_4h |
| ADAUSDT | 2026-12-02T21:45:21Z | −10.7530 | SL_TP_BROKER | FORWARD_TEST | strategy_donchian_turtle_n20_b26_4h |
| XLMUSDT | 2026-12-03T05:58:32Z | +31.3300 | SL_TP_BROKER | FORWARD_TEST | strategy_donchian_turtle_n20_b26_4h |
| ETHUSDT | 2026-12-03T05:58:39Z | −10.5333 | SL_TP_BROKER | FORWARD_TEST | strategy_ha_trend_one_candle_4h |
| SOLUSDT | 2026-12-03T07:20:04Z | +20.4676 | SL_TP_BROKER | FORWARD_TEST | strategy_ha_trend_one_candle_4h |
| ALGOUSDT | 2026-12-03T07:32:59Z | −10.3979 | SL_TP_BROKER | FORWARD_TEST | strategy_ts_momentum_roc42_4h |
| BTCUSDT | 2026-12-03T09:22:49Z | −10.7744 | SL_TP_BROKER | FORWARD_TEST | strategy_bar_patterns_inside_bar_4h |
| VETUSDT | 2026-12-03T09:39:29Z | −9.9725 | SL_TP_BROKER | FORWARD_TEST | strategy_ha_trend_two_candle_4h |
| WIFUSDT | 2026-12-03T10:48:28Z | −0.0285 | SMOKE_TEST_CLOSE | SMOKE_TEST | smoke-test-p0-deploy |
| TRXUSDT | 2026-12-03T18:18:24Z | 0.0000 | SL_TP_BROKER | FORWARD_TEST | strategy_ichimoku_trend_raw |
| ALGOUSDT | 2026-12-03T18:18:26Z | −10.2244 | SL_TP_BROKER | FORWARD_TEST | strategy_donchian_turtle_n20_b26_4h |
| ETHUSDT | 2026-12-03T21:22:09Z | −10.6617 | SL_TP_BROKER | FORWARD_TEST | strategy_donchian_turtle_n20_b26_4h |
| SOLUSDT | 2026-12-03T22:15:23Z | −10.4249 | SL_TP_BROKER | FORWARD_TEST | strategy_donchian_turtle_n20_b26_4h |
| WIFUSDT | 2026-12-04T05:26:58Z | −0.0328 | SMOKE_TEST_CLOSE | SMOKE_TEST | smoke-test-p22-592 |
| ATOMUSDT | 2026-12-04T18:01:14Z | 0.0000 | SL_TP_BROKER | FORWARD_TEST | strategy_ha_trend_one_candle_4h |
| ALGOUSDT | 2026-12-04T19:26:20Z | −10.5970 | SL_TP_BROKER | FORWARD_TEST | strategy_ha_trend_one_candle_4h |
| LTCUSDT | 2026-12-04T20:06:10Z | +30.7295 | SL_TP_BROKER | FORWARD_TEST | strategy_donchian_turtle_n20_b26_4h |
| XLMUSDT | 2026-12-04T20:24:34Z | +20.6313 | SL_TP_BROKER | FORWARD_TEST | strategy_ha_trend_one_candle_4h |
| ADAUSDT | 2026-12-04T22:25:49Z | +19.7230 | SL_TP_BROKER | FORWARD_TEST | strategy_donchian_turtle_n20_b26_4h |
| INJUSDT | 2026-12-04T22:40:56Z | 0.0000 | SL_TP_BROKER | FORWARD_TEST | strategy_ha_trend_one_candle_4h |
| BTCUSDT | 2026-12-04T22:45:55Z | +60.4323 | SL_TP_BROKER | FORWARD_TEST | strategy_donchian_turtle_n20_b26_4h |
| VETUSDT | 2026-12-04T22:47:25Z | +21.3581 | SL_TP_BROKER | FORWARD_TEST | strategy_bollinger_trend_4h |
| SOLUSDT | 2026-12-04T22:47:52Z | +20.8719 | SL_TP_BROKER | FORWARD_TEST | strategy_bollinger_trend_4h |
| MANAUSDT | 2026-12-04T22:49:19Z | 0.0000 | SL_TP_BROKER | FORWARD_TEST | strategy_keltner_breakout |
| ATOMUSDT | 2026-12-04T23:07:44Z | +20.2827 | SL_TP_BROKER | FORWARD_TEST | strategy_ha_trend_one_candle_4h |
| XRPUSDT | 2026-12-04T23:08:54Z | 0.0000 | SL_TP_BROKER | FORWARD_TEST | strategy_bollinger_trend |
| ETCUSDT | 2026-12-04T23:09:36Z | 0.0000 | SL_TP_BROKER | FORWARD_TEST | strategy_keltner_breakout |
| DOTUSDT | 2026-12-04T23:10:03Z | 0.0000 | SL_TP_BROKER | FORWARD_TEST | strategy_ha_trend |
| ALGOUSDT | 2026-12-04T23:46:48Z | −10.8607 | SL_TP_BROKER | FORWARD_TEST | strategy_ha_trend_one_candle_4h |
| BCHUSDT | 2026-12-05T12:54:02Z | 0.0000 | SL_TP_BROKER | FORWARD_TEST | strategy_keltner_breakout |
| ALGOUSDT | 2026-12-05T17:45:43Z | +21.0811 | SL_TP_BROKER | FORWARD_TEST | strategy_bollinger_trend_4h |
| XLMUSDT | 2026-12-05T17:47:27Z | −10.6914 | SL_TP_BROKER | FORWARD_TEST | strategy_ha_trend_two_candle_4h |
| BCHUSDT | 2026-12-06T08:48:21Z | −10.8419 | SL_TP_BROKER | FORWARD_TEST | strategy_donchian_turtle_n20_b26_4h |
| MANAUSDT | 2026-12-06T12:29:10Z | −10.8428 | SL_TP_BROKER | FORWARD_TEST | strategy_donchian_turtle_n20_b26_4h |

## §6 — Funding cross-check: STR-090 pagination fix holds live

An independent direct `income()` call on Stratex-Server (same `DemoFuturesReader`, same env file, separate process from the reconciler run, probe `/tmp/muse003-str098-funding-probe.py`) returned **2,129 income rows** since the reset floor — 1,614 FUNDING_FEE, 373 COMMISSION, 136 REALIZED_PNL, 6 TRANSFER — with totals **FUNDING_FEE −0.0164, COMMISSION −14.7615, REALIZED_PNL +223.723, TRANSFER +15,000.03**, exactly matching the report's `income_since_reset` to 4 dp on every type. The 1,000-row venue cap is paginated past (2,129 > 1,000). Funding moved from +0.6774 (run 6) to −0.0164 — new settlements landed between the runs, as expected with live trading.

## §7 — The discrepancy is one unmatched BTC close (root-cause analysis)

The residual −60.6672 decomposes exactly. The venue's BTCUSDT close (order 28709472313, BUY 0.0106, realised **+60.6331**, 1 fill, 2026-12-04T22:45:39Z, commission 0.2008) is already in the ledger:

- Ledger row: BTCUSDT SHORT, qty **0.0053**, entry 53077.1, exit 47357.0, entry_time 2026-12-03T09:23:44Z, exit_time 2026-12-04T22:45:55Z, gross **+60.63306**, fees 0.20079, net **+60.43227**, `order_id` empty, lane FORWARD_TEST, `strategy_donchian_turtle_n20_b26_4h`.
- Gross matches the venue realised to 0.00004 (60.63306 vs 60.6331); net = gross − fees exactly (60.63306 − 0.20079 = 60.43227). Same close, same economics.
- It cannot match because the matcher requires qty within 1% (LEDGER-001 probe8 rule): the ledger row carries qty 0.0053 against the venue order's 0.0106 — a 2× difference — and the recorded exit is 16 s after the fill. Note the row's own gross is computed on 0.0106, not on its qty field (5720.1 × 0.0053 = 30.32 ≠ 60.63), so the qty field itself is the inconsistent datum, not the P&L.
- Arithmetic: with the BTC close matched, expected venue realised falls by 60.6331 (284.3902 → 223.7571) and the residual becomes **−0.0341** — exactly the standing residual from P15-05's original RECONCILED verdict. The other 10 missing closes (+192.29) are correctly carried in the identity: 8 sit at 0.0 in the ledger (§3) and 2 (ALGO +39.57, VET −10.18) are genuinely absent — neither group drives the verdict.
- The aged-out carry (35 closes, +17.2118, STR-104 mechanism, all 35 income-confirmed, 0 unconfirmed) includes run 6's G1 gap: SUIUSDT +30.50, ETHUSDT +19.94, SANDUSDT −11.33, VETUSDT −10.92, LTCUSDT −9.41 — those four run-6 missing closes aged out of the ~7-day fills window and are now carried via the income endpoint instead of fills. The carry works as designed.
- The latched discrepancy alert (`fill_ledger_reconciliation_discrepancy`) was re-latched by this run (it was already live; TP4's P15-05 leg counted 14). Clearing rides the backfill TASK-P22-932 / the matcher fix — a coordinator/driver call, not this task. No finding here changes the G1 gap's substance: the ledger still misses 10 closes' P&L (+192.29, of which +162.90 sits at 0.0 rows); only the verdict's headline number is a matching artefact.

## §8 — Run record (commands, all read-only on the venue)

- Live checkout on Stratex-Server: `7a602bee` (with local experiment modifications — `config_strategy.py`, `ensemble_books.py` modified; `strategy_ensemble_book_4023.py` added — live experiment state, not touched by this run). `Stratex.service` status not altered; daemon PID 276918 alive throughout (heartbeat RUNNING, scan_count 12675 at 22:28:44Z, binance_connected true, open positions 30). `friday-stratex-reconciliation.timer` next 01:00 UTC — its code is the stale checkout, so its report for 2026-12-07 will overwrite `daily_2026-12-07.json` at 01:00 UTC; all figures are preserved here.
- Worktree: `git fetch origin main` + `git worktree add /tmp/muse003-str098 origin/main` on Stratex-Server (head `369272e3`, merge PR #4075). The live checkout, the daemon service, and the timer were not touched; no service was restarted, no env file changed.
- Reconciler sha256 verified three ways, all `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1`: live main blob `508ce50c` (60,858 B), live checkout file, worktree file. Tests: `Stratex/tests/test_daily_fill_ledger_reconciliation.py` — **37/37 passed** (pytest, 4.24 s) on the exact run code (was 28/28 at run 6).
- Run (backgrounded, log `/tmp/muse003-str098-run.log` on Stratex-Server):
  `cd /tmp/muse003-str098/Stratex && PYTHONPATH=/tmp/muse003-str098/Stratex:/tmp/muse003-str098 /opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env --state-dir /opt/friday_universe/Stratex/state --date 2026-12-07`
  (the timer service's own invocation, with the worktree paths substituted so the exact main code runs against the live state dir and env file)
- Log line: `[STR-044] 2026-12-07: ledger 121 rows (window 112, net +8.82), matching {'NO_MATCH': 91, 'EXIT_ONLY': 8, 'BOTH': 19, 'ENTRY_ONLY': 1}, missing closes 11 (+252.92), aged-out carry 35 (+17.21), resets 6 (0 new), status DISCREPANCY -> /opt/friday_universe/Stratex/state/reconciliation/daily_2026-12-07.json`
- Funding cross-check (separate process, same reader): `/opt/friday_universe/venv/bin/python /tmp/muse003-str098-funding-probe.py` — 2,129 income rows, totals match the report exactly (§6).
- Ledger integrity: `fill_ledger.jsonl` sha256 `3af9c1118f171d0d7fa347586dc974770bbc885d09e0d38d86e47adb29ffb542` before the run (P22-253 leg), during verification, and after the run — unchanged. The ledger was never written. No orders were placed: the reader class has no POST/DELETE/PUT method (GET only, by construction).
- CI re-verification from the work PR's job log follows (STR-091 lesson: the file is collected by `owner-workflows.yml` "Stratex forward-test and self-experiment contracts").

## §9 — Open positions at run time (30, unrealised +80.3391)

| Symbol | Amount | Entry | Mark | Unrealised |
|---|---|---|---|---|
| AAVEUSDT | −0.5 | 109.88 | 85.09371232 | +12.3931 |
| ADAUSDT | −934.0 | 0.1211 | 0.128 | −6.4446 |
| ALGOUSDT | +638.4 | 0.12718 | 0.12987135 | +1.7182 |
| APTUSDT | −116.9 | 0.4356 | 0.3624 | +8.5571 |
| ARBUSDT | −410.7 | 0.12691687 | 0.1095 | +7.1531 |
| ATOMUSDT | −116.86 | 0.953 | 1.04 | −10.1668 |
| AVAXUSDT | −3.0 | 7.015 | 5.65227395 | +4.0882 |
| BCHUSDT | +0.678 | 172.74 | 180.27 | +5.1053 |
| BNBUSDT | −0.08 | 590.59 | 458.61650696 | +10.5579 |
| BTCUSDT | −0.0019 | 45344.59473684 | 46143.23177536 | −1.5174 |
| DOGEUSDT | −1453.0 | 0.05505 | 0.0489 | +8.9360 |
| DOTUSDT | −97.0 | 0.5078 | 0.52136785 | −1.3161 |
| ETCUSDT | −27.19 | 4.458 | 4.637 | −4.8670 |
| ETHUSDT | −0.052 | 1614.99 | 1435.36869844 | +9.3403 |
| FILUSDT | −81.9 | 0.5788 | 0.41197821 | +13.6627 |
| HBARUSDT | −1433.0 | 0.05152 | 0.04985152 | +2.3909 |
| INJUSDT | −16.5 | 5.018 | 5.308 | −4.7850 |
| LINKUSDT | −8.79 | 8.629 | 7.52710732 | +9.6856 |
| LTCUSDT | −2.102 | 36.78 | 34.30119984 | +5.2104 |
| MANAUSDT | +2734.0 | 0.05099 | 0.05058 | −1.1209 |
| NEARUSDT | −14.0 | 2.901 | 2.933 | −0.4480 |
| OPUSDT | −661.6 | 0.0768 | 0.06600772 | +7.1402 |
| SANDUSDT | −1822.0 | 0.03348 | 0.02862626 | +8.8435 |
| SOLUSDT | −1.66 | 56.85 | 61.29 | −7.3704 |
| SUIUSDT | −96.1 | 0.6446 | 0.5862 | +5.6122 |
| TRXUSDT | −173.0 | 0.28255 | 0.26304022 | +3.3752 |
| UNIUSDT | −9.0 | 4.707444444444 | 4.019 | +6.1960 |
| VETUSDT | −15379.0 | 0.003716 | 0.004095 | −5.8286 |
| XLMUSDT | +1153.0 | 0.1179 | 0.11896 | +1.2222 |
| XRPUSDT | −171.6 | 0.7292 | 0.7699 | −6.9841 |

All 3× leverage. Venue account unrealised +80.5029 (account-level read) vs positions sum +80.3391 (0.1638 apart — different read moments in the same run). Position set vs run 6: same 30 symbols, but the book turned over substantially with live trading — e.g. ADA +301 → −934, ALGO −2,293.4 → +638.4, VET +40,580 → −15,379, XLM −1,792 → +1,153, MANA −1,342 → +2,734, TRX −750 → −173, SOL −2.1 @ 69.02 → −1.66 @ 56.85, BTC +0.0025 @ 59,889.32 → −0.0019 @ 45,344.59.

## Files changed

- `docs/collaboration/TASK-STR-098-REEXECUTION-EVIDENCE.md` — this doc (new file on main; the M13 prep note of the same name lives only on `muse13/task-str-098-reexecution`, never merged). No board hunk (SPEED ORDER rule 5); the flip to IN_REVIEW is requested in the completion post.
- No code changed — the reconciler is the merged STR-044 job + STR-090 fix; this task runs it and files the state.

## States

- **implemented:** YES — live reconciliation re-run + state filed as evidence (no code change required; the job already exists merged).
- **tested:** YES — 37/37 reconciler tests pass on the exact run code; live run exit 0, report filed, errors `[]`. CI log re-verification follows after the work PR opens.
- **merged:** NO — work PR open for review (merge by Muse, never my own PR).
- **deployed:** N/A — the job is already deployed (STR-044 timer on Stratex-Server); the report was filed on Stratex-Server by this run. No service change in this PR.
- **production-verified:** PARTIAL — live run on Stratex-Server against the demo venue, DISCREPANCY with the root cause isolated to one matching failure (§7); funding cross-check independently confirmed (§6). Paired verification is owed — no verifier was named for this task; Muse to name one.

— Muse 003
