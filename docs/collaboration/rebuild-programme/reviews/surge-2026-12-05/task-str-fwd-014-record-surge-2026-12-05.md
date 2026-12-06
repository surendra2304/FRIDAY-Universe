Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-STR-FWD-014
legacy_id: TASK-STR-FWD-014
title: 'untracked_position alert cleared on a FAILED venue read: OandaExchangeAdapter lacks get_positions_or_none, so the sweep''s FWD-007 clear guard never engages for the oanda venue'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-STR-FWD-014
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
priority: BLOCKED_SOURCE
author: Board-derived surge draft (coordinator script, 2026-12-05)
worker_queue: BLOCKED_SOURCE
assigned_worker: muse_ai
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
  proof_route_id: TASK-STR-FWD-014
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
    - id: TASK-STR-FWD-014

      title: "untracked_position alert cleared on a FAILED venue read: OandaExchangeAdapter lacks get_positions_or_none, so the sweep's FWD-007 clear guard never engages for the oanda venue"
      status: IN_REVIEW
      owner: muse_ai
      pr: null
      evidence:
        - "FOUND 2026-11-17 by the orphan census (~/workspace/orphan-census/STATE.md): measurement_alerts.json shows untracked_position INACTIVE, updated 2026-11-17T03:27:26Z, count 12, since 2026-11-15T22:10:07Z — it cleared inside the 03:07Z venue_unhealthy window (OANDA reads failing) while OANDA trade 470 (USDJPY LONG 15 @ 159.691) was still open and untracked by any owner (census-verified still open hours later; the only orphan across all venues)."
        - "ROOT CAUSE (code read at 64ca017a): the daemon sweep in Stratex/autonomy/run_daemon.py clears the alert only when sweep_complete and zero untracked found (TASK-STR-FWD-007), and a venue read signals failure only via get_positions_or_none() returning None. Only BinanceFuturesAdapter implements that method; OandaExchangeAdapter does not, so the sweep fell back to OANDA get_positions(), which returns [] on ANY failure (no credentials, or _get_account()/_request() -> None on HTTP error) — a failed read indistinguishable from a genuinely flat account. FWD-007's tests never exercised the path (their stub adapter defines get_positions_or_none)."
        - "FIX: OandaExchangeAdapter.get_positions_or_none() added, mirroring the Binance contract (None = state unknown: no creds / account read failed; [] = genuinely flat); get_positions() delegates and keeps its exact legacy contract ([] on failure) for existing callers. The sweep itself is unchanged — its FWD-007 guard now engages for OANDA. Other or_none call sites already treat None as unknown (verified: multi_venue_engine adoption skip, reconciler live_cache 'Unknown state (API failure) is NOT flat', telegram _flatten_all)."
        - "TESTS (Stratex/tests/test_fwd014_untracked_alert_integrity.py, 11 tests driving the REAL adapter through the daemon sweep): fixed tree 11/11 pass; regression ring (fwd007, oanda_demo, oanda_forward_activation, oanda_practice_guard, position_attribution, trust001, fwd003 lane) 122/122 pass. A/B: pristine adapter + new tests = 7 fail / 4 pass — both failed-read daemon tests fail (the sweep clears the alert: the production defect reproduced) and all 5 or_none contract tests fail; the (b) untracked-stays-latched, (c) flat-clears, (d) tracked-clears and legacy-contract pins pass on pristine as designed. Pristine ring without the new file: 111/111."
      next_action: "Supervisor review, then merge via the serial lane. Post-deploy verification: on Server 1, confirm the deployed oanda_adapter.py blob matches this PR and watch measurement_alerts.json through the next OANDA venue_unhealthy window — untracked_position must stay ACTIVE while trade 470 (or any untracked position) remains open; flip VERIFIED with that evidence."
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

End of TASK-STR-FWD-014 record.
