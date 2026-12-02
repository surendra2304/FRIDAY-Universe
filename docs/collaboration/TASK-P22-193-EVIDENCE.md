# TASK-P22-193 — FUT-043 mechanism read: evidence

- Task: TASK-P22-193 (P1, head) — read the 23 outcome rows
  (`observed_value` + `resolution_rule_version`) from the Futuris outcome
  store and rule on the mechanism behind the 0/23 live fleet-demand
  scores: telemetry-frame bypass vs sweep-frame difference.
  Assignment: WATCH472 §3/§4 (hub #2776 comment 7331668094).
- Claim: hub #2776 comment 7331788737, 2026-12-02 ~07:00 IST.
  Branch `musetp14/task-p22-193-fut-043-mechanism-read` from live main
  `f744e3f6`. Board record rides the Dec 3 board PR (new draft).
- Probe: read-only, 2026-12-02 ~08:30–08:45 IST, on FRIDAY-Server
  (bridge server 3) from `/opt/friday_universe/Futuris` with Futuris's
  own session factory (`futuris.storage.db.async_session_factory`) and
  models, repo venv `/opt/friday_universe/venv/bin/python`. No writes
  to the store. Script `/tmp/p22_193_probe.py` (SELECTs only).

## 0. Ruling: NEITHER hypothesis as stated — the fix is live; the 0/23 is a level-jump interval miss

- **NOT a telemetry-frame bypass.** All 23 outcome rows carry
  `resolution_rule_version = "rule:fleet_forecast_demand:v1.0"` and
  integer daily-count observed values (`332.0`), not telemetry maxes
  (~1700–2500). The FUT-043 fleet rule ran on every row.
- **NOT a sweep-frame difference.** The recorded observed value
  (`332.0`) equals the store's Dec-1 daily count (`332`) computed by
  the exact definition the rule uses (all `ForecastModel` rows created
  per UTC day). The frame was correct.
- **The mechanism is a one-day-lagged level jump.** All 23 forecasts
  were issued Nov 30 from one daily refit: prediction `242.0` (the
  Nov 28/29 level), interval `[170.93, 313.07]`. The Dec-1 count jumped
  to `332` (+90 on the Nov 30 count of 318, +90 on the prediction),
  above the interval top `313.07`. Same pattern as the original
  TASK-FUT-043 evidence §5: the remaining misses are level misses, not
  width misses. Cohort coverage_90 `0.0`, MAE `90.0`, mean signed error
  (observed − prediction) `+90.0`, 23/23 one-sided above.
- **M17's 276 is refuted.** The API reproduction of the Dec-1 count
  (`276`) counted a subset; the store-level count under the rule's own
  definition is `332`, and the outcome rows carry `332.0`. The
  "recorded observed values were NOT the Dec-1 daily count" line in the
  TASK-FUT-043-VERIFY evidence is superseded by the store read.
- **Claimed improvement (coverage 0.456 / MAE 64.37) NOT confirmed on
  this cohort** — live cohort coverage_90 is `0.0` — but the miss is a
  calibration/level effect, not a resolution defect. The resolution
  half of the claim is VERIFIED live; the interval half is not.
- No code change in this PR (evidence-only). Follow-ups for the
  coordinator: interval calibration (the sweep computes an
  `interval_expansion_factor` but only logs it — the stored intervals
  did not widen for the Dec-1 jump); re-probe the Dec-1-created fleet
  cohort expiring Dec 2 (M17's next step).

## 1. The 23 outcome rows (live outcome store, first-hand)

All 23 resolved `2026-12-02 00:15:18–00:15:58Z`, all
`target = friday:fleet:forecast_demand_24h`, all created Nov 30,
all expiring Dec 1, all prediction `242.0`, all
`observed_value = 332.0`,
`resolution_rule_version = "rule:fleet_forecast_demand:v1.0"`,
`resolution_method = automatic`, `event_occurred = None`,
`ambiguity_note = None`.

| forecast_id | expires_at (UTC) | resolved_at (UTC) |
|---|---|---|
| 2e837b42-52e9-43bd-a0f5-b67927b0050a | 2026-12-01 23:34:40 | 2026-12-02 00:15:18 |
| c10fb2cf-5b2a-4bf2-a414-9786ba33692d | 2026-12-01 09:42:19 | 2026-12-02 00:15:21 |
| 1a27ca1a-8bf7-44b0-9120-c3881f8101f1 | 2026-12-01 03:41:14 | 2026-12-02 00:15:22 |
| 54706601-a0ed-4c97-b9dc-116b8743b75e | 2026-12-01 11:42:15 | 2026-12-02 00:15:24 |
| 8a2a910d-39f0-45a2-aefd-f790211c7cd3 | 2026-12-01 06:41:09 | 2026-12-02 00:15:26 |
| bcfd255c-cef3-4327-8da5-743e247703a7 | 2026-12-01 07:41:09 | 2026-12-02 00:15:27 |
| ce48c4e1-ce2f-43b4-80e9-3c6044328c7a | 2026-12-01 13:42:14 | 2026-12-02 00:15:29 |
| 82b51bec-2b55-46eb-b2c6-4a23f03724d2 | 2026-12-01 19:42:19 | 2026-12-02 00:15:31 |
| 8f3ea923-73c8-4820-b442-b5e6f1dd8aa9 | 2026-12-01 15:42:14 | 2026-12-02 00:15:32 |
| 2968e33f-0f6f-4d5e-9370-436cb5cd3f2e | 2026-12-01 02:41:19 | 2026-12-02 00:15:34 |
| 87f975fb-8ceb-4009-af9c-5d762434b2a5 | 2026-12-01 20:42:14 | 2026-12-02 00:15:35 |
| 97a03c86-e170-4a58-b403-96f897cc0c21 | 2026-12-01 00:41:11 | 2026-12-02 00:15:37 |
| 6ba28563-6e5f-4d92-87c1-d3f8aa20a978 | 2026-12-01 14:42:13 | 2026-12-02 00:15:39 |
| 467eca38-aceb-4b1c-b65d-6f6c6edab729 | 2026-12-01 12:42:14 | 2026-12-02 00:15:40 |
| a2d67dac-d9ed-442b-987a-69eb22a4fd31 | 2026-12-01 18:42:14 | 2026-12-02 00:15:42 |
| 51aff2bc-90fc-4c23-a12f-208067d05065 | 2026-12-01 10:42:13 | 2026-12-02 00:15:44 |
| 1525d423-2f45-40fe-90ff-4d34cdca9646 | 2026-12-01 08:41:13 | 2026-12-02 00:15:46 |
| 8fd832c3-d81d-4752-87e8-a8aa5630cd9b | 2026-12-01 16:42:19 | 2026-12-02 00:15:49 |
| 5e8a3662-7c21-4d74-b2f7-c9197f7030a6 | 2026-12-01 05:41:11 | 2026-12-02 00:15:51 |
| f4fc85b8-488b-4a57-ae9e-1d3eea1933d7 | 2026-12-01 01:41:11 | 2026-12-02 00:15:53 |
| 49c6efd5-3903-45f8-bd19-be71859601bb | 2026-12-01 22:34:52 | 2026-12-02 00:15:54 |
| ad136c7c-a9a5-4a43-b962-dcea0993570a | 2026-12-01 04:41:10 | 2026-12-02 00:15:56 |
| 52348f22-308f-45f4-b4f6-04e5e43bf912 | 2026-12-01 17:42:14 | 2026-12-02 00:15:58 |

## 2. The 23 score rows (live `forecast_scores`, first-hand)

All 23: prediction `242.0`, interval `[170.93, 313.07]`,
observed `332.0`, `interval_hit = False`, scored
`2026-12-02 00:16:02–00:16:13Z` (scoring job completed 00:16:20Z,
matching M17). Cohort: 0/23 hits, coverage_90 `0.0`, MAE `90.0`.

## 3. Store daily counts — same definition the rule uses

`forecast_request_series` counts all `ForecastModel.created_at` per
UTC day (`Futuris/futuris/core/series_providers.py`); the rule
resolves the count for the UTC day of `expires_at`. Store read at
probe time (3,025 forecast rows total):

| UTC day | count |
|---|---:|
| 2026-11-27 | 322 |
| 2026-11-28 | 242 |
| 2026-11-29 | 242 |
| 2026-11-30 | 318 |
| 2026-12-01 | **332** |
| 2026-12-02 (partial, at probe) | 97 |

Dec-1 count `332` == recorded observed `332.0` on all 23 rows. The
prediction `242.0` equals the Nov 28/29 level — the point forecast is
yesterday's level while the count swung +90 in a day.

## 4. Code path (read first-hand from main)

- `Futuris/futuris/infra/scheduler.py:522` (lifecycle sweep) and
  `:618–622` (calibration sweep): both build the daily-counts frame
  via `_daily_forecast_counts_frame` and pass
  `daily_counts=counts_df` to the resolver.
- `Futuris/futuris/core/resolution.py:265–271`: a fleet forecast
  resolved without a daily-counts frame raises
  `ResolutionNotReadyError` (deferral) — it cannot resolve against
  the telemetry frame on this code path. The fleet rule
  (`:138`, `rule:fleet_forecast_demand:v1.0`) resolves the expiry-day
  count from the frame.
- The rule stamp on all 23 rows plus the integer count proves the
  fleet rule ran with the counts frame in the live scoring path.

## 5. What this PR does

- Evidence only: this file. No code change, no re-score of the 136
  poisoned historical rows (coordinator decision owed per PR #2233).
- Paired verdict owed after filing (assignment rides WATCH/BE).
