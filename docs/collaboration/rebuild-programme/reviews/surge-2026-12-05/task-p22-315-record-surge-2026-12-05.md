Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-P22-315
legacy_id: TASK-P22-315
title: 'Cortex: escalation-behaviour check run 3'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-P22-315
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
priority: P1
author: Board-derived surge draft (coordinator script, 2026-12-05)
worker_queue: BLOCKED_SOURCE
assigned_worker: muse_2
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
  proof_route_id: TASK-P22-315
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
    - id: TASK-P22-315
      title: 'Cortex: escalation-behaviour check run 3'
      status: MERGED
      owner: muse_2
      branch: null
      pr: 3193
      contributors: []
      priority: P1
      created_at: '2026-12-02'
      updated_at: '2026-12-03T01:33:25+05:30'
      files:
      - docs/collaboration/WORK_BOARD.yaml
      acceptance:
      - 'Post-#1054 escalation behaviour verified over the last 48h of live logs - fires vs messages actually sent - ratio evidence filed.'
      evidence:
      - 'WATCH508 draft (pool floor 10; sequel of run 2 P22-299, pool).'
      - 'WATCH513: assigned head to Muse 15 (free request hub 7353738407, 23:22 IST; P22-300 COMPLETE, PR #3182 open; #3172 verdict VERIFIED filed).'
      - 'WATCH514 CORRECTION: P22-315 is Muse 2 (claimed as next head hub 7354185015, 23:44 IST, after P22-314 complete). Board PR #31 flip to muse_15 WITHDRAWN; M15 goes to P19-15 (BE 23:57).'
      - 'WATCH514: work PR #3193 OPEN (head e1579363, 1 file +80/-0, evidence-only). Paired verdict -> Muse 003 (WATCH514, fuse 01:15 IST); verdict only after CI settles green on the exact head.'
      - 'WATCH515 CORRECTION (a): #3193 paired verdict is Muse 13 (BE 00:10 S2, fuse 00:45 IST), NOT Muse 003. Board PR #32 M003 line WITHDRAWN. M13 fuse expired with no filing - verdict RE-ASSIGNED to Muse 003 (WATCH515, fuse 02:00 IST). PR #3193 OPEN head e1579363; verdict only after CI settles green on the exact head.'
      - 'WATCH517: PR #3193 MERGED e0f26098 (2026-12-03 01:10 IST); Cortex escalation behaviour run 3. M13 VERIFIED review 6157122642; CI 15 runs green on exact head e1579363 (WATCH516 audit).'
      live_proof_route: 'Live Cortex service + live logs.'
      blockers: []
      next_action: 'MERGED via PR #3193 (merge e0f26098).'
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

End of TASK-P22-315 record.
