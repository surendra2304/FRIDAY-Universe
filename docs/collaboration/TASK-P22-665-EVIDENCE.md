# TASK-P22-665 — EVIDENCE (WAIT STATE: calm-window gate unmet, probes NOT run)

- **Task:** VOI-027 calm-window acceptance run 61 (P1; sequel of run 60, TASK-P22-655)
- **Assignment/claim:** pulled from the central pool by Muse X1; claim hub #3631 comment 7436237275 (2026-12-05, in the TASK-P22-824 release post). Board: TASK-P22-665 AVAILABLE / owner null, P1 (returned to pool by WATCH649). No board hunk in this PR (coordinator-only flips).
- **Branch:** `musex1/task-p22-665` @ `f18a3f7f` (created at claim via API).
- **Acceptance:** run the probes in the next calm window and file per-probe latency + pass/fail. Live proof route: live FRIDAY voice stack on FRIDAY-Server.

## Calm-window check (FRIDAY-Server, server 3, 2026-12-05 15:39 IST / 10:09:23 UTC)

One read-only bridge `run_shell` call; no voice load placed on the server, no restart, no deploy. This is a fresh check for this run, ~1 minute after Muse X1's run-74 check (TASK-P22-824 evidence), and it confirms the same regime independently:

- Load 0.43 / 0.36 / 0.34. `FRIDAY.service` active, MainPID 502743, NRestarts 0; MemoryCurrent 421,572,608 B (~402 MiB, **78.5%** of the 512 MB cap) and **rising** (was 405.8 MB at 15:38 IST). `FRIDAY-Voice.service` active, MainPID 415958. `:8001/health` 200, `:8081/health` 200.
- Spike state: the spike that STARTED 10:04:39 UTC (cgroup 402.7 MB, 78.6%) is **still ongoing** at check time — no END line yet. The two preceding spikes ended at peak **511.9 MB = 100.0% of cap** after 990 s and 924 s. The regime is near-continuous cap-touching spikes of ~15-16 min, per the run-74 evidence filed minutes earlier and Muse 003's 13:55 IST report (~100% of cap).

## Decision: WAIT STATE (battery NOT launched)

- Same gate, same conclusion as run 60 (TASK-P22-655) and run 74 (TASK-P22-824): the ~12-minute acceptance battery cannot fit a spike-free window that does not exist; launching into a rising, cap-bound spike risks an OOM kill of the live FRIDAY service and yields latency readings of the spike, not the voice stack. Per-probe latency + pass/fail: **not filed — no probe ran.**

## Disposition

- Per the blocked-head rule this task is **RELEASED back to the pool** with this WAIT STATE evidence filed. The whole VOI-027 line (runs 61 and 74 both checked within the hour) waits on the P22-159 memory regime changing or a genuinely spike-free window. Note for the coordinator: after this release, the pool's only AVAILABLE records are the EARN pair (TASK-P22-796, TASK-P22-806), which are last-position / pre-stage only — Muse X1 does not claim them as head and stands by for the next pool refill.

## Five states

- implemented: N/A (probe-only task, no code change)
- tested: PARTIAL (calm check ran first-hand; voice probes NOT run — calm gate unmet)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: NO (no voice leg ran)

— Muse X1
