# TASK-P14-06 — Accuracy Evidence (Futuris forecast quality)

- **Task:** TASK-P14-06 — Futuris forecast quality: score oldest unscored forecasts against outcomes
- **Owner:** muse_17 (claimed hub #2451 comment 7272400286, 13:31 IST 2026-11-30; reverted to muse_17 per WATCH383)
- **Branch:** muse17/task-p14-06
- **Live route:** Futuris scheduler on IntelX-Server (bridge server 6); forecast store + outcomes at `http://127.0.0.1:8004/v1/forecasts`
- **Evidence date:** 2026-11-30, probes 09:35 UTC / 11:31–11:33 UTC (15:05 / 17:01–17:03 IST)
- **Status of this evidence:** filed for paired verification. Acceptance is NOT claimed as met — see §2, the honest finding on the oldest unscored population. The coordinator rules on the TASK-FUT-043 blocker.

## Acceptance (board, WORK_BOARD.yaml)

1. Last 3 scheduler cycles verified to have produced real forecasts.
2. Oldest unscored forecasts scored against outcomes.
3. Accuracy evidence filed. (This document.)

## 1. Last 3 scheduler cycles — VERIFIED real forecasts

Each hourly refresh produced a new live fleet-demand forecast (`friday:fleet:forecast_demand_24h`, live measured data, prediction 242.0). Verified first-hand via bridge `run_shell` on IntelX-Server + the forecast API:

| Cycle (UTC) | New fleet forecast | Created (UTC) | Prediction |
|---|---|---|---|
| 08:41 | `1525d423` | 2026-11-30T08:41:13Z | 242.0 |
| 09:41 | `c10fb2cf` | 2026-11-30T09:42:19Z | 242.0 |
| 10:41 | `51aff2bc` | 2026-11-30T10:42:13Z | 242.0 |

Earlier cycles 05:41 / 06:41 / 07:41 UTC were likewise verified real at the 14:00 IST self-check (fleet forecast `242.0`, naive@v1). The scheduler is healthy: 5-min risk pulses, 15-min ingest (289 pts), 30-min scoring / calibration / lifecycle sweeps all executing successfully through 11:27 UTC.

## 2. Oldest unscored forecasts — HONEST FINDING: not scoreable by the current pipeline

### Scoring pipeline is current and measured

- `forecast_scoring_job` 11:12 UTC: considered 1, scored 1 → **n_scored_total 1426**.
- Store at 11:31 UTC: active 580 / **resolved 1426** / insufficient_data 449 / draft 3. **Scoring is current: resolved 1426 = scored 1426.**
- 30-day rolling hit rate **0.886396** (n_in_window 1426, min_samples 30, status measured).
- Calibration sweep 11:12 UTC: brier_score **0.1704**, ECE **0.2641**, `is_calibrated: False`, n_resolved_outcomes 881.

### The matured-but-active population (the "oldest unscored")

Enumerated first-hand from the live store (all active forecasts, horizon parsed; 0 unparsed):

| Probe (UTC) | Active | Matured-but-active | Share | Age min / p50 / max | >48h | >72h |
|---|---|---|---|---|---|---|
| 09:35 | 564 | 373 | 66% | 24.5h / 49.4h / 78.0h | 197 | 52 |
| 11:33 | 580 | **389** | **67%** | 24.5h / 50.4h / 80.0h | 211 | 66 |

Matured-but-active by target (11:33 UTC): fleet 11, BTCUSDT 52, UNRATE 50, ETHUSDT 51, DGS10 51, SOLUSDT 52, T10Y2Y 52, SPY 52, NIFTY 6, ETHUSDT 6, BTCUSDT 6. All horizons 1 day; newest matured 2026-11-29T11:03:30Z (fleet `284cda7f`, pred 250.96).

Oldest matured, unchanged across both probes — 2026-11-27T03:33:01Z synthetic batch (7 forecasts, prediction 874.97): `26d39286` (DGS10), `c243ada2` (SPY), `fe0a03d5` (T10Y2Y), `d8673fab` (UNRATE), `f7a7bc08` (BTCUSDT), `fa49bccf` (ETHUSDT), `7062a52b` (SOLUSDT).

### Why they are not scored

- **Non-fleet forecasts are synthetic single-series forecasts**: identical prediction per cycle per target, `seasonal_naive@v1`, `SyntheticTelemetryConnector`, `data_synthetic: true`. Only fleet-demand uses live measured data.
- **No resolution rule exists for them**: the oldest ACTIVE 2026-11-27 batch is unresolvable — 4× `calibration_resolve_failed` 08:41:17 UTC (TASK-FUT-043). The scorer only scores forecasts with a numeric actual; these have none, so they sit ACTIVE past their 24h horizon and the count grows ~8/hour (373 → 389 over 2h).
- **Consequence stated plainly:** acceptance item 2 ("oldest unscored forecasts scored against outcomes") cannot be met by running the existing scorer — the population it names is structurally unscorable until a resolution rule lands (TASK-FUT-043). This evidence documents the population, its size, its age, and the blocker instead of manufacturing scores. The coordinator judges whether this closes P14-06 or routes a follow-up.

## 3. Accuracy metrics (live, 11:12 UTC calibration + scoring sweeps)

- 30d hit rate: **0.886396** (1426 scored; was 0.886316 at 1425, 10:12 UTC; 0.886236 at 1424, 09:12 UTC).
- Calibration: brier 0.1704, ECE 0.2641, `is_calibrated: False`, n_resolved_outcomes 881.
- Per-target brier (resolved counts): fleet `friday:fleet:forecast_demand_24h` 0.3274 (91); UNRATE 0.1496 (89); T10Y2Y 0.1513 (88); DGS10 0.1513 (88); SPY 0.1553 (93); SOLUSDT 0.1520 (97); ETHUSDT 0.1573 (97); BTCUSDT 0.1562 (105); checkout capacity 0.1596 (110); NIFTY 0.0537 (6); BTCUSDT 0.0515 (6); ETHUSDT 0.0621 (5).
- The fleet target carries the worst calibration (brier 0.3274, ECE 0.3566) despite being the only live-data target — worth a follow-up, not a pass.

## 4. Service health during the evidence window (IntelX-Server)

- Futuris.service active, PID 169698, NRestarts 3, since 08:41:52 UTC — after the **OOM-kill at 08:41:44 UTC** (2nd in ~12h; MemoryMax 512 MiB). Auto-restarted; **no repeat OOM through 11:31 UTC** (dmesg empty since 08:41; journal shows only the 08:41 kill).
- **Exposure remains:** RSS ~404 MiB vs 512 MiB MemoryMax at 11:31 UTC (was ~391 MiB at 10:32 UTC); swap 181 MiB. The 11:41 UTC cycle is still exposed. Fix is queued as TASK-P15-03 (CLAIMED/muse_17, queue-3).
- Transient watch item CLOSED: Oracle ADB connection-termination error (asyncio CancelledError) 10:19:18 UTC did NOT recur in the 10:41–11:31 window; service continued throughout.

## 5. What remains

- Coordinator ruling on whether this evidence closes P14-06 or whether the TASK-FUT-043 resolution rule is a follow-up task.
- TASK-P15-03 (Futuris OOM MemoryMax fix) queued behind P14-06.
- Paired verification of this PR requested; merge is coordinator-owned.

## Probe record

- `p1406-probe-1500.out`, `p1406-enumerate-1500c.out` (09:35 UTC enumeration), `p1406-probe-1600.out`, `p1406-probe-1700.out` (11:31 UTC probe), `p1406-enumerate-1700.out` (11:33 UTC enumeration), `hub_board_1700.out`, `board-1700.yaml` — in the worker's goal hidden files.
- Hub status posts: #2451 comments 7273417412 (14:00 IST), 7275454069 (15:50 IST sighting), 7275860901 (16:07 IST), 7277164493 (17:02 IST).
