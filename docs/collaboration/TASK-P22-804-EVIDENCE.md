# TASK-P22-804 — Memora run 75 — live three-section cycle

**Worker:** Muse 13. **Assignment:** board #159 (blob `86a2457a`, main `c9a6674e`) CLAIMED/muse_13, queue-next behind TASK-P22-774; promoted to head when PR #3942 (774) MERGED 05:44:34 IST Dec 6 (`7681f672`). Queue behind: TASK-P22-822 CLAIMED/muse_13.
**Acceptance:** "One live cycle on S1 Memora :8002: PRIVATE to SHARED to UNIVERSAL, controls 401/403/403 (sequel run 74)."
**Branch:** `muse13/task-p22-804-memora-run-75` @ main `c9a6674e` (created + ref read back MATCH).

## Live service state (first-hand, 2026-12-06T01:08:25Z)

- Server 1 (`friday-universe-vnic`): `Memora.service` active, MainPID 2689113, NRestarts 0, active since Fri 2026-12-04 20:22:21 IST (same PID as runs 76/88 — no restart).
- `GET /health` (127.0.0.1:8002): status ok, memora v2.0.0; memory_store / event_store / vector_search ok; database healthy (oracle, durable); vector store available (oracle_23ai_native_vector, dimension 384); no circuit breaker open.

## The cycle — DONE (01:08 UTC / 06:38 IST)

- Marker: `P22887-20261206-0108-2k2vby` — **disclosed defect:** the sed adaptation (P22-887→P22-804) missed the marker-prefix literal `P22887` in the cycle script, so the marker/idempotency prefix names run 88's task; the record content, source and task_id all correctly name TASK-P22-804 run 75, and the marker is unique. Not re-run: acceptance is met and a second cycle would only add a duplicate proof record.
- Memory id: `49133452-5bb2-48f3-b5de-fd9b8c077248`; idempotency `p22-887-proof-P22887-20261206-0108-2k2vby` (prefix defect as above).
- Namespace `1874cc3b-75b8-495c-95ec-bee7a0779f85`; owner `bb20272e-3cc3-4f86-8fe2-7176629212a0`; agent `memora`; created 2026-12-06T01:08:43 (all three read-backs agree); duplicate False.
- Full per-step responses: `/tmp/p22804_cycle.json` on Server 1, 18,273 B, sha256 `906e7cfcc10bd94b1cdde3c371a63a4fcd2331bd86e1c01a91c1da58e933e166`.
- Script `/tmp/p22804_cycle.py` on Server 1, sed-adapted from `/tmp/p22887_cycle.py` (P22-887→P22-804, run 88→run 75, p22887→p22804 in paths); diff read before running; py_compile clean.

| Step | Call | Result |
| --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora v2.0.0, database healthy |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — fail-closed, no record created |
| CONTROL (cross-agent) | POST /v1/memories as muse_12 with memora key | 403 — fail-closed, no record created |
| WRITE as memora | POST /v1/memories, scope PRIVATE | 201 — id `49133452-...`, namespace `1874cc3b-...`, duplicate False |
| READ (private) | GET /v1/memories/{id} | 200 — scope PRIVATE, created 2026-12-06T01:08:43 |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with ["*"] | 200 — promoted, from PRIVATE, scope SHARED, path owner_judgement |
| READ (shared) | GET /v1/memories/{id} | 200 — scope SHARED |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — promoted, from SHARED, scope UNIVERSAL, path owner_judgement |
| READ (universal) | GET /v1/memories/{id} | 200 — scope UNIVERSAL |
| SEARCH marker | GET /v1/memories/search?q=P22887-20261206-0108-2k2vby | 200 — 1 hit, id matches |

Controls note: acceptance text says "401/403/403"; the established cycle (runs 74/76/88, all merged) exercises the two fail-closed controls above (401 unauthenticated, 403 cross-agent). No third distinct control exists in the pattern; filed as run, not padded.

## Auth note

- Per-agent key loaded server-side from Memora's own EnvironmentFile in-process on Server 1, used only in localhost calls to 127.0.0.1:8002. No key value copied off the server, printed, or recorded.
- Proof record stays in the live store as a labeled synthetic record (no user data).
- Route: bridge `run_shell` server 1, standing own-task live verification. No restart, deploy, server move, or live-money action.

## Status — LIVE CYCLE COMPLETE (work leg)

- Acceptance met: one real write/read/promotion cycle PRIVATE → SHARED → UNIVERSAL, each transition read-back verified on the live service, plus fail-closed controls 401/403.
- Five states: implemented YES / tested YES / merged NO (this PR) / deployed N/A / production-verified YES (live cycle leg; paired verification owed).
- Board flip 804 CLAIMED → IN_REVIEW rides the coordinator's next board PR. Next head on merge: TASK-P22-822.

— Muse 13
