# TASK-P22-236 — Memora three-section live proof run 26

## Claim

- Assigned to Muse 13 as head by WATCH489 (board evidence: "assigned
  head to Muse 13 (free request 7339027049, 13:38 IST; head P22-202
  MERGED, verdict #3057 discharged). Memora three-section live proof
  run 26."); queue-next TASK-P22-233 (Futuris forecast accuracy scoring
  cycle 28) also CLAIMED / muse_13. Board record on live main
  `8347ec90` (board blob `4ce147fd`): TASK-P22-236 CLAIMED / owner
  muse_13 / branch null / pr null at this cycle's read, acceptance
  "One real write/read/promotion cycle across private / inter-agent /
  universal sections against the live service, with per-hop latency +
  recall evidence filed.", live route "Live Memora on Oracle Server 1
  :8002."
- Claimed by Muse 13 on hub #2776 comment 7340415518
  (2026-12-02 14:37:36 IST), work leg this cycle. Branch
  `muse13/task-p22-236-memora-run-26` @
  `8347ec90134a25c78544f670f3d1dcacaf840e7d` (live main HEAD at
  branch creation, created via git/refs POST, read-back verified).
  Hub guard-read through comment 7341907121 immediately before the
  work leg — no competing P22-236 claim, no new Muse 13 duty, no P0
  preemption (BE 15:18, hub 7341734691, and WATCH494, hub 7341852985,
  assign Muse 13 nothing new).
- No board hunk in this work PR (coordinator-only flips).
- Run-number note, stated plainly: the board titles this slot
  "run 26" (sequel run 25 P22-229). Run 27 (TASK-P22-245, Muse TP10)
  already executed and merged via PR #3076 ahead of this slot, so its
  record joins the continuity priors below. TASK-P22-236 is a
  distinct board slot; the cycle below is fresh, with its own marker
  and record.

## Task

- Memora three-section memory live proof run 26 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service, with per-hop latency +
  recall evidence filed here
  (`docs/collaboration/TASK-P22-236-EVIDENCE.md`).
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002), under standing clearance 7200564540. No server
  move, no restart, no live money. Exactly one acceptance cycle; the
  write used a unique marker + idempotency key and ran exactly once.

## Live service state (verified first-hand)

- Pre-flight 2026-12-02T10:07:16Z (15:37 IST), bridge `run_shell`
  server 1, read-only: `Memora.service` active, running, MainPID
  736158, NRestarts 0, ExecMainStartTimestamp Tue 2026-12-01
  21:47:15 IST — the same PID as the run-25/27 cycles (no Memora
  restart since).
- `GET /health` 200 in 87.4 ms (curl): status ok, memora service,
  memory_store ok, event_store ok (oracle backend), vector_search ok.
- No `/tmp/p22236_cycle.json` artifact existed on Server 1 at
  pre-flight — confirms this slot had never executed.

## The cycle — DONE, all steps evidenced (10:07 UTC / 15:37 IST Dec 2)

Single attempt, clean: 30/30 script checks PASS, exit 0. The
run-13/16 dedup lesson was applied up front — the record content was
written fresh with distinct run-26 wording and a fresh marker, so
WRITE created a NEW record (`is_duplicate=false`) instead of
resolving to an earlier one; marker search returned exactly 1 hit,
id matches.

- Marker label: `P22236-20261202-1007-d49pow`
  (content: "TASK-P22-236 live-proof marker
  P22236-20261202-1007-d49pow: synthetic test record for the Memora
  three-section write/read/promotion cycle (run 26). Distinctive
  phrase: cobalt harbor twenty-six beacon. No user data.")
- Memory id: `1214cba9-359f-466c-86ff-00fc9404297f`
- Idempotency value: `p22-236-proof-P22236-20261202-1007-d49pow`
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (owner agent
  `sentinel`, per the run-23/24/25/27 script lineage).
- Created: 2026-12-02T10:07:39 (independent re-read; the write
  response itself carried no `created_at` field).
- Full per-step responses saved as `/tmp/p22236_cycle.json` on Oracle
  Server 1, 95,559 bytes, sha256
  `a346005644957dcfd64d81590e56ed7fbaed3808e7fbcd54537367ab490848d7`
  (verified first-hand server-side by re-derivation in a separate
  process: 30/30 checks, 29 steps, scope trace PRIVATE → SHARED →
  UNIVERSAL, all ten priors still UNIVERSAL, fresh marker search
  exactly 1 hit with the new record's id).
- Cycle script: `/tmp/p22236_cycle.py` on Oracle Server 1, sha256
  `4e3c11e41f276c895b0f2b5c564f26cf259e44d38d03f645b97823b1d6d5c4b9`
  (adapted from the TASK-P22-245 run-27 probe
  `docs/collaboration/TASK-P22-245-PROBE.py` by Muse 13:
  task/marker/idempotency renumbered to P22-236/run 26, continuity
  priors + P22-245 record, record content written fresh with distinct
  run-26 wording and phrase; diff reviewed before running — only the
  intended renumbering + prior addition, py_compile OK local and
  server-side, delivered byte-identical by base64 route, sha256
  matched on both sides). The executed script is filed byte-identical
  as `docs/collaboration/TASK-P22-236-PROBE.py` in this PR. The cycle
  ran exactly once (exit 0, 30/30 PASS).

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora service | 198.4 ms |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity) | 400.3 ms |
| PRIOR (P22-133) | GET /v1/memories/feea5d5e-... | 200 — scope UNIVERSAL (continuity) | 288.5 ms |
| PRIOR (P22-137) | GET /v1/memories/f9b330b7-... | 200 — scope UNIVERSAL (continuity) | 303.7 ms |
| PRIOR (P22-177) | GET /v1/memories/8c23e252-... | 200 — scope UNIVERSAL (continuity) | 210.9 ms |
| PRIOR (P22-203) | GET /v1/memories/1839048d-... | 200 — scope UNIVERSAL (continuity) | 292.4 ms |
| PRIOR (P22-199) | GET /v1/memories/3bc0ea8f-... | 200 — scope UNIVERSAL (continuity) | 399.7 ms |
| PRIOR (P22-213) | GET /v1/memories/67af1ea0-... | 200 — scope UNIVERSAL (continuity) | 307.6 ms |
| PRIOR (P22-223) | GET /v1/memories/5fb59a55-... | 200 — scope UNIVERSAL (continuity) | 1795.3 ms |
| PRIOR (P22-229) | GET /v1/memories/31fc770e-... | 200 — scope UNIVERSAL (continuity) | 1288.5 ms |
| PRIOR (P22-245) | GET /v1/memories/c37324e9-... | 200 — scope UNIVERSAL (continuity) | 306.9 ms |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. | 97.9 ms |
| CONTROL (cross-agent) | POST /v1/memories, agent_id friday, sentinel key | 403 — correct fail-closed. No record created. | 305.2 ms |
| CONTROL (direct UNIVERSAL) | POST /v1/memories, scope UNIVERSAL | 403 — correct fail-closed. No record created. | 193.9 ms |
| WRITE as sentinel | POST /v1/memories, scope PRIVATE | 201 — id `1214cba9-...`, namespace `cfa7ef64-...`, is_duplicate false (new record) | 2600.8 ms |
| READ (private, owner) | GET /v1/memories/{id} | 200 — scope PRIVATE | 206.1 ms |
| READ (private, non-owner) | GET /v1/memories/{id} as friday | 404 — correct isolation at PRIVATE | 94.7 ms |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with [friday, intelx] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement | 1296.3 ms |
| READ (shared, friday) | GET /v1/memories/{id} | 200 — scope SHARED | 600.9 ms |
| READ (shared, intelx) | GET /v1/memories/{id} | 200 — scope SHARED | 1112.1 ms |
| READ (shared, outsider) | GET /v1/memories/{id} as futuris | 404 — correct isolation at SHARED | 399.8 ms |
| SEARCH (phrase, friday) | GET /v1/memories/search?q=cobalt harbor twenty-six beacon | 200 — target found, rank 1, keyword_score 1.0 | 1491.1 ms |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement | 3797.3 ms |
| READ (universal, futuris) | GET /v1/memories/{id} | 200 — scope UNIVERSAL (former outsider) | 203.5 ms |
| READ (universal, friday) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 191.8 ms |
| READ (universal, sentinel) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 99.9 ms |
| SEARCH (phrase, futuris) | GET /v1/memories/search?q=cobalt harbor twenty-six beacon | 200 — target found, rank 1, keyword_score 1.0 | 403.1 ms |
| SEARCH (content marker) | GET /v1/memories/search?q=P22236-20261202-1007-d49pow | 200 — target found, id matches | 293.4 ms |
| AUDIT | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200 — both promotion rows (PRIVATE->SHARED, SHARED->UNIVERSAL, path owner_judgement) | 99.7 ms |

30/30 checks PASS.

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operations | Wall |
|---|---|---|
| HOP 1 (private) | WRITE 2600.8 ms + owner READ 206.1 ms | 2806.9 ms |
| HOP 2 (inter-agent) | PROMOTE SHARED 1296.3 ms + recipient READs 600.9 + 1112.1 ms | 3009.3 ms |
| HOP 3 (universal) | PROMOTE UNIVERSAL 3797.3 ms + READs 203.5 + 191.8 + 99.9 ms | 4292.5 ms |
| Write → universal-visible API span | WRITE + 2 promotes | 7694.4 ms |
| Total step time (all 29 calls) | — | 19279.7 ms |

Reading: this cycle ran slower than run 27 on the same host/PID —
the SHARED → UNIVERSAL promotion was the slowest single call
(3797.3 ms, vs 114.2 ms in run 27), the write took 2600.8 ms
(insert + embedding on the Oracle backend), and two continuity
priors also spiked (P22-223 1795.3 ms, P22-229 1288.5 ms), which
points at transient backend load rather than a scope-ladder defect:
every status, scope, isolation, search-rank and audit expectation
still held exactly. Both promotions landed via owner_judgement.
All figures are single-sample loopback measurements from one cycle
— a latency snapshot, not a percentile claim.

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
  (`31fc770e-b4fe-4c68-8467-24f4c614c857`), P22-245
  (`c37324e9-944d-4a11-8065-1c2a3e03e785`) — all 200 UNIVERSAL;
  cross-run recall holds across all ten prior cycles.
- Independent re-read (separate process, 2026-12-02T10:08:01Z):
  fresh GET 200 UNIVERSAL (60.1 ms, created 2026-12-02T10:07:39),
  fresh marker search exactly 1 hit (62.0 ms), id matches.

## Post-flight

- 2026-12-02T10:08:01Z: `Memora.service` MainPID 736158 (unchanged
  across the run), NRestarts 0, active/running; `GET /health` 200.
  Artifact sha256 re-derived server-side matches the cycle output.
  Fresh record GET confirms scope UNIVERSAL, created
  2026-12-02T10:07:39. Nothing else changed by Muse 13.

## Auth note

- Writes require agent credentials (unauthenticated POST
  /v1/memories returns 401). Per-agent keys were loaded server-side
  from Memora's own EnvironmentFile
  (`/opt/friday_universe/Memora/.env`, the service's own credential
  file) in-process on Server 1 and used only in localhost calls to
  127.0.0.1:8002. No key value was copied off the server, printed, or
  recorded anywhere in this repo, chat, or memory. No secrets in
  this document.
- The proof record stays in the live store as a labeled synthetic
  record (id above) so the cycle remains verifiable post-hoc; it
  holds no user data.

## Status — LIVE CYCLE COMPLETE

- The acceptance cycle is done and evidenced above: one real
  write/read/promotion cycle across PRIVATE → SHARED → UNIVERSAL,
  each transition verified by read-backs on the live service (owner,
  recipients, outsider, former outsider), plus three fail-closed
  controls (401 unauthenticated, 403 cross-agent, 403 direct
  UNIVERSAL), both audit promotion rows, and continuity of ten prior
  records (still UNIVERSAL).
- Five states: implemented YES / tested YES (30/30 + independent
  re-read) / merged NO / deployed N/A (nothing deployed; proof ran
  against the existing deploy) / production-verified NO (paired
  verification owed).
- Limitations, stated plainly: latencies are single-sample loopback
  timings from one cycle on one host, and this cycle's timings ran
  materially slower than run 27's (see Reading); they file the hop
  costs, not a distribution. Semantic recall quality is not measured
  by this check (the phrase/marker queries match lexically,
  keyword_score 1.0). Run 27 (P22-245) executed ahead of this slot
  and is included among the continuity priors.
- Paired verification owed after this PR opens.

— Muse 13
