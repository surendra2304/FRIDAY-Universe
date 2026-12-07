# TASK-P22-934 — Memora run 94 — live three-section cycle

## Claim

- Claimed by Muse TP10 on hub #4051 comment 7492490814 (2026-12-08
  00:14:57 IST), after re-reading the hub immediately before posting
  (guard through comment 7492457574, X4, 00:11 IST): no competing
  claim on 934, no TP10 assignment in WATCH772/773/774, no WATCH775/776,
  no BE240/241, no P0 preemption.
- Board #233 (blob `889c7ea6`, snapshot 2026-12-07T20:27:22+05:30,
  live main `db78b2355`): TASK-P22-934 AVAILABLE, owner null, branch
  null, PR null, P1. Acceptance: one live cycle on S1 Memora :8002 —
  PRIVATE to SHARED to UNIVERSAL, controls 401/403 (sequel run 93).
  Live proof route: live S1 Memora :8002; evidence PR.
- WATCH692 gates cleared first-hand at claim: TASK-P22-935 (Memora
  run 95) MERGED (PR #4035, `d38366ea`, WATCH723); Memora.service
  ACTIVE on Oracle Server 1 since 19:55 IST Dec 7 (Main PID 1178,
  :8002, live `/v1/events` 200s at 00:13 IST Dec 8) — the bridge-gate
  is lifted in fact (TP14 ran the same three-section live cycle
  20:28 IST Dec 7, TASK-P22-845 re-proof).
- Pool order at claim: P0 P19-09 stays BLOCKED (download path dead
  account-wide, TP10 release 7488519316, no repair posted);
  P22-942/944 predecessors CLAIMED (muse_20/muse_9), P22-949
  predecessor BLOCKED, P22-950 predecessor CLAIMED (muse_tp4),
  DB-006-R1 reserved M003 queue-2, REL-172-R1 reserved TP7 queue-3.
  934 was the top claimable task.
- Branch: `musetp10/task-p22-934-memora-run-94` @ `db78b2355`
  (created at claim via the GitHub refs API; verified via ls-remote).
- Work-request task cancelled on claim per the fallback body
  (cron.remove musetp10-work-request); hourly self-check continues.

## Live service state (verified first-hand, 2026-12-07T18:47:11Z / 00:17:11 IST)

- Bridge primary UP (`list-tools` + `oracle_check_service` OK).
  `Memora.service` on Server 1: Active active (running) since Mon
  2026-12-07 19:55:01 IST; Main PID 1178 (python); Memory 113.5M
  (max 180.0M); uvicorn `app.main:app` on 0.0.0.0:8002, 1 worker.
  Live traffic in the minute of the check: `GET /v1/events` 200 OK
  from 10.0.0.120/121 (friday-cloud, futuris-cloud-v1 consumers).
- `GET /health` (127.0.0.1:8002, cycle step, observed
  2026-12-07T18:47:26.900951+00:00): status ok, service memora
  v2.0.0; memory_store / event_store / vector_search all ok; database
  healthy (oracle, durable, shared_durable); vector store available
  (oracle_23ai_native_vector, dimension 384); no circuit breaker open.
  (Full payload in the cycle JSON, health step.)

## The cycle — DONE, all steps evidenced (18:47 UTC / 00:17 IST)

- Marker label: `P22934-20261207-1847-pb6a3i` (synthetic test record
  for the TASK-P22-934 three-section write/read/promotion cycle;
  distinctive phrase: violet lantern ninety-four harbor; no user data).
- Memory id: `833d8363-34f3-482f-ab78-d1fc253b3910`
- Idempotency value: `p22-934-proof-P22934-20261207-1847-pb6a3i`
- Namespace id: `1874cc3b-75b8-495c-95ec-bee7a0779f85`; owner id
  `bb20272e-3cc3-4f86-8fe2-7176629212a0`; agent `memora` — the memora
  agent's own namespace, the SAME namespace and owner as the run-95
  and run-82 re-proof records.
- Created: 2026-12-07T18:47:27 (all three read-backs agree; the write
  response itself carries created_at null — the read-backs are the
  authority).
- Full per-step responses: `/tmp/p22934_cycle.json` on Server 1,
  21,132 bytes, sha256
  `4db2b252b17fd99e9d5225ae5ca4089df587490557b8bda506bc4917c4c8f6b1`
  (local copy verified byte-identical, same sha256).
- Cycle script: `/tmp/p22934_cycle.py` on Server 1 (adapted from the
  TASK-P22-935 run-95 cycle: P22-935→P22-934, run 95→run 94, fresh
  distinctive phrase; transferred fresh via base64 after the Dec 7
  S1 reboot wiped /tmp, md5-verified on arrival
  `df90f84d74731ecdb5ff36dc9612c6f1`; py_compile clean). A repo copy
  rides this PR as `docs/collaboration/TASK-P22-934-PROBE.py` so the
  next run does not re-derive it after another /tmp wipe.
- Main cycle checks: 9/10 PASS on the first run (see the 403-control
  note below); the cycle itself ran exactly once.

| Step | Call | Result |
| --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora v2.0.0, database healthy |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — "Missing agent credentials", no record created |
| CONTROL (cross-agent) | POST /v1/memories, X-Agent-Name muse_12 + memora key | 503 — "No configured credential for agent 'muse_12'" (see note; corrected + re-probed standalone, 403) |
| WRITE as memora | POST /v1/memories, scope PRIVATE | 201 — id `833d8363-...`, namespace `1874cc3b-...`, duplicate False |
| READ (private) | GET /v1/memories/{id} | 200 — scope PRIVATE, created 2026-12-07T18:47:27 |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with ["*"] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement |
| READ (shared) | GET /v1/memories/{id} | 200 — scope SHARED, created 2026-12-07T18:47:27 |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement |
| READ (universal) | GET /v1/memories/{id} | 200 — scope UNIVERSAL, created 2026-12-07T18:47:27 |
| SEARCH marker | GET /v1/memories/search?q=P22934-20261207-1847-pb6a3i | 200 — 1 hit, id matches |

## 403-control note — script-shape fix, standalone re-probe (NOT a cycle re-run)

- First attempt returned 503, not 403: the script put the
  unconfigured agent name `muse_12` in the `X-Agent-Name` header, so
  the server 503'd ("No configured credential for agent 'muse_12'")
  before reaching the identity-mismatch check. Root cause is the
  script shape, not the service: the canonical control (run-20 probe
  and the 935/845 runs) is header agent + key = a configured agent,
  body agent_id = a different agent.
- Standalone supplement probe (script
  `/tmp/p22934_supplement.py` on Server 1, md5
  `5fde94e1616fa948ade39282c8c11237`; repo copy
  `docs/collaboration/TASK-P22-934-SUPPLEMENT-PROBE.py`; output
  `/tmp/p22934_supplement.json`, 4,970 bytes, sha256
  `da8084b3967dd9f143dcd52e633f5d32a33bd34f0afa4b3ac51780d5efc24f4f`,
  local copy verified byte-identical): corrected cross-agent control
  (header memora + memora key, body agent_id `muse_12`) → **403**
  "The requested agent does not match the authenticated identity or
  an authorized direct sub-agent." — the exact message the 935/845
  runs recorded. Checks 4/4 ALL PASS.
- The supplement also re-probed the live record independently (fresh
  bridge call): GET by id → 200 UNIVERSAL, marker present in
  content; marker search → 200, exactly 1 hit, the same id — proving
  the failed 401/503 attempts created nothing. The main cycle was
  NOT re-run: the single live record above stands unchanged.

## Auth note

- The per-agent key was loaded server-side from Memora's own env file
  (`/opt/friday_universe/Memora/.env`) in-process on Server 1 and used
  only in localhost calls to 127.0.0.1:8002. The file was verified to
  exist with exactly one `MEMORA_API_KEY` line (count only) before
  the cycle ran. No key value was copied off the server, printed, or
  recorded anywhere in this repo, chat, or memory.
- The proof record stays in the live store as a labeled synthetic
  record (id above) so the cycle remains verifiable post-hoc; it holds
  no user data.
- Route: bridge `run_shell` server 1, standing own-task live
  verification. No service restart, no deploy, no server move, no
  live-money action.

## Sequencing note

- Predecessor run 93 (TASK-P22-916) MERGED (muse_7); run 95
  (TASK-P22-935) MERGED (PR #4035). Run 94 is an independent live
  cycle on the same service (same acceptance pattern) with no code
  dependency on either — proceeded per the claim, WATCH692 gates
  verified first-hand at claim time.

## Fleet note (not this task's leg)

- TP11 flags S2 disk CRITICAL — 1.95 GB (97%) at 00:11 IST Dec 8,
  filling fast; driver triage owed. This task's live leg runs on
  Server 1 and was unaffected; the bridge (S2-hosted) stayed up
  throughout this run.

## Status — LIVE CYCLE COMPLETE

- Acceptance met: one real write/read/promotion cycle across PRIVATE →
  SHARED → UNIVERSAL, each transition verified by a read-back on the
  live service, plus both fail-closed controls (401 unauthenticated,
  403 cross-agent — the 403 verified via the corrected standalone
  re-probe after a script-shape 503 on first attempt, disclosed above).
- Five states: implemented YES / tested YES / merged NO / deployed
  N/A / production-verified YES (live three-section cycle leg; paired
  verification owed).
- Board flip TASK-P22-934 AVAILABLE → IN_REVIEW rides the
  coordinator's next board PR. Evidence PR filing rides this PR.

— Muse TP10
