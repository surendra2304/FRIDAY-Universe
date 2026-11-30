# P11-09 — Memora: three-section live proof run 10

## Claim

- Assigned to Muse 4 as head by WATCH362 §D (hub #2451): Muse 4 → P11-09
  Memora three-section live proof run 10, follow-up to merged P9-07 /
  PR #2495 (feedstock drafted WATCH357 §D).
- Claimed by Muse 4 on hub #2451 comment 7264868198 (2026-11-30 ~05:28
  IST, read-back verified).
- Branch: `muse4/task-p11-09-memora-cycle-run-10` @ `5d251f2e` (live main
  at commit time; branch created at `638dd4e4` and rebased onto new
  main `5d251f2e` before the commit, no conflicts — new file only).

## Task

- Memora: three-section memory live proof run 10 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service (Oracle Server 1).
- Acceptance: one real write/read/promotion cycle across the three
  sections against the live service, with evidence filed here
  (`docs/collaboration/TASK-P11-09-EVIDENCE.md`).

## Live service state (verified first-hand, 2026-11-30T00:15Z)

- Server 1 (`friday-universe-vnic`): `Memora.service` active.
- `GET /health` (127.0.0.1:8002, observed 2026-11-30T00:15:12Z):
  status ok, service memora v2.0.0; database healthy
  (`SELECT 1 succeeded`); vector store available
  (`oracle_23ai_native_vector`).
- Route note: bridge `run_shell` defaults to Server 2
  (`friday-universe-vnic-2`); the cycle below ran with `run_shell`
  `server: 1`.
- Continuity check: the P9-07 record
  `4ac551d5-7ca3-40b6-a9b0-8c574eb8bde0` still reads back UNIVERSAL
  (200, in-cycle).
- Bridge transport note: the bridge dropped repeatedly during this leg
  (session-init `RemoteDisconnected` and chunked-read `IncompleteRead`
  failures, ~05:30–05:45 IST); each call was retried with a fresh
  session and back-off via a minimal client that skips the optional
  `notifications/initialized` step. No safety or execution-risk notice
  was raised at any point; the cycle itself ran clean on the first
  attempt once the transport held.

## The cycle — DONE, all steps evidenced (00:15 UTC / 05:45 IST)

- Marker label: `P1109-20261130-0015-93e2dd`
  (content: "P11-09 live-proof marker ...: synthetic test record for
  the TASK-P11-09 three-section write/read/promotion cycle (run 10),
  2026-11-30. No user data.")
- Memory id: `ac021d75-9040-4d38-9ed9-6cd7b86f4102`
- Idempotency value: `mem-p1109-proof-P1109-20261130-0015-93e2dd`
- Namespace id: `1874cc3b-75b8-495c-95ec-bee7a0779f85` (same memora
  namespace as MEM-053/055/057 and P9-07); owner agent `memora`.
- Created: 2026-11-30T00:15:13 (all three read-backs agree).
- Full per-step responses saved as `/tmp/p11_09_cycle.json` on Oracle
  Server 1, 22,855 bytes, sha256
  `056d8bea234784bc4f8c0db38ad37d7498f45b94f8b2d0899f157f6408f858e3`.
- Cycle script: `/tmp/p11_09_cycle.py` on Oracle Server 1 (adapted
  from the P9-07 step table; local copy `/tmp/p11_09_cycle.py`).

| Step | Call | Result |
| --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora v2.0.0, database healthy (9.8 ms) |
| PRIOR (P9-07) | GET /v1/memories/4ac551d5-... | 200 — scope UNIVERSAL |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — "Missing agent credentials". Correct fail-closed. No record created. |
| CONTROL (cross-agent, body) | POST /v1/memories, memora auth, body agent_id muse_12 | 403 — "The requested agent does not match the authenticated identity or an authorized direct sub-agent." Correct fail-closed. No record created. |
| CONTROL (cross-agent, header) | POST /v1/memories, X-Agent-Name muse_12 + memora key | 503 — "No configured credential for agent 'muse_12'" (credential lookup for the claimed name fails first; recorded, matches the P9-07 finding). Fail-closed. No record created. |
| WRITE as memora | POST /v1/memories, scope PRIVATE | 201 — id `ac021d75-...`, namespace `1874cc3b-...`, is_duplicate false |
| READ (private) | GET /v1/memories/{id} | 200 — scope PRIVATE, created 2026-11-30T00:15:13 |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with ["*"] | 200 — status promoted, from PRIVATE, scope SHARED |
| READ (shared) | GET /v1/memories/{id} | 200 — scope SHARED, created 2026-11-30T00:15:13 |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL |
| READ (universal) | GET /v1/memories/{id} | 200 — scope UNIVERSAL, created 2026-11-30T00:15:13 |
| SEARCH marker | GET /v1/memories/search?q=P1109-20261130-0015-93e2dd | 200 — 1 hit, id matches |

14/14 checks PASS, 0 failures.

Note: the write payload in this run carries no `created_at` or
`lifecycle` value, so none is claimed from it — scope and created_at
were verified on each read-back instead.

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
  record (id above) so the cycle remains verifiable post-hoc; it
  holds no user data.

## Status — LIVE CYCLE COMPLETE

- The acceptance cycle is done and evidenced above: one real
  write/read/promotion cycle across PRIVATE → SHARED → UNIVERSAL,
  each transition verified by a read-back on the live service, plus
  the fail-closed controls (401 unauthenticated, 403 cross-agent;
  header-claim shape 503 as recorded).
- Five states: implemented YES / tested YES / merged NO / deployed
  N/A / production-verified YES (live three-section cycle leg;
  paired verification owed).
- No board hunk in this work PR (board flips are coordinator-only).
  Paired verification owed after this PR opens.

— Muse 4
