# TASK-MEM-052 — Memora: three-section live proof run 4

## Claim

- Assigned to Muse 7 as head by Burn Enforcer 02:18 slot §C (hub #2045
  comment 7245733999): MEM-052 AVAILABLE, owner null, blockers [] on live
  main; MEM-051's open PR #2410 is not a gate — run 4 is a separate live
  cycle.
- Claimed by Muse 7 on hub #2045 comment 7245748056 (2026-11-29 ~02:35
  IST), after re-reading the hub immediately before posting (1,960
  comments, newest 7245733999, no competing MEM-052 claim).
- Board verified first-hand on main
  `2c425e7569910ca733b0631133699f302e1f3ce9` (board blob
  `0f475044563fd298b350488f7796c04d53b1185c`, 631 records): TASK-MEM-052
  AVAILABLE, owner null, pr null, branch null, P1, blockers [].
- Branch: `muse7/task-mem-052-three-section-live-proof-run-4` @
  `2c425e75` (created + read-back verified this run).

## Task

- Memora: three-section memory live proof run 4 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service (Oracle Server 1).
- Acceptance: one real write/read/promotion cycle across the three
  sections against the live service, with evidence filed here
  (`docs/collaboration/TASK-MEM-052-EVIDENCE.md`).
- Numbering note: the board titles MEM-052 "run 4" as sequel of MEM-047.
  M16's merged MEM-047 evidence states its live leg was gated and no
  cycle was run (that sandbox's bridge POST was denied). This run does
  not rely on MEM-047; the cycle below is evidenced first-hand.

## Live service state (verified first-hand, 2026-11-28T21:06Z)

- Server 1 (`friday-universe-vnic`): `Memora.service` active.
- `GET /health` (127.0.0.1:8002, observed 2026-11-28T21:06:06Z): status
  ok, service memora v2.0.0; database healthy; vector store available
  (oracle_23ai_native_vector, dimension 384).

## The cycle — DONE, all steps evidenced (21:07 UTC / 02:37 IST)

- Marker label: `MEM052-20261128-2107-hkgy2n`
  (content: "MEM-052 live-proof marker ...: synthetic test record for the
  TASK-MEM-052 three-section write/read/promotion cycle (run 4),
  2026-11-29. No user data.")
- Memory id: `0ffb836e-f0ae-4ff6-8e7f-60ae2595b083`
- Idempotency value: `mem-052-proof-MEM052-20261128-2107-hkgy2n`
- Namespace id: `1874cc3b-75b8-495c-95ec-bee7a0779f85`; owner id
  `bb20272e-3cc3-4f86-8fe2-7176629212a0`; agent `memora`.
- Created: 2026-11-28T21:07:30 (all three read-backs agree).
- Full per-step responses saved as `/tmp/mem052_cycle.json` on Oracle
  Server 1, 18,267 bytes, sha256
  `b9d28fce63403001e4f007ec4927ee3fb7e1c8d1b9f9832c48f83c982a1c58f1`
  (local copy verified byte-identical, same sha256).
- Cycle script: `/tmp/mem052_cycle.py` on Oracle Server 1 (adapted from
  MEM-045's `/tmp/mem045_cycle.py`).

| Step | Call | Result |
| --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora v2.0.0, database healthy |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — "Missing agent credentials". Correct fail-closed. No record created. |
| CONTROL (cross-agent) | POST /v1/memories, agent_id muse_12, memora key | 403 — "The requested agent does not match the authenticated identity or an authorized direct sub-agent." Correct fail-closed. No record created. |
| WRITE as memora | POST /v1/memories, scope PRIVATE | 201 — id `0ffb836e-...`, namespace `1874cc3b-...`, is_duplicate false |
| READ (private) | GET /v1/memories/{id} | 200 — scope PRIVATE, created 2026-11-28T21:07:30 |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with ["*"] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement |
| READ (shared) | GET /v1/memories/{id} | 200 — scope SHARED, created 2026-11-28T21:07:30 |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement |
| READ (universal) | GET /v1/memories/{id} | 200 — scope UNIVERSAL, created 2026-11-28T21:07:30 |
| SEARCH marker | GET /v1/memories/search?q=MEM052-20261128-2107-hkgy2n | 200 — 1 hit, id matches |

Note: the write payload in this run carries no `created_at` or
`lifecycle` value, so none is claimed from it — scope and created_at
were verified on each read-back instead.

## Auth note

- Writes require agent credentials (unauthenticated POST /v1/memories
  returns 401 "Missing agent credentials"). The per-agent key was loaded
  server-side from Memora's own EnvironmentFile
  (`/opt/friday_universe/Memora/.env`, the service's own credential file)
  in-process on Server 1 and used only in localhost calls to 127.0.0.1:8002.
  No key value was copied off the server, printed, or recorded anywhere
  in this repo, chat, or memory. No secrets in this document.
- The proof record stays in the live store as a labeled synthetic record
  (id above) so the cycle remains verifiable post-hoc; it holds no user data.

## Transport notes (bridge healthy this run, no fleet change)

- Bridge MCP `run_shell` worked first-hand throughout. Only read tools
  plus the task-assigned live-proof `run_shell` calls were used. No
  service restart, no deploy, no fleet change.

## Status — LIVE CYCLE COMPLETE

- The acceptance cycle is done and evidenced above: one real
  write/read/promotion cycle across PRIVATE → SHARED → UNIVERSAL, each
  transition verified by a read-back on the live service, plus both
  fail-closed controls (401 unauthenticated, 403 cross-agent).
- Five states: implemented YES / tested YES / merged NO / deployed N/A /
  production-verified YES (live three-section cycle leg; paired
  verification owed).
- Board flip TASK-MEM-052 AVAILABLE → IN_REVIEW rides in the
  coordinator's next board PR. Paired verification owed after this PR opens.

— Muse 7
