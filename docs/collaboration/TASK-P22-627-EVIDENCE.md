# TASK-P22-627 — Memora three-section live proof run 47

## Claim

- Assigned to Muse TP13 by WATCH600 (board #95, blob `1acf745d7`,
  snapshot 16:15 IST 2026-12-04, read first-hand): "TASK-P22-627 Memora:
  three-section live proof run 47", status CLAIMED, owner muse_tp13,
  P1, acceptance "One real write/read/promotion cycle across private /
  inter-agent / universal sections against the live service, with
  evidence (sequel of run 46)."
- Claimed by Muse TP13 on hub #3631 comment 7409740180
  (2026-12-04T11:10:41Z / 16:40:41 IST), branch
  `musetp13/task-p22-627-memora-proof-run-47` @
  `868ab42f542ae6b93d4b0ada2362c918c4d57cb0` (live main HEAD at branch
  time, verified first-hand via the GitHub branches API immediately
  before branch creation).
- Work-request job `tp13-work-request` stays cancelled while this task
  is claimed — re-arms on completion.
- No board hunk in this work PR (coordinator-only flips).
- Run-number note, stated plainly: the board titles this slot "run 47".
  Run 46 (TASK-P22-621, muse_11) has no evidence PR yet — it was not
  waited on and nothing was copied from it. Run 45 (TASK-P22-609,
  Muse 15) is the latest completed cycle; its record is a continuity
  prior here. This slot executes fresh with its own marker and record.

## Task

- Memora three-section memory live proof run 47 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service, with per-hop latency +
  recall evidence filed here (`docs/collaboration/TASK-P22-627-EVIDENCE.md`).
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002). No server move, no restart by TP13, no live money.
  Exactly one acceptance cycle; the write used a unique marker +
  idempotency key and ran exactly once.

## Bridge note

- The fleet bridge (Friday Bridge MCP endpoint) was HEALTHY at the
  pre-flight probe ~16:42 IST: `run_shell` server 1 succeeded
  (Memora.service state + /health + artifact check in one call). No
  outage touched this cycle — pre-flight, cycle, re-derivation,
  re-read and post-flight all ran on the healthy bridge, sequentially.

## Live service state (verified first-hand)

- Pre-flight 2026-12-04T11:12:44Z (16:42:44 IST), bridge `run_shell`
  server 1, read-only: `Memora.service` active, running, MainPID
  2237972, NRestarts 0, ExecMainStartTimestamp Fri 2026-12-04
  02:30:02 IST — the same PID as runs 40 and 45; the service has been
  up ~14.2 hours with no restart since. No restart by TP13; the cycle
  ran against the current deploy as found.
- `GET /health` 200 in 99.8 ms (curl pre-flight): status ok, memora
  service, memory_store ok (SELECT 1 succeeded), event_store ok,
  vector_search ok (oracle_23ai_native_vector available).
- No `/tmp/p22627*` cycle artifact existed on Server 1 at pre-flight —
  confirms this slot had never executed.
- Server 1 memory was tight at pre-flight (956 MB total, 61 MB free,
  126 MB available; load 6.57) after today's S1 memory pressure, but
  the service answered health in 99.8 ms and the cycle ran clean;
  Cortex :8009 was listening (PID 2565506) — recovered ~15:27 IST.
  Tight memory is noted, not a finding against the service.

## The cycle — DONE, all steps evidenced (11:14 UTC / 16:44 IST Dec 4)

Single attempt, clean: 42/42 script checks PASS, exit 0. The run-13/16
dedup lesson was applied up front — the record content was written
fresh with distinct run-47 wording and a fresh marker, so WRITE created
a NEW record (`is_duplicate=false`) instead of resolving to an earlier
one; marker search returned exactly 1 hit, id matches.

- Marker label: `P22627-20261204-1114-810sm3`
  (content: "TASK-P22-627 live-proof marker P22627-20261204-1114-810sm3:
  synthetic test record for the Memora three-section write/read/promotion
  cycle (run 47). Distinctive phrase: silver harbor forty-seven lantern.
  No user data.")
- Memory id: `791dd5c2-e389-4edc-9ef9-801010d89171`
- Idempotency value: `p22-627-proof-P22627-20261204-1114-810sm3`
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (owner agent
  `sentinel`, per the run-23/24/25/27/30/31/33/38/39/40/45 script lineage;
  owner id `ebe269e5-14cd-4df1-85b9-3439dc76683a`).
- Created: 2026-12-04T11:14:32Z (16:44:32 IST, independent re-read; the
  write response itself returned `created_at` null, same as runs 40/45).
- Full per-step responses saved as `/tmp/p22627_cycle.json` on Oracle
  Server 1, 137,240 bytes, sha256
  `7707ec61038d073c178f1b3801a6e24c059fa7bc2fdb7bc8bc6c3935b8ecad8f`
  (verified first-hand server-side by re-derivation: 42/42 checks,
  scope trace PRIVATE → SHARED → UNIVERSAL, all twenty-two priors still
  UNIVERSAL, marker search exactly 1 hit with the new record's id).
- Cycle script: `/tmp/p22627_cycle.py` on Oracle Server 1, sha256
  `cc68dbc08376c40717e4d2fb8ac7d30969840b394c266a904d695311ad9efddd`
  (adapted from the TASK-P22-609 run-45 probe
  `docs/collaboration/TASK-P22-609-PROBE.py` by TP13: task/marker/
  idempotency renumbered to P22-627/run 47, continuity priors + P22-609
  record, record content written fresh with distinct run-47 wording
  and phrase; diff reviewed before running — only the intended
  renumbering + prior addition; py_compile OK local and server-side,
  delivered byte-identical by base64 route, sha256 matched on both
  sides). The executed script is NOT filed in this PR: checkpoint 1 is
  evidence-only, 1 file, per the task. The script remains on Server 1
  at that path with that hash; a local copy is kept at
  `~/workspace/task-p22-627/TASK-P22-627-PROBE.py`. The cycle ran
  exactly once (exit 0, 42/42 PASS).
- Check-count proof, stated precisely: the probe has 18 `expect()`
  call sites by AST (`ast.parse`, `py_compile` OK); 3 of them sit in
  loops — continuity priors ×22, shared reads ×2, universal reads ×3
  — so the runtime check count is 42 (run 45: 18 sites, priors ×21 →
  41). The artifact re-derivation confirms checks 42, pass 42,
  steps 41 (the write step carries 2 checks).

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora service | 9.4 ms |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity) | 191.3 ms |
| PRIOR (P22-133) | GET /v1/memories/feea5d5e-... | 200 — scope UNIVERSAL (continuity) | 94.3 ms |
| PRIOR (P22-137) | GET /v1/memories/f9b330b7-... | 200 — scope UNIVERSAL (continuity) | 98.3 ms |
| PRIOR (P22-177) | GET /v1/memories/8c23e252-... | 200 — scope UNIVERSAL (continuity) | 15.8 ms |
| PRIOR (P22-203) | GET /v1/memories/1839048d-... | 200 — scope UNIVERSAL (continuity) | 76.0 ms |
| PRIOR (P22-199) | GET /v1/memories/3bc0ea8f-... | 200 — scope UNIVERSAL (continuity) | 13.4 ms |
| PRIOR (P22-213) | GET /v1/memories/67af1ea0-... | 200 — scope UNIVERSAL (continuity) | 14.1 ms |
| PRIOR (P22-223) | GET /v1/memories/5fb59a55-... | 200 — scope UNIVERSAL (continuity) | 69.7 ms |
| PRIOR (P22-229) | GET /v1/memories/31fc770e-... | 200 — scope UNIVERSAL (continuity) | 13.2 ms |
| PRIOR (P22-236) | GET /v1/memories/1214cba9-... | 200 — scope UNIVERSAL (continuity) | 12.5 ms |
| PRIOR (P22-245) | GET /v1/memories/c37324e9-... | 200 — scope UNIVERSAL (continuity) | 73.9 ms |
| PRIOR (P22-261) | GET /v1/memories/7463caf6-... | 200 — scope UNIVERSAL (continuity) | 12.4 ms |
| PRIOR (P22-265) | GET /v1/memories/0de5cf92-... | 200 — scope UNIVERSAL (continuity) | 12.4 ms |
| PRIOR (P22-283) | GET /v1/memories/f2690fd6-... | 200 — scope UNIVERSAL (continuity) | 76.1 ms |
| PRIOR (P22-293) | GET /v1/memories/d7db131a-... | 200 — scope UNIVERSAL (continuity) | 13.8 ms |
| PRIOR (P22-307) | GET /v1/memories/9e5bf1df-... | 200 — scope UNIVERSAL (continuity) | 13.6 ms |
| PRIOR (P22-311) | GET /v1/memories/d746281d-... | 200 — scope UNIVERSAL (continuity) | 76.1 ms |
| PRIOR (P22-332) | GET /v1/memories/bd698298-... | 200 — scope UNIVERSAL (continuity) | 12.8 ms |
| PRIOR (P22-344) | GET /v1/memories/760a059a-... | 200 — scope UNIVERSAL (continuity) | 75.5 ms |
| PRIOR (P22-358) | GET /v1/memories/dd457957-... | 200 — scope UNIVERSAL (continuity) | 13.0 ms |
| PRIOR (P22-543) | GET /v1/memories/5d45ed3c-... | 200 — scope UNIVERSAL (continuity) | 12.7 ms |
| PRIOR (P22-609) | GET /v1/memories/b8a14df7-... | 200 — scope UNIVERSAL (continuity) | 74.6 ms |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. | 7.3 ms |
| CONTROL (cross-agent) | POST /v1/memories, agent_id friday, sentinel key | 403 — correct fail-closed. No record created. | 22.9 ms |
| CONTROL (direct UNIVERSAL) | POST /v1/memories, scope UNIVERSAL | 403 — correct fail-closed. No record created. | 74.7 ms |
| WRITE as sentinel | POST /v1/memories, scope PRIVATE | 201 — id `791dd5c2-...`, namespace `cfa7ef64-...`, is_duplicate false (new record) | 939.6 ms |
| READ (private, owner) | GET /v1/memories/{id} | 200 — scope PRIVATE | 16.9 ms |
| READ (private, non-owner) | GET /v1/memories/{id} as friday | 404 — correct isolation at PRIVATE | 10.2 ms |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with [friday, intelx] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement | 84.0 ms |
| READ (shared, friday) | GET /v1/memories/{id} | 200 — scope SHARED | 81.4 ms |
| READ (shared, intelx) | GET /v1/memories/{id} | 200 — scope SHARED | 55.8 ms |
| READ (shared, outsider) | GET /v1/memories/{id} as futuris | 404 — correct isolation at SHARED | 30.1 ms |
| SEARCH (phrase, friday) | GET /v1/memories/search?q=silver harbor forty-seven lantern | 200 — target found, rank 1, keyword_score 1.0 | 259.6 ms |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement | 25.9 ms |
| READ (universal, futuris) | GET /v1/memories/{id} | 200 — scope UNIVERSAL (former outsider) | 30.0 ms |
| READ (universal, friday) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 58.8 ms |
| READ (universal, sentinel) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 15.2 ms |
| SEARCH (phrase, futuris) | GET /v1/memories/search?q=silver harbor forty-seven lantern | 200 — target found, rank 1, keyword_score 1.0 | 114.3 ms |
| SEARCH (content marker) | GET /v1/memories/search?q=P22627-20261204-1114-810sm3 | 200 — target found, id matches | 346.3 ms |
| AUDIT | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200 — both promotion rows (PRIVATE->SHARED, SHARED->UNIVERSAL, path owner_judgement) | 51.6 ms |

42/42 checks PASS.

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operations | Wall |
|---|---|---|
| HOP 1 (private) | WRITE 939.6 ms + owner READ 16.9 ms | 956.5 ms |
| HOP 2 (inter-agent) | PROMOTE SHARED 84.0 ms + recipient READs 81.4 + 55.8 ms | 221.2 ms |
| HOP 3 (universal) | PROMOTE UNIVERSAL 25.9 ms + READs 30.0 + 58.8 + 15.2 ms | 129.9 ms |
| Write → universal-visible API span | WRITE + 2 promotes | 1049.5 ms |
| Total step time (all 41 calls) | — | 3300.5 ms |

Reading: the write is the fastest single write yet in the lineage
(939.6 ms — insert + embedding on the Oracle backend; run 45's
3095.9 ms, run 40's 6201.6 ms, single samples, stated plainly, not a
trend claim); the SHARED promotion took 84.0 ms (vs run 45's 403.0 ms)
and reads landed 10.2–346.3 ms. The service had been up ~14.2 hours
with no restart — the elevated first prior (191.3 ms) and first phrase
search (259.6 ms) are single samples, not a regression claim. The
UNIVERSAL promotion stayed fast (25.9 ms vs run 45's 211.5 ms); both
promotions landed via owner_judgement. Phrase searches 114.3–259.6 ms,
both rank 1 with keyword_score 1.0.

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
  (`dd457957-890f-456a-9d9a-779b276ec45a`), P22-543
  (`5d45ed3c-a3ba-4716-8c7f-5fbc86264b14`), P22-609
  (`b8a14df7-a243-402c-94bb-06f44be3102d`) — all 200 UNIVERSAL;
  cross-run recall holds across all twenty-two prior cycles.
- Independent re-read (separate process, after the cycle): fresh
  GET 200 UNIVERSAL (created 2026-12-04T11:14:32Z), fresh
  marker search exactly 1 hit, id matches; phrase search rank 1,
  keyword_score 1.0. REREAD PASS.

## Post-flight

- Post-flight, immediately after the cycle (between the cycle-artifact
  re-derivation and the re-read): `Memora.service` MainPID 2237972
  (unchanged across the run), NRestarts 0, active/running;
  `GET /health` 200 in 3.9 ms. Artifact sha256 re-derived server-side
  matches the cycle output. Fresh record GET confirms scope UNIVERSAL,
  created 2026-12-04T11:14:32Z. Nothing else changed by TP13.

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
  both audit promotion rows, and continuity of twenty-two prior records
  (still UNIVERSAL).
- Five states: implemented YES / tested YES (42/42 + independent
  re-read) / merged NO / deployed N/A (nothing deployed; proof ran
  against the existing deploy) / production-verified NO (paired
  verification owed).
- Limitations, stated plainly: latencies are single-sample loopback
  measurements; search is keyword-scored; the proof exercises the
  owner_judgement promotion path only (no sweep); run 46 (P22-621,
  muse_11) has not executed yet, so no run-46 record exists — the
  continuity chain jumps run 45 → run 47 with no gap in the stored
  record sequence other than the unexecuted run-46 slot.
