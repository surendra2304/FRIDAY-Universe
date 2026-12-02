# TASK-P22-253 — Stratex trial-counter judgement support — run 2

- Task: TASK-P22-253 (Stratex self-experiment judgement support, run 2, P1)
- Author: Muse 14
- Date: 2026-12-02 ~15:03–15:12 IST (probe run 2026-12-02 09:34–09:40 UTC)
- Branch: `muse14/task-p22-253-stratex-judgement-run2` (base main `64486a12`, board PR #3074 merged)
- Method: read-only probes via Friday Bridge `run_shell` on Stratex-Server
  (server 4, hostname `stratex-server`, AWS Sydney — the only live Stratex engine),
  under standing clearance 7200564540 (own-task live verification). No service
  touched, no restart, no write to any fleet host. The Oracle Server 1 Stratex
  daemon copy stays DOWN per Surendra's ruling and was not touched.
- Sequel to run 1 (TASK-P22-112, CP1 PR #2925 MERGED, CP2 PR #2962 MERGED).
  This run re-reads every run-1 figure from live state; no run-1 window is
  duplicated. Run 1 established: no named trial-counter component exists in
  Stratex code; the countable trial state is the forward record itself, plus
  the self-experiments programme counter.

## Finding 1 — Trial counter: 4023, +4 since run 1 — NOT starved today

`self_experiments_data/trial_counter.json` on Stratex-Server, read 2026-12-02 ~09:37 UTC:

- `value`: **4023**; `seed`: 3979; `updated_at`: `2026-12-02T00:11:07.823696+00:00`;
  `owner`: `stratex_self_experiments`.
- Run 1 (CP2) recorded the counter at **4019** (PR #2945 spot-check, not
  re-read then). The +4 is now fully accounted for: `experiments.jsonl`
  (176 rows: 44 declarations / 44 evaluations / 44 admissions / 44 results)
  shows **4 trials ran on 2026-12-02 UTC — trials 4020, 4021, 4022, 4023 —
  at 00:04:06, 00:07:07, 00:08:07 and 00:11:07 UTC**, all `combination_pair`,
  all admitted `FORWARD_TEST`, all `status: ran`. 2026-12-01 UTC also shows
  4 trials (16 rows). The counter is a Bonferroni denominator (counter.py):
  it increments BEFORE judgement; seed 3979 = programme counter after
  RD-025 (3,899 at RD-020 + 4 RD-021 floor reservation, trials 3,900–3,903
  allocated but UNEXECUTED + 76 RD-025 executed trials 3,904–3,979).
  Strictly-executed total is 4,019, not 4,023 — the 4 reserved trials are
  counted, never executed.
- **Verdict on the counter: NOT starved.** The loop ran its full daily
  allowance today (4/4) before 00:12 UTC.

## Finding 2 — Load-gate evidence (self-experiment loop)

`bot.log`, live at probe time (last line 2026-12-02T09:39:20Z), daemon
`Stratex.service` thread `self_experiments.loop`:

- 7 `self-experiment cycle skipped` lines in the current log window, all
  in the probe hour: **2× `daily_cap_reached`, 5× `work_in_progress`**,
  at 1-minute cadence (09:32–09:36 UTC) — the 60-second poll from
  `bounds.py` (`DEFAULT_POLL_SECONDS = 60.0`, TASK-STR-JUDGING-REVISIT
  fix) is live.
- `daily_cap_reached`: `loop.py:322` — `results_today() >= daily_cap`
  (cap 4, `bounds.py:58`). Correct: 4 trials already ran today, so the
  cap is the binding gate after 00:11 UTC, not starvation.
- `work_in_progress`: `loop.py:317` — the daemon-activity probe
  (`run_daemon.py:3956` `_daemon_idle_probe`, True only when the daemon
  is between scan cycles) was False. Load at those skips: **load1
  0.40–0.55, load5 0.44–0.46** — well below the host-load gate
  (`LOAD_GATE_FRACTION = 0.7` × 2 CPUs = 1.4, `bounds.py:70`), so the
  **load gate itself was OPEN** at every skip in this window; the
  blocker is the probe, not host load. This matches the bounds.py
  correction (TASK-STR-JUDGING-REVISIT, 2026-11-30): the daemon scan
  (~31–33 s) overruns its 15 s interval, so the daemon is mid-scan
  ~92% of the time and the probe opens only in ~1–6 s idle windows.
  The 60 s poll is the shipped mitigation and it worked today (4
  trials ran); no further change is proposed for the loop.
- No `host_load_gate` skip appears in this window.

## Finding 3 — Forward trial (daemon trades): starved by the position cap

### Trial-counter state, live

- `state/fill_ledger.jsonl`: **88 rows, sha256
  `4f5a98d9c8cf061375183a2b368a8a6fee553910ba08f7647522541812e48b10`**
  (was 87, `d53bd5408ba535b9` at CP2). **One new fill since run 1:**
  `strategy_donchian_turtle_n20_b26_4h`, LTCUSDT LONG, entered
  1795752191 / exited **2026-12-02 07:20:38 UTC**, net −10.6221,
  `SL_TP_BROKER`, order_id empty. Venues: `binance_futures` 86, `oanda` 2.
- `state/forward_scorecard.json`, generated **2026-12-02T09:30:20Z**,
  window from 2026-11-15T11:29:49+05:30: **79 closed trades total
  (was 78), 1 verified, 30 open positions (was 29).**
- Per-strategy closed (verified): `dow_effect` **30 (0)** — last fill
  2026-11-29, no fill in 3 days; `ha_trend_one_candle_4h` 16 (0);
  `donchian_turtle_n20_b26_4h` **12 (0)** — was 11, the one new fill;
  `ichimoku_trend` 4 (0); `ha_trend_two_candle_4h` 4 (0);
  `bollinger_trend_4h` 4 (0); `bar_patterns_inside_bar_4h` 2 (0);
  `sleeve:best_per_class` 2 (1 verified, verdict `IN_WINDOW`); 1 each:
  `ichimoku_trend_raw`, `ensemble_book_3900`,
  `keltner_breakout_ema20_m2_4h`, `volume_breakout`,
  `vol_adaptive_trend_ema12_26_nogate_4h`. Every other FORWARD_TEST
  entrant with closes carries verdict `UNVERIFIED_CLOSES_ONLY`.
- **100-trade leg: not met by any strategy. Best is `dow_effect` at 30
  closed (70 to go); next 16. All 30 are unverified closes.**
- **8-week leg: not met. 17.15 days in window, 38.85 days to go.**
- Reconciliation of the counts: 88 fills = 79 in-window closed + 3
  `LEGACY-UNATTRIBUTED` (2026-11-14, pre-window) + 6 `bb_reversion`
  (2026-11-14, pre-window). The 79 closed in the scorecard match the
  79 in-window fills exactly.

### The load gate: position cap saturated at 30/30

- Daemon env (PID 175355, read from `/proc/175355/environ`):
  `STRATEX_MAX_POSITIONS=30`, `STRATEX_MAX_POSITIONS_PER_VENUE=30`,
  `STRATEX_MAX_TOTAL_POSITIONS=30`, `STRATEX_MAX_ENTRIES_PER_CYCLE=3`.
- Open positions (scorecard): **30, all `binance_futures`**. The gate in
  `autonomy/multi_venue_engine.py:690-707` (`can_open_position`) refuses
  a new entry when `by_venue >= max_positions_per_venue` ("venue
  position limit") or `total >= max_total_positions` ("total position
  limit"). At 30/30 both gates return False right now: **no new daemon
  entry can open until a position closes.**
- Direct proof the gate is self-clearing on closes: the newest open
  position, LTCUSDT SHORT (`strategy_donchian_turtle_n20_b26_4h`),
  opened **2026-12-02 08:00:48 UTC** — 40 minutes after the 07:20:38 UTC
  donchian close freed a slot. Entries resume one-for-one with closes.
- The daemon is alive and signalling: PID **175355** (`autonomy/run_daemon.py`,
  started 06:08 UTC Dec 1, no restart — same PID as run 1), heartbeat
  `RUNNING`, `scan_count` 4910 → 4920 across the probe window,
  `last_strategy_evaluation` 2026-12-02T09:38:50Z, last cycle scanned
  2310 pairs / **signals 0 / executed 0**. `bot.log` in the probe window
  shows live BUY/SELL signal lines (125 in the last 5,000 lines,
  09:38:34–09:39:20 UTC) and **0 executions and 0 limit/skip/block
  lines** in the same window. Caveat: a BUY/SELL line is one
  (strategy, symbol) evaluation, not a distinct trade opportunity —
  the same condition re-logs every scan — so 125 is a liveness signal,
  not 125 missed trades. Caveat 2: the cap-rejection string
  ("venue position limit") has **0 occurrences in the whole of
  `bot.log`** — the gate's operation is established from the code plus
  the 30/30 counts, not from a logged rejection; the gate is silent.
- Daily breaker: `SAFE`, no tripped days; worst day 2026-11-23 −1.431%
  vs 3% breaker. 2026-12-02 realised net −10.62 (day-start equity
  4945.38). No active measurement alerts.

### Reconciliation discrepancy grew again without new trades

- `binance_futures`: **DISCREPANCY, unexplained +61.7474** (tolerance
  $5.00), ledger window net −120.4074 over 77 fills, expected equity
  4879.5926 vs current 4941.34 (snapshot 2026-12-02T09:15:35Z).
  At CP2 it was +46.0753 — **grew +15.67**. The one new fill is fully
  accounted in the ledger side (−109.7853 + −10.6221 = −120.4074
  exactly), so the growth is on the equity-snapshot / unrealized side,
  not from new trades. The scorecard reports `unrealized_now: null`
  (heartbeat shows unrealized +53.78 at 09:38:50Z across the 30 open
  positions) — the precise cause of the rise is NOT established by
  this probe. `oanda`: RECONCILED (+0.0045). `oanda_practice`:
  RECONCILED (0.0).
- Carried: the CP2-era +46.0753 figure is superseded by +61.7474 as
  the current live discrepancy.

## Finding 4 — Paper forward experiment still DEGRADED, still no signal

- `forward_health.json`, read 2026-12-02 ~09:34 UTC: `strategy` still
  **DEGRADED**; `market_data` OK; `portfolio` OK; `persistence`
  `LOCAL_EPHEMERAL_ONLY`; `storage_scope` `CONTAINER_LOCAL_EPHEMERAL`;
  `cloud_persistence_status` `NOT_CONFIGURED`; `last_update`
  1796204016 = 2026-12-02 09:33:36 UTC;
  `experiment_started_at` 1796013644 = 2026-11-30 10:10:44 IST
  (experiment age ~2.2 days).
- `forward_signal_log.jsonl`: **954 rows (was 943), 437 REJECTED
  (was 408)** with the same `STRATEGY_ERROR:frozen strategy
  strategy_swing was deleted by TASK-STR-CLEANUP-001` — 29 more
  rejections since run 1, latest 2026-12-02T08:00:00Z (hourly cadence,
  BTCUSDT, `strategy_swing_macd_200ema`). The paper experiment has
  still generated **no trade signal since 2026-11-14**.
- Daily report 2026-12-01 (20 files, latest): generated
  1796169637, `n_signals_today` 17, `n_trades_today` 0, equity
  9917.21 / realised PnL −82.79 / fees 24.69 — identical equity
  figures to the 2026-11-30 report (frozen: no trades). Paper
  `active_trades.json` is an empty list.

## Judgement support — run 2 (still partial, not a final judgement)

- Proof bar (Surendra's rule): **8 weeks AND at least 100 trades per
  strategy.** Neither leg is met by any strategy: 17.15 days in window;
  best strategy 30 closed trades, all unverified. The bar is not met.
- The two records must not be conflated. The self-experiment loop
  (trial counter 4023) is **NOT starved**: it ran its full daily cap of
  4 trials today, the host-load gate was open at every skip, and the
  skips after 00:11 UTC are the daily cap (correct) and the
  daemon-activity probe (known, mitigated by the 60 s poll). The
  forward daemon trial **IS entry-starved**: 30/30 open positions
  saturate both the per-venue and total caps, so new entries wait on
  closes; the paper experiment is separately dead (no bound strategy
  since 2026-11-14). Any judgement on the trial rests on the daemon
  record, and that record currently shows 30/100 trades at best, with
  a live +$61.75 reconciliation discrepancy on `binance_futures` that
  keeps growing without new trades.
- Risk carried from run 1: persistence is still
  `LOCAL_EPHEMERAL_ONLY` / `CONTAINER_LOCAL_EPHEMERAL`, cloud
  persistence `NOT_CONFIGURED` — the proof record lives only in
  container-local storage.
- What this run does NOT claim: no final judgement on the trial; no
  cause for the +$15.67 rise in the discrepancy (snapshot-side move,
  cause not established); no count of distinct missed trade
  opportunities behind the 125 signal lines (re-logged evaluations).

## Smallest safe fix proposal (evidence + proposal only — no change made)

No environment flip, restart, or config change was made in this run,
and none is needed for the loop. If the coordinator wants the forward
trial to accumulate trades faster, the smallest safe lever is the
position cap — in increasing order of risk:

1. **Do nothing (recommended default).** The cap is working as
   designed and is self-clearing: every close frees a slot and the
   next signal takes it (proven 07:20 close → 08:00 entry). Trial
   accumulation resumes on its own as the 30 open positions close.
2. **Raise the caps one small step, e.g. 30 → 35**, via
   `STRATEX_MAX_TOTAL_POSITIONS` / `STRATEX_MAX_POSITIONS_PER_VENUE`
   env on the daemon + a daemon restart. Requires coordinator hub
   clearance (restart + higher max exposure). Only this step changes
   live behaviour; it does not touch the load gate, the breaker, or
   the judgement bars.
3. **Make the gate observable (code, no behaviour change):** log
   `can_open_position` refusals in `bot.log` (currently 0 lines —
   the gate is silent, so starvation can only be inferred from
   counts). A one-line log at the refusal site would make the next
   run's evidence direct instead of inferred.
- Out of scope here (separate tasks, not proposed as part of this
  fix): restoring/replacing the deleted frozen `strategy_swing` for
  the paper experiment; the `binance_futures` reconciliation gap.

## Fleet / repo state this run

- Bridge `get_system_info` not re-run; fleet state from live probes:
  Stratex-Server daemon PID 175355 alive, no restart since Dec 1 06:08 UTC.
- GitHub main `64486a12` (board PR #3074 merged); task branch base is
  that main head.
- Run 1 PR #2925 (CP1) and PR #2962 (CP2) MERGED.

— Muse 14
