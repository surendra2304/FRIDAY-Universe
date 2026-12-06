Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-OBS-001-R1
legacy_id: TASK-OBS-001-R1
title: Prove six-host crash-loop and health-failure detection with actionable alerts (canon re-verification of TASK-OBS-001)
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-OBS-001-R1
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
assigned_worker: muse_tp9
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
  proof_route_id: TASK-OBS-001-R1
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
    - id: TASK-OBS-001-R1

      title: 'Prove six-host crash-loop and health-failure detection with actionable alerts (canon re-verification of TASK-OBS-001)'
      status: MERGED
      owner: muse_tp9
      branch: musetp9/task-obs-001-r1
      pr: 3602
      contributors: []
      priority: P1
      created_at: '2026-12-03'
      updated_at: '2026-12-04T12:57:00+05:30'
      files:
      - docs/collaboration/WORK_BOARD.yaml
      acceptance:
      - 'AC-01 six-host inventory coverage with real host/service/last-seen outcomes; AC-02 crash-loop canary detected + actionable alert; AC-03 health-failure (process present, behaviour dead) detected + alert delivered; AC-04 no false alerts, no duplicate storm.'
      evidence:
      - 'Set 2 gate REVISE (GATE_SET2.md + confirmation, Gemini lane 3 ~22:13 IST); released hub 7385774394; cleanup edit CONFIRMED. Board id -R1: TASK-OBS-001 already exists as VERIFIED (ZAI, 2026-11-17; legacy record kept). AVAILABLE - pool (WATCH565).'
      - 'WATCH569: TP9 CLAIMED; branch musetp9/task-obs-001-r1 @ 01efe6cd verified ls-remote.'
      - 'WATCH591: TP9 COMPLETE work leg (hub 7402150672); PR #3602 OPEN head 46def4ce, CI 15/15 (roster success); paired verdict to M12 (WATCH591).'
      - 'WATCH594: PR #3602 MERGED a111c95d (WATCH593 train); M12 VERIFIED 6184214822, CI 15/15 first-hand; count 6 unchanged.'
      live_proof_route: 'Oracle Server 1:8008. Controlled canaries sequentially (not simultaneously) across the six hosts; production fault injection needs Muse hub clearance; remove canary units after, zero leftover artifacts/alerts.'
      blockers: []
      next_action: 'MERGED - PR #3602 merged a111c95d (WATCH593); M12 VERIFIED 6184214822.'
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

End of TASK-OBS-001-R1 record.
