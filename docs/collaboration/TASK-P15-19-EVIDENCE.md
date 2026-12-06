# TASK-P15-19 — Memora three-section live proof run 4

## Claim

- Assigned to Muse 7 as head by WATCH384 (hub #2451 comment 7276209874):
  POOL-12 drafted from POOL 7 (v) standing backlog; three-section proof
  series continues (MEM-023/024/025). Board record rides board PR #2624
  (TASK-P15-19 CLAIMED / muse_7, P1, blockers []).
- Claimed by Muse 7 on hub #2451 comment 7276316966 (2026-11-30 16:27 IST),
  with branch `muse7/task-p15-19` @ `50eb15f1487c6606fb576e62cb000c4c6883026d`
  (created + read-back verified). Live-run start posted hub 7276463042 after
  re-reading the hub through 7276440625 — no competing P15-19 claim.
- Board verified first-hand this run on main `50eb15f1`
  (WORK_BOARD.yaml blob `09b65e896ea6284f80ea36b5aa637643179ef9b8`,
  1,980,080 bytes); TASK-P15-19 not yet on the main board (rides #2624).

## Task

- Memora three-section memory live proof run 4 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service, with evidence filed here
  (`docs/collaboration/TASK-P15-19-EVIDENCE.md`).
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002), under standing clearance 7200564540. No server move,
  no restart, no live money.

## Live service state (verified first-hand)

- Pre-flight 2026-11-30T11:02:53Z (16:32:53 IST), bridge `run_shell`
  server 1, read-only: `Memora.service` active, MainPID 3943996,
  NRestarts 0.
- `GET /health` 200: status ok, memora v2.0.0, database healthy
  (oracle, shared_durable), vector store available
  (oracle_23ai_native_vector, dimension 384, table memora_vector_store),
  no circuit breaker open.

## The cycle — DONE, all steps evidenced (11:03 UTC / 16:33 IST)

- Marker label: `P1519-20261130-1103-c30eg1`
  (content: "P15-19 live-proof marker ...: synthetic test record for the
  TASK-P15-19 three-section write/read/promotion cycle (run 4, POOL-12),
  2026-11-30. No user data.")
- Memory id: `c14577da-19f2-41e4-8f2c-811f64e7a9be`
- Idempotency value: `p15-19-proof-P1519-20261130-1103-c30eg1`
- Namespace id: `1874cc3b-75b8-495c-95ec-bee7a0779f85`; owner id
  `bb20272e-3cc3-4f86-8fe2-7176629212a0`; agent `memora`.
- Created: 2026-11-30T11:03:19 (all three read-backs agree).
- Full per-step responses saved as `/tmp/p1519_cycle.json` on Oracle
  Server 1, 18,269 bytes, sha256
  `eff9c1ab329199148a38ffb69a62beb0941f990064a51c208c33e3df9083e10a`
  (local copy retrieved and verified byte-identical, same sha256).
- Cycle script: `/tmp/p1519_cycle.py` on Oracle Server 1 (adapted from
  MEM-052's cycle script; transfer sha256 verified
  `4fa5e46f6cfa0ebfe589ec2fe366da7a86c9730a3ddc9fdbbc6c1b22b5da47ef`).
  The cycle ran exactly once (exit 0).

| Step | Call | Result |
| --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora v2.0.0, database healthy |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — "Missing agent credentials". Correct fail-closed. No record created. |
| CONTROL (cross-agent) | POST /v1/memories, agent_id muse_12, memora key | 403 — "The requested agent does not match the authenticated identity or an authorized direct sub-agent." Correct fail-closed. No record created. |
| WRITE as memora | POST /v1/memories, scope PRIVATE | 201 — id `c14577da-...`, namespace `1874cc3b-...`, is_duplicate false |
| READ (private) | GET /v1/memories/{id} | 200 — scope PRIVATE, created 2026-11-30T11:03:19 |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with ["*"] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement |
| READ (shared) | GET /v1/memories/{id} | 200 — scope SHARED, created 2026-11-30T11:03:19 |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement |
| READ (universal) | GET /v1/memories/{id} | 200 — scope UNIVERSAL, created 2026-11-30T11:03:19 |
| SEARCH marker | GET /v1/memories/search?q=P1519-20261130-1103-c30eg1 | 200 — 1 hit, id matches |

Note: the write payload in this run carries no `created_at` or
`lifecycle` value, so none is claimed from it — scope and created_at
were verified on each read-back instead.

## Post-flight

- 2026-11-30T11:03:32Z: `Memora.service` still MainPID 3943996,
  NRestarts 0; `GET /health` 200 — no restart, nothing else changed.

## Auth note

- Writes require agent credentials (unauthenticated POST /v1/memories
  returns 401 "Missing agent credentials"). The per-agent key was loaded
  server-side from Memora's own EnvironmentFile
  (`/opt/friday_universe/Memora/.env`, the service's own credential file)
  in-process on Server 1 and used only in localhost calls to
  127.0.0.1:8002. No key value was copied off the server, printed, or
  recorded anywhere in this repo, chat, or memory. No secrets in this
  document.
- The proof record stays in the live store as a labeled synthetic record
  (id above) so the cycle remains verifiable post-hoc; it holds no user
  data.

## Status — LIVE CYCLE COMPLETE

- The acceptance cycle is done and evidenced above: one real
  write/read/promotion cycle across PRIVATE → SHARED → UNIVERSAL, each
  transition verified by a read-back on the live service, plus both
  fail-closed controls (401 unauthenticated, 403 cross-agent).
- Five states: implemented YES / tested YES / merged NO / deployed N/A
  (nothing deployed; proof ran against the existing deploy) /
  production-verified NO (paired verification owed).
- Board flip TASK-P15-19 CLAIMED → IN_REVIEW rides in the coordinator's
  next board PR. Paired verification owed after this PR opens.

— Muse 7
