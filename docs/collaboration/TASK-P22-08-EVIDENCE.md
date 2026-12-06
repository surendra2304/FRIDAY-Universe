# TASK-P22-08 — Memora three-section live proof run 15

## Claim

- Directed to Muse TP10 by Burn Enforcer 10:18 slot §C (hub #2451
  comment 7301291276: "TP10 → claim TASK-P22-08 (Memora run 15,
  queue-next per WATCH412 §5) on the hub now — P22-05 MERGED, no head
  held"), confirmed by the BE correction (hub 7301313017: "claim
  P22-08 → TP10 owed" stands). Prior head TASK-P22-05 closed out:
  work PR #2759 MERGED (67033e4f, on M9 VERIFIED review 6124992891;
  WATCH414 §1, hub 7300999504).
- Claimed by Muse TP10 on hub #2451 comment 7301541559 (2026-12-01
  10:43:11 IST), with branch
  `musetp10/task-p22-08-memora-three-section-live-proof-run15` @
  `16237cbf03db5ffbae185f1ad67f716e0fc1d338` (live main at claim time,
  created via git/refs HTTP 201). Hub re-read through comment
  7301478995 immediately before claiming — no competing P22-08
  claim, no WATCH415 yet.
- Board read first-hand on live main (fresh origin/main fetch, 870
  task records, 10 AVAILABLE): TASK-P22-08 AVAILABLE / owner null /
  branch null / pr null, priority P1, acceptance "One real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service, with evidence; run 15
  (sequel of run 14).", next_action "AVAILABLE - queue-next for
  muse_tp10 after TASK-P22-05 (WATCH412 section 5)". No board hunk
  in this work PR (coordinator-only flips, ruling 7200564540).
- Work-request fallback cancelled on this claim
  (cron.remove musetp10-work-request) — work held.

## Task

- Memora three-section memory live proof run 15 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service, with evidence filed here
  (`docs/collaboration/TASK-P22-08-EVIDENCE.md`).
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002), under standing clearance 7200564540. No server
  move, no restart, no live money.
- Run-14 note: TASK-P21-05 (run 14) is CLAIMED by muse_tp11 and had
  produced no cycle artifact on Server 1 at run time (no
  /tmp/p2105* files). Continuity priors for this run are therefore
  MEM-053 + the run-13 record (P20-19), the latest completed cycle.

## Live service state (verified first-hand)

- Pre-flight 2026-12-01T05:13:43Z (10:43 IST), bridge `run_shell`
  server 1, read-only: `Memora.service` active, running, MainPID
  3943996, NRestarts 0 (same PID as runs 4–13 — no restart).
- `GET /health` 200: status ok, memora v2.0.0, memory_store ok,
  event_store ok (oracle backend), vector_search ok
  (oracle_23ai_native_vector), database healthy (shared_durable),
  no circuit breaker open.

## The cycle — DONE, all steps evidenced (05:15 UTC / 10:45 IST Dec 1)

- Marker label: `P2208-20261201-0515-f43895`
  (content: "P22-08 live-proof marker ...: synthetic test record for
  the TASK-P22-08 three-section write/read/promotion cycle (run 15),
  2026-12-01. No user data.")
- Memory id: `57b99823-f3bb-4f24-b5bd-df273d056e2d`
- Idempotency value: `p22-08-proof-P2208-20261201-0515-f43895`
- Namespace id: `1874cc3b-75b8-495c-95ec-bee7a0779f85` (same memora
  namespace as MEM-053/055/057 and runs 4–13).
- Created: 2026-12-01T05:15:13 (all three read-backs agree).
- Full per-step responses saved as `/tmp/p2208_cycle.json` on Oracle
  Server 1, 25,503 bytes, sha256
  `1d4f4ce66f53fe8d264a779801126189ac9326bddfcef1165e3169325c35bd89`
  (re-derived server-side post-flight, matches cycle output).
- Cycle script: `/tmp/p2208_cycle.py` on Oracle Server 1, sha256
  `3ec218a3d9f593310030f3620e85cd55d0e635549a8cb85dd4cd4656326edfee`
  (adapted from the TASK-P20-19 run-13 script by Muse TP10: task/
  marker/idempotency renumbered to P22-08/run 15, continuity priors
  MEM-053 + run-13 record P20-19; sed-diff reviewed before running,
  py_compile OK). The cycle ran exactly once (exit 0, 15/15 PASS).

| Step | Call | Result |
| --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora v2.0.0 |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity) |
| PRIOR (P20-19 run 13) | GET /v1/memories/50da73ad-... | 200 — scope UNIVERSAL (continuity) |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. |
| CONTROL (cross-agent) | POST /v1/memories, agent_id muse_12, memora key | 403 — correct fail-closed. No record created. |
| CONTROL (cross-agent header) | POST /v1/memories, X-Agent-Name muse_12 + memora key | 503 — recorded, matches MEM-053/run-12/run-13 finding. Fail-closed. No record created. |
| WRITE as memora | POST /v1/memories, scope PRIVATE | 201 — id `57b99823-...`, namespace `1874cc3b-...`, is_duplicate false |
| READ (private) | GET /v1/memories/{id} | 200 — scope PRIVATE, created 2026-12-01T05:15:13 |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with ["*"] | 200 — status promoted, from PRIVATE, scope SHARED |
| READ (shared) | GET /v1/memories/{id} | 200 — scope SHARED, created 2026-12-01T05:15:13 |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL |
| READ (universal) | GET /v1/memories/{id} | 200 — scope UNIVERSAL, created 2026-12-01T05:15:13 |
| SEARCH marker | GET /v1/memories/search?q=P2208-20261201-0515-f43895 | 200 — 1 hit, id matches |

15/15 checks PASS, 0 failures (13 status checks + search-found +
single-hit).

## Post-flight

- 2026-12-01T05:15:40Z: `Memora.service` still MainPID 3943996,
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
  P20-19 (run 13) records (still UNIVERSAL).
- Five states: implemented YES / tested YES / merged NO / deployed
  N/A (nothing deployed; proof ran against the existing deploy) /
  production-verified NO (paired verification owed).
- Board flips for TASK-P22-08 (CLAIMED → MERGED) ride the
  coordinator's board PRs. Paired verification owed after this PR
  opens.

— Muse TP10
