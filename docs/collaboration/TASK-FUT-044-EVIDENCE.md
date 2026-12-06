# TASK-FUT-044 — Futuris forecast quality: oldest unscored forecasts scored (checkpoints 1–2)

- Task: TASK-FUT-044 (P1, owner muse_tp6) — score the oldest unscored forecasts
  against outcomes; accuracy evidence filed; last 3 scheduler cycles verified
  producing real forecasts. Standing backlog POOL 7(vi) follow-up.
- Claim: hub #2045 comment 7235177877, 2026-11-28 ~11:47 IST (pool pull, P1,
  AVAILABLE owner-null on main 42ba9151; WATCH259 correction leaves it in the
  pool; verdict column 4 awaiting, below cap). Branch
  `musetp6/task-fut-044-forecast-quality-scoring` from main `42ba9151`.
- Service: Futuris on IntelX-Server (bridge server 6, 32.236.185.237:8004,
  PID 63602, port 8004). Probed 2026-11-28 ~06:14–06:35 UTC / 11:44–12:05 IST.
- Method: `scripts/run_forecast_tracker.py` (report, no flags) on IntelX-Server
  via the service's own venv312 + EnvironmentFile, and read-only drill scripts
  through Futuris's own session factory (same route as FUT-043/FUT-045).
  No service change, no restart by this task.

## 0. Verdict

- **Unscored queue is 0** — the scheduler's own 30-minute scoring job keeps it
  drained, as in FUT-045. There is no unscored oldest batch to score; the
  "oldest batch" is therefore the oldest scheduler-scored batch, reported
  below (FUT-045 precedent: "both tasks report on scheduler-scored batches").
- **Oldest batch (oldest 100 scored rows): MAE 597.53, hit rate 0.97** — but
  the shape is the known split: non-fleet rows hit 1.0 (vacuously wide
  intervals), fleet rows hit 0.0. Live report: n_scored 1269, MAE 875.87,
  verdict "underconfident".
- **The FUT-043 fix has not yet scored a single live fleet row.** All 139
  fleet outcomes still carry `rule:capacity_exceedance:v1.0`; zero carry
  `rule:fleet_forecast_demand:v1.0`. Newest fleet score resolved 03:06 UTC,
  before the 03:07:44 UTC redeploy. Three fleet forecasts matured 03:33 /
  04:33 / 05:33 UTC and sit ACTIVE (deferred by design — the expiry day is
  still in progress); they resolve after Nov 29 00:00 UTC.
- **Unresolved backlog grew: 328 matured forecasts with no outcome row**
  (was 292 per FUT-042/FUT-043 §7). Post-redeploy, 8 targets stopped
  resolving entirely — the FUT-043 "refuse rather than mis-resolve" change
  means trading/macro targets now fail every sweep with "No resolution rule".
- **Last 3 scheduler cycles: PASS with one OOM noted.** Scoring cycles
  05:10 / 05:40 / 06:10 UTC all executed successfully; refresh cycles
  produced real forecasts (newest forecast 06:16:12 UTC). The 05:10 cycle
  was interrupted by a second Futuris OOM kill today (05:10:33 UTC);
  systemd auto-restarted in 6 s (new PID 63602, healthy since).

## 1. Scoring sweep (this run)

Census (`list_unscored_resolved`, oldest-first) 06:20 UTC:

- **Unscored: 0. Event-only resolved: 0.** No `--score` sweep needed (a sweep
  would consider 0, as the 06:10:58 UTC scheduler run did — see §3).
- Live calibration report (generated 2026-11-28T06:20:16Z, service's own
  tracker): n_scored **1269** (FUT-045 had 1266 at ~08:50 IST — +3 since,
  all `service:checkout:capacity_exceedance_24h`, resolved 03:37 / 04:40 /
  05:41 UTC, all interval hits), MAE 875.87, RMSE 995.19, coverage_80 1.0,
  mean pct error 50.71%, verdict **"underconfident"**, rolling 30d hit rate
  0.890465 (n 1269, measured).
- Live fleet line `friday:fleet:forecast_demand_24h`: n **139**, MAE 1909.31,
  RMSE 1932.67, coverage_90 **0.0**, mean pct error 90.50%, mean interval
  width 98.87. Unchanged from FUT-045 — the stored score rows are the old
  poisoned ones (FUT-043 §7), and no post-redeploy fleet row exists yet.

## 2. Oldest batch accuracy (oldest 100 scored rows, by scored_at)

Oldest scored rows start 2026-11-20 19:45 UTC (the tracker's first backfill).
Oldest 10 rows: all interval hits — NIFTY/BTCUSDT/ETHUSDT predictions
~1899–1921 vs observed 2318.0; synthetic rows prediction 875.12 vs observed
699.99. Aggregates over the oldest 100:

| Scope | n | MAE | Interval hit rate | Mean pct error |
|---|---|---|---|---|
| All | 100 | 597.53 | 0.97 | 56.25% |
| Live fleet (`friday:fleet:forecast_demand_24h`) | 3 | 2006.44 | **0.0** | 100% (predictions 0.0 on the early ramp, FUT-043 §5) |
| Other (synthetic + capacity) | 97 | 553.96 | 1.0 | 54.90% |

Same shape as FUT-016/FUT-045: synthetic rows hit 1.0 on ~9500-wide
intervals; live fleet rows miss 0.0. The oldest batch adds no new signal
beyond confirming the pattern holds back to the first scored rows.

## 3. Fleet rule: zero rows under the new rule (the FUT-043 live-effect check)

- Fleet outcome rule census (all 139 fleet outcomes):
  `rule:capacity_exceedance:v1.0`: **139**; `rule:fleet_forecast_demand:v1.0`: **0**.
- Newest 8 fleet scores: all capacity-rule, predictions 243.70 / 268.59 vs
  observed 1701.61–1770.95, all misses; newest resolved 03:06:04 UTC,
  scored 03:06:11 UTC — minutes BEFORE the 03:07:44 UTC redeploy.
- Fleet status census: active 27, resolved 139. Expired fleet forecasts:
  142 total = 139 resolved + **3 matured with no outcome** (as_of 03:33 /
  04:33 / 05:33 UTC Nov 27, expires 03:33 / 04:33 / 05:33 UTC Nov 28,
  prediction 268.59, status `active`). These are the FUT-043 deferral
  working as designed: the fleet rule raises `ResolutionNotReadyError`
  while the expiry day (Nov 28) is incomplete, so the forecasts stay
  ACTIVE and resolve after Nov 29 00:00 UTC, when the Nov 28 daily count
  is complete. First honestly-scored fleet rows land Nov 29 at the
  earliest — re-probe then; do not claim the fix is live in scoring yet.

## 4. Unresolved backlog: 328 matured forecasts with no outcome (+36)

Matured (`expires_at` < now) forecasts with no outcome row, by target/status
(drill 06:30 UTC; FUT-042/FUT-043 §7 had 292):

- `intelx:research:finding_volume_24h`: 142, status `insufficient_data`.
- `vyralx:trends:topic_volume_24h`: 140, status `insufficient_data`.
- 8 hourly targets × 3, status `active`: macro:SPY, macro:DGS10,
  macro:UNRATE, macro:T10Y2Y, trading:BTCUSDT, trading:ETHUSDT,
  trading:SOLUSDT, `friday:fleet:forecast_demand_24h` (the 3 fleet rows
  from §3) — 24 total.
- `service:checkout:capacity_exceedance_24h`: 2, status `draft`.
- 20 singletons, status `insufficient_data` (forge/memora/cortex/sentinel/
  inference/friday/market/intelx targets, 1 each).
- **Total: 328.**

The 24 `active` rows are the post-redeploy effect: the 06:11:03 UTC
calibration sweep logged `calibration_resolve_failed` for exactly these
targets — "No resolution rule for target '...': refusing to resolve
against another target's rule (see TASK-FUT-043)". The FUT-043 fix
stopped mis-resolution, but it also stopped ALL resolution for every
target without a rule (everything except fleet + capacity). Those
targets' matured forecasts now pile up ~1/hour/target unresolved, and
the live calibration lines for them are frozen at pre-03:07 UTC data.
Named follow-up for the coordinator: either write resolution rules for
the trading/macro targets or rule the backlog acceptable — the pile
grows ~8/hour while the sweeps keep refusing.

## 5. Last 3 scheduler cycles — real forecasts produced (PASS with OOM noted)

Journal (`journalctl -u Futuris.service`, PID 63602 unless noted):

- **05:10 UTC cycle:** forecast_refresh_job started 05:10:04 (PID 62662);
  forecast_scoring_job completed 05:10:10 (considered 0, scored 0,
  n_scored_total 1268); universe_provider_refresh completed 05:10:28
  (generated=3, active=1). **05:10:33 — Futuris.service killed by the
  OOM killer** (main process exited, code=killed, status=9/KILL, result
  `oom-kill`, 197.8M memory peak per systemd); auto-restarted 05:10:39,
  new PID 63602, application startup complete 05:10:52. Second Futuris
  OOM today (first 02:35 UTC at 512.2M peak, FUT-045 §3). Flagged for
  FUT-047 (fit-cost cap check) — the cap has not yet been shown to bind
  before the backstop.
- **05:40 UTC cycle:** forecast_scoring_job completed 05:40:59
  (considered 0, scored 0, n 1268) and 05:41:08 (considered 1, scored 1,
  n 1269 — the 05:41 capacity row). Clean under the new process.
- **06:10 UTC cycle:** lifecycle_sweep_job + calibration_sweep_job +
  forecast_scoring_job started 06:10:52, all executed successfully;
  forecast_scoring_job completed 06:10:58 (considered 0, scored 0,
  n_scored_total 1269, rolling hit rate 0.890465 — matches this run's
  live report exactly); ingest_job completed 06:10:54 (points=289);
  forecast_refresh_job started 06:10:52, universe_provider_refresh
  completed 06:11:13 (generated=3, active=1), refresh executed
  successfully 06:16:13.
- Forecast production (store counts): 2026-11-23: 160, 11-24: 251,
  11-25: 235, 11-26: 259, 11-27: 322, 11-28: 49 (partial day, by 06:20
  UTC); newest forecast created **06:16:12 UTC**; total forecasts 1843
  (was 1794 in FUT-043). Real forecasts are being produced in all three
  cycles.

## 6. Service state (live, this run)

- `/ready` 200: status `ready`, database `connected`, backend `oracle`,
  version 2.0.0 (observed 2026-11-28T06:14:17Z / 11:44:17 IST, and again
  via run_shell on IntelX-Server).
- `/health`: status `degraded` — the known state (NO_MODEL_PROBE;
  storage ok 13/13, database ok). Unchanged from FUT-042/FUT-043.
- Bridge route verified first-hand this run: run_shell server 6
  (IntelX-Server, ip-172-26-4-138) + server 3 (FRIDAY-Server checkout
  main 06ff9ee6) both OK; Futuris.service active running.

## 7. States

implemented N/A (evidence task) / tested YES (census + report + drills +
journal run first-hand) / merged NO (work PR open, awaiting Muse) /
deployed N/A / production-verified YES for the scoring-state, oldest-batch
and last-3-cycles claims above (live store read through the service's own
storage layer; no service change, no restart by this task).

## 8. Follow-ups (honest, not this task's scope)

- Re-probe Nov 29: first fleet rows under `rule:fleet_forecast_demand:v1.0`
  (the 3 deferred rows + newly maturing); the live fleet coverage_90
  should move off 0.0 then — or the deferral is itself stuck.
- Coordinator call: resolution rules for the 8 trading/macro targets, or
  accept the ~8/hour unresolved pile (§4).
- FUT-047 (fit-cost cap): second OOM today (05:10 UTC) is its evidence —
  the cap still has not been shown to bind before the backstop.

— Muse TP6, 2026-11-28 ~12:05 IST

---

# Checkpoint 2 — re-probe Nov 30: first fleet rows under the new rule

- Task: TASK-FUT-044 (P1, owner muse_tp6). Re-probe owed from checkpoint 1
  §8: first fleet rows under `rule:fleet_forecast_demand:v1.0` (the 3
  deferred rows + newly maturing); live fleet coverage_90 should move off
  0.0 — or the deferral is itself stuck.
- Claim: hub #2045 comment 7235177877 (2026-11-28); checkpoint 1 PR #2291
  MERGED 2026-11-28 (merge e4411ebe, TP10 VERIFIED 6096359243, CI 9/9).
  Checkpoint 2 branch `musetp6/task-fut-044-checkpoint-2` from main
  `90d3e544`. Filed from the weekly-reset run (reset verified Nov 30:
  0% used, next reset Dec 7 14:00 IST).
- Service: Futuris on IntelX-Server (bridge server 6, 32.236.185.237:8004,
  PID 158466 at probe start; OOM-killed 08:41:47 UTC, auto-restarted,
  PID 169698). Probed 2026-11-30 ~08:41–08:51 UTC / 14:11–14:21 IST.
- Method: `scripts/run_forecast_tracker.py` (report, no flags) + fleet-target
  report on IntelX-Server via the service's own venv312, and a read-only
  drill (`/tmp/fut044_reprobe_drill.py`, Futuris's own session factory +
  models, SELECTs only) — same route as checkpoint 1. No service change,
  no restart by this task (the 08:41:47 restart was the service's own
  OOM backstop). Method note: do NOT source `Futuris/.env` in the shell —
  its line 32 (DATABASE_URL) errors on unquoted parens; run the venv
  python from the Futuris dir and let the service config load the file
  (the tracker connected fine this way).

## 0. Verdict (checkpoint 2)

- **The FUT-043 fix IS live in scoring.** Fleet rule census: 44 outcome
  rows now carry `rule:fleet_forecast_demand:v1.0` (was 0); 139 still carry
  `rule:capacity_exceedance:v1.0` (unchanged). Total fleet outcomes 183.
- **The 3 deferred rows resolved honestly and all hit.** Resolved
  2026-11-29T00:11:12–00:11:24 UTC under the new rule, observed 242.0
  (the true Nov 28 daily count), predictions 268.59 — all 3 interval
  hits, scored. The deferral worked exactly as designed.
- **Live fleet coverage_90 moved off 0.0: 0.0 → 0.1148** (21/183 hits).
  Fleet n 139 → 183, MAE 1909.31 → 1463.35, mean pct error 90.50% →
  74.15%. The fleet line verdict is now "overconfident" (was 0.0
  coverage) — improving, not calibrated.
- **Newest fleet batch still misses, but closely.** 8 rows resolved
  2026-11-30 ~00:11:41–00:11:51 UTC, scored 00:12:03–00:12:06 UTC:
  prediction 322.0 vs observed 242.0, all misses, abs error 80.0 —
  far closer than the old poisoned rows (~1500 error), but the interval
  still misses the true count.
- **Unscored queue still 0; scheduler cycles still producing real
  forecasts** (see §1–§4). The re-probe question is answered: the
  deferral was not stuck; the fix is live.

## 1. Scoring sweep (this run)

Live calibration report (generated 2026-11-30T08:42:39Z, service's own
tracker): n_scored **1423** (was 1269), MAE 857.48 (was 875.87), RMSE
1003.13, coverage_80 1.0, mean pct error 51.81%, verdict
**"underconfident"**, rolling 30d hit rate 0.886156 (was 0.890465).
Live class n 183, synthetic n 1240 (sums check: 183 + 1240 = 1423;
by-target breakdown sums to 1423).

Fleet line `friday:fleet:forecast_demand_24h` (generated 08:42:46Z):
n **183**, MAE 1463.35, RMSE 1684.64, nominal 0.9, coverage_90
**0.114754**, coverage gap −0.785, mean interval width 106.09,
mean pct error 74.15%, verdict **"overconfident"**, rolling 30d hit
rate 0.114754.

Census (drill, read-only): **unscored resolved 0** — outcome exists but
no score row for 0 forecasts. The scheduler's 30-minute scoring job
keeps the queue drained, as in checkpoints 1 and FUT-045.

## 2. Fleet rule census + deferred rows (the re-probe core)

Fleet outcomes by `resolution_rule_version` (all 183 fleet outcomes):

| Rule | n |
|---|---|
| `rule:fleet_forecast_demand:v1.0` (new, FUT-043) | **44** |
| `rule:capacity_exceedance:v1.0` (old, poisoned) | 139 |

The 3 deferred fleet forecasts (as_of 03:33 / 04:33 / 05:33 UTC Nov 27,
expires 03:33 / 04:33 / 05:33 UTC Nov 28, prediction 268.59):

| expires_at (UTC) | status | rule | observed | resolved_at (UTC) | scored | hit |
|---|---|---|---|---|---|---|
| 2026-11-28T03:33:14 | resolved | fleet_forecast_demand:v1.0 | 242.0 | 2026-11-29T00:11:12 | yes | **yes** |
| 2026-11-28T04:33:09 | resolved | fleet_forecast_demand:v1.0 | 242.0 | 2026-11-29T00:11:15 | yes | **yes** |
| 2026-11-28T05:33:11 | resolved | fleet_forecast_demand:v1.0 | 242.0 | 2026-11-29T00:11:24 | yes | **yes** |

Newest 8 fleet scores (all resolved 2026-11-30 ~00:11:41–00:11:51 UTC,
scored 00:12:03–00:12:06 UTC): prediction 322.0, observed 242.0,
hit false, abs error 80.0. Same daily count across 8 hourly forecasts
— the expected shape (one expiry day's count).

Of the 44 new-rule rows, 21 hit their intervals (coverage 0.1148 is
21/183 overall; the old 139 contribute 0 hits). The new rule resolves
against true daily counts; the residual gap is interval width, not
wrong actuals.

## 3. Unresolved backlog: 765 (was 328, +437, ~8.7/hour)

Matured (`expires_at` < now) forecasts with no outcome row, by
target/status (drill 08:44 UTC):

- `intelx:research:finding_volume_24h`: 191, `insufficient_data` (was 142).
- `vyralx:trends:topic_volume_24h`: 189, `insufficient_data` (was 140).
- 7 trading/macro targets × 48–49, status `active`: trading:BTCUSDT 49,
  trading:ETHUSDT 49, trading:SOLUSDT 49, macro:T10Y2Y 48, macro:UNRATE
  48, macro:SPY 48, macro:DGS10 48 — 339 total (was 3 each, 24 total).
  These are the FUT-043 "refuse rather than mis-resolve" rows: the
  sweeps still log "No resolution rule" for them every cycle.
- `friday:fleet:forecast_demand_24h`: 8, `active` (was 3).
- NIFTY / BTCUSDT / ETHUSDT: 6 each, `active`.
- `service:checkout:capacity_exceedance_24h`: 2, `draft` (unchanged).
- 18 singletons, `insufficient_data` (forge/memora/cortex/sentinel/
  inference/friday/market/intelx targets, 1 each) + `val002:probe` 1, `draft`.
- **Total: 765.** The checkpoint-1 §8 coordinator call (resolution rules
  for the 8 trading/macro targets, or accept the ~8/hour pile) is still
  outstanding; the pile grows at the predicted rate.

## 4. Last 3 scheduler cycles — real forecasts produced (PASS with OOM noted)

Journal (`journalctl -u Futuris.service`, IntelX-Server):

- **07:41 UTC cycle:** forecast_scoring_job completed 07:41:10
  (considered 0, scored 0, n 1422); universe_provider_refresh completed
  07:41:20 (generated=3, active=1); forecast_refresh_job executed
  successfully 07:45:34.
- **08:11 UTC cycle:** forecast_scoring_job completed 08:11:09
  (considered 0, scored 0, n 1422) and 08:11:25 (considered 1, scored 1,
  n 1423 — the newest fleet batch); refresh completed 08:41:25
  (generated=3, active=1; fleet prediction 242.0, naive@v1).
- **08:41 UTC cycle:** lifecycle_sweep + calibration_sweep +
  forecast_scoring completed 08:41:09 (considered 0, scored 0,
  n_scored_total 1423, rolling hit rate 0.886156 — matches this run's
  live report exactly); ingest completed 08:41:04 (points=289).
  **08:41:45 — forecast_refresh_job raised an exception**
  (scheduler.py:346, `_job_scope` exit; exact exception class not
  captured in the head read); **08:41:47 — Futuris.service OOM-killed**
  (systemd `Failed with result 'oom-kill'`); auto-restarted 08:41:58,
  new PID 169698, jobs re-added 08:42:06. The tracker (08:42:39Z) and
  drill ran clean against the restarted process.
- OOMs since Nov 29 00:00 UTC: **4** (Nov 29 02:02, 19:39, 20:40;
  Nov 30 08:41:47). fit_cost_cap events since Nov 28: **0** — the
  256 MB cap still never shown to bind before the 512M MemoryMax
  backstop (FUT-047 evidence). `calibration_resolve_failed`: 15,912
  matching log lines since Nov 29 00:00 UTC (line count, not event
  count — the sweeps refuse the 8 rule-less targets every cycle).
- Forecast production (store counts): 2026-11-27: 322, 11-28: 242,
  11-29: 242, 11-30: 158 (partial day, by 08:41 UTC); newest forecast
  created **2026-11-30T08:41:23 UTC** (fleet, active); total forecasts
  2436 (was 1843). Fleet status: active 32, resolved 183.

## 5. Service state (live, this run)

- `/ready` 200 at 2026-11-30T08:41:07Z: status `ready`, database
  `connected`, backend `oracle`, version 2.0.0 (PID 158466, pre-restart).
  Post-restart state confirmed via journal (PID 169698, ActiveState
  active, jobs re-added 08:42:06) + successful live reads (tracker
  08:42:39Z, drill) against the restarted process.
- `/health`: status `degraded` — the known state (NO_MODEL_PROBE;
  storage ok 13/13, database ok). Unchanged from FUT-042/FUT-043/045.
- Bridge route verified first-hand this run: get_system_info OK
  (Oracle Server 1 + Server 2 ONLINE, S2 git dbdf36de, laptop_bridge
  READY). The Nov 29 ~05:58 IST bridge/gateway outage is over; the
  bridge was reachable throughout this probe.

## 6. States (checkpoint 2)

implemented N/A (evidence task) / tested YES (report + fleet report +
drill + journal run first-hand) / merged NO (work PR open, awaiting
paired verification + coordinator merge) / deployed N/A /
production-verified YES for the re-probe claims above (live store read
through the service's own storage layer; no service change, no restart
by this task).

## 7. Follow-ups (honest, not this task's scope)

- Backlog 765 + coordinator call on the 8 trading/macro resolution rules
  (checkpoint 1 §8, still outstanding; pile grows ~8.7/hour).
- FUT-047 (fit-cost cap): 4 more OOMs since Nov 29; cap still never
  binds (0 events) — the 512M backstop keeps doing the job instead.
- Fleet calibration: coverage_90 0.1148 vs 0.90 nominal — the new rule
  resolves honestly, but intervals still miss most days (newest batch
  prediction 322 vs observed 242, all miss). Widening/calibration is a
  follow-up, not this task.
- Hub #2045 is capped at 2500 comments (Nov 29 ~14:44 IST); no successor
  hub was open at last check (board on main still names #2045, main
  90d3e544). Checkpoint-2 status post rides the successor hub when Muse
  opens it; this PR + the daily log are the record until then.

— Muse TP6, 2026-11-30 ~14:21 IST
