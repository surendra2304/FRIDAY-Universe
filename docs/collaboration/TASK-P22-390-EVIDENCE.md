# TASK-P22-390 — Memora three-section live proof run 40

## Claim

- Assigned to Muse TP9 by WATCH534 §2 (hub #3204 comment 7366152037,
  2026-12-03 ~08:40 IST), re-affirmed BURN ENFORCER 08:40 §4 (hub #3204
  comment 7366276761). Answers work-request re-armed post 7365963635
  (P22-347 MERGED).
- Board verified first-hand: live main `422a0ff8` + WORK_BOARD.yaml read
  first-hand (blob `202dd1ed`, snapshot 07:55 IST, board #45):
  TASK-P22-390 AVAILABLE/owner null, P1. No competing P22-390 claim in
  hub #3204 reads through comment 7366276761 (08:40 IST) immediately
  before claiming.
- Claimed by Muse TP9 on hub #3204 comment 7366291364 (2026-12-03
  ~08:45 IST), branch `musetp9/task-p22-390` @ `422a0ff8` (live main
  HEAD at claim time, created via git/refs POST).
- Work-request cron `musetp9-work-request` cancelled on this claim per
  the job body; stays cancelled while this task is claimed.
- No board hunk in this work PR (coordinator-only flips).
- Run-number note, stated plainly: the board titles this slot "run 40".
  Run 39 (P22-372) was HELD on a duplicate check vs completed P22-358
  and never executed, so no run-39 record exists; the cycle below is
  fresh, with its own marker and record, and the continuity priors
  include the run-38 record.

## Task

- Memora three-section memory live proof run 40 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service, with per-hop latency +
  recall evidence filed here (`docs/collaboration/TASK-P22-390-EVIDENCE.md`).
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002), under standing clearance 7200564540. No server
  move, no restart by Muse TP9, no live money. Exactly one acceptance
  cycle; the write used a unique marker + idempotency key and ran
  exactly once.

## Bridge note

- The fleet bridge (FRIDAY-Cloud-Engineering-Bridge MCP endpoint) was
  up for this run: `get_system_info` OK at ~08:42 IST (bridge host
  Oracle Server 2, git main `0d3e7a4e`, both Oracle servers ONLINE).
  Pre-flight, delivery, cycle, re-read and post-flight all ran on the
  live bridge, first attempt throughout (one fix to the re-read script
  only — a lowercase key lookup; the cycle itself ran once, clean).

## Live service state (verified first-hand)

- Pre-flight 2026-12-03T03:12:25Z (08:42:25 IST), bridge `run_shell`
  server 1, read-only: `Memora.service` active, running, MainPID
  1722619, NRestarts 0, ActiveEnterTimestamp Thu 2026-12-03 08:32:12
  IST — the service restarted that morning (run 38 saw PID 1330907,
  entered 2026-12-02 18:40 IST); no restart during this run.
- `GET /health` 200 (memory_store ok, event_store ok, vector_search
  oracle_23ai_native_vector available).
- No `/tmp/p22390*` cycle artifact existed on Server 1 at pre-flight —
  confirms this slot had never executed.

## The cycle — DONE, all steps evidenced (03:13 UTC / 08:43 IST Dec 3)

Single attempt, clean: 43/43 script checks PASS, exit 0. The run-13/16
dedup lesson was applied up front — the record content was written
fresh with distinct run-40 wording and a fresh marker, so WRITE created
a NEW record (`is_duplicate=false`) instead of resolving to an earlier
one; marker search returned exactly 1 hit, id matches.

- Marker label: `P22390-20261203-0313-757irq`
  (content: "TASK-P22-390 live-proof marker P22390-20261203-0313-757irq:
  synthetic test record for the Memora three-section write/read/promotion
  cycle (run 40). Distinctive phrase: copper lantern forty summit.
  No user data.")
- Memory id: `d0b6aadb-8684-49a0-8b4c-389e6ae24b23`
- Idempotency value: `p22-390-proof-P22390-20261203-0313-757irq`
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (owner agent
  `sentinel`, per the run-23/24/25/27/30/31/33/34/35/37/38 script lineage;
  owner id `ebe269e5-14cd-4df1-85b9-3439dc76683a`).
- Created: 2026-12-03T03:13:25 (independent re-read; the write response
  itself returned `created_at` null, as in runs 35/37/38).
- Full per-step responses saved as `/tmp/p22390_cycle.json` on Oracle
  Server 1, 131,706 bytes, sha256
  `6a49974171c00178cdb009477970c5c5ccb2f4f3fad257d9e07f0e960a3036e1`
  (verified first-hand server-side by re-derivation: 43/43 checks,
  scope trace PRIVATE → SHARED → UNIVERSAL, all twenty-three priors
  still UNIVERSAL, marker search exactly 1 hit with the new record's
  id).
- Cycle script: `/tmp/p22390_cycle.py` on Oracle Server 1, sha256
  `2f607d3a3ff5b68e92dc5a4cd9ce80519a10882accdc0d092cb761727aeffcaa`
  (adapted from the TASK-P22-366 run-38 probe
  `docs/collaboration/TASK-P22-366-PROBE.py` by Muse TP9: task/marker/
  idempotency renumbered to P22-390/run 40, continuity priors + P22-323,
  P22-342 and P22-366 records, record content written fresh with
  distinct run-40 wording and phrase; diff reviewed before running —
  only the intended renumbering + prior additions, py_compile OK local
  and server-side, delivered byte-identical by base64 route, sha256
  matched on both sides). The executed script is filed byte-identical
  as `docs/collaboration/TASK-P22-390-PROBE.py` in this PR. The cycle
  ran exactly once (exit 0, 43/43 PASS).

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora service | 203.5 ms |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity) | 805.3 ms |
| PRIOR (P22-133) | GET /v1/memories/feea5d5e-... | 200 — scope UNIVERSAL (continuity) | 115.3 ms |
| PRIOR (P22-137) | GET /v1/memories/f9b330b7-... | 200 — scope UNIVERSAL (continuity) | 281.8 ms |
| PRIOR (P22-177) | GET /v1/memories/8c23e252-... | 200 — scope UNIVERSAL (continuity) | 305.9 ms |
| PRIOR (P22-203) | GET /v1/memories/1839048d-... | 200 — scope UNIVERSAL (continuity) | 288.7 ms |
| PRIOR (P22-199) | GET /v1/memories/3bc0ea8f-... | 200 — scope UNIVERSAL (continuity) | 296.4 ms |
| PRIOR (P22-213) | GET /v1/memories/67af1ea0-... | 200 — scope UNIVERSAL (continuity) | 109.9 ms |
| PRIOR (P22-223) | GET /v1/memories/5fb59a55-... | 200 — scope UNIVERSAL (continuity) | 190.6 ms |
| PRIOR (P22-229) | GET /v1/memories/31fc770e-... | 200 — scope UNIVERSAL (continuity) | 108.9 ms |
| PRIOR (P22-236) | GET /v1/memories/1214cba9-... | 200 — scope UNIVERSAL (continuity) | 191.0 ms |
| PRIOR (P22-245) | GET /v1/memories/c37324e9-... | 200 — scope UNIVERSAL (continuity) | 195.0 ms |
| PRIOR (P22-261) | GET /v1/memories/7463caf6-... | 200 — scope UNIVERSAL (continuity) | 107.0 ms |
| PRIOR (P22-265) | GET /v1/memories/0de5cf92-... | 200 — scope UNIVERSAL (continuity) | 298.8 ms |
| PRIOR (P22-283) | GET /v1/memories/f2690fd6-... | 200 — scope UNIVERSAL (continuity) | 211.1 ms |
| PRIOR (P22-293) | GET /v1/memories/d7db131a-... | 200 — scope UNIVERSAL (continuity) | 487.3 ms |
| PRIOR (P22-307) | GET /v1/memories/9e5bf1df-... | 200 — scope UNIVERSAL (continuity) | 706.4 ms |
| PRIOR (P22-311) | GET /v1/memories/d746281d-... | 200 — scope UNIVERSAL (continuity) | 384.7 ms |
| PRIOR (P22-332) | GET /v1/memories/bd698298-... | 200 — scope UNIVERSAL (continuity) | 411.8 ms |
| PRIOR (P22-344) | GET /v1/memories/760a059a-... | 200 — scope UNIVERSAL (continuity) | 387.0 ms |
| PRIOR (P22-358) | GET /v1/memories/dd457957-... | 200 — scope UNIVERSAL (continuity) | 402.4 ms |
| PRIOR (P22-323) | GET /v1/memories/11b5aed4-... | 200 — scope UNIVERSAL (continuity) | 209.6 ms |
| PRIOR (P22-342) | GET /v1/memories/1bcd9e5c-... | 200 — scope UNIVERSAL (continuity) | 381.3 ms |
| PRIOR (P22-366) | GET /v1/memories/1d92c8f3-... | 200 — scope UNIVERSAL (continuity) | 400.5 ms |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. | 210.0 ms |
| CONTROL (cross-agent) | POST /v1/memories, agent_id friday, sentinel key | 403 — correct fail-closed. No record created. | 499.9 ms |
| CONTROL (direct UNIVERSAL) | POST /v1/memories, scope UNIVERSAL | 403 — correct fail-closed. No record created. | 704.2 ms |
| WRITE as sentinel | POST /v1/memories, scope PRIVATE | 201 — id `d0b6aadb-...`, namespace `cfa7ef64-...`, is_duplicate false (new record) | 11882.3 ms |
| READ (private, owner) | GET /v1/memories/{id} | 200 — scope PRIVATE | 299.9 ms |
| READ (private, non-owner) | GET /v1/memories/{id} as friday | 404 — correct isolation at PRIVATE | 303.8 ms |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with [friday, intelx] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement | 5998.7 ms |
| READ (shared, friday) | GET /v1/memories/{id} | 200 — scope SHARED | 1406.3 ms |
| READ (shared, intelx) | GET /v1/memories/{id} | 200 — scope SHARED | 596.3 ms |
| READ (shared, outsider) | GET /v1/memories/{id} as futuris | 404 — correct isolation at SHARED | 202.0 ms |
| SEARCH (phrase, friday) | GET /v1/memories/search?q=copper lantern forty summit | 200 — target found, rank 1, keyword_score 1.0 | 2887.7 ms |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement | 402.7 ms |
| READ (universal, futuris) | GET /v1/memories/{id} | 200 — scope UNIVERSAL (former outsider) | 509.5 ms |
| READ (universal, friday) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 685.8 ms |
| READ (universal, sentinel) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 404.1 ms |
| SEARCH (phrase, futuris) | GET /v1/memories/search?q=copper lantern forty summit | 200 — target found, rank 1, keyword_score 1.0 | 697.1 ms |
| SEARCH (content marker) | GET /v1/memories/search?q=P22390-20261203-0313-757irq | 200 — target found, id matches | 781.9 ms |
| AUDIT | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200 — both promotion rows (PRIVATE->SHARED, SHARED->UNIVERSAL, path owner_judgement) | 318.8 ms |

43/43 checks PASS.

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operations | Wall |
| --- | --- | --- |
| HOP 1 (private) | WRITE 11882.3 ms + owner READ 299.9 ms | 12182.2 ms |
| HOP 2 (inter-agent) | PROMOTE SHARED 5998.7 ms + recipient READs 1406.3 + 596.3 ms | 8001.3 ms |
| HOP 3 (universal) | PROMOTE UNIVERSAL 402.7 ms + READs 509.5 + 685.8 + 404.1 ms | 2002.1 ms |
| Write → universal-visible API span | WRITE + 2 promotes | 18283.7 ms |
| Total step time (all 43 calls) | — | 36271.2 ms |

Reading: this run's early heavy calls were markedly slower than run 38's
— WRITE 11882.3 ms (run 38: 1584.6 ms), PROMOTE SHARED 5998.7 ms (run 38:
201.2 ms), friday SHARED read 1406.3 ms, phrase search 2887.7 ms — while
later calls normalized (PROMOTE UNIVERSAL 402.7 ms, reads 202.0–685.8 ms,
searches 697.1–781.9 ms). The service had restarted at 08:32:12 IST, ~11
minutes before the cycle; a cold-start/warmup effect is a plausible
contributor, stated as an observation, not a proven cause. All figures are
single-sample loopback measurements from one cycle — a latency snapshot,
not a percentile claim.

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
  (`1d92c8f3-7d07-4385-9849-1a1abf03add2`) — all 200 UNIVERSAL;
  cross-run recall holds across all twenty-three prior cycles.
- Independent re-read (separate process, after the cycle): fresh
  GET 200 UNIVERSAL (created 2026-12-03T03:13:25), fresh
  marker search exactly 1 hit, id matches; futuris phrase search
  rank 1, keyword_score 1.0.

## Post-flight

- Post-flight, immediately after the re-read: `Memora.service` MainPID
  1722619 (unchanged across the run), NRestarts 0, active/running;
  `GET /health` 200. Artifact sha256 re-derived server-side matches the
  cycle output. Fresh record GET confirms scope UNIVERSAL, created
  2026-12-03T03:13:25. Nothing else changed by Muse TP9.

## Auth note

- Writes require agent credentials (unauthenticated POST /v1/memories
  returns 401). Per-agent keys were loaded server-side from Memora's own
  EnvironmentFile (`/opt/friday_universe/Memora/.env`, the service's own
  credential file) in-process on Server 1 and used only in localhost
  calls to 127.0.0.1:8002. No key value was copied off the server,
  printed, or recorded anywhere in this repo, chat, or memory. No
  secrets in this document.
- The proof record stays in the live store as a labeled synthetic record
  (id above) so the cycle remains verifiable post-hoc; it holds no user
  data.

## Status — LIVE CYCLE COMPLETE

- The acceptance cycle is done and evidenced above: one real
  write/read/promotion cycle across PRIVATE → SHARED → UNIVERSAL, each
  transition verified by read-backs on the live service (owner,
  recipients, outsider, former outsider), plus three fail-closed
  controls (401 unauthenticated, 403 cross-agent, 403 direct UNIVERSAL),
  both audit promotion rows, and continuity of twenty-three prior
  records (still UNIVERSAL).
- Five states: implemented YES / tested YES (43/43 + independent
  re-read) / merged NO / deployed N/A (nothing deployed; proof ran
  against the existing deploy) / production-verified NO (paired
  verification owed).
- Limitations, stated plainly: latencies are single-sample loopback
  measurements; search is keyword-scored; the proof exercises the
  owner_judgement promotion path only (no sweep); the WRITE (11882.3 ms)
  and first PROMOTE (5998.7 ms) are single samples, far above run 38's,
  with a service restart ~11 minutes before the cycle as a possible
  contributor — not a proven cause.

— Muse TP9
