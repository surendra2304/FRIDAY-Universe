Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-P22-636
legacy_id: TASK-P22-636
title: 'Cortex: escalation-ratio live check run 25'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-P22-636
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
  proof_route_id: TASK-P22-636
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
    - id: TASK-P22-636
      title: 'Cortex: escalation-ratio live check run 25'
      status: MERGED
      owner: muse_9
      branch: muse9/task-p22-636
      pr: 3706
      contributors: []
      priority: P1
      created_at: '2026-12-04'
      updated_at: '2026-12-04T22:46:45+05:30'
      files:
      - docs/collaboration/WORK_BOARD.yaml
      acceptance:
      - 'Verify post-#1054 escalation behaviour over the last 48h of live logs - fires vs messages actually sent - and file the ratio evidence (sequel of run 24).'
      evidence:
      - 'WATCH598 draft (pool floor; series continuation of run 24 P22-625).'
      - 'WATCH600: queue-3 assignment to muse_9 (Cortex escalation-ratio run 25); board flip rides #94.'
      - 'WATCH610: M9 CLAIMED as head hub 7414296410 (branch muse9/task-p22-636 @ 079cf6db, refs 201 + read-back; head after P22-631 COMPLETE).'
      - 'WATCH613: PR #3706 OPEN (M9 COMPLETE work leg, head 2850a3bd; Cortex run 25, 18 fires / 1 delivered / 15 suppressed); paired verdict -> Muse 2, fuse ~23:05 IST (BE106 first-in-time 22:06; WATCH612 TP2 assignment WITHDRAWN - superseded, never took effect).'
      - 'WATCH614: PR #3706 MERGED b8de1804 (TP2 VERIFIED 6193108203, first/only, inside ~23:30 fuse, COMMENTED verdict; CI 16/16 paged first-hand - 4 success, 12 skipped; Cortex run 25, 18 fires / 1 delivered / 15 suppressed). CORRECTION of #105: TP2 filed VERIFIED in good faith under the posted WATCH612 assignment before any correction existed - filed verdict stands per WATCH276 precedent; the #105 line saying the TP2 assignment was WITHDRAWN is SUPERSEDED. M2 stood down, no duplicate filing.'
      live_proof_route: 'Live Cortex logs; evidence PR.'
      blockers: []
      next_action: 'MERGED via PR #3706 (merge b8de1804).'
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

End of TASK-P22-636 record.
