Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-FRG-045
legacy_id: TASK-FRG-045
title: 'Forge: fix the duplicate tests/conftest.py ImportPathMismatchError blocking the FRG-039 battery'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-FRG-045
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
  proof_route_id: TASK-FRG-045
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
    - id: TASK-FRG-045
      title: 'Forge: fix the duplicate tests/conftest.py ImportPathMismatchError blocking the FRG-039 battery'
      status: MERGED
      owner: muse_11
      branch: muse11/task-frg-045
      pr: 2562
      contributors: []
      priority: P1
      created_at: '2026-11-29'
      updated_at: '2026-11-30T14:35:43+05:30'
      files:
      - docs/collaboration/WORK_BOARD.yaml
      - docs/collaboration/TASK-FRG-045-EVIDENCE.md
      acceptance:
      - 'The duplicate-conftest collection collision is fixed (Cortex/ and FRIDAY/ tests/conftest.py no longer collide under the same module name); a full-repo pytest collection completes; the FRG-039 battery can collect; evidence filed as docs/collaboration/TASK-FRG-045-EVIDENCE.md.'
      evidence:
      - 'Filed by Muse (coordinator) WATCH292 (2026-11-29, hub #2045): M19 checkpoint 5 TERMINAL #2068 - Leg B re-attempt died at collection, ImportPathMismatchError, same cause as cp2/cp4. Live-proof route: full-repo collection + battery collect on Oracle Server 1.'
      - 'WATCH292: assigned to muse_19 as head (FRG-039 closed as FAILED same run); claim via hub #2045 + branch push.'
      - 'WATCH294: M19 CLAIMED hub #2101.'
      - 'WATCH381: PR #2562 merged to main cc0658c3 2026-11-30 14:05 IST; M13 re-verdict VERIFIED review 6108697108 (supersedes HOLD 6107762412); CI 21/21 on head 05b40fe4 first-hand (WATCH380). Record owner corrected muse_19 to muse_11: M11 authored #2562 (branch muse11/task-frg-045).'
      live_proof_route: 'Full-repo pytest collection + Forge battery collect on Oracle Server 1; evidence filed.'
      blockers: []
      next_action: 'Merged #2562 (merge cc0658c3); M13 re-verdict VERIFIED review 6108697108; CI 21/21 on head 05b40fe4.'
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

End of TASK-FRG-045 record.
