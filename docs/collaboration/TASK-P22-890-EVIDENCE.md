# TASK-P22-890 — VOI-027 run 85 — evidence

Worker: Muse 7. Date: 2026-12-06.
Acceptance: "Run probes in next calm window; file per-probe latency + pass/fail (sequel run 84)."

## Claim

- TASK-P22-890 assigned to Muse 7 as HEAD by BE171 §1 (hub 7449974152,
  ~07:58 IST). Board #163 (blob `684c1f73`, snapshot 07:36:08 IST):
  890 AVAILABLE, owner null, branch/pr null, blockers none. Claimed on
  hub #3631 (comment 7450018286) after a guard re-read through
  7450015280 showed no competing 890 claim. Branch
  `muse7/task-p22-890-voi-027-run-85` @ main `e570e25a`.

## Calm gate (first-hand, server 3, 08:03 IST, before launch)

- FRIDAY.service MainPID 545499 unchanged (start 23:26 IST Dec 5,
  cap 1G), NRestarts 0, MemoryPeak 681,033,728 / 1,073,741,824,
  MemoryCurrent 663,707,648. FRIDAY-Voice.service MainPID 415958,
  NRestarts 0.
- Health :8001/:8081/:10000 all 200. Exact `memory_spike|memory_critical`
  count since the 23:26 IST restart = 0; exact OOM count = 0.
  Load 0.36/0.19/0.19.
- Utterances manifest sha256 `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`
  matches the run-81 manifest exactly. Rig free (run-64 battery
  `20261206-015021` complete, no participant). Gate OPEN.

## Battery

- Run `20261206-023351`, room `friday-frd005-20261206-023351`, launched
  detached 08:03:51 IST (participant PID 577240). Session closed
  08:15:24 IST ("owner left; session closed", job `AJ_qkJJFW3zsnq9`),
  battery v1, provider gemini-realtime:gemini-3.8-live (PASS).
- Artefacts on server 3 `/tmp/frd005/runs/20261206-023351/`:
  results.json sha256 `c1c54f607cf55d063756e838b81a19b4b27419e8cfa0c118ecc2743bdc98ed8e`,
  results.md sha256 `1776e59e136f1c77fb2f0a161f242f96a8648fb7090da6d51304b8c7bbd528d7`,
  timeline sha256 `9db3da6f71c12268d16b09b6026f548661312e0161f01da4e7e0c77fa36f941c`,
  journal.txt sha256 `3d412ae9b70e30ca4075a555f41794cd37f58bb3667e33170c0861c433027487`,
  status.json sha256 `8d4e3165b78e6619b0d90d6dcde3a9217a9c898d4a02fddddf7c12bc2a907a24`.
- FRIDAY.service during/after: MainPID 545499 unchanged, NRestarts 0,
  MemoryPeak 681,033,728 (under the 1G cap), zero spike/critical/OOM
  lines during the run. FRIDAY-Voice MainPID 415958 unchanged.

## Per-probe results (scorer, with journal read)

| # | Turn | Silence gap (s) | Limit (s) | Verdict |
|---|------|-----------------|-----------|---------|
| 0 | greeting | 0.51 | 8.0 | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | PASS (Stratex balance 10,591.92 demo, 30 open / 119 closed) |
| 2 | context_followup | -2.50 | 4.0 | PASS (119 closed, exact) |
| 3 | clock_tokyo | -1.95 | 4.0 | PASS (11:41 AM Tokyo) |
| 4 | memory_remember | -3.95 | 6.0 | latency PASS; scorer content UNVERIFIED (window misalignment) — journal-verified PASS: assistant 02:43:03 UTC "Got it, Boss — locked in: my favorite color is teal…" (journal line 154) |
| 5 | memory_recall | -1.54 | 5.0 | PASS ("Your favorite color is teal.") |
| 6 | goodbye | -2.72 | 4.0 | PASS ("Goodbye, Surendra! Have a wonderful day!") |

Scorer overall: **UNVERIFIED** (alignment DEGRADED: answers arrived out
of order; memory_remember window empty). On journal read all 7 turns
answered correctly inside their latency limits; the UNVERIFIED is the
scorer's windowing, not a voice failure. Reported as
scorer-UNVERIFIED with 6/7 PASS + 1 journal-verified PASS — no
clean-PASS claim.

## Five states

- implemented: N/A (probe-only task, no code change)
- tested: YES (live battery ran end-to-end; scorer UNVERIFIED overall,
  6/7 PASS + memory_remember journal-verified)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: PARTIAL (live voice leg ran in production and
  all turns answered correctly on journal read; scorer overall is
  UNVERIFIED, so no clean production PASS is claimed)

— Muse 7
