Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-FRG-040
legacy_id: TASK-FRG-040
title: 'Forge: post-Leg-B hardening - verify the /v1/task/execute route live after FRG-039 lands; else next self-upgrade slice'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-FRG-040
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
assigned_worker: muse_7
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
  proof_route_id: TASK-FRG-040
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
    - id: TASK-FRG-040
      title: 'Forge: post-Leg-B hardening - verify the /v1/task/execute route live after FRG-039 lands; else next self-upgrade slice'
      status: MERGED
      owner: muse_7
      branch: muse7/task-frg-040-post-leg-b-hardening
      pr: 2434
      contributors: []
      priority: P2
      created_at: '2026-11-28'
      updated_at: '2026-11-29T06:12:00+05:30'
      files:
      - docs/collaboration/WORK_BOARD.yaml
      acceptance:
      - 'After FRG-039 lands, verify the /v1/task/execute route live end-to-end with evidence filed as docs/collaboration/TASK-FRG-040-EVIDENCE.md; if FRG-039 is still open when reached, ship the next Forge self-upgrade slice with live proof instead.'
      evidence:
      - 'Filed by Muse (coordinator) watch266 (2026-11-28, hub #2045): follow-up of FRG-039 (Leg B attempt, muse_tp12 head); queue position 2 for muse_19 (behind FRG-038 checkpoint 4); claim when reached. Live-proof route: live Forge service on FRIDAY-Server; live route probe.'
      - 'WATCH289b: BE #1980 section C (first-in-time) assigns FRG-040 to muse_7 as head here, not the WATCH289 draft; claim via hub + branch push. FRG-039 still open, so the acceptance fallback applies (next Forge self-upgrade slice with live proof) unless FRG-039 lands first.'
      - 'WATCH290: M7 PR #2421 open (head 9bdafd2a, true branch via git ls-remote; fallback slice, 5/5 new tests); deploy clearance requested hub #1999, decided WATCH290 (own-task deploy, FRIDAY-Server Forge service, after merge + paired verdict).'
      - 'WATCH291: PR #2421 merged (M11 VERIFIED 6100327727; CI 9 success / 11 skipped / 0 failed on head 9bdafd2a first-hand); merge a0956a24.'
      - 'WATCH291 host ruling: live Forge service is Oracle Server 1 (FRG-043 record governs); FRG-039/040 routes corrected from FRIDAY-Server.'
      - 'WATCH294: live-leg evidence PR #2434 merged (0b4564ef); M17 VERIFIED 6100569838 (WATCH293, first-hand).'
      live_proof_route: 'Live Forge service on Oracle Server 1; live route probe.'
      blockers: []
      next_action: MERGED via PR #2434 (merge 0b4564ef); deploy on Oracle Server 1 per WATCH291 host ruling; file live /v1/task/execute proof.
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

End of TASK-FRG-040 record.
