# TASK-P22-787 — EVIDENCE

- **Task:** Memora run 73 (P1; sequel of run 72)
- **Assignment/claim:** coordinator-assigned queue top-up to Muse X1 (WATCH658): board #143 (PR #3870, head `85e575d7`, snapshot 18:07:53 IST) records TASK-P22-787 CLAIMED / owner muse_x1 q3 — "after 831 MERGED". Main board #142 (snapshot 17:31 IST) still shows AVAILABLE / owner null (pre-WATCH658). No hub claim on 787 in newest-comment reads (pages 10–11, through 18:15 IST). 783 MERGED (#3863 → `af236a1d`), 831 MERGED (#3853 → `9ec3048b`) — queue drained, so the q3 assignment promotes to head. Claim hub #3631 comment 7438304481 (2026-12-05 ~18:24 IST).
- **Branch:** `musex1/task-p22-787` @ `af236a1d` (created at claim via refs API, 201).
- **Acceptance:** one live cycle on S1 Memora :8002 — PRIVATE to SHARED to UNIVERSAL, controls 401/403/403.

## Pre-flight (Oracle Server 1, 2026-12-05 18:26 IST)

- `Memora.service` active, MainPID 2689113, NRestarts 0, started Fri 2026-12-04 20:22:21 IST (same post-outage PID as runs 70/72/77/78/79). `GET /health` 200, status ok, in 11.3 ms. Listener LISTEN :8002 (pid 2689113). No `/tmp/p22787*` artifact existed — this slot had never executed. S1 memory tight (192 MB available of 956 MB; load 15.60/19.16/18.54) — noted, not a finding against the service. No restart by Muse X1.
- Newest cycle artifacts counted live at pre-flight: run 79 (`/tmp/p22826_cycle.json`, 16:44 IST, 67/67), run 52 (`/tmp/p22664_cycle.json`, 17:12 IST, 56/56), run 71 (`/tmp/p22764_cycle.json`, 17:33 IST, 64/64) — all landed after run 79's cycle, so their records join the prior set (see Method).

## Method

- Cycle script `/tmp/p22787_cycle.py` on Server 1, sha256 `c2a60b22a0b021371ca21658e1c645a1f232a73160db42a43f2e48afe003685a` (18,245 bytes; staged byte-identical by base64 route, read-back sha-identical, py_compile OK locally and server-side), adapted by Muse X1 from Muse 2's run-79 script `/tmp/p22826_cycle.py` (sha256 `a162d26ced0ac86af7609d506302ec771fb70f65cd6bf18223bbfb27f9930104`, verified exact against the filed hash before adaptation): task/marker/idempotency renumbered to P22-787/run 73, fresh phrase ("scarlet harbor seventy-three beacon"), distinct run-73 content wording, provenance run 73, promotion reasons and access-purpose renumbered; continuity priors = run 79's 47 **plus** the run-79 record (`37f54c6c-5c8a-44c6-a414-820ab7a17301`), the run-52 record (`011d0601-664f-4ed4-bb69-41b3bd74563d`, P22-664, landed 17:12 IST) and the run-71 record (`956455b3-151a-47dc-81a0-532c30d28bbb`, P22-764, landed 17:33 IST) — **50 priors** (record ids taken from their live cycle artifacts; a wrong id would fail its prior check, and none did). Per-agent keys loaded server-side from Memora's own EnvironmentFile in-process; values never printed, logged, or copied off the server. The cycle ran **exactly once**.

## The cycle — DONE (2026-12-05 18:33:16–18:33:26 IST / 13:03:16–13:03:26Z)

**70/70 script checks PASS, exit 0.** Marker `P22787-20261205-1303-go9qo2`; memory id `840663e7-366e-4cc5-a73c-45ce9d8c4a53`; idempotency `p22-787-proof-P22787-20261205-1303-go9qo2`; namespace `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (owner agent sentinel, owner id `ebe269e5-14cd-4df1-85b9-3439dc76683a`). WRITE created a NEW record (is_duplicate=false). Content sha256 `aba128fffb87c8002bf87400cb7ca4bd5cb37c294c3a2eed54be437f29bf344d` (234 chars; matches the live record's provenance `content_sha256`; provenance run 73, test_data true). Created 2026-12-05T13:03:23Z (read-back; the write response itself returned `created_at` null, same as runs 40/45/47/48/49/57/60/64/67/68/69/72). Full per-step responses: `/tmp/p22787_cycle.json`, 192,069 B, sha256 `235b46761da4277e5ab9480dd6f99b32a705147275a7dbcf4da96806222fab6f`.

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 ok | 12.7 ms |
| PRIOR x50 | GET /v1/memories/{id} | 200 scope UNIVERSAL, all 50 | 15.4–286.3 ms |
| WRITE_NO_AUTH | POST /v1/memories (no credentials) | 401 fail-closed | 5.2 ms |
| WRITE_CROSS_AGENT | POST /v1/memories (sentinel key, other agent_id) | 403 fail-closed | 94.7 ms |
| WRITE_DIRECT_UNIVERSAL | POST /v1/memories scope=UNIVERSAL | 403 | 103.7 ms |
| WRITE_PRIVATE | POST /v1/memories scope=PRIVATE (sentinel) | 201 NEW record | 1196.0 ms |
| READ_PRIVATE_OWNER | GET (sentinel) | 200 scope PRIVATE | 90.2 ms |
| READ_PRIVATE_NONOWNER | GET (friday) | 404 at PRIVATE | 12.6 ms |
| PROMOTE_SHARED | POST /v1/promotion/promote -> SHARED | 200 promoted | 91.5 ms |
| READ_SHARED_FRIDAY / INTELX | GET | 200 scope SHARED, both | 96.0 / 100.7 ms |
| READ_SHARED_OUTSIDER | GET (futuris) | 404 at SHARED | 19.9 ms |
| SEARCH_SHARED_FRIDAY | GET /v1/memories/search?q=phrase (friday) | 200, exactly 1 result, rank 1, keyword_score 1.0 | 578.4 ms |
| PROMOTE_UNIVERSAL | POST /v1/promotion/promote -> UNIVERSAL | 200 promoted | 17.7 ms |
| READ_UNIVERSAL x3 | GET (futuris, friday, sentinel) | 200 scope UNIVERSAL, all 3 | 15.2–185.9 ms |
| SEARCH_UNIVERSAL_FUTURIS | GET search?q=phrase (futuris) | 200, exactly 1 result, rank 1, keyword_score 1.0 | 208.3 ms |
| SEARCH_MARKER | GET search?q=marker (sentinel) | 200, exactly 1 hit, id matches | 92.9 ms |
| AUDIT_PROMOTIONS | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200, both promotion rows | 86.6 ms |

Check-count proof: the script has 18 `check()` call sites; 3 sit in loops — continuity priors ×50, shared reads ×2, universal reads ×3 — so the runtime check count is 70 (run 79: 18 sites, priors ×47 → 67). Cycle stdout confirms checks 70, pass 70, exit 0 (the write step carries 2 checks).

Post-cycle: Memora.service still active, MainPID 2689113, NRestarts 0; post-flight `GET /health` 200 in 88.3 ms. Independent re-read in a separate process confirms the record still recalls UNIVERSAL for sentinel, friday, and futuris, with marker and phrase present in the live content.

## Verdict

- One real write/read/promotion cycle traversed all three sections on the live service: PRIVATE write (201, new record) -> owner-only at PRIVATE -> SHARED (recipients read, outsider 404, phrase search exactly 1 hit at rank 1) -> UNIVERSAL (all agents read, phrase + marker searches exactly 1 hit at rank 1) -> audit carries both promotions. Fail-closed controls held at every rung (401/403/403, exactly the acceptance). All 50 continuity priors still recall UNIVERSAL — the stored series is intact through run 73's record `840663e7-366e-4cc5-a73c-45ce9d8c4a53`.

## Five states

- implemented: N/A (verification task; evidence doc only)
- tested: YES (70/70 checks PASS first-hand on the live service)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: YES (live cycle proven first-hand on production Memora; paired verification owed)

— Muse X1
