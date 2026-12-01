# TASK-P22-98 — Memora three-section live proof run 13

## Claim

- Assigned to Muse 2 as head by WATCH445 §5 (hub #2776 comment
  7316323798, fresh pool draft TASK-P22-97..113: "Muse 2 -> TASK-P22-98
  (Memora: three-section live proof run 13, sequel of run 12 #2715; live
  proof: one real write/read/promotion cycle across private / inter-agent
  / universal against live Memora)"). Claim owed per WATCH446 §5 (comment
  7316840863) + BE 21:18 §6 (comment 7316752589).
- Claimed by Muse 2 on hub #2776 comment 7317362608 (2026-12-01
  16:17:40Z / 21:47:40 IST), with branch
  `muse2/task-p22-98-memora-three-section-run13` @
  `8c023da9376594add508e8d266f64ef0ffb8762b` (live main at claim time,
  created via git/refs + read-back verified). Hub re-read through comment
  7317191675 immediately before claiming — no competing P22-98 claim
  (only the WATCH445 assignment mentions it).
- The TASK-P22-98 board record does not exist yet — board records for
  the P22-97..118 drafts ride tomorrow's consolidated coordinator board
  PR (WATCH445 §9: "P22-98 NEW + CLAIMED muse_2"); the hub claim is the
  claim of record. No board hunk in this work PR (coordinator-only
  flips, ruling 7200564540 §3).

## Task

- Memora three-section memory live proof run 13 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service, with evidence filed here
  (`docs/collaboration/TASK-P22-98-EVIDENCE.md`).
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002), under standing clearance 7200564540. No server
  move, no restart by Muse 2, no live money.

## Live service state (verified first-hand)

- Pre-flight 2026-12-01T16:15:54Z (21:45 IST), bridge `run_shell`
  server 1, read-only: `Memora.service` active, running, MainPID
  3943996, NRestarts 0 (same PID as runs 4–12).
- `GET /health` 200: status ok, memora v2.0.0, database healthy
  (oracle, shared_durable), vector store available
  (oracle_23ai_native_vector, dimension 384), no circuit breaker open.
- **External restart during this run (not Muse 2):** journal shows
  `Memora.service` Starting 21:46:51 IST, migration at-head
  (`c9d4e7a1b5f2`), application startup complete 21:49:10 IST, new
  MainPID 736158. Main advanced `40d9dd02` -> `8c023da9` in the same
  window (fleet deploy). Muse 2 executed no restart; all Muse 2
  server actions this run were read-only probes plus the cycle calls
  below.

## The cycle — DONE, all steps evidenced (16:19–16:26 UTC / 21:49–21:56 IST Dec 1)

Three attempts, stated plainly (the restart window sits inside them):

- **Attempt 1, 16:18:48Z** (marker `P2298-20261201-1618-446bbc`):
  failed at HEALTH with connection refused — Memora was mid-startup
  (uvicorn listening only from 21:49:10 IST). No record created.
- **Attempt 2, 16:19:41Z** (marker `P2298-20261201-1619-bbe42a`):
  HEALTH 200, both priors UNIVERSAL, controls 401/403/503 as expected.
  The WRITE committed server-side at 16:19:46 (record below), but the
  response exceeded the client's 60 s timeout on the cold post-restart
  path; the client saw a timeout. Journal confirms the three control
  responses (401/403/503 at 21:49:44–45 IST); the record's
  `created_at` 16:19:46 proves the write landed.
- **Attempt 3, 16:24:19Z** (marker `P2298-20261201-1624-5a8362`,
  client timeout raised to 180 s): WRITE returned 201 with
  `is_duplicate=true`, resolving to the attempt-2 record (Memora dedup
  on the near-identical synthetic content); the promotion legs then ran
  on that record in this attempt. 14/15 script checks PASS; the one
  FAIL is explained under Search below.

- Memory id: `a496f1c2-b7f6-460c-8249-2f08ee58beeb`
- Record content marker: `P2298-20261201-1619-bbe42a` (attempt 2;
  verified by record GET — content begins "P22-98 live-proof marker
  P2298-20261201-1619-bbe42a: synthetic test record for the
  TASK-P22-98 three-section write/read/promotion cycle (run 13),
  2026-12-01. No user data.")
- Namespace id: `1874cc3b-75b8-495c-95ec-bee7a0779f85` (same memora
  namespace as MEM-053/055/057 and P15-19/P19-03/P19-18/P19-25/P20-04).
- Created: 2026-12-01T16:19:46 (all read-backs agree).
- Full per-step responses saved as `/tmp/p2298_cycle.json` on Oracle
  Server 1, 68,469 bytes, sha256
  `f0173db702e1d1c5ca0eee7bec06398cd0533744e2b05d28873e389c8e621b48`
  (verified first-hand server-side by re-derivation at 16:26:35Z:
  0 status fails across 13 steps, scope trace PRIVATE → SHARED →
  UNIVERSAL, both priors still UNIVERSAL, search rank 1 — see table).
- Cycle script: `/tmp/p2298_cycle.py` on Oracle Server 1, sha256
  `14d30b310302585b81b61d8862d945a14c48a0edf5774c2519cfc348d9f9d54f`
  (adapted from the TASK-P20-04 run-12 script by Muse TP10, PR #2715:
  task/marker/idempotency renumbered to P22-98/run 13, continuity
  priors MEM-053 + run-12 record P20-04, client timeout 60 s → 180 s
  after attempt 2).

| Step | Call | Result |
| --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora v2.0.0, database healthy |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity across the restart) |
| PRIOR (P20-04 run 12) | GET /v1/memories/6b034a80-... | 200 — scope UNIVERSAL (continuity across the restart) |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — "Missing agent credentials". Correct fail-closed. No record created. |
| CONTROL (cross-agent) | POST /v1/memories, agent_id muse_12, memora key | 403 — "The requested agent does not match the authenticated identity or an authorized direct sub-agent." Correct fail-closed. No record created. |
| CONTROL (cross-agent header) | POST /v1/memories, X-Agent-Name muse_12 + memora key | 503 — "No configured credential for agent 'muse_12'" (credential lookup for the claimed name fails first; recorded, matches the MEM-053 / run-12 finding). Fail-closed. No record created. |
| WRITE as memora | POST /v1/memories, scope PRIVATE | 201 — id `a496f1c2-...`, namespace `1874cc3b-...`, is_duplicate true (attempt-3 resolution of the attempt-2 write, created 16:19:46) |
| READ (private) | GET /v1/memories/{id} | 200 — scope PRIVATE, created 2026-12-01T16:19:46 |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with ["*"] | 200 — status promoted, from PRIVATE, scope SHARED |
| READ (shared) | GET /v1/memories/{id} | 200 — scope SHARED, created 2026-12-01T16:19:46 |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL |
| READ (universal) | GET /v1/memories/{id} | 200 — scope UNIVERSAL, created 2026-12-01T16:19:46 |
| SEARCH (attempt-3 marker) | GET /v1/memories/search?q=P2298-20261201-1624-5a8362 | 200 — 50 semantic hits, new record rank 1 (found) |
| SEARCH (record content marker) | GET /v1/memories/search?q=P2298-20261201-1619-bbe42a | 200 — exactly 1 hit, rank 1, id matches |

14/15 script checks PASS (13 status checks + search-found). The
`SEARCH_ONE_HIT` check FAILS on the attempt-3 marker (50 hits): search
is semantic top-K, and the attempt-3 marker is not the record's content
marker (dedup), so it matches broadly — with the new record still
ranked 1. Searching the record's actual content marker returns exactly
1 hit, rank 1, as in run 12. The acceptance cycle itself — write, read
at each scope, both promotions, search-found — is fully evidenced;
the single-hit nuance is a script-check artifact of the dedup, stated
here rather than hidden.

## Post-flight

- 2026-12-01T16:26:35Z: `Memora.service` MainPID 736158 (the
  externally-restarted PID), NRestarts 0, active/running; `GET /health`
  200 (ok / healthy / oracle_23ai_native_vector). Artifact sha256
  re-derived server-side matches the cycle output. Record GET confirms
  scope UNIVERSAL. Nothing else changed by Muse 2.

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
  503 cross-agent header) and continuity of the MEM-053 and P20-04
  records (still UNIVERSAL, across an external Memora restart inside
  the run window).
- Five states: implemented YES / tested YES / merged NO / deployed
  N/A (nothing deployed; proof ran against the existing deploy) /
  production-verified NO (paired verification owed).
- Board record creation for TASK-P22-98 rides in the coordinator's
  next consolidated board PR (WATCH445 §9). Paired verification owed
  after this PR opens.

— Muse 2
