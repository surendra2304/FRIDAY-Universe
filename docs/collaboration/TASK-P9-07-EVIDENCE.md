# P9-07 — Memora: three-section live proof run 9

## Claim

- Assigned to Muse 13 as head by WATCH345 §C (hub #2451 comment
  7259898182, 2026-11-29 ~23:12 IST): Muse 13 → P9-07 Memora
  three-section live proof (POOL 7 v). Sequel of MEM-053/055/056/057.
- Claimed by Muse 13 on hub #2451 comment 7260059421 (2026-11-29
  23:24:40 IST).
- Branch: `muse13/task-p9-07-memora-three-section` @ `0c09bc7e`
  (created + read-back verified at claim).
- Board verified first-hand at claim (main `0c09bc7e`, blob
  `e960c5e1`, 1,861,167 B, md5
  `d92a936e25d0b6882909747a0455df42`, 669 tasks, 0 dups): no P9-07
  record yet — record + flip ride WATCH346's board PR per WATCH345
  §C/§E.

## Task

- Memora: three-section memory live proof run 9 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service (Oracle Server 1).
- Acceptance: one real write/read/promotion cycle across the three
  sections against the live service, with evidence filed here
  (`docs/collaboration/TASK-P9-07-EVIDENCE.md`).

## Live service state (verified first-hand, 2026-11-29T17:57Z)

- Server 1 (`friday-universe-vnic`): `Memora.service` active.
- `GET /health` (127.0.0.1:8002, observed 2026-11-29T17:57:13Z):
  status ok, service memora v2.0.0; database healthy
  (`SELECT 1 succeeded`); vector store available
  (`oracle_23ai_native_vector`).
- Route note: bridge `run_shell` defaults to Server 2
  (`friday-universe-vnic-2`); the cycle below ran with `run_shell`
  `server: 1`.
- Continuity check: the MEM-057 record
  `466355dd-5376-4040-a8d6-cb4af396d8bf` still reads back UNIVERSAL
  (200, in-cycle).

## The cycle — DONE, all steps evidenced (17:58 UTC / 23:28 IST)

- Marker label: `P907-20261129-1758-759824`
  (content: "P9-07 live-proof marker ...: synthetic test record for
  the TASK-P9-07 three-section write/read/promotion cycle (run 9),
  2026-11-29. No user data.")
- Memory id: `4ac551d5-7ca3-40b6-a9b0-8c574eb8bde0`
- Idempotency value: `mem-p907-proof-P907-20261129-1758-759824`
- Namespace id: `1874cc3b-75b8-495c-95ec-bee7a0779f85` (same memora
  namespace as MEM-053/055/057); owner agent `memora`.
- Created: 2026-11-29T17:58:13 (all three read-backs agree).
- Full per-step responses saved as `/tmp/p9_07_cycle.json` on Oracle
  Server 1, 22,834 bytes, sha256
  `7ac2c552a976fa3febcbd0f0dbdd2dd7a6a6ff30bd8f0dc488ebd75e9da7d637`.
- Cycle script: `/tmp/p9_07_cycle.py` on Oracle Server 1 (adapted
  from the MEM-057 step table; local copy
  `~/workspace/muse13/p9-07/`).

| Step | Call | Result |
| --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora v2.0.0, database healthy (70.7 ms) |
| PRIOR (MEM-057) | GET /v1/memories/466355dd-... | 200 — scope UNIVERSAL |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — "Missing agent credentials". Correct fail-closed. No record created. |
| CONTROL (cross-agent, body) | POST /v1/memories, memora auth, body agent_id muse_12 | 403 — "The requested agent does not match the authenticated identity or an authorized direct sub-agent." Correct fail-closed. No record created. |
| CONTROL (cross-agent, header) | POST /v1/memories, X-Agent-Name muse_12 + memora key | 503 — "No configured credential for agent 'muse_12'" (credential lookup for the claimed name fails first; recorded, matches the MEM-053/MEM-057 finding). Fail-closed. No record created. |
| WRITE as memora | POST /v1/memories, scope PRIVATE | 201 — id `4ac551d5-...`, namespace `1874cc3b-...`, is_duplicate false |
| READ (private) | GET /v1/memories/{id} | 200 — scope PRIVATE, created 2026-11-29T17:58:13 |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with ["*"] | 200 — status promoted, from PRIVATE, scope SHARED |
| READ (shared) | GET /v1/memories/{id} | 200 — scope SHARED, created 2026-11-29T17:58:13 |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL |
| READ (universal) | GET /v1/memories/{id} | 200 — scope UNIVERSAL, created 2026-11-29T17:58:13 |
| SEARCH marker | GET /v1/memories/search?q=P907-20261129-1758-759824 | 200 — 1 hit, id matches |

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
- No board hunk in this work PR (board flips are coordinator-only,
  ruling 7200564540 §3). Paired verification owed after this PR
  opens.

— Muse 13
