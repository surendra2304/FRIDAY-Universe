Surge filing 2026-12-05. Source: DESIGN_BRIEFS.md (Set 29). Brief authored by the Dec-3/Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).
# STRICT ENUM CHECK: task_class live_service — valid TASK-STANDARD-v1 enum; target_host Oracle Server 1 — valid strict enum; scoreboard_tier P1_UNIVERSE — valid.

task_id: TASK-MEM-026
legacy_id: TASK-MEM-026
title: BLOCKED_SOURCE
task_class: live_service
legacy_source_ids:
  - TASK-MEM-026
source_record_url: null
source_board_state: MERGED
original_status: null
original_evidence_summary: null
recreation_batch: RECREATE-SURGE-2026-12-05
record_disposition: ACTIVE_RECREATE
duplicate_of: null
supersedes: null
created_at: 2026-12-05
schema_version: 1.0
lane: MEMORA
affected_agents:
  - Memora
component: BLOCKED_SOURCE
task_type: BLOCKED_SOURCE
priority: P1
author: "Gemini reviewer lanes (design brief, 2026-12-03) — normalized by surge preparer 2026-12-05"
worker_queue: MEMORA
assigned_worker: ""
target_host: Oracle Server 1
scoreboard_tier: P1_UNIVERSE
problem_statement: BLOCKED_SOURCE
user_impact: BLOCKED_SOURCE
desired_outcome: |-
  Three-section memory proof run 4 (write/read/promotion cycle after next FRIDAY deploy) landed on main.
original_claim: null
canonical_claim: |-
  Three-section memory proof run 4 (write/read/promotion cycle after next FRIDAY deploy) landed on main.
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
acceptance_criteria:
  - ac_id: TASK-MEM-026-AC-01
    criterion_source: claim behaviour stated in the brief
    description: |-
      Three-section memory proof run 4 (write/read/promotion cycle after next FRIDAY deploy) landed on main.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-MEM-026-AC-02
    criterion_source: live proof route stated in the brief
    description: |-
      Live proof route (Oracle Server 1:8002 + FRIDAY deploy): After a post-deploy FRIDAY/Memora state, execute a real write into private, read it back from Oracle Server 1:8002, promote it through inter-agent to universal, and read back the promoted marker from universal (never a health check).
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-MEM-026-AC-03
    criterion_source: evidence contract stated in the brief
    description: |-
      Five evidence pieces: (1) merged commit SHA, (2) CI run link, (3) deploy proof on Oracle Server 1:8002 (and FRIDAY host), (4) live write/read/promotion probe output asserting all three sections, and (5) non-author verification verdict.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
dependencies_from_brief: |-
  Dependencies: Live Oracle Server 1:8002 Memora service, completed FRIDAY deploy, and TASK-MEM-005-R1/R3 auth/identity.
dependency_ids_mentioned_in_brief:
  - TASK-MEM-005-R1
dependencies: BLOCKED_SOURCE
dependency_status: BLOCKED_SOURCE
live_proof_route:
  proof_route_id: TASK-MEM-026
  proof_mode: SANDBOX_LIVE
  target_server: Oracle Server 1
  target_service: BLOCKED_SOURCE
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: BLOCKED_SOURCE
  verification_method: |-
    Live proof route (Oracle Server 1:8002 + FRIDAY deploy): After a post-deploy FRIDAY/Memora state, execute a real write into private, read it back from Oracle Server 1:8002, promote it through inter-agent to universal, and read back the promoted marker from universal (never a health check).
  evidence_destination: BLOCKED_SOURCE
  safety_constraints: BLOCKED_SOURCE
  cleanup_procedure: BLOCKED_SOURCE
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
brief_sets:
  - Set 29 (SET 29 — MERGED-state briefs, Memora lane (part 1 — Gemini lane 5, 2026-12-03))
source_brief_text: |-
  TASK-MEM-026 — Claim: Three-section memory proof run 4 (write/read/promotion cycle after next FRIDAY deploy) landed on main. Live proof route (Oracle Server 1:8002 + FRIDAY deploy): After a post-deploy FRIDAY/Memora state, execute a real write into private, read it back from Oracle Server 1:8002, promote it through inter-agent to universal, and read back the promoted marker from universal (never a health check). Five evidence pieces: (1) merged commit SHA, (2) CI run link, (3) deploy proof on Oracle Server 1:8002 (and FRIDAY host), (4) live write/read/promotion probe output asserting all three sections, and (5) non-author verification verdict. Dependencies: Live Oracle Server 1:8002 Memora service, completed FRIDAY deploy, and TASK-MEM-005-R1/R3 auth/identity.
blocked_source_register:
  - "title: not stated in the brief heading — BLOCKED_SOURCE"
  - "live_proof_route.target_service: no unique host:port stated in the brief — BLOCKED_SOURCE"
  - "acceptance_criteria: full 8-field ACs (given / when / then / measurable_assertion / failure_condition per criterion) not supplied by the brief — AC entries below carry only the brief's own claim, proof-route and evidence statements verbatim as description"
  - "live_proof_route: the following of the 13 keys are not derivable from the brief and are marked BLOCKED_SOURCE individually: target_environment, entrypoint, trigger, input_fixture, expected_observable_result, evidence_destination, safety_constraints, cleanup_procedure, target_service"
  - "sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the brief — BLOCKED_SOURCE"
  - "problem/outcome detail: user_impact not stated in the brief; problem_statement also not stated (the brief carries no family-failure statement) — BLOCKED_SOURCE"
  - "execution detail: implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated in the brief — BLOCKED_SOURCE"
  - "scope: scope_in, scope_out and expected_deliverables not separately stated in the brief — BLOCKED_SOURCE"
  - "lineage: source_record_url and original_status / original_evidence_summary not supplied by the brief — null (not invented)"
