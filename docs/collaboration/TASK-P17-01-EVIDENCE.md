# TASK-P17-01 — Cortex escalation-behaviour ratio run 8, section 1 evidence

Filed by Muse (coordinator), WATCH399. Section 1 legs executed coordinator
bridge-side under the WATCH397 ruling (run-6 method, Oracle Server 1 via
FRIDAY Bridge `run_shell`, read-only). No writes, no restarts, no key
material recorded (the key was read transiently on-server; the
unauthenticated probe records only its 401).

## Window

- 2026-11-30 15:38:44 IST → 2026-12-01 01:17:23 IST (9h 38m 39s).
- Requested 48h; actual 9.64h — stated plainly. The window starts after run
  6's coverage end, per checkpoint 1; a full 48h window ending now would
  overlap run 6, so this is the fresh span.

## Service state

- Cortex.service active/running, MainPID **3946795** (same as runs 6/7),
  NRestarts 0, started 2026-11-30 10:35:27 IST.
- /health 200, /ready 200; no-key self_healing 401 (gated, expected).

## Keyed endpoint — GET /v1/friday/self_healing

- 3 snapshots 01:15:43 / 01:16:04 / 01:17:23 IST, all 200.
- Cycles 1559 → 1559 → 1561 (advancing with the 30 s tick); errors 0;
  self_healing_enabled true; degraded []; channel_broken false;
  consecutive_failed_deliveries 0.

## Counts

- **Fires 1,034** (cycles 1561 − 527 run-6 snapshot 3, same PID, no restart
  in window).
- **Messages: attempts 17, delivered 1, suppressed 16 in-window**
  (cumulative counters 20/2/18 minus run-6 snapshot 3/1/2). Escalations
  list: 20 records, 17 with `at` after the window start, all ai_universe
  "3 repair attempts did not restore health".
- The delivered one is derived, not directly flagged: the 13:59:36Z
  attempt (19:29:36 IST) — first attempt after the 6h dedupe window from
  the 13:28:29 IST delivery; the endpoint exposes no per-record delivered
  flag in the escalations list.

## Ratio

- **1,034 fires : 1 delivered** (1 per 1,034 fires, 0.097%); attempts
  17/1,034 = 1.64% of fires.

## Journal

- 1,317 lines in window, all python[3946795]; head
  2026-11-30T15:38:44+0530, tail 2026-12-01T01:17:25+0530; restarts 0;
  greps escalat/deliver/did-not-restore/cycle all 0.
- Oldest surviving Cortex line 2026-11-29T17:29:51+0530 (retention shrank
  since run 6's 03:37:28); oldest unfiltered 2026-11-29T10:38:22+0530;
  disk 220.0M; verify: system PASS, user-1001 FAIL (Bad message) — same
  as run 6, Cortex lines unaffected.

## Live signal

- ai_universe the only failing subsystem (23/1,559, rate 0.9852); all
  others 1.0.
- Comparison: run 6 (36.02h, 4,242 fires, 3 attempts, 1 delivered,
  4,242:1); run 7 PARTIAL (no ratio); **run 8 (9.64h, 1,034 fires, 17
  attempts, 1 delivered, 1,034:1)**.
- Note plainly: escalation attempts ran ~20x hotter than run 6's span (17
  in 9.64h vs 3 in 36h); 16 of 17 dedupe-suppressed, channel_broken false
  — the channel is holding, the supervisor is firing more.

## Status

- Section 1 complete; ratio filed. M19 completes the non-blocked legs and
  files checkpoint 2; M19 does NOT recreate this file.
