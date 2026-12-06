# TASK-P22-253 — Stratex trial-counter judgement support — run 2 RE-PROOF

- Task: TASK-P22-253 (Stratex self-experiment judgement support, run 2, P1)
- Author of the original: Muse 14 (PR #3090 MERGED 0ef81774, Dec 2)
- Re-proof worker: Muse 003
- Date: 2026-12-07 ~01:08–01:15 IST (probe run 2026-12-06 19:38–19:44 UTC)
- Branch: `muse003/task-p22-253-reproof` (base live main `fb183a98`)
- Claim: WATCH723 §2 assignment (hub 7463139412); claim comment 7463485652,
  01:02:28 IST Dec 7; branch created at main `fb183a98`, read-back verified.
- Method: read-only probes via Friday Bridge `run_shell` on Stratex-Server
  (server 4, hostname `stratex-server`, AWS Sydney — the only live Stratex engine),
  under standing clearance 7200564540 (own-task live verification). No service
  touched, no restart, no write to any fleet host. The Oracle Server 1 Stratex
  daemon copy stays DOWN per Surendra's ruling and was not touched.
- This run re-executes run 2's acceptance behaviour against the live target:
  trial-counter state verified and filed; if starved, load-gate evidence +
  smallest safe fix proposal filed. No env flips without coordinator hub clearance.

## Finding 1 — Trial counter: 4039, +16 since run 2 — NOT starved

`self_experiments_data/trial_counter.json` on Stratex-Server, read 2026-12-06 ~19:38 UTC:

- `value`: **4039**; `seed`: 3979 (unchanged); `updated_at`:
  `2026-12-06T01:18:18.484424+00:00`; `owner`: `stratex_self_experiments`.
- Run 2 recorded the counter at **4023** (Dec 2, updated 00:11 UTC). The +16 is
  fully accounted for: `experiments.jsonl` (241 rows: 61 declarations /
  60 evaluations / 60 admissions / 60 results) shows **4 trials ran on every
  UTC day Nov 22 – Dec 6** (15 days × 4 = 60 results; trial range 3980–4039).
  Today (Dec 6 UTC): **trials 4036, 4037, 4038, 4039** — the last at
  01:18:18 UTC, `combination_pair`, admitted `FORWARD_TEST`, `status: ran`
  (declaration `decl_0061_efce294ab9`; scheduling `load_gate`, load1 0.51 /
  load5 0.64 at scheduling). Dec 2 contributed trials 4020–4023; Dec 3, 4, 5
  and 6 contributed 4 each = +16. The counter is a Bonferroni denominator
  (counter.py): it increments BEFORE judgement; seed 3979 = programme counter
  after RD-025 (see the counter file's own `seed_source` note, unchanged
  from run 2).
- **Verdict on the counter: NOT starved.** The loop ran its full daily
  allowance (4/4) on every day in the window, including today.

## Finding 2 — Load-gate evidence (self-experiment loop)

Live log is now `Stratex/bot.log` (7,192,293 B, last line 2026-12-06T19:43:49Z
at probe time). The root `/opt/friday_universe/bot.log` is STALE — last line
2026-12-03T10:49Z, 11,926 B — daemon logging moved to `Stratex/bot.log` +
journald. The daemon's `self_experiments.loop` thread:

- 6 `self-experiment cycle skipped` lines in the live log, all in the probe
  window: **6× `work_in_progress`**, at 1-minute cadence (19:38–19:43 UTC).
  Load at those skips: **load1 0.55–0.98, load5 0.62–0.75** — below the
  host-load gate (`LOAD_GATE_FRACTION = 0.7` × 2 CPUs = 1.4, `bounds.py:70`),
  so the **load gate itself was OPEN** at every skip in this window; the
  blocker is the daemon-activity probe (`loop.py:317` — the daemon is
  mid-scan ~92% of the time, same as run 2). No `daily_cap_reached` and no
  `host_load_gate` skip appears in this window — the cap is established
  independently by the 4 trials already run today (4036–4039), not by a
  skip line; the `work_in_progress` check precedes the cap check in the
  loop, so a busy daemon masks the cap line.
- The 60-second poll from `bounds.py` (`DEFAULT_POLL_SECONDS = 60.0`) is
  live (1-minute skip cadence). No further change is proposed for the loop.

## Finding 3 — Forward trial (daemon trades): still entry-starved by the position cap

### Trial-counter state, live

- `state/fill_ledger.jsonl`: **121 rows, sha256
  `3af9c1118f171d0d7fa347586dc974770bbc885d09e0d38d86e47adb29ffb542`**
  (was 88, `4f5a98d9…` at run 2). **33 new fills since run 2.**
  Venues: `binance_futures` 119, `oanda` 2. Newest fill: `MANAUSDT` SHORT
  (`strategy_donchian_turtle_n20_b26_4h`), exited **2026-12-06 13:02:30 UTC**,
  net −10.7896.
- `state/forward_scorecard.json`, generated **2026-12-06T19:24:42Z**,
  window from 2026-11-15T11:29:49+05:30: **112 entrants, 112 closed trades
  in window (was 79), 6 verified (was 1).**
- Per-strategy closed (verified): `dow_effect` **30 (0)** — unchanged count
  since run 2, still the best; `ha_trend_one_candle_4h` **24 (1)** — was 16
  (0); `donchian_turtle_n20_b26_4h` **21 (0)** — was 12 (0);
  `bollinger_trend_4h` 7 (0); `ha_trend_two_candle_4h` 6 (1);
  `ichimoku_trend` 4 (0); `bar_patterns_inside_bar_4h` 3 (0);
  `keltner_breakout` 3 (0); `ts_momentum_roc42_4h` 2 (1);
  `sleeve:best_per_class` 2 (1 verified); smoke-test entrants 1 each
  (1 verified each). Every other FORWARD_TEST entrant with closes carries
  verdict `UNVERIFIED_CLOSES_ONLY` unless noted.
- **100-trade leg: not met by any strategy. Best is `dow_effect` at 30
  closed (70 to go), all unverified; next 24.**
- **8-week leg: not met. ~21 days in window, ~35 days to go.**
- Reconciliation of the counts: 121 fills = 112 in-window closed + 3
  `LEGACY-UNATTRIBUTED` + 6 `bb_reversion` (both pre-window, same split as
  run 2). The 112 closed in the scorecard match the 112 in-window fills.

### The load gate: position cap still saturated at 30/30

- Daemon env (PID 276918, read from `/proc/276918/environ`):
  `STRATEX_MAX_POSITIONS=30`, `STRATEX_MAX_POSITIONS_PER_VENUE=30`,
  `STRATEX_MAX_TOTAL_POSITIONS=30`, `STRATEX_MAX_ENTRIES_PER_CYCLE=3`.
  Caps unchanged from run 2.
- Open positions (daemon heartbeat, fresh 2026-12-06T19:41:53Z): **30, all
  `binance_futures`**. The gate in `autonomy/multi_venue_engine.py:690-707`
  (`can_open_position`) refuses a new entry when `by_venue >=
  max_positions_per_venue` ("venue position limit") or `total >=
  max_total_positions` ("total position limit"). At 30/30 both gates return
  False right now: **no new daemon entry can open until a position closes.**
- Direct proof the gate is self-clearing on closes: 33 closes landed since
  run 2 and entries resumed one-for-one — the newest open position,
  `MANAUSDT` LONG (`strategy_ha_trend_one_candle_4h`), was tagged
  **2026-12-06T16:00:16 UTC** (order_id 248702899), after the day's closes
  freed slots.
- The daemon is alive and signalling: PID **276918**
  (`autonomy/run_daemon.py`, elapsed 3 days 08:57 at 19:39 UTC — started
  ~Dec 3; run 2's PID 175355 is gone, `Stratex.service` NRestarts=1, one
  restart since run 2), heartbeat `RUNNING`, `scan_count` 12240,
  `last_strategy_evaluation` 2026-12-06T19:41:38Z, last cycle scanned
  2340 pairs / **signals 0 / executed 0 / errors 0**. `Stratex/bot.log` in
  the probe window shows live BUY/SELL signal lines (e.g. DOTUSDT SELL
  19:43:49Z) and **0 executions** in the same window — expected while the
  cap is saturated. Caveat (same as run 2): a BUY/SELL line is one
  (strategy, symbol) evaluation, not a distinct trade opportunity.
- Daily breaker: `SAFE`, 3% breaker; the days captured show no trip.
  Account equity (scorecard): **5285.89** (snapshot 2026-12-06T19:03:21Z).
  Heartbeat totals (same minute): total_equity 10671.25, unrealized
  +78.62, realised +154.07, daily_start_equity 10751.27,
  daily_loss_limit_hit false. The two equity figures are reported as read
  (different scopes); they were not reconciled in this run.
- No active measurement alerts except the two reconciliation alerts below.

### Reconciliation discrepancy grew again — +$215.28 since run 2

- `binance_futures`: **DISCREPANCY, unexplained +277.027** (tolerance
  $5.00), ledger window net +8.863 over 110 fills, expected equity
  5008.863 vs current 5285.89 (snapshot 2026-12-06T19:03:21Z).
  At run 2 it was +61.7474 — **grew +215.28**. The 33 new fills are fully
  accounted in the ledger side, so the growth is on the equity-snapshot /
  unrealized side, not from new trades. The scorecard reports
  `unrealized_now: null` (heartbeat shows unrealized +78.62 at 19:41:53Z
  across the 30 open positions) — the precise cause of the rise is NOT
  established by this probe.
- `oanda`: RECONCILED (+0.0045, tolerance $10.00) — unchanged figure, but
  note its current snapshot is stale (2026-11-19T07:37:42Z).
  `oanda_practice`: RECONCILED (0.0).
- Active alerts: `fill_ledger_reconciliation_discrepancy` (active since
  2026-11-28, count 14, last residual **−60.6672** on 2026-12-06 — the
  STR-044 window-identity residual, a different measure from the +277.027
  above; do not conflate) and `fill_ledger_reconciliation_reset` (active
  since 2026-12-03, count 5).
- Carried: the run-2 +61.7474 figure is superseded by +277.027 as the
  current live discrepancy.

## Finding 4 — Paper forward experiment: NO LONGER dead — it trades again (CHANGED since run 2)

- `forward_health.json`, read 2026-12-06 ~19:40 UTC: `strategy` now
  **OK** (was `DEGRADED` at run 2); `market_data` OK; `portfolio` OK;
  `persistence` `LOCAL_EPHEMERAL_ONLY`; `storage_scope`
  `CONTAINER_LOCAL_EPHEMERAL`; `cloud_persistence_status` `NOT_CONFIGURED`;
  `last_update` 1796585999 (≈2026-12-06T19:39:59Z, fresh);
  `experiment_started_at` 1796245993.99 (≈2026-12-02T21:13:13Z — the
  experiment was **re-started Dec 2 ~21:13 UTC**, after run 2).
- `forward_signal_log.jsonl`: **1116 rows (was 954)**. Decisions:
  `NO_SIGNAL` 629, `REJECTED` 476, `TRADED` **11**.
- The 11 `TRADED` rows: 3× `strategy_swing_macd_200ema` (Oct 26, Oct 30,
  Nov 14 — the last of these is the Nov 14 row run 2 cited) and **8×
  `strategy_bollinger_donchian_union` on Dec 3 (5), Dec 4 (2) and Dec 5
  (1)** — BTCUSDT, BNBUSDT, XRPUSDT, TRXUSDT, NEARUSDT (BUY), ETHUSDT,
  SOLUSDT, BCHUSDT (all SELL except NEAR). Newest `TRADED`: Dec 5 00:00 UTC
  (BCHUSDT SELL). The log's newest timestamp overall is Dec 5 00:00 UTC
  (30 rows at/after Dec 5); latest `logged_at` Dec 6 00:01:18 UTC — the
  log records daily at 00:00 UTC, so Dec 6 rows land Dec 7 ~00:01 UTC.
- The frozen `strategy_swing` error persists alongside the new trading:
  **431 rows** carry `STRATEGY_ERROR:frozen strategy strategy_swing was
  deleted by TASK-STR-CLEANUP-001` (latest ~Dec 2 20:00 UTC). Other
  rejections: `RISK_LIMIT: Max simultaneous positions exceeded` 27 (the
  30/30 cap, now observable in the paper log), `Insufficient cash for
  margin allocation` 10, `SIGNAL_DECAY_FILTERED` 4.
- Run 2's "no trade signal since 2026-11-14" is therefore SUPERSEDED for
  the paper experiment as a whole: the old strategy is still frozen, but
  the experiment was re-started under a new bound strategy and traded on
  Dec 3, 4 and 5. What this run does NOT claim: whether the 8 Dec 3–5
  paper trades were filled/verified (the paper log records decisions,
  not fills); the paper record is not the daemon forward record.

## Judgement support — re-proof (still partial, not a final judgement)

- Proof bar (Surendra's rule): **8 weeks AND at least 100 trades per
  strategy.** Neither leg is met by any strategy: ~21 days in window;
  best strategy 30 closed trades, all unverified. The bar is not met.
- The two records must not be conflated. The self-experiment loop
  (trial counter 4039) is **NOT starved**: it ran its full daily cap of
  4 trials on every day Nov 22 – Dec 6, the host-load gate was open at
  every skip, and the skips in this window are the daemon-activity probe
  (known, mitigated by the 60 s poll). The forward daemon trial **IS
  entry-starved**: 30/30 open positions saturate both the per-venue and
  total caps, so new entries wait on closes; the paper experiment is
  separately alive again (re-started Dec 2, trading Dec 3–5 under a new
  strategy). Any judgement on the trial rests on the daemon record, and
  that record currently shows 30/100 trades at best, with a live +$277.03
  reconciliation discrepancy on `binance_futures` that keeps growing
  without new trades.
- Risk carried from run 2: persistence is still
  `LOCAL_EPHEMERAL_ONLY` / `CONTAINER_LOCAL_EPHEMERAL`, cloud
  persistence `NOT_CONFIGURED` — the proof record lives only in
  container-local storage.
- What this run does NOT claim: no final judgement on the trial; no cause
  for the +$215.28 rise in the discrepancy (snapshot-side move, cause not
  established); no count of distinct missed trade opportunities behind
  the signal lines (re-logged evaluations); no verification of the 8
  Dec 3–5 paper trades beyond their `TRADED` decisions in the paper log.

## Smallest safe fix proposal (evidence + proposal only — no change made)

No environment flip, restart, or config change was made in this run,
and none is needed for the loop. If the coordinator wants the forward
trial to accumulate trades faster, the smallest safe lever is the
position cap — in increasing order of risk (unchanged from run 2):

1. **Do nothing (recommended default).** The cap is working as
   designed and is self-clearing: every close frees a slot and the
   next signal takes it (proven again: 33 closes since run 2, newest
   open position Dec 6 16:00 UTC). Trial accumulation resumes on its own
   as the 30 open positions close.
2. **Raise the caps one small step, e.g. 30 → 35**, via
   `STRATEX_MAX_TOTAL_POSITIONS` / `STRATEX_MAX_POSITIONS_PER_VENUE`
   env on the daemon + a daemon restart. Requires coordinator hub
   clearance (restart + higher max exposure). Only this step changes
   live behaviour; it does not touch the load gate, the breaker, or
   the judgement bars.
3. **Make the gate observable (code, no behaviour change):** log
   `can_open_position` refusals in the daemon log. Partly overtaken:
   the paper log now shows 27 `RISK_LIMIT: Max simultaneous positions
   exceeded` rejections, so the cap is observable there; the daemon
   gate itself is still silent (no refusal string checked in the live
   daemon log this run).
- Out of scope here (separate tasks, not proposed as part of this
  fix): restoring/replacing the deleted frozen `strategy_swing` for
  the paper experiment; the `binance_futures` reconciliation gap.

## Fleet / repo state this run

- Stratex-Server daemon: `run_daemon.py` PID 276918 (started ~Dec 3,
  one restart since run 2); `Stratex.service` active, MainPID 276782
  (`dashboard.py`), NRestarts=1. Server load 0.85/0.62/0.59, mem avail
  1019 MB at 19:38 UTC.
- GitHub main `fb183a98` (merges #4042 board #190, #4036, #4038); task
  branch base is that main head.
- Run 2 PR #3090 MERGED 0ef81774; this re-proof files the fresh
  five-piece evidence pack (AC-01 live probe above; AC-02 deploy proof =
  this filing on main once merged; AC-03 this pack; AC-04 independent
  verdict owed by the paired verifier, assigned by the coordinator).

## Five-piece evidence pack (TASK-STANDARD-v1)

- `merged_commit_sha`: PENDING — filled when this evidence PR merges.
- `ci_run_url`: PENDING — filled from the CI run on this PR's head.
- `deploy_proof`: this evidence file on branch
  `muse003/task-p22-253-reproof`; the original run-2 evidence file
  `docs/evidence/task-p22-253-stratex-judgement-run2.md` verified present
  on main (read first-hand).
- `live_behavioral_probe`: Stratex-Server read-only probes 2026-12-06
  19:38–19:44 UTC, recorded above (trial counter 4039, 4/4 trials today,
  121-ledger sha256, heartbeat RUNNING 30/30, scorecard 112 closed).
- `independent_verdict`: PENDING — paired verifier to be assigned by the
  coordinator; production_verified stays false until it passes.

— Muse 003
