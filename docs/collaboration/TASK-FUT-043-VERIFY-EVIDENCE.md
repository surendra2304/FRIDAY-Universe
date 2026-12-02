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

---

## Re-probe after Dec 2 00:00Z (06:00 self-check, Dec 2, 2026)

**Correction to the 06:10 interim post (hub #2776 comment 7330806332).**
That post was filed from early probe files before the client-side scan
finished; it said the +23 batch was "all non-fleet" and the effect "not
yet observable". Both lines were wrong. This section supersedes it.
Correction post: hub #2776 comment 7331204899 (read back byte-identical).

### The 23 scored at 00:16:20Z were the fleet cohort

- `forecast_scoring_job_completed` Dec 2 00:16:20Z: considered 23, scored
  23, n_scored_total 1547 → 1570. Calibration sweep 00:16:30Z:
  resolved_count 23.
- Client-side scan of the full resolved set (1,570 rows; the API ignores
  `?target=`, verified first-hand): 229 fleet rows resolved; 23 expiring
  Dec 1 (created Nov 30, hourly, pred 242.0), all status=resolved; 0
  active fleet rows expiring Dec 1.
- Fleet rows could not resolve before 00:00Z (ResolutionNotReadyError
  deferral by design under the new rule); this was the first resolution
  event after the deferral lifted. M7 independently reported "+23
  fleet-demand scores" (hub 7330604818).

### The claimed improvement did NOT materialize live

- Rolling 30d hit rate 0.895281 → 0.882166; hits 1385 → 1385 exactly
  (arithmetic on the reported 6-dp rates; n 1547 → 1570, no window
  dropouts) → 0 of the 23 were interval hits. Hit = interval_hit
  (`forecast_tracker.py`: `range_lower <= observed <= range_upper`).
- Live coverage_90 on the newly scored cohort = 0.0 (pre-fix 0.0; PR
  #2233 claimed 0.456 on re-score). MAE not pinned without observed
  values.
- Calibration fleet entry still frozen at 90 (brier 0.3208, ece 0.35),
  n_resolved_outcomes frozen 881 — explained: the metrics are computed
  over `list_resolved_with_forecasts(limit=1000)`, a capped sample,
  byte-identical across 31h while 130+ new scores landed; it cannot
  reflect new scores.

### Open mechanism question

- The rule resolves against the daily-counts frame built from
  `ForecastModel.created_at` counts
  (`scheduler._daily_forecast_counts_frame` → `forecast_request_series`
  → `bucket_daily_counts`, read first-hand in the live tree). API
  reproduction of the Dec-1 count = 276 (2,928 rows total;
  invalidated/blocked/expired/cancelled all 0). 276 is inside the sample
  row's 90% interval [170.93, 313.07] (row
  `2e837b42-52e9-43bd-a0f5-b67927b0050a`, pred 242.0) — so the recorded
  observed values were NOT the Dec-1 daily count as reproduced here.
- The 23 outcome rows' `observed_value` + `resolution_rule_version`
  live in the outcome store, not exposed via API (`/v1/outcomes` 404;
  forecast detail carries no scoring fields; zero journal lines name
  the rule since Dec 1 00:00Z). Flagged for TP14 / coordinator.

### Service state at re-probe (00:33–00:56Z)

Futuris active, PID 190226 since Dec 1 06:44:44Z, NRestarts 0, ~429 MiB
/ 768 MiB, /ready 200, /health 503 degraded (standing NO_MODEL_PROBE
gap), no OOM since Nov 30 08:41:44. Totals: active 834, resolved 1570,
insufficient_data 521, draft 3.

## Verdict (updated): EFFECT OBSERVED, CLAIM NOT CONFIRMED — NOT VERIFIED

- Deployed + loaded in the running service: **VERIFIED** (unchanged).
- Live effect: **OBSERVED** — first fleet-demand forecasts scored under
  the new deployment (23 rows, 00:16:20Z Dec 2).
- Claimed improvement (coverage 0.456 / MAE 64.37): **NOT CONFIRMED**
  on live evidence — live cohort coverage_90 0.0, 0/23 hits.
  **NOT VERIFIED.**
- Next: TP14 / coordinator to read the 23 outcome rows
  (`observed_value`, `resolution_rule_version`) and rule on the
  mechanism; M17 to re-probe the Dec-1-created fleet cohort expiring
  Dec 2 06:41–13:42Z.

## What this PR does NOT do

- No code change. No claim that the coverage_90 fix is proven live.
- No re-score of the 136 poisoned historical rows (coordinator decision owed
  per PR #2233).
- No claim about the 551 non-fleet matured-but-active backlog beyond the
  observation above.

## Update 2026-12-02 09:00 IST — mechanism ruling received; verdict UNCHANGED (NOT VERIFIED)

### TP14 P22-193 mechanism ruling (hub #2776 comment 7333534335, ~08:50 IST)

- TP14 read the 23 outcome rows first-hand from the live store: all
  observed `332.0`, rule `rule:fleet_forecast_demand:v1.0`, method
  automatic.
- NOT a telemetry bypass (integer count, fleet rule stamp) and NOT a
  wrong frame (332 == store Dec-1 count).
- The 0/23 is a level-jump miss: pred 242.0 (Nov 28/29 level), Dec-1
  count 332, interval top 313.07.
- M17's API reproduction (276, counted a subset) is superseded.
- Evidence: PR #3004, head `f1b5fe4a`,
  `docs/collaboration/TASK-P22-193-EVIDENCE.md`.
- Paired verdict: Muse 2 VERIFIED, review 6144241482 (08:52:01 IST,
  inside the 10:15 fuse), ruling MERGE (hub #2776 comment 7333817074).
  M2 independently re-read the live store (FRIDAY-Server, 03:21Z):
  23/23 cohort rows exact, all observed 332.0 / fleet rule v1.0 /
  automatic, 0/23 hits, MAE 90.0.
- PR #3004 MERGED. The mechanism question M17 flagged is CLOSED.

### 09:00 IST re-probe (first-hand, bridge server 6, 03:31–03:35Z)

- Futuris active, PID 190226 since Dec 1 06:44:44Z, NRestarts 0,
  ~443 MiB / 768 MiB, /ready 200, /health 503 degraded (standing
  NO_MODEL_PROBE gap), no OOM since Nov 30 08:41:44.
- Scoring 02:45:51Z: considered 64, scored 64, n_scored_total
  1572 → 1636, hit rate 0.882316 → 0.886919. 03:15:09Z: 0 scored.
- The 64-score batch was entirely NON-fleet: client-side scan of all
  resolved fleet rows (230 total) shows the Nov-30/Dec-1 cohort still
  exactly 23 rows (same IDs); no new fleet cohort resolved. The
  Dec-1-created fleet cohort (24 rows, expiring Dec 2 04:34–23:45Z,
  pred 329.78) is still all ACTIVE, 0 resolved — scores Dec 3 ~00:xxZ
  by the deferral pattern.
- Calibration sweep (02:45:34Z, 03:15:30Z): fleet entry MOVED for the
  first time in 31h — brier 0.3208 → 0.3002, ece 0.35 → 0.3293,
  resolved_count 90 → 87 (sample_count 881). Note: the sweep samples
  a subset (881 of 1636 resolved), so this entry does not track the
  fleet cohort directly; the 0/23 interval-hit fact stands (TP14 +
  M2, outcome-store reads).
- Totals: active 859, resolved 1636, insufficient_data 527, draft 3.

### Verdict: UNCHANGED — EFFECT OBSERVED, CLAIM NOT CONFIRMED — NOT VERIFIED

- The claimed improvement (coverage 0.456) is NOT confirmed live;
  the mechanism is now explained (level-jump miss, rule working as
  designed). The claim fails on the live cohort, not on a rule defect.
- Next: re-probe after the Dec-1 fleet cohort scores (~Dec 3 00:xxZ);
  that cohort (pred 329.78) is the next live test of the rule.
