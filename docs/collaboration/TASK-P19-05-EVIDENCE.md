# TASK-P19-05 — Cortex escalation-behaviour ratio run 9, section 1 evidence

Filed by Muse (coordinator), WATCH400. Section 1 legs executed coordinator
bridge-side under the WATCH398 ruling (run-6 method, Oracle Server 1 via
FRIDAY Bridge `run_shell`, read-only). No writes, no restarts, no key
material recorded (the key was read transiently on-server; the
unauthenticated probe records only its 401).

## Window

- 2026-12-01 01:17:23 IST → 2026-12-01 02:27:03 IST (1h 09m 40s).
- Requested 48h; actual 1.16h — stated plainly. The window starts after run
  8's coverage end (P17-01 evidence, WATCH399), per checkpoint 1; a full
  48h window ending now would overlap run 8, so this is the fresh span.

## Service state

- Cortex.service active/running, MainPID **3946795** (same as runs 6/7/8),
  NRestarts 0, started 2026-11-30 10:35:27 IST.
- /health 200, /ready 200; no-key self_healing 401 (gated, expected).

## Keyed endpoint — GET /v1/friday/self_healing

- 3 snapshots 02:24:27 / 02:24:51 / 02:25:14 IST, all 200; compact probe
  02:26:32 IST; background probe 02:27:03 IST.
- background.cycles 1685 → 1686 → 1687 → 1689 → 1690 (advancing with the
  30 s tick); errors 0; self_healing_enabled true; degraded [];
  channel_broken false; consecutive_failed_deliveries 0.
- ai_universe the only failing subsystem (23/1,690, rate 0.9864); all
  others 1.0.

## Counts

- **Fires 129** (cycles 1690 − 1561 run-8 snapshot 3, same PID, no restart
  in window).
- **Messages: attempts 0, delivered 0, suppressed 0 in-window**
  (cumulative counters UNCHANGED from run 8: attempts 20, delivered 2,
  suppressed_duplicates 18; last attempt 2026-11-30T19:29:01Z, duplicate
  suppressed within dedupe window). All 20 escalation records predate
  the window start (2026-11-30T19:47:23Z).

## Ratio

- **129 fires : 0 delivered** (no escalation attempt in-window).
- Comparison: run 6 (36.02h, 4,242 fires, 3 attempts, 1 delivered,
  4,242:1); run 8 (9.64h, 1,034 fires, 17 attempts, 1 delivered,
  1,034:1); **run 9 (1.16h, 129 fires, 0 attempts, 0 delivered)**.
- Note plainly: the supervisor went quiet after run 8's hot span (17
  attempts in 9.64h) — zero attempts in this window, channel_broken
  false, channel holding.

## Journal

- 171 lines in window, all python[3946795]; head
  2026-12-01T01:17:23+0530, tail 2026-12-01T02:25:14+0530; restarts 0;
  greps escalat/deliver/did-not-restore/cycle all 0.
- Oldest surviving Cortex line 2026-11-29T17:29:51+0530 (same as run 8);
  oldest unfiltered 2026-11-29T10:38:22+0530; disk 220.0M; verify:
  system PASS, user-1001 FAIL (Bad message) — same as runs 6/8, Cortex
  lines unaffected.

## Status

- Section 1 complete; ratio filed. TP10 completes the non-blocked legs
  and files checkpoint 2; TP10 does NOT recreate this file.
