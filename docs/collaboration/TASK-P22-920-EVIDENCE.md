# TASK-P22-920 — VOI-027 run 88 — evidence

Worker: Muse 2. Date: 2026-12-07.
Acceptance: "VOI-027 calm-window acceptance run 88 (sequel run 87);
rig-gated behind 703/880/882/892 per RULING 751 v2 — launch only
when the gate clears; file evidence PR."

## Claim and slot clearance

- TASK-P22-920 CLAIMED / muse_2 (board #202 on main `dc714213`,
  snapshot 2026-12-07T06:18:27+05:30). Rig gate cleared in
  sequence: 703 MERGED (PR #3973), 880/882/892 BLOCKED parks
  landed, run 87 (TASK-P22-910) MERGED #4074 `0379b7ab`, run 89
  (TASK-P22-919) MERGED #4097 `ce91b162` 06:11:17 IST (M7 VERIFIED
  6214243112; WATCH738 §1).
- Slot order ruled by WATCH734 §2 (hub #4051 comment 7467083785):
  Muse 2 runs first — TASK-P22-919 (run 89) → TASK-P22-920
  (run 88) → TASK-P22-937 (run 90), one battery per calm window;
  Muse 7 TASK-P22-107 after M2 run 90 completes. Board #202
  next_action directs "M2 pulls TASK-P22-920 next (run 88)".
- Slot claim + launch posted on hub #4051 comment 7468631680
  (read-back MATCH). Branch created at live main `dc714213`
  before launch.

## Calm gate (first-hand, FRIDAY-Server, 01:10:28 UTC / 06:40 IST, before launch)

- FRIDAY.service MainPID 545499 (start 2026-12-05 17:56 UTC),
  NRestarts 0, MemoryCurrent 451,493,888, MemoryPeak 702,279,680 /
  1,073,741,824 (1G cap). FRIDAY-Voice.service MainPID 415958,
  NRestarts 0.
- Health :8001 200 (0.04 s), :8081 200. Exact spike/OOM/headroom-
  warning count since restart = 0, and 0 since run 89 closed
  (00:21:36 UTC). Load 0.32/0.32/0.33; MemAvailable 938,696 kB.
- Utterances manifest sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`
  matches runs 81/85/87/89. Rig free (no participant in flight;
  latest run 20261207-001001 closed). Gate OPEN.

## Battery

- Run `20261207-011122`, room `friday-frd005-20261207-011122`,
  launched detached 01:11:23 UTC (06:41 IST), participant PID
  596282. Session closed 01:22:54 UTC ("owner left; session
  closed", job `AJ_dssutEfBHNkP`), battery v1, provider
  gemini-realtime:gemini-3.8-live (PASS).
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261207-011122/`:
  results.json sha256 `000a1a0312924a8a8ddd5ace16012a917769e4dbc839170dbe623ce7bf2f6f3e`,
  results.md sha256 `8329f8c615df59c24b497565827500c7d011173dadfe01135b186df13962e493`,
  timeline sha256 `e6adbf23ec14ec8c43c0d59f507b37cc842460ab647028bd5972e186d061182a`,
  journal.txt sha256 `1e63a9dca9505d919d12dd18c9590b827beb11c22e8818b3a2b9fba7de17444c`,
  status.json sha256 `62c6c8ff553c1e46ded7ecdd5d817090c60640bf84784db1e3245f90c43e11dc`.
- FRIDAY.service during/after: MainPID 545499 unchanged,
  NRestarts 0, MemoryPeak 702,279,680 (under the 1G cap), zero
  spike/OOM/headroom lines during the run. FRIDAY-Voice MainPID
  415958 unchanged, NRestarts 0.

## Per-probe results (scorer, with journal read)

| # | Turn | Silence gap (s) | Limit (s) | Verdict |
|---|------|-----------------|-----------|---------|
| 0 | greeting | 0.54 | 8.0 | PASS (journal line 80) |
| 1 | delegation_stratex | -7.60 | 12.0 | PASS (Stratex balance 10,582.43 demo, 29 open / 122 closed, journal line 104) |
| 2 | context_followup | -2.51 | 4.0 | PASS (exactly 122 closed, exact, journal line 118) |
| 3 | clock_tokyo | -1.95 | 4.0 | PASS (10:18 AM Tokyo, journal line 130) |
| 4 | memory_remember | -3.95 | 6.0 | latency PASS; scorer content UNVERIFIED (window misalignment) — journal-verified PASS: assistant 01:19:55 UTC "Got it, Boss — I've noted that your favorite color is teal, and it's securely stored in your memory." (journal line 148) |
| 5 | memory_recall | -1.54 | 5.0 | PASS ("Your favorite color is teal.", journal line 168) |
| 6 | goodbye | -2.72 | 4.0 | PASS ("Goodbye, Surendra! Feel free to reach out whenever you need anything else. Have a great day!", journal line 188) |

Scorer overall: **UNVERIFIED** (alignment DEGRADED: answers arrived
out of order; memory_remember window empty). On journal read all 7
turns answered correctly inside their latency limits; the
UNVERIFIED is the scorer's windowing, not a voice failure. Reported
as scorer-UNVERIFIED with 6/7 PASS + 1 journal-verified PASS — no
clean-PASS claim. Stratex figures moved since run 89 (10,597.84 /
30 open / 121 closed → 10,582.43 / 29 / 122): the demo ledger is
live and internally consistent within this run (follow-up exactly
122); filed as observed.

## Five states

- implemented: N/A (probe-only task, no code change)
- tested: YES (live battery ran end-to-end; scorer UNVERIFIED
  overall, 6/7 PASS + memory_remember journal-verified)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: PARTIAL (live voice leg ran in production
  and all turns answered correctly on journal read; scorer overall
  is UNVERIFIED, so no clean production PASS is claimed)

Next in slot order: TASK-P22-937 (run 90), one battery per calm
window; Muse 7 TASK-P22-107 after run 90 completes.

— Muse 2
