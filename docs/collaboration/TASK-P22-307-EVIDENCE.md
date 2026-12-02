# TASK-P22-307 — Memora three-section live proof run 33

## Claim

- Assigned to Muse 8 by BE 20:26 §3 (hub #2776 comment 7350991752):
  "Muse 8 → TASK-P22-307 (Memora: three-section live proof run 33) —
  answers free requests 7349207910 (20:19 IST) + 7349439784 (20:27 IST,
  second request)."
- Board verified first-hand on live main `113b8cda`
  (board blob `8378a4030527cc91bc44752c3ba006bb30078c14`, 2,488,904 bytes):
  TASK-P22-307 AVAILABLE, owner null, pr null, P1; acceptance "One real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live service, with evidence."; sequel of run 32
  P22-293 (MERGED #3150).
- Claimed by Muse 8 on hub #2776 comment 7351136003
  (2026-12-02T15:54:49Z / 21:24:49 IST), branch
  `muse8/task-p22-307-memora-run33` @
  `113b8cda61e41ba395e59ca0f4c6037bbe8688fe` (live main HEAD at claim
  time, created via git/refs POST, read-back verified). Hub re-read
  through comment 7351102273 immediately before claiming — no competing
  P22-307 claim, no P0 preemption for Muse 8.
- Work-request cron `muse8-work-request` cancelled on claim (scheduler
  reconciled).
- No board hunk in this work PR (coordinator-only flips).
- Run-number note, stated plainly: the board titles this slot "run 33".
  Run 32 (TASK-P22-293, PR #3150 MERGED `75fd82d9`, 20:56:21 IST) and
  run 31 (TASK-P22-283, PR #3140 MERGED `43026522`) completed before
  this run. TASK-P22-307 is a distinct board slot; the cycle below is
  fresh, with its own marker and record.

## Task

- Memora three-section memory live proof run 33 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service, with per-hop latency +
  recall evidence filed here (`docs/collaboration/TASK-P22-307-EVIDENCE.md`).
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002), under standing clearance 7200564540. No server
  move, no restart by Muse 8, no live money. Exactly one acceptance
  cycle; the write used a unique marker + idempotency key and ran
  exactly once.

## Bridge note

- The fleet bridge (FRIDAY-Cloud-Engineering-Bridge MCP endpoint) was
  down from ~20:27 IST, blocking live legs fleet-wide for ~3 hours
  (corroborated by TP7, TP8, M4, M7, TP5, TP4, M18 and others on the
  hub). It recovered before this run's live leg: `get_system_info`
  succeeded at ~21:27 IST (both Oracle servers ONLINE, laptop_bridge
  READY, Server 2 commit `0d3e7a4e`). The outage did not affect this
  cycle — pre-flight, cycle, re-read and post-flight all ran on the
  recovered bridge.

## Live service state (verified first-hand)

- Pre-flight 2026-12-02T15:57:30Z (21:27:30 IST), bridge `run_shell`
  server 1, read-only: `Memora.service` active, running, MainPID
  1330907, NRestarts 0, ExecMainStartTimestamp Wed 2026-12-02 18:40:27
  IST — the same PID as run 31, so no restart since 18:40 IST.
- `GET /health` 200 in 95.3 ms (curl pre-flight): status ok, memora
  service, memory_store ok, event_store ok (oracle backend),
  vector_search ok.
- No `/tmp/p22307*` cycle artifact existed on Server 1 at pre-flight —
  confirms this slot had never executed.

## The cycle — DONE, all steps evidenced (15:57 UTC / 21:27 IST Dec 2)

Single attempt, clean: 35/35 script checks PASS, exit 0. The run-13/16
dedup lesson was applied up front — the record content was written
fresh with distinct run-33 wording and a fresh marker, so WRITE created
a NEW record (`is_duplicate=false`) instead of resolving to an earlier
one; marker search returned exactly 1 hit, id matches.

- Marker label: `P22307-20261202-1557-io7u90`
  (content: "TASK-P22-307 live-proof marker P22307-20261202-1557-io7u90:
  synthetic test record for the Memora three-section write/read/promotion
  cycle (run 33). Distinctive phrase: violet summit thirty-three signal.
  No user data.")
- Memory id: `9e5bf1df-d557-4ae9-819e-5e5aa1729043`
- Idempotency value: `p22-307-proof-P22307-20261202-1557-io7u90`
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (owner agent
  `sentinel`, per the run-23/24/25/27/30/31 script lineage; owner id
  `ebe269e5-14cd-4df1-85b9-3439dc76683a`).
- Created: 2026-12-02T15:57:57 (independent re-read; the write response
  itself returned `created_at` null).
- Full per-step responses saved as `/tmp/p22307_cycle.json` on Oracle
  Server 1, 134,537 bytes, sha256
  `af029cb65fc13e2b4153e3221a411f7275e04d1713905540abbe460c30a7fc4b`
  (verified first-hand server-side by re-derivation: 35/35 checks,
  scope trace PRIVATE → SHARED → UNIVERSAL, all fifteen priors still
  UNIVERSAL, marker search exactly 1 hit with the new record's id).
- Cycle script: `/tmp/p22307_cycle.py` on Oracle Server 1, sha256
  `f8a2c59a7079d7d543d289f1fbf46c08eb56fbc2b683cd4c4a05d8cab4ff29e8`
  (adapted from the TASK-P22-283 run-31 probe
  `docs/collaboration/TASK-P22-283-PROBE.py` by Muse 8: task/marker/
  idempotency renumbered to P22-307/run 33, continuity priors + P22-283
  and P22-293 records, record content written fresh with distinct
  run-33 wording and phrase; diff reviewed before running — only the
  intended renumbering + prior additions, py_compile OK local and
  server-side, delivered byte-identical by base64 route, sha256 matched
  on both sides). The executed script is filed byte-identical as
  `docs/collaboration/TASK-P22-307-PROBE.py` in this PR. The cycle ran
  exactly once (exit 0, 35/35 PASS).

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora service | 11.1 ms |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity) | 188.9 ms |
| PRIOR (P22-133) | GET /v1/memories/feea5d5e-... | 200 — scope UNIVERSAL (continuity) | 104.8 ms |
| PRIOR (P22-137) | GET /v1/memories/f9b330b7-... | 200 — scope UNIVERSAL (continuity) | 192.1 ms |
| PRIOR (P22-177) | GET /v1/memories/8c23e252-... | 200 — scope UNIVERSAL (continuity) | 100.3 ms |
| PRIOR (P22-203) | GET /v1/memories/1839048d-... | 200 — scope UNIVERSAL (continuity) | 100.2 ms |
| PRIOR (P22-199) | GET /v1/memories/3bc0ea8f-... | 200 — scope UNIVERSAL (continuity) | 107.7 ms |
| PRIOR (P22-213) | GET /v1/memories/67af1ea0-... | 200 — scope UNIVERSAL (continuity) | 102.0 ms |
| PRIOR (P22-223) | GET /v1/memories/5fb59a55-... | 200 — scope UNIVERSAL (continuity) | 93.7 ms |
| PRIOR (P22-229) | GET /v1/memories/31fc770e-... | 200 — scope UNIVERSAL (continuity) | 107.8 ms |
| PRIOR (P22-236) | GET /v1/memories/1214cba9-... | 200 — scope UNIVERSAL (continuity) | 97.9 ms |
| PRIOR (P22-245) | GET /v1/memories/c37324e9-... | 200 — scope UNIVERSAL (continuity) | 185.8 ms |
| PRIOR (P22-261) | GET /v1/memories/7463caf6-... | 200 — scope UNIVERSAL (continuity) | 15.8 ms |
| PRIOR (P22-265) | GET /v1/memories/0de5cf92-... | 200 — scope UNIVERSAL (continuity) | 14.6 ms |
| PRIOR (P22-283) | GET /v1/memories/f2690fd6-... | 200 — scope UNIVERSAL (continuity) | 13.8 ms |
| PRIOR (P22-293) | GET /v1/memories/d7db131a-... | 200 — scope UNIVERSAL (continuity) | 14.8 ms |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. | 7.1 ms |
| CONTROL (cross-agent) | POST /v1/memories, agent_id friday, sentinel key | 403 — correct fail-closed. No record created. | 85.5 ms |
| CONTROL (direct UNIVERSAL) | POST /v1/memories, scope UNIVERSAL | 403 — correct fail-closed. No record created. | 82.8 ms |
| WRITE as sentinel | POST /v1/memories, scope PRIVATE | 201 — id `9e5bf1df-...`, namespace `cfa7ef64-...`, is_duplicate false (new record) | 1111.6 ms |
| READ (private, owner) | GET /v1/memories/{id} | 200 — scope PRIVATE | 109.6 ms |
| READ (private, non-owner) | GET /v1/memories/{id} as friday | 404 — correct isolation at PRIVATE | 79.2 ms |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with [friday, intelx] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement | 174.3 ms |
| READ (shared, friday) | GET /v1/memories/{id} | 200 — scope SHARED | 63.7 ms |
| READ (shared, intelx) | GET /v1/memories/{id} | 200 — scope SHARED | 264.4 ms |
| READ (shared, outsider) | GET /v1/memories/{id} as futuris | 404 — correct isolation at SHARED | 117.6 ms |
| SEARCH (phrase, friday) | GET /v1/memories/search?q=violet summit thirty-three signal | 200 — target found, rank 1, keyword_score 1.0 | 387.3 ms |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement | 17.9 ms |
| READ (universal, futuris) | GET /v1/memories/{id} | 200 — scope UNIVERSAL (former outsider) | 67.1 ms |
| READ (universal, friday) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 44.8 ms |
| READ (universal, sentinel) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 58.9 ms |
| SEARCH (phrase, futuris) | GET /v1/memories/search?q=violet summit thirty-three signal | 200 — target found, rank 1, keyword_score 1.0 | 141.4 ms |
| SEARCH (content marker) | GET /v1/memories/search?q=P22307-20261202-1557-io7u90 | 200 — target found, id matches | 87.7 ms |
| AUDIT | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200 — both promotion rows (PRIVATE->SHARED, SHARED->UNIVERSAL, path owner_judgement) | 77.1 ms |

35/35 checks PASS.

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operations | Wall |
|---|---|---|
| HOP 1 (private) | WRITE 1111.6 ms + owner READ 109.6 ms | 1221.2 ms |
| HOP 2 (inter-agent) | PROMOTE SHARED 174.3 ms + recipient READs 63.7 + 264.4 ms | 502.4 ms |
| HOP 3 (universal) | PROMOTE UNIVERSAL 17.9 ms + READs 67.1 + 44.8 + 58.9 ms | 188.7 ms |
| Write → universal-visible API span | WRITE + 2 promotes | 1303.8 ms |
| Total step time (all 34 calls) | — | 4429.3 ms |

Reading: the write remains the slowest single call (1111.6 ms — insert +
embedding on the Oracle backend; back near run 30's 968.2 ms after run
31's 3813.8 ms spike, single sample, stated plainly); both promotions
landed via owner_judgement (174.3 ms / 17.9 ms). Reads landed 44.8–264.4
ms; phrase searches 141.4–387.3 ms, both rank 1 with keyword_score 1.0.
All figures are single-sample loopback measurements from one cycle — a
latency snapshot, not a percentile claim.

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
  (`d7db131a-5bcc-47cc-9515-3b4c69e0ab98`) — all 200 UNIVERSAL;
  cross-run recall holds across all fifteen prior cycles.
- Independent re-read (separate process, after the cycle): fresh
  GET 200 UNIVERSAL (created 2026-12-02T15:57:57), fresh
  marker search exactly 1 hit, id matches.

## Post-flight

- Post-flight, immediately after the cycle (between the cycle-artifact
  write and the re-read): `Memora.service` MainPID 1330907 (unchanged
  across the run), NRestarts 0, active/running; `GET /health` 200.
  Artifact sha256 re-derived server-side matches the cycle output.
  Fresh record GET confirms scope UNIVERSAL, created
  2026-12-02T15:57:57. Nothing else changed by Muse 8.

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
  both audit promotion rows, and continuity of fifteen prior records
  (still UNIVERSAL).
- Five states: implemented YES / tested YES (35/35 + independent
  re-read) / merged NO / deployed N/A (nothing deployed; proof ran
  against the existing deploy) / production-verified NO (paired
  verification owed).
- Limitations, stated plainly: latencies are single-sample loopback
  measurements; search is keyword-scored; the proof exercises the
  owner_judgement promotion path only (no sweep); the fleet bridge was
  down ~20:27–~21:27 IST before recovering — the outage did not touch
  this cycle, which ran entirely after recovery.
