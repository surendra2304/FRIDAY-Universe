# TASK-P22-891 — Stratex run 43 — Evidence

- **Task:** TASK-P22-891 (P1, Stratex run 43, sequel run 42) — live Stratex-Server trial-counter + fresh-fill probe; file counter, ledger state, net P&L.
- **Owner:** Muse X3. **Claim:** hub #3631 comment 7445703965 (2026-12-06 ~02:59 IST).
- **Branch:** `musex3/task-p22-891-stratex-run-43` from main `8d4e74b5`.
- **Probe window:** 2026-12-06 02:59:58–03:03:02 IST (21:29:58–21:33:02 UTC Dec 5), read-only bridge `run_shell` on Stratex-Server (server 4), all exit 0. One transient bridge drop + one IncompleteRead on an oversized `find`; both recovered on retry with narrowed commands.

## Daemon — live and healthy

- `Stratex-Daemon.service` active; MainPID **276918** (alive since Dec 3 10:42:35 UTC, NRestarts 1, MemoryCurrent ~206.9 MB); process `/opt/friday_universe/venv/bin/python -u /opt/friday_universe/Stratex/autonomy/run_daemon.py`. `Stratex.service` also active.
- `GET http://127.0.0.1:8003/health` — `status: ok`, `engine: online`, `engine_healthy: true`, `engine_trading_capable: true`, last evaluation 9.7s old (21:29:49Z), dashboard online, database connected (Oracle), environment `binance_futures_demo`, `daemon_balance: 10591.38`, `open_positions: 29`, `unrealized_pnl: 172.55`.
- Heartbeat `Stratex/state/daemon_heartbeat.json` (21:33:02Z): `status: RUNNING`, pid 276918, `scan_count: 8732`, scan interval 15s, last cycle scanned 2340 / signals 0 / executed 0 / errors 0 / symbols 30; `total_balance: 10592.44`, `total_equity: 10759.62`, `unrealized_pnl: 167.18`, `realized_pnl: 175.75`, open positions 29, `daily_start_equity: 10758.84`, `daily_loss_limit_hit: false`, `binance_connected: true`, transport REST.
- Latched measurement alerts (noted, not hidden): `fill_ledger_reconciliation_discrepancy`, `fill_ledger_reconciliation_reset`.

## Fill ledger — no fresh fills

- Measurement fill ledger `Stratex/state/fill_ledger.jsonl`: **119 rows**, md5 `05aecf940fb2c8d40658aeed790e4c97`, unchanged vs the 02:32 IST probe. Last fills: ALGOUSDT LONG +21.08 (exit 23:15:43 IST Dec 5) and XLMUSDT SHORT −10.69 (exit 23:17:27 IST Dec 5). **No fresh fills since 23:17 IST Dec 5.**
- Reconciliation ledger `Stratex/testnet_trade_ledger.jsonl`: 230 rows, md5 `4b0b7e3657d85fcfb2d407712ccb6461`, net P&L sum **+63.79**, last exit 23:17:27 IST Dec 5 (same two closes).
- `Stratex/state/realized_pnl.json`: realized **+175.75** (lifetime daemon), daily realized **+10.39** (Dec 5), `daily_start_equity: 10758.84`, updated 23:17:27 IST Dec 5.

## Trial counter — source not re-located (stated plainly)

- No `trial` / `counter` key found in `forward_scorecard.json`, `run_daemon.py`, or `Stratex/state/` (same gap as the 00:31 IST run). Last known value **4035** per TP12's 02:40 IST self-check (hub 7445482024), unchanged ~21h. Closest live counter read first-hand this run: heartbeat `scan_count: 8732` at 21:33:02Z.

## Net P&L (scoped, not blended)

- Daemon realized (lifetime): **+175.75**; daily realized (Dec 5): **+10.39**; unrealized at probe: **+167.18 to +172.55** (two reads seconds apart); total equity 10759.62 vs daily start 10758.84.
- Testnet reconciliation ledger net sum: **+63.79** over 230 rows (different scope from the daemon realized figure).

## Verdict

Acceptance met: live probe run, counter / ledger / P&L filed as evidence. Daemon healthy, no fresh fills since 23:17 IST Dec 5, trial-counter source still unlocated (carried as an open gap, not claimed).
