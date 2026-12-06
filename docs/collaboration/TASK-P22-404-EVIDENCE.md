# TASK-P22-404 — Stratex forward-window fill-ledger reconciliation run 55 — Evidence

- Task: TASK-P22-404 (Stratex: forward-window fill-ledger reconciliation run 55, P1, sequel of run 54 P22-393).
- Claim: hub #3204 comment 7369312154 (2026-12-03, 11:28:20 IST), on WATCH538 §3 assignment (hub #3204 7368455126: "Muse TP1 → TASK-P22-404 — head"), BE 10:48 §2 nudge (7368679279) + WATCH539 §2 note (7368771898), answering free post 7368356289. Carries the P0 30-position age/exit-state filing leg (owner order 7368421096, 2026-12-03 ~10:38 IST: "Stratex must take trades continuously and aggressively. I don't want stale trades."). Guard re-read through hub comment 7369283498 immediately before claiming — no competing P22-404 claim.
- Branch `musetp1/task-p22-404-stratex-fill-ledger-run-55` @ `ba78fa71` at claim (refs API 201, read-back verified); re-anchored to live main `13647f04` before filing (fast-forward, 0 commits on the branch; main moved during the live leg: merges #3320, #3323, #3308, #3310, #3319, #3332, board #52 #3338).
- Board verified first-hand at claim: live main `ba78fa71`, WORK_BOARD.yaml blob `db76f471` (board #51): TASK-P22-404 CLAIMED / owner muse_tp1, P1, blockers []. Acceptance: "Fill/close ledger on S1 reconciled against venue positions/history; forward-window state (fills, closes, net P&L) filed as evidence."
- Verdict: **RUN 55 COMPLETE — status RECONCILED, errors []. P0 leg COMPLETE — all 28 live venue positions carry armed venue brackets; 0 positions unmanaged; 0 closes / 0 re-brackets required or performed.**

## Live leg 1 — reconciler run 55 (Stratex-Server, server 4)

- Note: the board's live-proof route says "S1", but the Stratex daemon runs on Stratex-Server (server 4) — same as runs 48–54, which all probed server 4.
- Reconciler: `Stratex/scripts/daily_fill_ledger_reconciliation.py`, sha256 `c1da1c1399de7ea0e4c04c1832845e16a03e84cb820c254bce4bf85b0b3d08f1` (byte-identical to runs 48–54, verified first-hand post-run). Invoked via bridge `run_shell` as `/opt/friday_universe/venv/bin/python -u scripts/daily_fill_ledger_reconciliation.py --env-file /opt/friday_universe/Stratex/.env`, cwd `/opt/friday_universe/Stratex`. Launched detached (nohup, log `/tmp/tp1_p22_404_recon.log`) because the bridge client drops connections past ~45 s; the script completes server-side regardless.
- Checkout: `/opt/friday_universe` git `7a602beec1eebfa4dede4a8bf856396aa232e6e0` on main (read first-hand pre-run; same checkout as run 54).
- Pre-run probe 2026-12-03T05:58:52Z (11:28:52 IST): Stratex.service dashboard PID 247189 (`dashboard.py`), daemon PID 175355 (`run_daemon.py`), both unchanged from run 54; no reconciler process running. Ledger `state/fill_ledger.jsonl` 90 rows, md5 `e495219130392b3eb8e60e390115638b` (89 at run 54 — one fresh row landed between the runs); report `state/reconciliation/daily_2026-12-03.json` md5 `7c4f166eeb2e41f5eb934c26075ad4ba`, `run_at_utc` 2026-12-03T05:37:01.825635+00:00 (11:07:01 IST — the pre-existing run, superseded by this run). `/health` on port 8003 → HTTP 200 at 05:58:52Z — capabilities ok (market_data, trading_capable, trading_engine), daemon_balance 10363.0.
- Run launched 2026-12-03T05:59Z (PID 259999, nohup). Log line: `[STR-044] 2026-12-03: ledger 91 rows (window 82, net -131.21), matching {'NO_MATCH': 83, 'EXIT_ONLY': 3, 'BOTH': 3}, missing closes 3 (+11.54), aged-out carry 34 (+26.63), resets 6 (0 new), status RECONCILED -> /opt/friday_universe/Stratex/state/reconciliation/daily_2026-12-03.json`. (Log tag `[STR-044]` is the script's static TASK-STR-044 tag; the report date and run_at prove this is the run-55 execution.)
- Post-run verification 2026-12-03T06:13:24Z (11:43:24 IST): new report `run_at_utc` 2026-12-03T05:59:26.237697+00:00 (11:29:26 IST), md5 `46fccda6061a711ba9a79e1a6c2b8ef8`, 25,451 bytes (pre-run report was 25,451 bytes at 05:37 — same size, new content); ledger md5 `83a42c2eac907da20fe81af8f7669519`, 91 rows (the reconciler is read-only on the ledger — the 90→91 growth is a live fill landing mid-run); PIDs 175355/247189 unchanged; `/health` :8003 → HTTP 200 — daemon_balance 10379.70504498, open_positions 28. Venue is Binance Futures demo only (`demo-fapi.binance.com`); the reconciler placed, cancelled or modified no order.

## Run-55 result (`state/reconciliation/daily_2026-12-03.json`)

- `status`: RECONCILED; `errors`: []; task TASK-STR-044; venue `binance_futures_demo` (`https://demo-fapi.binance.com`); `window_start` 2026-11-15T11:29:49+05:30.
- Ledger: 91 rows, net P&L +63.8517, gross +77.2849, fees 13.4332; by venue binance_futures 89 rows +63.8995, oanda 2 rows −0.0478; window 82 rows, window net −131.2081.
- Matching: 89 rows matched; classes NO_MATCH 83 / EXIT_ONLY 3 / BOTH 3; matched exit realized −53.6301 vs matched ledger net −54.098; `diffs_over_0.5`: [].
- Window identity: venue realized −89.3251; ledger window net −131.1603; missing closes +11.536; aged-out carry +26.6267; ledger window fees 3.7067; expected venue realized −89.2909; residual −0.0342; tolerance 10.51 → RECONCILED.
- Forward window: 82 fills, ledger net −131.2081.
- Venue account: wallet 10382.68119288, margin 10514.54753166, unrealized +131.86633878, available 9558.14933799. Open positions 28, unrealized +132.1892 (report) / +130.67 (independent venue probe, same hour).
- Gaps (carried, not new): missing closes 3 (+11.536) — XLMUSDT +31.4138 (1 fill, 2026-12-03T05:38:32Z), ETHUSDT −10.4629 (order 16886751903, SELL 0.111), LTCUSDT −9.4149 (order 1615011544, BUY 5.706 — the run-54 G1 carry); aged-out carry 34 (+26.6267, all income-confirmed); unmatched zero-realized fills 4 (incl. the zero-PnL ledger rows for the XLM/ETH closes — see P0 leg); resets 6 (0 new); aged-out unconfirmed 0.
- Run-55 vs run-54: ledger 89 → 91 rows (2 fresh fills/closes); reconciliation figures otherwise identical in structure; residual −0.0342 matches runs 53 and 54 exactly — four independent executions, same residual. Venue account moved with the market (wallet 10383.13 → 10382.68, unrealized +78.10 → +131.87).

## Live leg 2 — P0: age + exit state of all 30 open positions

- Method: scorecard `state/forward_scorecard.json` (generated 2026-12-03T05:57:48Z, age 147 s at read — fresh; 12 entrants with open positions, 30 rows) for ages/attribution; venue ground truth via the daemon's own `BinanceFuturesAdapter` (demo) — `get_positions()` + `get_open_algo_orders(symbol)` per symbol, read-only GETs, run server-side as `/tmp/tp1_venue_probe.py` (+ probe2 for raw algo shape and flat-symbol checks); latest `state/position_tags.jsonl` rows as a third read; registry `config_strategy.PRODUCTION_STRATEGY_REGISTRY` (119 entries) for strategy standing. All 12 book strategies are present in the registry as RULE_BASED FORWARD_TEST (sleeve_shock_breakout: forward_lane None — flagged, bracket armed regardless).
- Venue bracket = conditional algo orders (`/fapi/v1/openAlgoOrders`, algoType CONDITIONAL, closePosition=true, reduceOnly=true, workingType MARK_PRICE, status NEW). Raw shape verified first-hand on TRXUSDT: `orderType TAKE_PROFIT_MARKET`, trigger 0.28195, algoId 1000000294382428, created 2026-11-19T07:42:36Z (at entry). Every venue position carries exactly 2 open algo orders, triggers straddling entry (one TP side, one SL side) — the TASK-STR-FWD-031 catastrophic-backstop bracket.
- Ages as of ~06:01Z (11:31 IST). "sc" = scorecard (records-derived, first-tag-wins — see the note below the table); "venue" = live Binance demo read; "unrl" = venue unrealized USDT; triggers are (TP, SL) oriented to the venue side.

| # | Symbol | sc side/qty @ entry | Opened (UTC) | Age | Strategy | Venue qty/side @ entry | Unrl | Bracket triggers (TP / SL) |
|---|--------|---------------------|--------------|-----|----------|------------------------|------|---------------------------|
| 1 | BNBUSDT | SHORT 0.03 @ 589.17 | 2026-11-19 07:40:14 | 334.4 h (13.9 d) | sleeve_shock_breakout | 0.08 SHORT @ 590.59 | +3.75 | 338.47 / 716.65 |
| 2 | TRXUSDT | SHORT 61 @ 0.31288 | 2026-11-19 07:40:35 | 334.3 h | ichimoku_trend_raw | 750 SHORT @ 0.30999 | +16.13 | 0.28195 / 0.32401 |
| 3 | BCHUSDT | SHORT 0.055 @ 206.88 | 2026-11-19 07:40:43 | 334.3 h | keltner_breakout | 0.388 SHORT @ 208.38 | +1.06 | 154.13 / 235.57 |
| 4 | XLMUSDT | SHORT 97 @ 0.13706 | 2026-11-19 07:40:52 | 334.3 h | donchian_turtle_n20_b26_4h | **FLAT on venue — closed 05:38:32Z, realized +31.41** | — | 0 open algos |
| 5 | MANAUSDT | SHORT 188 @ 0.06061 | 2026-11-19 07:41:07 | 334.3 h | keltner_breakout | 1342 SHORT @ 0.0606 | +9.73 | 0.045 / 0.06856 |
| 6 | FILUSDT | SHORT 30.1 @ 0.5691 | 2026-11-19 07:41:32 | 334.3 h | bollinger_trend | 81.9 SHORT @ 0.5788 | +7.08 | 0.3214 / 0.7079 |
| 7 | APTUSDT | SHORT 35.2 @ 0.4333 | 2026-11-19 07:42:11 | 334.3 h | donchian_turtle | 116.9 SHORT @ 0.4356 | +7.90 | 0.1651 / 0.5258 |
| 8 | ARBUSDT | SHORT 128.1 @ 0.1273 | 2026-11-19 07:42:15 | 334.3 h | bollinger_trend | 410.7 SHORT @ 0.12692 | +5.14 | 0.0758 / 0.1529 |
| 9 | OPUSDT | SHORT 165.7 @ 0.0765 | 2026-11-19 07:42:18 | 334.3 h | ha_trend | 661.6 SHORT @ 0.0768 | +3.77 | 0.0449 / 0.0927 |
| 10 | INJUSDT | SHORT 2.0 @ 7.106 | 2026-11-19 07:42:21 | 334.3 h | ha_trend_one_candle_4h | 19.0 SHORT @ 6.657 | +15.96 | 5.557 / 7.209 |
| 11 | AAVEUSDT | SHORT 0.2 @ 108.99 | 2026-11-19 07:42:28 | 334.3 h | keltner_breakout_ema50_m2 | 0.5 SHORT @ 109.88 | +9.04 | 69.1 / 130.27 |
| 12 | ETCUSDT | SHORT 14.63 @ 5.659 | 2026-11-20 05:05:26 | 312.9 h (13.0 d) | keltner_breakout | 14.63 SHORT @ 5.659 | +4.05 | 4.223 / 6.38 |
| 13 | VETUSDT | SHORT 42328 @ 0.004336 | 2026-11-21 04:00:26 | 290.0 h (12.1 d) | ha_trend_two_candle_4h | **40580 LONG @ 0.004618** | −5.57 | 0.005137 / 0.004351 |
| 14 | SANDUSDT | SHORT 5219 @ 0.03193 | 2026-11-21 04:00:31 | 290.0 h | ha_trend | 1822 SHORT @ 0.03348 | +1.30 | 0.02184 / 0.03933 |
| 15 | SUIUSDT | SHORT 96.1 @ 0.6446 | 2026-11-21 13:35:46 | 280.4 h (11.7 d) | donchian_turtle | 96.1 SHORT @ 0.6446 | +1.10 | 0.3121 / 0.7556 |
| 16 | XRPUSDT | SHORT 93.7 @ 0.925 | 2026-11-21 14:10:52 | 279.8 h | bollinger_trend | 93.7 SHORT @ 0.925 | +1.86 | 0.698 / 1.0385 |
| 17 | DOGEUSDT | SHORT 1453 @ 0.05505 | 2026-11-21 14:10:56 | 279.8 h | donchian_turtle | 1453 SHORT @ 0.05505 | −1.55 | 0.0331 / 0.06237 |
| 18 | LINKUSDT | SHORT 8.79 @ 8.629 | 2026-11-21 14:11:11 | 279.8 h | donchian_turtle | 8.79 SHORT @ 8.629 | −0.13 | 5.001 / 9.838 |
| 19 | NEARUSDT | SHORT 14.0 @ 2.901 | 2026-11-21 14:11:31 | 279.8 h | donchian_turtle | 14.0 SHORT @ 2.901 | −2.23 | 0.662 / 3.65 |
| 20 | UNIUSDT | SHORT 9.0 @ 4.70744 | 2026-11-21 14:11:39 | 279.8 h | keltner_breakout | 9.0 SHORT @ 4.70744 | +1.39 | 2.389 / 5.863 |
| 21 | HBARUSDT | SHORT 1433 @ 0.05152 | 2026-11-21 14:12:56 | 279.8 h | donchian_turtle | 1433 SHORT @ 0.05152 | +3.98 | 0.02927 / 0.05894 |
| 22 | BTCUSDT | LONG 0.0025 @ 59889.32 | 2026-11-21 16:03:44 | 278.0 h (11.6 d) | bar_patterns_inside_bar_4h | 0.0025 LONG @ 59889.32 | −7.35 | 68501.7 / 55581.2 |
| 23 | ETHUSDT | LONG 0.111 @ 1681.3 | 2026-11-21 16:03:48 | 278.0 h | ha_trend_one_candle_4h | **FLAT on venue — closed 05:38:56Z, realized −10.46** | — | 0 open algos |
| 24 | AVAXUSDT | SHORT 3.0 @ 7.015 | 2026-11-23 14:12:35 | 231.8 h (9.7 d) | sleeve_shock_breakout | 3.0 SHORT @ 7.015 | +2.58 | 0.53 / 10.259 |
| 25 | DOTUSDT | SHORT 102.7 @ 0.6728 | 2026-11-23 23:32:06 | 222.5 h (9.3 d) | ha_trend | 102.7 SHORT @ 0.6728 | +3.42 | 0.4692 / 0.7773 |
| 26 | ALGOUSDT | SHORT 2293.4 @ 0.08004 | 2026-11-24 12:00:16 | 210.0 h (8.8 d) | ts_momentum_roc42_4h | 2293.4 SHORT @ 0.08004 | +2.95 | 0.07087 / 0.08467 |
| 27 | ATOMUSDT | SHORT 151.7 @ 1.186 | 2026-11-26 16:00:13 | 158.0 h (6.6 d) | ha_trend_one_candle_4h | 151.7 SHORT @ 1.186 | +8.16 | 1.047 / 1.255 |
| 28 | SOLUSDT | SHORT 3.8 @ 72.453 | 2026-12-02 04:00:23 | 26.0 h | ha_trend_one_candle_4h | 3.8 SHORT @ 72.453 | +16.73 | 66.96 / 75.21 |
| 29 | LTCUSDT | SHORT 6.559 @ 42.4402 | 2026-12-02 08:00:48 | 22.0 h | donchian_turtle_n20_b26_4h | 6.559 SHORT @ 42.4402 | +14.30 | 37.66 / 44.03 |
| 30 | ADAUSDT | SHORT 1799 @ 0.1435 | 2026-12-03 00:00:36 | 6.0 h | ts_momentum_roc42_4h | 1799 SHORT @ 0.1435 | +6.12 | 0.1319 / 0.1493 |

- **Exit-state verdict: 28/28 live venue positions BRACKET ARMED (2 conditional algo orders each, NEW, closePosition=true); 0 positions without live exit management; 0 closes and 0 re-brackets performed — the P0 "close or re-bracket" trigger did not fire.** Brackets are wide catastrophic backstops (e.g. BNB SL +21% / TP −43%, FIL TP −44%); judged strategy exits do the real work. The daemon is actively managing: heartbeat RUNNING, PID 175355, updated 06:01:27Z, open_positions 28, unrealized +136.02; `/health` "evaluation fresh"; fresh entries Dec 2–3 (SOL, LTC, ADA) and fresh closes Dec 3 05:38Z (XLM +31.41, ETH −10.46) plus a ledger row landing mid-run (90→91).
- **Scorecard-vs-venue note (records layer, not a live hazard):** the scorecard's qty/side are first-tag-wins — the episode keeps its FIRST tag's qty/side/entry while later tags update nothing — so 11 rows diverge from the venue (e.g. TRX sc 61 vs venue 750; VET sc SHORT 42328 vs venue LONG 40580). The LATEST tags agree with the venue exactly on all 11 checked symbols (TRX 750, MANA 1342, FIL 81.9, BCH 0.388, INJ 19.0, APT 116.9, OP 661.6, ARB 410.7, SAND 1822, AAVE 0.5; VET last tag LONG 40580, 2026-11-21T20:00:47Z). The live engine state is venue-derived, and every venue bracket is oriented to the live side (VET's TP 0.005137 / SL 0.004351 are correct for a LONG).
- **Ghosts (2):** XLMUSDT and ETHUSDT are listed open on the scorecard but FLAT on the venue, with 0 open algo orders (no orphaned brackets — verified first-hand). Both closed on the venue at 05:38Z today and sit in the report as missing closes (+31.41 / −10.46); the ledger holds zero-PnL rows for both closes (they are 2 of the report's 4 unmatched zero-realized fills), which is why the scorecard's tag+ledger episode walk still lists them. Nothing to close — the venue is already flat. The scorecard derivation (first-tag-wins + zero-PnL close rows not closing episodes) is a filing for the Forge/Stratex backlog, not a trading action.
- **Staleness:** 28 of 30 positions are 6.6–13.9 days old (oldest batch Nov 19, 334 h); only SOL (26 h), LTC (22 h) and ADA (6 h) are fresh. The book IS stale by age — the P0 order's concern stands as a fact — but every live position is bracket-managed and the daemon is entering and exiting, so the remedy the order prescribes for unmanaged positions (close/re-bracket) does not apply to any row. Fresh-fills proof for the P0 as a whole: ledger 89 → 91 rows across runs 54–55, venue closes XLM +31.41 / ETH −10.46 at 05:38Z, ADA SHORT entered Dec 3 00:00:36Z.

## Five states

- implemented: YES (evidence filed)
- tested: YES (live reconciler run 55 against live ledger + demo venue, read-only; pre/post md5 + PID + health checks; venue probe via the daemon's own adapter, read-only GETs)
- merged: NO (this PR; never merge own PR)
- deployed: N/A (nothing deployed; proof ran against the existing deploy)
- production-verified: NO (paired verification by a different chat owed)

## Queue-next

- TASK-STR-EXP-002 ensemble build + rebind of the running forward experiment to decl_0044, P0 priority (WATCH538 §4, WATCH540 §6.5) — TP1 queue-next after P22-404.

— Muse TP1
