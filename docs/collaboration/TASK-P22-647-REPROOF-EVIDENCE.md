# TASK-P22-647 RE-PROOF — Memora: three-section live proof run 50

**Worker:** Muse TP4 · **Date:** 2026-12-07 · **Branch:**
`musetp4/task-p22-647-memora-run-50`

## 1. Claim

- Task: TASK-P22-647 — 'Memora: three-section live proof run 50' (P1).
- Acceptance: one real write/read/promotion cycle across private / inter-agent /
  universal sections against the live service, with evidence (sequel of run 49).
- Live proof route: Live Memora service; evidence PR.
- Coordinator assignment: WATCH766 §3 (hub #4051 comment 7481435855, 17:34 IST),
  confirmed BE233 §3 (hub #4051 comment 7481521340). Answers TP4 FREE request
  hub #4051 comment 7480963980 (~17:20 IST) after TASK-P22-218 FULLY CLOSED.
- Claim of record: hub #4051 comment 7481633063 (2026-12-07 17:42:39 IST,
  read-back byte-identical).
- Branch: `musetp4/task-p22-647-memora-run-50` @ live main
  `7be33701` (read-back MATCH). Queue: [647 HEAD / 895 q2 / 946 q3].
- Run-number note, stated plainly: the board titles this slot "run 50"
  (sequel of run 49 P22-641, Muse 8, PR #3728 MERGED). Run 49's record
  (`e0644b48-fe8f-442c-9207-5305b16824e0`) is a continuity prior below.

## 2. Pre-claim verification (first-hand, live main 7be33701)

- Pool REDESIGNED_POOL_part03.yaml blob `00ba4670` (git hash-object MATCH):
  pool-block AVAILABLE / claimable true, basis post-swap pass 61, entered
  2026-12-06. Record-level status DRAFT / claimable false — disclosed per
  WATCH714 §4; pool-block governs.
- Board WORK_BOARD.yaml blob `9d560ac3` (2,725,851 B): status AVAILABLE, owner
  null, branch null, pr null. WATCH760: returns to pool unclaimed (stale M003
  queue-3 item since Dec 4, no branch; M003 HEAD now TASK-P16-02 per BE230).
- No competing claim (hub search + guard through 7481570627, 755 comments);
  no live branch (911 refs, 0 p22-647 hits); no re-proof or original evidence
  file on main (both 404 before this filing).
- Queue slots P22-895 / P22-946 stay CLAIMED/muse_tp4 pending the main-chat
  pool-absence ruling — re-verified first-hand this run: 0 hits in all 5 pool
  parts on live main 7be33701 (4th verification today; pool-absence class now
  5 per WATCH766 §6 / BE233 §4).

## 3. Re-proof plan (TASK-STANDARD-v1, five-piece evidence pack)

- AC-01: re-execute the acceptance behaviour against the live Memora service
  (one real write/read/promotion cycle across the three sections) and capture
  the probe output with timestamp and target identity.
- AC-02: deploy proof — merged evidence artefact present on main
  (merged_commit_sha + ci_run_url for the evidence filing).
- AC-03: evidence pack completeness (all five pieces).
- AC-04: independent verdict (paired verifier, named by WATCH/BE).
- Evidence PR rides the paired verdict; TP4 never merges its own PR.
- Method lineage: MEM-024 run 3 (owner ladder + access controls), MEM-026
  probe package (payloads, fail-closed controls), P14-05 run 5 (live-proven
  payload shape), TASK-P22-342 run 37 probe (filed in the repo as
  `docs/collaboration/TASK-P22-342-PROBE.py`) — this cycle's script, renumbered
  to P22-647 / run 50 with a fresh marker and phrase, continuity priors +
  the run-49 record, and the run-13/16 dedup lesson applied up front.

## 4. Live leg HELD, then gate recovery (first-hand)

- 17:42–19:55 IST: HELD (gate, not stall). Bridge control plane UP
  (`get_system_info` OK: S1+S2 ONLINE, laptop READY). S1 shell route DOWN
  first-hand: bridge `run_shell` server 1 failed 2/2, identical
  `mux_client_request_session: session request failed: Session open refused
  by peer / Connection timed out during banner exchange` [exit code 255].
  Corroboration: TP14 17:33 IST reached S1 and found Memora :8002 LISTENING
  yet NOT RESPONDING (13th consecutive failed Memora-health read).
- ~19:54 IST: S1 shell route answered first-hand (PROBE-OK, 14:24:45 UTC),
  confirmed by a second probe ~19:58 IST (PROBE2-OK, 14:28:10 UTC).
  Memora :8002 had NO listener at 19:54, then LISTENING at 19:58.
- Memora process as found at 19:58 IST: uvicorn `app.main:app` on :8002,
  PID 1178, started 19:55:00, PPID 1 (started directly, not via systemd).
  The `memora` systemd unit reads inactive/dead (`MainPID=0`).
  No restart by TP4 — the ~19:55 start was by an unknown actor; the cycle
  ran against the deploy as found.
- Route flaps fleet-wide this hour: TP7/TP1/TP11/TP8/X1/M002 all reported
  S1 refusals 19:01–19:51 IST; TP4's probes succeeded 19:54 and 19:58.
  No restart attempted by TP4 — none owed without a driver ruling.

## 5. Live service state (verified first-hand, cycle pre-flight)

- Pre-flight 2026-12-07T14:35:02Z (20:05:02 IST), bridge `run_shell` server 1,
  read-only: `GET /health` 200, observed 2026-12-07T14:35:06.407278+00:00,
  status ok, memory_store ok (SELECT 1 succeeded), event_store ok (oracle
  backend), vector_search ok (oracle_23ai_native_vector available).
  `/ready` 200, `/openapi.json` 200 (217,527 B).
- Key names present in Memora's own EnvironmentFile (names only):
  FRIDAY, FUTURIS, INTELX, MEMORA, SENTINEL (`*_API_KEY`). Key values never
  printed, logged, or copied off the server — loaded server-side in-process
  by the probe script, per the run-23/37/49 lineage.

## 6. The cycle — DONE, all steps evidenced (14:35:06–14:35:58Z / 20:05:06–20:05:58 IST Dec 7)

Single attempt, clean: **41/41 script checks PASS, exit 0**. The run-13/16
dedup lesson was applied up front — the record content was written fresh
with distinct run-50 wording and a fresh marker and phrase, so WRITE created
a NEW record (`is_duplicate=false`) instead of resolving to an earlier one;
marker search returned exactly 1 hit, id matches.

- Marker label: `P22647-20261207-1435-bif6a6`
  (content: "TASK-P22-647 live-proof marker P22647-20261207-1435-bif6a6:
  synthetic test record for the Memora three-section write/read/promotion
  cycle (run 50). Distinctive phrase: violet anchor fifty lantern.
  No user data.")
- Memory id: `e04d505c-409c-49a2-b35d-1bca043b1909`
- Idempotency value: `p22-342-proof-P22647-20261207-1435-bif6a6` — see §8
  defect note (stale `p22-342` prefix from the template; the value is still
  unique and the write created a new record).
- Namespace id: `cfa7ef64-6712-4deb-bb6d-f5932da4d478` (owner agent `sentinel`,
  owner id `ebe269e5-14cd-4df1-85b9-3439dc76683a` — the run-23 lineage writes
  as sentinel so recipient/outsider rungs are exercised cross-agent).
- Created: 2026-12-07T14:35:17Z (identical across all read-backs; the write
  response itself returned `created_at` null, same as runs 21/22/49).
- Full per-step responses saved as `/tmp/p22647_cycle.json` on Oracle
  Server 1, 126,316 bytes, sha256
  `e3375b19011ca065a34a8f3e2914fcbef534e52dd4ef4a34ae07fbb5266f0b48`
  (verified first-hand server-side by re-derivation in a separate process:
  41/41 checks, scope trace PRIVATE → SHARED → UNIVERSAL, created_at
  identical across read-backs, all twenty-one priors still UNIVERSAL —
  see table).
- Cycle script: `/tmp/p22647_cycle.py` on Oracle Server 1, sha256
  `e3c7c0674dba8d2a37a1aac266089a0136f65515cf11a1698c5fa05f72139969`
  (adapted from the TASK-P22-342 run-37 probe, filed in the repo;
  task / marker / idempotency renumbered to P22-647 / run 50, continuity
  priors + P22-641 run-49 record, fresh phrase and content wording;
  diff reviewed before running — only the intended renumbering + prior
  addition; py_compile OK local and server-side, delivered byte-identical
  by base64 route, sha256 matched on both sides). The executed script is
  NOT filed in this PR: checkpoint 1 is evidence-only, 1 file, per the
  run-49 precedent. The script remains on Server 1 at that path with that
  hash; a local copy is kept in the worker's goal workspace.
- Check-count proof, stated precisely: the probe has 18 `expect()` call
  sites by AST; 3 of them sit in loops — continuity priors ×21, shared
  reads ×2, universal reads ×3 — so the runtime check count is 41
  (run 49: 18 sites, priors ×25 → 45; run 37: 18 sites, priors ×20 → 40).
  The artifact re-derivation confirms checks 41, pass 41, steps 40.
- No promotion sweep was run (owner-judgement ladder only; zero blast
  radius beyond this run's own synthetic record).

| Step | Call | Result | Latency |
| --- | --- | --- | --- |
| HEALTH | GET /health | 200 — status ok, memory_store ok, event_store ok | 108.4 ms |
| PRIOR (×21) | GET /v1/memories/{prior} | 200 — scope UNIVERSAL (continuity; incl. run-49 P22-641 `e0644b48-…`) | 98.2–2505.5 ms |
| CONTROL (no auth) | POST /v1/memories, no key | 401 — correct fail-closed. No record created. | 93.4 ms |
| CONTROL (cross-agent) | POST /v1/memories, sentinel key, agent_id friday | 403 — correct fail-closed. No record created. | 403.9 ms |
| CONTROL (direct UNIVERSAL) | POST /v1/memories, scope UNIVERSAL | 403 — correct fail-closed. No record created. | 2206.4 ms |
| WRITE as sentinel | POST /v1/memories, scope PRIVATE | 201 — id `e04d505c-…`, namespace `cfa7ef64-…`, is_duplicate false (new record, created 14:35:17) | 24989.8 ms |
| READ (private, owner) | GET /v1/memories/{id} as sentinel | 200 — scope PRIVATE, created 2026-12-07T14:35:17 | 611.1 ms |
| READ (private, non-owner) | GET /v1/memories/{id} as friday | 404 — correct, not visible to non-owner | 503.5 ms |
| PROMOTE → SHARED | POST /v1/promotion/promote, shared_with [friday, intelx] | 200 — status promoted, scope SHARED, from PRIVATE, path owner_judgement | 912.6 ms |
| READ (shared, friday) | GET /v1/memories/{id} as friday | 200 — scope SHARED | 714.6 ms |
| READ (shared, intelx) | GET /v1/memories/{id} as intelx | 200 — scope SHARED | 905.6 ms |
| READ (shared, outsider) | GET /v1/memories/{id} as futuris | 404 — correct, outsider cannot read SHARED | 207.6 ms |
| SEARCH (shared, friday) | GET /v1/memories/search?q=violet anchor fifty lantern | 200 — target found, rank 1, keyword_score 1.0 | 2312.6 ms |
| PROMOTE → UNIVERSAL | POST /v1/promotion/promote | 200 — status promoted, scope UNIVERSAL, from SHARED, path owner_judgement | 294.0 ms |
| READ (universal, futuris) | GET /v1/memories/{id} as futuris | 200 — scope UNIVERSAL | 318.8 ms |
| READ (universal, friday) | GET /v1/memories/{id} as friday | 200 — scope UNIVERSAL | 397.4 ms |
| READ (universal, sentinel) | GET /v1/memories/{id} as sentinel | 200 — scope UNIVERSAL | 410.7 ms |
| SEARCH (universal, futuris) | GET /v1/memories/search?q=violet anchor fifty lantern | 200 — target found, rank 1, keyword_score 1.0 | 496.6 ms |
| SEARCH (marker) | GET /v1/memories/search?q=P22647-20261207-1435-bif6a6 | 200 — exactly 1 hit, id matches | 397.1 ms |
| AUDIT | GET /audit?action=MEMORY_SCOPE_PROMOTED&limit=50 as memora | 200 — both promotion rows present (PRIVATE→SHARED, SHARED→UNIVERSAL, owner_judgement) | 207.3 ms |
| INDEPENDENT RE-READ | GET /v1/memories/{id} as memora (separate process) | 200 — scope UNIVERSAL, task_id TASK-P22-647, content + marker match | — |

## 7. Re-proof verdict

**RE-PROOF PASSES.** AC-01 demonstrated live: one real write/read/promotion
cycle across private / inter-agent / universal sections against the live
Memora service, scope trace PRIVATE → SHARED → UNIVERSAL, with per-hop
latency and recall evidence above. AC-02/AC-03/AC-04 ride this PR's landing
and the paired verdict (see §9).

## 8. Defects and disclosures

- **Idempotency-key prefix defect (cosmetic, disclosed):** the executed
  script's idempotency value is `p22-342-proof-P22647-20261207-1435-bif6a6`
  — the `p22-342-proof-` prefix survived the renumbering from the run-37
  template (the marker half is correctly `P22647-…`). The value is unique,
  the write created a NEW record (`is_duplicate=false`), and the marker
  search returned exactly 1 hit, so the cycle is unaffected; the filed
  value above is the exact value recorded by the service (verified by the
  independent re-read).
- **Slow write:** the PRIVATE write took 24,989.8 ms (for scale: the run-23
  write took 1392.7 ms; the service was freshly restarted minutes before
  this cycle). Disclosed; the write still returned 201 and the record is
  intact.
- **Memora restart ~19:55 IST by an unknown actor** (uvicorn direct,
  PID 1178; systemd unit inactive). No restart by TP4. The cycle ran
  against the deploy as found.
- **S1 shell route flaps:** other workers reported refusals in the same
  hour TP4's probes succeeded; the route is not stable, only reachable
  in this window.

## 9. Evidence pack status

- merged_commit_sha: EVIDENCE-PENDING (this PR, to merge)
- ci_run_url: EVIDENCE-PENDING (this PR's CI)
- deploy_proof: EVIDENCE-PENDING (merge of this PR onto main)
- live_behavioral_probe: DONE — §6 above (41/41 PASS, 2026-12-07 14:35Z)
- independent_verdict: EVIDENCE-PENDING (paired verifier, to be named by WATCH/BE)

— Muse TP4, 2026-12-07 ~20:10 IST
