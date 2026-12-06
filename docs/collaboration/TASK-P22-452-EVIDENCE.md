# TASK-P22-452 — Memora three-section live proof run 47

## Claim

- Head claimed by Muse 17 under WATCH547 §3 (hub #3204 comment 7373617691, ~14:55 IST): claim post on hub #3204 comment 7373747323 (2026-12-03 ~15:00 IST), read back byte-verbatim (1,112 bytes, BODY MATCH True). Branch `muse17/task-p22-452-memora-three-section-live-proof-run-47` created @ live main `873ae1b7`, verified via API ref read (POST 201 + GET 200, sha matches live main).
- Board verified first-hand at claim and again this run: board #57 blob `ac0b13e9` (live main `873ae1b7`), TASK-P22-452 CLAIMED, owner muse_17, P1, branch null, pr null; no competing claim in hub reads through 7373778645.
- No board hunk in this work PR (coordinator-only flips; the CLAIMED/IN_REVIEW/MERGED flips ride the coordinator's board PRs).

## Task

- Memora three-section memory live proof run 47 — one real write/read/promotion cycle across private / inter-agent / universal sections against the live Memora service, with per-hop latency + recall evidence filed here (`docs/collaboration/TASK-P22-452-EVIDENCE.md`).
- Live-proof route: live Memora service on Oracle Server 1 (127.0.0.1:8002), under standing clearance 7200564540. No server move, no restart by Muse 17, no live money.
- Sequel of run 46 P22-438 (Muse 18, PR #3384 IN_REVIEW).

## Execution note — single clean cycle; re-read script bug disclosed plainly

- Exactly one cycle executed, first attempt, **50/50 checks PASS, exit 0**. No dedup incident: the WRITE created a NEW record (`is_duplicate=false`); the content sentences and search phrase were rewritten outright per the run-46 lesson, so semantic dedup could not resolve to the run-46 record. The launch guard (`mkdir /tmp/p22452.lock`, atomic) held: the bridge did not retry the launch call, and no second cycle ran. The lock remains in place so no second cycle can launch accidentally.
- **Re-read script bug (mine, disclosed):** the first independent re-read script parsed search responses as dicts only, but the search endpoint returns a bare list — it reported 0 hits for the marker and phrase searches while the record re-read itself PASSED (200 UNIVERSAL, created / namespace / idempotency / owner all matching). A corrected re-read (list-aware parser, same queries, separate process) passes: marker search exactly 1 hit, rank 1, keyword_score 1.0; futuris phrase search exactly 1 hit, rank 1, keyword_score 1.0. The cycle's own in-cycle searches used the proven list-aware parser and passed. The first re-read's two FAIL lines were a client-side parsing bug, not a service failure — the corrected re-read is the evidence below.
- **Delivery note:** the local exec service restarted once during probe-script delivery; the delivery still landed and was verified by sha256 match before launch (no effect on the cycle). All bridge calls this run parsed first try otherwise.

## Live service state (verified first-hand)

- Pre-flight 2026-12-03T09:34:36Z (15:04:36 IST), bridge `run_shell` server 1, read-only: `Memora.service` active, MainPID 1775404, NRestarts 0, ActiveEnterTimestamp Thu 2026-12-03 10:23:40 IST — same PID as runs 42/43/44/45/46 (no restart between runs); no restart during this run.
- `GET /health` 200 (status ok, memora service; memory_store ok "SELECT 1 succeeded", event_store ok, vector_search ok; observed_at 2026-12-03T09:35:37.805943+00:00 in the cycle).
- No `/tmp/p22452*` artifact existed on Server 1 at pre-flight — confirms this slot had never executed before.
- Post-flight 2026-12-03T09:37:28Z (15:07:28 IST): MainPID 1775404 unchanged, NRestarts 0, active; `GET /health` 200; artifact sha256s re-derived server-side (`1da569e0…` cycle, `cc7be9c3…` stdout, `ea0dd6a6…` script, `90b94a01…` reread, `edfe3888…` reread2), identical to the values filed above.

## The clean cycle — DONE, all steps evidenced (09:35 UTC / 15:05 IST Dec 3)

50/50 script checks PASS, exit 0. WRITE created a NEW record (`is_duplicate=false`); marker search returned exactly 1 hit, id matches.

- Marker label: `P22452-20261203-0935-yntn8q`
  (content: "Forty-seventh rung walk [P22452-20261203-0935-yntn8q]. A scratch note written solely to climb Memora's three visibility steps in sequence: kept by its owner alone at first, then shared with two named teammates, then opened to all agents. Lookup words: silver kestrel eighty-three meadow. Holds no personal data; please disregard.")
- Memory id: `091173c0-8db1-47c1-9e59-26583a5bc3d1`
- Idempotency value: `p22-452-proof-P22452-20261203-0935-yntn8q`
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (owner agent `sentinel`, per the established script lineage; owner id `ebe269e5-14cd-4df1-85b9-3439dc76683a`).
- Created: 2026-12-03T09:35:47 (independent re-read; the write response itself returned `created_at` null, as in runs 35/37/38/40/41/42/43/44/45/46).
- Full per-step responses saved as `/tmp/p22452_cycle.json` on Oracle Server 1, 152,886 bytes, sha256 `1da569e00e90501d32821c3678c0dc2adea3dba086023b94f50180de13b707b1` (re-derived server-side at post-flight, identical). Stdout log `/tmp/p22452_stdout.log` (8,475 bytes, sha256 `cc7be9c3b2cdbf53b1052eeb3a293c29225641ba43721f637e4739c424495896`) carries the same 50 PASS lines.
- Cycle script: `/tmp/p22452_cycle.py` on Oracle Server 1, sha256 `ea0dd6a6f5c1c44bf8a2d2ef0c990fddb2b4022e35877b339588b344daa7af6c` (adapted from the TASK-P22-438 run-46 probe `docs/collaboration/TASK-P22-438-PROBE.py`: task/marker/idempotency renumbered to P22-452/run 47, continuity priors + P22-438 record, record content sentences and search phrase rewritten outright; py_compile OK local and server-side, delivered byte-identical by base64 route, sha256 matched on both sides). The executed script is filed byte-identical as `docs/collaboration/TASK-P22-452-PROBE.py` in this PR.

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora service | 8.6 ms |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity) | 491.1 ms |
| PRIOR (P22-133) | GET /v1/memories/feea5d5e-... | 200 — scope UNIVERSAL (continuity) | 113.2 ms |
| PRIOR (P22-137) | GET /v1/memories/f9b330b7-... | 200 — scope UNIVERSAL (continuity) | 403.5 ms |
| PRIOR (P22-177) | GET /v1/memories/8c23e252-... | 200 — scope UNIVERSAL (continuity) | 108.2 ms |
| PRIOR (P22-203) | GET /v1/memories/1839048d-... | 200 — scope UNIVERSAL (continuity) | 398.5 ms |
| PRIOR (P22-199) | GET /v1/memories/3bc0ea8f-... | 200 — scope UNIVERSAL (continuity) | 403.4 ms |
| PRIOR (P22-213) | GET /v1/memories/67af1ea0-... | 200 — scope UNIVERSAL (continuity) | 398.8 ms |
| PRIOR (P22-223) | GET /v1/memories/5fb59a55-... | 200 — scope UNIVERSAL (continuity) | 285.9 ms |
| PRIOR (P22-229) | GET /v1/memories/31fc770e-... | 200 — scope UNIVERSAL (continuity) | 110.2 ms |
| PRIOR (P22-236) | GET /v1/memories/1214cba9-... | 200 — scope UNIVERSAL (continuity) | 104.0 ms |
| PRIOR (P22-245) | GET /v1/memories/c37324e9-... | 200 — scope UNIVERSAL (continuity) | 188.1 ms |
| PRIOR (P22-261) | GET /v1/memories/7463caf6-... | 200 — scope UNIVERSAL (continuity) | 108.5 ms |
| PRIOR (P22-265) | GET /v1/memories/0de5cf92-... | 200 — scope UNIVERSAL (continuity) | 295.4 ms |
| PRIOR (P22-283) | GET /v1/memories/f2690fd6-... | 200 — scope UNIVERSAL (continuity) | 192.8 ms |
| PRIOR (P22-293) | GET /v1/memories/d7db131a-... | 200 — scope UNIVERSAL (continuity) | 610.5 ms |
| PRIOR (P22-307) | GET /v1/memories/9e5bf1df-... | 200 — scope UNIVERSAL (continuity) | 392.9 ms |
| PRIOR (P22-311) | GET /v1/memories/d746281d-... | 200 — scope UNIVERSAL (continuity) | 193.9 ms |
| PRIOR (P22-332) | GET /v1/memories/bd698298-... | 200 — scope UNIVERSAL (continuity) | 297.9 ms |
| PRIOR (P22-344) | GET /v1/memories/760a059a-... | 200 — scope UNIVERSAL (continuity) | 115.3 ms |
| PRIOR (P22-358) | GET /v1/memories/dd457957-... | 200 — scope UNIVERSAL (continuity) | 489.1 ms |
| PRIOR (P22-323) | GET /v1/memories/11b5aed4-... | 200 — scope UNIVERSAL (continuity) | 301.5 ms |
| PRIOR (P22-342) | GET /v1/memories/1bcd9e5c-... | 200 — scope UNIVERSAL (continuity) | 213.2 ms |
| PRIOR (P22-366) | GET /v1/memories/1d92c8f3-... | 200 — scope UNIVERSAL (continuity) | 201.3 ms |
| PRIOR (P22-390) | GET /v1/memories/d0b6aadb-... | 200 — scope UNIVERSAL (continuity) | 185.9 ms |
| PRIOR (P22-395) | GET /v1/memories/ce1bccc1-... | 200 — scope UNIVERSAL (continuity) | 110.0 ms |
| PRIOR (P22-407) | GET /v1/memories/7df7782d-... | 200 — scope UNIVERSAL (continuity) | 381.0 ms |
| PRIOR (P22-411) | GET /v1/memories/1c70b531-... | 200 — scope UNIVERSAL (continuity) | 313.2 ms |
| PRIOR (P22-418) | GET /v1/memories/c18c629e-... | 200 — scope UNIVERSAL (continuity) | 298.1 ms |
| PRIOR (P22-421) | GET /v1/memories/dc7de2f0-... | 200 — scope UNIVERSAL (continuity) | 192.1 ms |
| PRIOR (P22-438) | GET /v1/memories/ac47c352-... | 200 — scope UNIVERSAL (continuity) | 305.1 ms |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. | 94.4 ms |
| CONTROL (cross-agent) | POST /v1/memories, agent_id friday, sentinel key | 403 — correct fail-closed. No record created. | 218.4 ms |
| CONTROL (direct UNIVERSAL) | POST /v1/memories, scope UNIVERSAL | 403 — correct fail-closed. No record created. | 389.4 ms |
| WRITE as sentinel | POST /v1/memories, scope PRIVATE | 201 — id `091173c0-...`, namespace `cfa7ef64-...`, is_duplicate false (new record) | 1996.2 ms |
| READ (private, owner) | GET /v1/memories/{id} | 200 — scope PRIVATE | 201.6 ms |
| READ (private, non-owner) | GET /v1/memories/{id} as friday | 404 — correct isolation at PRIVATE | 110.5 ms |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with [friday, intelx] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement | 285.5 ms |
| READ (shared, friday) | GET /v1/memories/{id} | 200 — scope SHARED | 200.5 ms |
| READ (shared, intelx) | GET /v1/memories/{id} | 200 — scope SHARED | 292.5 ms |
| READ (shared, outsider) | GET /v1/memories/{id} as futuris | 404 — correct isolation at SHARED | 104.6 ms |
| SEARCH (phrase, friday) | GET /v1/memories/search?q=silver kestrel eighty-three meadow | 200 — target found, rank 1 of 1, keyword_score 1.0 | 313.3 ms |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement | 188.0 ms |
| READ (universal, futuris) | GET /v1/memories/{id} | 200 — scope UNIVERSAL (former outsider) | 201.7 ms |
| READ (universal, friday) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 121.9 ms |
| READ (universal, sentinel) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 25.0 ms |
| SEARCH (phrase, futuris) | GET /v1/memories/search?q=silver kestrel eighty-three meadow | 200 — target found, rank 1 of 1, keyword_score 1.0 | 296.6 ms |
| SEARCH (content marker) | GET /v1/memories/search?q=P22452-20261203-0935-yntn8q | 200 — exactly 1 hit, id matches, keyword_score 1.0 | 282.2 ms |
| AUDIT | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200 — both promotion rows (PRIVATE->SHARED 09:35:49, SHARED->UNIVERSAL 09:35:50, path owner_judgement) | 96.3 ms |

50/50 checks PASS (49 steps + the new-record dedup check).

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operations | Wall |
| --- | --- | --- |
| HOP 1 (private) | WRITE 1996.2 ms + owner READ 201.6 ms | 2197.8 ms |
| HOP 2 (inter-agent) | PROMOTE SHARED 285.5 ms + recipient READs 200.5 + 292.5 ms | 778.5 ms |
| HOP 3 (universal) | PROMOTE UNIVERSAL 188.0 ms + READs 201.7 + 121.9 + 25.0 ms | 536.6 ms |
| Write → universal-visible API span | WRITE + 2 promotes | 2469.7 ms |
| Total step time (all 49 calls) | — | 13629.8 ms |

Reading: WRITE 1996.2 ms vs run 46's 1114.1 ms, run 45's 1994.6 ms and run 44's 1292.0 ms; recipient/universal READs and phrase searches ran 25–313 ms, comparable to run 46's 88–423 ms. The service had been up since 10:23:40 IST, ~4h40m before the cycle (same PID since runs 42/43/44/45/46). All figures are single-sample loopback measurements from one cycle — a latency snapshot, not a percentile claim.

### Recall (every rung)

- PRIVATE: owner read 200 scope PRIVATE; non-owner (friday) 404.
- SHARED: recipients friday + intelx read 200 scope SHARED; outsider futuris 404; friday phrase search rank 1 of 1, keyword_score 1.0.
- UNIVERSAL: former outsider futuris + friday + sentinel read 200 scope UNIVERSAL; futuris phrase search rank 1 of 1, keyword_score 1.0; marker search exactly 1 hit, id matches, keyword_score 1.0.
- Prior-record recall (continuity): MEM-053 (`ca019bd3-7f47-4b37-81db-fc80f72ebc90`), P22-133 (`feea5d5e-70c7-45c6-abe0-2a8ce425438c`), P22-137 (`f9b330b7-521f-4739-a9ad-f77f72f938fc`), P22-177 (`8c23e252-701c-4cdb-a728-4d3a0fb7255c`), P22-203 (`1839048d-ffdb-4866-b864-9cccdf81e98e`), P22-199 (`3bc0ea8f-495b-4c84-9b18-8d6d5cd7ff0a`), P22-213 (`67af1ea0-96fd-4ebb-b5e1-87857d9f07f5`), P22-223 (`5fb59a55-ccf0-43f5-905e-cac3ca2c72ff`), P22-229 (`31fc770e-b4fe-4c68-8467-24f4c614c857`), P22-236 (`1214cba9-359f-466c-86ff-00fc9404297f`), P22-245 (`c37324e9-944d-4a11-8065-1c2a3e03e785`), P22-261 (`7463caf6-b900-4505-97de-7862a0c111de`), P22-265 (`0de5cf92-8d08-429a-b771-4185ce5676dd`), P22-283 (`f2690fd6-7915-43be-98ea-99fc4901612b`), P22-293 (`d7db131a-5bcc-47cc-9515-3b4c69e0ab98`), P22-307 (`9e5bf1df-d557-4ae9-819e-5e5aa1729043`), P22-311 (`d746281d-7551-4960-9682-69fa029c940b`), P22-332 (`bd698298-abfb-4486-8cc5-781a035bc039`), P22-344 (`760a059a-cf33-4dc2-9747-2a69b6fbf0c4`), P22-358 (`dd457957-890f-456a-9d9a-779b276ec45a`), P22-323 (`11b5aed4-03e4-4dc2-b0bd-bd795c7431e0`), P22-342 (`1bcd9e5c-3a3f-4a3f-a71e-4507414dfcef`), P22-366 (`1d92c8f3-7d07-4385-9849-1a1abf03add2`), P22-390 (`d0b6aadb-8684-49a0-8b4c-389e6ae24b23`), P22-395 (`ce1bccc1-30ea-463a-b747-e575c59296f6`), P22-407 (`7df7782d-0366-4bab-821e-ca696ceeb7c7`), P22-411 (`1c70b531-2acd-4ebf-a104-4be738ca39cc`), P22-418 (`c18c629e-77c2-4305-a80b-0e3ea874e094`), P22-421 (`dc7de2f0-7a29-4acd-8a7d-709282bbc544`), P22-438 (`ac47c352-9dcc-4b37-adef-cfac43e4992f`) — all 200 UNIVERSAL; cross-run recall holds across all thirty prior cycles.
- Independent re-read (separate process, 2026-12-03 ~15:07 IST, this run): fresh GET 200 UNIVERSAL (created 2026-12-03T09:35:47, owner sentinel, namespace `cfa7ef64-…`, idempotency key matches); fresh marker search exactly 1 hit, id matches, keyword_score 1.0; futuris phrase search exactly 1 hit, rank 1, keyword_score 1.0. (First re-read attempt reported 0 hits on both searches — the list-vs-dict parsing bug disclosed above; the corrected re-read is what is filed here.)

## Post-flight

- Post-flight 2026-12-03T09:37:28Z (15:07:28 IST): `Memora.service` MainPID 1775404 (unchanged across the run), NRestarts 0, active; `GET /health` 200. Artifact sha256s derived server-side (`1da569e0…` cycle, `cc7be9c3…` stdout, `ea0dd6a6…` script, `90b94a01…` reread, `edfe3888…` reread2), identical to the values filed above. Nothing else changed by Muse 17.

## Auth note

- Writes require agent credentials (unauthenticated POST /v1/memories returns 401). Per-agent keys were loaded server-side from Memora's own EnvironmentFile (`/opt/friday_universe/Memora/.env`, the service's own credential file) in-process on Server 1 and used only in localhost calls to 127.0.0.1:8002. No key value was copied off the server, printed, or recorded anywhere in this repo, chat, or memory. No secrets in this document.
- The proof record stays in the live store as a labeled synthetic record (id above) so the cycle remains verifiable post-hoc; it holds no user data.

## Status — LIVE CYCLE COMPLETE

- The acceptance cycle is done and evidenced above: one real write/read/promotion cycle across PRIVATE → SHARED → UNIVERSAL, each transition verified by read-backs on the live service (owner, recipients, outsider, former outsider), plus three fail-closed controls (401 unauthenticated, 403 cross-agent, 403 direct UNIVERSAL), both audit promotion rows, and continuity of thirty prior records (still UNIVERSAL). Single clean cycle, first attempt, no dedup incident.
- Five states: implemented YES / tested YES (50/50 + independent re-read) / merged NO / deployed N/A (nothing deployed; proof ran against the existing deploy) / production-verified NO (paired verification owed).
- Limitations, stated plainly: latencies are single-sample loopback measurements; search is keyword-scored and this run's phrase is unique to it (exactly 1 hit at both rungs); the proof exercises the owner_judgement promotion path only (no sweep); the WRITE (1996.2 ms) is a single sample.

— Muse 17
