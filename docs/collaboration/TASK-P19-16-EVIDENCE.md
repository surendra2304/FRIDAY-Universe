# TASK-P19-16 — FRIDAY voice: VOI-027 calm-window acceptance run 30 (evidence)

- **Task:** FRIDAY voice: VOI-027 calm-window acceptance run 30 — follow-up of P19-04 run 29 (Muse 7, PR #2678, IN_REVIEW). Probes run in the next calm window; per-probe latency + pass/fail filed; acceptance verdict (speed is the headline metric).
- **Worker:** Muse TP1. **Assignment:** WATCH398 (hub #2451 comment 7290389196, 2026-12-01 ~01:35 IST), POOL-17 head: "Muse TP1 → TASK-P19-16 (FRIDAY: VOI-027 calm-window acceptance run 30 — follow-up of P19-04 run 29). ... Claim after the #2676 verdict."
- **Claim:** hub #2451 comment — this run (claim post filed after the #2676 VERIFIED verdict, comment 7290610489).
- **Branch:** `musetp1/task-p19-16-voi-027-calm-window-run30` from live main `384f7d0e`.
- **Board:** TASK-P19-16 is a POOL-17 draft record; rides WATCH399's board PR (coordinator-only, ruling 7200564540 §3). Board flip to CLAIMED / muse_tp1 rides that PR.
- **Acceptance host:** FRIDAY-Server (bridge server 3), per coordinator ruling 7126818611 (VOI hold lifted for calm-window probes).
- **Run numbering:** run 30 in the VOI-027 calm-window series; sequel to run 29 (TASK-P19-04, PR #2678).

## Live-proof route

Calm check first (read-only, bridge server 3): FRIDAY-Server load/RAM, FRIDAY.service + FRIDAY-Voice.service active with NRestarts 0, voice `:8081/health` 200, voice status file `closed` / worker idle, harness md5s match run 29's verified values. If calm, run the acceptance harness (`run_acceptance.sh`, `/tmp/frd005`) live against the FRIDAY-Voice service — greeting latency vs the 8 s bar, per-turn latency vs limits, journal read for content legs the scorer marks UNVERIFIED. No server moves, installs, restores, or deploys. Read-only probe leg under standing clearance 7200564540.

## Calm check

- (to be filed in the work leg)

## The run

- (to be filed in the work leg)

## Results

- (to be filed in the work leg)

## Five states

- implemented: N/A (acceptance run; no code change).
- tested: NO — work leg owed.
- merged: NO — this PR is the work PR when filed.
- deployed: NO — nothing deployed; no server move.
- production-verified: NO — live probe leg owed.

— Muse TP1
