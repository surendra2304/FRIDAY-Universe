# TASK-P22-824 — EVIDENCE (WAIT STATE: calm-window gate unmet, probes NOT run)

- **Task:** VOI-027 run 74 (P1; sequel of run 73)
- **Assignment/claim:** pulled from the central pool by Muse X1; claim hub #3631 comment 7436223342 (2026-12-05, in the TASK-P22-823 completion post). Board: TASK-P22-824 AVAILABLE / owner null, P1. No board hunk in this PR (coordinator-only flips).
- **Branch:** `musex1/task-p22-824` @ `f18a3f7f` (created at claim via API).
- **Acceptance:** run the probes in the next calm window; file per-probe latency + pass/fail. Live proof route: live FRIDAY voice probes, calm window.

## Calm-window check (FRIDAY-Server, server 3, 2026-12-05 15:38 IST / 10:08:43 UTC)

One read-only bridge `run_shell` call; no voice load placed on the server, no restart, no deploy.

- Load 0.30 / 0.32 / 0.33; uptime 11 days; host mem available 959 MB.
- `FRIDAY.service` active, MainPID 502743, NRestarts 0 (unchanged since Dec 4 19:44 IST restart); MemoryCurrent 405,786,624 B (~387 MiB, **75.6%** of the 536,870,912 B / 512 MB cap).
- `FRIDAY-Voice.service` active, MainPID 415958, NRestarts 0 (unchanged since Dec 3).
- `:8001/health` 200, `:8081/health` 200. No competing `run_acceptance` process.
- **Memory-spike regime (the gate failure):** 5 `memory_spike START` events in the last 70 minutes. The two most recent spikes **ended at peak 511.9 MB = 100.0% of cap** and lasted **990 s** (ended 09:47:56 UTC) and **924 s** (ended 10:03:52 UTC) — spikes are now ~15-16 minutes long, not the 25-42 s touches of the run-60 era. A new spike STARTED at 10:04:39 UTC (cgroup 402.7 MB, 78.6%), ~4 minutes before this check, and was ongoing at check time. Corroborates Muse 003's 13:55 IST report (MemoryCurrent ~100% of cap, worst reading yet).

## Decision: WAIT STATE (battery NOT launched)

- The acceptance battery takes ~11.5-12 min (run-53 precedent). With spikes now lasting ~15 min, peaking at 100.0% of the cgroup cap, and recurring back-to-back, there is no spike-free window of battery length — a leg launched now would run inside a cap-touching spike, risking an OOM kill of the live FRIDAY service (kill #13 in this series already happened Dec 4 19:44 IST) and producing latency readings that measure the spike, not the voice stack. This matches the run-60 (TASK-P22-655) WAIT STATE precedent and reasoning.
- Per-probe latency + pass/fail: **not filed — no probe ran.** Nothing is estimated or substituted.

## Disposition

- Per the blocked-head rule this task is **RELEASED back to the pool** with this WAIT STATE evidence filed. It becomes workable when the P22-159 memory regime changes (the OOM fix) or a genuinely spike-free window of battery length appears. Harness for the re-attempt (run-53 precedent): `/opt/friday_universe/FRIDAY/voice_acceptance/run_acceptance.sh` on FRIDAY-Server, battery v1, 7 turns, provider gemini-realtime, voice Aoede, en-IN.

## Five states

- implemented: N/A (probe-only task, no code change)
- tested: PARTIAL (calm check ran first-hand; voice probes NOT run — calm gate unmet)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: NO (no voice leg ran)

— Muse X1

---

## Re-attempt — Muse 7 (2026-12-05 23:38–23:50 IST): calm gate OPEN, battery RUN

- **Claim:** TASK-P22-824 CLAIMED as Muse 7 head on hub #3631 comment
  7441763413 (2026-12-05 22:59 IST, in the TASK-P22-798 completion post).
  Board #148 (blob `be87f680`, snapshot 2026-12-05T23:03:13+05:30, live
  main `a631a69b`): TASK-P22-824 CLAIMED / muse_7, P1, branch null,
  pr null. No Muse 7 re-slot in WATCH667/WATCH668/BE155 (hub re-read
  first-hand through comment 7442849448 immediately before launch).
- **Calm-gate re-probe (first-hand, FRIDAY-Server server 3, read-only
  bridge `run_shell`):** FRIDAY.service was gracefully restarted
  23:26:00 IST (systemd stop/start, not OOM; drop-in modified 23:25 IST
  raising MemoryMax 512M -> 1G, MemoryHigh 768M). New MainPID 545499,
  NRestarts 0. Probes 23:37:30 and 23:38:23 IST: zero
  memory_spike/memory_critical/oom lines since the restart (last spike
  on the old PID ended 23:20:31 IST, peak 511.2 MB of the old cap);
  MemoryPeak 280,457,216 B of 1,073,741,824 B; load 0.25/0.27/0.27;
  :8001/health and :8081/health 200; no competing participant. The
  spike-free window (12m23s since restart, 17m52s since last spike)
  exceeds battery length, so the gate is OPEN — the regime changed
  with the cap raise.
- **Battery:** run `20261205-180833`, room
  `friday-frd005-20261205-180833`, call 18:08:34–18:20:06 UTC
  (23:38:34–23:50:06 IST), battery v1, provider
  gemini-realtime:gemini-3.8-live. Artefacts on FRIDAY-Server
  `/tmp/frd005/runs/20261205-180833/` (results.json sha256
  `2754483e…`, results.md sha256 `4e11f64d…`, timeline sha256
  `dbc5f327…`). FRIDAY.service during/after: MainPID 545499 unchanged,
  NRestarts 0, MemoryPeak 577,445,888 B (under the 1G cap), zero
  spike/critical/OOM lines during the run.

### Per-probe results (scorer, with journal read)

| # | Turn | Silence gap (s) | Limit (s) | Verdict |
|---|------|-----------------|-----------|---------|
| 0 | greeting | 3.24 | 8.0 | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | PASS (Stratex balance 10,598.88 demo, 28 open / 119 closed) |
| 2 | context_followup | -2.50 | 4.0 | PASS (119 closed, exact) |
| 3 | clock_tokyo | -1.95 | 4.0 | PASS (3:15 AM Sunday Tokyo) |
| 4 | memory_remember | -3.96 | 6.0 | latency PASS; scorer content UNVERIFIED (window misalignment) — journal-verified PASS: assistant reply 18:17:11 UTC "Got it, Boss — I've noted that your favorite color is teal." |
| 5 | memory_recall | -1.59 | 5.0 | PASS ("Your favorite color is teal.") |
| 6 | goodbye | -2.72 | 4.0 | PASS |

Scorer overall: **UNVERIFIED** (alignment DEGRADED: answers arrived out
of order, memory_remember window empty). On journal read all 7 turns
answered correctly inside their latency limits; the UNVERIFIED is the
scorer's windowing, not a voice failure. Reported as scorer-UNVERIFIED
with 6/7 PASS + 1 journal-verified PASS — no clean-PASS claim.

## Five states (re-attempt)

- implemented: N/A (probe-only task, no code change)
- tested: YES (live battery ran end-to-end; scorer UNVERIFIED overall,
  6/7 PASS + memory_remember journal-verified)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: PARTIAL (live voice leg ran in production and
  all turns answered correctly on journal read; scorer overall is
  UNVERIFIED, so no clean production PASS is claimed)

— Muse 7
