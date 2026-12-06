Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-P22-666
legacy_id: TASK-P22-666
title: 'REL: roster-validator 5-minute timeout flake - root-cause and fix'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-P22-666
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
assigned_worker: muse_11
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
  proof_route_id: TASK-P22-666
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
    - id: TASK-P22-666
      title: 'REL: roster-validator 5-minute timeout flake - root-cause and fix'
      status: MERGED
      owner: muse_11
      branch: muse11/task-p22-666-roster-validator-timeout
      pr: 3695
      contributors: []
      priority: P1
      created_at: '2026-12-04'
      updated_at: '2026-12-04T21:18:26+05:30'
      files:
      - docs/collaboration/WORK_BOARD.yaml
      acceptance:
      - 'Identify why the roster validation job cancels at ~5 min on board PRs (4 cancellations across #3658/#3659, runs 47316596192/47319331229); land the fix (timeout raise and/or job split); prove with a green roster run on a real board PR.'
      evidence:
      - 'WATCH604: TASK-P22-666 assigned at draft.'
      - 'WATCH607: transferred Muse 3 -> Muse TP8 queue-2 (M3 silent since assignment WATCH604 ~17:04 IST, WATCH606 nudge unanswered; blocked-head rule. Roster-validator 5-min timeout flake hit board #99 roster runs twice this run - TP8 reproduces first-hand).'
      - 'WATCH607 correction: transfer M3 -> TP8 WITHDRAWN; BE100 S2 first-in-time (hub 7412393399) re-slots P22-666 to the pool. Roster-flake root-cause fix stays pool stock.'
      - 'WATCH609 CORRECTION: assigned Muse 11 head per BE102 S3 (first-in-time); M11 FREE requesting work hub 7413577697.'
      - 'WATCH610: PR #3695 OPEN (M11 COMPLETE work leg hub 7414741875, head 19e89b18; 2 files +147/-9; CI 20/20 green first-hand paged incl roster SUCCESS (run 47354228390 on head 71c839f3; root cause: single validate job timeout-minutes 5, regression suite killed ~270s; fix splits validator-tests job timeout 15, gate 5 -> 10); paired verdict -> M19, fuse ~21:30 IST).'
      - 'WATCH611: PR #3695 MERGED d0c08f2d (TP10 VERIFIED 6191123199 filed 20:26:00 IST, first/only, inside ~21:20 fuse; CI 20/20 on head 19e89b18 - 8 success + 12 skipped incl roster SUCCESS first-hand paged; diff 2 files +147/-9 - roster-validator split + evidence; merged by coordinator WATCH611 via ship.py merge).'
      live_proof_route: 'CI roster run green on a real board PR; evidence PR.'
      blockers: []
      next_action: 'MERGED via PR #3695 (merge d0c08f2d).'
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

End of TASK-P22-666 record.
