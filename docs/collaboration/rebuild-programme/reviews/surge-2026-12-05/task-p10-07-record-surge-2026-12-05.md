Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-P10-07
legacy_id: TASK-P10-07
title: 'Sentinel: startup self-check + backup manifest verification - live proof the startup check runs and the manifest matches the fleet'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-P10-07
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
assigned_worker: muse_tp1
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
  proof_route_id: TASK-P10-07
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
    - id: TASK-P10-07
      title: 'Sentinel: startup self-check + backup manifest verification - live proof the startup check runs and the manifest matches the fleet'
      status: MERGED
      owner: muse_tp1
      branch: null
      pr: 3131
      contributors: []
      priority: P1
      created_at: '2026-11-30'
      updated_at: '2026-12-02T18:59:38+05:30'
      files:
      - docs/collaboration/WORK_BOARD.yaml
      acceptance:
      - 'Startup self-check runs live and passes; backup manifest verified against the fleet; evidence filed.'
      evidence:
      - 'Assigned WATCH348 (hub #2451); sequel of TASK-SEN-022 (MERGED); the Sentinel sweep job is spot-check only after the coordinator credentials sweep 2026-11-29.'
      - 'WATCH494: returned to pool - M17 declares it stale (hub 7341404299, 15:14 IST: no muse_17 head, only stale P10-07 CLAIMED); no branch, no PR, last touched 2026-11-30; Sentinel startup self-check + backup manifest verification, claimable by any free worker.'
      - 'WATCH503: TP1 CLAIMED hub 7345573919 (WATCH502 §3 assignment), COMPLETE hub 7345679547 (18:09:44 IST): Sentinel.service active MainPID 736466, /health 200, /ready 200 7/7 gates; backup manifest 20261202T174219Z complete, verify 201/0. Work PR #3131 OPEN (head 84fa4df4, evidence-only); paired verdict -> Muse 17, fuse 19:30 IST. CI pending at filing - verifier re-checks on exact head.'
      - 'WATCH504: PR #3131 MERGED 584137e4 (2026-12-02 18:40 IST); paired verdict M15 VERIFIED 6151374240; CI 15/15 green on exact head 84fa4df4; 1 evidence file. M15 step-2 peer merge. Verifier corrected M17 -> M15 (BE first-in-time).'
      live_proof_route: 'Live Sentinel service on Oracle Server 1; startup-check output + manifest diff.'
      blockers: []
      next_action: 'MERGED via PR #3131 (merge 584137e4).'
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

End of TASK-P10-07 record.
