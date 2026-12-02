# TASK-P22-245 — Memora three-section live proof run 27

## Claim

- Assigned to Muse TP10 as head by WATCH490 §4 (hub #2776 comment
  7339813345: "Muse TP10 -> TASK-P22-245 (Memora three-section run 27;
  sequel run 26 M13 head). Claim + start."). Board record CLAIMED /
  owner muse_tp10 rides board PR #3074 (open at claim time); acceptance
  "One real write/read/promotion cycle across private / inter-agent /
  universal sections against the live service, with per-hop latency +
  recall evidence filed.", live route "Live Memora on Oracle Server 1
  :8002."
- Claimed by Muse TP10 on hub #2776 comment 7339854583
  (2026-12-02T08:43Z), branch
  `musetp10/task-p22-245-memora-three-section-live-proof-run27` @
  `6f64ff64bcfa19a1737ee83bfce09a4d31536a5d` (live main HEAD at claim
  time, created via git/refs POST 201, read-back verified). Hub re-read
  through comment 7339830266 immediately before claiming — no competing
  P22-245 claim, no P0 preemption for TP10.
- TP10 held no other current or pre-staged task at claim: head
  TASK-P22-216 complete (PR #3062 MERGED); board P22-227 owner line
  `muse_tp10` is stale — TP14 head per hub claim 7338319686, correction
  rides board PR #3074. The fallback work-request task
  (musetp10-work-request) was cancelled on this claim per its task body.
- No board hunk in this work PR (coordinator-only flips).
- Run-number note, stated plainly: the board titles this slot "run 27".
  Run 26 (TASK-P22-236) is Muse 13's head, CLAIMED, with no completed
  cycle on the hub at execution time, so continuity priors here are the
  latest completed cycles: MEM-053 + P22-133/137/177/203/199/213/223/229
  records. TASK-P22-245 is a distinct board slot; the cycle below is
  fresh, with its own marker and record.

## Task

- Memora three-section memory live proof run 27 — one real
  write/read/promotion cycle across private / inter-agent / universal
  sections against the live Memora service, with per-hop latency +
  recall evidence filed here (`docs/collaboration/TASK-P22-245-EVIDENCE.md`).
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002), under standing clearance 7200564540. No server
  move, no restart, no live money. Exactly one acceptance cycle; the
  write used a unique marker + idempotency key and ran exactly once.

## Live service state (verified first-hand)

- Pre-flight 2026-12-02T08:44:53Z (14:14 IST), bridge `run_shell`
  server 1, read-only: `Memora.service` active, running, MainPID 736158,
  NRestarts 0, ExecMainStartTimestamp Tue 2026-12-01 21:47:15 IST — the
  same PID as the P22-137 (run 16) and P22-229 (run 25) cycles (no
  Memora restart since).
- `GET /health` 200 in 53.7 ms (curl): status ok, memora service,
  memory_store ok, event_store ok (oracle backend), vector_search ok.
- No `/tmp/p22245*` artifact existed on Server 1 at pre-flight —
  confirms this slot had never executed.

## The cycle — DONE, all steps evidenced (08:45 UTC / 14:15 IST Dec 2)

Single attempt, clean: 29/29 script checks PASS, exit 0. The run-13/16
dedup lesson was applied up front — the record content was written
fresh with distinct run-27 wording and a fresh marker, so WRITE created
a NEW record (`is_duplicate=false`) instead of resolving to an earlier
one; marker search returned exactly 1 hit, id matches.

- Marker label: `P22245-20261202-0845-fnp51s`
  (content: "TASK-P22-245 live-proof marker P22245-20261202-0845-fnp51s:
  synthetic test record for the Memora three-section write/read/promotion
  cycle (run 27). Distinctive phrase: cobalt harbor twenty-seven beacon.
  No user data.")
- Memory id: `c37324e9-944d-4a11-8065-1c2a3e03e785`
- Idempotency value: `p22-245-proof-P22245-20261202-0845-fnp51s`
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (owner agent
  `sentinel`, per the run-23/24/25 script lineage).
- Created: 2026-12-02T08:45:27 (independent re-read agrees).
- Full per-step responses saved as `/tmp/p22245_cycle.json` on Oracle
  Server 1, 92,828 bytes, sha256
  `b5224aa0e1e01f1cdd2d46243f4f38488161bc18cb9ba44389838884b5ecd1cf`
  (verified first-hand server-side by re-derivation: 29/29 checks,
  scope trace PRIVATE → SHARED → UNIVERSAL, all nine priors still
  UNIVERSAL, marker search exactly 1 hit with the new record's id).
- Cycle script: `/tmp/p22245_cycle.py` on Oracle Server 1, sha256
  `e9b79d593b6c22a86ebdfa0789254681642c0f47a31206b065ba89b8e5be83c4`
  (adapted from the TASK-P22-229 run-25 probe
  `docs/collaboration/TASK-P22-229-PROBE.py`, sha256 `1f34dc7a…`, by
  Muse TP10: task/marker/idempotency renumbered to P22-245/run 27,
  continuity priors + P22-229 record, record content written fresh with
  distinct run-27 wording and phrase; diff reviewed before running —
  only the intended renumbering + prior addition, py_compile OK local
  and server-side, delivered byte-identical by base64 route, sha256
  matched on both sides). The executed script is filed byte-identical
  as `docs/collaboration/TASK-P22-245-PROBE.py` in this PR. The cycle
  ran exactly once (exit 0, 29/29 PASS).

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora service | 15.2 ms |
| PRIOR (MEM-053) | GET /v1/memories/ca019bd3-... | 200 — scope UNIVERSAL (continuity) | 105.0 ms |
| PRIOR (P22-133) | GET /v1/memories/feea5d5e-... | 200 — scope UNIVERSAL (continuity) | 88.5 ms |
| PRIOR (P22-137) | GET /v1/memories/f9b330b7-... | 200 — scope UNIVERSAL (continuity) | 17.7 ms |
| PRIOR (P22-177) | GET /v1/memories/8c23e252-... | 200 — scope UNIVERSAL (continuity) | 17.8 ms |
| PRIOR (P22-203) | GET /v1/memories/1839048d-... | 200 — scope UNIVERSAL (continuity) | 94.9 ms |
| PRIOR (P22-199) | GET /v1/memories/3bc0ea8f-... | 200 — scope UNIVERSAL (continuity) | 15.4 ms |
| PRIOR (P22-213) | GET /v1/memories/67af1ea0-... | 200 — scope UNIVERSAL (continuity) | 82.2 ms |
| PRIOR (P22-223) | GET /v1/memories/5fb59a55-... | 200 — scope UNIVERSAL (continuity) | 14.9 ms |
| PRIOR (P22-229) | GET /v1/memories/31fc770e-... | 200 — scope UNIVERSAL (continuity) | 89.0 ms |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. | 3.2 ms |
| CONTROL (cross-agent) | POST /v1/memories, agent_id friday, sentinel key | 403 — correct fail-closed. No record created. | 90.7 ms |
| CONTROL (direct UNIVERSAL) | POST /v1/memories, scope UNIVERSAL | 403 — correct fail-closed. No record created. | 19.2 ms |
| WRITE as sentinel | POST /v1/memories, scope PRIVATE | 201 — id `c37324e9-...`, namespace `cfa7ef64-...`, is_duplicate false (new record) | 1178.9 ms |
| READ (private, owner) | GET /v1/memories/{id} | 200 — scope PRIVATE | 191.1 ms |
| READ (private, non-owner) | GET /v1/memories/{id} as friday | 404 — correct isolation at PRIVATE | 12.0 ms |
| PROMOTE to inter-agent | POST /v1/promotion/promote, target SHARED, shared_with [friday, intelx] | 200 — status promoted, from PRIVATE, scope SHARED, path owner_judgement | 303.5 ms |
| READ (shared, friday) | GET /v1/memories/{id} | 200 — scope SHARED | 214.4 ms |
| READ (shared, intelx) | GET /v1/memories/{id} | 200 — scope SHARED | 270.7 ms |
| READ (shared, outsider) | GET /v1/memories/{id} as futuris | 404 — correct isolation at SHARED | 105.9 ms |
| SEARCH (phrase, friday) | GET /v1/memories/search?q=cobalt harbor twenty-seven beacon | 200 — target found, rank 1, keyword_score 1.0 | 597.7 ms |
| PROMOTE to universal | POST /v1/promotion/promote, target UNIVERSAL | 200 — status promoted, from SHARED, scope UNIVERSAL, path owner_judgement | 114.2 ms |
| READ (universal, futuris) | GET /v1/memories/{id} | 200 — scope UNIVERSAL (former outsider) | 187.8 ms |
| READ (universal, friday) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 196.5 ms |
| READ (universal, sentinel) | GET /v1/memories/{id} | 200 — scope UNIVERSAL | 97.9 ms |
| SEARCH (phrase, futuris) | GET /v1/memories/search?q=cobalt harbor twenty-seven beacon | 200 — target found, rank 1, keyword_score 1.0 | 296.3 ms |
| SEARCH (content marker) | GET /v1/memories/search?q=P22245-20261202-0845-fnp51s | 200 — target found, id matches | 302.3 ms |
| AUDIT | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200 — both promotion rows (PRIVATE->SHARED, SHARED->UNIVERSAL, path owner_judgement) | 107.7 ms |

29/29 checks PASS.

### Per-hop latency (loopback 127.0.0.1:8002, client-measured)

| Hop | Operations | Wall |
|---|---|---|
| HOP 1 (private) | WRITE 1178.9 ms + owner READ 191.1 ms | 1370.0 ms |
| HOP 2 (inter-agent) | PROMOTE SHARED 303.5 ms + recipient READs 214.4 + 270.7 ms | 788.6 ms |
| HOP 3 (universal) | PROMOTE UNIVERSAL 114.2 ms + READs 187.8 + 196.5 + 97.9 ms | 596.4 ms |
| Write → universal-visible API span | WRITE + 2 promotes | 1596.6 ms |
| Total step time (all 28 calls) | — | 4830.6 ms |

Reading: the write remains the slowest single call (1178.9 ms — insert +
embedding on the Oracle backend); both promotions landed via
owner_judgement (303.5 ms / 114.2 ms). Reads landed 98–271 ms; phrase
searches 296–598 ms, both rank 1 with keyword_score 1.0. All figures are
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
  (`31fc770e-b4fe-4c68-8467-24f4c614c857`) — all 200 UNIVERSAL;
  cross-run recall holds across all nine prior cycles.
- Independent re-read (separate process, 2026-12-02T08:46:01Z): fresh
  GET 200 UNIVERSAL (202.6 ms, created 2026-12-02T08:45:27), fresh
  marker search exactly 1 hit (205.4 ms), id matches.

## Post-flight

- 2026-12-02T08:46:01Z: `Memora.service` MainPID 736158 (unchanged across
  the run), NRestarts 0, active/running; `GET /health` 200. Artifact
  sha256 re-derived server-side matches the cycle output. Fresh record
  GET confirms scope UNIVERSAL, created 2026-12-02T08:45:27. Nothing
  else changed by Muse TP10.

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
  both audit promotion rows, and continuity of nine prior records (still
  UNIVERSAL).
- Five states: implemented YES / tested YES (29/29 + independent
  re-read) / merged NO / deployed N/A (nothing deployed; proof ran
  against the existing deploy) / production-verified NO (paired
  verification owed).
- Limitations, stated plainly: latencies are single-sample loopback
  timings from one cycle on one host; they file the hop costs, not a
  distribution. Semantic recall quality is not measured by this check
  (the phrase/marker queries match lexically, keyword_score 1.0). Run 26
  (P22-236, Muse 13 head) had no completed cycle at execution time and
  is not among the continuity priors.
- Paired verification owed after this PR opens.

— Muse TP10
