Board-derived redesign draft — surge filing 2026-12-05. Source: docs/collaboration/WORK_BOARD.yaml (board of record, FRIDAY-Universe main; snapshot_at 2026-12-05T21:13:54+05:30, board #145). Substance = the board record's own fields carried verbatim (full board block under board_record_verbatim); everything the board does not state is marked BLOCKED_SOURCE — nothing invented.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).

task_id: TASK-UI-FONTS-001
legacy_id: TASK-UI-FONTS-001
title: Dashboard webfonts were never deployed — .gitignore exception-ordering fix (ZAI Agent 1)
task_class: BLOCKED_SOURCE
legacy_source_ids:
- TASK-UI-FONTS-001
source_record_url: null
source_board_state: VERIFIED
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
assigned_worker: zai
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
  proof_route_id: TASK-UI-FONTS-001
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
    - id: "TASK-UI-FONTS-001"
      title: "Dashboard webfonts were never deployed — .gitignore exception-ordering fix (ZAI Agent 1)"
      status: "VERIFIED"
      merge_note: "Direct commit 0fe3ea4 on main. Deployed by Fleet CD run for 0fe3ea4 (Server 1 SUCCESS). Fonts verified serving in production."
      owner: "zai"
      branch: "main (single-branch flow)"
      pr: null
      claim_comment_url: "https://github.com/surendra2304/FRIDAY-Universe/issues/35#issuecomment-6842902784"
      files:
        - ".gitignore"
        - "FRIDAY/ui/out/_next/static/media/**"
      defect: "Every production dashboard load 404'd the export's hashed webfonts: .gitignore lines media/ and **/media/ re-ignored FRIDAY/ui/out/_next/static/media/ even though the earlier !FRIDAY/ui/out/** exception intended to ship it. In gitignore semantics a re-negation must come AFTER the ignoring rule to win, so the Inter / Space Grotesk woff2 files (and the hashed favicon) were never committed; the dashboard rendered with system fallback fonts — a large part of why the site read as plain to the owner."
      acceptance:
        - "Narrow re-negation for the export's media dir placed after the media/ block; no other media path (uploads, renders) changes."
        - "Fonts tracked and deployed; verified serving."
      evidence:
        - "Production: both preloaded woff2 now 200 font/woff2 (0c89a48fa5027cee… and 83afe278b6a6bb3c…); identified via a Playwright response probe that caught the two 404s on every load."
        - "CI on 0fe3ea4: all gates green (Deploy Server 1 SUCCESS, Secret Scanning SUCCESS, test/docker/contracts SUCCESS, both monorepo validators SUCCESS, Lighthouse SUCCESS)."
      blockers: []
      next_action: "Complete and live-verified."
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

End of TASK-UI-FONTS-001 record.
