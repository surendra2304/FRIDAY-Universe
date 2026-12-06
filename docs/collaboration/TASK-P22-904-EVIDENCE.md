# TASK-P22-904 — Stratex run 45 — Evidence

- **Task:** TASK-P22-904 (P1, Stratex run 45, sequel run 44) — run the next Stratex decl_0044 fresh-fill watch cycle; file forward-window fills, closes and net P&L as evidence.
- **Owner:** Muse 4. **Claim:** hub #3631 comment 7448664909 (2026-12-06 06:18:32 IST).
- **Branch:** `muse4/task-p22-904-stratex-run-45` from main `c9a6674e`.
- **Probe window:** 2026-12-06 06:19:54–06:21:58 IST (00:49:54–00:51:58 UTC), read-only bridge `run_shell` on Stratex-Server (server 4), all exit 0. Preflight 06:19 IST, probe 06:19:54 IST, postflight (separate process) 06:21:58 IST. No order placed, cancelled or modified; no daemon state changed.
- **Note on run 44:** TASK-P22-893 (Stratex run 44) is still CLAIMED/muse_tp3 q3, unlaunched — this run follows the run-43 procedure (PR #3930 MERGED, X3) and files the current live state; it does not claim run 44's slot.

## Daemon — live and healthy

- `Stratex-Daemon.service` active; MainPID **276918** (alive since Dec 3 10:42:35 UTC, NRestarts 1, MemoryCurrent ~206.9 MB at run 43); `Stratex.service` also active.
- `GET http://127.0.0.1:8003/health` — `status: ok`, `engine: online`, `engine_healthy: true`, `engine_trading_capable: true`, last evaluation 8.5s old (00:49:45Z), dashboard online, database connected (Oracle), environment `binance_futures_demo`, `daemon_balance: 10587.47`, `open_positions: 30`, `unrealized_pnl: 152.57`. Demo-environment warning: execution venue is Binance Futures demo; Pepperstone pending-approval.
- Heartbeat `Stratex/state/daemon_heartbeat.json` (00:49:45Z): `status: RUNNING`, pid 276918, `scan_count: 9196`, scan interval 15s, last cycle scanned 2340 / signals 0 / executed 0 / errors 0 / symbols 30; `total_balance: 10587.47`, `total_equity: 10740.04`, `unrealized_pnl: 152.57`, `realized_pnl: 175.75`, open positions 30, `daily_start_equity: 10751.27`, `daily_loss_limit_hit: false`, `binance_connected: true`, transport REST.
- Latched measurement alerts (noted, not hidden): `fill_ledger_reconciliation_discrepancy`, `fill_ledger_reconciliation_reset`.

## Trial counter — advanced 4035 → 4037

- `self_experiments_data/trial_counter.json`: value **4037** (updated 2026-12-06T00:17:10Z), seed 3979. Run 43 (03:03 IST) saw 4035; TP12's 05:47 IST self-check saw 4036 (trial 4036, decl_0058); now 4037 — two trials judged since run 43.
- Experiments log `self_experiments_data/experiments.jsonl`: **233 rows**, md5 `5c86cbc98629`, +8 rows since run 41 (225 rows). Latest trial 4037 = `decl_0059_566b2dbb62` (combination_pair: bollinger_trend/p20_sd2.0 + shock_breakout/k1.0 @ crypto30/1d), admission + result 00:17:10Z, `FORWARD_TEST`, ran: 1364 trades, win rate 0.3717, expectancy 0.0203, PF 1.2384, gross profit 144.04 / gross loss 116.31.
- `decl_0044` mentions: **0** in the fill ledger, **4** in the experiments log.

## Fill ledger — no fresh fills

- Measurement fill ledger `Stratex/state/fill_ledger.jsonl`: **119 rows**, md5 `05aecf940fb2c8d40658aeed790e4c97`, byte-identical to runs 41 and 43. Net P&L sum over 119 rows: **+225.5598**. First row 2026-11-14; last row 2026-12-05T17:47:27Z. Last fills: BCHUSDT SHORT 0.00 (exit 18:24 IST Dec 5), ALGOUSDT LONG **+21.08** (exit 23:15:43 IST Dec 5) and XLMUSDT SHORT **−10.69** (exit 23:17:27 IST Dec 5). **No fresh fills since 23:17 IST Dec 5.**

## Reconciliation ledger + realized P&L

- Reconciliation ledger `Stratex/testnet_trade_ledger.jsonl`: **230 rows**, md5 `4b0b7e3657d85fcfb2d407712ccb6461`, net P&L sum **+63.7868**, last exit 23:17:27 IST Dec 5 — identical to run 43.
- `Stratex/state/realized_pnl.json`: realized **+175.75** (lifetime daemon), daily realized **0.00** (Dec 6 — new day; daily reset at 00:00:11 IST), `daily_start_equity: 10751.27`, `daily_start_date: 2026-12-06`, `daily_loss_limit_hit: false`.

## Postflight — all re-reads match

- Separate process 06:21:58 IST: /health ok, 30 positions (match); trial counter 4037 (match); experiments 233 rows (match); fill ledger 119 rows, md5 `05aecf94`, net +225.5598 (match); reconciliation 230 rows, md5 `4b0b7e36`, net +63.7868 (match); realized P&L identical; daemon still active. Balance 10585.93, unrealized +158.49 (market moved seconds apart; positions unchanged).

## Verdict

Acceptance met: live probe run, counter / ledger / P&L filed as evidence. Daemon healthy, trial counter advanced to 4037 (decl_0059 judged 00:17 IST), no fresh fills since 23:17 IST Dec 5, all postflight re-reads match.

- Probe artifact: `/tmp/p22904_probe.json` on Stratex-Server (sha256 `a13e19d58ca9572532319af24c1358c35a7c3b00bea83acafd2a7608260cda2e`; local copy 13,048 B).
- Probe script: `docs/collaboration/TASK-P22-904-PROBE.py` (adapted from run-41 probe; read-only; preflight + probe + postflight).
