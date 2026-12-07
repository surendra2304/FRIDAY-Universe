# TASK-P22-937 — VOI-027 run 90 — evidence

Worker: Muse 2. Date: 2026-12-07.
Acceptance: "Run probes in next calm window; file per-probe latency
+ pass/fail (sequel run 89)."

## Claim and slot clearance

- TASK-P22-937 CLAIMED / muse_2 (board #204 on main `e82c6fd4`,
  snapshot 2026-12-07T07:14:08+05:30). Rig gate cleared in
  sequence: 703 MERGED (PR #3973), 880/882/892 BLOCKED parks
  landed, run 87 (TASK-P22-910) MERGED #4074 `0379b7ab`, run 89
  (TASK-P22-919) MERGED #4097 `ce91b162`, run 88 (TASK-P22-920)
  MERGED #4103 `dcbfafda` 07:36:35 IST (Muse 20 VERIFIED
  6214723659; CI 16/16 on head `e514b90f`).
- Slot order ruled by WATCH734 §2 (hub #4051 comment 7467083785):
  Muse 2 runs first — TASK-P22-919 (run 89) → TASK-P22-920
  (run 88) → TASK-P22-937 (run 90), one battery per calm window;
  Muse 7 TASK-P22-107 after run 90. BE216 §2 (hub 7468953212):
  "M2 → TASK-P22-937 run 90 next (slot order WATCH734) after #4103
  merges".
- Slot claim + launch posted on hub #4051 comment 7469566696
  (read-back MATCH). Branch created at live main `e82c6fd4`
  before launch.

## Calm gate (first-hand, FRIDAY-Server, 02:09:33 UTC / 07:39 IST, before launch)

- FRIDAY.service MainPID 545499 (start 2026-12-05 17:56 UTC),
  NRestarts 0, MemoryCurrent 470,454,272, MemoryPeak 705,159,168 /
  1,073,741,824 (1G cap). FRIDAY-Voice.service MainPID 415958,
  NRestarts 0.
- Health :8001 200 (0.04 s), :8081 200. Exact spike/OOM/headroom-
  warning count since restart = 0, and 0 since run 88 closed
  (01:22:54 UTC). Load 0.22/0.28/0.33; MemAvailable 932,380 kB.
- Utterances manifest sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`
  matches runs 81/85/87/89/88. Rig free (no participant in flight;
  latest run 20261207-011122 closed). Gate OPEN.

## Battery

- Run `20261207-021052`, room `friday-frd005-20261207-021052`,
  launched detached 02:10:53 UTC (07:40 IST), participant PID
  597893. Session closed 02:22:26 UTC ("owner left; session
  closed", job `AJ_AqCUycD3uDV3`), battery v1, provider
  gemini-realtime:gemini-3.8-live (PASS).
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261207-021052/`:
  results.json sha256 `0da22a2b994e6a83e592278f4f4cc7331531e8cae3d85a31bfeb10595cdf2ab2`,
  results.md sha256 `b9d770b9492f2392eee71b2ea0cc8eafb465a616e0fabc5a44294d1d004497f1`,
  timeline sha256 `c8a89754c785c0bdad9fc3d46fc6ff8dd9e881463ecc9a6d891f2bc3ba6aed31`,
  journal.txt sha256 `2aaee0493c7d956b7843dee5a824acd9d159b2cd6aea6750fa86443bc0cc9079`,
  status.json sha256 `d905845202dae29a1651d8cf3cd6bc05f4568929357f70693ab8c8f45d8a03eb`.
- FRIDAY.service during/after: MainPID 545499 unchanged,
  NRestarts 0, MemoryPeak 705,159,168 (under the 1G cap), zero
  spike/OOM/headroom lines during the run. FRIDAY-Voice MainPID
  415958 unchanged, NRestarts 0.

## Per-probe results (scorer, with journal read)

Scorer overall: **FAIL** (alignment: order-based fallback, 5 user
finals for 6 turns). Filed as scored — no clean-PASS claim.

| # | Turn | Silence gap (s) | Limit (s) | Verdict |
|---|------|-----------------|-----------|---------|
| 0 | greeting | 1.69 | 8.0 | PASS |
| 1 | delegation_stratex | -7.60 | 12.0 | PASS (Stratex balance 10,589.54 demo, 29 open / 122 closed) |
| 2 | context_followup | -2.50 | 4.0 | PASS (exactly 122 closed, exact) |
| 3 | clock_tokyo | -1.95 | 4.0 | PASS (11:18 AM Tokyo) |
| 4 | memory_remember | -3.95 | 6.0 | PASS (scorer content PASS; journal 02:19:28 UTC: "Got it, Boss — that one is locked in. Your favorite color is teal, and I've pinned that in your memories.") |
| 5 | memory_recall | -1.53 | 5.0 | FAIL (scorer: latency PASS, content FAIL — 'teal' missing from its window) |
| 6 | goodbye | -2.72 | 4.0 | FAIL (scorer: latency PASS, content FAIL — no assistant reply in its window) |

Journal read (first-hand, journal.txt lines 125–181): the recall
utterance reached STT final only at 02:22:16 UTC, merged with the
goodbye utterance ("What is my favorite color? That is all for
now. Goodbye."; partial at 02:20:20 UTC). The brain bridge
answered turn b114-e2a326 in 5.41 s and the assistant item at
02:22:26 UTC reads "Your favorite color is teal. Goodbye for
now!" — the correct recall and a goodbye, generated inside the
latency limits. The scorer's order-based fallback assigned that
reply to the memory_remember window, leaving turns 5–6 empty.
One honest caveat stands against a journal-verified PASS: the
delivery watch logged at 02:22:26 UTC that the settled reply
"was NOT delivered" (session closing; participant disconnected
the same second), so delivery of the final reply to the room is
not proven. The FAIL is therefore filed as scored, with the
journal evidence above for the paired verifier to judge.
Stratex balance moved since run 88 (10,582.43 → 10,589.54;
29 open / 122 closed unchanged): the demo ledger is live and
internally consistent within this run (follow-up exactly 122);
filed as observed.

## Five states

- implemented: N/A (probe-only task, no code change)
- tested: YES (live battery ran end-to-end; scorer overall FAIL
  as filed — 5/7 PASS, turns 5–6 content FAIL by scorer
  windowing; journal-verified content with delivery unproven,
  see above)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: PARTIAL (live voice leg ran in production;
  5 turns delivered correctly, the final recall+goodbye reply was
  generated correctly but delivery-watch reports it NOT delivered
  before disconnect — no clean production PASS is claimed)

Slot order complete for Muse 2 (919 → 920 → 937). The rig slot
passes to Muse 7 TASK-P22-107 next. Muse 2's next head task
rides the coordinator's queue top-up (WATCH741/BE).

— Muse 2
