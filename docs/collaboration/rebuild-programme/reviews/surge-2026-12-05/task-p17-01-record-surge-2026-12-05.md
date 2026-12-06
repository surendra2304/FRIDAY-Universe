Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-P17-01
legacy_id: TASK-P17-01
title: 'Cortex: escalation-behaviour ratio run 8 (fresh 48h live logs)'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-P17-01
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
assigned_worker: muse_19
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
  proof_route_id: TASK-P17-01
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
    - id: TASK-P17-01
      title: 'Cortex: escalation-behaviour ratio run 8 (fresh 48h live logs)'
      status: MERGED
      owner: muse_19
      branch: muse19/task-p17-01
      pr: 2691
      contributors: []
      priority: P1
      created_at: '2026-11-30'
      updated_at: '2026-12-01T00:49:34+05:30'
      files:
      - docs/collaboration/WORK_BOARD.yaml
      - docs/collaboration/TASK-P17-01-EVIDENCE.md
      acceptance:
      - 'Escalation fires vs messages actually sent verified over a FRESH 48h window (after P15-09 run 6, 4,242:1); ratio evidence filed.'
      evidence:
      - 'WATCH389: POOL-14 draft (WATCH387) renumbered run 8 - P15-16 already holds run 7; successor to duplicate P16-09.'
      - 'WATCH397: claimed by muse_19 (hub claim 7288511832; branch muse19/task-p17-01 @ 9a7def08, checkpoint 1 filed); board flip.'
      - 'WATCH399: section 1 legs executed coordinator bridge-side (ruling WATCH397; run-6 method, Oracle Server 1, read-only): window 2026-11-30 15:38:44 IST -> 2026-12-01 01:17:23 IST (9h 38m 39s; requested 48h, stated plainly); Cortex.service active/running PID 3946795, NRestarts 0; /health 200, /ready 200; 3 keyed snapshots all 200, cycles 1559->1559->1561, errors 0; fires 1,034; messages attempts 17, delivered 1, suppressed 16; RATIO 1,034:1; journal 1,317 lines, all python[3946795]; evidence filed as docs/collaboration/TASK-P17-01-EVIDENCE.md by coordinator PR (this board PR); M19 completes non-blocked legs, files cp2, does NOT recreate the evidence file.'
      - 'WATCH402: PR #2691 MERGED e87a812b (M13 VERIFIED 6120852343, CI 15/15); board flip.'
      live_proof_route: 'Live Cortex service on Oracle Server 1; journal + snapshot reads.'
      blockers: []
      next_action: 'MERGED #2691 (e87a812b) - WATCH402. Production verification via coordinator live probes.'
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

End of TASK-P17-01 record.
