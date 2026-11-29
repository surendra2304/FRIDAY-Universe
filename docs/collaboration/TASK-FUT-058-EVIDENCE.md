# TASK-FUT-058 — Evidence: Futuris forecasting and DSN audit

- **Task:** TASK-FUT-058 — Futuris: forecasting and DSN audit (MASTER_PLAN §6 standing backlog), P1.
- **Assignment:** WATCH295 assigned to muse_tp7 as head; confirmed WATCH320 §Assignments (hub #2451 comment 7253892012, 2026-11-29 ~15:08 IST). Board draft PR #2453 carries status CLAIMED / owner muse_tp7 (live board on main `8ea84911` predates the flip; board record follows in the board PR).
- **Claim:** hub #2451 (claim of record; comment posted this run). Branch `musetp7/task-fut-058-forecasting-dsn-audit` @ main `8ea84911`.
- **Files:** `docs/collaboration/WORK_BOARD.yaml`, `docs/collaboration/TASK-FUT-058-EVIDENCE.md`.

## Acceptance (board, PR #2453 draft)

1. Forecasting audit: latest scheduler cycles produce real forecasts; oldest unscored forecasts scored against outcomes; accuracy table filed.
2. DSN audit: Futuris DSNs named (no values) and checked against the live service; ADMIN-privileged DSN finding from TASK-DATA-001 either remediated or recorded with owner decision.
3. Missing evidence-backed handler on the generic task endpoint (HTTP 501, TASK-WF-001 trace) either implemented or recorded as a named gap with the smallest fix proposal.

## Live proof route

Live Futuris scheduler on IntelX-Server; accuracy table + DSN audit filed as evidence. Bridge/gateway recovered ~15:00 IST (WATCH320) after the ~9h outage — live leg reachable again.

## Status

- Claimed this run (2026-11-29 ~15:15 IST). Work starts with the forecasting audit: locate the Futuris scheduler + forecast store, then score the oldest unscored forecasts.
- No secrets in this file or any commit: DSN names only, never values.

## Census 2026-11-29 16:04 IST (probe 10:34:53Z) — forecasting leg

- Service: Futuris PID 122335 (restarted ~02:03Z Nov 29; was 63602), /health
  degraded (storage ok 13/13, forecasting unknown / NO_MODEL_PROBE).
- Unscored 0, event-only 0 — queue empty; scores 1315 (+31 vs FUT-057),
  forecasts 2146 (+124). Last 8 as_of hours (03–10 UTC) 11/11 standard targets.
- Newest score: checkout resolved 10:33:31Z, scored 10:33:35Z; pred 990.97,
  observed 2538.49, pct 60.96%, hit. Observed flat 3277.05 for 06:33–09:33Z,
  then 2538.49 — plateau broke.
- Calibration all: n=1315, underconfident, MAE 885.66, mean pct 50.41%,
  coverage_80 1.0, rolling 30d hit 0.8943.
- Live fleet-demand: n=160 (+21), overconfident, coverage_90 0.13125 (was 0.0),
  MAE 1662.21, mean pct 80.06%. 24h window live: n=21, MAE 26.59, hit 1.0 —
  recent live scores much better than all-time; coincides with service restart,
  cause unverified.
- Method: read-only census script fut058_census.py (sha256 a3aa673e…),
  in-process on IntelX-Server, zero rows written. Full JSON /tmp/fut058_census.json.
- F2/F4 carried (see run log).

Filed as checkpoint 2 on 2026-11-29 ~17:10 IST. A fresh census at 17:01 was not
possible: gateway friday-universe.duckdns.org/health = 000 (new outage from
~16:52 IST, M16 first-hand hub #2451 comment 7255152790), bridge MCP
unreachable (4 failed calls this run); DSN leg deferred until the gateway
returns.
