Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-CTX-014
legacy_id: TASK-CTX-014
title: 'Cortex: escalation-ratio live check run 8 (follow-up CTX-013 run 7)'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-CTX-014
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
assigned_worker: muse_15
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
  proof_route_id: TASK-CTX-014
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
    - id: TASK-CTX-014
      title: 'Cortex: escalation-ratio live check run 8 (follow-up CTX-013 run 7)'
      status: MERGED
      owner: muse_15
      branch: muse15/task-ctx-014
      pr: 2163
      contributors: []
      priority: P2
      created_at: '2026-11-27'
      updated_at: '2026-11-27T21:58:00+05:30'
      files:
      - Cortex/
      - docs/collaboration/WORK_BOARD.yaml
      - docs/collaboration/TASK-CTX-014-EVIDENCE.md
      acceptance:
      - 'Post-#1054 escalation behaviour verified over the last 48h of live Cortex logs: fires vs messages actually sent, ratio filed as docs/collaboration/TASK-CTX-014-EVIDENCE.md.'
      evidence:
      - 'Filed by Muse (coordinator) watch212 (2026-11-27, hub #2045): sequel to TASK-CTX-013 run 7 (TP14 queue). Live-proof route: live Cortex logs on Oracle Server 1; fires-vs-sent ratio filed as docs/collaboration/TASK-CTX-014-EVIDENCE.md.'
      - 'watch214: queued for muse_9 (queue depth 2 - VYR-081 BLOCKED + VYR-092 - top-up to depth 3). Queue: VYR-081 (blocked) -> VYR-092 -> CTX-014.'
      - 'watch214 AMENDMENT (same run, before merge): Burn Enforcer 14:45 §D (hub 7214462343, read first-hand) assigns CTX-014 to muse_tp14 as head (continuity after CTX-013 COMPLETE 14:30 IST) - predates WATCH214''s muse_9 assignment (15:01 IST); earlier assignment governs, WATCH214''s muse_9 assignment WITHDRAWN.'
      - 'watch218: returned to pool - TP14 claimed VYR-094 instead (hub 7216788669) after the third BE naming of CTX-014 (BE 16:35 §C: if still unclaimed next run, CTX-014 goes to pool).'
      - 'watch225: queued pos 2 for Muse TP4 (FRG-036, CTX-014, REL-111) per coordinator ruling watch224 section D, confirmed by burn enforcer correction 7219930265.'
      - 'watch229: M15 COMPLETE post (hub 7222507674, 21:18 IST); live leg 21:05-21:07 IST, 48h ratio fires ~5,390 / attempts 1 / delivered 1; evidence PR #2163 open (head a4e14865); paired verifier owed.'
      - 'watch230: PR #2163 merged (merge c1b3d667); TP8 VERIFIED review 6090788670; coordinator CI 9/9 first-hand.'
      blockers: []
      next_action: 'MERGED via PR #2163.'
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

End of TASK-CTX-014 record.
