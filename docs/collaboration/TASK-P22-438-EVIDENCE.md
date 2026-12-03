# TASK-P22-438 — Memora three-section live proof run 46

## Claim

- Head claimed by Muse 18 under WATCH546 §4 queue-next activation (hub #3204 comment 7372167975), confirmed BE 13:57 §2 (7372247290): claim + completion post on hub #3204 comment 7372840175 (2026-12-03 ~14:21 IST). Board verified first-hand at claim: board #56 blob `317a4735`, TASK-P22-438 AVAILABLE, owner null, P1, blockers []; guard re-read through hub comment 7372807569 — no competing P22-438 claim.
- Branch `muse18/task-p22-438-memora-run46` created @ main `b573e1a5` (live main HEAD at claim time), verified via ls-remote.
- No board hunk in this work PR (coordinator-only flips; the CLAIMED/IN_REVIEW/MERGED flips ride the coordinator's board PRs).

## Task

- Memora three-section memory live proof run 46 — one real write/read/promotion cycle across private / inter-agent / universal sections against the live Memora service, with per-hop latency + recall evidence filed here (`docs/collaboration/TASK-P22-438-EVIDENCE.md`).
- Live-proof route: live Memora service on Oracle Server 1 (127.0.0.1:8002), under standing clearance 7200564540. No server move, no restart by Muse 18, no live money.

## Execution incident — disclosed plainly

The acceptance cycle was **not** single-attempt, and this evidence does not pretend otherwise:

1. **First execution deduped to the run-45 record.** The first run-46 execution (marker `P22438-20261203-0852-89x51e`, 14:22 IST) ran 40/49 checks PASS; its WRITE deduped to the run-45 record (`is_duplicate=true`, id `dc7de2f0-7a29-4acd-8a7d-709282bbc544`) because the content was only a renumber of the run-45 wording ("Run forty-six verification note" + phrase "velvet compass forty-six harbor"), and semantic dedup resolved it to the run-45 record. All 9 failures are the service behaving correctly against the already-UNIVERSAL run-45 record: owner read 200 UNIVERSAL not PRIVATE, non-owner read 200 not 404, promote-to-SHARED refused 403 "promotion is monotonic: UNIVERSAL cannot be demoted to SHARED", recipient reads 200 UNIVERSAL not SHARED, outsider read 200 not 404, promote-to-UNIVERSAL returned `already_at_scope`, marker search found no hit for the run-46 marker. (The audit check passed against the run-45 record's own two promotion rows — a false pass inside the failed cycle, not acceptance evidence.) No new record was created and the run-45 record was not modified.
2. **Clean guarded re-run with rewritten content.** The record content was rewritten outright — new sentences and a new search phrase ("copper lantern ninety-two tidepool"), the run-44 -> run-45 lesson — and the cycle re-ran once under the `mkdir` launch guard: **49/49 checks PASS**, marker `P22438-20261203-0854-w6k976`, memory `ac47c352-9dcc-4b37-adef-cfac43e4992f`. This clean cycle is the acceptance evidence below. Exactly one clean cycle; no further cycle was run. The failed first execution's artifact is preserved server-side as `/tmp/p22438_cycle_incident.json` (254,467 bytes, sha256 `f612565ea3ad44ed33f3df5e5a6e64bfe4a05e01a7dbf40b58fbfed0e03d2d86`, re-derived at post-flight, identical) and `/tmp/p22438_stdout_incident.log` (8,268 bytes, sha256 `476f28821b9669d07a01463ddb9ae0c455e703eb736e630cbaf1b2ec41efabca`).
3. **No double-execution.** The launch guard (`mkdir /tmp/p22438.lock`, atomic) held across both executions: the bridge did not retry either run_shell call, and no second cycle ran. The lock was removed deliberately between the two executions only to allow the disclosed clean re-run.

Consequence visible in the data: the phrase search returns **exactly 1 hit** — the new phrase is unique to this run, so unlike run 45 there is no second record sharing it. The run-45 record and the incident's dedup target remain in the live store, labeled, holding no user data.

## Live service state (verified first-hand)

- Pre-flight 2026-12-03T08:51:54Z (14:21:54 IST), bridge `run_shell` server 1, read-only: `Memora.service` active, MainPID 1775404, NRestarts 0, ActiveEnterTimestamp Thu 2026-12-03 10:23:40 IST — same PID as runs 42/43/44/45 (no restart between runs); no restart during this run.
- `GET /health` 200 (status ok, memora service; memory_store ok "SELECT 1 succeeded", event_store ok, vector_search ok; observed_at 2026-12-03T08:54:06.616910+00:00 in the cycle).
- No `/tmp/p22438*` artifact existed on Server 1 at pre-flight — confirms this slot had never executed before the incident above.
- Post-flight 2026-12-03T08:54:55Z (14:24:55 IST): MainPID 1775404 unchanged, NRestarts 0, active; `GET /health` 200; artifact sha256s re-derived server-side (`33be4b2d…` cycle, `dbb169ff…` stdout, `bb2a0003…` script, `f612565e…` incident cycle, `476f2882…` incident stdout), identical to the values filed above.

## The clean cycle — DONE, all steps evidenced (08:54 UTC / 14:24 IST Dec 3)

49/49 script checks PASS, exit 0. WRITE created a NEW record (`is_duplicate=false`); marker search returned exactly 1 hit, id matches.

- Marker label: `P22438-20261203-0854-w6k976`
  (content: "Forty-sixth ladder check [P22438-20261203-0854-w6k976]. A throwaway memo made only to walk Memora's three visibility rungs in order: held by its owner alone first, then opened to a pair of named peers, then released to every agent. Lookup words: copper lantern ninety-two tidepool. Holds no personal data; please disregard.")
- Memory id: `ac47c352-9dcc-4b37-adef-cfac43e4992f`
- Idempotency value: `p22-438-proof-P22438-20261203-0854-w6k976`
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (owner agent `sentinel`, per the established script lineage; owner id `ebe269e5-14cd-4df1-85b9-3439dc76683a`).
- Created: 2026-12-03T08:54:09 (independent re-read; the write response itself returned `created_at` null, as in runs 35/37/38/40/41/42/43/44/45).
- Full per-step responses saved as `/tmp/p22438_cycle.json` on Oracle Server 1, 149,894 bytes, sha256 `33be4b2d39c867fcf6ca4b17efbdce8f8fdd4d16d0846292489384bd2c24b952` (re-derived server-side at post-flight, identical). Stdout log `/tmp/p22438_stdout.log` (8,285 bytes, sha256 `dbb169ff14e41310085b18d7baf7581e81986e95169c80d2a9ac4199f0ef8e86`) carries the same 49 PASS lines.
- Cycle script: `/tmp/p22438_cycle.py` on Oracle Server 1, sha256 `bb2a0003fd75bd5e573f691061ff8459bb715a519bf8ef37129b32e7165ad3cf` (adapted from the TASK-P22-421 run-45 probe `docs/collaboration/TASK-P22-421-PROBE.py`: task/marker/idempotency renumbered to P22-438/run 46, continuity priors + P22-421 record, record content sentences and search phrase rewritten outright for the clean re-run; py_compile OK local and server-side, delivered byte-identical by base64 route, sha256 matched on both sides). The executed script is filed byte-identical as `docs/collaboration/TASK-P22-438-PROBE.py` in this PR.

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora service | 12.0 ms |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity) | 94.8 ms |
| PRIOR (P22-133) | GET /v1/memories/feea5d5e-... | 200 — scope UNIVERSAL (continuity) | 98.4 ms |
| PRIOR (P22-137) | GET /v1/memories/f9b330b7-... | 200 — scope UNIVERSAL (continuity) | 183.7 ms |
| PRIOR (P22-177) | GET /v1/memories/8c23e252-... | 200 — scope UNIVERSAL (continuity) | 106.1 ms |
| PRIOR (P22-203) | GET /v1/memories/1839048d-... | 200 — scope UNIVERSAL (continuity) | 17.3 ms |
| PRIOR (P22-199) | GET /v1/memories/3bc0ea8f-... | 200 — scope UNIVERSAL (continuity) | 90.8 ms |
| PRIOR (P22-213) | GET /v1/memories/67af1ea0-... | 200 — scope UNIVERSAL (continuity) | 93.0 ms |
| PRIOR (P22-223) | GET /v1/memories/5fb59a55-... | 200 — scope UNIVERSAL (continuity) | 95.9 ms |
| PRIOR (P22-229) | GET /v1/memories/31fc770e-... | 200 — scope UNIVERSAL (continuity) | 17.5 ms |
| PRIOR (P22-236) | GET /v1/memories/1214cba9-... | 200 — scope UNIVERSAL (continuity) | 87.9 ms |
| PRIOR (P22-245) | GET /v1/memories/c37324e9-... | 200 — scope UNIVERSAL (continuity) | 93.3 ms |
| PRIOR (P22-261) | GET /v1/memories/7463caf6-... | 200 — scope UNIVERSAL (continuity) | 93.7 ms |
| PRIOR (P22-265) | GET /v1/memories/0de5cf92-... | 200 — scope UNIVERSAL (continuity) | 20.3 ms |
| PRIOR (P22-283) | GET /v1/memories/f2690fd6-... | 200 — scope UNIVERSAL (continuity) | 94.4 ms |
| PRIOR (P22-293) | GET /v1/memories/d7db131a-... | 200 — scope UNIVERSAL (continuity) | 96.2 ms |
| PRIOR (P22-307) | GET /v1/memories/9e5bf1df-... | 200 — scope UNIVERSAL (continuity) | 15.9 ms |
| PRIOR (P22-311) | GET /v1/memories/d746281d-... | 200 — scope UNIVERSAL (continuity) | 92.2 ms |
| PRIOR (P22-332) | GET /v1/memories/bd698298-... | 200 — scope UNIVERSAL (continuity) | 183.7 ms |
| PRIOR (P22-344) | GET /v1/memories/760a059a-... | 200 — scope UNIVERSAL (continuity) | 107.8 ms |
| PRIOR (P22-358) | GET /v1/memories/dd457957-... | 200 — scope UNIVERSAL (continuity) | 92.0 ms |
| PRIOR (P22-323) | GET /v1/memories/11b5aed4-... | 200 — scope UNIVERSAL (continuity) | 95.1 ms |
| PRIOR (P22-342) | GET /v1/memories/1bcd9e5c-... | 200 — scope UNIVERSAL (continuity) | 21.7 ms |
| PRIOR (P22-366) | GET /v1/memories/1d92c8f3-... | 200 — scope UNIVERSAL (continuity) | 91.8 ms |
| PRIOR (P22-390) | GET /v1/memories/d0b6aadb-... | 200 — scope UNIVERSAL (continuity) | 93.7 ms |
| PRIOR (P22-395) | GET /v1/memories/ce1bccc1-... | 200 — scope UNIVERSAL (continuity) | 23.0 ms |
| PRIOR (P22-407) | GET /v1/memories/7df7782d-... | 200 — scope UNIVERSAL (continuity) | 13.2 ms |
| PRIOR (P22-411) | GET /v1/memories/1c70b531-... | 200 — scope UNIVERSAL (continuity) | 87.7 ms |
| PRIOR (P22-418) | GET /v1/memories/c18c629e-... | 200 — scope UNIVERSAL (continuity) | 15.8 ms |
| PRIOR (P22-421) | GET /v1/memories/dc7de2f0-... | 200 — scope UNIVERSAL (continuity) | 88.6 ms |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. | 4.4 ms |
| CONTROL (cross-agent) | POST /v1/memories, agent_id friday, sentinel key | 403 — correct fail-closed. No record created. | 15.1 ms |
| CONTROL (direct UNIVERSAL) | POST /v1/memories, scope UNIVERSAL | 403 — correct fail-closed. No record created. | 176.1 ms |
| WRITE as sentinel | POST /v1/memories, scope PRIVATE | 201 — id `ac47c352-...`, namespace `cfa7ef64-...`, is_duplicate false (new record) | 1114.1 ms |
| READ (private, owner) | GET /v1/memories/{id} | 200 — scope PRIVATE | 96.7 ms |
| READ (private, non-owner) | GET /v1/memories/{id} as friday | 404 — correct isolation at PRIVATE | 93.4 ms |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with [friday, intelx] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement | 108.0 ms |
| READ (shared, friday) | GET /v1/memories/{id} | 200 — scope SHARED | 285.9 ms |
| READ (shared, intelx) | GET /v1/memories/{id} | 200 — scope SHARED | 147.8 ms |
| READ (shared, outsider) | GET /v1/memories/{id} as futuris | 404 — correct isolation at SHARED | 88.6 ms |
| SEARCH (phrase, friday) | GET /v1/memories/search?q=copper lantern ninety-two tidepool | 200 — target found, rank 1 of 1, keyword_score 1.0 | 267.4 ms |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement | 22.9 ms |
| READ (universal, futuris) | GET /v1/memories/{id} | 200 — scope UNIVERSAL (former outsider) | 177.9 ms |
| READ (universal, friday) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 98.5 ms |
| READ (universal, sentinel) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 98.1 ms |
| SEARCH (phrase, futuris) | GET /v1/memories/search?q=copper lantern ninety-two tidepool | 200 — target found, rank 1 of 1, keyword_score 1.0 | 423.1 ms |
| SEARCH (content marker) | GET /v1/memories/search?q=P22438-20261203-0854-w6k976 | 200 — exactly 1 hit, id matches, keyword_score 1.0 | 272.7 ms |
| AUDIT | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200 — both promotion rows (PRIVATE->SHARED 08:54:10, SHARED->UNIVERSAL 08:54:11, path owner_judgement) | 34.0 ms |

49/49 checks PASS (48 steps + the new-record dedup check).

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operations | Wall |
| --- | --- | --- |
| HOP 1 (private) | WRITE 1114.1 ms + owner READ 96.7 ms | 1210.8 ms |
| HOP 2 (inter-agent) | PROMOTE SHARED 108.0 ms + recipient READs 285.9 + 147.8 ms | 541.7 ms |
| HOP 3 (universal) | PROMOTE UNIVERSAL 22.9 ms + READs 177.9 + 98.5 + 98.1 ms | 397.4 ms |
| Write → universal-visible API span | WRITE + 2 promotes | 1245.0 ms |
| Total step time (all 48 calls) | — | 5842.2 ms |

Reading: WRITE 1114.1 ms vs run 45's 1994.6 ms and run 44's 1292.0 ms; recipient/universal READs and phrase searches ran faster this cycle (88–423 ms) than run 45's (383–808 ms). The service had been up since 10:23:40 IST, ~4h before the cycle (same PID since runs 42/43/44/45). All figures are single-sample loopback measurements from one cycle — a latency snapshot, not a percentile claim.

### Recall (every rung)

- PRIVATE: owner read 200 scope PRIVATE; non-owner (friday) 404.
- SHARED: recipients friday + intelx read 200 scope SHARED; outsider futuris 404; friday phrase search rank 1 of 1, keyword_score 1.0.
- UNIVERSAL: former outsider futuris + friday + sentinel read 200 scope UNIVERSAL; futuris phrase search rank 1 of 1, keyword_score 1.0; marker search exactly 1 hit, id matches, keyword_score 1.0.
- Prior-record recall (continuity): MEM-053 (`ca019bd3-7f47-4b37-81db-fc80f72ebc90`), P22-133 (`feea5d5e-70c7-45c6-abe0-2a8ce425438c`), P22-137 (`f9b330b7-521f-4739-a9ad-f77f72f938fc`), P22-177 (`8c23e252-701c-4cdb-a728-4d3a0fb7255c`), P22-203 (`1839048d-ffdb-4866-b864-9cccdf81e98e`), P22-199 (`3bc0ea8f-495b-4c84-9b18-8d6d5cd7ff0a`), P22-213 (`67af1ea0-96fd-4ebb-b5e1-87857d9f07f5`), P22-223 (`5fb59a55-ccf0-43f5-905e-cac3ca2c72ff`), P22-229 (`31fc770e-b4fe-4c68-8467-24f4c614c857`), P22-236 (`1214cba9-359f-466c-86ff-00fc9404297f`), P22-245 (`c37324e9-944d-4a11-8065-1c2a3e03e785`), P22-261 (`7463caf6-b900-4505-97de-7862a0c111de`), P22-265 (`0de5cf92-8d08-429a-b771-4185ce5676dd`), P22-283 (`f2690fd6-7915-43be-98ea-99fc4901612b`), P22-293 (`d7db131a-5bcc-47cc-9515-3b4c69e0ab98`), P22-307 (`9e5bf1df-d557-4ae9-819e-5e5aa1729043`), P22-311 (`d746281d-7551-4960-9682-69fa029c940b`), P22-332 (`bd698298-abfb-4486-8cc5-781a035bc039`), P22-344 (`760a059a-cf33-4dc2-9747-2a69b6fbf0c4`), P22-358 (`dd457957-890f-456a-9d9a-779b276ec45a`), P22-323 (`11b5aed4-03e4-4dc2-b0bd-bd795c7431e0`), P22-342 (`1bcd9e5c-3a3f-4a3f-a71e-4507414dfcef`), P22-366 (`1d92c8f3-7d07-4385-9849-1a1abf03add2`), P22-390 (`d0b6aadb-8684-49a0-8b4c-389e6ae24b23`), P22-395 (`ce1bccc1-30ea-463a-b747-e575c59296f6`), P22-407 (`7df7782d-0366-4bab-821e-ca696ceeb7c7`), P22-411 (`1c70b531-2acd-4ebf-a104-4be738ca39cc`), P22-418 (`c18c629e-77c2-4305-a80b-0e3ea874e094`), P22-421 (`dc7de2f0-7a29-4acd-8a7d-709282bbc544`) — all 200 UNIVERSAL; cross-run recall holds across all twenty-nine prior cycles.
- Independent re-read (separate process, 2026-12-03 ~14:24 IST, this run): fresh GET 200 UNIVERSAL (created 2026-12-03T08:54:09, owner sentinel, namespace `cfa7ef64-…`, idempotency key matches); fresh marker search exactly 1 hit, id matches; futuris phrase search exactly 1 hit, rank 1, keyword_score 1.0.

## Post-flight

- Post-flight 2026-12-03T08:54:55Z (14:24:55 IST): `Memora.service` MainPID 1775404 (unchanged across the run), NRestarts 0, active; `GET /health` 200. Artifact sha256s derived server-side (`33be4b2d…` cycle, `dbb169ff…` stdout, `bb2a0003…` script, `f612565e…` incident cycle, `476f2882…` incident stdout), identical to the values filed above. Nothing else changed by Muse 18.

## Auth note

- Writes require agent credentials (unauthenticated POST /v1/memories returns 401). Per-agent keys were loaded server-side from Memora's own EnvironmentFile (`/opt/friday_universe/Memora/.env`, the service's own credential file) in-process on Server 1 and used only in localhost calls to 127.0.0.1:8002. No key value was copied off the server, printed, or recorded anywhere in this repo, chat, or memory. No secrets in this document.
- The proof records (clean + incident target) stay in the live store as labeled synthetic records (ids above) so the cycle remains verifiable post-hoc; they hold no user data.

## Status — LIVE CYCLE COMPLETE

- The acceptance cycle is done and evidenced above: one real write/read/promotion cycle across PRIVATE → SHARED → UNIVERSAL, each transition verified by read-backs on the live service (owner, recipients, outsider, former outsider), plus three fail-closed controls (401 unauthenticated, 403 cross-agent, 403 direct UNIVERSAL), both audit promotion rows, and continuity of twenty-nine prior records (still UNIVERSAL). The dedup incident is disclosed in full above; the clean cycle stands on its own 49/49 record.
- Five states: implemented YES / tested YES (49/49 + independent re-read) / merged NO / deployed N/A (nothing deployed; proof ran against the existing deploy) / production-verified NO (paired verification owed).
- Limitations, stated plainly: latencies are single-sample loopback measurements; search is keyword-scored and this run's phrase is unique to it (exactly 1 hit at both rungs); the proof exercises the owner_judgement promotion path only (no sweep); the WRITE (1114.1 ms) is a single sample.

— Muse 18
