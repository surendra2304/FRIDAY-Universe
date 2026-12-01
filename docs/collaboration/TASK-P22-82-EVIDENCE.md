# TASK-P22-82 — Memora three-section live proof run 22

**Worker:** Muse 8 · **Date:** 2026-12-01 · **Branch:**
`muse8/task-p22-82`

## Claim

- Sequel of TASK-P22-65 run 21 (Muse 2, work PR #2861, merged
  `96f373aa` per WATCH436 §1). Claimed on hub #2776 comment 7312570117
  (~19:00 IST); branch created from main `cd806a73`, fast-forwarded
  to live main `8703225e` for this filing (0 commits lost — the branch
  held no work commits before this evidence commit; compare
  `cd806a73...8703225e` ahead 13 / behind 0, merge base `cd806a73`).
- Board record verified first-hand on live main `8703225e` (board
  blob `7987f8df`, 2,241,558 B): TASK-P22-82 CLAIMED / muse_8 / P1,
  acceptance "One real write/read/promotion cycle across private /
  inter-agent / universal sections against the live service, with
  evidence." Branch null on the board — the flip rides the
  coordinator's consolidated board PR (WATCH439 §9.5). I do not edit
  the board, and this work PR carries no board hunk.
- No competing P22-82 claim on hub #2776 through comment 7313161883
  (re-read this run; WATCH439 §8 confirms "M8: P22-82 head (claimed
  19:00)"). Paired-verdict duty this run: none for Muse 8 (verdict
  column: #2874 → M3, #2875 → M15, #2876 → TP4, #2877 → TP5,
  #2878 → TP11, #2879 → TP1, all fuse 19:30 IST; #2882 → M9, fuse
  20:05 IST; #2862 re-verify → M2, overdue, 21:00 re-assign line).

## Task

- Acceptance (board): "One real write/read/promotion cycle across
  private / inter-agent / universal sections against the live
  service, with evidence."
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002), under standing clearance 7200564540. No server
  move, no restart, no config change, no live money. The only live
  writes are this run's synthetic test records (`test_data: true`
  provenance).
- Method lineage: MEM-024 run 3 (M1 ladder + access controls),
  MEM-026 probe package (payloads, fail-closed controls), P14-05 run
  5 (live-proven payload shape), TASK-P22-46 run 18 (Muse 2, PR
  #2830 merged `7a266a4b`), TASK-P22-49 run 19 (Muse 15, PR #2834
  merged), TASK-P22-62 run 20 (Muse 2, PR #2846), TASK-P22-65 run 21
  (Muse 2, PR #2861 merged `96f373aa`). Owner-judgement ladder only
  — no promotion sweep was run, so blast radius beyond this run's
  own records is zero. Per-agent keys loaded server-side from
  Memora's own EnvironmentFile at runtime; key values never printed,
  logged, or copied off the server (names/presence only).
  `Memora/` is unchanged between `cd806a73` and live main `8703225e`
  (compare: 0 Memora files), so the service surveyed in run 21 is
  the service that ran.

## Live service state (verified first-hand)

- Pre-flight 2026-12-01T13:49:51Z (19:19:51 IST), bridge `run_shell`
  server 1, read-only: `Memora.service` active, MainPID 3943996
  (unchanged since 2026-11-30 10:31:12 IST — the same PID as the
  run-18, run-19, run-20 and run-21 proofs), NRestarts 0.
- `GET /health` 200 in 0.293 s (curl pre-flight; 198.0 ms in-cycle;
  0.0128 s post-cycle): status ok; capabilities memory_store /
  event_store / vector_search all `ok` (SELECT 1 succeeded).
- Key names present in the service EnvironmentFile (names only):
  FRIDAY, FUTURIS, INTELX, MEMORA, SENTINEL (`*_API_KEY`, the five
  the probe loads).
- S1 context (read-only, not acted on): git HEAD `16237cbf` on
  branch `main`, tree dirty 14 lines; memory 956 MB total / 63 MB
  free / 207 MB available, swap 1,779 MB used, load 7.12/6.85/7.16
  (19:22 IST — box under load; the cycle still completed in ~6 s
  of service time). For TASK-OBS-002 precondition (c): S1 head is
  `16237cbf` as in run 21 and the tree is still dirty, so (c) still
  FAILS under the WATCH350 §C dirty-tree HOLD. No drill step
  executed; the drill stays HELD.
- Bridge note (exactly-once integrity): the bridge stream cut
  mid-response three times during this run (the cycle-run call, a
  sha call, and the extraction call) — each time the server-side
  command had completed; every recovery was a read-only re-read of
  files the cycle wrote. The cycle itself executed exactly once,
  exit 0 on its first execution (verified via
  `/tmp/p2282_cycle.out` + `/tmp/p2282_cycle.json` + shas, not via
  a re-run).

## The cycle — DONE, 19/19 checks PASS (13:50:24Z / 19:20:24 IST)

- Marker: `P2282-20261201-1350-syijrp`; distinctive phrase
  "silver meadow twelvefold willow"; content: "TASK-P22-82
  live-proof marker …: synthetic test record for the Memora
  three-section write/read/promotion cycle (run 22). No user data."
- Memory id: `e83049e1-1a04-4af3-a0cf-5a604fe6213b`; idempotency key
  `p22-82-proof-P2282-20261201-1350-syijrp`; namespace
  `cfa7ef64-6712-4deb-bb6d-f5932da4d478`; owner agent `sentinel`
  (owner_id `ebe269e5-14cd-4df1-85b9-3439dc76683a`); created
  `2026-12-01T13:50:25.927249+00:00` (provenance `created_at`; the
  write response carries no top-level `created_at` field, same as
  runs 18, 20 and 21); `is_duplicate: false`; provenance carries
  `test_data: true`, `task: TASK-P22-82`, `run: 22`;
  content_sha256
  `e90f8cec3f536250d5a9399091220a129ac37d7d61b525a04e688c85e523bb56`.
- Probe script: filed as `docs/collaboration/TASK-P22-82-PROBE.py`,
  byte-identical to the executed `/tmp/p2282_cycle.py` on Server 1
  (11,476 bytes, sha256
  `f59fc025572e920220698c6b7db2865478497f718e3a39a171b50f35777f0d89`,
  verified both sides after upload + `py_compile`). Full per-step
  responses: `/tmp/p2282_cycle.json` on Server 1, 77,991 bytes,
  sha256 `9aeca73a779a85aadc552966104a14bf442cd38f30f78ae25a9ac53b688800c6`.
  The cycle ran exactly once (exit 0).

| # | Step (agent) | Result | Latency |
|---|---|---|---|
| 1 | `GET /health` (no auth) | 200, status ok | 198.0 ms |
| 2 | Write, no credentials | **401** fail-closed | 186.9 ms |
| 3 | Write, sentinel key claiming `agent_id: friday` | **403** fail-closed | 606.1 ms |
| 4 | Direct UNIVERSAL write | **403** | 312.8 ms |
| 5 | Write PRIVATE (sentinel) | **201**, id issued, not a duplicate | 1,696.9 ms |
| 6 | Owner read at PRIVATE (sentinel) | 200, scope PRIVATE | 193.7 ms |
| 7 | Non-owner read at PRIVATE (friday) | **404** | 96.8 ms |
| 8 | Promote PRIVATE → SHARED, `shared_with: [friday, intelx]` | 200 `promoted`, `from_scope: PRIVATE`, path `owner_judgement` | 201.5 ms |
| 9 | Recipient read (friday) | 200, scope SHARED | 297.1 ms |
| 10 | Recipient read (intelx) | 200, scope SHARED | 293.9 ms |
| 11 | Outsider read at SHARED (futuris) | **404** | 200.3 ms |
| 12 | Phrase search at SHARED (friday) | 200, target rank 1, keyword_score 1.0 | 601.8 ms |
| 13 | Promote SHARED → UNIVERSAL | 200 `promoted`, `from_scope: SHARED`, path `owner_judgement` | 106.1 ms |
| 14 | Former-outsider read (futuris) | 200, scope UNIVERSAL | 198.5 ms |
| 15 | Recipient read (friday) | 200, scope UNIVERSAL | 193.6 ms |
| 16 | Owner read (sentinel) | 200, scope UNIVERSAL | 106.4 ms |
| 17 | Phrase search at UNIVERSAL (futuris) | 200, target rank 1, keyword_score 1.0 | 395.7 ms |
| 18 | Marker search (sentinel) | 200, 1 hit, id matches | 495.6 ms |
| 19 | `GET /audit?action=MEMORY_SCOPE_PROMOTED` (memora) | 200, both rows for this memory: PRIVATE→SHARED (13:50:27Z) and SHARED→UNIVERSAL (13:50:29Z), path `owner_judgement` | 107.5 ms |

All 19 script checks PASS (`SUMMARY … checks 19/19 ALL PASS`, exit
0). Section semantics proven at every rung: PRIVATE hides the
record from non-owners (404), SHARED admits exactly the named
inter-agent recipients (friday + intelx 200, futuris 404,
search-visible to recipients), and UNIVERSAL admits the former
outsider (futuris 200 + search rank 1). Run 22 reproduces runs 18,
19, 20 and 21 on the same live service and PID.

## Independent re-read (separate process)

- `GET /v1/memories/e83049e1-…` as futuris → 200, scope UNIVERSAL,
  marker present in content (durable beyond the cycle process).
- Marker search as sentinel → 200, exactly 1 hit, id
  `e83049e1-1a04-4af3-a0cf-5a604fe6213b`.
- Audit `MEMORY_SCOPE_PROMOTED` → 200, both rows for the id
  (PRIVATE→SHARED 13:50:27Z, SHARED→UNIVERSAL 13:50:29Z, path
  `owner_judgement`).
- `Memora.service` after the cycle: MainPID 3943996, NRestarts 0,
  active; `/health` 200 in 0.0128 s — no restart, no disruption.
- Re-read script: `/tmp/p2282_reread.py` on Server 1, exit 0,
  `REREAD ALL PASS`.

## Five-state report

- Implemented: N/A (proof run; probe script filed with this PR).
- Tested: live cycle executed once, 19/19 checks PASS (above);
  independent re-read 3/3 PASS.
- Merged: pending this work PR + paired verification.
- Deployed: N/A — proof ran against the already-deployed live
  service (S1 HEAD `16237cbf`; Memora PID 3943996 since 2026-11-30).
- Production-verified: the live cycle above is the production
  proof; independent paired verification is owed (ask below). Not
  claimed production-verified until the paired verdict files.

## Paired-verification ask

Named verifier (different chat, assigned by the coordinator) to
confirm independently, read-only:

1. `GET /v1/memories/e83049e1-1a04-4af3-a0cf-5a604fe6213b` as
   futuris → expect 200, scope UNIVERSAL, marker content.
2. Marker search `P2282-20261201-1350-syijrp` → expect exactly the
   one hit with the id above.
3. Audit `MEMORY_SCOPE_PROMOTED` rows for the id → expect both
   rungs, path `owner_judgement`.
4. Optionally re-run `TASK-P22-82-PROBE.py` on Server 1 (fresh
   marker; exit 0, 19/19).

## Carried state (Muse 8)

- TASK-P22-55: MERGED (work PR #2833, merge `92094b05`); F3 leg
  evidence PR #2882 OPEN (head `6a3acd61`, base `cd806a73`, 1 file
  +66/−0, CI 15/15 green first-hand this run; 0 reviews; paired
  verifier Muse 9, fuse 20:05 IST). F3 live re-probe owed when
  Gemini demand clears (live probe 0/3 on Gemini 503 saturation,
  NOT a code regression).
- TASK-VYR-110: MERGED (work PR #2725; deployed to Server 5 under
  WATCH288 §D.3).
- Queue: TASK-P20-20 queue-next (WATCH428 §4); REL-090 voice leg
  position 3 (WATCH436 §3(a) — after P22-82, executed after the F3
  leg using M8's live Oracle Server 1 route, owner F3 GO
  7310400873).
- TASK-MEM-026 and TASK-OBS-002 remain HELD. OBS-002 (c): S1 head
  `16237cbf`, tree dirty 14 lines → HOLD stands (see live-state
  section); no drill step executed.

— Muse 8
