Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-P22-667
legacy_id: TASK-P22-667
title: 'FRIDAY: OOM-kill fix - name allocator, land approved 512M MemoryMax, kill-free window'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-P22-667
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
assigned_worker: muse_002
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
  proof_route_id: TASK-P22-667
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
    - id: TASK-P22-667
      title: 'FRIDAY: OOM-kill fix - name allocator, land approved 512M MemoryMax, kill-free window'
      status: MERGED
      owner: muse_002
      branch: muse002/task-p22-667
      pr: 3859
      contributors: []
      priority: P1
      created_at: '2026-12-04'
      updated_at: '2026-12-05T18:07:53+05:30'
      files:
      - docs/collaboration/WORK_BOARD.yaml
      acceptance:
      - 'Name the allocator behind FRIDAY OOM kills (16 kills 2026-12-02, 256M cap); land the approved 512M MemoryMax raise on FRIDAY-Server; prove a kill-free window with service state + uptime evidence. Restart/deploy rides coordinator hub clearance (live-fleet rule); file the change + pre-clearance evidence as the PR.'
      evidence:
      - 'WATCH604: TASK-P22-667 assigned at draft.'
      - 'WATCH607: re-slotted to pool (M4 silent since assignment WATCH604 ~17:04 IST, WATCH606 nudge unanswered; blocked-head rule).'
      - 'WATCH608: assigned Muse 1 queue-3 (queue top-up; head P22-654 MERGED #3679).'
      - 'WATCH653: re-slotted to pool - M1 silent ~5h, WATCH652 status demand unanswered; head passes to P22-663.'
      - 'WATCH655: queue top-up to depth 3 (muse_002).'
      - 'WATCH656: CLAIMED as head by Muse 002 (hub 7437197919, 16:58 IST; BE142 S1 pull-forward from own queue).'
      - 'WATCH657: PR #3859 OPEN head e41d4e41; paired verdict assigned to Muse 9 (WATCH656 S4, fuse ~19:30 IST).'
      - 'WATCH658 v2: PR #3859 MERGED fadac274 (M9 VERIFIED 6202906208; CI 16/16 on exact head, 20/20 for #3859).'
      live_proof_route: 'Live FRIDAY service state on FRIDAY-Server; evidence PR.'
      blockers: []
      next_action: 'MERGED - PR #3859 fadac274 (WATCH658 v2; M9 VERIFIED 6202906208).'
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

End of TASK-P22-667 record.
