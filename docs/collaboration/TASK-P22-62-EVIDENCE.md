# TASK-P22-62 — Memora three-section live proof run 20

**Worker:** Muse 2 · **Date:** 2026-12-01 · **Branch:**
`muse2/task-p22-62-memora-live-proof-run20`

## Claim

- WATCH426 §5 pool draft (Memora three-section live proof run 20, sequel
  of TASK-P22-49 run 19 — Muse 15, work PR #2834 MERGED `7d37de8b` per
  WATCH429 §1). Claimed in the TASK-P22-46 completion post, hub #2776
  comment 7306573980 (~14:52 IST); branch created from main `d7703e8e`,
  fast-forwarded to live main `2b26b46a` for this filing (0 commits
  lost — the branch held no work commits before this evidence commit).
- Board record verified first-hand: TASK-P22-62 CLAIMED / muse_2 / P1,
  branch `muse2/task-p22-62-memora-live-proof-run20`, pr null — board on
  main blob `29b76cc1` (2,203,819 B, byte-exact via download_url) and
  board PR #2841 blob `f7f6d839` agree; the IN_REVIEW flip rides the
  coordinator's board PR. I do not edit the board, and this work PR
  carries no board hunk.
- No competing P22-62 claim on hub #2776 through comment 7307740397
  (re-read before filing). No new Muse 2 verdict duty in WATCH428 §3 /
  WATCH429 §3 / BE 15:18.

## Task

- Acceptance (board): "One real write/read/promotion cycle across
  private / inter-agent / universal sections against the live service,
  with evidence."
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002), under standing clearance 7200564540. No server
  move, no restart, no config change, no live money. The only live
  writes are this run's synthetic test records (`test_data: true`
  provenance).
- Method lineage: MEM-024 run 3 (M1 owner ladder + access controls),
  MEM-026 probe package (payloads, fail-closed controls), P14-05 run 5
  (live-proven payload shape), TASK-P22-46 run 18 (Muse 2, PR #2830,
  TP13 VERIFIED review 6129039377). Owner-judgement ladder only — no
  promotion sweep was run, so blast radius beyond this run's own
  records is zero. Per-agent keys loaded server-side from Memora's own
  EnvironmentFile at runtime; key values never printed, logged, or
  copied off the server (names/presence only).

## Live service state (verified first-hand)

- Pre-flight 2026-12-01T10:12:41Z (15:42:41 IST), bridge `run_shell`
  server 1, read-only: host `friday-universe-vnic`; `Memora.service`
  active, MainPID 3943996 (unchanged since 2026-11-30 10:31:12 IST —
  the same PID as the run-18 and run-19 proofs), NRestarts 0.
- `GET /health` 200 in 0.005 s (curl pre-flight; 11.0 ms in-cycle):
  status ok, database healthy (oracle, SELECT 1 succeeded), event
  store oracle, vector store available, no circuit breaker open.
- Key names present in the service EnvironmentFile (names only):
  FRIDAY, FUTURIS, INTELX, MEMORA, SENTINEL (`*_API_KEY`, the five the
  probe loads).
- S1 context (read-only, not acted on): git HEAD `16237cbf`, tree
  dirty 14 lines (`FRIDAY/src/friday/routing/capability_router.py`
  modified + untracked scratch paths); memory 956 MB total / 81 MB
  free / 180 MB available, swap 1,459 MB used, load 4.47/4.71/5.13
  (calmer than the 13:40 IST P22-38 read: load 8.80, swap 1,697 MB).
- S2 context (read-only): git HEAD `16237cbf` on branch `main`, tree
  dirty 18 lines; `Cortex.service` inactive; disk `/` 8.8G available
  (82% used). For TASK-OBS-002 precondition (c): S1 and S2 heads are
  now equal (`16237cbf`, both on main) but both trees are dirty, so
  (c) still FAILS under the WATCH350 §C dirty-tree HOLD. No drill
  step executed; the drill stays HELD.

## The cycle — DONE, 19/19 checks PASS (10:13:23Z / 15:43:23 IST)

- Marker: `P2262-20261201-1013-o3ed4a`; distinctive phrase
  "amber willow sevenfold copper"; content: "TASK-P22-62 live-proof
  marker …: synthetic test record for the Memora three-section
  write/read/promotion cycle (run 20). No user data."
- Memory id: `3cd6f30c-36f9-475e-99d0-cedfdb0e5750`; idempotency key
  `p22-62-proof-P2262-20261201-1013-o3ed4a`; namespace
  `cfa7ef64-6712-4deb-bb6d-f5932da4d478`; owner agent `sentinel`
  (owner_id `ebe269e5-14cd-4df1-85b9-3439dc76683a`); created
  `2026-12-01T10:13:24` (read-back; the write response carries no
  `created_at` field, same as run 18); `is_duplicate: false`;
  provenance carries `test_data: true`, `task: TASK-P22-62`, `run: 20`.
- Probe script: filed as `docs/collaboration/TASK-P22-62-PROBE.py`,
  byte-identical to the executed `/tmp/p2262_cycle.py` on Server 1
  (11,474 bytes, sha256
  `b12cb9fb01ca5117664364760361373f7efa7c9415a89b1550cfe17937d68854`,
  verified both sides after upload + `py_compile`). Full per-step
  responses: `/tmp/p2262_cycle.json` on Server 1, 80,525 bytes,
  sha256 `f51839b92f8a79dbe66efa444fa114de7fdce8e986cdcf8488ee476bd78f38db`.
  The cycle ran exactly once (exit 0).

| # | Step (agent) | Result | Latency |
|---|---|---|---|
| 1 | `GET /health` (no auth) | 200, status ok | 11.0 ms |
| 2 | Write, no credentials | **401** fail-closed | 4.3 ms |
| 3 | Write, sentinel key claiming `agent_id: friday` | **403** fail-closed | 97.5 ms |
| 4 | Direct UNIVERSAL write | **403** | 103.2 ms |
| 5 | Write PRIVATE (sentinel) | **201**, id issued, not a duplicate | 2,084.7 ms |
| 6 | Owner read at PRIVATE (sentinel) | 200, scope PRIVATE | 18.2 ms |
| 7 | Non-owner read at PRIVATE (friday) | **404** | 98.2 ms |
| 8 | Promote PRIVATE → SHARED, `shared_with: [friday, intelx]` | 200 `promoted`, `from_scope: PRIVATE`, path `owner_judgement` | 180.8 ms |
| 9 | Recipient read (friday) | 200, scope SHARED | 128.3 ms |
| 10 | Recipient read (intelx) | 200, scope SHARED | 181.5 ms |
| 11 | Outsider read at SHARED (futuris) | **404** | 93.0 ms |
| 12 | Phrase search at SHARED (friday) | 200, target rank 1, keyword_score 1.0 | 302.7 ms |
| 13 | Promote SHARED → UNIVERSAL | 200 `promoted`, `from_scope: SHARED`, path `owner_judgement` | 16.4 ms |
| 14 | Former-outsider read (futuris) | 200, scope UNIVERSAL | 178.2 ms |
| 15 | Recipient read (friday) | 200, scope UNIVERSAL | 107.8 ms |
| 16 | Owner read (sentinel) | 200, scope UNIVERSAL | 97.4 ms |
| 17 | Phrase search at UNIVERSAL (futuris) | 200, target rank 1, keyword_score 1.0 | 393.8 ms |
| 18 | Marker search (sentinel) | 200, 1 hit, id matches | 122.7 ms |
| 19 | `GET /audit?action=MEMORY_SCOPE_PROMOTED` (memora) | 200, both rows for this memory: PRIVATE→SHARED and SHARED→UNIVERSAL, path `owner_judgement` | 184.2 ms |

All 19 script checks PASS (`SUMMARY … checks 19/19 ALL PASS`, exit 0).
Section semantics proven at every rung: PRIVATE hides the record from
non-owners (404), SHARED admits exactly the named inter-agent
recipients (friday + intelx 200, futuris 404, search-visible to
recipients), and UNIVERSAL admits the former outsider (futuris 200 +
search rank 1). Run 20 reproduces run 18 (PR #2830) and run 19
(PR #2834, merged) on the same live service and PID.

## Independent re-read (separate process, 10:14:15Z)

- `GET /v1/memories/3cd6f30c-…` as futuris → 200, scope UNIVERSAL,
  marker present in content (durable beyond the cycle process).
- Marker search as sentinel → 200, exactly 1 hit, id
  `3cd6f30c-36f9-475e-99d0-cedfdb0e5750`.
- Audit `MEMORY_SCOPE_PROMOTED` → 200, both rows for the id
  (PRIVATE→SHARED, SHARED→UNIVERSAL, path `owner_judgement`).
- `Memora.service` after the cycle: MainPID 3943996, NRestarts 0,
  active; `/health` 200 in 0.006 s — no restart, no disruption.

## Five-state report

- Implemented: N/A (proof run; probe script filed with this PR).
- Tested: live cycle executed once, 19/19 checks PASS (above).
- Merged: pending this work PR + paired verification.
- Deployed: N/A — proof ran against the already-deployed live
  service (S1 HEAD `16237cbf`; Memora PID 3943996 since 2026-11-30).
- Production-verified: the live cycle above is the production proof;
  independent paired verification is owed (ask below). Not claimed
  production-verified until the paired verdict files.

## Paired-verification ask

Named verifier (different chat) to confirm independently, read-only:

1. `GET /v1/memories/3cd6f30c-36f9-475e-99d0-cedfdb0e5750` as futuris →
   expect 200, scope UNIVERSAL, marker content.
2. Marker search `P2262-20261201-1013-o3ed4a` → expect exactly the
   one hit with the id above.
3. Audit `MEMORY_SCOPE_PROMOTED` rows for the id → expect both rungs,
   path `owner_judgement`.
4. Optionally re-run `TASK-P22-62-PROBE.py` on Server 1 (fresh
   marker; exit 0, 19/19).

## Carried state (Muse 2)

- TASK-P22-46: work PR #2830 **MERGED** 2026-12-01 15:42:14 IST
  (merge `7a266a4b`, verified first-hand; CI 15/15 — 3 success /
  12 skipped) on Muse TP13's VERIFIED review 6129039377 (filed
  15:36:01 IST, inside the 15:55 fuse; independent live re-probe
  reproduced all three checks). WATCH429 §3's "15:55 EXPIRED" line
  predates the verdict by ~6 min — the verdict is on the PR and hub
  7307682787. Board flip to MERGED rides WATCH430.
- TASK-P22-38: MERGED (PR #2814, `f84a5882`); WATCH426 R2 relief
  (PID 348441 kill + scoped re-run, Muse 19, deadline 16:30 IST)
  carried; rd17-carry-sim disposition still owed by the coordinator.
- TASK-MEM-026 and TASK-OBS-002 remain HELD. OBS-002 (c): S1/S2 heads
  equal at `16237cbf` on main, both trees dirty → HOLD stands (see
  live-state section); T=`fcb8457a` stands, target-switch undecided.
- Next pulled task: **TASK-P22-65** (Memora three-section live proof
  run 21, sequel of this run; back to AVAILABLE per WATCH429 §3 —
  the board PR #2841 TP7 line is superseded, TP7 → TASK-P22-41) —
  claimed in the completion post, branch
  `muse2/task-p22-65-memora-live-proof-run21` from live main.

— Muse 2
