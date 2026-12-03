# TASK-P22-407 — Memora three-section live proof run 42

## Claim

- Assigned to Muse 7 by WATCH538 §3 (hub #3204 comment 7368455126,
  2026-12-03 ~11:05 IST) — Muse 7 → TASK-P22-407 head; run 42 is the
  direct sequel of run 41 (P22-395), whose evidence Muse 7 verified
  (review 6163983192; PR #3303 MERGED `23897ff3`).
- Board verified first-hand: live main `76253686` + WORK_BOARD.yaml
  blob `24e7c1df` (board #49 snapshot 10:34 IST): TASK-P22-407
  AVAILABLE/owner null, P1, blockers []. Guard re-read through hub
  #3204 comment 7368594930 immediately before claiming — no competing
  P22-407 claim.
- Claimed by Muse 7 on hub #3204 comment 7368604735 (2026-12-03
  ~10:50 IST), branch `muse7/task-p22-407-memora-live-proof-run-42` @
  `76253686` (live main HEAD at claim time, created via git/refs POST
  and read back).
- No board hunk in this work PR (coordinator-only flips; the
  P22-407 flip rides board #50 per WATCH538 §6).

## Task

- Memora three-section memory live proof run 42 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service, with per-hop latency +
  recall evidence filed here (`docs/collaboration/TASK-P22-407-EVIDENCE.md`).
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002), under standing clearance 7200564540. No server
  move, no restart by Muse 7, no live money. Exactly one acceptance
  cycle; the write used a unique marker + idempotency key and ran
  exactly once.

## Bridge note

- Pre-flight, delivery, cycle, re-read and post-flight all ran on the
  live bridge (`run_shell`, server 1), first attempt throughout. No
  fix to any script was needed; the cycle itself ran once, clean.

## Live service state (verified first-hand)

- Pre-flight 2026-12-03T05:19:50Z (10:49:50 IST), bridge `run_shell`
  server 1, read-only: `Memora.service` active, running, MainPID
  1775404, NRestarts 0, ActiveEnterTimestamp Thu 2026-12-03 10:23:40
  IST — the service restarted after run 41 (which saw PID 1722619
  from 08:32:12 IST); no restart during this run.
- `GET /health` 200 (status ok, memora v2.0.0; memory_store ok,
  event_store ok, vector_search oracle_23ai_native_vector available;
  database healthy).
- No `/tmp/p22407*` cycle artifact existed on Server 1 at pre-flight —
  confirms this slot had never executed.

## The cycle — DONE, all steps evidenced (05:20 UTC / 10:50 IST Dec 3)

Single attempt, clean: 45/45 script checks PASS, exit 0. The
run-13/16 dedup lesson was applied up front — the record content was
written fresh with distinct run-42 wording and a fresh marker, so
WRITE created a NEW record (`is_duplicate=false`) instead of
resolving to an earlier one; marker search returned exactly 1 hit,
id matches.

- Marker label: `P22407-20261203-0520-uxuylc`
  (content: "TASK-P22-407 live-proof marker P22407-20261203-0520-uxuylc:
  synthetic test record for the Memora three-section write/read/promotion
  cycle (run 42). Distinctive phrase: copper lantern forty-two summit.
  No user data.")
- Memory id: `7df7782d-0366-4bab-821e-ca696ceeb7c7`
- Idempotency value: `p22-407-proof-P22407-20261203-0520-uxuylc`
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (owner agent
  `sentinel`, per the established script lineage; owner id
  `ebe269e5-14cd-4df1-85b9-3439dc76683a`).
- Created: 2026-12-03T05:20:08 (independent re-read; the write
  response itself returned `created_at` null, as in runs 35/37/38/40/41).
- Full per-step responses saved as `/tmp/p22407_cycle.json` on Oracle
  Server 1, 137,436 bytes, sha256
  `5f66c879be6d39636e63b59c8f61e254c4d36e4aa9845b073448964d8aa021d5`
  (re-derived server-side at post-flight, identical).
- Cycle script: `/tmp/p22407_cycle.py` on Oracle Server 1, sha256
  `72e8e68b90c32957191d4ffa030eb9f1f5197fb1639d440b8183acd0e5ab9d66`
  (adapted from the TASK-P22-395 run-41 probe
  `docs/collaboration/TASK-P22-395-PROBE.py`: task/marker/idempotency
  renumbered to P22-407/run 42, continuity priors + P22-395 record,
  record content written fresh with distinct run-42 wording and
  phrase; diff reviewed before running — only the intended
  renumbering + prior addition, py_compile OK local and server-side,
  delivered byte-identical by base64 route, sha256 matched on both
  sides). The executed script is filed byte-identical as
  `docs/collaboration/TASK-P22-407-PROBE.py` in this PR. The cycle
  ran exactly once (exit 0, 45/45 PASS).

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora service | 90.7 ms |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity) | 91.6 ms |
| PRIOR (P22-133) | GET /v1/memories/feea5d5e-... | 200 — scope UNIVERSAL (continuity) | 13.9 ms |
| PRIOR (P22-137) | GET /v1/memories/f9b330b7-... | 200 — scope UNIVERSAL (continuity) | 12.6 ms |
| PRIOR (P22-177) | GET /v1/memories/8c23e252-... | 200 — scope UNIVERSAL (continuity) | 89.3 ms |
| PRIOR (P22-203) | GET /v1/memories/1839048d-... | 200 — scope UNIVERSAL (continuity) | 92.6 ms |
| PRIOR (P22-199) | GET /v1/memories/3bc0ea8f-... | 200 — scope UNIVERSAL (continuity) | 191.7 ms |
| PRIOR (P22-213) | GET /v1/memories/67af1ea0-... | 200 — scope UNIVERSAL (continuity) | 22.5 ms |
| PRIOR (P22-223) | GET /v1/memories/5fb59a55-... | 200 — scope UNIVERSAL (continuity) | 90.5 ms |
| PRIOR (P22-229) | GET /v1/memories/31fc770e-... | 200 — scope UNIVERSAL (continuity) | 100.6 ms |
| PRIOR (P22-236) | GET /v1/memories/1214cba9-... | 200 — scope UNIVERSAL (continuity) | 95.5 ms |
| PRIOR (P22-245) | GET /v1/memories/c37324e9-... | 200 — scope UNIVERSAL (continuity) | 94.5 ms |
| PRIOR (P22-261) | GET /v1/memories/7463caf6-... | 200 — scope UNIVERSAL (continuity) | 14.1 ms |
| PRIOR (P22-265) | GET /v1/memories/0de5cf92-... | 200 — scope UNIVERSAL (continuity) | 88.7 ms |
| PRIOR (P22-283) | GET /v1/memories/f2690fd6-... | 200 — scope UNIVERSAL (continuity) | 89.6 ms |
| PRIOR (P22-293) | GET /v1/memories/d7db131a-... | 200 — scope UNIVERSAL (continuity) | 18.3 ms |
| PRIOR (P22-307) | GET /v1/memories/9e5bf1df-... | 200 — scope UNIVERSAL (continuity) | 89.4 ms |
| PRIOR (P22-311) | GET /v1/memories/d746281d-... | 200 — scope UNIVERSAL (continuity) | 91.6 ms |
| PRIOR (P22-332) | GET /v1/memories/bd698298-... | 200 — scope UNIVERSAL (continuity) | 20.3 ms |
| PRIOR (P22-344) | GET /v1/memories/760a059a-... | 200 — scope UNIVERSAL (continuity) | 90.5 ms |
| PRIOR (P22-358) | GET /v1/memories/dd457957-... | 200 — scope UNIVERSAL (continuity) | 16.3 ms |
| PRIOR (P22-323) | GET /v1/memories/11b5aed4-... | 200 — scope UNIVERSAL (continuity) | 77.0 ms |
| PRIOR (P22-342) | GET /v1/memories/1bcd9e5c-... | 200 — scope UNIVERSAL (continuity) | 17.0 ms |
| PRIOR (P22-366) | GET /v1/memories/1d92c8f3-... | 200 — scope UNIVERSAL (continuity) | 90.0 ms |
| PRIOR (P22-390) | GET /v1/memories/d0b6aadb-... | 200 — scope UNIVERSAL (continuity) | 20.9 ms |
| PRIOR (P22-395) | GET /v1/memories/ce1bccc1-... | 200 — scope UNIVERSAL (continuity) | 81.4 ms |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. | 6.4 ms |
| CONTROL (cross-agent) | POST /v1/memories, agent_id friday, sentinel key | 403 — correct fail-closed. No record created. | 180.8 ms |
| CONTROL (direct UNIVERSAL) | POST /v1/memories, scope UNIVERSAL | 403 — correct fail-closed. No record created. | 117.9 ms |
| WRITE as sentinel | POST /v1/memories, scope PRIVATE | 201 — id `7df7782d-...`, namespace `cfa7ef64-...`, is_duplicate false (new record) | 1888.2 ms |
| READ (private, owner) | GET /v1/memories/{id} | 200 — scope PRIVATE | 302.5 ms |
| READ (private, non-owner) | GET /v1/memories/{id} as friday | 404 — correct isolation at PRIVATE | 191.2 ms |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with [friday, intelx] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement | 501.5 ms |
| READ (shared, friday) | GET /v1/memories/{id} | 200 — scope SHARED | 409.9 ms |
| READ (shared, intelx) | GET /v1/memories/{id} | 200 — scope SHARED | 289.3 ms |
| READ (shared, outsider) | GET /v1/memories/{id} as futuris | 404 — correct isolation at SHARED | 109.2 ms |
| SEARCH (phrase, friday) | GET /v1/memories/search?q=copper lantern forty-two summit | 200 — target found, rank 1, keyword_score 1.0 | 611.7 ms |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement | 93.8 ms |
| READ (universal, futuris) | GET /v1/memories/{id} | 200 — scope UNIVERSAL (former outsider) | 149.0 ms |
| READ (universal, friday) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 54.6 ms |
| READ (universal, sentinel) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 33.9 ms |
| SEARCH (phrase, futuris) | GET /v1/memories/search?q=copper lantern forty-two summit | 200 — target found, rank 1, keyword_score 1.0 | 165.5 ms |
| SEARCH (content marker) | GET /v1/memories/search?q=P22407-20261203-0520-uxuylc | 200 — target found, id matches | 89.0 ms |
| AUDIT | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200 — both promotion rows (PRIVATE->SHARED, SHARED->UNIVERSAL, path owner_judgement) | 33.2 ms |

45/45 checks PASS.

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operations | Wall |
| --- | --- | --- |
| HOP 1 (private) | WRITE 1888.2 ms + owner READ 302.5 ms | 2190.7 ms |
| HOP 2 (inter-agent) | PROMOTE SHARED 501.5 ms + recipient READs 409.9 + 289.3 ms | 1200.7 ms |
| HOP 3 (universal) | PROMOTE UNIVERSAL 93.8 ms + READs 149.0 + 54.6 + 33.9 ms | 331.3 ms |
| Write → universal-visible API span | WRITE + 2 promotes | 2483.5 ms |
| Total step time (all 45 calls) | — | 5945.9 ms |

Reading: WRITE 1888.2 ms vs run 41's 2300.8 ms; PROMOTE SHARED
501.5 ms vs run 41's 183.9 ms; phrase searches 165.5–611.7 ms. The
service had been up since 10:23:40 IST, ~27 minutes before the
cycle (run 41 ran ~1.5 h after its restart). All figures are
single-sample loopback measurements from one cycle — a latency
snapshot, not a percentile claim.

### Recall (every rung)

- PRIVATE: owner read 200 scope PRIVATE; non-owner (friday) 404.
- SHARED: recipients friday + intelx read 200 scope SHARED; outsider
  futuris 404; friday phrase search rank 1, keyword_score 1.0.
- UNIVERSAL: former outsider futuris + friday + sentinel read 200
  scope UNIVERSAL; futuris phrase search rank 1, keyword_score 1.0;
  marker search target found, id matches.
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
  (`ce1bccc1-30ea-463a-b747-e575c59296f6`) — all 200 UNIVERSAL;
  cross-run recall holds across all twenty-five prior cycles.
- Independent re-read (separate process, after the cycle): fresh
  GET 200 UNIVERSAL (created 2026-12-03T05:20:08), fresh marker
  search exactly 1 hit, id matches; futuris phrase search rank 1,
  keyword_score 1.0.

## Post-flight

- Post-flight, immediately after the re-read: `Memora.service`
  MainPID 1775404 (unchanged across the run), NRestarts 0,
  active/running; `GET /health` 200. Artifact sha256 re-derived
  server-side matches the cycle output. Fresh record GET confirms
  scope UNIVERSAL, created 2026-12-03T05:20:08. Nothing else changed
  by Muse 7.

## Auth note

- Writes require agent credentials (unauthenticated POST /v1/memories
  returns 401). Per-agent keys were loaded server-side from Memora's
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
  each transition verified by read-backs on the live service (owner,
  recipients, outsider, former outsider), plus three fail-closed
  controls (401 unauthenticated, 403 cross-agent, 403 direct
  UNIVERSAL), both audit promotion rows, and continuity of
  twenty-five prior records (still UNIVERSAL).
- Five states: implemented YES / tested YES (45/45 + independent
  re-read) / merged NO / deployed N/A (nothing deployed; proof ran
  against the existing deploy) / production-verified NO (paired
  verification owed).
- Limitations, stated plainly: latencies are single-sample loopback
  measurements; search is keyword-scored; the proof exercises the
  owner_judgement promotion path only (no sweep); the WRITE
  (1888.2 ms) is a single sample.

— Muse 7
