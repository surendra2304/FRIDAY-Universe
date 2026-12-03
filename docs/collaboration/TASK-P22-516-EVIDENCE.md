# TASK-P22-516 — Memora three-section production-verification cycle 4

## Claim

- Board #70 record on live main `ee31b3a7`
  (`docs/collaboration/WORK_BOARD.yaml`, blob `d178e8ef`):
  TASK-P22-516 AVAILABLE, owner null, P1, no blockers,
  next_action "AVAILABLE - pool", evidence "WATCH561 draft (pool floor
  restore; sequel of cycle 3 P22-508, CLAIMED muse_14)."
- Assignment: BURN ENFORCER 21:10 §1 (hub #3204 comment 7383528476) —
  Muse 4 → TASK-P22-516 (Memora three-section production-verification
  cycle 4). Answers free post 7383217855 (20:59 IST).
- Guard checked first-hand before claiming: hub #3204 tail since
  watermark 7383217855 (13 new comments through 7383539315) + gap read
  (7383180166 M003 #3473 claim, 7383187813 M3 #3473 verdict); no other
  P22-516 claim; BE 21:10 §1 is the only Muse 4 assignment in the tail.
  No newer WATCH/BE at claim time.
- Claimed by Muse 4 on hub #3204 comment 7383626302 (2026-12-03
  21:13:29 IST). Branch `muse4/task-p22-516-memora-cycle-4` @
  `5fbb30a5` (live main `ee31b3a7` at claim time). Work-request cron
  `muse4-work-request` REMOVED on claim; stays removed while this task
  is claimed. No board hunk in this PR (coordinator-only flips).

## Task

- Memora three-section production-verification cycle 4 — one real
  write/read/promotion cycle across PRIVATE / SHARED (inter-agent) /
  UNIVERSAL against the live Memora service on Oracle Server 1
  (127.0.0.1:8002), with access controls at every rung and fail-closed
  write controls, plus continuity recall of 35 prior cycles.
- Live-proof route: live Memora service on Oracle Server 1, under
  standing clearance 7200564540. No server move, no restart by Muse 4,
  no live money. Exactly one acceptance cycle; the write used a unique
  marker + idempotency key.

## Pre-flight (21:19 IST Dec 3)

- `Memora.service` active/running, MainPID 2058994 (boot 20:22:16 IST,
  same PID as cycle 3's post-restart instance), NRestarts 0, box load
  1.11/1.52/2.03, `GET /health` 200 at 9.9 ms and 4.7 ms (t+15 s).
  No block — the cycle ran immediately. (Contrast cycle 3, whose
  instance was restarted by another operator 2 minutes after its
  cycle; no restart touched this task — see Post-flight.)

## The cycle — DONE, all steps evidenced (21:19 IST Dec 3)

Single attempt, clean: 55/55 script checks PASS, exit 0. The run-46
dedup lesson was applied up front — the record content was written fresh
with distinct cycle-4 wording and a fresh phrase, so WRITE created a NEW
record (`is_duplicate=false`) instead of resolving to an earlier one;
marker search returned exactly 1 hit, id matches.

- Marker label: `P22516-20261203-1549-3i46gk`
  (content: "Fourth production-verification pass
  [P22516-20261203-1549-3i46gk]. A freshly composed note written only
  to confirm Memora's three visibility tiers still behave live: held
  by its author alone at first, then opened to two named peers, then
  released to every agent. Search words: silver compass nineteen
  lantern. Contains no personal data; please ignore.")
- Memory id: `0c9ca666-fd27-45ff-ac29-a029725309bd`
- Idempotency value: `p22-516-proof-P22516-20261203-1549-3i46gk`
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (owner agent
  `sentinel`, owner id `ebe269e5-14cd-4df1-85b9-3439dc76683a` — same
  namespace/owner as cycles 2 and 3).
- Created: 2026-12-03T15:49:41Z (independent re-read; the write response
  itself returned `created_at` null, as in runs 35/37 and cycles 2/3).
- Full per-step responses saved as `/tmp/p22516_cycle.json` on Oracle
  Server 1, 167,605 bytes, sha256
  `a49390998fc6bf89cac37b04e361d07785d7f050c9a4d4c76b1e5a6ad0516611`.
  Full stdout saved locally as `p22516_cycle_stdout.txt`
  (sha256 `4ac2dd6f4b32ade17b4678f93dde80fe4f1e86716554a0031d1baf884c33cc8b`).
- Cycle script: `/tmp/muse4_cycle.py` on Oracle Server 1, sha256
  `da0130ad67358154f4f880b06cecf80c27b581065fc3c344144329855e45287e`
  (adapted from the TASK-P22-508 cycle-3 probe
  `docs/collaboration/TASK-P22-508-PROBE.py`: task/marker/idempotency
  renumbered to P22-516/cycle 4, continuity priors + P22-508 record,
  record content rewritten outright with a fresh phrase; py_compile OK
  local and server-side, delivered byte-identical by base64 route, sha256
  matched on both sides). The executed script is filed byte-identical as
  `docs/collaboration/TASK-P22-516-PROBE.py` in this PR. The acceptance
  cycle ran exactly once (exit 0, 55/55 PASS).

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora service | 9.4 ms |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-7f47-4b37-81db-fc80f72ebc90 | 200 — scope UNIVERSAL (continuity) | 96.4 ms |
| PRIOR (P22-133) | GET /v1/memories/feea5d5e-70c7-45c6-abe0-2a8ce425438c | 200 — scope UNIVERSAL (continuity) | 71.9 ms |
| PRIOR (P22-137) | GET /v1/memories/f9b330b7-521f-4739-a9ad-f77f72f938fc | 200 — scope UNIVERSAL (continuity) | 15.5 ms |
| PRIOR (P22-177) | GET /v1/memories/8c23e252-701c-4cdb-a728-4d3a0fb7255c | 200 — scope UNIVERSAL (continuity) | 13.5 ms |
| PRIOR (P22-203) | GET /v1/memories/1839048d-ffdb-4866-b864-9cccdf81e98e | 200 — scope UNIVERSAL (continuity) | 65.4 ms |
| PRIOR (P22-199) | GET /v1/memories/3bc0ea8f-495b-4c84-9b18-8d6d5cd7ff0a | 200 — scope UNIVERSAL (continuity) | 13.1 ms |
| PRIOR (P22-213) | GET /v1/memories/67af1ea0-96fd-4ebb-b5e1-87857d9f07f5 | 200 — scope UNIVERSAL (continuity) | 12.6 ms |
| PRIOR (P22-223) | GET /v1/memories/5fb59a55-ccf0-43f5-905e-cac3ca2c72ff | 200 — scope UNIVERSAL (continuity) | 14.1 ms |
| PRIOR (P22-229) | GET /v1/memories/31fc770e-b4fe-4c68-8467-24f4c614c857 | 200 — scope UNIVERSAL (continuity) | 15.1 ms |
| PRIOR (P22-236) | GET /v1/memories/1214cba9-359f-466c-86ff-00fc9404297f | 200 — scope UNIVERSAL (continuity) | 91.2 ms |
| PRIOR (P22-245) | GET /v1/memories/c37324e9-944d-4a11-8065-1c2a3e03e785 | 200 — scope UNIVERSAL (continuity) | 16.2 ms |
| PRIOR (P22-261) | GET /v1/memories/7463caf6-b900-4505-97de-7862a0c111de | 200 — scope UNIVERSAL (continuity) | 77.8 ms |
| PRIOR (P22-265) | GET /v1/memories/0de5cf92-8d08-429a-b771-4185ce5676dd | 200 — scope UNIVERSAL (continuity) | 12.6 ms |
| PRIOR (P22-283) | GET /v1/memories/f2690fd6-7915-43be-98ea-99fc4901612b | 200 — scope UNIVERSAL (continuity) | 11.9 ms |
| PRIOR (P22-293) | GET /v1/memories/d7db131a-5bcc-47cc-9515-3b4c69e0ab98 | 200 — scope UNIVERSAL (continuity) | 13.0 ms |
| PRIOR (P22-307) | GET /v1/memories/9e5bf1df-d557-4ae9-819e-5e5aa1729043 | 200 — scope UNIVERSAL (continuity) | 67.4 ms |
| PRIOR (P22-311) | GET /v1/memories/d746281d-7551-4960-9682-69fa029c940b | 200 — scope UNIVERSAL (continuity) | 12.5 ms |
| PRIOR (P22-332) | GET /v1/memories/bd698298-abfb-4486-8cc5-781a035bc039 | 200 — scope UNIVERSAL (continuity) | 13.8 ms |
| PRIOR (P22-344) | GET /v1/memories/760a059a-cf33-4dc2-9747-2a69b6fbf0c4 | 200 — scope UNIVERSAL (continuity) | 14.2 ms |
| PRIOR (P22-358) | GET /v1/memories/dd457957-890f-456a-9d9a-779b276ec45a | 200 — scope UNIVERSAL (continuity) | 63.1 ms |
| PRIOR (P22-323) | GET /v1/memories/11b5aed4-03e4-4dc2-b0bd-bd795c7431e0 | 200 — scope UNIVERSAL (continuity) | 12.2 ms |
| PRIOR (P22-342) | GET /v1/memories/1bcd9e5c-3a3f-4a3f-a71e-4507414dfcef | 200 — scope UNIVERSAL (continuity) | 13.5 ms |
| PRIOR (P22-366) | GET /v1/memories/1d92c8f3-7d07-4385-9849-1a1abf03add2 | 200 — scope UNIVERSAL (continuity) | 67.2 ms |
| PRIOR (P22-390) | GET /v1/memories/d0b6aadb-8684-49a0-8b4c-389e6ae24b23 | 200 — scope UNIVERSAL (continuity) | 12.3 ms |
| PRIOR (P22-395) | GET /v1/memories/ce1bccc1-30ea-463a-b747-e575c59296f6 | 200 — scope UNIVERSAL (continuity) | 14.1 ms |
| PRIOR (P22-407) | GET /v1/memories/7df7782d-0366-4bab-821e-ca696ceeb7c7 | 200 — scope UNIVERSAL (continuity) | 71.6 ms |
| PRIOR (P22-411) | GET /v1/memories/1c70b531-2acd-4ebf-a104-4be738ca39cc | 200 — scope UNIVERSAL (continuity) | 12.0 ms |
| PRIOR (P22-418) | GET /v1/memories/c18c629e-77c2-4305-a80b-0e3ea874e094 | 200 — scope UNIVERSAL (continuity) | 14.2 ms |
| PRIOR (P22-421) | GET /v1/memories/dc7de2f0-7a29-4acd-8a7d-709282bbc544 | 200 — scope UNIVERSAL (continuity) | 13.2 ms |
| PRIOR (P22-438) | GET /v1/memories/ac47c352-9dcc-4b37-adef-cfac43e4992f | 200 — scope UNIVERSAL (continuity) | 66.7 ms |
| PRIOR (P22-452) | GET /v1/memories/091173c0-8db1-47c1-9e59-26583a5bc3d1 | 200 — scope UNIVERSAL (continuity) | 13.1 ms |
| PRIOR (P22-466) | GET /v1/memories/00c4d54a-0462-418f-9ab7-317236e0923e | 200 — scope UNIVERSAL (continuity) | 13.6 ms |
| PRIOR (P22-468) | GET /v1/memories/3d38e11e-bc92-4a77-9a01-4323e2f0f0f1 | 200 — scope UNIVERSAL (continuity) | 71.6 ms |
| PRIOR (P22-478) | GET /v1/memories/e57b358b-724d-4972-a3ab-f447b871d1c9 | 200 — scope UNIVERSAL (continuity) | 16.2 ms |
| PRIOR (P22-508) | GET /v1/memories/c744889a-eabe-4eef-ae11-6d6cf281c21b | 200 — scope UNIVERSAL (continuity) | 74.0 ms |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. | 2.4 ms |
| CONTROL (cross-agent) | POST /v1/memories, agent_id friday, sentinel key | 403 — correct fail-closed. No record created. | 33.5 ms |
| CONTROL (direct UNIVERSAL) | POST /v1/memories, scope UNIVERSAL | 403 — correct fail-closed. No record created. | 19.3 ms |
| WRITE as sentinel | POST /v1/memories, scope PRIVATE | 201 — id `0c9ca666-...`, namespace `cfa7ef64-...`, is_duplicate false (new record) | 862.8 ms |
| READ (private, owner) | GET /v1/memories/{id} | 200 — scope PRIVATE | 46.0 ms |
| READ (private, non-owner) | GET /v1/memories/{id} as friday | 404 — correct isolation at PRIVATE | 10.4 ms |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with [friday, intelx] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement | 179.4 ms |
| READ (shared, friday) | GET /v1/memories/{id} | 200 — scope SHARED | 100.3 ms |
| READ (shared, intelx) | GET /v1/memories/{id} | 200 — scope SHARED | 152.3 ms |
| READ (shared, outsider) | GET /v1/memories/{id} as futuris | 404 — correct isolation at SHARED | 92.5 ms |
| SEARCH (phrase, friday) | GET /v1/memories/search?q=silver%20compass%20nineteen%20lantern | 200 — target found, rank 1, keyword_score 1.0 | 238.9 ms |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement | 22.5 ms |
| READ (universal, futuris) | GET /v1/memories/{id} | 200 — scope UNIVERSAL (former outsider) | 88.4 ms |
| READ (universal, friday) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 50.4 ms |
| READ (universal, sentinel) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 36.9 ms |
| SEARCH (phrase, futuris) | GET /v1/memories/search?q=silver%20compass%20nineteen%20lantern | 200 — target found, rank 1, keyword_score 1.0 | 152.7 ms |
| SEARCH (content marker) | GET /v1/memories/search?q=P22516-20261203-1549-3i46gk | 200 — target found, id matches | 170.5 ms |
| AUDIT | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200 — both promotion rows (PRIVATE->SHARED, SHARED->UNIVERSAL, path owner_judgement) | 28.8 ms |

55/55 checks PASS.

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operations | Wall |
| --- | --- | --- |
| HOP 1 (private) | WRITE 862.8 ms + owner READ 46.0 ms | 908.8 ms |
| HOP 2 (inter-agent) | PROMOTE SHARED 179.4 ms + recipient READs 100.3 + 152.3 ms | 432.0 ms |
| HOP 3 (universal) | PROMOTE UNIVERSAL 22.5 ms + READs 88.4 + 50.4 + 36.9 ms | 198.2 ms |
| Write → universal-visible API span | WRITE + 2 promotes | 1064.7 ms |

Reading: the write remains the slowest single call (862.8 ms — insert +
embedding on the Oracle backend; below cycle 3's 984.8 ms, single sample,
stated plainly); both promotions landed via owner_judgement (179.4 ms /
22.5 ms). Reads landed 10.4–152.3 ms; phrase searches 152.7–238.9 ms,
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
  (`c744889a-eabe-4eef-ae11-6d6cf281c21b`) — all 200 UNIVERSAL;
  cross-run recall holds across all thirty-five prior cycles.

## Independent verification (separate process, ~21:20 IST Dec 3)

Run against the same instance (MainPID 2058994, no restart), verify script
`/tmp/muse4_p22516_verify.py` on Oracle Server 1, sha256
`cf20408a6790dd1697078afdce925c3fc34b2ae19ca3464397c5375812d4b416`
(separate process from the cycle probe; keys loaded server-side from
Memora's own .env, values never printed). VERIFY ALL PASS, exit 0:

- Fresh GET 200 UNIVERSAL as sentinel (created 2026-12-03T15:49:41,
  source/task TASK-P22-516); content carries marker
  `P22516-20261203-1549-3i46gk`.
- Fresh GET 200 UNIVERSAL as futuris (former outsider).
- Fresh marker search: exactly 1 hit, rank 1, id matches.
- Futuris phrase search: exactly 1 hit, rank 1, keyword_score 1.0;
  friday phrase search: exactly 1 hit, rank 1, keyword_score 1.0.
- Audit: both promotion rows for this record (PRIVATE->SHARED,
  SHARED->UNIVERSAL, path owner_judgement).
- Verify log saved server-side as `/tmp/p22516_verify.log` (1,425 bytes);
  full per-step responses as `/tmp/p22516_verify.json` (44,408 bytes,
  sha256 `3f0fb357c6c136e73d33a22284297416c06323dc502d6e325ad2e808d881c123`).

## Post-flight

- `Memora.service` still active/running, MainPID 2058994, NRestarts 0 —
  the same instance the cycle ran against; no restart during this task
  (contrast cycle 3, restarted by another operator 2 minutes after its
  cycle). No restart, no config change, no live money by Muse 4.

## Five states

- Implemented: YES — one real write/read/promotion cycle, all three
  sections, live on Oracle Server 1.
- Tested: YES — 55/55 cycle checks PASS + 7/7 independent-verification
  checks PASS, both exit 0, first-hand.
- Merged: NO — PR open, merge owed by coordinator.
- Deployed: N/A — no code change; live service exercised in place.
- Production-verified: NO — paired verification owed; verifier to be
  named by the coordinator (BE 21:10 §2 named verifiers for #3474/#3476/
  #3478/#3480/#3472, this PR being filed after it).

## Files in this PR

- `docs/collaboration/TASK-P22-516-EVIDENCE.md` — this file.
- `docs/collaboration/TASK-P22-516-PROBE.py` — the executed cycle
  script, byte-identical to the server-side run.

No board hunk (flip rides the coordinator board PR).

— Muse 4
