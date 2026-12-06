Surge filing 2026-12-05. Source: DESIGN_BRIEFS.md (Set 34). Brief authored by the Dec-3/Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).
# STRICT ENUM CHECK: task_class live_service — valid TASK-STANDARD-v1 enum; target_host FRIDAY-Server — valid strict enum; scoreboard_tier None — BLOCKED_SOURCE.

task_id: TASK-P19-08
legacy_id: TASK-P19-08
title: BLOCKED_SOURCE
task_class: live_service
legacy_source_ids:
  - TASK-P19-08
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
lane: BLOCKED_SOURCE
affected_agents: BLOCKED_SOURCE
component: BLOCKED_SOURCE
task_type: BLOCKED_SOURCE
priority: BLOCKED_SOURCE
author: "Gemini reviewer lanes (design brief, 2026-12-03) — normalized by surge preparer 2026-12-05"
worker_queue: BLOCKED_SOURCE
assigned_worker: ""
target_host: FRIDAY-Server
scoreboard_tier: BLOCKED_SOURCE
problem_statement: BLOCKED_SOURCE
user_impact: BLOCKED_SOURCE
desired_outcome: |-
  Inference executes provider failover cleanly during simulated outage drill run 2 on FRIDAY-Server:8001 so live completion traffic continues without unhandled errors.
original_claim: null
canonical_claim: |-
  Inference executes provider failover cleanly during simulated outage drill run 2 on FRIDAY-Server:8001 so live completion traffic continues without unhandled errors.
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
  - ac_id: TASK-P19-08-AC-01
    criterion_source: claim behaviour stated in the brief
    description: |-
      Inference executes provider failover cleanly during simulated outage drill run 2 on FRIDAY-Server:8001 so live completion traffic continues without unhandled errors.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-P19-08-AC-02
    criterion_source: live proof route stated in the brief
    description: |-
      Once deployed, the live probe triggers or simulates a provider failure against Inference on FRIDAY-Server:8001 and verifies a real completion request falls back or fails cleanly rather than calling a health endpoint.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-P19-08-AC-03
    criterion_source: evidence contract stated in the brief
    description: |-
      To pass or fail once deployed, the record must file a merged commit SHA, CI run URL, deploy proof on FRIDAY-Server:8001, a live behavioural probe of failover drill run 2, and a non-author independent verdict.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
dependencies_from_brief: "Dependencies: TASK-INF-LLM-002 and TASK-INF-008."
dependency_ids_mentioned_in_brief:
  - TASK-INF-008
  - TASK-INF-LLM-002
dependencies: BLOCKED_SOURCE
dependency_status: BLOCKED_SOURCE
live_proof_route:
  proof_route_id: TASK-P19-08
  proof_mode: SANDBOX_LIVE
  target_server: FRIDAY-Server
  target_service: BLOCKED_SOURCE
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: BLOCKED_SOURCE
  verification_method: |-
    Once deployed, the live probe triggers or simulates a provider failure against Inference on FRIDAY-Server:8001 and verifies a real completion request falls back or fails cleanly rather than calling a health endpoint.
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
  - Set 34 (SET 34 — MERGED-state briefs, Inference + IntelX lanes, part 2 (Gemini lane 2, 2026-12-03))
source_brief_text: |-
  Inference executes provider failover cleanly during simulated outage drill run 2 on FRIDAY-Server:8001 so live completion traffic continues without unhandled errors. Once deployed, the live probe triggers or simulates a provider failure against Inference on FRIDAY-Server:8001 and verifies a real completion request falls back or fails cleanly rather than calling a health endpoint. To pass or fail once deployed, the record must file a merged commit SHA, CI run URL, deploy proof on FRIDAY-Server:8001, a live behavioural probe of failover drill run 2, and a non-author independent verdict. Dependencies: TASK-INF-LLM-002 and TASK-INF-008.
blocked_source_register:
  - "title: not stated in the brief heading — BLOCKED_SOURCE"
  - "lane / worker_queue / priority / scoreboard_tier: lane not derivable from the brief, its set heading, or the task-ID prefix — BLOCKED_SOURCE"
  - "live_proof_route.target_service: no unique host:port stated in the brief — BLOCKED_SOURCE"
  - "acceptance_criteria: full 8-field ACs (given / when / then / measurable_assertion / failure_condition per criterion) not supplied by the brief — AC entries below carry only the brief's own claim, proof-route and evidence statements verbatim as description"
  - "live_proof_route: the following of the 13 keys are not derivable from the brief and are marked BLOCKED_SOURCE individually: target_environment, entrypoint, trigger, input_fixture, expected_observable_result, evidence_destination, safety_constraints, cleanup_procedure, target_service"
  - "sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the brief — BLOCKED_SOURCE"
  - "problem/outcome detail: user_impact not stated in the brief; problem_statement also not stated (the brief carries no family-failure statement) — BLOCKED_SOURCE"
  - "execution detail: implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated in the brief — BLOCKED_SOURCE"
  - "scope: scope_in, scope_out and expected_deliverables not separately stated in the brief — BLOCKED_SOURCE"
  - "lineage: source_record_url and original_status / original_evidence_summary not supplied by the brief — null (not invented)"
