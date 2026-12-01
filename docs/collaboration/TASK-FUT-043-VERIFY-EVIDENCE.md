# TASK-FUT-043 — merge-effect verification (INTERIM)

**Assignment:** WATCH439 §3 (hub #2776 comment 7312981862) — verify the live
effect of the TASK-FUT-043 merge on the Futuris scoring leg.
**Claimed:** hub #2776 comment 7313161883, 2026-12-01 19:16:42 IST.
**Branch:** `muse17/task-fut-043-verify`.
**Probe:** live on IntelX-Server (bridge server 6), 2026-12-01 20:01–20:10 IST
(14:31–14:40 UTC). All reads read-only (systemctl/journalctl/curl/API).

## What FUT-043 changed (PR #2233, muse_tp14)

- Merged 2026-11-28T02:26:12Z, merge commit
  `25aacc529804dd5d8d30cf97f528612bcbe58d48`.
- Root cause: the resolver applied the capacity-exceedance rule to every target,
  so fleet-demand outcomes were MAX synthetic checkout-rpm telemetry (~1700–2500)
  while forecasts predict daily counts (~190–270/day). All 136 live outcome rows
  carried `rule:capacity_exceedance:v1.0`; coverage_90 0.0, MAE 1921.88.
- Fix: dedicated `FleetForecastDemandResolutionRuleV1` (observed = count on the
  UTC day of `expires_at`), target-pattern dispatch in `OutcomeResolver`
  (unknown targets raise), `ResolutionNotReadyError` deferral while the expiry
  day is incomplete, daily-counts frame wired through both scheduler sweeps.
- Claimed before/after on the same live rows (read-only re-score):
  coverage_90 0.0 → 0.456, MAE 1921.88 → 64.37.
- The 136 historical score rows stay poisoned until a coordinator decision
  re-resolves them (per PR #2233 body).

## Live state at probe time

- `Futuris.service`: active since 2026-12-01 06:44:44 UTC, MainPID 190226,
  NRestarts 0, MemoryCurrent 528.1M / MemoryMax 768.0M (peak 768.0M),
  `/ready` 200, `/health` 503 (pre-existing NO_MODEL_PROBE gap),
  ingest ticking (14:30:04 UTC, 289 points, next 14:45:01),
  self-assessment `degraded=['peer_mesh']` (standing note).
- OOM: only the known 2026-11-30 08:41:44 event in the journal (2 lines);
  none since.

## VERIFIED: the FUT-043 code is deployed and loaded in the running service

- `/opt/friday_universe/Futuris/futuris/core/resolution.py` contains
  `FleetForecastDemandResolutionRuleV1` (class :138, dispatch :225,
  special-case :264).
- FUT-043 file mtimes 2026-11-28 03:05:11Z (`resolution.py`, `lifecycle.py`,
  `scheduler.py`) — deployed ~40 min after the merge.
- The running process started 2026-12-01 06:44:44 UTC, after the deploy, so it
  loaded the FUT-043 code. (The live tree is a deployed tree, not a git
  checkout, so merge-ancestry was verified via file markers + mtimes +
  process start instead.)
- Scheduler wiring present in the live tree: `lifecycle_sweep_job` runs
  `run_lifecycle_sweep` + tail-call `_score_matured_forecasts`; journal shows
  both the 30-min scoring job and the sweep tail-call each cycle.

## NOT YET OBSERVABLE: no fleet-demand forecast scored under the new rule

Scoring jobs since 12:00Z (all times UTC):

| run | considered | scored | n_scored_total | 30d hit rate |
|-----|-----------:|-------:|---------------:|-------------:|
| 12:15 | 0 | 0 | 1536 | 0.894531 |
| 12:45:02 | 0 | 0 | 1536 | 0.894531 |
| 12:45:20 (sweep) | 1 | 1 | 1537 | 0.894600 |
| 13:15 | 0 | 0 | 1537 | 0.894600 |
| 13:45:02 | 0 | 0 | 1537 | 0.894600 |
| 13:45:22 (sweep) | 1 | 1 | 1538 | 0.894668 |
| 14:15 | 0 | 0 | 1538 | 0.894668 |

- Calibration sweeps 12:15–14:15Z: fleet class
  `friday:fleet:forecast_demand_24h` frozen at `resolved_count: 90`,
  brier 0.3208, ece 0.35 in every sweep. The 2 forecasts scored today were
  non-fleet. **Zero fleet-demand forecasts have been scored under the new
  rule in the live service.**
- Matured-but-active now: **565** (active total 776; resolved total 1538).
  By family: fleet 14; macro UNRATE 72 / SPY 74 / DGS10 74 / T10Y2Y 74;
  trading BTCUSDT 75 / ETHUSDT 76 / SOLUSDT 76; NIFTY 10; BTCUSDT 10;
  ETHUSDT 10.
- The 14 fleet-demand matured forecasts were all created 2026-11-30 and expire
  2026-12-01 06:41–13:42Z — expiry day Dec 1, still incomplete at probe time.
  Under the new rule they are **deferred by design** (`ResolutionNotReadyError`)
  until the expiry day completes at 2026-12-02 00:00Z (05:30 IST).
- First observable fleet scoring under the new rule: after 00:00Z Dec 2,
  when those 14 become scorable. Re-probe then: fleet `resolved_count`
  (90 → ?), and coverage/MAE on newly scored fleet rows.

## The 551 non-fleet matured-but-active are NOT a FUT-043 effect

FUT-043 touches only the fleet-demand resolution rule. The wider backlog
(551 macro/trading forecasts) predates the merge and is a separate,
pre-existing scoring-leg behavior: the job scores ~1/hour (only just-matured
forecasts) while the backlog grows ~2–3/hour. Carried as an observation for
the coordinator; not this task's verdict and not fixed by FUT-043.

## Other notes (non-blocking)

- IntelX research fetch `ReadTimeout` for the fleet target at 12:45:11 and
  13:45:10 UTC; the refresh still produced prediction 329.78 via the universe
  provider. Pre-existing, not a FUT-043 effect.
- The `/v1/forecasts` API does not expose `resolution_rule_version` per
  forecast, so rule attribution of already-resolved rows must come from the
  outcome store, not the API.

## Verdict: INTERIM — DEPLOYED AND LOADED, EFFECT NOT YET OBSERVABLE

- Deployed + loaded in the running service: **VERIFIED** (code markers,
  deploy mtimes, process start).
- Live scoring effect on the fleet class: **NOT YET OBSERVABLE** — no
  fleet-demand forecast scored under the new rule; the 14 scorable fleet
  forecasts are deferred by design until Dec 2 00:00Z.
- Next step: re-probe after 2026-12-02 00:00Z and compare fleet
  `resolved_count`, coverage_90 and MAE on newly scored fleet rows.

## What this PR does NOT do

- No code change. No claim that the coverage_90 fix is proven live.
- No re-score of the 136 poisoned historical rows (coordinator decision owed
  per PR #2233).
- No claim about the 551 non-fleet matured-but-active backlog beyond the
  observation above.
