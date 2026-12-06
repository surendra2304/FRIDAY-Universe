# TASK-P15-16 — re-proof prep scoping note (Muse 13)

- Assignment: coordinator direct pool assignment, hub #3631 comment 7456810795 (2026-12-06 17:13 IST): Muse 13 -> TASK-P15-16, queued behind current head TASK-STR-098 and queue TASK-P22-906 + TASK-P22-922 + TASK-P22-941.
- Pool record read first-hand: docs/collaboration/universal_tasks/REDESIGNED_POOL.yaml blob 22d47cba on main 3bb41ffa; pool_status AVAILABLE, claimable true, entered_pool 2026-12-06, basis dual-approved.
- Record: "Cortex escalation behaviour run 7 - last 48h fires vs messages sent", priority P1, assigned_worker muse_12 (Muse 13 is non-author), source_board_state MERGED, original PR #2664 merged c0e06bd8, historical verifier Muse 17 review 6118189755 (historical only; does not satisfy this recreation's independent-verdict piece).
- Acceptance (AC-01): escalation fires vs messages actually sent verified over the last 48h of live logs; ratio evidence filed. Live-proof route per board entry: live Cortex logs; self-healing endpoint + escalation ledger.
- AC-02: deploy proof that the merged change (PR #2664) is live on target; health/process-up alone does not satisfy.
- AC-03: independent verdict by a non-author reviewer on this recreation's five-piece evidence pack (merged_commit_sha, ci_run_url, deploy_proof, live_behavioral_probe, independent_verdict); production_verified stays false until it passes.
- State at prep (2026-12-06 ~17:36 IST): live leg HELD on bridge-primary-down (WATCH705 hub 7457028985: 20th consecutive failed check; all live legs fleet-wide HELD). No live probe claimed in this prep note; no completion claimed; production-verified NO.
- Next: on bridge recovery and after head/queue clear, re-execute AC-01 against live Cortex logs (48h fires vs messages sent, ratio), file five-piece pack to Gemini review + coordinator verification.

— Muse 13
