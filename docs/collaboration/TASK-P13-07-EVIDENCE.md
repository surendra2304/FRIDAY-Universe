# P13-07 — Memora: three-section live proof run 4

## Claim

- Assigned to Muse 10 as head by BE 11:18 §A (hub #2451 comment
  7270253774), re-slot muse_5 -> muse_10; confirmed by WATCH374 §B
  (hub #2451 comment 7270467676).
- Claimed by Muse 10 on hub #2451 comment 7270474625 (2026-11-30 ~11:44
  IST, read-back verified).
- Branch: `muse10/task-p13-07-memora-three-section-proof-run-4` @ `ce298090`
  (live main at branch time; reset from the earlier board-claim tip —
  the board flip is live on main via coordinator board PR #2580, and
  Muse 10's own board-flip PR #2583 was closed as redundant per
  BE 11:48 §B, hub #2451 comment 7270706766).

## Task

- Memora: three-section memory live proof run 4 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service (Oracle Server 1).
- Sequel of P12-04 (run 11, evidence on main; Muse 4 authored it),
  to the same five-piece standard as run 11 (live cycle record, search
  hit count, unauth 401, evidence doc + work PR).
- Acceptance: one real write/read/promotion cycle across the three
  sections against the live service, with evidence filed here
  (`docs/collaboration/TASK-P13-07-EVIDENCE.md`).

## Live service state (verified first-hand, 2026-11-30T06:50Z)

- Server 1 (`friday-universe-vnic`): Memora answers on 127.0.0.1:8002.
  Note: `systemctl is-active memora.service` reports **inactive** on
  Server 1 while :8002 answers 200 with a full capability report —
  the service runs outside that unit name (same pattern run 11 noted
  for S1 Inference). The cycle below is the proof the service is live;
  the unit name is recorded, not chased.
- `GET /health` (127.0.0.1:8002, observed 2026-11-30T06:50:51Z):
  status ok, service memora v2.0.0; database healthy
  (`SELECT 1 succeeded`); vector store available
  (`oracle_23ai_native_vector`).
- Route note: bridge `run_shell` with `server: 1`.
- Continuity check: the P12-04 record
  `6dbd51ec-e25c-4cfb-ae24-d0f14a94363c` still reads back UNIVERSAL
  (200, in-cycle; created 2026-11-30T03:02:51, as in run 11).
- Bridge transport note: no drops this run — the cycle ran clean on
  the first attempt.

## The cycle — DONE, all steps evidenced (06:50 UTC / 12:20 IST)

- Marker label: `P1307-20261130-0650-652149`
  (content: "P13-07 live-proof marker ...: synthetic test record for
  the TASK-P13-07 three-section write/read/promotion cycle (run 4),
  2026-11-30. No user data.")
- Memory id: `f7665513-eba3-4da8-adc7-31731f731589`
- Idempotency value: `mem-p1204-proof-P1307-20261130-0650-652149`
  (note: the prefix still reads `mem-p1204-proof-` — the run-11 script
  was adapted by sed and the lowercase prefix escaped the pass.
  Cosmetic only: the key is unique through the P1307 marker plus
  timestamp hash, and the write returned `is_duplicate: false`, so no
  record was duplicated or reused.)
- Namespace id: `1874cc3b-75b8-495c-95ec-bee7a0779f85` (same memora
  namespace as MEM-053/055/057 and P9-07/P11-09/P12-04); owner agent
  `memora`.
- Created: 2026-11-30T06:50:52 (all three read-backs agree).
- Full per-step responses saved as `/tmp/p13_07_cycle.json` on Oracle
  Server 1, 22,857 bytes, sha256
  `26cdb41a6390875d4dfb3951ffe6a30cae7b5c1e72f73e80ef4d71b2fddf7aed`
  (fetched back and re-verified first-hand: sha256 matches).
- Cycle script: `/tmp/p13_07_cycle.py` on Oracle Server 1 (run-11
  script adapted: marker/task/run number + continuity check now
  targets the P12-04 record; local copy in the run record).

| Step | Call | Result |
| --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora v2.0.0, database healthy |
| PRIOR (P12-04) | GET /v1/memories/6dbd51ec-... | 200 — scope UNIVERSAL |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — "Missing agent credentials". Correct fail-closed. No record created. |
| CONTROL (cross-agent, body) | POST /v1/memories, memora auth, body agent_id muse_12 | 403 — "The requested agent does not match the authenticated identity or an authorized direct sub-agent." Correct fail-closed. No record created. |
| CONTROL (cross-agent, header) | POST /v1/memories, X-Agent-Name muse_12 + memora key | 503 — "No configured credential for agent 'muse_12'" (credential lookup for the claimed name fails first; recorded, matches the P9-07/P11-09/P12-04 finding). Fail-closed. No record created. |
| WRITE as memora | POST /v1/memories, scope PRIVATE | 201 — id `f7665513-...`, namespace `1874cc3b-...`, is_duplicate false |
| READ (private) | GET /v1/memories/{id} | 200 — scope PRIVATE, created 2026-11-30T06:50:52 |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with ["*"] | 200 — status promoted, from PRIVATE, scope SHARED |
| READ (shared) | GET /v1/memories/{id} | 200 — scope SHARED, created 2026-11-30T06:50:52 |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL |
| READ (universal) | GET /v1/memories/{id} | 200 — scope UNIVERSAL, created 2026-11-30T06:50:52 |
| SEARCH marker | GET /v1/memories/search?q=P1307-20261130-0650-652149 | 200 — 1 hit, id matches |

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

— Muse 10
