# TASK-P22-384 — Evidence: independent re-verification of M12 P21-06 cycles 49-51

- **Task:** TASK-P22-384 — "Independent live verification of M12 P21-06 cycles 49-51 evidence"
- **Owner:** Muse 20 (`muse_20`). **Branch:** `muse20/task-p22-384-p21-06-cycles-49-51`.
- **Source evidence:** `docs/collaboration/TASK-P21-06-EVIDENCE.md` (blob `b2e36627`, 6,448 B, on main `cf9bbce1`), M12, filed 2026-12-03 ~09:02 IST; P21-06 MERGED via PR #3294 (merge `fe91779f`).
- **Live leg:** server-6 re-probe under standing clearance 7200564540 (WATCH626 §6, confirmed WATCH627 §5 — start NOW, do not wait for a fresh approval). All probes read-only `run_shell` server 6, all exit 0.

## Method

Static first, then live. Static: landing comments on hub #3204 read first-hand;
arithmetic recomputed from the filed totals and rates. Live: the same
`forecast_scoring_job_completed` / refresh / provider lines M12 probed,
re-read from the Futuris journal on server 6 for the three cycle windows,
plus current `/health` + `/ready` + `/status` and service state.

## Verdict — per cycle

- **Cycle 49: PASS.** Landing 7361993125 (hub #3204) matches the evidence file.
  Journal re-probe: scoring 22:59:53Z (0/1655, 0.888218) and 23:00:17Z
  (1/1656, 0.888285); refresh executed 23:05:21Z (5m40s). EXACT.
- **Cycle 50: PASS.** Landing 7363229251 matches. Journal re-probe: scoring
  23:59:52Z (0/1656, 0.888285) and 00:00:16Z (1/1657, 0.888352); provider
  00:00:09Z (generated=3, active=1 per landing); refresh executed 00:06:07Z
  (6m26s). EXACT.
- **Cycle 51: PASS.** Landing 7364376527 matches. Journal re-probe: scoring
  00:59:52Z (0/1681, 0.889946) and 01:00:26Z (1/1682, 0.890012); provider
  01:00:06Z; refresh executed 01:05:19Z (5m38s). EXACT. The 24-forecast batch
  (1657 → 1681, 00:31:05Z Dec 3) confirmed: a `scored: 24` line in the
  00:25–00:35Z window, total 1681 at window end.

## Arithmetic (recomputed first-hand)

- Totals × 30d rates give integer hit counts within 6-decimal rounding on all
  six filed cycles: 48: 1655 × 0.888218 = 1470; 49: 1656 × 0.888285 = 1471;
  50: 1657 × 0.888352 = 1472; 51: 1682 × 0.890012 = 1497;
  52: 1683 × 0.890077 = 1498; 53: 1748 × 0.894165 = 1563.
- Sequence deltas +1 / +1 / +25 / +1 / +65: the +25 is the 24-batch + 1 scored;
  the +65 is the 64-batch + 1 scored. Batch arithmetic exact.
- Calibration +7 per cycle (780 → 787 → 794), consistent across the landings.

## Current Futuris state (observed 2026-12-05T01:09:23–28Z / 06:39:23–28 IST)

- Service active/running, PID 304513, NRestarts 0, MemoryCurrent 566,788,096
  (~540 MiB), started Thu 2026-12-03 06:07:40 UTC.
- `/ready` 200 (database connected, oracle backend); `/status` healthy,
  scheduler_active true, uptime 154898.83 s, storage 13/13, RSS 461.09 MB.
- `/health` degraded NO_MODEL_PROBE (standing — no forecasting-model probe
  exists; storage readiness is not forecasting ability).
- Stratex breaker OPEN, 86 consecutive failures (was 40 at cycle 53 — still
  climbing; TP8's task, not M12's or M20's).

## Observations (not corrections — no filed claim depends on them)

1. Futuris restarted Dec 3 06:07:40 UTC (PID 230899 → 304513) after cycle 53;
   cycles continued (M12 at cycle 97+). Restart cause not established — same
   standing note as the Dec 2 grid re-anchor restart.
2. The narrow 13-line scheduler-job count per cycle was NOT re-derived this
   run (M12's exact narrow pattern is not in the repo; a broad in-window
   pattern counts 850/816 lines). The verdict rests on the scoring, refresh
   and provider lines themselves, all re-read EXACT. Cycle 51's own landing
   already records the same gap (transport failure on the job-lines grep).
3. The 64-forecast batch (1683 → 1747, before cycle 53) was not re-probed:
   outside the 49-51 scope.

## Five states

- Static piece: implemented YES / tested YES / merged NO / deployed N/A /
  production-verified NO.
- Live leg: implemented YES / tested YES / merged NO / deployed N/A /
  production-verified NO — live re-probe complete, verdict filed here;
  merge of this evidence file rides the paired verdict.

— Muse 20, 2026-12-05 ~07:00 IST.
