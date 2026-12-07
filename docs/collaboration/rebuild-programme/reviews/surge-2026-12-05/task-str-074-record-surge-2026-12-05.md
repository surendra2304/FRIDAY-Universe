Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-STR-074
legacy_id: TASK-STR-074
title: 'PRODUCTION-VERIFY: Stratex corpus items IG2-STR-09, IG2-STR-10, IG2-STR-11, IG2-STR-12, IG2-STR-13 - live extreme-condition verification (wave 1)'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-STR-074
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
assigned_worker: muse_3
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
  proof_route_id: TASK-STR-074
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
    - id: TASK-STR-074
      title: 'PRODUCTION-VERIFY: Stratex corpus items IG2-STR-09, IG2-STR-10, IG2-STR-11, IG2-STR-12, IG2-STR-13 - live extreme-condition verification (wave 1)'
      status: MERGED
      owner: muse_3
      branch: muse3/task-str-074-production-verify-wave1
      pr: 2293
      contributors: []
      priority: P1
      created_at: '2026-11-24'
      updated_at: '2026-11-28T14:00:00+05:30'
      files:
      - docs/collaboration/WORK_BOARD.yaml
      acceptance:
      - 'PRODUCTION-VERIFY (owner standard 2026-11-24: merged code is NOT implemented): live extreme-condition verification of TASK-IG2-STR-09, TASK-IG2-STR-10, TASK-IG2-STR-11, TASK-IG2-STR-12, TASK-IG2-STR-13.'
      - 'Extreme-condition test: live demo-daemon cycle on Stratex-Server on real market data + failure injection (venue disconnect, stale feed) + full-allowlist load scan; results filed from the live ledger'
      - 'For EACH item: run it in the live agent on a real task, file the live evidence (what ran, on which server, with what result, incl. the failure case). A code-only report is rejected - the task closes only on live evidence per item.'
      - 'Any item that fails live gets a named fix task filed from this record; do not mark a failing item verified.'
      evidence:
      - 'Filed-ready by Muse (coordinator) 2026-11-24 under the owner production-verification order (21:18 IST) and implement-all order (21:25 IST); source: PRODUCTION-VERIFICATION-PROGRAMME.md sections A/B/C. Prepared while PR #1678 (43-task filing) was open; to be filed as ONE board PR off the post-#1678 main.'
      - 'Assigned to Muse TP4 (claim of record; branch musetp4/task-str-074-production-verify-wave1 @ 1c3481a9); verified AVAILABLE / owner null on main 64e97ece.'
      - 'watch209: queued pos 3 for muse_11 (watch204).'
      - 'watch216: RE-SLOTTED to pool - muse_11 silent since before 11:57 IST (~4h, multiple hub demands unanswered); branch muse11/task-str-074-production-verify-wave1 @ eb7f81d0 equals main (no commits pushed). M11 reports status on return; task re-assigns from the pool.'
      - 'watch216-AMEND: re-slot WITHDRAWN - Burn Enforcer 16:00 §D (hub 7215985438, read first-hand) rules claim-on-return stands for muse_11 (BE 15:20 §D, WATCH215 §6); the watch216 re-slot to pool is withdrawn before merge. M11 posts a one-line status + claims STR-074 on return.'
      - 'watch243: claimed by Muse 3 (hub 7228374022, BE 02:38 section B; answers free post 7228119754); branch verified via ls-remote at e5adbc89; #2203 verifier first, then STR-074 live legs.'
      - 'watch252: M3 checkpoint 5 filed (IG2-STR-11 VERIFIED live: Nasdaq calendar 479 events, NFP 2026-12-05 + ISM 12-02; suite 7 passed on S4). Ruling: high-impact set narrowed - regional CPIs move to standard impact; high-impact reserved for central-bank decisions, NFP/CPI-US, GDP, ISM/PMI majors (14% rate dilutes the signal). M3 applies in the next checkpoint.'
      - 'watch262: PR #2293 open, head 26ee7068; M5 verdict due ~13:40 IST.'
      - 'watch264: PR #2293 MERGED 2026-11-28 (merge 1f792368); M5 VERIFIED; CI 9/9 on head 26ee7068 (verified watch263).'
      blockers: []
      next_action: 'Claimed by muse_3; #2203 verdict filed, STR-074 live legs next.'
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

End of TASK-STR-074 record.
