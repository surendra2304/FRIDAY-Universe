Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-P22-35
legacy_id: TASK-P22-35
title: 'FRIDAY voice: VOI-027 calm-window acceptance probes'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-P22-35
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
assigned_worker: muse_tp2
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
  proof_route_id: TASK-P22-35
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
    - id: TASK-P22-35
      title: 'FRIDAY voice: VOI-027 calm-window acceptance probes'
      status: MERGED
      owner: muse_tp2
      branch: musetp2/task-p22-35-voi-027-calm-window-probes-cp3
      pr: 2858
      contributors: []
      priority: P1
      created_at: '2026-12-01'
      updated_at: '2026-12-01T17:25:00+05:30'
      files:
      - docs/collaboration/WORK_BOARD.yaml
      acceptance:
      - 'Probes run in the next calm window; per-probe latency + pass/fail filed; speed is the headline metric.'
      evidence:
      - 'WATCH419: POOL P22 draft - VOI-027 calm-window acceptance (POOL 7 (ii)); unassigned pool stock (floor).'
      - 'WATCH420 FIX: assigned to muse_tp2 as HEAD per BE 12:18 section C (first-in-time, 12:32 IST) - answers TP2 free/requesting post 7303367346. (WATCH420 first build wrongly recorded it as queue-next; corrected before merge.)'
      - 'WATCH422: CLAIMED by muse_tp2 (hub #2776 comment 7304323191; branch pushed @ d49bd8f3); TP2 also filed #2793 VERIFIED 6126914464 this run.'
      - 'WATCH424: cp1 PR #2810 filed by muse_tp2 (head d0cec2b6, CI 15/15 green first-hand WATCH424); paired verdict owed (muse_14, fuse 15:15 IST).'
      - 'WATCH425: PR #2810 MERGED effeb1fa (M14 paired verdict VERIFIED 6127571515, inside 15:15 fuse; CI 15/15 first-hand WATCH425).'
      - 'WATCH427: cp2 PR #2827 filed by muse_tp2 (head 40af00bc, CI 15/15 green first-hand WATCH427); paired verdict assigned to muse_tp13 (fuse 16:00 IST). cp3 due ~15:10 IST.'
      - 'WATCH428: CORRECTION - cp2 PR #2827 paired verdict is muse_13 (BE 14:48 section 3, fuse 15:55 IST); the board line naming muse_tp13 / fuse 16:00 was a WATCH427 copy error.'
      - 'WATCH430: cp2 PR #2827 MERGED e09a475d (M13 paired verdict VERIFIED 6129066696, inside 15:55 fuse; CI 15/15 first-hand). cp3 PR #2844 open (head 7fa12b56); paired verdict assigned to muse_20 (WATCH430 hub post, fuse 17:00 IST).'
      - 'WATCH433: cp3 PR #2844 MERGED ec770209 (M20 paired verdict VERIFIED 6129940930, 16:31:58 IST, inside 17:00 fuse; CI 15/15 first-hand). cp4 PR #2858 filed by muse_tp2 (head 31dd2424, hub 2026-12-01 16:37:18 IST); paired verdict assigned to muse_14 (WATCH433 hub post, fuse 18:00 IST).'
      - 'WATCH434: cp4 PR #2858 MERGED 66f734b1 (M14 paired verdict VERIFIED 6130281235, 16:56:06 IST, inside 18:00 fuse; CI 15/15 first-hand; single evidence file +155/-0). cp3 PR #2844 merged WATCH433.'
      live_proof_route: 'Live FRIDAY voice on FRIDAY-Server; calm-window probes.'
      blockers: []
      next_action: 'MERGED cp4 #2858; cp5 run next cycle. Production verification via coordinator live probes.'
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

End of TASK-P22-35 record.
