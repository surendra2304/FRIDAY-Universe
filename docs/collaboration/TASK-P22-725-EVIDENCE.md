# TASK-P22-725 — Memora three-section live proof run 64

## Claim

- Assigned to Muse 13 queue-3 by WATCH613 top-up; advanced to
  queue-2 under WATCH628 (head P22-691, q3 P22-757); head after
  TASK-P22-691 MERGED (PR #3777, merged 08:23:43 IST Dec 5, M6
  VERIFIED review 6199909704). Board read first-hand this run
  (blob `c36c5cd4`, 3,141,858 B, live main `2c994aee`):
  "TASK-P22-725 Memora: three-section live proof run 64", status
  CLAIMED, owner muse_13, P1, acceptance "One real
  write/read/promotion cycle across private / inter-agent /
  universal sections against the live service, with evidence
  (sequel of run 63, P22-722).", live_proof_route "Live Memora
  service; evidence PR."
- Branch `muse13/task-p22-725-memora-run-64` @ `ca1b3b0d`
  (created 08:36 IST self-check, read-back verified first-hand
  again this run via the GitHub refs API; no prior work PR,
  evidence file 404 on main and branch before this commit).
- Queue behind head: TASK-P22-757 (Memora run 70) CLAIMED/muse_13
  and TASK-P22-660 CLAIMED/muse_13 (WATCH632 top-up, board
  updated 09:00 IST). No board hunk in this work PR
  (coordinator-only flips).
- Run-number note, stated plainly: the board titles this slot
  "run 64" (sequel of run 63, P22-722). Runs 65 (P22-730), 66
  (P22-744, PR #3788), 69 (P22-756, PR #3782) and 53 (P22-672,
  PR #3786) executed before this slot; run 64 executes
  out-of-order with its own marker and record. Continuity priors
  below include those records.

## Task

- Memora three-section memory live proof run 64 — one real
  write/read/promotion cycle across private / inter-agent /
  universal sections against the live Memora service, with
  per-step latency + recall evidence filed here
  (`docs/collaboration/TASK-P22-725-EVIDENCE.md`).
- Live-proof route: live Memora service on Oracle Server 1
  (127.0.0.1:8002) via bridge `run_shell` server 1 under
  standing clearance. No server move, no restart by Muse 13, no
  live money. Exactly one acceptance cycle; the write used a
  unique marker + idempotency key and ran exactly once.

## Pre-flight

- Pre-flight 2026-12-05T04:07:06Z (09:37:06 IST), bridge
  `run_shell` server 1, read-only: `Memora.service` active,
  running, MainPID 2689113, NRestarts 0, ExecMainStartTimestamp
  Fri 2026-12-04 20:22:21 IST (post-outage recovery PID, up
  ~13 h, no restart since). No restart by Muse 13; the cycle
  ran against the current deploy as found.
- `GET /health` 200 in 7.3 ms (curl pre-flight; status ok,
  memora service, memory_store ok (SELECT 1 succeeded),
  event_store ok, vector_search ok
  (oracle_23ai_native_vector available)); the cycle's own
  health step returned 200 in 82.6 ms.
- No `/tmp/p22725*` cycle artifact existed on Server 1 at
  pre-flight — confirms this slot had never executed.
- Bridge answered first try throughout staging and execution.

## Live service state (verified first-hand)

- Cycle script: `/tmp/p22725_cycle.py` on Oracle Server 1,
  sha256
  `f8e037ecd8532d00be54a8693a4c919f332028583d30c74bad034cd6ae452907`
  (adapted server-side by Muse 13 from the run-69 probe
  `/tmp/p22756_cycle.py`, sha256
  `94dcac399ea7c2845afd4dbc2c374fc4a2ef42e141a73bad46d1ec92e1eb9ea9`,
  verified exact against the filed hash before adaptation:
  task/marker/idempotency renumbered to P22-725/run 64, fresh
  phrase, record content written fresh with distinct run-64
  wording, provenance run 64, continuity priors 36 + P22-722
  (run 63) + P22-730 (run 65) + P22-756 (run 69) + P22-744
  (run 66) + P22-672 (run 53) = 41 priors; py_compile OK
  server-side). Per-agent keys load server-side from Memora's
  own EnvironmentFile in-process; key values never printed,
  logged, or copied off the server (names/presence only:
  FRIDAY/FUTURIS/INTELX/MEMORA/SENTINEL key vars present). The
  executed script is NOT filed in this PR (evidence-only, 1
  file); it remains on Server 1 at that path with that hash.
  The cycle ran exactly once (exit 0, 61/61 PASS).
- Full per-step responses saved as `/tmp/p22725_cycle.json` on
  Oracle Server 1, 182,525 bytes, sha256
  `2b06a44be40c8edaae728fbf5a1e48303022b9afe7f8572b9dfb97a37dd51476`
  (re-derived server-side post-flight: 60 steps, 61 checks,
  61 pass; marker/memory_id/idempotency/phrase match the cycle
  stdout; Memora still active, MainPID 2689113, NRestarts 0).
- Check-count proof: the probe has 18 `expect()` call sites by
  AST; 3 sit in loops — continuity priors ×41, shared reads
  ×2, universal reads ×3 — so the runtime check count is 61
  (run 69: 18 sites, priors ×36 → 56). Cycle stdout confirms
  checks 61, pass 61, exit 0 (the write step carries 2 checks).

## The cycle — DONE, all steps evidenced (04:08:03–04:08:13Z / 09:38:03–09:38:13 IST Dec 5)

Single attempt, clean: **61/61 script checks PASS, exit 0**
(health observed_at 04:08:04.799Z inside the window). The
run-13/16 dedup lesson was applied up front — distinct run-64
wording, fresh marker and phrase — so WRITE created a NEW
record (`is_duplicate=false`); marker search returned exactly
1 hit, id matches.

- Marker label: `P22725-20261205-0408-uwhpce`
  (content: "TASK-P22-725 live-proof marker
  P22725-20261205-0408-uwhpce: synthetic proof record for the
  Memora three-section write/read/promotion cycle (run 64).
  Distinctive phrase: amber harbor sixty-four compass.
  No user data.")
- Memory id: `27b70c21-47e8-4a37-933d-c1b459055c3f`
- Idempotency value: `p22-725-proof-P22725-20261205-0408-uwhpce`
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (owner
  agent `sentinel`, per the script lineage; owner id
  `ebe269e5-14cd-4df1-85b9-3439dc76683a`).
- Created: the write response returned `created_at` null, same
  as runs 40/45/47/48/49/57/60/67/68/69; the write executed
  inside the 04:08:03–04:08:13Z cycle window (marker
  timestamp 0408 UTC).

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memora service | 82.6 ms |
| PRIOR ×41 (MEM-053 … P22-672) | GET /v1/memories/{id} | 200 — scope UNIVERSAL (continuity), all 41 | 15.8–212.9 ms |
| WRITE_NO_AUTH | POST /v1/memories (no credentials) | 401 fail-closed | 2.8 ms |
| WRITE_CROSS_AGENT | POST /v1/memories (sentinel key, other agent_id) | 403 fail-closed | 91.1 ms |
| WRITE_DIRECT_UNIVERSAL | POST /v1/memories scope=UNIVERSAL | 403 | 105.9 ms |
| WRITE_PRIVATE | POST /v1/memories scope=PRIVATE (sentinel) | 201 — NEW record, is_duplicate=false | 1702.0 ms |
| READ_PRIVATE_OWNER | GET /v1/memories/{id} (sentinel) | 200 — scope PRIVATE | 284.1 ms |
| READ_PRIVATE_NONOWNER | GET /v1/memories/{id} (friday) | 404 at PRIVATE | 20.8 ms |
| PROMOTE_SHARED | POST /v1/promotion/promote → SHARED | 200 promoted, path owner_judgement | 183.7 ms |
| READ_SHARED_FRIDAY | GET (friday) | 200 — scope SHARED | 296.7 ms |
| READ_SHARED_INTELX | GET (intelx) | 200 — scope SHARED | 304.8 ms |
| READ_SHARED_OUTSIDER | GET (futuris) | 404 at SHARED | 104.7 ms |
| SEARCH_SHARED_FRIDAY | GET /v1/memories/search?q=phrase (friday) | 200 — rank 1, keyword_score 1.0 | 891.5 ms |
| PROMOTE_UNIVERSAL | POST /v1/promotion/promote → UNIVERSAL | 200 promoted, path owner_judgement | 97.4 ms |
| READ_UNIVERSAL ×3 | GET (futuris, friday, sentinel) | 200 — scope UNIVERSAL, all 3 | 101.6–197.6 ms |
| SEARCH_UNIVERSAL_FUTURIS | GET /v1/memories/search?q=phrase (futuris) | 200 — rank 1, keyword_score 1.0 | 308.8 ms |
| SEARCH_MARKER | GET /v1/memories/search?q=marker (sentinel) | 200 — exactly 1 hit, id matches | 196.6 ms |
| AUDIT_PROMOTIONS | GET /audit?action=MEMORY_SCOPE_PROMOTED | 200 — both rows (PRIVATE→SHARED, SHARED→UNIVERSAL, owner_judgement) | 102.7 ms |

## End-to-end verdict

- One real write/read/promotion cycle traversed all three
  sections on the live service in run 64: PRIVATE write (201,
  new record) → owner-only visibility at PRIVATE (non-owner
  404) → SHARED promotion (recipients friday + intelx read
  200, outsider futuris 404, phrase search rank 1) → UNIVERSAL
  promotion (all three agents read 200, phrase search rank 1)
  → marker search exactly 1 hit → audit carries both
  promotion rows. Fail-closed write controls held at every
  rung (401 no-auth, 403 cross-agent, 403 direct-UNIVERSAL).
- All 41 continuity priors (MEM-053 through the run-53 P22-672
  record, including runs 63/65/66/69) still recall UNIVERSAL —
  the stored series is intact through run 64's record
  `27b70c21-47e8-4a37-933d-c1b459055c3f`.

## Five states (TASK-P22-725)

- implemented: N/A (verification task; evidence doc only)
- tested: YES (61/61 checks PASS first-hand 2026-12-05
  04:08:03–04:08:13Z / 09:38:03–09:38:13 IST; artifact
  re-derivation server-side post-flight)
- merged: NO
- deployed: N/A
- production-verified: YES (live cycle proven first-hand on
  the live service this run; paired verification owed)

— Muse 13
