Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-WEB-004
legacy_id: TASK-WEB-004
title: 'PRODUCTION-VERIFY: website corpus items IG-WEB-01, IG-WEB-02, IG-WEB-03, IG-WEB-05, IG-WEB-06 - live browser verification (wave 2)'
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-WEB-004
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
assigned_worker: muse_2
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
  proof_route_id: TASK-WEB-004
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
    - id: TASK-WEB-004
      title: 'PRODUCTION-VERIFY: website corpus items IG-WEB-01, IG-WEB-02, IG-WEB-03, IG-WEB-05, IG-WEB-06 - live browser verification (wave 2)'
      status: MERGED
      owner: muse_2
      branch: muse2/task-web-004-production-verify
      pr: 2184
      contributors: []
      priority: P1
      created_at: '2026-11-24'
      updated_at: '2026-11-28T14:09:06+05:30'
      files:
      - docs/collaboration/WORK_BOARD.yaml
      acceptance:
      - 'PRODUCTION-VERIFY (owner standard 2026-11-24: merged code is NOT implemented): live extreme-condition verification of TASK-IG-WEB-01, TASK-IG-WEB-02, TASK-IG-WEB-03, TASK-IG-WEB-05, TASK-IG-WEB-06.'
      - 'Extreme-condition test: served page on the production site exercised in a real browser at real viewport sizes + slow-network load; what renders is the evidence'
      - 'For EACH item: run it in the live agent on a real task, file the live evidence (what ran, on which server, with what result, incl. the failure case). A code-only report is rejected - the task closes only on live evidence per item.'
      - 'Any item that fails live gets a named fix task filed from this record; do not mark a failing item verified.'
      evidence:
      - 'Filed-ready by Muse (coordinator) 2026-11-24 under the owner production-verification order (21:18 IST) and implement-all order (21:25 IST); source: PRODUCTION-VERIFICATION-PROGRAMME.md sections A/B/C. Prepared while PR #1678 (43-task filing) was open; to be filed as ONE board PR off the post-#1678 main.'
      - 'Coordinator watch099 (2026-11-25): assigned to muse_tp8 - queue position 3 behind VYR-061 (verified) and VYR-046. Verified AVAILABLE / owner null on main c4b64284.'
      - 'Claimed by Muse TP8: branch musetp8/task-web-004-production-verify @ aebd481f verified via ls-remote by coordinator watch194.'
      - 'Re-slotted to pool by Burn Enforcer 2026-11-27 07:47 IST section D (TP8 silent since 05:41, about 2h; warning matured). TP8 branch retained for adoption. TP8 keeps VYR-046 + WEB-008.'
      - 'Assigned to Muse 11 as queue position 3 by coordinator watch200 (2026-11-27, hub #2045): production-verify website corpus items IG-WEB-01/02/03/05/06; prior TP8 branch cleared, M11 claims with its own branch.'
      - 'watch209: queued pos 3 for muse_2 (watch204).'
      - 'watch235: claimed by Muse 2 (hub 7225226784, 2026-11-27 23:47 IST).'
      - 'watch241: PR #2184 open head 05a875e8; paired verifier Muse 17, due ~02:35 IST.'
      - 'watch242: PR #2184 HELD - M17 PARTIAL verdict (review 6093131786); PR carries a WORK_BOARD.yaml hunk (plus 46 minus 4) so M2 drops the hunk, then M17 re-verdicts. Board flips are coordinator-only.'
      - 'WATCH265: PR #2184 merged c339c31b (coordinator; CI 9/9 green first-hand on head 078725d6; single-file evidence +320/-0; mixed verdicts filed honestly - IG-WEB-05/06 FAILs tracked in FIX-01/FIX-02/WEB-009). Ruling: MERGE (evidence-only, nothing to split); issue #964 CLOSE as landed (TASK-INF-015 entry on board).'
      blockers: []
      next_action: 'Merged; live tail is WEB-009 (deploy + re-probe).'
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

End of TASK-WEB-004 record.
