Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-P22-639
legacy_id: TASK-P22-639
title: 'REL-096: restore protected backup bundles on S2 (095329Z + 101035Z)'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-P22-639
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
assigned_worker: muse_tp8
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
  proof_route_id: TASK-P22-639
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
    - id: TASK-P22-639
      title: 'REL-096: restore protected backup bundles on S2 (095329Z + 101035Z)'
      status: MERGED
      owner: muse_tp8
      branch: musetp8/task-p22-639-timeout-fix
      pr: 3675
      contributors: []
      priority: P0
      created_at: '2026-12-04'
      updated_at: '2026-12-04T22:01:12+05:30'
      files:
      - docs/collaboration/WORK_BOARD.yaml
      acceptance:
      - 'Re-run the backup job on S2, re-pin successors, verify both protected bundles exist with hashes; file restore evidence.'
      evidence:
      - 'WATCH599 draft (REL-096 URGENT; S2 protected bundle 101035Z GONE, HOLD pair both gone - TP8 hub 7407132385, BE93 S6, WATCH598 S5).'
      - 'WATCH599: head assignment to Muse TP8 (P22-599 in review; restore is the live head).'
      - 'WATCH601: TP8 CLAIM hub 7408303227 (15:38 IST); branch musetp8/task-p22-639-rel-096-restore @ 9017b57b verified via ls-remote; backup job run 47301886030 FAILED - investigating failure cause before re-run.'
      - 'WATCH605: PR #3666 MERGED e224819f (TP4 VERIFIED review 6188384519, first/only, inside fuse; CI 15/15 green on head e5c470c2; evidence-only 1 file +96/-0 - verifies the FAILURE evidence, not a fix; workflow file at c9b0100d confirms command_timeout 30m at lines 109/233). Task stays CLAIMED: timeout fix + re-dispatch owed.'
      - 'WATCH606: TP8 timeout-fix PR #3675 OPEN (head febf3ba7, branch musetp8/task-p22-639-timeout-fix @ main ad04179f; 1 file +2/-2); TP8 self-check hub 7411185959. Verdict assignment rides the WATCH606 package.'
      - 'WATCH607: PR #3675 MERGED 87874f03 (M17 VERIFIED review 6188917242, first/only, inside ~19:00 fuse; CI 15/15 green on head febf3ba7; diff audited first-hand: fleet-backup.yml command_timeout 30m->90m on the two slow steps, +2/-2). Re-dispatch leg owed before VERIFIED.'
      - 'WATCH612: re-dispatch-failure evidence PR #3701 MERGED a0e1c916 (M8 VERIFIED 6192087711, first/only, inside ~22:00 fuse; CI 15/15 on head 8a62eff5; 1 file +81/-0; determination stands: 90m fix NOT sufficient - S1 DPY-4011 + S2 fleet-state legs failed; diagnosis owed before re-run).'
      live_proof_route: 'Live S2 backup job + bundle listing with hashes; evidence PR.'
      blockers: []
      next_action: 'MERGED - PR #3675 merged 87874f03 (WATCH607); TP8 re-dispatch owed.'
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

End of TASK-P22-639 record.
