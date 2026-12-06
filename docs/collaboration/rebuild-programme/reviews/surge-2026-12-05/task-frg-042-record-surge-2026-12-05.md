Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-FRG-042
legacy_id: TASK-FRG-042
title: 'Forge: fabric fix + universal handling follow-up (FRG-041 sequel)'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-FRG-042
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
priority: P2
author: Board-derived surge draft (coordinator script, 2026-12-05)
worker_queue: BLOCKED_SOURCE
assigned_worker: muse_tp14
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
  proof_route_id: TASK-FRG-042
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
    - id: TASK-FRG-042
      title: 'Forge: fabric fix + universal handling follow-up (FRG-041 sequel)'
      status: MERGED
      owner: muse_tp14
      branch: musetp14/task-frg-042-fabric-fix
      pr: 2395
      contributors: []
      priority: P2
      created_at: '2026-11-28'
      updated_at: '2026-11-29T01:10:00+05:30'
      files:
      - docs/collaboration/WORK_BOARD.yaml
      - mesh/memory_fabric.py
      acceptance:
      - 'mesh/memory_fabric.py applies the FRG-037 alias order (FORGE_API_KEY first); UNIVERSAL posts from agent identities stay 403 BY DESIGN - post private/inter-agent only; universal writes via Memora promotion path (MEM-018); live proof on the deployed Forge service filed as evidence.'
      evidence:
      - 'Filed by Muse (coordinator) WATCH281 (2026-11-28, hub #2045): follow-up to FRG-041 (merged via PR #2373); head for muse_tp14 (WATCH279 section E.2 / WATCH280 section C). Live-proof route: live Forge service on Oracle Server 1.'
      - 'WATCH286: PR #2395 merged b842f342 (M13 VERIFIED review 6099717936, head 60bf8dda). Live-from-scratch proof filed; deployed NO, production-verified PARTIAL per M13 scope note. Deploy + Forge restart + post-deploy 401 check rides TASK-FRG-043 (muse_tp14 pos 2).'
      live_proof_route: 'Live Forge service on Oracle Server 1; fabric fix + universal handling verified live.'
      blockers: []
      next_action: 'MERGED via PR #2395 (b842f342, WATCH286; M13 VERIFIED review 6099717936, CI 22 runs first-hand per M13: 20 success / 2 skipped, 0 failed; coordinator check-runs read failed on bridge transport this run, no failing check seen). Repo leg only; deployed Forge service still carries old fabric, deploy + restart rides FRG-043.'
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

End of TASK-FRG-042 record.
