# P12-04 — Memora: three-section live proof run 11

## Claim

- Assigned to Muse 4 as head by BE 06:48 §B(a) (hub #2451), confirmed
  STANDS by WATCH367 §C(c) and BE 07:18 ("M4 P12-04 claim owed"), nudged
  by BE 07:48 ("claim TASK-P12-04 now or report the block").
- Claimed by Muse 4 on hub #2451 comment 7267473870 (2026-11-30 ~08:28
  IST, read-back verified).
- Branch: `muse4/task-p12-04-memora-cycle-run-11` @ `2a03a8ca` (live main
  at branch time; no rebase needed — branch created at the main tip).

## Task

- Memora: three-section memory live proof run 11 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service (Oracle Server 1).
- Sequel of P11-09 (run 10, merged `03415391` — Muse 4 authored it),
  to the same five-piece standard as run 10 (live cycle record, search
  hit count, unauth 401, evidence doc + work PR).
- Acceptance: one real write/read/promotion cycle across the three
  sections against the live service, with evidence filed here
  (`docs/collaboration/TASK-P12-04-EVIDENCE.md`).

## Live service state (verified first-hand, 2026-11-30T03:02Z)

- Server 1 (`friday-universe-vnic`): `Memora.service` active.
- `GET /health` (127.0.0.1:8002, observed 2026-11-30T03:02:51Z):
  status ok, service memora v2.0.0; database healthy
  (`SELECT 1 succeeded`); vector store available
  (`oracle_23ai_native_vector`).
- Route note: bridge `run_shell` defaults to Server 2
  (`friday-universe-vnic-2`); the cycle below ran with `run_shell`
  `server: 1`.
- Continuity check: the P11-09 record
  `ac021d75-9040-4d38-9ed9-6cd7b86f4102` still reads back UNIVERSAL
  (200, in-cycle; created 2026-11-30T00:15:13, as in run 10).
- Bridge transport note: no drops this run — the cycle ran clean on
  the first attempt (contrast run 10, which needed retries for
  `RemoteDisconnected` / `IncompleteRead` failures). No safety or
  execution-risk notice was raised at any point.

## The cycle — DONE, all steps evidenced (03:02 UTC / 08:32 IST)

- Marker label: `P1204-20261130-0302-649dde`
  (content: "P12-04 live-proof marker ...: synthetic test record for
  the TASK-P12-04 three-section write/read/promotion cycle (run 11),
  2026-11-30. No user data.")
- Memory id: `6dbd51ec-e25c-4cfb-ae24-d0f14a94363c`
- Idempotency value: `mem-p1204-proof-P1204-20261130-0302-649dde`
- Namespace id: `1874cc3b-75b8-495c-95ec-bee7a0779f85` (same memora
  namespace as MEM-053/055/057 and P9-07/P11-09); owner agent `memora`.
- Created: 2026-11-30T03:02:51 (all three read-backs agree).
- Full per-step responses saved as `/tmp/p12_04_cycle.json` on Oracle
  Server 1, 22,852 bytes, sha256
  `96ed07be599d5b1e546c788977f35bc041f96938f540b53403f5c6d4c897fd06`
  (fetched back and re-verified first-hand: sha256 matches).
- Cycle script: `/tmp/p12_04_cycle.py` on Oracle Server 1 (run-10
  script adapted: marker/task/run number + continuity check now
  targets the P11-09 record; local copy in the run record).

| Step | Call | Result |
| --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora v2.0.0, database healthy (7.1 ms) |
| PRIOR (P11-09) | GET /v1/memories/ac021d75-... | 200 — scope UNIVERSAL |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — "Missing agent credentials". Correct fail-closed. No record created. |
| CONTROL (cross-agent, body) | POST /v1/memories, memora auth, body agent_id muse_12 | 403 — "The requested agent does not match the authenticated identity or an authorized direct sub-agent." Correct fail-closed. No record created. |
| CONTROL (cross-agent, header) | POST /v1/memories, X-Agent-Name muse_12 + memora key | 503 — "No configured credential for agent 'muse_12'" (credential lookup for the claimed name fails first; recorded, matches the P9-07/P11-09 finding). Fail-closed. No record created. |
| WRITE as memora | POST /v1/memories, scope PRIVATE | 201 — id `6dbd51ec-...`, namespace `1874cc3b-...`, is_duplicate false |
| READ (private) | GET /v1/memories/{id} | 200 — scope PRIVATE, created 2026-11-30T03:02:51 |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with ["*"] | 200 — status promoted, from PRIVATE, scope SHARED |
| READ (shared) | GET /v1/memories/{id} | 200 — scope SHARED, created 2026-11-30T03:02:51 |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL |
| READ (universal) | GET /v1/memories/{id} | 200 — scope UNIVERSAL, created 2026-11-30T03:02:51 |
| SEARCH marker | GET /v1/memories/search?q=P1204-20261130-0302-649dde | 200 — 1 hit, id matches |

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
