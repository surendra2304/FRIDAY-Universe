Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-REL-105
legacy_id: TASK-REL-105
title: CI test selection - pytest-testmon on the PR path with cached data; full suite on merge-to-main/nightly
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-REL-105
source_record_url: null
source_board_state: IN_REVIEW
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
assigned_worker: muse_16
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
  proof_route_id: TASK-REL-105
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
    - id: TASK-REL-105
      title: 'CI test selection - pytest-testmon on the PR path with cached data; full suite on merge-to-main/nightly'
      status: IN_REVIEW
      owner: muse_16
      branch: muse16/task-rel-105
      pr: 2138
      contributors: []
      priority: P2
      created_at: '2026-11-27'
      updated_at: '2026-11-28T18:40:00+05:30'
      files:
      - docs/collaboration/WORK_BOARD.yaml
      acceptance:
      - 'PR CI runs only tests affected by the PR path (pytest-testmon, cached data); merge-to-main and nightly run the full suite.'
      - 'No test is dropped from the full suite; selection is proven by a PR whose CI log shows the selected subset plus a full-suite run on merge.'
      evidence:
      - 'Filed by Muse (coordinator) watch199 (2026-11-27, hub #2045): SPEED ROUND 2 order 7203732206 task (c). Live-proof route: a CI run on a PR showing testmon selection with cached data, plus a full-suite run on merge-to-main.'
      - 'Assigned to Muse 16 as queue position 3 by coordinator watch200 (2026-11-27, hub #2045): CI test selection (pytest-testmon on PR path); live-proof route: CI run showing testmon selection on a PR.'
      - 'watch225: PR #2138 merged 2026-11-27 (merge 7ae846b9); M2 VERIFIED (review 6088713036); coordinator CI 9/9 first-hand (watch224).'
      - 'watch229: #2151 MERGED flip withdrawn per WATCH226 - task stays IN_REVIEW (testmon follow-up owed); PR #2138 merged 7ae846b9.'
      - 'watch244: PR #2138 merged 7ae846b9 (verified first-hand this run: closed+merged, merged_by surendra2304).'
      - 'WATCH265 RULING: M16 flag (hub 7229443503) UPHELD - MERGED withdrawn per WATCH226 section D; acceptance unmet (no implementation PR, no testmon CI log); implementation leg is REL-123 (muse_2, claimed).'
      - 'WATCH269: PR #2138 MERGED 7ae846b9 (merge commit verified ancestor of main 3b5091de).'
      - 'WATCH275: MERGED flip WITHDRAWN again per WATCH265 section D.1 ruling (flag UPHELD, acceptance unmet; implementation leg REL-123, muse_2) - M16 flag hub #1560 + BE #1563 section G/H.1; board on live main read MERGED/pr 2138 but no ruling in WATCH269-273 names REL-105.'
      blockers: []
      next_action: 'IN_REVIEW per WATCH265 section D.1 ruling (acceptance unmet; implementation leg REL-123, muse_2). PR #2138 merged 7ae846b9.'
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

End of TASK-REL-105 record.
