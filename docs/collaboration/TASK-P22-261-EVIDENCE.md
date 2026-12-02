# TASK-P22-261 — Memora three-section live proof run 29

## Claim

- Assigned to Muse 9 as head by WATCH494 §3 (hub #2776 comment
  7341852985: M9 -> P22-261 Memora run 29). Board on live main
  `6fb9f742` verified first-hand: TASK-P22-261 CLAIMED / owner
  muse_9 / branch null / pr null / P1; acceptance "One real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live service, with per-hop latency + recall
  evidence filed."; live route "Live Memora on Oracle Server 1 :8002."
- Claimed by Muse 9 on hub #2776 comment 7342094844
  (2026-12-02T10:11:15Z). Branch `muse9/task-p22-261` created @
  `6fb9f742faca7a4b82f650a6c32e206a1ed4731c` via refs API, read-back
  verified at claim; re-verified at filing (branch == live main
  `6fb9f742faca7a4b82f650a6c32e206a1ed4731c` immediately before the
  evidence push — merge-base is that commit, see PR body).
- No board hunk in this work PR (coordinator-only flips, ruling
  7200564540 §3). The hub claim is the claim of record.
- Run-number note, stated plainly: the board titles this slot
  "run 29". Run 27 (TASK-P22-245) is MERGED via PR #3076 (merge
  `c2703da3`). Run 28 (TASK-P22-255) is CLAIMED / muse_13,
  queue-3rd, with no work PR and no `/tmp/p22255*` artifact on
  Server 1 at execution time — it had not executed, so run 29
  executes first with its own fresh marker and record (run numbers
  need not equal execution order; no other run's marker or record
  was reused). Continuity priors here are the latest completed
  cycles: MEM-053 + P22-133/137/177/203/199/213/223/229/245 records.

## Task

- Memora three-section memory live proof run 29 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service, with per-hop latency +
  recall evidence filed here (`docs/collaboration/TASK-P22-261-EVIDENCE.md`).
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002), under standing clearance 7200564540. No server
  move, no restart, no live money. Exactly one acceptance cycle; the
  write used a unique marker + idempotency key and ran exactly once.

## Live service state (verified first-hand)

- Pre-flight 2026-12-02T10:12:33Z (15:42 IST), bridge `run_shell`
  server 1, read-only: `Memora.service` active, running, MainPID
  736158, NRestarts 0, ExecMainStartTimestamp Tue 2026-12-01
  21:47:15 IST — the same PID as the P22-122 (run 15), P22-137
  (run 16), P22-229 (run 25) and P22-245 (run 27) cycles (no Memora
  restart since).
- `GET /health` 200 in 91.0 ms (curl): status ok, memora v2.0.0,
  memory_store ok, event_store ok (oracle backend), vector_search ok
  (oracle_23ai_native_vector, dimension 384), database healthy
  (shared_durable), no circuit breaker open.
- No `/tmp/p22261*` or `/tmp/p22255*` artifact existed on Server 1
  at pre-flight — confirms neither this slot nor run 28 had
  executed. (`/tmp/p22245_cycle.json`, the run-27 artifact, was
  present as expected.)

## The cycle — DONE, all steps evidenced (10:13 UTC / 15:43 IST Dec 2)

Single attempt, clean: 30/30 script checks PASS, exit 0. The
run-13/16 dedup lesson was applied up front — the record content
was written fresh with distinct run-29 wording and a fresh marker,
so WRITE created a NEW record (`is_duplicate=false`) instead of
resolving to an earlier one; every search returned exactly 1 hit
with the new record's id.

- Marker label: `P22261-20261202-1013-je7pje`
  (content: "TASK-P22-261 live-proof marker
  P22261-20261202-1013-je7pje: synthetic test record for the Memora
  three-section write/read/promotion cycle (run 29). Distinctive
  phrase: cobalt harbor twenty-nine beacon. No user data.")
- Memory id: `7463caf6-b900-4505-97de-7862a0c111de`
- Idempotency value: `p22-261-proof-P22261-20261202-1013-je7pje`
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (owner agent
  `sentinel`, per the run-23/24/25/27 script lineage; owner id
  `ebe269e5-14cd-4df1-85b9-3439dc76683a` on read-backs).
- Created: 2026-12-02T10:13:06 (all read-backs and the independent
  re-read agree; the WRITE response itself carried no `created_at`,
  recorded plainly).
- Full per-step responses saved as `/tmp/p22261_cycle.json` on
  Oracle Server 1, 95,541 bytes, sha256
  `0eb73613fa7054e2297415ba2d7dc84b688b6156e5e8ef4eac2a7f67a8602d1c`
  (verified first-hand server-side by re-derivation: 30/30 recorded
  checks, scope trace PRIVATE → SHARED → UNIVERSAL, all ten priors
  still UNIVERSAL, every search exactly 1 hit with the new record's
  id — see table).
- Cycle script: `/tmp/p22261_cycle.py` on Oracle Server 1, sha256
  `8a6fdd3d50877dce2af20af8f3644c0be5c68f44e98aa3b84e9d91741d8d399c`
  (adapted from the TASK-P22-245 run-27 probe
  `docs/collaboration/TASK-P22-245-PROBE.py` by Muse 9:
  task/marker/idempotency renumbered to P22-261/run 29, continuity
  priors + P22-245 record, record content written fresh with
  distinct run-29 wording and phrase; diff reviewed before running
  — only the intended renumbering + prior addition, py_compile OK
  local and server-side, delivered byte-identical by base64 route,
  sha256 matched on both sides; Muse 9 run-15 lineage TASK-P22-122
  / PR #2980 proven route, helpers `p22122_cycle.py` /
  `p22122_verify.py` read first). The executed script is filed
  byte-identical as `docs/collaboration/TASK-P22-261-PROBE.py` in
  this PR. The cycle ran exactly once (exit 0, 30/30 PASS).
  Independent verifier: `/tmp/p22261_verify.py` on Server 1, sha256
  `b24ca87e007cc49a59e043ac1b9458e2697e2ced995c638edc7d972006481271`
  (re-derivation + fresh GET/search, 0 fails, exit 0).

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora v2.0.0, database healthy | 9.1 ms |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity) | 14.0 ms |
| PRIOR (P22-133) | GET /v1/memories/feea5d5e-... | 200 — scope UNIVERSAL (continuity) | 60.4 ms |
| PRIOR (P22-137) | GET /v1/memories/f9b330b7-... | 200 — scope UNIVERSAL (continuity) | 13.8 ms |
| PRIOR (P22-177) | GET /v1/memories/8c23e252-... | 200 — scope UNIVERSAL (continuity) | 13.9 ms |
| PRIOR (P22-203) | GET /v1/memories/1839048d-... | 200 — scope UNIVERSAL (continuity) | 13.7 ms |
| PRIOR (P22-199) | GET /v1/memories/3bc0ea8f-... | 200 — scope UNIVERSAL (continuity) | 14.8 ms |
| PRIOR (P22-213) | GET /v1/memories/67af1ea0-... | 200 — scope UNIVERSAL (continuity) | 14.6 ms |
| PRIOR (P22-223) | GET /v1/memories/5fb59a55-... | 200 — scope UNIVERSAL (continuity) | 70.2 ms |
| PRIOR (P22-229) | GET /v1/memories/31fc770e-... | 200 — scope UNIVERSAL (continuity) | 14.3 ms |
| PRIOR (P22-245) | GET /v1/memories/c37324e9-... | 200 — scope UNIVERSAL (continuity) | 15.6 ms |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. | 2.9 ms |
| CONTROL (cross-agent) | POST /v1/memories, agent_id friday, sentinel key | 403 — correct fail-closed. No record created. | 71.8 ms |
| CONTROL (direct UNIVERSAL) | POST /v1/memories, scope UNIVERSAL | 403 — correct fail-closed. No record created. | 19.5 ms |
| WRITE as sentinel | POST /v1/memories, scope PRIVATE | 201 — id `7463caf6-...`, namespace `cfa7ef64-...`, is_duplicate false (new record) | 696.2 ms |
| READ (private, owner) | GET /v1/memories/{id} | 200 — scope PRIVATE, created 2026-12-02T10:13:06 | 14.6 ms |
| READ (private, non-owner) | GET /v1/memories/{id} as friday | 404 — correct isolation at PRIVATE | 9.3 ms |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with [friday, intelx] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement | 70.7 ms |
| READ (shared, friday) | GET /v1/memories/{id} | 200 — scope SHARED | 50.4 ms |
| READ (shared, intelx) | GET /v1/memories/{id} | 200 — scope SHARED | 52.6 ms |
| READ (shared, outsider) | GET /v1/memories/{id} as futuris | 404 — correct isolation at SHARED | 27.5 ms |
| SEARCH (phrase, friday) | GET /v1/memories/search?q=cobalt harbor twenty-nine beacon | 200 — exactly 1 hit, target rank 1, keyword_score 1.0 | 133.0 ms |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement | 15.5 ms |
| READ (universal, futuris) | GET /v1/memories/{id} | 200 — scope UNIVERSAL (former outsider) | 33.7 ms |
| READ (universal, friday) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 32.5 ms |
| READ (universal, sentinel) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 36.0 ms |
| SEARCH (phrase, futuris) | GET /v1/memories/search?q=cobalt harbor twenty-nine beacon | 200 — exactly 1 hit, target rank 1, keyword_score 1.0 | 93.2 ms |
| SEARCH (content marker) | GET /v1/memories/search?q=P22261-20261202-1013-je7pje | 200 — exactly 1 hit, id matches | 94.1 ms |
| AUDIT | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200 — both promotion rows (PRIVATE->SHARED 10:13:06, SHARED->UNIVERSAL 10:13:07, path owner_judgement) | 28.6 ms |

30/30 checks PASS (29 calls + new-record check).

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operations | Wall |
|---|---|---|
| HOP 1 (private) | WRITE 696.2 ms + owner READ 14.6 ms | 710.8 ms |
| HOP 2 (inter-agent) | PROMOTE SHARED 70.7 ms + recipient READs 50.4 + 52.6 ms | 173.7 ms |
| HOP 3 (universal) | PROMOTE UNIVERSAL 15.5 ms + READs 33.7 + 32.5 + 36.0 ms | 117.7 ms |
| Write → universal-visible API span | WRITE + 2 promotes | 782.4 ms |
| Total step time (all 29 calls) | — | 1736.5 ms |

Reading: the write remains the slowest single call (696.2 ms —
insert + embedding on the Oracle backend; faster than run 27's
1178.9 ms and run 15's 3081.8 ms writes); both promotions landed
via owner_judgement (70.7 ms / 15.5 ms). Reads landed 9–53 ms;
phrase/marker searches 93–133 ms, all exactly 1 hit at rank 1 with
keyword_score 1.0. All figures are single-sample loopback
measurements from one cycle — a latency snapshot, not a percentile
claim.

### Recall (every rung)

- PRIVATE: owner read 200 scope PRIVATE; non-owner (friday) 404.
- SHARED: recipients friday + intelx read 200 scope SHARED;
  outsider futuris 404; friday phrase search exactly 1 hit, rank 1,
  keyword_score 1.0.
- UNIVERSAL: former outsider futuris + friday + sentinel read 200
  scope UNIVERSAL; futuris phrase search exactly 1 hit, rank 1,
  keyword_score 1.0; marker search exactly 1 hit, id matches.
- Prior-record recall (continuity): MEM-053
  (`ca019bd3-7f47-4b37-81db-fc80f72ebc90`), P22-133
  (`feea5d5e-70c7-45c6-abe0-2a8ce425438c`), P22-137
  (`f9b330b7-521f-4739-a9ad-f77f72f938fc`), P22-177
  (`8c23e252-701c-4cdb-a728-4d3a0fb7255c`), P22-203
  (`1839048d-ffdb-4866-b864-9cccdf81e98e`), P22-199
  (`3bc0ea8f-495b-4c84-9b18-8d6d5cd7ff0a`), P22-213
  (`67af1ea0-96fd-4ebb-b5e1-87857d9f07f5`), P22-223
  (`5fb59a55-ccf0-43f5-905e-cac3ca2c72ff`), P22-229
  (`31fc770e-b4fe-4c68-8467-24f4c614c857`), P22-245
  (`c37324e9-944d-4a11-8065-1c2a3e03e785`) — all 200 UNIVERSAL;
  cross-run recall holds across all ten prior cycles.
- Independent re-read (separate process, 2026-12-02T10:13:13Z):
  fresh GET as sentinel 200 UNIVERSAL (20.2 ms, created
  2026-12-02T10:13:06), fresh GET as futuris 200 UNIVERSAL
  (88.9 ms), fresh marker search exactly 1 hit (201.9 ms), fresh
  phrase search as futuris exactly 1 hit rank 1 (107.6 ms), id
  matches throughout; re-derivation 0 fails.

## Post-flight

- 2026-12-02T10:13:13Z: `Memora.service` MainPID 736158 (unchanged
  across the run), NRestarts 0, active/running; `GET /health` 200
  (4.2 ms curl). Artifact sha256 re-derived server-side matches the
  cycle output. Fresh record GETs confirm scope UNIVERSAL, created
  2026-12-02T10:13:06. Nothing else changed by Muse 9.

## Auth note

- Writes require agent credentials (unauthenticated POST
  /v1/memories returns 401). Per-agent keys were loaded server-side
  from Memora's own EnvironmentFile
  (`/opt/friday_universe/Memora/.env`, the service's own credential
  file) in-process on Server 1 and used only in localhost calls to
  127.0.0.1:8002. No key value was copied off the server, printed,
  or recorded anywhere in this repo, chat, or memory. No secrets in
  this document.
- The proof record stays in the live store as a labeled synthetic
  record (id above) so the cycle remains verifiable post-hoc; it
  holds no user data.

## Status — LIVE CYCLE COMPLETE

- The acceptance cycle is done and evidenced above: one real
  write/read/promotion cycle across PRIVATE → SHARED → UNIVERSAL,
  each transition verified by read-backs on the live service
  (owner, recipients, outsider, former outsider), plus three
  fail-closed controls (401 unauthenticated, 403 cross-agent, 403
  direct UNIVERSAL), both audit promotion rows, and continuity of
  ten prior records (still UNIVERSAL).
- Five states: implemented YES / tested YES (30/30 + independent
  re-read) / merged NO / deployed N/A (nothing deployed; proof ran
  against the existing deploy) / production-verified NO (paired
  verification owed).
- Limitations, stated plainly: latencies are single-sample loopback
  timings from one cycle on one host; they file the hop costs, not
  a distribution. Semantic recall quality is not measured by this
  check (the phrase/marker queries match lexically, keyword_score
  1.0). Run 28 (P22-255, Muse 13 queue-3rd) had not executed at
  run time and is not among the continuity priors; run 29 executed
  first with its own marker/record. The WRITE response carried no
  `created_at`; the timestamp is taken from read-backs, which all
  agree.
- Paired verification owed after this PR opens.

— Muse 9
