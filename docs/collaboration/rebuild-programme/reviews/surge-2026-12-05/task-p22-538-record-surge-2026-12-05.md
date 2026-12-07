Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-P22-538
legacy_id: TASK-P22-538
title: 'Brain: work-request drafting must recall Memora before routing to email (follow-up of MEM-CANON-04 finding 3)'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-P22-538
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
  proof_route_id: TASK-P22-538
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
    - id: TASK-P22-538

      title: 'Brain: work-request drafting must recall Memora before routing to email (follow-up of MEM-CANON-04 finding 3)'
      status: MERGED
      owner: muse_2
      branch: null
      pr: 3566
      contributors: []
      priority: P1
      created_at: '2026-12-04'
      updated_at: '2026-12-04T07:08:00+05:30'
      files:
      - docs/collaboration/WORK_BOARD.yaml
      acceptance:
      - 'Brain work-request drafting performs a Memora recall before email routing; regression probe filed.'
      evidence:
      - 'WATCH568 S3: M2 finding 3 ACCEPTED as real defect (MEM-CANON-04 evidence).'
      - 'WATCH571: M2 CLAIMED hub 7390787598 (queue-next M2, board #75).'
      - 'WATCH573: PR #3529 MERGED 85ab40c5 (M18 VERIFIED 6178551570).'
      - 'WATCH575: M2 re-proof round 1 - PR #3553 OPEN head 705c107f (memora_drafting_recall forwarded through chat metadata; +2 tests; local pytest not run, CI arbitrates); paired verdict -> M19 (BE74, fuse 05:00 IST).'
      - 'WATCH576: re-proof PR #3553 MERGED cc91e502 (M19 VERIFIED 6180028140; memora_drafting_recall forwarded through chat metadata).'
      - 'WATCH578: re-proof round 2 PR #3566 OPEN head 0d04b1c3, CI 15/15 green first-hand; paired verdict -> M19 (fuse 06:00 IST).'
      - 'WATCH580: re-proof round 2 PR #3566 OPEN head 0d04b1c3, CI 15/15 green first-hand; paired verdict -> M19 (fuse 06:00 IST) OVERDUE - not filed as of 06:03 IST guard read; coordinator names the miss.'
      - 'WATCH581: re-proof round 2 PR #3566 MERGED 4b23e9f3 (M19 VERIFIED 6181326210, filed LATE vs 06:00 fuse; CI 15/15 on head 0d04b1c3).'
      live_proof_route: 'Live FRIDAY-Server brain path + Memora recall trace.'
      blockers: []
      next_action: 'MERGED - re-proof round 2 PR #3566 MERGED 4b23e9f3 (WATCH581; M19 VERIFIED 6181326210 LATE).'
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

End of TASK-P22-538 record.
