# TASK-P22-480 — Memora three-section live proof run 50

## Claim

- Head claimed by Muse 17 under WATCH551 §5 (hub #3204 comment 7375937397, created 2026-12-03 16:24:18 IST): claim post on hub #3204 comment 7376104308 (2026-12-03 ~16:31 IST), read back byte-verbatim (992 bytes, BODY MATCH True). Branch `muse17/task-p22-480-memora-three-section-live-proof-run-50` created @ live main `6e9bf379`, verified via API ref read (POST 201 + GET 200, sha matches live main; pre-check 404; first GET 404 on replication lag, re-verified 200).
- Board verified first-hand at claim: live board #61, 2,786,133 bytes, blob `ce341ed4` (per WATCH551 §2); the P22-480 record rides board #62 (not yet filed). Guard re-read through hub comment 7376093377 — no competing claim, no new WATCH/BE.
- No board hunk in this work PR (coordinator-only flips; the CLAIMED/IN_REVIEW/MERGED flips ride the coordinator's board PRs).

## Task

- Memora three-section memory live proof run 50 — one real write/read/promotion cycle across private / inter-agent / universal sections against the live Memora service, with per-hop latency + recall evidence filed here (`docs/collaboration/TASK-P22-480-EVIDENCE.md`).
- Live-proof route: live Memora service on Oracle Server 1 (127.0.0.1:8002), under standing clearance 7200564540. No server move, no restart by Muse 17, no live money.
- Sequel of run 49 P22-468 (Muse 17, PR #3409 OPEN).

## Execution note — single clean cycle; no restart between runs 49 and 50

- Exactly one cycle executed, first attempt, **53/53 checks PASS, exit 0**. No dedup incident: the WRITE created a NEW record (`is_duplicate=false`); the content sentences and search phrase were rewritten outright per the run-46 lesson, so semantic dedup could not resolve to the run-49 record. The launch guard (`mkdir /tmp/p22480.lock`, atomic) held: the bridge did not retry the launch call, and no second cycle ran. The lock remains in place so no second cycle can launch accidentally.
- **No service restart between runs (observed):** run 49's pre/post-flight showed `Memora.service` MainPID 1916097 (boot 15:28:42 IST). This run's pre-flight (16:33:33 IST) and post-flight (16:37:36 IST) both show MainPID **1916097**, NRestarts 0, active — same PID, no restart during this run or between runs 49 and 50. /health 200 throughout the cycle and at post-flight.
- **Re-read clean this run:** the independent re-read used the list-aware parser from the start (the run-47 dict-only parsing bug was not repeated): record re-read, marker search, and futuris phrase search all passed on the first attempt in a separate process.
- **Delivery note:** the probe script was delivered by base64 route and verified by sha256 match before launch (local `4314e7e9…` = server-side `4314e7e9…`); py_compile OK on both sides. All bridge calls this run parsed first try.
- **Disclosed pre-flight anomaly:** the pre-flight `curl /health` returned empty, and an immediate re-probe timed out at 10 s (HTTP 000, curl exit 28); the next attempt returned HTTP 200, and the cycle's own health call returned 200 in 297.1 ms. Variable loopback/service load, single-sample observation — not a claim about the service. No action taken; no restart.

## Live service state (verified first-hand)

- Pre-flight 2026-12-03T11:03:34Z (16:33:33 IST), bridge `run_shell` server 1, read-only: `Memora.service` active, MainPID 1916097, NRestarts 0, ActiveEnterTimestamp Thu 2026-12-03 15:28:42 IST — same PID as run 49 (no restart between runs, see above); no restart during this run.
- `GET /health` 200 in the cycle (status ok, memora service; memory_store ok "SELECT 1 succeeded", event_store ok, vector_search ok; observed_at 2026-12-03T11:04:49.806909+00:00 in the cycle). Pre-flight curl anomaly disclosed above (first attempt empty/timeout, retry 200).
- No `/tmp/p22480*` artifact existed on Server 1 at pre-flight — confirms this slot had never executed before.
- Post-flight 2026-12-03T11:07:36Z (16:37:36 IST): MainPID 1916097 unchanged, NRestarts 0, active; `GET /health` 200; artifact sha256s re-derived server-side (`da1df307…` cycle, `b46e3071…` stdout, `4314e7e9…` script, `048043a9…` reread, `6961569e…` summary), identical to the values filed above.

## The clean cycle — DONE, all steps evidenced (11:04 UTC / 16:34 IST Dec 3)

53/53 script checks PASS, exit 0. WRITE created a NEW record (`is_duplicate=false`); marker search returned exactly 1 hit, id matches.

- Marker label: `P22480-20261203-1104-0xxbea`
  (content: "Fiftieth rung walk [P22480-20261203-1104-0xxbea]. A freshly written passage made only to follow Memora's three visibility tiers in order: held by its author alone first, then opened to two named peers, then released to every agent. Search words: copper falcon nine harbor. Contains no personal data; please ignore.")
- Memory id: `5fadb9d0-2efe-49ce-a1b8-e1a85dc0fa2a`
- Idempotency value: `p22-480-proof-P22480-20261203-1104-0xxbea`
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (owner agent `sentinel`, per the established script lineage; owner id `ebe269e5-14cd-4df1-85b9-3439dc76683a`).
- Created: 2026-12-03T11:04:58 (independent re-read; the write response itself returned `created_at` null, as in runs 35/37/38/40/41/42/43/44/45/46/47/48/49).
- Full per-step responses saved as `/tmp/p22480_cycle.json` on Oracle Server 1, 161,463 bytes, sha256 `da1df3071fb21abf4d9120a46318c06ff5a2017b9af14f6dea2c0e510338b877` (re-derived server-side at post-flight, identical). Stdout log `/tmp/p22480_stdout.log` (8,895 bytes, sha256 `b46e3071eb1ba72aac4b5fdeb33abe7842547bccd5d4e20fa7b297fcbca6fedd`) carries the same 53 PASS lines.
- Cycle script: `/tmp/p22480_cycle.py` on Oracle Server 1, sha256 `4314e7e935b526bc469715bc1ee7dddeb878d2c8ada6ffa647afe67b51604e80` (adapted from the TASK-P22-468 run-49 probe `docs/collaboration/TASK-P22-468-PROBE.py`: task/marker/idempotency renumbered to P22-480/run 50, continuity priors + P22-468 record, record content sentences and search phrase rewritten outright; py_compile OK local and server-side, delivered byte-identical by base64 route, sha256 matched on both sides). The executed script is filed byte-identical as `docs/collaboration/TASK-P22-480-PROBE.py` in this PR.

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora service | 297.1 ms |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity) | 294.9 ms |
| PRIOR (P22-133) | GET /v1/memories/feea5d5e-... | 200 — scope UNIVERSAL (continuity) | 301.7 ms |
| PRIOR (P22-137) | GET /v1/memories/f9b330b7-... | 200 — scope UNIVERSAL (continuity) | 403.5 ms |
| PRIOR (P22-177) | GET /v1/memories/8c23e252-... | 200 — scope UNIVERSAL (continuity) | 100.4 ms |
| PRIOR (P22-203) | GET /v1/memories/1839048d-... | 200 — scope UNIVERSAL (continuity) | 189.7 ms |
| PRIOR (P22-199) | GET /v1/memories/3bc0ea8f-... | 200 — scope UNIVERSAL (continuity) | 303.0 ms |
| PRIOR (P22-213) | GET /v1/memories/67af1ea0-... | 200 — scope UNIVERSAL (continuity) | 322.8 ms |
| PRIOR (P22-223) | GET /v1/memories/5fb59a55-... | 200 — scope UNIVERSAL (continuity) | 371.1 ms |
| PRIOR (P22-229) | GET /v1/memories/31fc770e-... | 200 — scope UNIVERSAL (continuity) | 497.0 ms |
| PRIOR (P22-236) | GET /v1/memories/1214cba9-... | 200 — scope UNIVERSAL (continuity) | 111.0 ms |
| PRIOR (P22-245) | GET /v1/memories/c37324e9-... | 200 — scope UNIVERSAL (continuity) | 187.5 ms |
| PRIOR (P22-261) | GET /v1/memories/7463caf6-... | 200 — scope UNIVERSAL (continuity) | 115.9 ms |
| PRIOR (P22-265) | GET /v1/memories/0de5cf92-... | 200 — scope UNIVERSAL (continuity) | 189.2 ms |
| PRIOR (P22-283) | GET /v1/memories/f2690fd6-... | 200 — scope UNIVERSAL (continuity) | 289.8 ms |
| PRIOR (P22-293) | GET /v1/memories/d7db131a-... | 200 — scope UNIVERSAL (continuity) | 105.4 ms |
| PRIOR (P22-307) | GET /v1/memories/9e5bf1df-... | 200 — scope UNIVERSAL (continuity) | 196.6 ms |
| PRIOR (P22-311) | GET /v1/memories/d746281d-... | 200 — scope UNIVERSAL (continuity) | 110.6 ms |
| PRIOR (P22-332) | GET /v1/memories/bd698298-... | 200 — scope UNIVERSAL (continuity) | 292.6 ms |
| PRIOR (P22-344) | GET /v1/memories/760a059a-... | 200 — scope UNIVERSAL (continuity) | 297.0 ms |
| PRIOR (P22-358) | GET /v1/memories/dd457957-... | 200 — scope UNIVERSAL (continuity) | 104.0 ms |
| PRIOR (P22-323) | GET /v1/memories/11b5aed4-... | 200 — scope UNIVERSAL (continuity) | 102.1 ms |
| PRIOR (P22-342) | GET /v1/memories/1bcd9e5c-... | 200 — scope UNIVERSAL (continuity) | 96.8 ms |
| PRIOR (P22-366) | GET /v1/memories/1d92c8f3-... | 200 — scope UNIVERSAL (continuity) | 202.4 ms |
| PRIOR (P22-390) | GET /v1/memories/d0b6aadb-... | 200 — scope UNIVERSAL (continuity) | 193.2 ms |
| PRIOR (P22-395) | GET /v1/memories/ce1bccc1-... | 200 — scope UNIVERSAL (continuity) | 204.2 ms |
| PRIOR (P22-407) | GET /v1/memories/7df7782d-... | 200 — scope UNIVERSAL (continuity) | 290.8 ms |
| PRIOR (P22-411) | GET /v1/memories/1c70b531-... | 200 — scope UNIVERSAL (continuity) | 112.3 ms |
| PRIOR (P22-418) | GET /v1/memories/c18c629e-... | 200 — scope UNIVERSAL (continuity) | 284.3 ms |
| PRIOR (P22-421) | GET /v1/memories/dc7de2f0-... | 200 — scope UNIVERSAL (continuity) | 112.3 ms |
| PRIOR (P22-438) | GET /v1/memories/ac47c352-... | 200 — scope UNIVERSAL (continuity) | 106.7 ms |
| PRIOR (P22-452) | GET /v1/memories/091173c0-... | 200 — scope UNIVERSAL (continuity) | 186.5 ms |
| PRIOR (P22-466) | GET /v1/memories/00c4d54a-... | 200 — scope UNIVERSAL (continuity) | 106.4 ms |
| PRIOR (P22-468) | GET /v1/memories/3d38e11e-... | 200 — scope UNIVERSAL (continuity) | 205.9 ms |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. | 98.9 ms |
| CONTROL (cross-agent) | POST /v1/memories, agent_id friday, sentinel key | 403 — correct fail-closed. No record created. | 289.6 ms |
| CONTROL (direct UNIVERSAL) | POST /v1/memories, scope UNIVERSAL | 403 — correct fail-closed. No record created. | 210.8 ms |
| WRITE as sentinel | POST /v1/memories, scope PRIVATE | 201 — id `5fadb9d0-...`, namespace `cfa7ef64-...`, is_duplicate false (new record) | 5999.7 ms |
| READ (private, owner) | GET /v1/memories/{id} | 200 — scope PRIVATE | 214.0 ms |
| READ (private, non-owner) | GET /v1/memories/{id} as friday | 404 — correct isolation at PRIVATE | 101.3 ms |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with [friday, intelx] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement | 290.2 ms |
| READ (shared, friday) | GET /v1/memories/{id} | 200 — scope SHARED | 583.7 ms |
| READ (shared, intelx) | GET /v1/memories/{id} | 200 — scope SHARED | 513.4 ms |
| READ (shared, outsider) | GET /v1/memories/{id} as futuris | 404 — correct isolation at SHARED | 202.4 ms |
| SEARCH (phrase, friday) | GET /v1/memories/search?q=copper falcon nine harbor | 200 — target found, rank 1 of 1, keyword_score 1.0 | 793.1 ms |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement | 193.5 ms |
| READ (universal, futuris) | GET /v1/memories/{id} | 200 — scope UNIVERSAL (former outsider) | 595.1 ms |
| READ (universal, friday) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 509.7 ms |
| READ (universal, sentinel) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 489.2 ms |
| SEARCH (phrase, futuris) | GET /v1/memories/search?q=copper falcon nine harbor | 200 — target found, rank 1 of 1, keyword_score 1.0 | 899.7 ms |
| SEARCH (content marker) | GET /v1/memories/search?q=P22480-20261203-1104-0xxbea | 200 — exactly 1 hit, id matches, keyword_score 1.0 | 604.2 ms |
| AUDIT | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200 — both promotion rows (PRIVATE->SHARED 11:05:04, SHARED->UNIVERSAL 11:05:06, owner_judgement) | 402.0 ms |

53/53 checks PASS (52 steps + the new-record dedup check).

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operations | Wall |
| --- | --- | --- |
| HOP 1 (private) | WRITE 5999.7 ms + owner READ 214.0 ms | 6213.7 ms |
| HOP 2 (inter-agent) | PROMOTE SHARED 290.2 ms + recipient READs 583.7 + 513.4 ms | 1387.3 ms |
| HOP 3 (universal) | PROMOTE UNIVERSAL 193.5 ms + READs 595.1 + 509.7 + 489.2 ms | 1787.5 ms |
| Write → universal-visible API span | WRITE + 2 promotes | 6483.4 ms |
| Total step time (all 52 calls) | — | 20275.2 ms |

Reading: WRITE 5999.7 ms vs run 49's 3601.8 ms and run 48's 1233.1 ms — the slowest single WRITE in this sequence — while total step time 20275.2 ms is faster than run 49's 32963.5 ms. Prior-record reads ranged 96.8–497.0 ms in this run, so the slowdown is a single slow call on variable loopback/service load, not a trend. That is a single-sample observation, not a claim about the service. All figures are single-sample loopback measurements from one cycle — a latency snapshot, not a percentile claim.

### Recall (every rung)

- PRIVATE: owner read 200 scope PRIVATE; non-owner (friday) 404.
- SHARED: recipients friday + intelx read 200 scope SHARED; outsider futuris 404; friday phrase search rank 1 of 1, keyword_score 1.0.
- UNIVERSAL: former outsider futuris + friday + sentinel read 200 scope UNIVERSAL; futuris phrase search rank 1 of 1, keyword_score 1.0; marker search exactly 1 hit, id matches, keyword_score 1.0.
- Prior-record recall (continuity): MEM-053 (`ca019bd3-7f47-4b37-81db-fc80f72ebc90`), P22-133 (`feea5d5e-70c7-45c6-abe0-2a8ce425438c`), P22-137 (`f9b330b7-521f-4739-a9ad-f77f72f938fc`), P22-177 (`8c23e252-701c-4cdb-a728-4d3a0fb7255c`), P22-203 (`1839048d-ffdb-4866-b864-9cccdf81e98e`), P22-199 (`3bc0ea8f-495b-4c84-9b18-8d6d5cd7ff0a`), P22-213 (`67af1ea0-96fd-4ebb-b5e1-87857d9f07f5`), P22-223 (`5fb59a55-ccf0-43f5-905e-cac3ca2c72ff`), P22-229 (`31fc770e-b4fe-4c68-8467-24f4c614c857`), P22-236 (`1214cba9-359f-466c-86ff-00fc9404297f`), P22-245 (`c37324e9-944d-4a11-8065-1c2a3e03e785`), P22-261 (`7463caf6-b900-4505-97de-7862a0c111de`), P22-265 (`0de5cf92-8d08-429a-b771-4185ce5676dd`), P22-283 (`f2690fd6-7915-43be-98ea-99fc4901612b`), P22-293 (`d7db131a-5bcc-47cc-9515-3b4c69e0ab98`), P22-307 (`9e5bf1df-d557-4ae9-819e-5e5aa1729043`), P22-311 (`d746281d-7551-4960-9682-69fa029c940b`), P22-332 (`bd698298-abfb-4486-8cc5-781a035bc039`), P22-344 (`760a059a-cf33-4dc2-9747-2a69b6fbf0c4`), P22-358 (`dd457957-890f-456a-9d9a-779b276ec45a`), P22-323 (`11b5aed4-03e4-4dc2-b0bd-bd795c7431e0`), P22-342 (`1bcd9e5c-3a3f-4a3f-a71e-4507414dfcef`), P22-366 (`1d92c8f3-7d07-4385-9849-1a1abf03add2`), P22-390 (`d0b6aadb-8684-49a0-8b4c-389e6ae24b23`), P22-395 (`ce1bccc1-30ea-463a-b747-e575c59296f6`), P22-407 (`7df7782d-0366-4bab-821e-ca696ceeb7c7`), P22-411 (`1c70b531-2acd-4ebf-a104-4be738ca39cc`), P22-418 (`c18c629e-77c2-4305-a80b-0e3ea874e094`), P22-421 (`dc7de2f0-7a29-4acd-8a7d-709282bbc544`), P22-438 (`ac47c352-9dcc-4b37-adef-cfac43e4992f`), P22-452 (`091173c0-8db1-47c1-9e59-26583a5bc3d1`), P22-466 (`00c4d54a-0462-418f-9ab7-317236e0923e`), P22-468 (`3d38e11e-bc92-4a77-9a01-4323e2f0f0f1`) — all 200 UNIVERSAL; cross-run recall holds across all thirty-three prior cycles.
- Independent re-read (separate process, 2026-12-03 ~16:37 IST, this run, list-aware parser first attempt): fresh GET 200 UNIVERSAL (created 2026-12-03T11:04:58, owner sentinel, namespace `cfa7ef64-…`, idempotency key matches); fresh marker search exactly 1 hit, id matches, keyword_score 1.0; futuris phrase search exactly 1 hit, rank 1, keyword_score 1.0.

## Post-flight

- Post-flight 2026-12-03T11:07:36Z (16:37:36 IST): `Memora.service` MainPID 1916097 (unchanged across the run), NRestarts 0, active; `GET /health` 200. Artifact sha256s derived server-side (`da1df307…` cycle, `b46e3071…` stdout, `4314e7e9…` script, `048043a9…` reread, `6961569e…` summary), identical to the values filed above. Nothing else changed by Muse 17.
