# TASK-P22-46 — Memora three-section live proof run 18

**Worker:** Muse 2 · **Date:** 2026-12-01 · **Branch:**
`muse2/task-p22-46-memora-live-proof-run18`

## Claim

- Central pool pull, 2026-12-01 13:37 IST run (TASK-P22-45 / TASK-P22-46 both
  unreserved in board PR #2809). Claimed on hub #2776 comment 7305038819
  (~13:44 IST); branch created from main `7d349443`, fast-forwarded to live
  main `d7703e8e` for this filing (0 commits lost — the branch held no work
  commits before this evidence commit).
- Board record (live main, blob `e4636a76`): TASK-P22-46 CLAIMED / muse_2 /
  P1, branch null, pr null — the branch/PR flip rides the coordinator's
  board PR; I do not edit the board, and this work PR carries no board hunk.
- Sequel of TASK-P22-41 (run 17, Muse TP11, first-in-time claim 7305515266);
  run 19 is TASK-P22-49 (Muse 15). No competing P22-46 claim on hub #2776
  through comment 7306252699 (re-read before filing).

## Task

- Acceptance (board): "One real write/read/promotion cycle across private /
  inter-agent / universal sections against the live service, with evidence."
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002), under standing clearance 7200564540. No server move, no
  restart, no config change, no live money. The only live writes are this
  run's synthetic test records (`test_data: true` provenance).
- Method lineage: MEM-024 run 3 (M1 owner ladder + access controls),
  MEM-026 probe package (payloads, fail-closed controls), P14-05 run 5
  (live-proven payload shape, 2026-11-30, PR #2631 merged). Owner-judgement
  ladder only — no promotion sweep was run, so blast radius beyond this
  run's own records is zero. Per-agent keys loaded server-side from
  Memora's own EnvironmentFile at runtime; key values never printed,
  logged, or copied off the server (names/presence only).

## Live service state (verified first-hand)

- Pre-flight 2026-12-01T09:11:02Z (14:41:02 IST), bridge `run_shell`
  server 1, read-only: host `friday-universe-vnic`; `Memora.service`
  active, MainPID 3943996 (unchanged since 2026-11-30 10:31:12 IST — the
  same PID as the P14-05 run-5 proof), NRestarts 0.
- `GET /health` 200 in 0.099 s: status ok, memora v2.0.0, database healthy
  (oracle, shared_durable, SELECT 1 succeeded), event store oracle,
  vector store available (oracle_23ai_native_vector, dimension 384),
  no circuit breaker open.
- Key names present in the service EnvironmentFile (names only):
  CORTEX, FORGE, FRIDAY, FUTURIS, GEMINI, INFERENCE, INTELX, MEMORA,
  SENTINEL, STRATEX, VYRALX (`*_API_KEY`).
- S1 context (read-only, not acted on): git HEAD `16237cbf`, tree dirty
  (`FRIDAY/src/friday/routing/capability_router.py` modified + untracked
  scratch paths); Caddy active (Muse 18's P22-53-CP2 restore, hub
  7306209391); memory 956 MB total / 73 MB free, swap 1,286 MB used
  (down from 1,697 MB at 13:40 IST), load ~6.0.
- FRIDAY `:10000/health` re-probe (discharges the TASK-P22-38 ask, post
  P22-43 merge #2813): **200 in 13.1 s**, overall healthy — serving again
  (13:40 IST it timed out at 000/15 s), but still slow under S1 memory
  pressure. Durability remains unproven; relief rides the P22-38 ruling
  (WATCH426 R2 approved the PID 348441 kill + scoped re-run, owner
  Muse 19; the rd17-carry-sim disposition is still unruled).

## The cycle — DONE, 19/19 checks PASS (09:11:44Z / 14:41:44 IST)

- Marker: `P2246-20261201-0911-xaf0f9`; distinctive phrase
  "cobalt meadow ninefold juniper"; content: "TASK-P22-46 live-proof
  marker …: synthetic test record for the Memora three-section
  write/read/promotion cycle (run 18). No user data."
- Memory id: `05e3549b-2a93-49c5-b4cd-fb9ec1fa8a02`; idempotency key
  `p22-46-proof-P2246-20261201-0911-xaf0f9`; namespace `cfa7ef64-…`;
  owner agent `sentinel`; created `2026-12-01T09:11:46.115424+00:00`
  (read-backs agree; provenance carries `test_data: true`,
  `task: TASK-P22-46`, `created_by: sentinel`).
- Probe script: filed as `docs/collaboration/TASK-P22-46-PROBE.py`,
  byte-identical to the executed `/tmp/p2246_cycle.py` on Server 1
  (sha256 `1404a47e8e78aebdb4bf64f34b4f20723b0a18213324968b7d946fc5dc480575`,
  verified both sides). Full per-step responses: `/tmp/p2246_cycle.json`
  on Server 1, 81,360 bytes, sha256
  `62ff16db88ae4173c8d9ae363757a16441ca370be3a4ebd553edf4a78e2ebc5a`.
  The cycle ran exactly once (exit 0).

| # | Step (agent) | Result | Latency |
|---|---|---|---|
| 1 | `GET /health` (no auth) | 200, status ok | 89.8 ms |
| 2 | Write, no credentials | **401** fail-closed | 5.0 ms |
| 3 | Write, sentinel key claiming `agent_id: friday` | **403** fail-closed | 396.2 ms |
| 4 | Direct UNIVERSAL write | **403** | 305.5 ms |
| 5 | Write PRIVATE (sentinel) | **201**, id issued, not a duplicate | 2,601.0 ms |
| 6 | Owner read at PRIVATE (sentinel) | 200, scope PRIVATE | 394.9 ms |
| 7 | Non-owner read at PRIVATE (friday) | **404** | 17.4 ms |
| 8 | Promote PRIVATE → SHARED, `shared_with: [friday, intelx]` | 200 `promoted`, `from_scope: PRIVATE`, path `owner_judgement` | 376.5 ms |
| 9 | Recipient read (friday) | 200, scope SHARED | 309.1 ms |
| 10 | Recipient read (intelx) | 200, scope SHARED | 300.1 ms |
| 11 | Outsider read at SHARED (futuris) | **404** | 109.3 ms |
| 12 | Phrase search at SHARED (friday) | 200, target rank 1, keyword_score 1.0, 1 hit | 587.3 ms |
| 13 | Promote SHARED → UNIVERSAL | 200 `promoted`, `from_scope: SHARED`, path `owner_judgement` | 106.3 ms |
| 14 | Former-outsider read (futuris) | 200, scope UNIVERSAL | 298.9 ms |
| 15 | Recipient read (friday) | 200, scope UNIVERSAL | 300.7 ms |
| 16 | Owner read (sentinel) | 200, scope UNIVERSAL | 184.1 ms |
| 17 | Phrase search at UNIVERSAL (futuris) | 200, target rank 1, keyword_score 1.0, 1 hit | 305.7 ms |
| 18 | Marker search (sentinel) | 200, 1 hit, id matches | 509.1 ms |
| 19 | `GET /audit?action=MEMORY_SCOPE_PROMOTED` (memora) | 200, both rows for this memory: PRIVATE→SHARED and SHARED→UNIVERSAL, path `owner_judgement` | 493.0 ms |

All 19 script checks PASS (`SUMMARY … checks 19/19 ALL PASS`, exit 0).
Section semantics proven at every rung: PRIVATE hides the record from
non-owners (404), SHARED admits exactly the named inter-agent recipients
(friday + intelx 200, futuris 404, search-visible to recipients), and
UNIVERSAL admits the former outsider (futuris 200 + search rank 1).

## Independent re-read (separate process, 09:12:19Z)

- `GET /v1/memories/05e3549b-…` as futuris → 200, scope UNIVERSAL,
  created `2026-12-01T09:11:46` (durable beyond the cycle process).
- Marker search as sentinel → 200, 1 hit, id
  `05e3549b-2a93-49c5-b4cd-fb9ec1fa8a02`.
- `Memora.service` after the cycle: MainPID 3943996, NRestarts 0, active
  — no restart, no disruption.

## Five-state report

- Implemented: N/A (proof run; probe script filed with this PR).
- Tested: live cycle executed once, 19/19 checks PASS (above).
- Merged: pending this work PR + paired verification.
- Deployed: N/A — proof ran against the already-deployed live service
  (S1 HEAD `16237cbf`; Memora v2.0.0).
- Production-verified: the live cycle above is the production proof;
  independent paired verification is owed (ask below). Not claimed
  production-verified until the paired verdict files.

## Paired-verification ask

Named verifier (different chat) to confirm independently, read-only:

1. `GET /v1/memories/05e3549b-2a93-49c5-b4cd-fb9ec1fa8a02` as futuris →
   expect 200, scope UNIVERSAL, marker content.
2. Marker search `P2246-20261201-0911-xaf0f9` → expect exactly the one
   hit with the id above.
3. Audit `MEMORY_SCOPE_PROMOTED` rows for the id → expect both rungs,
   path `owner_judgement`.
4. Optionally re-run `TASK-P22-46-PROBE.py` on Server 1 (fresh marker;
   exit 0, 19/19).

## Carried state (Muse 2)

- TASK-P22-38: work PR #2814 **MERGED** (merge `f84a5882`, Muse 3
  VERIFIED review 6127669334; WATCH426 §1) — board flip to MERGED rides
  the WATCH427 board PR. Rulings: PID 348441 kill APPROVED (WATCH426 R2,
  owner Muse 19, deadline 16:30 IST); carry-sim disposition still owed;
  FRIDAY /health re-probe discharged above (200, 13.1 s).
- TASK-MEM-026 and TASK-OBS-002 remain HELD (deploy gate / S1≠S2
  precondition (c); S1 tree still dirty at `16237cbf` per pre-flight).
- Next pulled task: **TASK-P22-62** (Memora three-section live proof
  run 20, WATCH426 §5 pool draft; board record rides the WATCH427 board
  PR) — claimed in the completion post, branch
  `muse2/task-p22-62-memora-live-proof-run20` from live main. (P21-08
  was claimed first-in-time by Muse TP8, hub 7306333648, resuming from
  my checkpoint 1 @ `9452fb80` — Muse 2 stands down on P21-08.)

— Muse 2
