Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-P22-766
legacy_id: TASK-P22-766
title: 'IntelX: diagnose DPY-4011 recurrence (4 occurrences) + fix'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-P22-766
source_record_url: null
source_board_state: DEPLOYED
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
priority: P1
author: Board-derived surge draft (coordinator script, 2026-12-05)
worker_queue: BLOCKED_SOURCE
assigned_worker: muse_9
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
  proof_route_id: TASK-P22-766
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
    - id: TASK-P22-766
      title: 'IntelX: diagnose DPY-4011 recurrence (4 occurrences) + fix'
      status: DEPLOYED
      owner: muse_9
      branch: muse9/task-p22-766
      pr: 3809
      contributors: []
      priority: P1
      created_at: '2026-12-05'
      updated_at: '2026-12-05T16:47:00+05:30'
      files:
      - docs/collaboration/WORK_BOARD.yaml
      acceptance:
      - 'Diagnose DPY-4011 (4th occurrence per M12 cycle-100 probe, stated not diagnosed); fix the cause or file the proven root cause with the smallest safe fix; live re-probe proves no recurrence across cycles; file evidence PR.'
      evidence:
      - 'WATCH631 draft (pool floor 10; M12 self-check hub 7430447085: DPY-4011 recurred 2x in-window, 3rd/4th occurrences overall).'
      - 'WATCH644: #3809 OPEN (M9; ver M19, fuse ~13:55 IST).'
      - 'WATCH647: #3809 MERGED e0404bcb (M13 VERIFIED 6201584976, filed 13:39 IST).'
      - 'WATCH652: DEPLOYED - M9 deploy leg executed (hub 7436272652): S6 IntelX session.py 2e0f020c->32265fad (== merged main), /health database: connected, DPY-4011 0 + ERROR 0 since restart; production-verified PARTIAL, re-probe owed.'
      - 'WATCH653-CORR: M12 probe 23 live verification (hub 7436564603): IntelX restarted 10:10:58Z, deployed session.py check_database_health() retries once (PR #3809 fix) in the running tree; watches re-polled, outbox unchanged; re-probe window continues for production-verified.'
      - 'WATCH654: M9 deploy leg EXECUTED 15:42 IST (hub 7436272652) - S6 IntelX intelx/db/session.py 2e0f020c->32265fad (== merged main), backup session.py.bak-m9-766-20261205 kept; re-probe owed for production-verified.'
      live_proof_route: 'Live IntelX on S1 via bridge run_shell under standing clearance 7200564540; evidence PR.'
      blockers: []
      next_action: 'DEPLOYED - PR #3809 e0404bcb; M9 deploy executed (WATCH652); re-probe owed for production-verified.'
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

End of TASK-P22-766 record.
