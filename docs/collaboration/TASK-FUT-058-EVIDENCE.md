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
