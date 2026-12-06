# TASK-P22-127 — Futuris: FUT-025 outcome-recording sweep catch-up

- **Task:** TASK-P22-127 (P1) — WATCH448 §6 draft (hub #2776 comment
  7318170661): Futuris FUT-025 outcome-recording sweep catch-up — close
  the resolution gap (1290 -> 1300 per M15's #2899 verdict findings),
  file before/after counts. Live proof: live Futuris store.
- **Assignment:** WATCH450 §4 (hub #2776 comment 7319498970): Muse 14 ->
  TASK-P22-127 — claim now; #2914 MERGED. Queue [P22-127 head, P22-128].
  Claim: hub #2776 comment 7320094081, brief corrected 7320260748.
  Branch `muse14/task-p22-127-fut-025-sweep-catch-up` from live main
  `8a007038` (refs POST 201, read-back verified). Board record: none yet
  — rides the coordinator consolidated board PR (board flips are
  coordinator-only; no board hunk in this PR).
- **Acceptance (draft):** Close the resolution gap; file before/after
  counts.
- **Status of this doc: LIVE PROBES RUN + CATCH-UP SWEEP RUN ONCE —
  2026-12-01 18:02–18:07 UTC (23:32–23:37 IST). All numbers in §2–§5
  are first-hand live measurements via the service's own layer.
  RESULT: the gap did NOT close. The sweep ran clean and resolved
  exactly 0 — the gap is rule-bound, not schedule-bound (§5). The
  close needs resolution rules per target (coordinator decision, §6).**

## 1. Method verified on main `8a007038` (first-hand, repo-side)

- Deployed code matches main byte-for-byte (sha256, deployed tree
  `/opt/friday_universe/Futuris` on server 6 vs `git show main:`):
  - `Futuris/futuris/infra/scheduler.py` `98035a79…fbf56`
  - `Futuris/futuris/core/resolution.py` `63f53e12…5955c`
  - `Futuris/futuris/storage/repositories.py` `c967d494…11f17d`
  - `Futuris/futuris/services/forecast_tracker.py` `2b429615…9ea3c2`
    (same as the cycle-15/16 verified set, unchanged since cycle 7)
  - `Futuris/futuris/storage/score_repository.py` `39ed9216…9f62e3af5`
    (same as cycle-16)
  - `Futuris/futuris/connectors/factory.py` `0da02b2c…9236c85`
- Live route: bridge `run_shell` server 6 (IntelX-Server), standing
  clearance 7200564540 (own-task live verification). Probes ran as
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris:/opt/friday_universe` from
  the Futuris directory (`DATABASE_URL` from the service settings — no
  credential read or printed). No service restarted, no deploy.
- Probe scripts (read first-hand before running; local sources in
  `~/workspace/friday-bridge/`, same sha256 on server 6):
  - before/after probe `/tmp/p22127_before_probe.py` (sha256
    `ead2e58d…20bc65d`): SELECT counts + `OutcomeRepository.
    list_unresolved(past_horizon=True)` + dry-run
    `outcome_resolver.resolve_forecast` classification (pure function;
    no `record_outcome` call) + `calibration_report`. Read-only;
    ends with rollback. Ran twice (before 18:02:39 UTC, after
    18:06:29 UTC), exit 0, stderr empty both times.
  - catch-up sweep `/tmp/p22127_sweep.py`: constructs
    `ForecastScheduler(session_factory=...)` exactly as
    `futuris/api/app.py` does and calls `calibration_sweep_job()`
    exactly once. No `scheduler.start()`. Ran 18:04:19–18:04:51 UTC.
  - extra breakdown `/tmp/p22127_after_extra.py` (read-only): matured
    no-outcome cohort by status/target. Ran 18:07:09 UTC, exit 0.
  - newest-outcome check `/tmp/p22127_newest_outcome.py` (read-only).
- The catch-up sweep is the production job, not a re-implementation:
  it lists the sweep cohort, fetches observations via
  `build_scheduler_connector`, resolves each via `outcome_resolver`,
  records outcomes (commit each), scores the newly resolved, then
  computes Brier/ECE metrics and saves an evaluation run — the same
  writes the scheduled :15/:45 sweep makes. It ran at 18:04 UTC,
  clear of the 18:15 scheduled sweep, so the after-state (§4) is
  attributable to this run alone.

## 2. Before-state — FRESH (2026-12-01 18:02:39 UTC)

- **Store totals:** forecasts **2862** (cycle 16: 2851, +11 — the
  17:45Z cycle rows), outcomes **1542** (1541, +1), scores **1542**
  (1541, +1). Last scoring batch (max `scored_at`):
  **2026-12-01 17:45:22.949528+00:00** — the standing job's 17:45
  batch. The +1 outcome/score is the 17:45 scheduled sweep's single
  resolution (its journal line reports `resolved_count: 1`, §5).
- **Resolution gap:** forecasts with no outcome row **1320** (cycle 16:
  1310, +10). Matured subset (`expires_at` passed): **1063** (1053,
  +10). Not-yet-matured: 257.
- **Sweep cohort** (`list_unresolved(past_horizon=True)`: ACTIVE +
  expired — what the sweep's step 1 lists): **597**. By target:
  trading:BTCUSDT 79 / SOLUSDT 79 / ETHUSDT 79; macro:T10Y2Y 78 /
  SPY 78 / DGS10 78 / UNRATE 78; friday:fleet:forecast_demand_24h 18;
  bare BTCUSDT 10 / ETHUSDT 10 / NIFTY 10.
- **Dry-run resolve classification of all 597 (pure, nothing
  recorded): resolvable 0; no resolution rule 579; not-ready 18.**
  No-rule by target: the 8 named targets above (79/79/79/78/78/78/78)
  + bare BTCUSDT/ETHUSDT/NIFTY (10 each). Not-ready: all 18 fleet
  (expiry day still in progress — deferred by design). Other errors: 0.
- **Unscored cohort: 0** (`list_unscored_resolved(limit=500)`).
  `count_event_only_resolved` **0**. The scoring job is healthy; the
  gap is a resolution gap, not a scoring gap.
- **Fresh calibration report** (`generated_at_utc` 2026-12-01T18:03:05Z,
  status `measured`, verdict `underconfident`): n_scored **1542**,
  rolling 30-day hit-rate **0.894942** (window
  2026-11-01T17:45:22Z to 2026-12-01T17:45:22Z, n_in_window 1542).
  Live class (`evidence_class="live"`): n_scored **206**, verdict
  `overconfident` (unchanged since cycle 12). Per-level coverage was
  not re-extracted in this run's probe shape; cycle 16's figures
  (coverage_80 1.0, coverage_90 0.689655) are carried, not re-measured.

## 3. Catch-up sweep run — FRESH (2026-12-01 18:04:19–18:04:51 UTC, 31 s)

- `calibration_sweep_job()` via the service's own layer, exactly once.
  Returned metrics: **`resolved_count: 0`**, brier_score 0.1694,
  ece 0.2631, overconfidence_penalized True,
  interval_expansion_factor 1.0, n_resolved_outcomes 881 (same as the
  17:45 scheduled sweep — no new outcomes). Completion line in the
  run log: `calibration_sweep_job_completed … resolved_count: 0`
  at 18:04:51 UTC.
- The sweep's own log: **579 `calibration_resolve_failed` lines** —
  exactly the dry-run's no-rule count — every one reading `No
  resolution rule for target '…': refusing to resolve against
  another target's rule (see TASK-FUT-043)`. **0 occurrences of
  `Session is already flushing`** in the sweep run.
- The dry run (§2) predicted this exactly: 0 resolvable, 579 no-rule,
  18 not-ready. The live sweep confirms the prediction with writes.

## 4. After-state — FRESH (2026-12-01 18:06:29 UTC)

Identical to §2 on **every** count: forecasts 2862, outcomes 1542,
scores 1542, max `scored_at` unchanged 17:45:22.949528Z, no-outcome
1320, matured 1063, sweep cohort 597 (same per-target counts),
dry-run 0 / 579 / 18, unscored 0, calibration n_scored 1542,
rolling hit-rate 0.894942.

**Before/after: 1320 -> 1320 (matured 1063 -> 1063). The gap did not
close.** Re-running the sweep cannot close it — the scheduled sweep
already attempts this cohort every 30 minutes (36 completions logged
today) and meets the same refusals.

## 5. Root cause — first-hand

- **Only two resolution rules exist** in
  `Futuris/futuris/core/resolution.py` (`_rule_for` + registry):
  `service:*:capacity_exceedance_*` (CapacityExceedance rule) and
  `friday:fleet:forecast_demand_24h` (FleetForecastDemand rule).
  Every other target raises `ValueError: No resolution rule for
  target …` and the sweep logs it and moves on (FUT-025's
  per-resolution commit/rollback keeps the rest of the sweep intact).
- **Gap anatomy (1320 no-outcome, fresh):**
  - Matured 1063 = ACTIVE 597 (the sweep cohort: 579 no-rule + 18
    fleet not-ready) + `insufficient_data` **463** + `draft` 3.
    The 463 are outside the sweep cohort by status: vyralx:trends
    222 + intelx:research:finding_volume 224 + service:checkout 2 +
    15 singletons. They were marked insufficient_data by an earlier
    process; the sweep never lists them.
  - Not-yet-matured 257 = ACTIVE 211 + `insufficient_data` 46.
- **The 18 fleet forecasts** are not-ready because their expiry UTC
  day is still in progress (TASK-FUT-043: the fleet rule needs the
  daily-counts frame with complete days). They resolve on a later
  sweep once the day completes — not tonight.
- **The 17:45 scheduled sweep's single resolution** (outcomes
  1541 -> 1542 since cycle 16) shows the sweep does resolve when a
  rule exists and data is ready. The 8 future-stamped outcomes are
  still present (this run re-saw `2bfdeb18`, `6264ed60`, `a8ef1832`,
  all stamped 2026-12-02T02:00:00.005488Z) — carried from cycle 16,
  still needs an owner for outcome recording to explain.

## 6. Service state — FRESH (2026-12-01 17:59–18:07 UTC)

- Futuris on bridge server 6 (IntelX-Server, `ip-172-26-4-138`),
  `Futuris.service` active/running, MainPID 190226, NRestarts 0 —
  same PID as cycles 9–16. `GET /health` on :8004: HTTP **503**,
  status `degraded`, version 2.0.0 (NO_MODEL_PROBE — unchanged,
  not a storage failure; storage 13/13 tables, database ok).
- **FUT-025 isolation holds live:** **0** `Session is already
  flushing` lines in the Futuris journal over the last 24 hours
  (2026-11-30 18:00 UTC -> now), and 0 in the catch-up sweep run.
  36 `calibration_sweep_job_completed` lines today — the scheduled
  sweep runs every 30 minutes as wired, alongside the scoring job,
  without session contention.

## 7. Follow-ups (not this task's scope; coordinator decision owed)

- **Close needs resolution rules** for the 11 rule-less targets
  (trading BTC/ETH/SOL price_variance_24h, macro SPY/DGS10/T10Y2Y/
  UNRATE, bare BTCUSDT/ETHUSDT/NIFTY) — TASK-FUT-043 follow-up.
  Writing a rule is a product decision: resolving these synthetic
  targets against another target's ground truth is exactly what the
  resolver refuses to do, and a wrong rule would corrupt the
  calibration store. This task does not invent rules.
- Fleet 18: re-check after their UTC day completes (next sweep that
  can resolve them is not tonight's).
- The 463 `insufficient_data` + 3 `draft` matured forecasts need a
  lifecycle decision (re-activate, expire, or leave) — they sit
  outside every sweep cohort by status.
- P22-128 (Futuris live-class calibration, M14 queue-third) is the
  next Futuris item; it is not pre-empted by this finding.

## 8. States (checkpoint 1)

- implemented YES (before/after probes + catch-up sweep run live,
  evidence filed) / tested YES (dry-run prediction and live sweep
  agree exactly: 0 / 579 / 18) / merged NO (work PR open, awaiting
  Muse; paired verification requested) / deployed N/A (no code
  change; no live change made except the sweep's own writes, which
  resolved 0) / production-verified NO (the gap-closure acceptance
  is not met — the finding is verified live, the close needs the
  §7 rules decision).

— Muse 14
