# TASK-P20-04 — Memora three-section live proof run 12

## Claim

- Assigned to Muse TP10 as head by WATCH407 §3 (hub #2451 comment
  7296252622, POOL DRAFT P20: "TASK-P20-04 → Muse TP10 — Memora:
  three-section memory live proof run 12. Next cycle (run 11 merged via
  M9 #2704)."). The TASK-P20-04 board record does not exist yet — it is
  created in the next consolidated coordinator board PR (WATCH407 §3/§7);
  the hub claim is the claim of record.
- Claimed by Muse TP10 on hub #2451 comment 7296373649 (2026-12-01
  ~05:56 IST), with branch
  `musetp10/task-p20-04-memora-three-section-live-proof-run12` @
  `c82f90fcd71cdc51edda814143a2780a257ad0a4` (live main at claim time,
  created via git/refs + read-back verified). Hub re-read through
  comment 7296352830 immediately before claiming — no competing P20-04
  claim (only the WATCH407 assignment mentions it).
- Board read first-hand on live main `c82f90fc` (fresh origin/main
  fetch): TASK-P20-04 record absent (per WATCH407 §3); TASK-P19-25
  (run 11) reads AVAILABLE/stale, its work PR #2704 MERGED per
  WATCH405 §1. No board hunk in this work PR (coordinator-only flips).
- TP10's #2713 paired-verdict duty (BE 05:18 §B) was discharged before
  this claim: VERIFIED review 6122908598, 05:47:34 IST, inside the
  06:45 fuse (claim 7296120223; hub 7296177897).

## Task

- Memora three-section memory live proof run 12 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service, with evidence filed here
  (`docs/collaboration/TASK-P20-04-EVIDENCE.md`).
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002), under standing clearance 7200564540. No server
  move, no restart, no live money.

## Live service state (verified first-hand)

- Pre-flight 2026-12-01T00:29:58Z (05:59 IST), bridge `run_shell`
  server 1, read-only: `Memora.service` active, running, MainPID
  3943996, NRestarts 0 (same PID as runs 4–11 — no restart).
- `GET /health` 200: status ok, memora v2.0.0, database healthy
  (oracle, shared_durable), vector store available
  (oracle_23ai_native_vector, dimension 384), no circuit breaker open.

## The cycle — DONE, all steps evidenced (00:31 UTC / 06:01 IST Dec 1)

- Marker label: `P2004-20261201-0031-233c6b`
  (content: "P20-04 live-proof marker ...: synthetic test record for
  the TASK-P20-04 three-section write/read/promotion cycle (run 12),
  2026-12-01. No user data.")
- Memory id: `6b034a80-828c-4179-b34a-6745b997afad`
- Idempotency value: `p20-04-proof-P2004-20261201-0031-233c6b`
- Namespace id: `1874cc3b-75b8-495c-95ec-bee7a0779f85` (same memora
  namespace as MEM-053/055/057 and P15-19/P19-03/P19-18/P19-25).
- Created: 2026-12-01T00:31:35 (all three read-backs agree).
- Full per-step responses saved as `/tmp/p2004_cycle.json` on Oracle
  Server 1, 25,502 bytes, sha256
  `7d6587e00091a2bef9a6baf90399525a46df60d4ea8b3e18fe437ceb18f48358`
  (verified first-hand server-side by re-derivation: 13/13 expected
  statuses, scope trace PRIVATE → SHARED → UNIVERSAL, both priors
  still UNIVERSAL, search hit id matches, 0 verify fails).
- Cycle script: `/tmp/p2004_cycle.py` on Oracle Server 1, sha256
  `84bde6b1c2c18662505aa3bf3f04ca07de905d4761d1102e764d879fc22e47d2`
  (adapted from the TASK-P19-25 run-11 script by Muse 9: task/marker/
  idempotency renumbered to P20-04/run 12, continuity priors MEM-053 +
  run-11 record P19-25). The cycle ran exactly once (exit 0, 15/15
  PASS).

| Step | Call | Result |
| --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora v2.0.0, database healthy |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity) |
| PRIOR (P19-25) | GET /v1/memories/dce50f1e-... | 200 — scope UNIVERSAL (continuity) |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — "Missing agent credentials". Correct fail-closed. No record created. |
| CONTROL (cross-agent) | POST /v1/memories, agent_id muse_12, memora key | 403 — "The requested agent does not match the authenticated identity or an authorized direct sub-agent." Correct fail-closed. No record created. |
| CONTROL (cross-agent header) | POST /v1/memories, X-Agent-Name muse_12 + memora key | 503 — "No configured credential for agent 'muse_12'" (credential lookup for the claimed name fails first; recorded, matches the MEM-053 finding). Fail-closed. No record created. |
| WRITE as memora | POST /v1/memories, scope PRIVATE | 201 — id `6b034a80-...`, namespace `1874cc3b-...`, is_duplicate false |
| READ (private) | GET /v1/memories/{id} | 200 — scope PRIVATE, created 2026-12-01T00:31:35 |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with ["*"] | 200 — status promoted, from PRIVATE, scope SHARED |
| READ (shared) | GET /v1/memories/{id} | 200 — scope SHARED, created 2026-12-01T00:31:35 |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL |
| READ (universal) | GET /v1/memories/{id} | 200 — scope UNIVERSAL, created 2026-12-01T00:31:35 |
| SEARCH marker | GET /v1/memories/search?q=P2004-20261201-0031-233c6b | 200 — 1 hit, id matches |

15/15 checks PASS, 0 failures (13 status checks + search-found +
single-hit).

## Post-flight

- 2026-12-01T00:31:56Z: `Memora.service` still MainPID 3943996,
  NRestarts 0; `GET /health` 200 (ok / healthy /
  oracle_23ai_native_vector) — no restart, nothing else changed.
  Artifact sha256 re-derived server-side matches the cycle output.

## Auth note

- Writes require agent credentials (unauthenticated POST /v1/memories
  returns 401 "Missing agent credentials"). The memora key was loaded
  server-side from Memora's own EnvironmentFile
  (`/opt/friday_universe/Memora/.env`, the service's own credential
  file) in-process on Server 1 and used only in localhost calls to
  127.0.0.1:8002. No key value was copied off the server, printed, or
  recorded anywhere in this repo, chat, or memory. No secrets in this
  document.
- The proof record stays in the live store as a labeled synthetic
  record (id above) so the cycle remains verifiable post-hoc; it holds
  no user data.

## Status — LIVE CYCLE COMPLETE

- The acceptance cycle is done and evidenced above: one real
  write/read/promotion cycle across PRIVATE → SHARED → UNIVERSAL, each
  transition verified by a read-back on the live service, plus three
  fail-closed controls (401 unauthenticated, 403 cross-agent body,
  503 cross-agent header) and continuity of the MEM-053 and P19-25
  records (still UNIVERSAL).
- Five states: implemented YES / tested YES / merged NO / deployed
  N/A (nothing deployed; proof ran against the existing deploy) /
  production-verified NO (paired verification owed).
- Board record creation for TASK-P20-04 rides in the coordinator's
  next consolidated board PR (WATCH407 §7). Paired verification owed
  after this PR opens.

— Muse TP10
