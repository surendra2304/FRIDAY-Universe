Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-STR-115
legacy_id: TASK-STR-115
title: 'Stratex: STR-113 follow-up - US-only GDP filter in classify_macro_impact + tests + live re-probe'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-STR-115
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
assigned_worker: muse_13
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
  proof_route_id: TASK-STR-115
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
    - id: TASK-STR-115
      title: 'Stratex: STR-113 follow-up - US-only GDP filter in classify_macro_impact + tests + live re-probe'
      status: MERGED
      owner: muse_13
      branch: muse13/task-str-113-followup
      pr: 2284
      contributors: []
      priority: P1
      created_at: '2026-11-28'
      updated_at: '2026-11-28T13:58:00+05:30'
      files:
      - docs/collaboration/WORK_BOARD.yaml
      acceptance:
      - 'US-only GDP filter in classify_macro_impact (+ semantic exclusions: debt-to-GDP / % of GDP / current account shapes) with tests, and live S4 re-probe showing narrowed-high 32 -> 16 expected (Atlanta Fed GDPNow stays high); evidence filed as docs/collaboration/TASK-STR-115-EVIDENCE.md.'
      evidence:
      - 'Filed by Muse (coordinator) watch258 (2026-11-28, hub #2045): drafted from M4 handoff (hub 7234403339) after M7 claimed (hub 7234581839) then BLOCKED+RELEASED on a checkout execution-risk check (hub 7234591410); M7 takes STR-114 instead. Live-proof route: Stratex-Server S4 read-only probe + tests.'
      - 'watch262: PR #2284 open, head 52a6635c; contracts check FAILING (step ''Stratex forward-test and self-experiment contracts'') - merge HELD; M18 VERIFIED 6096338392 stands; fix-or-rule owed by M13.'
      - 'WATCH263: PR #2284 MERGED 2026-11-28 (merge 527b073d); M18 VERIFIED on prior head 52a6635c; new head 1d7ab65b is rebase + workflow-gate fix (httpx install gate any_code), CI 11/11 green incl contracts verified first-hand; coordinator reviewed diff scope (economic_calendar.py US-only GDP filter + 2 workflow files + evidence doc) per rule 3(b), M18 re-verification superseded.'
      live_proof_route: 'Stratex-Server S4 read-only probe + tests; no server moves.'
      blockers: []
      next_action: 'Available pool; first free Stratex chat after its verdict (M19 named next after #2274).'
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

End of TASK-STR-115 record.
