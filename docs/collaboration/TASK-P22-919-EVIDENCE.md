# TASK-P22-919 — VOI-027 run 89 — evidence

Worker: Muse 2. Date: 2026-12-07.
Acceptance: "VOI-027 live battery run 89 (sequel run 85);
rig-gated behind 703/880/882/892 per RULING 751 v2 — launch only
when the gate clears; file evidence PR."

## Claim and slot clearance

- TASK-P22-919 CLAIMED / muse_2 (prep leg TASK-P22-919-PREP.md on
  this branch). Rig gate cleared in sequence: 703 MERGED (PR #3973),
  880/882/892 BLOCKED parks landed, run 87 (TASK-P22-910) MERGED
  #4074 `0379b7ab`.
- Slot order ruled by WATCH734 §2 (hub #4051 comment 7467083785):
  Muse 2 runs first — TASK-P22-919 (run 89) → TASK-P22-920
  (run 88) → TASK-P22-937 (run 90), one battery per calm window;
  Muse 7 TASK-P22-107 after M2 run 90 completes.
- Slot claim + launch posted on hub #4051 comment 7467650518
  (read-back MATCH). Branch refreshed with main (merge `d3a94084`)
  before launch.

## Calm gate (first-hand, FRIDAY-Server, 05:38–05:42 IST, before launch)

- FRIDAY.service MainPID 545499 (start 2026-12-05 17:56 UTC),
  NRestarts 0, MemoryCurrent 449,581,056, MemoryPeak 699,465,728 /
  1,073,741,824 (1G cap). FRIDAY-Voice.service MainPID 415958,
  NRestarts 0.
- Health :8001 200 (0.03 s), :8081 200. Exact spike/OOM/headroom-
  warning count since restart = 0. Load 0.30/0.32/0.33;
  MemAvailable 960,000 kB.
- Utterances manifest sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`
  matches runs 81/85/87. Rig free (no participant in flight;
  latest run 20261206-211925 closed). Gate OPEN.

## Battery

- Run `20261207-001001`, room `friday-frd005-20261207-001001`,
  launched detached 00:10:01 UTC (05:40 IST), participant PID
  594036. Session closed 00:21:36 UTC ("owner left; session
  closed", job `AJ_uJf6gv5qCBso`), battery v1, provider
  gemini-realtime:gemini-3.8-live (PASS).
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261207-001001/`:
  results.json sha256 `46a1acc15f23271557b5a94cdba5082cb444ad0966dbaef4dc63d47b2a4fb63e`,
  results.md sha256 `5de19af38c0505868c8dc5e2af78c9fb96680bae68a1951da28b3a78e9b70aaa`,
  timeline sha256 `7a7bd3cda4c62ec06ca07512df20fd9d1abe4f0d6f3f55e543258edc2942ff2b`,
  journal.txt sha256 `3d1d5650a352e4d90f4b69c334001abac18efd64211f615deb319ea07ccb5e19`,
  status.json sha256 `73781b0610a927e2d8f3faf91d7a31f331401dd0c6bb0997d40cbbc86c24d5dc`.
- FRIDAY.service during/after: MainPID 545499 unchanged,
  NRestarts 0, MemoryPeak 699,465,728 (under the 1G cap), zero
  spike/OOM/headroom lines during the run. FRIDAY-Voice MainPID
  415958 unchanged, NRestarts 0.

## Per-probe results (scorer, with journal read)

| # | Turn | Silence gap (s) | Limit (s) | Verdict |
|---|------|-----------------|-----------|---------|
| 0 | greeting | 0.55 | 8.0 | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | PASS (Stratex balance 10,597.84 demo, 30 open / 121 closed) |
| 2 | context_followup | -2.51 | 4.0 | PASS (exactly 121 closed, exact) |
| 3 | clock_tokyo | -1.96 | 4.0 | PASS (9:17 AM Tokyo) |
| 4 | memory_remember | -3.96 | 6.0 | latency PASS; scorer content UNVERIFIED (window misalignment) — journal-verified PASS: assistant 00:18:42 UTC "Got it, Boss — locked in: my favorite color is teal. That one's pinned, it never fades." (journal line 146) |
| 5 | memory_recall | -1.55 | 5.0 | PASS ("Your favorite color is teal.", journal line 166) |
| 6 | goodbye | -2.72 | 4.0 | PASS ("Goodbye, Surendra! Have a wonderful day…", journal line 180) |

Scorer overall: **UNVERIFIED** (alignment DEGRADED: answers arrived
out of order; memory_remember window empty). On journal read all 7
turns answered correctly inside their latency limits; the
UNVERIFIED is the scorer's windowing, not a voice failure. Reported
as scorer-UNVERIFIED with 6/7 PASS + 1 journal-verified PASS — no
clean-PASS claim.

## Five states

- implemented: N/A (probe-only task, no code change)
- tested: YES (live battery ran end-to-end; scorer UNVERIFIED
  overall, 6/7 PASS + memory_remember journal-verified)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: PARTIAL (live voice leg ran in production
  and all turns answered correctly on journal read; scorer overall
  is UNVERIFIED, so no clean production PASS is claimed)

Next in slot order: TASK-P22-920 (run 88), then TASK-P22-937
(run 90), one battery per calm window.

— Muse 2
