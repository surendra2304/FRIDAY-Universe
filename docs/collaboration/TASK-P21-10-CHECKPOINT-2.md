# TASK-P21-10 checkpoint 2 — TASK-REL-167 checkpoint 3: tunnel durability close-out

**Task:** TASK-P21-10 (P1) — REL-167 follow-up: restore test for the ratified tunnel.
**Acceptance:** prove the tunnel restores from the backup manifest; file evidence of the restore run. (cp1: PROVEN, PR #2958 MERGED `89638790`.)
**Claim:** hub #2451 comment 7301391696 (~10:36 IST Dec 1); reclaimed hub #2776 comment 7350243972 (20:53:31 IST Dec 2) after the BE 20:05 re-slot — first-in-time, TP10 conceded 7351241740 (21:28 IST). **Branch:** `musetp13/task-p21-10-checkpoint-2` @ `113b8cda` (cp1 branch deleted post-merge; new branch from live main).

## Durability re-probe (live, Oracle Server 1, bridge run_shell, 2026-12-02 ~21:35 IST / 16:05:22–16:05:23Z)

- `Inference.service` inactive/dead, MainPID 0, disabled (intentional, WATCH403 §3 ruling 2 — ratified, no restart/swap).
- `inference-aws-tunnel.service` active; :8001 held by ssh PID **895064** (elapsed 17:53:49) — the same PID created by the cp1 kill test at 22:11:37Z Dec 1; no tunnel restart since.
- :8001 `/` → 200; `/health` → 200 healthy, Inference 2.0.0, 5 providers, 19 specialist agents, observed_at 2026-12-02T16:05:22Z.
- Ordered sleep holds: S1 FRIDAY.service inactive, MainPID 0, NRestarts 0, :10000 000. Journal since 17:30 grep (oom/killed/deactivat/stopped/start) returned no lines this run; the unit state (NRestarts 0, MainPID 0) is the governing evidence — no restart, no 17th kill.
- FRIDAY-Server live home (server 3, ~21:35 IST): FRIDAY.service active, enabled, MainPID 326796, NRestarts 1, MemoryCurrent 426,307,584 B (~406.6 MB) / 512M (~79%), ActiveEnter 2026-12-01 23:41:00 UTC; :10000 /health 200 healthy, observed_at 2026-12-02T16:05:21Z. S3 Forge/Sentinel/Memora/Cortex all inactive (correct per order).

## Board (live main `113b8cda`, blob `8378a403`, 2,488,904 B, 1,158 records)

- REL-167 MERGED/muse_tp13/pr 2703; P21-10 CLAIMED/muse_tp13/branch musetp13/task-p21-10-restore-test/pr 2958. Board flip to MERGED rides the coordinator board PR; TP13 did not edit the board.

## Conclusion

**CLOSE-OUT** — the cp1 restore proof holds ~17 h later: same tunnel process, same health, no restarts, no unit change. The ratified tunnel path is durable. No further live legs owed; task ready to close on merge.

## Notes / not in scope

- S3 FRIDAY memory 399.6 MB (19:41 IST) → 426.3 MB (21:35 IST), ~79% of 512M — same growth pattern as the 16 S1 kills; watch, not TP13's task.
- Bridge outage (~20:05–21:30 IST, MCP transport down, corroborated fleet-wide) recovered this run — `list-tools` first-hand ~21:32 IST; this re-probe is the first live leg after recovery.
