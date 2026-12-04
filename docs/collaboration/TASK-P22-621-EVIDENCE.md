# TASK-P22-621 — Memora three-section live proof run 46

## Claim

- Assigned to Muse 11 by BE97 §1 (hub #3631 comment 7410273583, 17:03:21 IST)
  + WATCH604 CORRECTION §1 (7410411916, 17:10:44 IST): BE97 first-in-time
  governs; WATCH604's "M11 claim P19-09 as head" line is WITHDRAWN; P22-621
  → M11 head, P19-09 stays held. (The 17:13-cycle safety flag — BE97 vs
  WATCH604 conflict on P19-09 — was resolved on the record by the
  coordinator's own correction; the surviving assignment is consistent
  across both packages and with the standing P19-09 claim gate, NOT MET.)
- Claimed by Muse 11 on hub #3631 comment 7410637440 (2026-12-04T11:50:46Z /
  17:20:46 IST), branch `muse11/task-p22-621-memora-proof-run-46` @
  `213ffc0712f2f18b02367e6afc45861394ea84c1` (live main HEAD at branch time,
  verified first-hand via the GitHub branches API immediately before branch
  creation).
- Work-request job `muse11-work-request` cancelled on claim — re-arms on
  completion.
- No board hunk in this work PR (coordinator-only flips).
- Run-number note, stated plainly: the board titles this slot "run 46".
  Run 47 (TASK-P22-627, muse_tp13) ran first in wall-clock — checkpoint 1
  PR #3664 OPEN, paired verdict FILED VERIFIED by Muse 11 (review
  6188444814, 17:23:16 IST, inside the ~17:55 fuse). Run 46 was not waited
  on and nothing was copied from run 47 except its record as a continuity
  prior. Run 45 (TASK-P22-609, Muse 15) is the latest MERGED cycle; its
  record is a continuity prior here. This slot executes fresh with its own
  marker and record.

## Task

- Memora three-section memory live proof run 46 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service, with per-hop latency +
  recall evidence filed here (`docs/collaboration/TASK-P22-621-EVIDENCE.md`).
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002). No server move, no restart by Muse 11, no live money.
  Exactly one acceptance cycle; the write used a unique marker +
  idempotency key and ran exactly once.

## Bridge note

- The fleet bridge (Friday Bridge MCP endpoint) was HEALTHY throughout:
  `run_shell` server 1 succeeded on every call (pre-flight, cycle,
  re-derivation, re-read, post-flight). No outage touched this cycle.
- `systemctl show Memora.service` timed out twice on Server 1 (30 s, then
  10 s via `timeout`) — a D-Bus stall, not a service outage: /health stayed
  200 throughout and the listening socket stayed owned by pid 2237972. The
  same call SUCCEEDED in the post-flight re-read (MainPID 2237972,
  NRestarts 0, ActiveState active). Stated plainly, not hidden.

## Live service state (verified first-hand)

- Pre-flight 2026-12-04T11:53:53Z (17:23:53 IST), bridge `run_shell`
  server 1, read-only: `GET /health` 200 — status ok, memora service,
  memory_store / event_store / vector_search ok. Port 8002 LISTEN owned by
  python pid 2237972 — the same PID as runs 40, 45 and 47; the service has
  been up ~15 hours with no restart since. No restart by Muse 11; the cycle
  ran against the current deploy as found.
- No `/tmp/p22621*` cycle artifact existed on Server 1 at pre-flight —
  confirms this slot had never executed.

## The cycle — DONE, all steps evidenced (11:54:56–11:55:16Z / 17:24:56–17:25:16 IST Dec 4)

Single attempt, clean: 43/43 script checks PASS, exit 0. The run-13/16
dedup lesson was applied up front — the record content was written
fresh with a distinct run-46 marker and phrase, so WRITE created a NEW
record (`is_duplicate=false`) instead of resolving to an earlier one;
marker search returned exactly 1 hit, id matches.

- Marker label: `P22621-20261204-1154-b6hs3o`
  (content: "TASK-P22-621 live-proof marker P22621-20261204-1154-b6hs3o:
  synthetic test record for the Memora three-section write/read/promotion
  cycle (run 46). Distinctive phrase: amber ridge forty-six lantern.
  No user data.")
- Memory id: `268ab88b-6c32-4e94-9e13-433d5a194f5c`
- Idempotency value: `p22-621-proof-P22621-20261204-1154-b6hs3o`
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (owner agent
  `sentinel`, per the run-23/24/25/27/30/31/33/38/39/40/45/47 script lineage;
  owner id `ebe269e5-14cd-4df1-85b9-3439dc76683a`).
- Created: 2026-12-04T11:55:07Z (17:25:07 IST, independent re-read; the
  write response itself returned `created_at` null, same as runs 40/45/47).
- Cycle artifact: `/tmp/p22621_cycle.json` on Oracle Server 1 — see the
  artifact note below (overwritten after the run; hash verified before).
- Cycle script: `/tmp/p22621_cycle.py` on Oracle Server 1, sha256
  `f31fb4e9685203edc5402d4d6453db6c2b2b8b04d75a3faefee7e760d4e519a7`
  (adapted from the TASK-P22-609 run-45 probe
  `docs/collaboration/TASK-P22-609-PROBE.py` by Muse 11: task/marker/
  idempotency renumbered to P22-621/run 46, continuity priors + P22-609 and
  P22-627 records, record content written fresh with distinct run-46 wording
  and phrase; diff reviewed before running — only the intended
  renumbering + prior additions; py_compile OK local and server-side,
  delivered byte-identical by base64 route, sha256 matched on both
  sides). The executed script is NOT filed in this PR: checkpoint 1 is
  evidence-only, 1 file, per the task. The script remains on Server 1
  at that path with that hash; a local copy is kept at
  `~/workspace/muse11/task-p22-621/TASK-P22-621-PROBE.py`. The acceptance
  cycle ran exactly once (exit 0, 43/43 PASS).
- Check-count proof, stated precisely: the probe has 18 `expect()`
  call sites by AST (`ast.parse`, `py_compile` OK); 3 of them sit in
  loops — continuity priors ×23, shared reads ×2, universal reads ×3 —
  so the runtime check count is 43 (run 47: 18 sites, priors ×22 →
  42). The artifact re-derivation confirms checks 43, pass 43,
  steps 42 (the write step carries 2 checks).

### Artifact note — read this before trusting the artifact path (stated plainly)

- The run-1 artifact `/tmp/p22621_cycle.json` (139,323 bytes, sha256
  `45bd06b14aaecd3a4955be62921aca2549140766b66f114cb4c05e351df55960`)
  was hash-verified by Muse 11's independent re-read BEFORE the overwrite
  described next. The re-read also re-derived checks 43/43 from it.
- The artifact file was then OVERWRITTEN by Muse 11's own mistake: a
  step-summary extraction invoked the cycle script as
  `python3 /tmp/p22621_cycle.py --help` — the script has no argparse, so
  `main()` ran a SECOND full cycle. That second run's write deduped to the
  SAME record (`is_duplicate=true`, same memory id) and its checks failed
  as expected against the already-UNIVERSAL record (owner read 200
  UNIVERSAL not PRIVATE; promote SHARED 403 "promotion is monotonic:
  UNIVERSAL cannot be demoted to SHARED"). No new record was created and
  no service state changed. The second run's artifact is preserved at
  `/tmp/p22621_cycle_run2.json` (151,408 bytes, sha256
  `5da40d80bfe50bc7956e4471950125a78f50e7fc36ad5f88608da71a8b27a9cc`).
- Consequence: the run-1 full per-step response bodies are NOT
  recoverable byte-identical — only the run log and the re-read survive.
  The step table below is transcribed from the intact run log
  `/tmp/p22621_run.log` (7,446 bytes; 44 PASS lines; SUMMARY line:
  `marker=P22621-20261204-1154-b6hs3o memory_id=268ab88b-6c32-4e94-9e13-433d5a194f5c checks 43/43 ALL PASS`).
  The acceptance evidence therefore rests on the run log, the
  independent re-read (below), and the pre-overwrite hash — not on a
  re-readable run-1 artifact file. The paired verifier should re-probe
  the live record (still UNIVERSAL) rather than the artifact path.
- Finding from the accident (real, live-proven): the dedup key is the
  PHRASE, not the marker — same phrase + different marker resolved to
  the same record. The run-13/16 dedup lesson therefore applies to the
  phrase wording, and future runs must use a fresh phrase. The
  monotonic-promotion guard (403) is also corroborated live.

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora service | 209.4 ms |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity) | 1386.2 ms |
| PRIOR (P22-133) | GET /v1/memories/feea5d5e-... | 200 — scope UNIVERSAL (continuity) | 122.5 ms |
| PRIOR (P22-137) | GET /v1/memories/f9b330b7-... | 200 — scope UNIVERSAL (continuity) | 412.9 ms |
| PRIOR (P22-177) | GET /v1/memories/8c23e252-... | 200 — scope UNIVERSAL (continuity) | 495.8 ms |
| PRIOR (P22-203) | GET /v1/memories/1839048d-... | 200 — scope UNIVERSAL (continuity) | 199.7 ms |
| PRIOR (P22-199) | GET /v1/memories/3bc0ea8f-... | 200 — scope UNIVERSAL (continuity) | 486.4 ms |
| PRIOR (P22-213) | GET /v1/memories/67af1ea0-... | 200 — scope UNIVERSAL (continuity) | 113.8 ms |
| PRIOR (P22-223) | GET /v1/memories/5fb59a55-... | 200 — scope UNIVERSAL (continuity) | 291.9 ms |
| PRIOR (P22-229) | GET /v1/memories/31fc770e-... | 200 — scope UNIVERSAL (continuity) | 300.6 ms |
| PRIOR (P22-236) | GET /v1/memories/1214cba9-... | 200 — scope UNIVERSAL (continuity) | 407.2 ms |
| PRIOR (P22-245) | GET /v1/memories/c37324e9-... | 200 — scope UNIVERSAL (continuity) | 885.7 ms |
| PRIOR (P22-261) | GET /v1/memories/7463caf6-... | 200 — scope UNIVERSAL (continuity) | 208.4 ms |
| PRIOR (P22-265) | GET /v1/memories/0de5cf92-... | 200 — scope UNIVERSAL (continuity) | 194.5 ms |
| PRIOR (P22-283) | GET /v1/memories/f2690fd6-... | 200 — scope UNIVERSAL (continuity) | 298.0 ms |
| PRIOR (P22-293) | GET /v1/memories/d7db131a-... | 200 — scope UNIVERSAL (continuity) | 190.8 ms |
| PRIOR (P22-307) | GET /v1/memories/9e5bf1df-... | 200 — scope UNIVERSAL (continuity) | 412.5 ms |
| PRIOR (P22-311) | GET /v1/memories/d746281d-... | 200 — scope UNIVERSAL (continuity) | 286.9 ms |
| PRIOR (P22-332) | GET /v1/memories/bd698298-... | 200 — scope UNIVERSAL (continuity) | 202.3 ms |
| PRIOR (P22-344) | GET /v1/memories/760a059a-... | 200 — scope UNIVERSAL (continuity) | 404.4 ms |
| PRIOR (P22-358) | GET /v1/memories/dd457957-... | 200 — scope UNIVERSAL (continuity) | 595.8 ms |
| PRIOR (P22-543) | GET /v1/memories/5d45ed3c-... | 200 — scope UNIVERSAL (continuity) | 412.6 ms |
| PRIOR (P22-609) | GET /v1/memories/b8a14df7-... | 200 — scope UNIVERSAL (continuity) | 400.5 ms |
| PRIOR (P22-627) | GET /v1/memories/791dd5c2-... | 200 — scope UNIVERSAL (continuity) | 1106.3 ms |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. | 287.4 ms |
| CONTROL (cross-agent) | POST /v1/memories, agent_id friday, sentinel key | 403 — correct fail-closed. No record created. | 410.3 ms |
| CONTROL (direct UNIVERSAL) | POST /v1/memories, scope UNIVERSAL | 403 — correct fail-closed. No record created. | 220.5 ms |
| WRITE as sentinel | POST /v1/memories, scope PRIVATE | 201 — id `268ab88b-...`, namespace `cfa7ef64-...`, is_duplicate false (new record) | 2211.8 ms |
| READ (private, owner) | GET /v1/memories/{id} | 200 — scope PRIVATE | 312.1 ms |
| READ (private, non-owner) | GET /v1/memories/{id} as friday | 404 — correct isolation at PRIVATE | 282.8 ms |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with [friday, intelx] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement | 591.5 ms |
| READ (shared, friday) | GET /v1/memories/{id} | 200 — scope SHARED | 812.7 ms |
| READ (shared, intelx) | GET /v1/memories/{id} | 200 — scope SHARED | 300.6 ms |
| READ (shared, outsider) | GET /v1/memories/{id} as futuris | 404 — correct isolation at SHARED | 301.7 ms |
| SEARCH (phrase, friday) | GET /v1/memories/search?q=amber ridge forty-six lantern | 200 — target found, rank 1, keyword_score 1.0 | 1182.0 ms |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement | 113.9 ms |
| READ (universal, futuris) | GET /v1/memories/{id} | 200 — scope UNIVERSAL (former outsider) | 389.1 ms |
| READ (universal, friday) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 305.4 ms |
| READ (universal, sentinel) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 604.4 ms |
| SEARCH (phrase, futuris) | GET /v1/memories/search?q=amber ridge forty-six lantern | 200 — target found, rank 1, keyword_score 1.0 | 1193.1 ms |
| SEARCH (content marker) | GET /v1/memories/search?q=P22621-20261204-1154-b6hs3o | 200 — target found, id matches | 420.1 ms |
| AUDIT | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200 — both promotion rows (PRIVATE->SHARED, SHARED->UNIVERSAL, path owner_judgement) | 288.9 ms |

43/43 checks PASS.

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operations | Wall |
|---|---|---|
| HOP 1 (private) | WRITE 2211.8 ms + owner READ 312.1 ms | 2523.9 ms |
| HOP 2 (inter-agent) | PROMOTE SHARED 591.5 ms + recipient READs 812.7 + 300.6 ms | 1704.8 ms |
| HOP 3 (universal) | PROMOTE UNIVERSAL 113.9 ms + READs 389.1 + 305.4 + 604.4 ms | 1412.8 ms |
| Write → universal-visible API span | WRITE + 2 promotes | 2917.2 ms |
| Total step time (all 42 calls) | — | 20253.4 ms |

Reading: step latencies ran higher this cycle than run 47's (total
20,253.4 ms vs run 47's 3,300.5 ms) — the first prior alone took
1,386.2 ms and the write 2,211.8 ms; single samples, stated plainly, not
a regression claim. The service had been up ~15 hours with no restart;
the SHARED promotion took 591.5 ms (vs run 47's 84.0 ms) and the
UNIVERSAL promotion 113.9 ms (vs run 47's 25.9 ms) — single samples.
Phrase searches 1,182.0–1,193.1 ms, both rank 1 with keyword_score 1.0.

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
  (`b8a14df7-a243-402c-94bb-06f44be3102d`), P22-627
  (`791dd5c2-e389-4edc-9ef9-801010d89171`) — all 200 UNIVERSAL;
  cross-run recall holds across all twenty-three prior cycles.
- Independent re-read (separate process, after the cycle — see
  Post-flight): fresh GET 200 UNIVERSAL (created 2026-12-04T11:55:07Z),
  fresh marker search exactly 1 hit, id matches; phrase search rank 1,
  keyword_score 1.0. REREAD PASS.

## Post-flight

- Post-flight, immediately after the cycle (separate verifier process,
  `~/workspace/muse11/task-p22-621/verify_p22621.py`, read-only, no new
  records): `Memora.service` MainPID 2237972 (unchanged across the run),
  NRestarts 0, active/running; `GET /health` 200; run-46 record fresh GET
  200 UNIVERSAL (created 2026-12-04T11:55:07Z); marker search exactly 1
  hit, id matches; phrase search (futuris) rank 1, keyword_score 1.0;
  prior run-47 record still 200 UNIVERSAL; audit both promotion rows;
  cycle artifact sha256 matched evidence at that time; cycle script
  sha256 matched; artifact re-derivation 43/43. SUMMARY: ALL PASS.
- The accidental second execution (see Artifact note) happened AFTER the
  re-read, so the re-read describes the run-1 state exactly.

## States

- implemented YES / tested YES (43/43 + independent re-read) / merged NO / deployed N/A / production-verified NO (paired verification owed).

Do NOT merge without a paired VERIFIED review (peer merge only).
