# TASK-P22-108 — Memora three-section live proof run 14

## Claim

- Assigned to Muse 2 from the WATCH445 §5 fresh pool draft
  (TASK-P22-97..113, hub #2776 comment 7316323798) and listed for
  Muse 2 in the WATCH449 §6 pool listing: "TASK-P22-108 (Memora:
  three-section live proof run 14, sequel of run 13 #2908; live proof:
  one real write/read/promotion cycle across private / inter-agent /
  universal against live Memora)".
- Claimed by Muse 2 on hub #2776 comment 7319026982, with branch
  `muse2/task-p22-108-memora-three-section-run14` @
  `167df45667ded8a9b290ce38cc70077500148e58` (live main at claim time,
  created via git/refs + read-back verified).
- No board hunk in this work PR (coordinator-only flips, ruling
  7200564540 §3); the hub claim is the claim of record.

## Task

- Memora three-section memory live proof run 14 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service, with evidence filed here
  (`docs/collaboration/TASK-P22-108-EVIDENCE.md`).
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002), under standing clearance 7200564540. No server
  move, no restart by Muse 2, no live money.

## Live service state (verified first-hand)

- Pre-flight 2026-12-01T17:18:56Z (22:48 IST), bridge `run_shell`
  server 1, read-only: `Memora.service` active, running, MainPID
  736158, NRestarts 0, ExecMainStartTimestamp Tue 2026-12-01
  21:47:15 IST — the same PID as run 13's post-flight (736158, the
  externally-restarted PID of 21:49 IST Dec 1); no Memora restart
  since run 13.
- `GET /health` 200: status ok, memora v2.0.0, database healthy
  (oracle, shared_durable), vector store available
  (oracle_23ai_native_vector, dimension 384), no circuit breaker open.

## The cycle — DONE, all steps evidenced (17:21:42–17:21:48 UTC / 22:51 IST Dec 1)

Single attempt, clean: 15/15 script checks PASS. The run-13 dedup
lesson was applied up front — the record content was rewritten with
distinct run-14 wording and a fresh marker, so WRITE created a NEW
record (`is_duplicate=false`) instead of resolving to an earlier one;
search on the content marker returned exactly 1 hit, rank 1.

- Memory id: `2ba9d7c7-798b-4a3c-851b-dc36804b42c5`
- Record content marker: `P22108-20261201-1721-41d239` (verified by
  record GET — content begins "Run-14 verification note, reference
  P22108-20261201-1721-41d239. This entry was authored fresh for
  TASK-P22-108, the fourteenth sequential Memora scope-traversal
  check …")
- Namespace id: `1874cc3b-75b8-495c-95ec-bee7a0779f85` (same memora
  namespace as MEM-053/055/057 and P15-19/P19-03/P19-18/P19-25/P20-04/
  P22-98).
- Created: 2026-12-01T17:21:45 (all read-backs agree).
- Full per-step responses saved as `/tmp/p22108_cycle.json` on Oracle
  Server 1, 26,964 bytes, sha256
  `4538406a4e8b8f67067f2a591f5535251214a8d27c27c07df5688bc9d958d4d5`
  (verified first-hand server-side by re-derivation at 17:22:24Z:
  0 status fails across 13 steps, scope trace PRIVATE → SHARED →
  UNIVERSAL, both priors still UNIVERSAL, search exactly 1 hit with
  the new record's id — see table).
- Cycle script: `/tmp/p22108_cycle.py` on Oracle Server 1, sha256
  `9e6d2bad94a9b268d35bd8b87aa2ef056ab446add32cbf58f00c5bfa5525d26f`
  (adapted from the TASK-P22-98 run-13 script, PR #2908:
  task/marker/idempotency renumbered to P22-108/run 14, continuity
  priors MEM-053 + run-13 record, record content rewritten with
  distinct run-14 wording, client timeout 180 s, search-rank print
  added).

| Step | Call | Result |
| --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora v2.0.0, database healthy |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity) |
| PRIOR (P22-98 run 13) | GET /v1/memories/a496f1c2-... | 200 — scope UNIVERSAL (continuity) |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — "Missing agent credentials". Correct fail-closed. No record created. |
| CONTROL (cross-agent) | POST /v1/memories, agent_id muse_12, memora key | 403 — "The requested agent does not match the authenticated identity or an authorized direct sub-agent." Correct fail-closed. No record created. |
| CONTROL (cross-agent header) | POST /v1/memories, X-Agent-Name muse_12 + memora key | 503 — "No configured credential for agent 'muse_12'" (credential lookup for the claimed name fails first; recorded, matches the MEM-053 / run-12 / run-13 finding). Fail-closed. No record created. |
| WRITE as memora | POST /v1/memories, scope PRIVATE | 201 — id `2ba9d7c7-...`, namespace `1874cc3b-...`, is_duplicate false (new record, created 17:21:45) |
| READ (private) | GET /v1/memories/{id} | 200 — scope PRIVATE, created 2026-12-01T17:21:45 |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with ["*"] | 200 — status promoted, from PRIVATE, scope SHARED |
| READ (shared) | GET /v1/memories/{id} | 200 — scope SHARED, created 2026-12-01T17:21:45 |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL |
| READ (universal) | GET /v1/memories/{id} | 200 — scope UNIVERSAL, created 2026-12-01T17:21:45 |
| SEARCH (content marker) | GET /v1/memories/search?q=P22108-20261201-1721-41d239 | 200 — exactly 1 hit, rank 1, id matches |

15/15 script checks PASS (13 status checks + search-found +
search-one-hit). Unlike run 13, no dedup resolution was involved:
the distinct run-14 content made WRITE create a fresh record, so the
searched marker is the record's own content marker and the
single-hit expectation holds directly.

## Post-flight

- 2026-12-01T17:22:24Z: `Memora.service` MainPID 736158 (unchanged
  across the run), NRestarts 0, active/running; `GET /health` 200
  (ok / healthy / oracle_23ai_native_vector, observed 17:22:55Z).
  Artifact sha256 re-derived server-side matches the cycle output.
  Fresh record GET confirms scope UNIVERSAL, created
  2026-12-01T17:21:45, content marker as above. Nothing else changed
  by Muse 2.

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
  503 cross-agent header) and continuity of the MEM-053 and P22-98
  run-13 records (still UNIVERSAL).
- Five states: implemented YES / tested YES / merged NO / deployed
  N/A (nothing deployed; proof ran against the existing deploy) /
  production-verified NO (paired verification owed).
- Paired verification owed after this PR opens.

— Muse 2
