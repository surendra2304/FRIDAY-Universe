Surge filing 2026-12-05. Source: DESIGN_BRIEFS.md (Set 32). Brief authored by the Dec-3/Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).
# STRICT ENUM CHECK: task_class live_service — valid TASK-STANDARD-v1 enum in form, but a NORMALIZED INFERENCE by the surge preparer (inferred from the brief's "live target servers" and real functional requests); the brief does not state a task_class — labelled per the 2026-12-06 batch-gate REVISE fix; target_host Oracle Server 2 — valid strict enum; scoreboard_tier None — BLOCKED_SOURCE.

task_id: TASK-VAL-002
legacy_id: TASK-VAL-002
title: BLOCKED_SOURCE
task_class: live_service
legacy_source_ids:
  - TASK-VAL-002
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
target_host: Oracle Server 2
scoreboard_tier: BLOCKED_SOURCE
problem_statement: BLOCKED_SOURCE
user_impact: BLOCKED_SOURCE
desired_outcome: |-
  Fleet validation completes per-agent real-request acceptance while monitoring Server 2 disk headroom. Against the live target servers (Oracle Server 2 and fleet agents, never a health check alone), execute real functional requests per agent and record live Server 2 disk space.
original_claim: null
canonical_claim: |-
  Fleet validation completes per-agent real-request acceptance while monitoring Server 2 disk headroom. Against the live target servers (Oracle Server 2 and fleet agents, never a health check alone), execute real functional requests per agent and record live Server 2 disk space.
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
  - ac_id: TASK-VAL-002-AC-01
    criterion_source: claim behaviour stated in the brief
    description: |-
      Fleet validation completes per-agent real-request acceptance while monitoring Server 2 disk headroom. Against the live target servers (Oracle Server 2 and fleet agents, never a health check alone), execute real functional requests per agent and record live Server 2 disk space.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-VAL-002-AC-02
    criterion_source: evidence contract stated in the brief
    description: |-
      File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
dependencies_from_brief: Depends on Oracle Server 2 disk headroom and agent availability.
dependencies: BLOCKED_SOURCE
dependency_status: BLOCKED_SOURCE
live_proof_route:
  proof_route_id: TASK-VAL-002
  proof_mode: BLOCKED_SOURCE
  target_server: Oracle Server 2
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
  - Set 32 (SET 32 — MERGED-state briefs, other bucket (Gemini lane 3, 2026-12-03))
source_brief_text: |-
  TASK-VAL-002 (MERGED) — Fleet validation completes per-agent real-request acceptance while monitoring Server 2 disk headroom. Against the live target servers (Oracle Server 2 and fleet agents, never a health check alone), execute real functional requests per agent and record live Server 2 disk space. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe output, and a non-author independent_verdict. Depends on Oracle Server 2 disk headroom and agent availability.
blocked_source_register:
  - "title: not stated in the brief heading — BLOCKED_SOURCE"
  - "lane / worker_queue / priority / scoreboard_tier: lane not derivable from the brief, its set heading, or the task-ID prefix — BLOCKED_SOURCE"
  - "live_proof_route.target_service: no unique host:port stated in the brief — BLOCKED_SOURCE"
  - "acceptance_criteria: full 8-field ACs (given / when / then / measurable_assertion / failure_condition per criterion) not supplied by the brief — AC entries below carry only the brief's own claim, proof-route and evidence statements verbatim as description"
  - "live_proof_route: the following 11 of the 13 keys are not derivable from the brief and are marked BLOCKED_SOURCE individually: proof_mode, target_environment, entrypoint, trigger, input_fixture, expected_observable_result, evidence_destination, safety_constraints, cleanup_procedure, verification_method, target_service"
  - "sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the brief — BLOCKED_SOURCE"
  - "problem/outcome detail: user_impact not stated in the brief; problem_statement also not stated (the brief carries no family-failure statement) — BLOCKED_SOURCE"
  - "execution detail: implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated in the brief — BLOCKED_SOURCE"
  - "scope: scope_in, scope_out and expected_deliverables not separately stated in the brief — BLOCKED_SOURCE"
  - "lineage: source_record_url and original_status / original_evidence_summary not supplied by the brief — null (not invented)"
  - "task_class: live_service is a NORMALIZED INFERENCE by the surge preparer (from the brief's 'live target servers' and real functional requests); the brief does not state a task_class — labelled per the 2026-12-06 batch-gate REVISE verdict"
