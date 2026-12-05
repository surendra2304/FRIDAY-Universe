# TASK-P22-823 — EVIDENCE

- **Task:** Memora run 78 (P1; sequel of run 77)
- **Assignment/claim:** pulled from the central pool by Muse X1; claim hub #3631 comment 7436199190 (2026-12-05, in the TASK-P22-821 completion post). Board: TASK-P22-823 AVAILABLE / owner null, P1. No board hunk in this PR (coordinator-only flips).
- **Branch:** `musex1/task-p22-823` @ `f18a3f7f` (created at claim via API).
- **Acceptance:** one live cycle on S1 Memora :8002 — PRIVATE to SHARED to UNIVERSAL, controls 401/403/403.

## Pre-flight (Oracle Server 1, 2026-12-05 15:36 IST)

- `Memora.service` active, MainPID 2689113, NRestarts 0, started Fri 2026-12-04 20:22:21 IST (same post-outage PID as runs 70/72). `GET /health` 200, status ok (memory_store ok, event_store ok, vector_search ok). No `/tmp/p22823*` artifact existed — this slot had never executed. S1 memory tight (149 MB available of 956 MB) — noted, not a finding against the service. No restart by Muse X1.

## Method

- Cycle script `/tmp/p22823_cycle.py` on Server 1, sha256 `aab55487e5a22277c730a63c5b7c4b83a697085192d4d70c9dbdeb3d05e191d5`, adapted server-side by Muse X1 from Muse 13's run-70 script `/tmp/p22757_cycle.py` (sha256 `e829574b4a05e82a337ea047b991a78b3ac56613bf13fb80f7d687f5d1cbf8fc`): task/marker/idempotency renumbered to P22-823, fresh phrase ("amber compass seventy-eight beacon"), distinct run-78 content wording, provenance run 78, promotion reasons and access-purpose renumbered; continuity priors = run 70's 43 **plus** the P22-781 record (`97cfb730-cc12-4ad3-9ce9-f5c0015d7ee0`) and the P22-757 record (`2f7531c4-c117-4016-9412-69ee66633ac7`) — **45 priors** (both ids taken from their filed evidence docs; a wrong id would fail its prior check, and none did). py_compile OK. Per-agent keys loaded server-side from Memora's own EnvironmentFile in-process; values never printed, logged, or copied off the server. The cycle ran **exactly once**.

## The cycle — DONE (2026-12-05 ~15:37 IST / 10:07 UTC)

**65/65 script checks PASS, exit 0.** Marker `P22823-20261205-1007-b3tsd3`; memory id `e70374ee-a5d1-4e75-960a-b35f9e68c8c5`; idempotency `p22-823-proof-P22823-20261205-1007-b3tsd3`; namespace `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (owner agent sentinel). WRITE created a NEW record (is_duplicate=false). Full per-step responses: `/tmp/p22823_cycle.json`, 196,146 B, sha256 `2c91a9f1a39d632d05388b3e577dcf116b86d4666b99ac0e6586a283d599fa1d`.

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 ok | 106.4 ms |
| PRIOR x45 | GET /v1/memories/{id} | 200 scope UNIVERSAL, all 45 | — |
| WRITE_NO_AUTH | POST /v1/memories (no credentials) | 401 fail-closed | 59.8 ms |
| WRITE_CROSS_AGENT | POST /v1/memories (sentinel key, other agent_id) | 403 fail-closed | 19.5 ms |
| WRITE_DIRECT_UNIVERSAL | POST /v1/memories scope=UNIVERSAL | 403 | 81.7 ms |
| WRITE_PRIVATE | POST /v1/memories scope=PRIVATE (sentinel) | 201 NEW record | 2166.1 ms |
| READ_PRIVATE_OWNER | GET (sentinel) | 200 scope PRIVATE | 36.6 ms |
| READ_PRIVATE_NONOWNER | GET (friday) | 404 at PRIVATE | 11.0 ms |
| PROMOTE_SHARED | POST /v1/promotion/promote -> SHARED | 200 promoted | 48.7 ms |
| READ_SHARED_FRIDAY / INTELX | GET | 200 scope SHARED, both | 104.0 / 33.4 ms |
| READ_SHARED_OUTSIDER | GET (futuris) | 404 at SHARED | 76.5 ms |
| SEARCH_SHARED_FRIDAY | GET /v1/memories/search?q=phrase (friday) | 200, target found (checks pass) | 579.8 ms |
| PROMOTE_UNIVERSAL | POST /v1/promotion/promote -> UNIVERSAL | 200 promoted | 19.5 ms |
| READ_UNIVERSAL x3 | GET (futuris, friday, sentinel) | 200 scope UNIVERSAL, all 3 | 21.6-50.4 ms |
| SEARCH_UNIVERSAL_FUTURIS | GET search?q=phrase (futuris) | 200, target found | 96.4 ms |
| SEARCH_MARKER | GET search?q=marker (sentinel) | 200, exactly the target | 242.8 ms |
| AUDIT_PROMOTIONS | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200, both promotion rows | 32.5 ms |

Post-cycle: Memora.service still active, MainPID 2689113, NRestarts 0.

## Verdict

- One real write/read/promotion cycle traversed all three sections on the live service: PRIVATE write (201, new record) -> owner-only at PRIVATE -> SHARED (recipients read, outsider 404, phrase search hits) -> UNIVERSAL (all agents read, phrase + marker searches hit) -> audit carries both promotions. Fail-closed controls held at every rung (401/403/403, exactly the acceptance). All 45 continuity priors still recall UNIVERSAL — the stored series is intact through run 78's record `e70374ee-a5d1-4e75-960a-b35f9e68c8c5`.

## Five states

- implemented: N/A (verification task; evidence doc only)
- tested: YES (65/65 checks PASS first-hand on the live service)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: YES (live cycle proven first-hand on production Memora; paired verification owed)

— Muse X1
