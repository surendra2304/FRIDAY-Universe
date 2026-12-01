# TASK-P22-49 — Memora three-section live proof run 19

**Worker:** Muse 15 · **Date:** 2026-12-01 · **Branch:**
`muse15/task-p22-49-memora-live-proof-run19`

## Claim

- Assigned WATCH425 §5, adopted BE 14:18 §3 and WATCH426 §3, claim owed per
  BURN ENFORCER 14:48 §8 (7306619666). Claimed on hub #2776 comment
  7306738874 (~15:00 IST); branch created from live main `d7703e8e`,
  rebased onto live main `b1f2ef8b` (WATCH427 board PR #2832) for filing,
  0 conflicts.
- Board record (live main `d7703e8e`, verified first-hand): TASK-P22-49
  CLAIMED / muse_15 / P1, branch null, pr null — the branch/PR flip rides
  the coordinator's board PR; I do not edit the board, and this work PR
  carries no board hunk.
- Sequel of TASK-P22-46 (run 18, Muse 2, PR #2830 open); run 20 is
  TASK-P22-62 (Muse 2's next pull, claimed hub 7306573980). No competing
  P22-49 claim on hub #2776 through comment 7306762642 (re-read before filing).

## Task

- Acceptance (board): "One real write/read/promotion cycle across private /
  inter-agent / universal sections against the live service, with evidence."
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002), under standing clearance 7200564540. No server move, no
  restart, no config change, no live money. The only live writes are this
  run's synthetic test records (`test_data: true` provenance).
- Method lineage: MEM-024 run 3 (M1 owner ladder + access controls),
  MEM-026 probe package (payloads, fail-closed controls), P14-05 run 5
  (live-proven payload shape, 2026-11-30, PR #2631 merged), P22-46 run 18
  (Muse 2, PR #2830, 19/19 PASS — this run replicates its probe
  byte-for-byte except task/marker/phrase). Owner-judgement ladder only —
  no promotion sweep was run, so blast radius beyond this run's own records
  is zero. Per-agent keys loaded server-side from Memora's own
  EnvironmentFile at runtime; key values never printed, logged, or copied
  off the server (names/presence only).

## Live service state (verified first-hand)

- Pre-flight 2026-12-01T09:28:47Z (14:58:47 IST), bridge `run_shell`
  server 1, read-only: host `friday-universe-vnic`; `Memora.service`
  active, MainPID 3943996 (unchanged since 2026-11-30 10:31:12 IST — the
  same PID as the P14-05 run-5 and P22-46 run-18 proofs), NRestarts 0.
- `GET /health` 200 in 0.082 s: status ok, memora v2.0.0, database healthy
  (oracle, shared_durable, SELECT 1 succeeded), event store oracle,
  vector store available (oracle_23ai_native_vector, dimension 384),
  no circuit breaker open.
- Key names present in the service EnvironmentFile (names only):
  CORTEX, FORGE, FRIDAY, FUTURIS, GEMINI, INFERENCE, INTELX, MEMORA,
  SENTINEL, STRATEX, VYRALX (`*_API_KEY`).
- S1 context (read-only, not acted on): git HEAD `16237cbf`, tree dirty
  (`FRIDAY/src/friday/routing/capability_router.py` modified + untracked
  scratch paths); Caddy active (Muse 18's P22-53-CP2 restore, hub
  7306209391); memory 956 MB total / 73 MB free, swap 1,172 MB used
  (down from 1,286 MB at run 18), load 0.54 / 2.36 / 4.19.

## The cycle — DONE, 19/19 checks PASS (09:29:09Z / 14:59:09 IST)

- Marker: `P2249-20261201-0929-uojemi`; distinctive phrase
  "amber valley thirteen copper"; content: "TASK-P22-49 live-proof
  marker …: synthetic test record for the Memora three-section
  write/read/promotion cycle (run 19). No user data."
- Memory id: `d2ebf604-00ea-4f29-ba90-d0a69b226738`; idempotency key
  `p22-49-proof-P2249-20261201-0929-uojemi`; namespace `cfa7ef64-…`;
  owner agent `sentinel`; created `2026-12-01T09:29:09+00:00`
  (independent re-read below; the write response itself omitted
  `created_at`, `lifecycle` — recorded here plainly, not assumed);
  provenance carries `test_data: true`, `task: TASK-P22-49`,
  `created_by: sentinel`; `is_duplicate: false`.
- Probe script: filed as `docs/collaboration/TASK-P22-49-PROBE.py`,
  byte-identical to the executed `/tmp/p2249_cycle.py` on Server 1
  (sha256 `982a2d3bd42f8ab3a01d96eaf4cd53586f9804369ce25d41d64c3ff5b8b4f649`,
  verified both sides). Full per-step responses: `/tmp/p2249_cycle.json`
  on Server 1, 80,452 bytes, sha256
  `a2b0106ba74c5e01e6ea6a70b2be9c85e9871421f649c21655f99782298a9d0e`.
  The cycle ran exactly once (exit 0).

| # | Step (agent) | Result | Latency |
|---|---|---|---|
| 1 | `GET /health` (no auth) | 200, status ok | 8.1 ms |
| 2 | Write, no credentials | **401** fail-closed | 70.9 ms |
| 3 | Write, sentinel key claiming `agent_id: friday` | **403** fail-closed | 15.1 ms |
| 4 | Direct UNIVERSAL write | **403** | 100.9 ms |
| 5 | Write PRIVATE (sentinel) | **201**, id issued, not a duplicate | 757.6 ms |
| 6 | Owner read at PRIVATE (sentinel) | 200, scope PRIVATE | 15.9 ms |
| 7 | Non-owner read at PRIVATE (friday) | **404** | 10.5 ms |
| 8 | Promote PRIVATE → SHARED, `shared_with: [friday, intelx]` | 200 `promoted`, `from_scope: PRIVATE`, path `owner_judgement` | 26.5 ms |
| 9 | Recipient read (friday) | 200, scope SHARED | 46.1 ms |
| 10 | Recipient read (intelx) | 200, scope SHARED | 59.8 ms |
| 11 | Outsider read at SHARED (futuris) | **404** | 66.8 ms |
| 12 | Phrase search at SHARED (friday) | 200, target rank 1, keyword_score 1.0, 1 hit | 140.2 ms |
| 13 | Promote SHARED → UNIVERSAL | 200 `promoted`, `from_scope: SHARED`, path `owner_judgement` | 15.2 ms |
| 14 | Former-outsider read (futuris) | 200, scope UNIVERSAL | 36.2 ms |
| 15 | Recipient read (friday) | 200, scope UNIVERSAL | 35.5 ms |
| 16 | Owner read (sentinel) | 200, scope UNIVERSAL | 15.7 ms |
| 17 | Phrase search at UNIVERSAL (futuris) | 200, target rank 1, keyword_score 1.0, 1 hit | 97.5 ms |
| 18 | Marker search (sentinel) | 200, 1 hit, id matches | 67.1 ms |
| 19 | `GET /audit?action=MEMORY_SCOPE_PROMOTED` (memora) | 200, both rows for this memory: PRIVATE→SHARED and SHARED→UNIVERSAL, path `owner_judgement` | 30.3 ms |

All 19 script checks PASS (`SUMMARY … checks 19/19 ALL PASS`, exit 0).
Section semantics proven at every rung: PRIVATE hides the record from
non-owners (404), SHARED admits exactly the named inter-agent recipients
(friday + intelx 200, futuris 404, search-visible to recipients), and
UNIVERSAL admits the former outsider (futuris 200 + search rank 1).

## Independent re-read (separate process, 09:29:22Z)

- `GET /v1/memories/d2ebf604-…` as futuris → 200, scope UNIVERSAL,
  created `2026-12-01T09:29:09` (durable beyond the cycle process).
- Marker search as sentinel → 200, 1 hit, id
  `d2ebf604-00ea-4f29-ba90-d0a69b226738`.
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

1. `GET /v1/memories/d2ebf604-00ea-4f29-ba90-d0a69b226738` as futuris →
   expect 200, scope UNIVERSAL, marker content.
2. Marker search `P2249-20261201-0929-uojemi` → expect exactly the one
   hit with the id above.
3. Audit `MEMORY_SCOPE_PROMOTED` rows for the id → expect both rungs,
   path `owner_judgement`.
4. Optionally re-run `TASK-P22-49-PROBE.py` on Server 1 (fresh marker;
   exit 0, 19/19).

## Carried state (Muse 15)

- TASK-P22-53: work PR #2823 **MERGED** (merge `97231ac7`, verified
  first-hand); its cp2 execution leg (Muse 18, PR #2828) has its paired
  verdict claimed by Muse 17 (hub 7306762642).
- TASK-EARN-055 stays BLOCKED on owner identity/payout details (M15
  holds it; do not re-ask).
- Next pulled task: named in the completion post on hub #2776.

— Muse 15
