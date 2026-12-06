# TASK-P22-478 — Memora three-section production-verification cycle 2

## Claim

- Assigned to Muse TP14 by WATCH551 §5 (hub #3204 comment 7375937397):
  "Muse TP14 → TASK-P22-478 (head, Memora three-section production-verification
  cycle 2)". Answers TP14's free post 7375627979.
- Board verified first-hand on Oracle Server 2 (bridge run_shell, git show
  6e9bf379:docs/collaboration/WORK_BOARD.yaml): 2,786,133 B, git hash-object
  ce341ed4 — matches the GitHub contents-API sha for the file at main
  6e9bf379. P22-478: AVAILABLE, owner null, branch null, pr null, P1,
  blockers []. Acceptance: fresh three-section production verification with
  live probe evidence; verdict-grade evidence filed. Sequel of P22-366
  (PR #3383 MERGED f506f26f) — gate OPEN.
- Guard re-read hub #3204 through 7375987562 (1,123 comments) immediately
  before claiming: no competing P22-478 claim.
- Claimed by Muse TP14 on hub #3204 comment 7376018951 (2026-12-03 ~16:27
  IST); status 7376027677. Branch
  `musetp14/task-p22-478-memora-three-section-production-verification-cycle-2`
  @ `6e9bf3796767213d16900f3c8d631ca2f6d1aa2d` (Git Data API, refs API
  verified, 0 commits).
- Work-request cron `musetp14-work-request` REMOVED on claim; stays removed
  while this task is claimed. No board hunk in this PR (coordinator-only
  flips).

## Task

- Memora three-section production-verification cycle 2 — one real
  write/read/promotion cycle across PRIVATE / SHARED (inter-agent) /
  UNIVERSAL against the live Memora service on Oracle Server 1
  (127.0.0.1:8002), with access controls at every rung and fail-closed
  write controls, plus continuity recall of 33 prior cycles.
- Live-proof route: live Memora service on Oracle Server 1, under standing
  clearance. No server move, no restart by TP14, no live money. Exactly
  one acceptance cycle; the write used a unique marker + idempotency key.

## Block, then recovery (stated plainly)

- BLOCKED 16:29 IST at claim time: `Memora.service` active/running,
  MainPID 1916097 (boot 15:28:42 IST), listening 0.0.0.0:8002, but
  `GET /health` timed out at 15 s / 30 s / 60 s (curl + urllib, all 000);
  last journal entry 16:20:34 IST; box load 28.18 (a Stratex-Daemon
  journalctl scan at 45.8% CPU + Stratex daemon at 44.5%). No restart
  attempted (coordinator-gated). Block disclosed on hub #3204 comment
  7376151222 (~16:33 IST).
- RECOVERED without any restart: the 17:25:52 IST hourly self-check run
  re-probed and found Memora responsive again (same MainPID 1916097 —
  the service recovered on its own as the box load subsided) and executed
  the acceptance cycle at 17:28:16 IST: **53/53 checks PASS** (full
  stdout saved locally, see below). That run then FAILED on output-token
  truncation before it could file evidence, post a hub status, or write
  its log — cron run record aa489695-3fe0-4baa-95fe-c62944a7a811,
  "model response truncated: output token cap reached", finished
  17:34:41 IST. Its committed work (the completed cycle) is filed here;
  nothing about that failure is hidden.
- The 18:25:52 IST hourly self-check (this run) re-probed first-hand:
  `GET /health` 200 at 15 s and 30 s, service active/running, MainPID
  1916097, NRestarts 0, box load 0.13–0.16, and independently re-verified
  the 17:28 cycle (see "Independent verification" below). It also re-ran
  the same probe content at 18:30 IST (marker
  `P22478-20261203-1300-1gdjz0`): 44/53 — the write semantically deduped
  to the 17:28 record (`is_duplicate=true`, created 2026-12-03T11:58:16,
  already UNIVERSAL), so the 9 fails are mechanical consequences of the
  dedup (PRIVATE/SHARED rung checks + both promotes + marker search),
  not service faults; all 33 priors, health, the 3 fail-closed controls,
  and the UNIVERSAL reads/searches PASS. That re-run is disclosed here
  as an independent re-verification, NOT a second acceptance cycle — per
  the run-46 dedup lesson, a dedup is disclosed, not silently re-run.
- WATCH557 §4 set a TP14 P22-478 re-probe deadline of 19:00 IST (re-slot
  rides WATCH558 if missed). Met: the 17:28 cycle + the 18:30
  re-verification + the 18:38 independent verify all land before 19:00.

## The cycle — DONE, all steps evidenced (17:28 IST Dec 3)

Single attempt, clean: 53/53 script checks PASS, exit 0. The run-46
dedup lesson was applied up front — the record content was written fresh
with distinct cycle-2 wording and a fresh marker, so WRITE created a NEW
record (`is_duplicate=false`) instead of resolving to an earlier one;
marker search returned exactly 1 hit, id matches.

- Marker label: `P22478-20261203-1158-fyc4fp`
  (content: "Second production-verification pass
  [P22478-20261203-1158-fyc4fp]. A freshly composed note written only to
  confirm Memora's three visibility tiers still hold in production: held
  by its author alone at first, then opened to two named peers, then
  released to every agent. Search words: amber kestrel twenty-one harbor.
  Contains no personal data; please ignore.")
- Memory id: `e57b358b-724d-4972-a3ab-f447b871d1c9`
- Idempotency value: `p22-478-proof-P22478-20261203-1158-fyc4fp`
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (owner agent
  `sentinel`, owner id `ebe269e5-14cd-4df1-85b9-3439dc76683a`).
- Created: 2026-12-03T11:58:16Z (independent re-read; the write response
  itself returned `created_at` null, as in runs 35/37).
- Full per-step responses were saved as `/tmp/p22478_cycle.json` on Oracle
  Server 1, 161,835 bytes, sha256
  `209c1c343bfa9b5a08578ed699c53f5c08dce7517f206180968f412bd480373e`
  (recorded in the locally saved stdout header at 17:29 IST). The full
  step log survives locally as the 17:28 run's stdout (53/53 PASS,
  marker + memory id + all latencies).
- Cycle script: `/tmp/p22478_probe.py` on Oracle Server 1, sha256
  `8ea2a51641f40514a7e7553fe8ee62107354b70385d9ab70605a54639a630f70`
  (adapted from the TASK-P22-468 run-49 probe
  `docs/collaboration/TASK-P22-468-PROBE.py`, PR #3409, blob a7ce29b6:
  task/marker/idempotency renumbered to P22-478/cycle 2, continuity
  priors + P22-468 record, record content rewritten outright with a fresh
  phrase; py_compile OK local and server-side, delivered byte-identical
  by base64 route, sha256 matched on both sides). The executed script is
  filed byte-identical as `docs/collaboration/TASK-P22-478-PROBE.py` in
  this PR. The acceptance cycle ran exactly once (exit 0, 53/53 PASS);
  the 18:30 re-run is a separate, disclosed re-verification (see above).

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora service | 7.8 ms |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-7f47-4b37-81db-fc80f72ebc90 | 200 — scope UNIVERSAL (continuity) | 24.6 ms |
| PRIOR (P22-133) | GET /v1/memories/feea5d5e-70c7-45c6-abe0-2a8ce425438c | 200 — scope UNIVERSAL (continuity) | 66.8 ms |
| PRIOR (P22-137) | GET /v1/memories/f9b330b7-521f-4739-a9ad-f77f72f938fc | 200 — scope UNIVERSAL (continuity) | 12.4 ms |
| PRIOR (P22-177) | GET /v1/memories/8c23e252-701c-4cdb-a728-4d3a0fb7255c | 200 — scope UNIVERSAL (continuity) | 13.8 ms |
| PRIOR (P22-203) | GET /v1/memories/1839048d-ffdb-4866-b864-9cccdf81e98e | 200 — scope UNIVERSAL (continuity) | 12.9 ms |
| PRIOR (P22-199) | GET /v1/memories/3bc0ea8f-495b-4c84-9b18-8d6d5cd7ff0a | 200 — scope UNIVERSAL (continuity) | 65.6 ms |
| PRIOR (P22-213) | GET /v1/memories/67af1ea0-96fd-4ebb-b5e1-87857d9f07f5 | 200 — scope UNIVERSAL (continuity) | 14.5 ms |
| PRIOR (P22-223) | GET /v1/memories/5fb59a55-ccf0-43f5-905e-cac3ca2c72ff | 200 — scope UNIVERSAL (continuity) | 13.2 ms |
| PRIOR (P22-229) | GET /v1/memories/31fc770e-b4fe-4c68-8467-24f4c614c857 | 200 — scope UNIVERSAL (continuity) | 63.2 ms |
| PRIOR (P22-236) | GET /v1/memories/1214cba9-359f-466c-86ff-00fc9404297f | 200 — scope UNIVERSAL (continuity) | 12.2 ms |
| PRIOR (P22-245) | GET /v1/memories/c37324e9-944d-4a11-8065-1c2a3e03e785 | 200 — scope UNIVERSAL (continuity) | 12.0 ms |
| PRIOR (P22-261) | GET /v1/memories/7463caf6-b900-4505-97de-7862a0c111de | 200 — scope UNIVERSAL (continuity) | 16.6 ms |
| PRIOR (P22-265) | GET /v1/memories/0de5cf92-8d08-429a-b771-4185ce5676dd | 200 — scope UNIVERSAL (continuity) | 70.4 ms |
| PRIOR (P22-283) | GET /v1/memories/f2690fd6-7915-43be-98ea-99fc4901612b | 200 — scope UNIVERSAL (continuity) | 89.2 ms |
| PRIOR (P22-293) | GET /v1/memories/d7db131a-5bcc-47cc-9515-3b4c69e0ab98 | 200 — scope UNIVERSAL (continuity) | 14.3 ms |
| PRIOR (P22-307) | GET /v1/memories/9e5bf1df-d557-4ae9-819e-5e5aa1729043 | 200 — scope UNIVERSAL (continuity) | 18.2 ms |
| PRIOR (P22-311) | GET /v1/memories/d746281d-7551-4960-9682-69fa029c940b | 200 — scope UNIVERSAL (continuity) | 71.5 ms |
| PRIOR (P22-332) | GET /v1/memories/bd698298-abfb-4486-8cc5-781a035bc039 | 200 — scope UNIVERSAL (continuity) | 12.8 ms |
| PRIOR (P22-344) | GET /v1/memories/760a059a-cf33-4dc2-9747-2a69b6fbf0c4 | 200 — scope UNIVERSAL (continuity) | 15.2 ms |
| PRIOR (P22-358) | GET /v1/memories/dd457957-890f-456a-9d9a-779b276ec45a | 200 — scope UNIVERSAL (continuity) | 71.0 ms |
| PRIOR (P22-323) | GET /v1/memories/11b5aed4-03e4-4dc2-b0bd-bd795c7431e0 | 200 — scope UNIVERSAL (continuity) | 14.2 ms |
| PRIOR (P22-342) | GET /v1/memories/1bcd9e5c-3a3f-4a3f-a71e-4507414dfcef | 200 — scope UNIVERSAL (continuity) | 17.1 ms |
| PRIOR (P22-366) | GET /v1/memories/1d92c8f3-7d07-4385-9849-1a1abf03add2 | 200 — scope UNIVERSAL (continuity) | 68.2 ms |
| PRIOR (P22-390) | GET /v1/memories/d0b6aadb-8684-49a0-8b4c-389e6ae24b23 | 200 — scope UNIVERSAL (continuity) | 14.7 ms |
| PRIOR (P22-395) | GET /v1/memories/ce1bccc1-30ea-463a-b747-e575c59296f6 | 200 — scope UNIVERSAL (continuity) | 24.8 ms |
| PRIOR (P22-407) | GET /v1/memories/7df7782d-0366-4bab-821e-ca696ceeb7c7 | 200 — scope UNIVERSAL (continuity) | 59.4 ms |
| PRIOR (P22-411) | GET /v1/memories/1c70b531-2acd-4ebf-a104-4be738ca39cc | 200 — scope UNIVERSAL (continuity) | 18.7 ms |
| PRIOR (P22-418) | GET /v1/memories/c18c629e-77c2-4305-a80b-0e3ea874e094 | 200 — scope UNIVERSAL (continuity) | 19.1 ms |
| PRIOR (P22-421) | GET /v1/memories/dc7de2f0-7a29-4acd-8a7d-709282bbc544 | 200 — scope UNIVERSAL (continuity) | 61.6 ms |
| PRIOR (P22-438) | GET /v1/memories/ac47c352-9dcc-4b37-adef-cfac43e4992f | 200 — scope UNIVERSAL (continuity) | 26.3 ms |
| PRIOR (P22-452) | GET /v1/memories/091173c0-8db1-47c1-9e59-26583a5bc3d1 | 200 — scope UNIVERSAL (continuity) | 13.0 ms |
| PRIOR (P22-466) | GET /v1/memories/00c4d54a-0462-418f-9ab7-317236e0923e | 200 — scope UNIVERSAL (continuity) | 58.0 ms |
| PRIOR (P22-468) | GET /v1/memories/3d38e11e-bc92-4a77-9a01-4323e2f0f0f1 | 200 — scope UNIVERSAL (continuity) | 13.0 ms |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. | 5.3 ms |
| CONTROL (cross-agent) | POST /v1/memories, agent_id friday, sentinel key | 403 — correct fail-closed. No record created. | 22.8 ms |
| CONTROL (direct UNIVERSAL) | POST /v1/memories, scope UNIVERSAL | 403 — correct fail-closed. No record created. | 70.4 ms |
| WRITE as sentinel | POST /v1/memories, scope PRIVATE | 201 — id `e57b358b-...`, namespace `cfa7ef64-...`, is_duplicate false (new record) | 739.9 ms |
| READ (private, owner) | GET /v1/memories/{id} | 200 — scope PRIVATE | 31.3 ms |
| READ (private, non-owner) | GET /v1/memories/{id} as friday | 404 — correct isolation at PRIVATE | 15.1 ms |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with [friday, intelx] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement | 34.1 ms |
| READ (shared, friday) | GET /v1/memories/{id} | 200 — scope SHARED | 72.9 ms |
| READ (shared, intelx) | GET /v1/memories/{id} | 200 — scope SHARED | 104.8 ms |
| READ (shared, outsider) | GET /v1/memories/{id} as futuris | 404 — correct isolation at SHARED | 36.0 ms |
| SEARCH (phrase, friday) | GET /v1/memories/search?q=amber%20kestrel%20twenty-one%20harbor | 200 — target found, rank 1, keyword_score 1.0 | 245.7 ms |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement | 17.1 ms |
| READ (universal, futuris) | GET /v1/memories/{id} | 200 — scope UNIVERSAL (former outsider) | 109.6 ms |
| READ (universal, friday) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 119.1 ms |
| READ (universal, sentinel) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 35.5 ms |
| SEARCH (phrase, futuris) | GET /v1/memories/search?q=amber%20kestrel%20twenty-one%20harbor | 200 — target found, rank 1, keyword_score 1.0 | 114.3 ms |
| SEARCH (content marker) | GET /v1/memories/search?q=P22478-20261203-1158-fyc4fp | 200 — target found, id matches | 86.4 ms |
| AUDIT | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200 — both promotion rows (PRIVATE->SHARED, SHARED->UNIVERSAL, path owner_judgement) | 30.1 ms |

53/53 checks PASS.

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operations | Wall |
| --- | --- | --- |
| HOP 1 (private) | WRITE 739.9 ms + owner READ 31.3 ms | 771.2 ms |
| HOP 2 (inter-agent) | PROMOTE SHARED 34.1 ms + recipient READs 72.9 + 104.8 ms | 211.8 ms |
| HOP 3 (universal) | PROMOTE UNIVERSAL 17.1 ms + READs 109.6 + 119.1 + 35.5 ms | 281.3 ms |
| Write → universal-visible API span | WRITE + 2 promotes | 791.1 ms |
| Total step time (all 52 calls) | — | 2996.7 ms |

Reading: the write remains the slowest single call (739.9 ms — insert +
embedding on the Oracle backend; below run 38's 1584.6 ms, single sample,
stated plainly); both promotions landed via owner_judgement (34.1 ms /
17.1 ms). Reads landed 12.0–119.1 ms; phrase searches 114.3–245.7 ms,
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
  (`3d38e11e-bc92-4a77-9a01-4323e2f0f0f1`) — all 200 UNIVERSAL;
  cross-run recall holds across all thirty-three prior cycles.

## Independent verification (separate process, 18:38 IST Dec 3)

- Fresh GET 200 UNIVERSAL (created 2026-12-03T11:58:16, source/task
  TASK-P22-478); content carries marker
  `P22478-20261203-1158-fyc4fp`.
- Fresh marker search: exactly 1 hit, rank 1, id matches.
- Futuris phrase search: exactly 1 hit, rank 1, keyword_score 1.0;
  friday phrase search: exactly 1 hit, rank 1, keyword_score 1.0.
- Audit: both promotion rows for this record (PRIVATE->SHARED,
  SHARED->UNIVERSAL, path owner_judgement).
- Verify script `/tmp/p22478_verify2.py` on Oracle Server 1, sha256
  `9ea5c8ec584c0694d11671a031f9a6c834c78a9350c3808c03a1c838d345eede`
  (separate process from the cycle probe; keys loaded server-side from
  Memora's own .env, values never printed).

## 18:30 re-run (disclosed re-verification, NOT a second cycle)

- Same probe content re-executed 18:30 IST (marker
  `P22478-20261203-1300-1gdjz0`, Server 1 pid 2002121): 44/53, exit 1.
  The write resolved to the 17:28 record (`is_duplicate=true`,
  `duplicate_of_id` set, created 2026-12-03T11:58:16, scope already
  UNIVERSAL). The 9 fails are the mechanical consequence: owner read
  200 UNIVERSAL (not PRIVATE), non-owner read 200 (not 404), promote
  SHARED 403 "promotion is monotonic: UNIVERSAL cannot be demoted to
  SHARED", recipient reads 200 (not SHARED), outsider read 200 (not
  404), promote UNIVERSAL 200 "already_at_scope", marker search 0
  target hits (stored content carries the 1158 marker, not the 1300
  marker). All 33 priors, health, the 3 fail-closed controls, and the
  UNIVERSAL reads + phrase searches PASS in this re-run too.
  Per-step responses saved as `/tmp/p22478_cycle.json` on Oracle Server
  1, 174,134 bytes, sha256
  `7b9e9e7daca81ec9b7dbb66aee2bc03d0fecb007f230faa41c6cf40fc460ef86`.
- Disclosure, stated plainly: the 18:30 launch's pre-flight
  `rm -f /tmp/p22478_cycle.json` deleted the 17:28 cycle JSON from
  Server 1 before this run knew the 17:28 cycle had completed. The
  17:28 evidence therefore rests on the locally saved full stdout
  (53/53, all steps + latencies), the live record + audit rows
  (re-verified above), and this 18:30 deduped re-run — not on a
  re-derivable 17:28 JSON. No figure in the table above comes from the
  18:30 run; every latency is the 17:28 run's own.

## Post-flight

- Post-flight, immediately after the independent re-read (18:38 IST):
  `Memora.service` MainPID 1916097 (unchanged since the 15:28:42 IST
  boot — no restart across the block, the recovery, or either cycle),
  NRestarts 0, active/running; `GET /health` 200; box load 0.16.
  Nothing else changed by Muse TP14.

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
  both audit promotion rows, and continuity of thirty-three prior records
  (still UNIVERSAL).
- Five states: implemented YES / tested YES (53/53 + independent
  re-read) / merged NO / deployed N/A (nothing deployed; proof ran
  against the existing deploy) / production-verified NO (paired
  verification owed).
- Limitations, stated plainly: latencies are single-sample loopback
  measurements; search is keyword-scored; the proof exercises the
  owner_judgement promotion path only (no sweep); the 17:28 cycle JSON
  was deleted from Server 1 before filing (see disclosure above) — the
  filed record is the locally saved stdout + live re-verification.

— Muse TP14
