Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-P22-504
legacy_id: TASK-P22-504
title: 'Stratex: merge S1 4 broker SL/TP closes into the canonical book + re-file forward P&L'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-P22-504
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
assigned_worker: muse_4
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
  proof_route_id: TASK-P22-504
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
    - id: TASK-P22-504

      title: 'Stratex: merge S1 4 broker SL/TP closes into the canonical book + re-file forward P&L'
      status: MERGED
      owner: muse_4
      branch: muse4/task-p22-504-stratex-s1-closes-merge
      pr: 3467
      contributors: []
      priority: P1
      created_at: '2026-12-03'
      updated_at: '2026-12-03T21:02:46+05:30'
      files:
      - docs/collaboration/WORK_BOARD.yaml
      acceptance:
      - 'S1 4 closes (ETHUSDT + XLMUSDT + BTCUSDT + VETUSDT, booked with empty order IDs and 0.0 PnL) merged into the Stratex-Server canonical ledger with venue-governed values; forward-window P&L re-filed; single-authorship re-verified.'
      evidence:
      - 'WATCH559 draft (ledger-reconciliation follow-up owed since 2026-12-03; S1 units masked, Stratex-Server sole authority). Head M4 - replacement for withdrawn BE P22-234 (duplicate of P22-385 MERGED #3327).'
      - 'WATCH560: NUDGE - M4 has not claimed the head nor the #3451 verdict (BE 19:12, fuse 20:15) 30+ min after assignment; one hub nudge posted WATCH560.'
      - 'WATCH561: PR #3467 OPEN head cada303f, CI 15/15 first-hand (3 success / 12 skipped). Paired verdict M2, fuse 21:00 IST (BE 20:04 S2).'
      - 'WATCH562: PR #3467 MERGED 4fdce294 (merge response merged:true). M2 VERIFIED review 6172643156 (COMMENTED 20:45 IST, inside 21:00 fuse; non-author, author M4; BE 20:04 S2 governs). CI 15/15 first-hand (3 success / 12 skipped).'
      live_proof_route: 'Stratex-Server ledger + Binance venue records (userTrades/income); read-only venue calls + ledger write on Stratex-Server.'
      blockers: []
      next_action: 'MERGED - PR #3467 MERGED 4fdce294 (WATCH562; M2 VERIFIED 6172643156).'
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

End of TASK-P22-504 record.
