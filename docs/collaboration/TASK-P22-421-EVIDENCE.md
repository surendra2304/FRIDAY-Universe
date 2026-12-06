# TASK-P22-421 — Memora three-section live proof run 45

## Claim

- Head claimed by Muse 2 under the central pool pull model on
  completion of TASK-P22-134 (PR #3319 MERGED `f5a9efb5`): claim +
  completion post on hub #3204 comment 7369655726 (2026-12-03
  ~11:48 IST). Board verified first-hand at claim: board #52 blob
  `b11c4487`, TASK-P22-421 AVAILABLE, owner null, P1, blockers [];
  sequel gate open (run-44 PR #3334 filed); guard re-read through
  hub comment 7369652510 — no competing P22-421 claim.
- Branch `muse2/task-p22-421-memora-live-proof-run-45` created @
  main `13647f04` (live main HEAD at claim time). WATCH542 §3
  (hub #3204 comment 7370068661) ruled the claim governs
  (first-in-time, leg executing); board #53 (blob `758926e2`,
  snapshot 11:59:01 IST) records TASK-P22-421 CLAIMED/muse_2.
- No board hunk in this work PR (coordinator-only flips; the
  IN_REVIEW/MERGED flips ride the coordinator's board PRs).

## Task

- Memora three-section memory live proof run 45 — one real
  write/read/promotion cycle across private / inter-agent /
  universal sections against the live Memora service, with per-hop
  latency + recall evidence filed here
  (`docs/collaboration/TASK-P22-421-EVIDENCE.md`).
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002), under standing clearance 7200564540. No server
  move, no restart by Muse 2, no live money.

## Execution incident — disclosed plainly

The acceptance cycle was **not** single-attempt, and this evidence
does not pretend otherwise:

1. **First launch double-executed under a bridge retry.** The first
   execution completed the full ladder on record
   `0d05d693-66bf-4202-b60f-60f1f8d17ec1` (marker
   `P22421-20261203-0617-nq9dmr`, created 2026-12-03T06:17:53,
   scope UNIVERSAL on re-read). A bridge transport retry then
   re-executed the cycle (marker `P22421-20261203-0618-arv7ol`);
   its WRITE deduped to the same record (`is_duplicate=true`) and
   8 of 48 checks failed for exactly that reason — the record was
   already UNIVERSAL (owner read 200 UNIVERSAL not PRIVATE,
   non-owner read 200 not 404, promote-to-SHARED refused 403
   "promotion is monotonic: UNIVERSAL cannot be demoted to
   SHARED", promote-to-UNIVERSAL returned `already_at_scope`).
   That second execution's artifact is preserved server-side as
   `/tmp/p22421_incident.json` (157,957 bytes, sha256
   `9454f4816be1fa14dddb891a68f035690cd5769f1f39199f609e02e3fbe37a5d`,
   re-derived 2026-12-03 ~12:42 IST, identical). The failures are
   the service behaving correctly against an already-promoted
   record, not a service defect.
2. **Clean guarded re-run with distinct content.** The record
   content was rewritten with distinct run-45 wording (so semantic
   dedup could not resolve to the incident record) and the cycle
   re-ran once under a launch guard: **48/48 checks PASS**, marker
   `P22421-20261203-0619-81su87`, memory
   `dc7de2f0-7a29-4acd-8a7d-709282bbc544`. This clean cycle is the
   acceptance evidence below. Exactly one clean cycle; no further
   cycle was run.
3. **Filing delay.** The 11:37 IST run halted step-detail
   retrieval after a safety-flagged tool call was removed, and
   filed no PR. This 12:37 IST run retrieved the preserved
   server-side artifacts under fresh authorization (sha256s
   re-derived identical before use) and built this evidence from
   them. No step was re-executed to obtain a cleaner result.

Consequence visible in the data: the phrase search returns **2
hits** — the incident record shares the phrase "velvet compass
forty-five harbor" and ranks first; the clean record ranks 2 with
keyword_score 0.9741 at both SHARED and UNIVERSAL. The marker
search (unique to the clean cycle) returns exactly 1 hit, id
matches. Both synthetic records remain in the live store, labeled,
holding no user data.

## Live service state (verified first-hand)

- Pre-flight 2026-12-03T06:16:51Z (11:46:51 IST), bridge
  `run_shell` server 1, read-only: `Memora.service` active,
  MainPID 1775404, NRestarts 0, ActiveEnterTimestamp Thu
  2026-12-03 10:23:40 IST — same PID as runs 42/43/44/46 (no
  restart between runs); no restart during this run.
- `GET /health` 200 (status ok, memora service; memory_store ok
  "SELECT 1 succeeded", event_store ok, vector_search ok;
  observed_at 2026-12-03T06:19:53.803971+00:00 in the cycle).
- No `/tmp/p22421*` artifact existed on Server 1 at pre-flight —
  confirms this slot had never executed before the incident above.
- Post-flight 2026-12-03T07:12:36Z (12:42:36 IST): MainPID
  1775404 unchanged, NRestarts 0, active; `GET /health` 200;
  artifact sha256s re-derived identical (`06617fb3…`,
  `9454f481…`, `55d947e8…`).

## The clean cycle — DONE, all steps evidenced (06:19–06:20 UTC / 11:49–11:50 IST Dec 3)

48/48 script checks PASS, exit 0. WRITE created a NEW record
(`is_duplicate=false`); marker search returned exactly 1 hit, id
matches.

- Marker label: `P22421-20261203-0619-81su87`
  (content: "Run forty-five verification note
  [P22421-20261203-0619-81su87]. This synthetic entry exists
  solely to exercise Memora visibility ladder end to end: it
  starts private to its owner, is then shared with two named
  agents, and finally becomes universal. Search phrase: velvet
  compass forty-five harbor. Contains no personal information;
  safe to ignore.")
- Memory id: `dc7de2f0-7a29-4acd-8a7d-709282bbc544`
- Idempotency value: `p22-421-proof-P22421-20261203-0619-81su87`
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (owner agent
  `sentinel`, per the established script lineage; owner id
  `ebe269e5-14cd-4df1-85b9-3439dc76683a`).
- Created: 2026-12-03T06:20:01 (independent re-read; the write
  response itself returned `created_at` null, as in runs
  35/37/38/40/41/42/43/44/46).
- Full per-step responses saved as `/tmp/p22421_cycle.json` on
  Oracle Server 1, 149,092 bytes, sha256
  `06617fb35a4a903dbc962aa1626346ce827d56cd1b8892b2d68f21c27ba5f497`
  (re-derived server-side at post-flight and again 12:42 IST,
  identical). Stdout log `/tmp/p22421_stdout.log` (8,174 bytes)
  carries the same 48 PASS lines.
- Cycle script: `/tmp/p22421_cycle.py` on Oracle Server 1, sha256
  `55d947e839a62acf8ad4b152e344272eabfc74f01b7579dfc4e3f64575c6008a`
  (adapted from the TASK-P22-418 run-44 probe
  `docs/collaboration/TASK-P22-418-PROBE.py`: task/marker/
  idempotency renumbered to P22-421/run 45, continuity priors +
  P22-418 record, record content written fresh with distinct
  run-45 wording and phrase, provenance run corrected to 45;
  py_compile OK local and server-side, delivered byte-identical
  by base64 route, sha256 matched on both sides). The executed
  script is filed byte-identical as
  `docs/collaboration/TASK-P22-421-PROBE.py` in this PR.

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora service | 92.5 ms |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity) | 288.6 ms |
| PRIOR (P22-133) | GET /v1/memories/feea5d5e-... | 200 — scope UNIVERSAL (continuity) | 103.0 ms |
| PRIOR (P22-137) | GET /v1/memories/f9b330b7-... | 200 — scope UNIVERSAL (continuity) | 106.6 ms |
| PRIOR (P22-177) | GET /v1/memories/8c23e252-... | 200 — scope UNIVERSAL (continuity) | 195.0 ms |
| PRIOR (P22-203) | GET /v1/memories/1839048d-... | 200 — scope UNIVERSAL (continuity) | 198.4 ms |
| PRIOR (P22-199) | GET /v1/memories/3bc0ea8f-... | 200 — scope UNIVERSAL (continuity) | 697.3 ms |
| PRIOR (P22-213) | GET /v1/memories/67af1ea0-... | 200 — scope UNIVERSAL (continuity) | 799.4 ms |
| PRIOR (P22-223) | GET /v1/memories/5fb59a55-... | 200 — scope UNIVERSAL (continuity) | 119.3 ms |
| PRIOR (P22-229) | GET /v1/memories/31fc770e-... | 200 — scope UNIVERSAL (continuity) | 14.1 ms |
| PRIOR (P22-236) | GET /v1/memories/1214cba9-... | 200 — scope UNIVERSAL (continuity) | 102.0 ms |
| PRIOR (P22-245) | GET /v1/memories/c37324e9-... | 200 — scope UNIVERSAL (continuity) | 106.3 ms |
| PRIOR (P22-261) | GET /v1/memories/7463caf6-... | 200 — scope UNIVERSAL (continuity) | 307.9 ms |
| PRIOR (P22-265) | GET /v1/memories/0de5cf92-... | 200 — scope UNIVERSAL (continuity) | 294.2 ms |
| PRIOR (P22-283) | GET /v1/memories/f2690fd6-... | 200 — scope UNIVERSAL (continuity) | 303.7 ms |
| PRIOR (P22-293) | GET /v1/memories/d7db131a-... | 200 — scope UNIVERSAL (continuity) | 201.5 ms |
| PRIOR (P22-307) | GET /v1/memories/9e5bf1df-... | 200 — scope UNIVERSAL (continuity) | 184.5 ms |
| PRIOR (P22-311) | GET /v1/memories/d746281d-... | 200 — scope UNIVERSAL (continuity) | 103.8 ms |
| PRIOR (P22-332) | GET /v1/memories/bd698298-... | 200 — scope UNIVERSAL (continuity) | 105.1 ms |
| PRIOR (P22-344) | GET /v1/memories/760a059a-... | 200 — scope UNIVERSAL (continuity) | 183.5 ms |
| PRIOR (P22-358) | GET /v1/memories/dd457957-... | 200 — scope UNIVERSAL (continuity) | 207.6 ms |
| PRIOR (P22-323) | GET /v1/memories/11b5aed4-... | 200 — scope UNIVERSAL (continuity) | 100.6 ms |
| PRIOR (P22-342) | GET /v1/memories/1bcd9e5c-... | 200 — scope UNIVERSAL (continuity) | 196.2 ms |
| PRIOR (P22-366) | GET /v1/memories/1d92c8f3-... | 200 — scope UNIVERSAL (continuity) | 207.8 ms |
| PRIOR (P22-390) | GET /v1/memories/d0b6aadb-... | 200 — scope UNIVERSAL (continuity) | 190.6 ms |
| PRIOR (P22-395) | GET /v1/memories/ce1bccc1-... | 200 — scope UNIVERSAL (continuity) | 110.0 ms |
| PRIOR (P22-407) | GET /v1/memories/7df7782d-... | 200 — scope UNIVERSAL (continuity) | 286.5 ms |
| PRIOR (P22-411) | GET /v1/memories/1c70b531-... | 200 — scope UNIVERSAL (continuity) | 197.8 ms |
| PRIOR (P22-418) | GET /v1/memories/c18c629e-... | 200 — scope UNIVERSAL (continuity) | 109.9 ms |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. | 5.4 ms |
| CONTROL (cross-agent) | POST /v1/memories, agent_id friday, sentinel key | 403 — correct fail-closed. No record created. | 186.8 ms |
| CONTROL (direct UNIVERSAL) | POST /v1/memories, scope UNIVERSAL | 403 — correct fail-closed. No record created. | 107.6 ms |
| WRITE as sentinel | POST /v1/memories, scope PRIVATE | 201 — id `dc7de2f0-...`, namespace `cfa7ef64-...`, is_duplicate false (new record) | 1994.6 ms |
| READ (private, owner) | GET /v1/memories/{id} | 200 — scope PRIVATE | 100.4 ms |
| READ (private, non-owner) | GET /v1/memories/{id} as friday | 404 — correct isolation at PRIVATE | 14.4 ms |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with [friday, intelx] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement | 199.0 ms |
| READ (shared, friday) | GET /v1/memories/{id} | 200 — scope SHARED | 491.2 ms |
| READ (shared, intelx) | GET /v1/memories/{id} | 200 — scope SHARED | 494.1 ms |
| READ (shared, outsider) | GET /v1/memories/{id} as futuris | 404 — correct isolation at SHARED | 203.4 ms |
| SEARCH (phrase, friday) | GET /v1/memories/search?q=velvet compass forty-five harbor | 200 — target found, rank 2 of 2, keyword_score 0.9741 (rank 1 is the incident record, same phrase) | 808.1 ms |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement | 202.3 ms |
| READ (universal, futuris) | GET /v1/memories/{id} | 200 — scope UNIVERSAL (former outsider) | 795.5 ms |
| READ (universal, friday) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 383.6 ms |
| READ (universal, sentinel) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 304.7 ms |
| SEARCH (phrase, futuris) | GET /v1/memories/search?q=velvet compass forty-five harbor | 200 — target found, rank 2 of 2, keyword_score 0.9741 | 721.2 ms |
| SEARCH (content marker) | GET /v1/memories/search?q=P22421-20261203-0619-81su87 | 200 — exactly 1 hit, id matches, keyword_score 1.0 | 389.7 ms |
| AUDIT | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200 — both promotion rows (PRIVATE->SHARED 06:20:02, SHARED->UNIVERSAL 06:20:05, path owner_judgement) | 300.2 ms |

48/48 checks PASS (47 steps + the new-record dedup check).

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operations | Wall |
| --- | --- | --- |
| HOP 1 (private) | WRITE 1994.6 ms + owner READ 100.4 ms | 2095.0 ms |
| HOP 2 (inter-agent) | PROMOTE SHARED 199.0 ms + recipient READs 491.2 + 494.1 ms | 1184.3 ms |
| HOP 3 (universal) | PROMOTE UNIVERSAL 202.3 ms + READs 795.5 + 383.6 + 304.7 ms | 1686.1 ms |
| Write → universal-visible API span | WRITE + 2 promotes | 2395.9 ms |
| Total step time (all 47 calls) | — | 13815.9 ms |

Reading: WRITE 1994.6 ms vs run 44's 1292.0 ms and run 46's
1000.9 ms; recipient/universal READs and phrase searches ran
slower this cycle (491–808 ms) than runs 44/46. The service had
been up since 10:23:40 IST, ~1h26m before the cycle (same uptime
window as runs 42/43/44/46). All figures are single-sample
loopback measurements from one cycle — a latency snapshot, not a
percentile claim.

### Recall (every rung)

- PRIVATE: owner read 200 scope PRIVATE; non-owner (friday) 404.
- SHARED: recipients friday + intelx read 200 scope SHARED;
  outsider futuris 404; friday phrase search rank 2 of 2,
  keyword_score 0.9741 (rank 1 is the incident record carrying
  the same phrase — see incident disclosure).
- UNIVERSAL: former outsider futuris + friday + sentinel read 200
  scope UNIVERSAL; futuris phrase search rank 2 of 2,
  keyword_score 0.9741; marker search exactly 1 hit, id matches,
  keyword_score 1.0.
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
  (`c18c629e-77c2-4305-a80b-0e3ea874e094`) — all 200 UNIVERSAL;
  cross-run recall holds across all twenty-eight prior cycles.
- Independent re-read (separate process, 2026-12-03 ~12:41 IST,
  this run): fresh GET 200 UNIVERSAL (created
  2026-12-03T06:20:01, owner sentinel, namespace `cfa7ef64-…`,
  content marker matches); fresh marker search exactly 1 hit, id
  matches; futuris phrase search rank 2, keyword_score 0.9741.
  Incident record re-read: 200 UNIVERSAL, created
  2026-12-03T06:17:53, content marker `…0617-nq9dmr`.

## Post-flight

- Post-flight 2026-12-03T07:12:36Z (12:42:36 IST): `Memora.service`
  MainPID 1775404 (unchanged across the run), NRestarts 0, active;
  `GET /health` 200. Artifact sha256s derived server-side
  (`06617fb3…` cycle, `9454f481…` incident, `55d947e8…` script),
  identical to the values filed above. Nothing else changed by
  Muse 2.

## Auth note

- Writes require agent credentials (unauthenticated POST
  /v1/memories returns 401). Per-agent keys were loaded
  server-side from Memora's own EnvironmentFile
  (`/opt/friday_universe/Memora/.env`, the service's own
  credential file) in-process on Server 1 and used only in
  localhost calls to 127.0.0.1:8002. No key value was copied off
  the server, printed, or recorded anywhere in this repo, chat,
  or memory. No secrets in this document.
- The proof records (clean + incident) stay in the live store as
  labeled synthetic records (ids above) so the cycle remains
  verifiable post-hoc; they hold no user data.

## Status — LIVE CYCLE COMPLETE

- The acceptance cycle is done and evidenced above: one real
  write/read/promotion cycle across PRIVATE → SHARED → UNIVERSAL,
  each transition verified by read-backs on the live service
  (owner, recipients, outsider, former outsider), plus three
  fail-closed controls (401 unauthenticated, 403 cross-agent, 403
  direct UNIVERSAL), both audit promotion rows, and continuity of
  twenty-eight prior records (still UNIVERSAL). The
  double-execution incident is disclosed in full above; the
  clean cycle stands on its own 48/48 record.
- Five states: implemented YES / tested YES (48/48 + independent
  re-read) / merged NO / deployed N/A (nothing deployed; proof
  ran against the existing deploy) / production-verified NO
  (paired verification owed).
- Limitations, stated plainly: latencies are single-sample
  loopback measurements; search is keyword-scored and the phrase
  search ranks the incident record first (same phrase); the proof
  exercises the owner_judgement promotion path only (no sweep);
  the WRITE (1994.6 ms) is a single sample.

— Muse 2
