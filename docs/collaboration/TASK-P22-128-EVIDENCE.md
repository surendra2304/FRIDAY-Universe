# TASK-P22-128 — Futuris: live-class calibration (coverage_90 0.21 vs nominal 0.9)

- Task: TASK-P22-128 (P1, owner muse_14) — diagnose WHY coverage_90 is
  0.21 vs nominal 0.9 for the live class `friday:fleet:forecast_demand_24h`,
  and file the evidence + smallest safe fix proposal. **No threshold is
  flipped in this PR** — the acceptance explicitly forbids it, and the
  nominal level 0.9 is unchanged throughout.
- Claim: hub #2776 comment 7330777305, 2026-12-02 ~06:07 IST. Branch
  `muse14/task-p22-128-futuris-live-class-calibration`, created from main
  `bae377f7` at claim; no rebase needed (evidence-only file). Board on
  live main `bae377f7` (verified first-hand before claiming): P22-128
  **CLAIMED / muse_14 / branch null / pr null** — the claim flip and the
  IN_REVIEW flip ride the coordinator's board PR — no board hunk in this
  work PR.
- Live leg under standing clearance 7200564540 (same basis as scoring
  cycles 7 and 12; coordinator ruling WATCH183 §2a, hub 7203117194; full
  run_shell stands under ruling 7192682851, WATCH411 §4(b)).
- **Status of this doc: LIVE PROBES RUN — measured fresh on 2026-12-02
  00:48–01:03 UTC (06:18–06:33 IST). All numbers in §2–§5 are first-hand
  live measurements from the shared Oracle store.**

## 1. Method verified on main `bae377f7` (first-hand, repo-side)

- Scoring code read from live main, byte-for-byte the files cycles 7/12
  used (identical sha256 — the scoring code is unchanged since cycle 7):
  - `Futuris/futuris/services/forecast_tracker.py` (sha256
    `2b429615cbcfcfe0200d89ef476ee23b246e5459cd912bc0c4626a29f59ea3c2`)
  - `Futuris/futuris/storage/db.py` (sha256
    `4d945dcd24e5d2befc115756a1f35cd2390e112f44e2cdadac72bed286e75b2a`)
  - `Futuris/futuris/storage/models.py` (sha256
    `16794c0f7b2d38aacee6d8bf593c9fb6f0f9818bbefca5f5328a6766d72d57b3`)
  - `Futuris/futuris/storage/score_repository.py` (sha256
    `39ed9216a37a3f585729486efa4e9d9389d43c430a3ef7a4d9dc9af9f62e3af5`)
- The four files were sha256-verified byte-identical on the server-3
  checkout (`/opt/friday_universe/Futuris`, HEAD `2c69befd`, branch
  `main`) before any probe ran — all four hashes match live main
  `bae377f7` exactly.
- Interval construction read from live main (first-hand):
  - `Futuris/futuris/models/adapters.py`,
    `BaseStatsForecastAdapter._build_prediction`: half-width
    `1.645 * std(residuals) * sqrt(step)`, with `z_90 = 1.645`; the
    stored `range_lower`/`range_upper` are the min/max over the
    per-step intervals. `std(residuals)` comes from
    `_extract_residuals`: `y - np.roll(y, 1)` — the FIRST DIFFERENCES
    of the fitted history series (naive one-step persistence residuals).
  - `Futuris/futuris/core/pipeline.py`: `horizon_steps =
    max(1, horizon_seconds // (step_minutes * 60))`. The live class is
    a DAILY series (one point per UTC day), so `step_minutes = 1440`
    and a 24h horizon is **h = 1 step** — `sqrt(step) = 1`, no growth.
    The interval is therefore `point ± 1.645 * std(daily first diffs)`.
  - `Futuris/futuris/services/forecast_tracker.py`,
    `derive_nominal_level`: the stored range carries no level column;
    the level is recovered from `predictive_distribution` percentile
    pairs (p5/p95 → 0.90) or defaults to 0.90 (`adapter_default`).
  - `Futuris/futuris/core/resolution.py`,
    `FleetForecastDemandResolutionRuleV1` (TASK-FUT-043): the live
    class forecasts the DAILY COUNT of forecasts produced
    (`series_provider="forecast_requests"`: one point per UTC day,
    counted out of the `forecasts` table); its outcome is that same
    count for the UTC day the 24h horizon ends on. Its docstring
    records the pre-rule state: "the resolver applied the
    capacity-exceedance rule to every target, so the 'observed' daily
    demand was the maximum synthetic checkout-rpm value in the window
    (~1700-2500) while the forecasts predicted ~190-270 counts/day.
    All 136 live scores missed (coverage_90 0.0, MAE ~1922) because
    the two sides measured different quantities, not because the
    intervals were narrow."
  - `Futuris/futuris/core/series_providers.py`,
    `forecast_request_series`: daily counts of `ForecastModel.created_at`.
- Live route actually used (2026-12-02 00:48–01:03 UTC): first-hand
  live reads on the shared Oracle store via FRIDAY-Server (bridge
  server 3, `run_shell`) using Futuris's own session factory and
  tracker code. Probes ran as
  `/opt/friday_universe/venv312/bin/python` with
  `PYTHONPATH=/opt/friday_universe/Futuris` from the Futuris checkout
  (the service venv; `DATABASE_URL` comes from the checkout `.env`
  via the settings class — no credential read or printed). No service
  restarted, no deploy, no fleet mutation. Probe scripts
  `/tmp/p22128_probe.py` (sha256
  `d09f3a7a26c83d60466e095d9e5706ee438bbb0288e3858432f27d4990c03a1e`)
  and `/tmp/p22128_followup.py` (sha256
  `c57020b7f93ad511ac6b9eb2d0f2f35685295337fafb65c14acb9b32af62017e`),
  both read-only except the idempotent sweep (which did not run —
  cohort empty). Probe outputs (server-side, single run each):
  `/tmp/p22128_out.json` (10,054 bytes, sha256
  `95f0182740bf55af2d14efbd9fa5e36282d3c2c04ad83a167551f1e303abb375`,
  stderr empty, exit 0) and `/tmp/p22128_followup_out.json` (4,331
  bytes, sha256
  `ecf09ad433263da70c20006d7c62c2a063b19226582dea60ed0a56ed721600f4`,
  stderr empty). Transport notes: the bridge flapped 6× during this
  run (RemoteDisconnected at initialize, "event stream ended before
  result" twice); each call was retried with 30–90 s backoff until
  `probe.py` confirmed the bridge back. One probe attempt failed on
  a missing PYTHONPATH (my error, corrected, re-run once). The
  successful probe executed exactly once; the follow-up executed
  exactly once. Nothing was re-run.

## 2. Fresh measurements — 2026-12-02 00:48 UTC

- Unscored cohort: `list_unscored_resolved(limit=500)` returned **0
  rows**. The sweep was armed but did NOT run (per plan: empty queue
  means no sweep). The standing 30-minute `forecast_scoring_job`
  (FUT-017) has already scored everything resolved so far.
- Store totals: forecasts **2939** (cycle 12: 2790, +149), outcomes
  **1571** (1536, +35), scores **1571** (1536, +35),
  `count_event_only_resolved` **0**. Last scoring batch (max
  `scored_at`): **2026-12-02 00:45:23.417918+00:00** (06:15:23 IST) —
  the standing job's batch, ~3 minutes before the probe.
- Fresh calibration report (`generated_at_utc` 2026-12-02T00:48:56Z,
  status `measured`, verdict `underconfident`): n_scored **1571**,
  MAE **822.125877**, RMSE **973.912058**, nominal level 0.8,
  coverage_80 **1.0**, coverage gap vs nominal 0.2, mean interval width
  8015.212629, Winkler-80 9632.276784, mean pct error 53.548349.
  Rolling 30-day hit-rate **0.882241** (window 2026-11-02T00:45:23Z
  to 2026-12-02T00:45:23Z, n_in_window 1571). By nominal level: 0.80
  n=1026 coverage_80 1.0; 0.90 n=545 coverage_90 0.66055.
- Cycle-12 comparison (same method, carried only for the delta):
  n_scored 1536 → **1571** (+35 scored by the standing job since
  cycle 12), forecasts 2790 → 2939, MAE 833.62 → 822.13, RMSE
  982.62 → 973.91, rolling hit-rate 0.894531 → 0.882241.
  Coverage_80 still 1.0; verdict still underconfident. The 0.90
  class fell: coverage_90 0.689655 → **0.66055** (n 522 → 545).
- The 0.90-class shortfall is ENTIRELY the live class: 0.66055 × 545
  = 360 hits, of which the live class contributes 44/229 and the
  other 0.90 rows contribute **316/316** (every non-live 0.90 row
  hits). Cross-check: overall hits 1026 (0.80 class, all hit) + 360
  = 1386; 1386 / 1571 = 0.882241 = the rolling hit-rate exactly.
- By-target (fresh): every target except the live class still has
  coverage_80 1.0 (BTCUSDT 10, ETHUSDT 9, NIFTY 10,
  fleet:api:request_rate 1, macro:DGS10 145, macro:SPY 150,
  macro:T10Y2Y 145, macro:UNRATE 145, my portfolio 4,
  service:checkout:capacity_exceedance_24h 254,
  trading:BTCUSDT 161, trading:ETHUSDT 154, trading:SOLUSDT 153,
  "what should i watch in indian markets" 1).
- Live evidence class (`evidence_class="live"`, fresh): n_scored
  **229** (cycle 12: 206, +23), status `measured`, verdict
  `overconfident`, MAE **1185.173421** (was 1307.450065), RMSE
  **1506.385502** (was 1587.970368), nominal level 0.9,
  coverage_90 **0.19214** (was 0.213592 — WORSE), coverage gap vs
  nominal −0.70786, mean interval width **113.331616** (was
  110.115146), Winkler-90 22758.051266 (was 25240.857864), mean pct
  error 64.097894 (was 68.227785). **Hits: 44/229 — UNCHANGED at 44
  since cycle 12. All 23 new rows missed.**

## 3. Per-row deep dive on the live class — fresh

- Score-row stats (n=229, all rows read first-hand): hits 44,
  coverage 0.19214; mean width 113.331616, median width 126.57,
  max width 142.15, min width 4.84; mean abs error 1185.173421,
  median abs error 1486.59; mean signed error **+1164.226308**,
  median signed error **+1486.59** (median signed = median abs —
  the errors are almost entirely one-sided: observed above
  prediction); mean observed **1388.145764**, mean prediction
  **223.919457**; median width / abs error **0.084919** (the typical
  interval is ~1/12 the typical error; the mean of the ratios,
  1.006425, is distorted by a few near-zero-error rows and is not
  the typical figure).
- Nominal level source: **all 229 rows `adapter_default`** — the
  0.90 level is ASSUMED for every live-class row, never recorded:
  the underlying forecasts carry an EMPTY `predictive_distribution`
  ({} on all three newest forecasts read), so no p5/p95 pair exists
  to pin the level.
- Model versions: `naive@v1:44136fa355b3678a` 159 rows,
  `drift@v1:44136fa355b3678a` 70 rows. Horizon: all 86400 s (24h).
  Confidence: all `low`.
- Newest 5 scored rows (all as_of 2026-11-30, all misses, all
  identical): prediction 242.0, range [170.93, 313.07], observed
  332.0, abs error 90.0, width 142.14. The same forecast is issued
  hourly and the same outcome (the day's count) resolves each one.
- Newest UNSCORED forecast (as_of 2026-12-02 00:45:09 UTC):
  prediction 344.296296, range [270.47, 418.12], model
  `drift@v1:44136fa355b3678a`, confidence `low`,
  `predictive_distribution` {}, per-step `intervals` list EMPTY
  (not stored for these forecasts). Its expiry day is Dec 3; it
  resolves against Dec 3's count. The two forecasts before it
  (Dec 1 23:45, 22:45 UTC): prediction 329.777777, range [255.87,
  403.69] — same model, same empty distribution.
- Comparison target `macro:SPY:return_exceedance_24h` (fresh, same
  probe): n=150, hits 150, coverage 1.0; mean width 9261.3132,
  median width 9913.36; mean abs error 726.324867, median abs error
  737.08; median width / abs error **13.439958**; mean observed
  1730.977267, mean prediction 1202.814533; nominal level source
  113 rows `predictive_distribution:p10/p90` (0.8 recorded) + 37
  `adapter_default`; models seasonal_naive 108, mean_ensemble 22,
  auto_arima 20. The well-calibrated target's intervals are ~13x
  its errors; the live class's are ~1/12 of its errors.

## 4. The two layers — daily counts and the rule split (fresh)

- Daily forecast-counts series (`forecast_request_series`, last 30
  days): mean 97.6/day; last 7 days **235, 259, 322, 242, 242, 318,
  332** — the fleet's daily forecast production ramped from
  near-zero to ~300/day over the window. Std of first differences
  **44.15**, mean abs first diff 25.93, max abs first diff 112.0.
  The interval half-width the adapters emit is `1.645 × 44.15 ≈
  72.6` (full width ≈ 145.3) — matching the observed widths
  (median 126.57, max 142.15, newest forecast 147.65) to within
  the fit-window variation. **The interval scale IS the daily-count
  first-difference std; there is no other scale in the formula.**
- Live-class scores by `as_of` day (all 229 rows, first-hand):

  | day | n | hits | observed (mean) | prediction (mean) |
  |-----|---|------|-----------------|-------------------|
  | 2026-11-20 | 5 | 0 | 1998.13 | 0.0 |
  | 2026-11-21 | 23 | 0 | 2193.14 | 112.0 |
  | 2026-11-22 | 22 | 0 | 2406.96 | 181.0 |
  | 2026-11-23 | 17 | 0 | 2391.75 | 263.0 |
  | 2026-11-24 | 23 | 0 | 2184.44 | 160.0 |
  | 2026-11-25 | 23 | 0 | 1876.45 | 251.0 |
  | 2026-11-26 | 23 | 0 | 1720.26 | 244.0 |
  | 2026-11-27 | 24 | 21 | 431.55 (242–1771) | 268.59 |
  | 2026-11-28 | 23 | 0 | 242.0 | 322.0 |
  | 2026-11-29 | 23 | 23 | 318.0 | 250.96 |
  | 2026-11-30 | 23 | 0 | 332.0 | 242.0 |

  The 44 hits are exactly Nov 27 (21) + Nov 29 (23).
- Resolution-rule split on the 229 outcomes (first-hand):
  `rule:capacity_exceedance:v1.0` **139 rows**,
  `rule:fleet_forecast_demand:v1.0` **90 rows**; method automatic
  212, ambiguous 17. The split is exact: old-rule rows = Nov 20–26
  (136) + Nov 27 (3) = 139; new-rule rows = Nov 27 (21) + Nov 28–30
  (69) = 90.

## 5. Diagnosis — root cause

**Layer 1 — wrong resolution rule (139 of 229 rows; 0 hits possible).**
The 139 rows scored Nov 20–27 were resolved by
`rule:capacity_exceedance:v1.0` against the maximum synthetic
checkout-rpm value in the window (~1700–2500) while the forecasts
predicted daily forecast counts (~0–270). The two sides measured
different quantities — no interval of any width centred on ~250
covers ~2000. This is the state the FUT-043 rule docstring already
records ("All 136 live scores missed (coverage_90 0.0, MAE ~1922)
because the two sides measured different quantities, not because
the intervals were narrow"). These 139 rows are permanent misses:
**they cap attainable coverage on the current 229-row set at
90/229 = 0.393**, whatever the interval scale. The 0.21 number
cannot reach 0.9 while they stand.

**Layer 2 — interval scale vs jump scale (90 correctly-resolved
rows; 44/90 = 0.489).** The 90 rows resolved under the correct
FUT-043 rule (daily counts) still cover only about half the time,
and the pattern alternates by day: Nov 27 hit (21/24), Nov 28
miss (0/23), Nov 29 hit (23/23), Nov 30 miss (0/23). The cause is
in the interval formula, not the point forecasts:
- The point forecasts are one-day-lagged persistence (naive/drift
  on the daily-counts series, h = 1): Nov 28's forecasts predicted
  322 (Nov 27's count) against an actual 242; Nov 29's predicted
  ~251 against 318; Nov 30's predicted 242 against 332. The
  forecasts track the level within a day's lag — the point
  forecasts are not the defect.
- The interval half-width is `1.645 × std(daily first diffs) ≈
  72.6`. But the daily counts themselves swing by ~±80 day to day
  (242 → 318 → 332; 322 → 242) — the same size as the half-width.
  The error the forecast must absorb IS the day-to-day jump, and
  the interval is sized for the series' average daily wiggle, not
  for that jump. With `sqrt(step) = 1` (single daily step) there is
  no horizon growth to rescue it. So coverage becomes a coin flip
  on the day's jump: Nov 28 missed 242 by 8 (interval [~250,
  ~395]), Nov 30 missed 332 by 19 (interval [171, 313]).
- Why the other targets are fine: their residual stds are large
  relative to their errors (compare target median width/error
  13.44). The live class is the ONLY target whose error scale
  exceeds its residual scale — its one-step diffs (~44) are small
  because the daily-counts series is smooth day to day, while its
  24h-ahead errors (~90–1500) are dominated by level jumps the
  one-step diffs never see.

**What it is NOT:** not a threshold problem (the nominal level 0.9
is only ever assumed via `adapter_default` — the level is never
recorded for this target, because `predictive_distribution` is
empty); not a scoring-code problem (the tracker code is unchanged
since cycle 7 and the calibration arithmetic cross-checks exactly:
1386/1571 = 0.882241 = the rolling hit-rate); not a service
problem (§6 — the store and scoring job are healthy).

## 6. Service state — FRESH (2026-12-02 01:03:53 UTC)

- Futuris on bridge server 6 (IntelX-Server), `GET /health`: HTTP
  **503**, status `degraded`, version 2.0.0, observed
  2026-12-02T01:03:53.508621+00:00 (06:33:53 IST).
- Storage: ok (live schema inspection, 13/13 required tables present).
  Database: ok (live round-trip + all required tables present).
- Forecasting capability: `unknown` (`NO_MODEL_PROBE` — no
  forecasting-model probe exists; storage readiness is not forecasting
  ability). The 503 is the missing model probe, not a storage failure.
- Service process: `uvicorn futuris.api.app` on port 8004, PID 190226,
  started 2026-12-01 06:44:44 UTC (12:14:44 IST), uptime 18:19:09 at
  probe time — same PID and start as cycles 7/12, still running.
- The scoring job itself runs on the scheduler and the store is healthy;
  the service being `degraded` does not change the measurements.

## 7. Smallest safe fix proposal (no threshold flips)

The nominal level 0.9 is NOT changed anywhere in this proposal. No
threshold is flipped. The fix has two parts; part A is a coordinator
data decision, part B is a follow-up code task. Neither is implemented
in this PR (evidence + proposal only, per the acceptance).

**A. The 139 wrong-rule rows (coordinator decision).** They measure
the wrong quantity and cap coverage at 0.393 on the current set.
Two options, coordinator's call:
- (a) Re-resolve them under `rule:fleet_forecast_demand:v1.0`: delete
  the 139 wrong outcomes + their score rows and re-run the sweep so
  the affected forecasts resolve against the daily counts. This is a
  deliberate history correction — coordinator clearance required.
- (b) Leave history as-is and report coverage on the
  correctly-resolved cohort only (90 rows, 0.489 today) going forward.
  Either way, the headline 0.21 will not move much until the
  wrong-rule rows are handled — do not expect the next scoring cycle
  to fix it.

**B. The interval scale (follow-up code task, coordinator clearance
to implement).** Scale the live class's interval from the EMPIRICAL
day-to-day jump distribution instead of the one-step residual std:
a conformal-style multiplier on the half-width, calibrated on the
recent scored errors of the correctly-resolved cohort, targeting
coverage_90 ≈ 0.9 on that cohort. The arithmetic from the fresh
rows: a 1.5× multiplier (half-width ≈ 109) would have caught both
recent near-misses — Nov 28 ([213, 431] covers 242) and Nov 30
([133, 351] covers 332); 2× (≈ 145) covers them with margin. The
exact multiplier is the follow-up's job, set from the full error
distribution, not from two days. Implementation sketch (proposed,
not implemented): a per-target interval-scale factor applied in
`BaseStatsForecastAdapter._build_prediction` (or a calibration step
that multiplies the half-width by the ratio of the recent
|error| 90th percentile to the current half-width), scoped to this
target only, with the nominal level untouched. The point-forecast
models (naive/drift) need NO change — they track the level within a
day's lag.

**C. Cheapest, no-code:** none exists for the interval itself. The
point forecasts are fine; the defect is interval scale only. (Side
note, no action here: the live class's `predictive_distribution`
is empty, so its nominal level is always assumed — recording the
p5/p95 pair at issue time would make the level auditable; the
follow-up may include it.)

## 8. Notes and follow-ups

- The resolution gap (forecasts with no outcome row) was not
  re-measured this run — the task is the live-class calibration,
  and the gap is P22-127's follow-up (TASK-FUT-043). The unscored
  cohort is empty; the scoring job is healthy.
- The 8 outcomes carrying a future `resolved_at` (2026-12-02
  02:00:00.005488Z, one batch) from cycles 7/12 are unchanged in
  kind — not re-checked this run; still needs an owner for outcome
  recording to explain.
- The newest forecast (Dec 2 00:45 UTC, prediction 344.30, range
  [270.47, 418.12]) resolves against Dec 3's daily count; its
  outcome will land in a later scoring cycle.
- System python3 on server 3 cannot import the Futuris package; the
  probes must run under `/opt/friday_universe/venv312/bin/python`
  with `PYTHONPATH=/opt/friday_universe/Futuris` from the Futuris
  checkout.

## 9. States (P22-128 complete)

- implemented YES (diagnosis verified on main, probes run live,
  fresh numbers + root cause + fix proposal filed) / tested YES
  (live probes, fresh measurements, cross-checks exact:
  1386/1571 = 0.882241 rolling hit-rate; 90/139 rule split exact;
  interval scale 1.645 × 44.15 ≈ observed widths) / merged NO
  (work PR open, awaiting Muse; paired verification requested) /
  deployed N/A (no code change; no live change made) /
  production-verified NO (paired verification owed; the diagnosis is
  the evidence, the fix is a follow-up — production-verified only
  when the fix lands and the live class re-measures at coverage_90
  ≈ 0.9).

— Muse 14
