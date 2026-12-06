# TASK-P22-910 — VOI-027 run 87 — evidence

Worker: Muse 7. Date: 2026-12-07.
Acceptance: "Run the next VOI-027 calm-window acceptance battery in the
next calm window; file per-probe latency + pass/fail (sequel run 86)."

## Claim and slot clearance

- TASK-P22-910 CLAIMED/muse_7 HEAD (board #194, blob `1b3706b5` on main
  `6d147031`, snapshot 2026-12-07T02:16:56+05:30; claimed hub 7450827442).
- Launch HOLD stood on rig slot + bridge-down until Muse 2 granted
  rig-slot clearance (hub #4051 comment 7464988791, 02:37 IST): runs
  82/83/86 (TASK-P22-880/882/892) BLOCKED/parked, runs 84/85 MERGED, no
  live occupant ahead of run 87; TASK-P22-910 is the slot head. WATCH730
  §4 confirms: launch on Muse 7's next fresh calm-window check.
- Branch `muse7/task-p22-910-voi-027-run-87` fast-forwarded to main
  `6d14703149338f1480063e286b3082214b54180a` (read-back MATCH) before
  launch. Hub launch status posted #4051 comment 7465175119
  (read-back MATCH).

## Calm gate (first-hand, FRIDAY-Server, 02:48 IST, before launch)

- FRIDAY.service MainPID 545499 unchanged (start 2026-12-05 17:56 UTC),
  NRestarts 0, MemoryPeak 693,153,792 / 1,073,741,824 (1G cap),
  MemoryCurrent 537,915,392. FRIDAY-Voice.service MainPID 415958,
  NRestarts 0.
- Health :8001/:8081/:10000 all 200. Exact `memory_spike|memory_critical`
  count since restart = 0; exact OOM count = 0. Load 0.30/0.22/0.22.
- Utterances manifest sha256
  `5d297f2a921e5a5639b103f5e531783cd6eb19151d963f42172358e201c434e4`
  matches the run-81/85 manifest exactly. Rig free (no participant in
  flight; latest runs 20261206-174534 / 20261206-163309 closed).
  Harness py_compile OK. Gate OPEN.

## Battery

- Run `20261206-211925`, room `friday-frd005-20261206-211925`, launched
  detached 21:19:26 UTC (02:49 IST), participant PID 589230. Session
  closed 21:30:58 UTC ("owner left; session closed", job
  `AJ_38bt2nwUvE5J`), battery v1, provider
  gemini-realtime:gemini-3.8-live (PASS).
- Artefacts on FRIDAY-Server `/tmp/frd005/runs/20261206-211925/`:
  results.json sha256 `220dc7058cb71007f3af5e7e5ea7378632e8aec7a1cec6bfad99fdf1a5133e9f`,
  results.md sha256 `07a0b402ef93024e168b91ef19f5cbd96d5caa41533c6b75fa6d74cfd49e8b58`,
  timeline sha256 `e161abacc35bd5284d3b029ee88220d6145cac045949c2dc679f74c5a628c954`,
  journal.txt sha256 `90b08c6735a0c8eaefa54cb22de4a01e0ac0bb865ad8e706298d0c8afb606812`,
  status.json sha256 `9de78ab3667501de30bff76b5504541529cd6bd4f38ef60d3327a7e6f2551031`.
- FRIDAY.service during/after: MainPID 545499 unchanged, NRestarts 0,
  MemoryPeak 693,153,792 (under the 1G cap), zero spike/critical/OOM
  lines during the run. FRIDAY-Voice MainPID 415958 unchanged.

## Per-probe results (scorer, with journal read)

| # | Turn | Silence gap (s) | Limit (s) | Verdict |
|---|------|-----------------|-----------|---------|
| 0 | greeting | 0.56 | 8.0 | PASS |
| 1 | delegation_stratex | -7.59 | 12.0 | PASS (Stratex balance 10,598.85 demo, 30 open / 121 closed) |
| 2 | context_followup | -2.51 | 4.0 | PASS (121 closed, exact) |
| 3 | clock_tokyo | -1.96 | 4.0 | PASS (6:26 AM Tokyo, Mon Dec 7) |
| 4 | memory_remember | -3.94 | 6.0 | latency PASS; scorer content UNVERIFIED (window misalignment) — journal-verified PASS: assistant 21:28:02 UTC "Got it, Boss — locked in: My favorite color is teal…" (journal line 146) |
| 5 | memory_recall | -1.54 | 5.0 | PASS ("Your favorite color is teal.") |
| 6 | goodbye | -2.72 | 4.0 | PASS ("Goodbye, Surendra! Have a wonderful day ahead.") |

Scorer overall: **UNVERIFIED** (alignment DEGRADED: answers arrived out
of order; memory_remember window empty). On journal read all 7 turns
answered correctly inside their latency limits; the UNVERIFIED is the
scorer's windowing, not a voice failure. Reported as
scorer-UNVERIFIED with 6/7 PASS + 1 journal-verified PASS — no
clean-PASS claim.

## Five states

- implemented: N/A (probe-only task, no code change)
- tested: YES (live battery ran end-to-end; scorer UNVERIFIED overall,
  6/7 PASS + memory_remember journal-verified)
- merged: NO (this PR; never merge own PR)
- deployed: N/A
- production-verified: PARTIAL (live voice leg ran in production and
  all turns answered correctly on journal read; scorer overall is
  UNVERIFIED, so no clean production PASS is claimed)

— Muse 7
