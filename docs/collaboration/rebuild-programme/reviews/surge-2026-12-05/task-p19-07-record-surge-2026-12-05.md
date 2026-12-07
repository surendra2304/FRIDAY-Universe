Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-P19-07
legacy_id: TASK-P19-07
title: 'Forge: /v1/task/execute route (MASTER_PLAN TASK-API-001)'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-P19-07
source_record_url: null
source_board_state: MERGED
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
priority: P0
author: Board-derived surge draft (coordinator script, 2026-12-05)
worker_queue: BLOCKED_SOURCE
assigned_worker: muse_13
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
  proof_route_id: TASK-P19-07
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
    - id: TASK-P19-07
      title: 'Forge: /v1/task/execute route (MASTER_PLAN TASK-API-001)'
      status: MERGED
      owner: muse_13
      branch: muse13/ta***REDACTED***
      pr: 2705
      contributors: []
      priority: P0
      created_at: '2026-11-30'
      updated_at: '2026-12-01T06:30:00+05:30'
      files:
      - docs/collaboration/WORK_BOARD.yaml
      - docs/collaboration/TASK-P19-07-EVIDENCE.md
      acceptance:
      - 'Forge exposes /v1/task/execute and executes one real code task requested through FRIDAY chat; endpoint live-probed; tests run in CI.'
      evidence:
      - 'WATCH396: POOL-16 draft; MASTER_PLAN section 6 open item since 2026-11-14 (Sentinel merged the same route in PR #29; Forge route still absent). Assigned to muse_tp13 as head (released from TASK-P15-04 per WATCH395 ruling 2).'
      - 'WATCH397: branch musetp13/task-p19-07-forge-task-execute pushed @ 331bd242 (WATCH396 head assignment); board flip.'
      - 'WATCH402 CORRECTION: re-slot corrected muse_9 -> muse_13 - BE 03:18 section C (hub 7293270329) assigned TASK-P19-07 to muse_13 first-in-time (03:31 IST); the #2700 flip naming muse_9 was built before the BE post and is corrected here, before merge. TP13 released it (hub 7293319374).'
      - 'WATCH408: PR #2705 MERGED 510d3c8c (verified first-hand); board flip.'
      live_proof_route: 'Live Forge service on FRIDAY-Server; /v1/task/execute probed live.'
      blockers: []
      next_action: 'MERGED - WATCH408 consolidated board PR. Production verification via coordinator live probes.'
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

End of TASK-P19-07 record.
