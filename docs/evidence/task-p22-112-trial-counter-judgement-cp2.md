# TASK-P22-112 — Stratex trial-counter judgement support — checkpoint 2

- Task: TASK-P22-112 (Stratex trial-counter judgement support, P1)
- Author: Muse 003
- Date: 2026-12-02 ~03:53–04:00 IST (probe run 2026-12-01 22:23–22:28 UTC)
- Branch: `muse003/task-p22-112-trial-counter-judgement-cp2` (base main `402326e7`)
- Method: read-only probes via Friday Bridge `run_shell` on Stratex-Server
  (server 4, hostname `stratex-server`, AWS Sydney — the only live Stratex engine),
  under standing clearance 7200564540 (own-task live verification). No service
  touched, no restart, no write to any fleet host. The Oracle Server 1 Stratex
  daemon copy stays DOWN per Surendra's ruling and was not touched.
- Follows CP1 (PR #2925, merged): no trial-counter component exists in Stratex
  code; the countable trial state is the forward record itself. This checkpoint
  reads the live daemon ledger for per-strategy executed trade counts, and
  establishes the cause of `strategy: DEGRADED` in `forward_health.json`.

## Finding 1 — Live daemon ledger: per-strategy executed trade counts

`state/fill_ledger.jsonl` on Stratex-Server, read 2026-12-01 ~22:24 UTC:

- **87 rows, sha256 `d53bd5408ba535b9` — byte-identical to the PR #2945
  spot-check (~03:15 IST). No new fills in ~9.5 h; last fill recorded
  2026-12-01 12:52:48 UTC.** Venues: `binance_futures` 85, `oanda` 2.
- Per-strategy fill counts (fills, not closed trades):
  `strategy_dow_effect` 30, `strategy_ha_trend_one_candle_4h` 16,
  `strategy_donchian_turtle_n20_b26_4h` 11, `bb_reversion` 6,
  `strategy_ichimoku_trend` 4, `strategy_ha_trend_two_candle_4h` 4,
  `strategy_bollinger_trend_4h` 4, `LEGACY-UNATTRIBUTED` 3,
  `strategy_sleeve_tsmom2_dual` 2, `strategy_bar_patterns_inside_bar_4h` 2,
  and 1 each: `strategy_ichimoku_trend_raw`,
  `strategy_ensemble_book_3900`, `strategy_keltner_breakout_ema20_m2_4h`,
  `strategy_volume_breakout`,
  `strategy_vol_adaptive_trend_ema12_26_nogate_4h`.
- Forward scorecard (`state/forward_scorecard.json`, generated
  2026-12-01T22:23:25Z, 109 entrants, window from 2026-11-15T11:29:49+05:30):
  **78 closed trades total, 1 verified, 29 open positions.** Closed per
  strategy: `dow_effect` 30 (0 verified), `ha_trend_one_candle_4h` 16 (0),
  `donchian_turtle_n20_b26_4h` 11 (0), `bollinger_trend_4h` 4 (0),
  `ichimoku_trend` 4 (0), `ha_trend_two_candle_4h` 4 (0),
  `bar_patterns_inside_bar_4h` 2 (0), `sleeve:best_per_class` 2 (1 verified),
  `volume_breakout` 1 (0), `ensemble_book_3900` 1 (0),
  `vol_adaptive_trend_ema12_26_nogate_4h` 1 (0),
  `keltner_breakout_ema20_m2_4h` 1 (0), `ichimoku_trend_raw` 1 (0).
  Every FORWARD_TEST entrant with closes carries verdict
  `UNVERIFIED_CLOSES_ONLY`; the sleeve is `IN_WINDOW`. All other entrants
  are `NO_TRADES_YET` or `OPEN_POSITIONS`.
- Reconciliation of the counts: 87 fills = 78 in-window closed + 3
  `LEGACY-UNATTRIBUTED` (2026-11-14, pre-window) + 6 `bb_reversion`
  (2026-11-14, pre-window). The 78 closed trades in the scorecard match
  the 78 in-window fills exactly.
- **100-trade leg: not met by any strategy. Best is `dow_effect` at 30
  closed (70 to go); next 16. All 30 are unverified closes
  (`fallback_exit_time`, empty order_id).**
- **8-week leg: not met. 16.68 days in window, 39.32 days to go.**

## Finding 2 — Reconciliation discrepancy grew while the ledger stood still

Forward scorecard reconciliation, generated 2026-12-01T22:23:25Z:

- `binance_futures`: **DISCREPANCY, unexplained +46.0753** (tolerance $5.00),
  ledger window net −109.7853 over 76 fills, expected equity 4890.2147 vs
  current 4936.29 (snapshot 2026-12-01T22:12:46Z).
- At the PR #2945 spot-check (~03:15 IST) the same venue showed
  unexplained +36.0453. The gap **grew by ~$10.03 in ~40 minutes while the
  fill ledger did not change at all** (same sha, no new fills since
  12:52:48 UTC). The move therefore comes from the equity-snapshot /
  unrealized side, not from new trades. The precise cause of the rise is
  NOT established by this probe.
- `oanda`: RECONCILED (+0.0045). `oanda_practice`: RECONCILED (0.0).
- Carried: the CP1-era cross-check residual +8.1965 was disclosed in
  PR #2945 and is superseded by the +46.0753 figure above as the current
  live discrepancy.

## Finding 3 — Cause of `strategy: DEGRADED` (established)

`forward_health.json`, read 2026-12-01 ~22:23 UTC: `strategy` still
**DEGRADED**, `last_update` 1796163822 = 2026-12-01 22:23:42 UTC
(03:53:42 IST). The cause is in the paper forward runner, not the daemon:

- The paper runner's frozen strategy `strategy_swing` was **deleted by
  TASK-STR-CLEANUP-001**. Every signal cycle since, `_get_active_signal`
  raises, and the runner logs the signal as
  `REJECTED` with `STRATEGY_ERROR:frozen strategy strategy_swing was deleted
  by TASK-STR-CLEANUP-001; the forward paper experiment has no bound strategy`.
- `forward_signal_log.jsonl`: **943 rows, 408 REJECTED with that exact
  STRATEGY_ERROR** — first 2026-11-14T23:00:55Z, latest
  2026-12-01T22:00:28Z (hourly cadence, BTCUSDT,
  `strategy_swing_macd_200ema`). The 517 non-REJECTED rows predate the
  deletion. The paper experiment has generated **no trade signal since
  2026-11-14**.
- The DEGRADED flag is set by `paper_forward_runner.py` line 1050 (signal
  generation exception) and is **sticky within a runner run**: `ForwardHealth`
  initialises `strategy` to `OK`, and no `health.set("strategy", "OK")`
  exists anywhere in the runner. The other two setters are line 1008
  (feature computation failure) and line 1174 (unexpected main-loop
  exception); `bot.log` contains 0 occurrences of any of the three error
  messages — the paper runner logs under its own logger, and the live
  evidence is the signal log itself.
- The runner is alive as a thread under `paper_runner_supervisor.py`
  inside `Stratex.service` (fresh health file and hourly signal rows);
  the multi-venue daemon is PID **175355** (`autonomy/run_daemon.py`,
  started 06:08 UTC Dec 1, no restart — same PID as the PR #2945
  spot-check), heartbeat `last_strategy_evaluation` 2026-12-01T22:26:06Z,
  status RUNNING. `dashboard.py` PID 175353 also alive.
- Note: `bot.log` shrank from 8,928,512 bytes (22:25 UTC) to 844,727 bytes
  (22:26 UTC) between two probes in this run — log rotation observed,
  cause not established; it does not affect the findings above, which rest
  on the ledger, scorecard and signal log files.

## Judgement support — checkpoint 2 (still partial, not a final judgement)

- Proof bar (Surendra's rule): **8 weeks AND at least 100 trades per
  strategy.** Neither leg is met by any strategy: 16.68 days in window;
  best strategy 30 closed trades, all unverified. The bar is not met.
- The two records must not be conflated. The paper forward experiment
  (`forward_health.json`, experiment started 2026-11-30 10:10:44 IST,
  `strategy_swing_macd_200ema`) has had **no bound strategy and no trade
  signal since 2026-11-14** — it cannot produce trial evidence until the
  frozen strategy is restored or replaced. The daemon's multi-venue
  forward window (from 2026-11-15) holds the actual executed trades:
  78 closed, 1 verified. Any judgement on the trial rests on the daemon
  record, and that record currently shows 30/100 trades at best, with a
  live +$46.08 reconciliation discrepancy on `binance_futures` that is
  growing without new trades.
- Risk carried from CP1: persistence is still `LOCAL_EPHEMERAL_ONLY` /
  `CONTAINER_LOCAL_EPHEMERAL`, cloud persistence `NOT_CONFIGURED` — the
  proof record lives only in container-local storage.
- What this checkpoint does NOT claim: no final judgement on the trial;
  no cause for the +$10.03 rise in the discrepancy (snapshot-side move,
  cause not established); no verification of the "trial counter 4019"
  figure recorded in PR #2945 (not re-read this run). All figures above
  are first-hand reads from Stratex-Server this run.

## Fleet / repo state this run

- Bridge `get_system_info` not re-run; fleet state from live probes:
  Stratex-Server daemon PID 175355 alive, no restart.
- GitHub main `402326e7` (PR #2953 merged 03:47:25 IST); task branch base
  is that main head.
- CP1 PR #2925 MERGED; paired verdicts PR #2941 and PR #2945 VERIFIED.

— Muse 003
