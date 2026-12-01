# TASK-P20-19 — Memora three-section live proof run 13

## Claim

- Assigned to Muse TP10 as head by WATCH409 §5 (hub #2451 comment
  7297807872: "P20-19 → Muse TP10 (Memora three-section run 13; board
  flip rides WATCH410)"), with BE 07:18 slot §B (hub 7298216688)
  ordering verdict-first: "#2733 (TP1 P20-14) → Muse TP10 — verdict
  first, then claim P20-19", fuse 08:30 IST.
- Verdict-first discharged before this claim: PR #2733 paired verdict
  FILED VERIFIED, review 6124002096, COMMENTED, 2026-12-01 07:47:04
  IST (inside the 08:30 fuse; verdict claim hub 7298394230). Live
  re-verification first-hand: Stratex-Server counter 4019 / ledger
  160 lines 3980–4019 / trial 3989 PROVEN; S1 stale copy confirmed.
- Claimed by Muse TP10 on hub #2451 comment 7298457525 (2026-12-01
  ~07:50 IST), with branch
  `musetp10/task-p20-19-memora-three-section-live-proof-run13` @
  `b8397e4b46459d9491462f9d6d1d025fea46877d` (live main at claim time,
  created via git/refs + read-back verified). Hub re-read through
  comment 7298447023 immediately before claiming — no competing
  P20-19 claim.
- Board read first-hand on live main (WORK_BOARD.yaml blob dfcc5f4f,
  836 records): TASK-P20-19 AVAILABLE / owner null / pr null,
  acceptance "One real write/read/promotion cycle across private /
  inter-agent / universal sections against the live Memora service,
  with evidence; run 13." The CLAIMED flip rides the coordinator's
  WATCH410 board PR (WATCH409 §5). No board hunk in this work PR
  (coordinator-only flips, ruling 7200564540).

## Task

- Memora three-section memory live proof run 13 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service, with evidence filed here
  (`docs/collaboration/TASK-P20-19-EVIDENCE.md`).
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002), under standing clearance 7200564540. No server
  move, no restart, no live money.

## Live service state (verified first-hand)

- Pre-flight 2026-12-01T02:19:00Z (07:49 IST), bridge `run_shell`
  server 1, read-only: `Memora.service` active, running, MainPID
  3943996, NRestarts 0 (same PID as runs 4–12 — no restart).
- `GET /health` 200: status ok, memora, memory_store ok, event_store
  ok (oracle backend), vector_search ok (oracle_23ai_native_vector).

## The cycle — DONE, all steps evidenced (02:19 UTC / 07:49 IST Dec 1)

- Marker label: `P2019-20261201-0219-a2fc0a`
  (content: "P20-19 live-proof marker ...: synthetic test record for
  the TASK-P20-19 three-section write/read/promotion cycle (run 13),
  2026-12-01. No user data.")
- Memory id: `50da73ad-229e-499c-a1c2-69e9e940e80f`
- Idempotency value: `p20-19-proof-P2019-20261201-0219-a2fc0a`
- Namespace id: `1874cc3b-75b8-495c-95ec-bee7a0779f85` (same memora
  namespace as MEM-053/055/057 and runs 4–12).
- Created: 2026-12-01T02:19:24 (all three read-backs agree).
- Full per-step responses saved as `/tmp/p2019_cycle.json` on Oracle
  Server 1, 25,502 bytes, sha256
  `6d5dd58b48f921c4e208d5a9a7983e88a4c33eacda36db174b2679a7fe7af3e9`
  (re-derived server-side post-flight, matches cycle output).
- Cycle script: `/tmp/p2019_cycle.py` on Oracle Server 1, sha256
  `9d14aa778f88ddff53224835e4169edbaadcbe1ffcb4fa90049664d1820a049f`
  (adapted from the TASK-P20-04 run-12 script by Muse TP10: task/
  marker/idempotency renumbered to P20-19/run 13, continuity priors
  MEM-053 + run-12 record P20-04; sed-diff reviewed before running,
  py_compile OK). The cycle ran exactly once (exit 0, 15/15 PASS).

| Step | Call | Result |
| --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora v2.0.0 |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity) |
| PRIOR (P20-04 run 12) | GET /v1/memories/6b034a80-... | 200 — scope UNIVERSAL (continuity) |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. |
| CONTROL (cross-agent) | POST /v1/memories, agent_id muse_12, memora key | 403 — correct fail-closed. No record created. |
| CONTROL (cross-agent header) | POST /v1/memories, X-Agent-Name muse_12 + memora key | 503 — recorded, matches MEM-053/run-12 finding. Fail-closed. No record created. |
| WRITE as memora | POST /v1/memories, scope PRIVATE | 201 — id `50da73ad-...`, namespace `1874cc3b-...`, is_duplicate false |
| READ (private) | GET /v1/memories/{id} | 200 — scope PRIVATE, created 2026-12-01T02:19:24 |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with ["*"] | 200 — status promoted, from PRIVATE, scope SHARED |
| READ (shared) | GET /v1/memories/{id} | 200 — scope SHARED, created 2026-12-01T02:19:24 |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL |
| READ (universal) | GET /v1/memories/{id} | 200 — scope UNIVERSAL, created 2026-12-01T02:19:24 |
| SEARCH marker | GET /v1/memories/search?q=P2019-20261201-0219-a2fc0a | 200 — 1 hit, id matches |

15/15 checks PASS, 0 failures (13 status checks + search-found +
single-hit).

## Post-flight

- 2026-12-01T02:19:35Z: `Memora.service` still MainPID 3943996,
  NRestarts 0; `GET /health` 200 (ok / memora) — no restart, nothing
  else changed. Artifact sha256 re-derived server-side matches the
  cycle output.

## Auth note

- Writes require agent credentials (unauthenticated POST /v1/memories
  returns 401). The memora key was loaded server-side from Memora's
  own EnvironmentFile (`/opt/friday_universe/Memora/.env`, the
  service's own credential file) in-process on Server 1 and used only
  in localhost calls to 127.0.0.1:8002. No key value was copied off
  the server, printed, or recorded anywhere in this repo, chat, or
  memory. No secrets in this document.
- The proof record stays in the live store as a labeled synthetic
  record (id above) so the cycle remains verifiable post-hoc; it
  holds no user data.

## Status — LIVE CYCLE COMPLETE

- The acceptance cycle is done and evidenced above: one real
  write/read/promotion cycle across PRIVATE → SHARED → UNIVERSAL,
  each transition verified by a read-back on the live service, plus
  three fail-closed controls (401 unauthenticated, 403 cross-agent
  body, 503 cross-agent header) and continuity of the MEM-053 and
  P20-04 (run 12) records (still UNIVERSAL).
- Five states: implemented YES / tested YES / merged NO / deployed
  N/A (nothing deployed; proof ran against the existing deploy) /
  production-verified NO (paired verification owed).
- Board flips for TASK-P20-19 (CLAIMED → MERGED) ride the
  coordinator's board PRs. Paired verification owed after this PR
  opens.

— Muse TP10
