Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-STR-FWD-011
legacy_id: TASK-STR-FWD-011
title: 'Sleeve _book_close hardening: a CLOSED OANDA trade record with no closeTime AND no averageClosePrice must never be booked as a fallback $0.00 fill (trade 470)'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-STR-FWD-011
source_record_url: null
source_board_state: IN_REVIEW
original_status: null
original_evidence_summary: null
recreation_batch: RECREATE-SURGE-2026-12-05
record_disposition: ACTIVE_RECREATE
duplicate_of: null
supersedes: null
created_at: '2026-12-05'
schema_version: '1.0'
lane: BLOCKED_SOURCE
affected_agents: BLOCKED_SOURCE
component: BLOCKED_SOURCE
task_type: BLOCKED_SOURCE
priority: BLOCKED_SOURCE
author: Board-derived surge draft (coordinator script, 2026-12-05)
worker_queue: BLOCKED_SOURCE
assigned_worker: muse_ai
target_host: BLOCKED_SOURCE
scoreboard_tier: BLOCKED_SOURCE
problem_statement: BLOCKED_SOURCE
user_impact: BLOCKED_SOURCE
desired_outcome: BLOCKED_SOURCE
original_claim: null
canonical_claim: BLOCKED_SOURCE
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE
estimated_worker_hours: BLOCKED_SOURCE
size_band: BLOCKED_SOURCE
sizing_rationale: BLOCKED_SOURCE
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: BLOCKED_SOURCE
test_fixtures: BLOCKED_SOURCE
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: BLOCKED_SOURCE
acceptance_criteria: BLOCKED_SOURCE
dependencies: BLOCKED_SOURCE
dependency_status: BLOCKED_SOURCE
live_proof_route:
  proof_route_id: TASK-STR-FWD-011
  proof_mode: BLOCKED_SOURCE
  target_server: BLOCKED_SOURCE
  target_service: BLOCKED_SOURCE
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: BLOCKED_SOURCE
  verification_method: BLOCKED_SOURCE
  evidence_destination: BLOCKED_SOURCE
  safety_constraints: BLOCKED_SOURCE
  cleanup_procedure: BLOCKED_SOURCE
board_record_verbatim: |2
    - id: TASK-STR-FWD-011

      title: "Sleeve _book_close hardening: a CLOSED OANDA trade record with no closeTime AND no averageClosePrice must never be booked as a fallback $0.00 fill (trade 470)"
      status: IN_REVIEW
      owner: muse_ai
      pr: null
      evidence:
        - "VERDICT (a) (~/workspace/usdjpy-discrepancy/STATE.md): trade 470 (USDJPY LONG 15 @ 159.691, OANDA demo sleeve) was booked BROKER_CLOSE at $0.00 on 2026-11-16T13:08:45Z from a CLOSED record carrying NO close fields — exit_time is the time.time() fallback (12.9us BEFORE the ledger append's own timestamp, impossible for a broker closeTime), exit_price = the open price via the averageClosePrice->price fallback, realized = 0.0 via the realizedPL->0 fallback. Direct OANDA probe 2026-11-17 ~11:35 IST (~/workspace/fwd-probe-1117c/STATE.md): the leg is STILL OPEN (uPnL -0.0546); the sleeve's own_trades {} means it will never book the real close. The leg sat unmanaged from 13:08:45Z (only its broker SL/TP stood guard). The latched unrecorded_close alert is UNRELATED (legacy BTCUSDT fill rejection, Nov 14) — the fallback booking raised no alert at all."
        - "FIX (this PR): in Stratex/oanda_demo/sleeve_runner.py _book_close, CLOSED + no closeTime AND no averageClosePrice takes the record-unavailable path (unrecorded_close alert latched, return False, trade stays in own_trades for retry) — never a fallback fill. CLOSED + exactly one close field still books, with the missing field's fallback logged loudly (WARNING). CLOSED + both fields books byte-identically to before."
        - "TESTS: Stratex/tests/test_fwd011_sleeve_close_hardening.py — 5 tests (no-fields direct refusal + no fill + alert latched; no-fields retention across run_once; full-fields byte-identical booking; closeTime-only flagged price fallback; closePrice-only flagged time fallback). A/B: on pristine main 4/5 fail (the full-fields regression guard passes on both by design); on the branch 5/5 pass. Neighbour suite Stratex/tests/test_fwd002_sleeve.py: 26/26 pass on the branch."
      next_action: "Coordinator: supervisor-review + merge via the serial lane, then Fleet CD deploy; post-deploy, confirm via the sleeve journal that a future empty-fields CLOSED record latches unrecorded_close and retries instead of booking, and flip VERIFIED with that evidence. (Out of scope here by design: the trade-470 ledger correction row, which waits for venue truth, and any management action on the live leg.)"
status: DRAFT
claimable: false
implemented: false
tested: false
merged: false
deployed: false
production_verified: false
evidence:
  merged_commit_sha: EVIDENCE-PENDING
  ci_run_url: EVIDENCE-PENDING
  deploy_proof: EVIDENCE-PENDING
  live_behavioral_probe: EVIDENCE-PENDING
  independent_verdict: EVIDENCE-PENDING
blocked_source_register:
- 'task_class / target_host / scoreboard_tier: not stated in the board entry in strict-enum form — BLOCKED_SOURCE'
- 'title: carried verbatim from the board entry'
- 'acceptance_criteria: the board entry''s acceptance prose (where present) is carried verbatim inside board_record_verbatim; full 8-field ACs are not supplied by the board — BLOCKED_SOURCE'
- 'live_proof_route: the 13-key route is not supplied by the board — all keys BLOCKED_SOURCE'
- 'sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the board entry — BLOCKED_SOURCE'
- 'execution detail: problem_statement, user_impact, desired_outcome, canonical_claim, scope_in, scope_out, expected_deliverables, implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated as standard fields in the board entry (any prose the board carries is preserved verbatim in board_record_verbatim) — BLOCKED_SOURCE'
- 'lane / worker_queue / component / task_type: not stated in the board entry — BLOCKED_SOURCE (board owner carried to assigned_worker, board status to source_board_state, board priority to priority, verbatim)'
- 'lineage: source_record_url, original_status and original_evidence_summary not supplied by the board — null (not invented)'

End of TASK-STR-FWD-011 record.
