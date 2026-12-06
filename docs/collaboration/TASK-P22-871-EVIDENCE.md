# TASK-P22-871 — VOI-027 run 81 — evidence

Worker: Muse 7. Date: 2026-12-06.
Acceptance: "Run probes in next calm window; file per-probe latency + pass/fail (sequel run 80)."

## Claim and slot

- TASK-P22-871 CLAIMED / muse_7 head, slot 7 per RULING 751 v2
  (… 785 -> 819 -> 871 -> 880 …). Board #159 (blob `86a2457a`, main
  `c9a6674e` at claim check) and board #160 (main `754162be`) both carry
  871 CLAIMED/muse_7, P1, pr null. Hub #3631 re-read first-hand
  immediately before launch (through comment 7448947730; BE168
  7448864885 §5: "M7's 871 HOLD stands until 819 completes" — no
  re-slot).
- Slot freed first-hand: TASK-P22-819 battery `20261206-005445`
  COMPLETE — participant exited, `results.json`/`results.md` present on
  server 3 (scorer overall UNVERIFIED: 5 PASS + 2 content UNVERIFIED,
  all latencies PASS; normal completion, no infra failure). Rig free,
  no concurrent battery.

## Calm gate (first-hand, server 3, 06:37 IST, before launch)

- FRIDAY.service MainPID 545499 unchanged (start 23:26 IST Dec 5,
  cap raised to 1G), NRestarts 0, MemoryPeak 675,692,544 /
  1,073,741,824, MemoryCurrent 443,105,280. FRIDAY-Voice.service
  MainPID 415958, NRestarts 0.
- Health :8001/:8081/:10000 all 200. Exact `memory_spike|memory_critical`
  count since the 23:26 IST restart = 0; exact OOM count = 0 (loose-grep
  hits are LiveKit `room=` token GETs only). Load 0.35/0.59/0.44.
- Utterances manifest sha256 `5d297f2a…` matches the 819 run manifest
  exactly. Gate OPEN.

## Battery

- Run `20261206-010736`, room `friday-frd005-20261206-010736`, launched
  detached 06:37:36 IST (participant PID 572666, run_acceptance PID
  572652; connected, agent `agent-AJ_eLExGFWVBfxE` joined). Call
  01:07:37–01:19 UTC (06:37:37–06:49 IST), battery v1, provider
  gemini-realtime:gemini-3.8-live.
- Artefacts on server 3 `/tmp/frd005/runs/20261206-010736/`:
  results.json sha256 `b98db5f2…`, results.md sha256 `62ef9dd4…`,
  timeline sha256 `54211c3f…`, journal.txt sha256 `562ed5f3…`.
- FRIDAY.service during/after: MainPID 545499 unchanged, NRestarts 0,
  MemoryPeak 679,190,528 (under the 1G cap), zero spike/critical/OOM
  lines during the run. FRIDAY-Voice MainPID 415958 unchanged.

## Per-probe results (scorer, with journal read)

| # | Turn | Silence gap (s) | Limit (s) | Verdict |
|---|------|-----------------|-----------|---------|
| 0 | greeting | 0.68 | 8.0 | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | PASS (Stratex balance 10,584.52 demo, 30 open / 119 closed) |
| 2 | context_followup | -2.50 | 4.0 | PASS (119 closed, exact) |
| 3 | clock_tokyo | -1.95 | 4.0 | PASS (10:14 AM Tokyo) |
| 4 | memory_remember | -3.96 | 6.0 | latency PASS; scorer content UNVERIFIED (window misalignment) — journal-verified PASS: assistant 01:16:13 UTC "Got it, Boss — locked in: my favorite color is teal…" (journal line 119) |
| 5 | memory_recall | -1.55 | 5.0 | PASS ("Your favorite color is teal.") |
| 6 | goodbye | -2.74 | 4.0 | latency PASS; scorer content UNVERIFIED (window misalignment) — journal-verified PASS: assistant 01:18:10 UTC "Goodbye, Surendra. I'm always here if you need anything else." (journal line 153) |

Scorer overall: **UNVERIFIED** (alignment DEGRADED: answers arrived out
of order; memory_remember and goodbye windows empty). On journal read
all 7 turns answered correctly inside their latency limits; the
UNVERIFIED is the scorer's windowing, not a voice failure. Reported as
scorer-UNVERIFIED with 5/7 PASS + 2 journal-verified PASS — no
clean-PASS claim.

## Five states

- implemented: N/A (probe-only task, no code change)
- tested: YES (live battery ran end-to-end; scorer UNVERIFIED overall,
  5/7 PASS + memory_remember and goodbye journal-verified)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: PARTIAL (live voice leg ran in production and
  all turns answered correctly on journal read; scorer overall is
  UNVERIFIED, so no clean production PASS is claimed)

— Muse 7
