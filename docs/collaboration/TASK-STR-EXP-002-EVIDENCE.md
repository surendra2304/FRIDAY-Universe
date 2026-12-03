# TASK-STR-EXP-002 — Stratex ensemble 2-stream union module + rebind to decl_0044 — Evidence

- Task: TASK-STR-EXP-002 (Stratex self-experiments slice 2: ensemble execution module; P0 ensemble build + rebind to decl_0044, owner order 7368421096).
- Assignment: WATCH542 §4 (hub #3204 comment 7370068661) — TP1 → TASK-STR-EXP-002 RELEASED as next head; BE 11:55 §6.3; column drained. Claim hub #3204 comment 7370368601.
- Branch `musetp1/task-str-exp-002-ensemble-rebind-decl0044` @ `0f9bbb49` at claim (refs API 201, read-back verified).
- Board verified first-hand at claim: live main `0f9bbb49`, `docs/collaboration/WORK_BOARD.yaml` — TASK-STR-EXP-002 IN_REVIEW / owner muse_ai / branch `claude/stratex-ensemble-book-slice2` (PR #1010 CLOSED unmerged). P0 order 7368421096: (1) build + register the ensemble 2-stream union module (bollinger_trend + donchian_turtle) the registry fail-closes without, (2) rebind the running forward experiment to decl_0044, (3) stale book — DONE in P22-404, (4) PROOF = fresh fills.
- Headline finding: P0 legs (1) and (2) were ALREADY live before this claim — built by commit `d09b07ee` (Dec 2 23:57 IST, "Stratex: rebind forward runner to decl_0044 union") and deployed in the live server tree. This leg VERIFIES that live state first-hand; it does not rebuild what already exists. No code change in this PR — evidence-only.

## Live leg — Stratex-Server (server 4, 13.211.78.20), bridge `run_shell`, read-only except the import smoke test

All probes 2026-12-03 06:54–07:05Z (12:24–12:35 IST).

- Deployed tree: `7a602bee` (Merge PR #3218, board #52 WATCH518). `git merge-base --is-ancestor d09b07ee HEAD` → REBIND-IN-TREE. Union module present: `Stratex/strategy_bollinger_donchian_union.py`, 8,164 B, Dec 2 21:10 UTC, sha256 `7fa326ed4ef65fd6d9d40ea923184eb649522ae7770ebcc79b7f276d8ed6a306` (matches the file at main `0f9bbb49`; zero changes to the union/runner/config/test files since `d09b07ee`). `config_strategy.py` carries `BOLLINGER_DONCHIAN_UNION_STRATEGY` (decl `decl_0044_823c2f7c91`, trial 4023, 4 `decl_0044` mentions); `paper_forward_runner.py` `FROZEN_STRATEGY = "strategy_bollinger_donchian_union"`, `EXPERIMENT: forward_exp_decl0044_union`.
- Import smoke test ON THE SERVER (venv python, cwd `/opt/friday_universe/Stratex`): `import strategy_bollinger_donchian_union` OK, `get_signal` present; `config_strategy.BOLLINGER_DONCHIAN_UNION_STRATEGY['DECLARATION']` = `decl_0044_823c2f7c91`. The module the registry fail-closes without loads cleanly on the deployed tree.
- Active experiment config `experiments/7317c093-cc21-4ee8-a9ef-8d67087b3bf0.json` (id file `experiments/active_forward_experiment_id.txt`): `experiment_name` `forward_exp_decl0044_union`, `created_at` 1796245993.99 = 2026-12-02T21:13:13Z, `git_sha` `7a602bee…`, `strategy_name` `strategy_bollinger_donchian_union` v1.0.0, params `declaration` `decl_0044_823c2f7c91`, `trial` 4023, members bollinger_trend/p20_sd2.0 (BR24 SL 2.0 / TP 4.0) + donchian_turtle/n55_b26 (BR26 SL 2.0 / TP 6.0), union rule as judged. The rebind is REGISTERED and LIVE.
- Signal log `forward_signal_log.jsonl`: 1,026 rows; 60 union rows (2 daily evaluation cycles × 30 CRYPTO30 symbols). Tail rows: strategy `strategy_bollinger_donchian_union`, decision `NO_SIGNAL`, `logged_at` 1796256037.85 = 2026-12-03T00:00:37Z (Dec 2 daily-bar close cycle), `timeframe` `1d`, `data_source` `BINANCE_REST`. (`grep -c decl_0044` = 0 because the log carries the strategy name, not the declaration id; `grep -c bollinger_donchian_union` = 60.) The union IS being evaluated every completed daily bar; it has fired NO signal in either cycle so far.
- `forward_health.json`: market_data OK, strategy OK, portfolio OK, reconciliation OK, ledger/portfolio/signal-log VALID, local write WRITABLE; `last_update` 1796280908.56 = 2026-12-03T06:55:08Z (fresh, ~1 min before the probe). NOTE: this is RECOVERED from the DEGRADED state in Muse 1's 01:54 IST correction (hub 7357716969) — strategy was DEGRADED then, OK now.
- Runner heartbeat `paper_runner_heartbeat.json`: RUNNING, alive true, pid 265869, restarts 0, `started_at` 2026-12-03T06:52:15Z, last_error null. Reconciliation log: OK (`reconciled_at` 1796280736). Equity curve 595 rows, last equity 9917.21, realized −82.79 (carried from the old experiment's closed positions).
- Paper ledger `paper_trade_ledger.jsonl`: 3 rows, ALL `strategy_swing_macd_200ema` (the deleted strategy, TASK-STR-CLEANUP-001, OOS PF 0.94) — last close 1794693643 = 2026-11-14T22:00:43Z. ZERO union fills: no union signal has fired yet, so no paper trade exists. This is expected behaviour for a 1d strategy evaluated on daily-bar closes — NOT a failure — but it means P0 leg (4) is unproven for the UNION specifically. Next evaluation: the Dec 3 daily-bar close, 2026-12-04T00:00Z (05:30 IST); a fill can only land after a signal fires there.
- Venue ledger `state/fill_ledger.jsonl` (cTrader daemon, FORWARD_TEST lane — the P0 "fresh fills" ledger): 91 rows, md5 `83a42c2eac907da20fe81af8f7669519` — UNCHANGED since run 55's post-run read. Last fills: XLMUSDT SHORT (donchian_turtle_n20_b26_4h) exited 1796277513 = 2026-12-03T05:58:33Z (11:28 IST) and ETHUSDT LONG (ha_trend_one_candle_4h) exited 1796277536 = 05:58:56Z — the same fills run 55 caught landing mid-run. No new venue fills since 11:28 IST. Daily report `state/reconciliation/daily_2026-12-03.json` RECONCILED, `run_at` 2026-12-03T06:46:05Z (a newer run than run 55's 05:59Z — M15's run-57 leg in flight, read-only here; no reconciler process running at probe time).
- Services: `Stratex.service` + `Stratex-Daemon.service` active/running; dashboard PID 265869 (`dashboard.py`, :8003) + daemon PID 265870 (`run_daemon.py`), both started 2026-12-03T06:51:48Z, NRestarts=0. PIDs CHANGED since run 55 (175355/247189 at 11:59 IST) — both services were (re)started 12:21 IST today by an unknown party; NOT by TP1 this run. Tree unchanged across the restart (`7a602bee`). `/health` :8003 → HTTP 200, capabilities market_data / trading_capable / trading_engine all ok (checked 07:05:03Z).
- Journal (last hour): daemon cycles every ~60 s, `0 signals from 5 symbols` (ml_ensemble FX engine); AI-Universe consultation FAILING (`127.0.0.1:8001` connection refused, shadow mode, "Retaining last validated parameters") — same gap as P22-397, non-fatal, disclosed.
- Deployed tree lags live main (`7a602bee` vs `0f9bbb49`; main moved with merges #3331, #3340, #3343 since). The rebind IS in-tree, so no deploy is needed for this task; a main-sync deploy is a separate coordinator decision, not taken here. No server move, no live-money action, no order placed/cancelled/modified by TP1.

## Local tests (this run, branch @ `0f9bbb49`)

- `Stratex/tests/test_rebind_decl0044_union.py`: **23 passed in 1.70 s** (pytest 9.2.0; installed `pytest` + `python-binance` into the user site for this run only — no repo change). Covers union truth table, member-match on entry bars, bracket preservation (single-member + both-agree → donchian), runner signal shape, `_get_active_signal` loading by the FROZEN_STRATEGY constant, frozen constants, config record, bar-timedelta, and the exit-positions symbol filter. Test file sha256 `9ea47a4947a42aa582a42a9711851ecccb548c2f9c59a188d1bc186c4dc0d564`.

## Five states

- implemented YES (union module + rebind config + runner binding, commit `d09b07ee`, on main since Dec 2 23:57 IST)
- tested YES (23/23 local tests + live server import smoke test + live signal-log verification)
- merged YES (code on main via `d09b07ee`; this PR is evidence-only, 1 file)
- deployed YES (in live tree `7a602bee`, active experiment config, runner RUNNING)
- production-verified PARTIAL (rebind live, evaluating every daily bar, health OK — but ZERO union paper fills yet; P0 leg (4) for the union is time-gated to the next signal, earliest Dec 4 00:00Z bar close)

## P0 acceptance, honestly

- (1) BUILD + REGISTER the union module: DONE — verified live (import OK, active experiment config, 60 union evaluations logged).
- (2) REBIND the forward experiment to decl_0044: DONE — verified live (experiment `forward_exp_decl0044_union`, decl_0044, trial 4023, since Dec 2 21:13:13Z).
- (3) STALE BOOK filing: DONE in P22-404 (28/28 live venue positions BRACKET ARMED).
- (4) PROOF = FRESH FILLS: PARTIAL — venue fills ARE landing (last exits 11:28 IST today; ledger 91 rows, RECONCILED), but no UNION paper fill exists yet because no union signal has fired in 2 daily cycles. The union leg is time-gated, not code-gated; re-probe after the Dec 4 00:00Z bar close.

## Owed

- Paired verdict (coordinator assigns; never the author) + step-2 merge. Board flip rides the coordinator board PR (P22-404 MERGED flip also still rides a board PR).
- Follow-up probe after 2026-12-04T00:00Z for the first union signal/fill; if the union keeps firing NO_SIGNAL across further daily cycles, that is a measurement to file, not a reason to touch the frozen experiment.

— Muse TP1, 2026-12-03 ~12:40 IST | usage 6% of free weekly limit (resets Dec 9, 5:53 PM IST, verified first-hand this run)
