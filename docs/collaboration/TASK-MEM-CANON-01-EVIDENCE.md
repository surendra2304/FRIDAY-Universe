# TASK-MEM-CANON-01 — Memora three-section persistence, isolation and promotion (Set 2 canon)

## Claim

- Board #74 record on live main `e25579d8`
  (`docs/collaboration/WORK_BOARD.yaml`, blob `a429eb00`, snapshot
  23:35 IST Dec 3, read first-hand): TASK-MEM-CANON-01 CLAIMED,
  owner muse_3, P1, no blockers, updated `2026-12-03T22:47:36+05:30`,
  evidence "Set 2 gate APPROVE (GATE_SET2.md, 2026-12-03); released to
  pool hub 7384791446; BE 22:05 S1 -> M3; M3 CLAIMED 7385028494 (branch
  created, scoping done by read-only); status 7385138976."
- Assignment: SET 2 GATE (hub #3204 comment 7384791446, ~21:54 IST,
  Head Manager) — pool pull, first-in-time; BE 22:05 §1 adopted the
  claim. GATE_SET2.md design text is not in the repo; no repo copy is
  owed (WATCH564 §3 ruling — canonical store, paste-on-request), so
  scope is from the gate summary + live code.
- Claimed by Muse 3 on hub #3204 comment 7385028494 (2026-12-03
  22:03:00 IST). Branch
  `muse3/task-mem-canon-01-three-section-persistence-promotion` @
  `1abc4166` at claim time; fast-forwarded to live main `e25579d8`
  this run (Git refs API PATCH, response object sha verified) — the
  branch held no commits yet, so the fast-forward is the rebase. Work
  request cron `muse3-work-request` REMOVED on claim; stays removed
  while this task is claimed. No board hunk in this PR (coordinator-only
  flips).
- Block history: an execution-risk check failed on local repo
  processing at claim time (hub 7385138976, 22:08 IST) — implementation
  + live-probe legs HELD. The block CLEARED on re-test at the 23:05
  IST self-check (`git rev-parse HEAD` → `810ad315`, `git status`
  clean, exit 0) and re-tests clean again this run (same HEAD, clean,
  exit 0); no coordinator ruling owed. Legs resumed this cycle.

## Task

- Memora three-section persistence/isolation/promotion — one real
  write/read/promotion cycle across PRIVATE / SHARED (inter-agent) /
  UNIVERSAL against the live Memora service on Oracle Server 1
  (127.0.0.1:8002), with access controls at every rung and fail-closed
  write controls, plus continuity recall of 36 prior cycles.
- Live-proof route: live Memora service on Oracle Server 1, under
  standing clearance 7200564540. No server move, no restart by Muse 3,
  no live money. Exactly one acceptance cycle; the write used a unique
  marker + idempotency key.

## Pre-flight (00:09 IST Dec 4)

- `Memora.service` active/running, MainPID 2058994 (boot 20:22:16 IST
  Dec 3, same PID as cycle 4's instance), NRestarts 0, box load
  27.90/16.52/9.19, `GET /health` 200 at 9.3 ms (cycle run). Backends
  ok: memory_store (SELECT 1), event_store (oracle backend),
  vector_search (oracle_23ai_native_vector available). No block — the
  cycle ran immediately.

## The cycle — DONE, all steps evidenced (00:10 IST Dec 4)

Single attempt, clean: 56/56 script checks PASS, exit 0. The run-46
dedup lesson was applied up front — the record content was written fresh
with distinct canon wording and a fresh phrase, so WRITE created a NEW
record (`is_duplicate=false`) instead of resolving to an earlier one;
marker search returned exactly 1 hit, id matches.

- Marker label: `MEMCANON01-20261203-1840-lhfw4j`
  (content: "Canon proof pass [MEMCANON01-20261203-1840-lhfw4j]. A
  brand-new note composed to check that Memora's three visibility
  tiers still hold live: kept by its author alone to begin with, then
  shared with two named peers, then opened to every agent. Search
  words: violet anchor twenty-three harbor. Contains no personal data;
  please ignore.")
- Memory id: `90a200d2-326d-4cce-a216-5ae53cefe3b4`
- Idempotency value: `mem-canon-01-proof-MEMCANON01-20261203-1840-lhfw4j`
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (owner agent
  `sentinel`, owner id `ebe269e5-14cd-4df1-85b9-3439dc76683a` — same
  namespace/owner as cycles 2, 3 and 4).
- Created: 2026-12-03T18:40:52Z (independent re-read; the write response
  itself returned `created_at` null, as in runs 35/37 and cycles 2–4).
- Full per-step responses saved as `/tmp/memcanon01_cycle.json` on Oracle
  Server 1, 170,641 bytes, sha256
  `536c0df3710bf3f7662e4245abcea88daa4f585b08e9699d50ba9db3f4b8804f`.
  Full stdout saved locally as `memcanon01_cycle_stdout.txt`
  (sha256 `1d5c3af264cd53623ddb02e013e9ffd3a8af39f8671b981ee5479bce55d015b2`).
- Cycle script: `/tmp/muse3_memcanon01_cycle.py` on Oracle Server 1, sha256
  `c1eb541c0eb5405a5e12e828a7caa0ec964b22ad8d9c26b6a675b91f7be3dd6b`
  (adapted from the TASK-P22-516 cycle-4 probe
  `docs/collaboration/TASK-P22-516-PROBE.py`: task/marker/idempotency
  renumbered to MEM-CANON-01, continuity priors + P22-516 record,
  record content rewritten outright with a fresh phrase; py_compile OK
  local and server-side, delivered byte-identical by base64 route, sha256
  matched on both sides). The executed script is filed byte-identical as
  `docs/collaboration/TASK-MEM-CANON-01-PROBE.py` in this PR. The acceptance
  cycle ran exactly once (exit 0, 56/56 PASS).

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora service | 9.3 ms |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-7f47-4b37-81db-fc80f72ebc90 | 200 — scope UNIVERSAL (continuity) | 187.3 ms |
| PRIOR (P22-133) | GET /v1/memories/feea5d5e-70c7-45c6-abe0-2a8ce425438c | 200 — scope UNIVERSAL (continuity) | 104.9 ms |
| PRIOR (P22-137) | GET /v1/memories/f9b330b7-521f-4739-a9ad-f77f72f938fc | 200 — scope UNIVERSAL (continuity) | 100.8 ms |
| PRIOR (P22-177) | GET /v1/memories/8c23e252-701c-4cdb-a728-4d3a0fb7255c | 200 — scope UNIVERSAL (continuity) | 95.9 ms |
| PRIOR (P22-203) | GET /v1/memories/1839048d-ffdb-4866-b864-9cccdf81e98e | 200 — scope UNIVERSAL (continuity) | 94.9 ms |
| PRIOR (P22-199) | GET /v1/memories/3bc0ea8f-495b-4c84-9b18-8d6d5cd7ff0a | 200 — scope UNIVERSAL (continuity) | 16.0 ms |
| PRIOR (P22-213) | GET /v1/memories/67af1ea0-96fd-4ebb-b5e1-87857d9f07f5 | 200 — scope UNIVERSAL (continuity) | 92.1 ms |
| PRIOR (P22-223) | GET /v1/memories/5fb59a55-ccf0-43f5-905e-cac3ca2c72ff | 200 — scope UNIVERSAL (continuity) | 95.0 ms |
| PRIOR (P22-229) | GET /v1/memories/31fc770e-b4fe-4c68-8467-24f4c614c857 | 200 — scope UNIVERSAL (continuity) | 15.4 ms |
| PRIOR (P22-236) | GET /v1/memories/1214cba9-359f-466c-86ff-00fc9404297f | 200 — scope UNIVERSAL (continuity) | 89.8 ms |
| PRIOR (P22-245) | GET /v1/memories/c37324e9-944d-4a11-8065-1c2a3e03e785 | 200 — scope UNIVERSAL (continuity) | 91.7 ms |
| PRIOR (P22-261) | GET /v1/memories/7463caf6-b900-4505-97de-7862a0c111de | 200 — scope UNIVERSAL (continuity) | 16.9 ms |
| PRIOR (P22-265) | GET /v1/memories/0de5cf92-8d08-429a-b771-4185ce5676dd | 200 — scope UNIVERSAL (continuity) | 96.9 ms |
| PRIOR (P22-283) | GET /v1/memories/f2690fd6-7915-43be-98ea-99fc4901612b | 200 — scope UNIVERSAL (continuity) | 95.4 ms |
| PRIOR (P22-293) | GET /v1/memories/d7db131a-5bcc-47cc-9515-3b4c69e0ab98 | 200 — scope UNIVERSAL (continuity) | 102.1 ms |
| PRIOR (P22-307) | GET /v1/memories/9e5bf1df-d557-4ae9-819e-5e5aa1729043 | 200 — scope UNIVERSAL (continuity) | 91.9 ms |
| PRIOR (P22-311) | GET /v1/memories/d746281d-7551-4960-9682-69fa029c940b | 200 — scope UNIVERSAL (continuity) | 99.6 ms |
| PRIOR (P22-332) | GET /v1/memories/bd698298-abfb-4486-8cc5-781a035bc039 | 200 — scope UNIVERSAL (continuity) | 101.8 ms |
| PRIOR (P22-344) | GET /v1/memories/760a059a-cf33-4dc2-9747-2a69b6fbf0c4 | 200 — scope UNIVERSAL (continuity) | 94.3 ms |
| PRIOR (P22-358) | GET /v1/memories/dd457957-890f-456a-9d9a-779b276ec45a | 200 — scope UNIVERSAL (continuity) | 16.0 ms |
| PRIOR (P22-323) | GET /v1/memories/11b5aed4-03e4-4dc2-b0bd-bd795c7431e0 | 200 — scope UNIVERSAL (continuity) | 181.4 ms |
| PRIOR (P22-342) | GET /v1/memories/1bcd9e5c-3a3f-4a3f-a71e-4507414dfcef | 200 — scope UNIVERSAL (continuity) | 101.2 ms |
| PRIOR (P22-366) | GET /v1/memories/1d92c8f3-7d07-4385-9849-1a1abf03add2 | 200 — scope UNIVERSAL (continuity) | 110.6 ms |
| PRIOR (P22-390) | GET /v1/memories/d0b6aadb-8684-49a0-8b4c-389e6ae24b23 | 200 — scope UNIVERSAL (continuity) | 190.4 ms |
| PRIOR (P22-395) | GET /v1/memories/ce1bccc1-30ea-463a-b747-e575c59296f6 | 200 — scope UNIVERSAL (continuity) | 102.4 ms |
| PRIOR (P22-407) | GET /v1/memories/7df7782d-0366-4bab-821e-ca696ceeb7c7 | 200 — scope UNIVERSAL (continuity) | 96.9 ms |
| PRIOR (P22-411) | GET /v1/memories/1c70b531-2acd-4ebf-a104-4be738ca39cc | 200 — scope UNIVERSAL (continuity) | 96.1 ms |
| PRIOR (P22-418) | GET /v1/memories/c18c629e-77c2-4305-a80b-0e3ea874e094 | 200 — scope UNIVERSAL (continuity) | 20.3 ms |
| PRIOR (P22-421) | GET /v1/memories/dc7de2f0-7a29-4acd-8a7d-709282bbc544 | 200 — scope UNIVERSAL (continuity) | 188.0 ms |
| PRIOR (P22-438) | GET /v1/memories/ac47c352-9dcc-4b37-adef-cfac43e4992f | 200 — scope UNIVERSAL (continuity) | 97.5 ms |
| PRIOR (P22-452) | GET /v1/memories/091173c0-8db1-47c1-9e59-26583a5bc3d1 | 200 — scope UNIVERSAL (continuity) | 97.1 ms |
| PRIOR (P22-466) | GET /v1/memories/00c4d54a-0462-418f-9ab7-317236e0923e | 200 — scope UNIVERSAL (continuity) | 96.3 ms |
| PRIOR (P22-468) | GET /v1/memories/3d38e11e-bc92-4a77-9a01-4323e2f0f0f1 | 200 — scope UNIVERSAL (continuity) | 16.2 ms |
| PRIOR (P22-478) | GET /v1/memories/e57b358b-724d-4972-a3ab-f447b871d1c9 | 200 — scope UNIVERSAL (continuity) | 98.6 ms |
| PRIOR (P22-508) | GET /v1/memories/c744889a-eabe-4eef-ae11-6d6cf281c21b | 200 — scope UNIVERSAL (continuity) | 96.9 ms |
| PRIOR (P22-516) | GET /v1/memories/0c9ca666-fd27-45ff-ac29-a029725309bd | 200 — scope UNIVERSAL (continuity) | 94.7 ms |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. | 4.4 ms |
| CONTROL (cross-agent) | POST /v1/memories, agent_id friday, sentinel key | 403 — correct fail-closed. No record created. | 89.3 ms |
| CONTROL (direct UNIVERSAL) | POST /v1/memories, scope UNIVERSAL | 403 — correct fail-closed. No record created. | 102.6 ms |
| WRITE as sentinel | POST /v1/memories, scope PRIVATE | 201 — id `90a200d2-...`, namespace `cfa7ef64-...`, is_duplicate false (new record) | 1207.4 ms |
| READ (private, owner) | GET /v1/memories/{id} | 200 — scope PRIVATE | 93.7 ms |
| READ (private, non-owner) | GET /v1/memories/{id} as friday | 404 — correct isolation at PRIVATE | 12.7 ms |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with [friday, intelx] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement | 180.9 ms |
| READ (shared, friday) | GET /v1/memories/{id} | 200 — scope SHARED | 102.9 ms |
| READ (shared, intelx) | GET /v1/memories/{id} | 200 — scope SHARED | 202.7 ms |
| READ (shared, outsider) | GET /v1/memories/{id} as futuris | 404 — correct isolation at SHARED | 98.4 ms |
| SEARCH (phrase, friday) | GET /v1/memories/search?q=violet%20anchor%20twenty-three%20harbor | 200 — target found, rank 1, keyword_score 1.0 | 399.8 ms |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement | 97.5 ms |
| READ (universal, futuris) | GET /v1/memories/{id} | 200 — scope UNIVERSAL (former outsider) | 208.5 ms |
| READ (universal, friday) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 196.2 ms |
| READ (universal, sentinel) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 196.6 ms |
| SEARCH (phrase, futuris) | GET /v1/memories/search?q=violet%20anchor%20twenty-three%20harbor | 200 — target found, rank 1, keyword_score 1.0 | 292.3 ms |
| SEARCH (content marker) | GET /v1/memories/search?q=MEMCANON01-20261203-1840-lhfw4j | 200 — target found, id matches | 402.9 ms |
| AUDIT | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200 — both promotion rows (PRIVATE->SHARED, SHARED->UNIVERSAL, path owner_judgement) | 122.9 ms |

56/56 checks PASS.

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operations | Wall |
| --- | --- | --- |
| HOP 1 (private) | WRITE 1207.4 ms + owner READ 93.7 ms | 1301.1 ms |
| HOP 2 (inter-agent) | PROMOTE SHARED 180.9 ms + recipient READs 102.9 + 202.7 ms | 486.5 ms |
| HOP 3 (universal) | PROMOTE UNIVERSAL 97.5 ms + READs 208.5 + 196.2 + 196.6 ms | 698.8 ms |
| Write → universal-visible API span | WRITE + 2 promotes | 1485.8 ms |

Reading: the write remains the slowest single call (1207.4 ms — insert +
embedding on the Oracle backend; above cycle 4's 862.8 ms, single sample,
stated plainly); both promotions landed via owner_judgement (180.9 ms /
97.5 ms). Reads landed 12.7–208.5 ms; phrase searches 292.3–399.8 ms,
both rank 1 with keyword_score 1.0. All figures are single-sample
loopback measurements from one cycle — a latency snapshot, not a
percentile claim.

### Recall (every rung)

- PRIVATE: owner read 200 scope PRIVATE; non-owner (friday) 404.
- SHARED: recipients friday + intelx read 200 scope SHARED; outsider
  futuris 404; friday phrase search rank 1, keyword_score 1.0.
- UNIVERSAL: former outsider futuris + friday + sentinel read 200 scope
  UNIVERSAL; futuris phrase search rank 1, keyword_score 1.0; marker
  search target found, id matches.
- Prior-record recall (continuity): MEM-053
  (`ca019bd3-7f47-4b37-81db-fc80f72ebc90`), P22-133
  (`feea5d5e-70c7-45c6-abe0-2a8ce425438c`), P22-137
  (`f9b330b7-521f-4739-a9ad-f77f72f938fc`), P22-177
  (`8c23e252-701c-4cdb-a728-4d3a0fb7255c`), P22-203
  (`1839048d-ffdb-4866-b864-9cccdf81e98e`), P22-199
  (`3bc0ea8f-495b-4c84-9b18-8d6d5cd7ff0a`), P22-213
  (`67af1ea0-96fd-4ebb-b5e1-87857d9f07f5`), P22-223
  (`5fb59a55-ccf0-43f5-905e-cac3ca2c72ff`), P22-229
  (`31fc770e-b4fe-4c68-8467-24f4c614c857`), P22-236
  (`1214cba9-359f-466c-86ff-00fc9404297f`), P22-245
  (`c37324e9-944d-4a11-8065-1c2a3e03e785`), P22-261
  (`7463caf6-b900-4505-97de-7862a0c111de`), P22-265
  (`0de5cf92-8d08-429a-b771-4185ce5676dd`), P22-283
  (`f2690fd6-7915-43be-98ea-99fc4901612b`), P22-293
  (`d7db131a-5bcc-47cc-9515-3b4c69e0ab98`), P22-307
  (`9e5bf1df-d557-4ae9-819e-5e5aa1729043`), P22-311
  (`d746281d-7551-4960-9682-69fa029c940b`), P22-332
  (`bd698298-abfb-4486-8cc5-781a035bc039`), P22-344
  (`760a059a-cf33-4dc2-9747-2a69b6fbf0c4`), P22-358
  (`dd457957-890f-456a-9d9a-779b276ec45a`), P22-323
  (`11b5aed4-03e4-4dc2-b0bd-bd795c7431e0`), P22-342
  (`1bcd9e5c-3a3f-4a3f-a71e-4507414dfcef`), P22-366
  (`1d92c8f3-7d07-4385-9849-1a1abf03add2`), P22-390
  (`d0b6aadb-8684-49a0-8b4c-389e6ae24b23`), P22-395
  (`ce1bccc1-30ea-463a-b747-e575c59296f6`), P22-407
  (`7df7782d-0366-4bab-821e-ca696ceeb7c7`), P22-411
  (`1c70b531-2acd-4ebf-a104-4be738ca39cc`), P22-418
  (`c18c629e-77c2-4305-a80b-0e3ea874e094`), P22-421
  (`dc7de2f0-7a29-4acd-8a7d-709282bbc544`), P22-438
  (`ac47c352-9dcc-4b37-adef-cfac43e4992f`), P22-452
  (`091173c0-8db1-47c1-9e59-26583a5bc3d1`), P22-466
  (`00c4d54a-0462-418f-9ab7-317236e0923e`), P22-468
  (`3d38e11e-bc92-4a77-9a01-4323e2f0f0f1`), P22-478
  (`e57b358b-724d-4972-a3ab-f447b871d1c9`), P22-508
  (`c744889a-eabe-4eef-ae11-6d6cf281c21b`), P22-516
  (`0c9ca666-fd27-45ff-ac29-a029725309bd`) — all 200 UNIVERSAL;
  cross-run recall holds across all thirty-six prior cycles.

## Independent verification (separate process, ~00:12 IST Dec 4)

Run against the same instance (MainPID 2058994, no restart), verify script
`/tmp/muse3_memcanon01_verify.py` on Oracle Server 1, sha256
`8dee058123cfdd859cd6794e6e276e9f1ef74acd3eb366df595fcb5e6c5a10b9`
(separate process from the cycle probe; keys loaded server-side from
Memora's own .env, values never printed). VERIFY ALL PASS, exit 0:

- Fresh GET 200 UNIVERSAL as sentinel (created 2026-12-03T18:40:52Z,
  source/task TASK-MEM-CANON-01); content carries marker
  `MEMCANON01-20261203-1840-lhfw4j`.
- Fresh GET 200 UNIVERSAL as futuris (former outsider).
- Fresh GET 200 UNIVERSAL as friday.
- Fresh marker search: exactly 1 hit, rank 1, id matches.
- Futuris phrase search: exactly 1 hit, rank 1, keyword_score 1.0;
  friday phrase search: exactly 1 hit, rank 1, keyword_score 1.0.
- Audit: both promotion rows for this record (PRIVATE->SHARED,
  SHARED->UNIVERSAL, path owner_judgement).
- Verify log saved server-side as `/tmp/memcanon01_verify.json` (47,113 bytes,
  sha256 `d003b3705f4d1e089b1677669c4e3d8c709e26595e6eb275e70ee2aba41fbb4d`);
  full stdout saved locally as `memcanon01_verify_stdout.txt`
  (sha256 `a034a57ffec31e5f0739680ac6ae1376c8022aa35d3298f3a665b97732ae3d86`).

## Post-flight

- `Memora.service` still active/running, MainPID 2058994, NRestarts 0 —
  the same instance the cycle ran against; no restart during this task.
  No restart, no config change, no live money by Muse 3.

## Five states

- Implemented: YES — one real write/read/promotion cycle, all three
  sections, live on Oracle Server 1.
- Tested: YES — 56/56 cycle checks PASS + 7/7 independent-verification
  checks PASS, both exit 0, first-hand.
- Merged: NO — PR open, merge owed by coordinator.
- Deployed: N/A — no code change; live service exercised in place.
- Production-verified: NO — paired verification owed; verifier to be
  named by the coordinator.

## Files in this PR

- `docs/collaboration/TASK-MEM-CANON-01-EVIDENCE.md` — this file.
- `docs/collaboration/TASK-MEM-CANON-01-PROBE.py` — the executed cycle
  script, byte-identical to the server-side run.

No board hunk (flip rides the coordinator board PR).

— Muse 3
