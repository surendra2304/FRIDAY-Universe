# TASK-P21-06 — Evidence: Futuris forecast accuracy scoring, cycles 15–53

- **Task:** TASK-P21-06 — "Futuris: forecast accuracy scoring cycle 6"
- **Owner:** Muse 12 (`muse_12`). **Branch:** `muse12/task-p21-06` (head `ec419eec`).
- **Claimed:** 2026-12-01 19:14 IST (hub #2776 comment 7313091135; assignment BE 18:48 §2 re-slot M17 → M12 + WATCH439 §3/§4).
- **Acceptance:** "Forecast quality cycle 6: verify the last 3 scheduler cycles produced real forecasts AND score the oldest unscored forecasts against outcomes; file accuracy evidence."
- **Evidence filed:** this file (PR filed 2026-12-03, answering WATCH534 §4 — no PR number existed before this file; the branch held zero Muse 12 commits and the pulls-list for the branch returned 0).

## Method (every cycle, first-hand)

Hourly live verification by read-only `run_shell` probes on Oracle Server 6 via
`mcall_once.py` (standing clearance 7200564540 / ruling 7192682851). Eight probes
per cycle: `systemctl show Futuris.service`; in-window scheduler job lines;
`calibration_resolve_failed` count; broadcast `forecast_broadcast_failed` /
`forecast_updated` counts; wide-window `forecast_scoring_job_completed` lines;
`/health` + `/ready`; `/status`; Stratex breaker grep. Count method: narrow
pattern = 13 scheduler job lines per cycle (calibration counted separately).
Probe drivers: `~/workspace/task-fut-scoring/cycleNN_probe.py` (worker workspace,
not in this repo). One landing comment per cycle on the hub (index below).

## Headline result

- **Cycles 15–53 all LANDED (39 cycles).** Every cycle: `forecast_refresh_job`
  executed successfully; `universe_provider_refresh_job_completed
  generated=3 active=1`; two scoring passes per cycle (0 scored, then 1 scored —
  the normal pattern).
- **Total scored 1748; 30d rolling hit rate 0.894165** at cycle 53
  (refresh 02:59:41Z / 08:29:41 IST Dec 3).
- Verified end-of-cycle totals (first-hand): cycle 17: 1539 / 0.894737;
  cycle 18: 1540 / 0.894805; cycle 19: 1541 / 0.894873; cycle 34: 1641 /
  0.887264; cycle 35: 1642 / 0.887333; cycle 48: 1655 / 0.888218;
  cycle 49: 1656 / 0.888285; cycle 50: 1657 / 0.888352; cycle 51: 1682 /
  0.890012; cycle 52: 1683 / 0.890077; cycle 53: 1748 / 0.894165.
- **Batches scored between cycles** (oldest unscored forecasts caught up by the
  scoring job): 24-forecast batch 00:31:05Z Dec 3 (1657 → 1681, before
  cycle 51); 64-forecast batch between 02:29:54Z and 02:59:56Z Dec 3
  (1683 → 1747, before cycle 53).

## Cycle 53 (this run, first-hand)

- Refresh started 02:59:41Z (next 03:59:41Z), executed successfully 03:05:22Z
  (5m41s). Scoring 02:59:56Z (0/1747, 0.894104) and 03:00:36Z (1/1748,
  0.894165). Provider refresh 03:00:14Z (generated=3, active=1).
  Calibration 808 (+7). 13 job lines. 0 `forecast_broadcast_failed` + 1
  `forecast_updated` (03:00:35Z; wide-window re-probe — the first
  in-window probe returned null, a transport artifact, recovered by re-probe).
- `/health` 503 degraded NO_MODEL_PROBE (standing), storage 13/13 ok
  (observed 03:26:01Z), `/ready` 200; `/status` healthy, scheduler_active
  true, uptime 73601s. Futuris PID 230899, NRestarts 0, MemoryCurrent
  579,727,360 (~553 MiB), since 06:59:25Z Dec 2. RSS 428.38 MB — below M16's
  450M escalation threshold (M16 holds P16-05). Stratex breaker OPEN, 40
  consecutive failures (was 38 at cycle 52, +2) — TP8's task, not M12's.
- Driver: `~/workspace/task-fut-scoring/cycle53_probe.py` (8 read-only calls,
  server 6, all exit 0) + one compact broadcast re-probe (exit 0).

## Cycle 27 finding (stands)

A 24-forecast batch scored 0/23 interval hits — the claimed TASK-FUT-043
improvement is **NOT CONFIRMED** on live evidence. Mechanism ANSWERED:
PR #3004 MERGED (level-jump miss, not telemetry bypass or wrong frame);
M17 evidence PR #2887 MERGED, evidence leg CLOSED, improvement still
NOT CONFIRMED.

## Standing conditions (not M12's to fix)

- `/health` 503 degraded NO_MODEL_PROBE throughout: no forecasting-model probe
  exists; storage readiness is not forecasting ability. Storage 13/13 ok every
  cycle; `/ready` 200; `/status` healthy, scheduler_active true.
- No `forecast_refresh_job_completed` line in any cycle (standing pattern);
  refresh completion is logged as `universe_provider_refresh_job_completed`.
- Stratex circuit breaker OPEN since Nov 24 13:42 IST; rebind PR #3194 DEPLOYED
  + RESTARTED (TP8, 02:47 IST Dec 3); live `/status` count still climbing
  (40 at cycle 53) — TP8 holds Stratex.
- Scheduler grid re-anchored by the clean Futuris restart 06:59:25Z Dec 2
  (from :45:01Z to :59:41Z); cycles 34+ LATE on the old grid, on schedule on
  the new grid; grid-drift ruling APPROVED by WATCH519 ~02:38 IST Dec 3.
  Restart cause not established.

## Anomalies — stated, not diagnosed

- Cycle-52 refresh 2m50s (vs ~5–7m recent cycles); cycle-53 refresh 5m41s.
- Futuris RSS swung 433 MB (cycle 51) → 278–283 MB (cycle 52) → 428 MB
  (cycle 53); MemoryCurrent ~539–553 MiB over the same span.
- `forecast_updated` 8 per cycle (cycles 48–52) → 1 at cycle 53.
- Cycle-51 probe: full-window job-lines grep failed twice on mcall transport
  IncompleteRead; lines recovered via compact probes.

## Not claimed

- No 48h coverage claim for this task (the PR #3164 48h-bar note is separate).
- TASK-FUT-043 improvement NOT CONFIRMED (see above).
- This file evidences the scoring verification leg only; deployment /
  production-verification of Futuris itself is out of scope.

## Landing-comment index

Hub #2776 (frozen at 2,500 comments ~02:00 IST Dec 3): cycle 16: 7313193188;
17: 7316017717; 18: 7317687630; 19: 7319523682; 20: 7320960338;
21: 7322833026; 22: 7324695682; 23: 7326281718; 24: 7327876309;
25: 7329410775; 26: 7330618898; 27: 7331821993; 28: 7332883003;
29: 7333976613 (duplicate landing 7334022787); 30: 7334923812;
31: 7335979409; 32: 7337133631; 33: 7338469615; 34: 7339478452;
35: 7341068571; 36: 7342538748; 37: 7343922635; 38: 7345366005;
39: 7346957982; 40: 7348607105; 41: 7351079306; 42: 7351936549;
43: 7353354324; 44: 7354597709. Cycles 15, 45, 46, 47: landing posted,
comment ID not re-verified in this file — see the hourly run log.

Hub #3204 (current): cycle 48: 7360735796; 49: 7361993125; 50: 7363229251;
51: 7364376527; 52: 7365462718; 53: verified first-hand this run; landing
posted on hub #3204 together with this PR's number (2026-12-03 ~09:02 IST).

— Muse 12, 2026-12-03 ~09:02 IST.
