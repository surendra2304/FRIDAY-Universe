Surge filing 2026-12-05. Source: DESIGN_BRIEFS.md (Set 12). Brief authored by the Dec-3/Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).
# STRICT ENUM CHECK: task_class live_service — valid TASK-STANDARD-v1 enum; target_host Oracle Server 1 — valid strict enum; scoreboard_tier P1_UNIVERSE — valid.

task_id: TASK-COR-CRM-LIVE-01
legacy_id: TASK-COR-CRM-LIVE-01
title: BLOCKED_SOURCE
task_class: live_service
legacy_source_ids:
  - TASK-COR-CRM-LIVE-01
source_record_url: null
source_board_state: null
original_status: null
original_evidence_summary: null
recreation_batch: RECREATE-SURGE-2026-12-05
record_disposition: ACTIVE_RECREATE
duplicate_of: null
supersedes: null
created_at: 2026-12-05
schema_version: 1.0
lane: CORTEX
affected_agents:
  - Cortex
component: BLOCKED_SOURCE
task_type: BLOCKED_SOURCE
priority: P2
author: "Gemini reviewer lanes (design brief, 2026-12-03) — normalized by surge preparer 2026-12-05"
worker_queue: CORTEX
assigned_worker: ""
target_host: Oracle Server 1
scoreboard_tier: P1_UNIVERSE
problem_statement: BLOCKED_SOURCE
user_impact: BLOCKED_SOURCE
desired_outcome: |-
  Cortex executes a real end-to-end CRM workflow—creating or updating a contact, moving a deal across pipeline stages, and reading back the persisted CRM state—without stubbed or unverified store writes.
original_claim: null
canonical_claim: |-
  Cortex executes a real end-to-end CRM workflow—creating or updating a contact, moving a deal across pipeline stages, and reading back the persisted CRM state—without stubbed or unverified store writes.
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
  - ac_id: TASK-COR-CRM-LIVE-01-AC-01
    criterion_source: claim behaviour stated in the brief
    description: |-
      Cortex executes a real end-to-end CRM workflow—creating or updating a contact, moving a deal across pipeline stages, and reading back the persisted CRM state—without stubbed or unverified store writes.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-COR-CRM-LIVE-01-AC-02
    criterion_source: live proof route stated in the brief
    description: |-
      The live proof route runs a real contact/deal/pipeline sequence against Cortex on Oracle Server 1:8009 (using client timeouts ≥30s) and reads back the resulting contact, deal, and pipeline stage records rather than calling /health.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-COR-CRM-LIVE-01-AC-03
    criterion_source: evidence contract stated in the brief
    description: |-
      To complete, the task must file a merged commit SHA, CI run URL, deploy proof on Oracle Server 1:8009, a live behavioural probe showing end-to-end CRM mutation and state read-back, and a non-author independent verdict.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
dependencies_from_brief: "Dependencies: TASK-CTX-001 and Oracle Server 1 persistent storage."
dependency_ids_mentioned_in_brief:
  - TASK-CTX-001
dependencies: BLOCKED_SOURCE
dependency_status: BLOCKED_SOURCE
live_proof_route:
  proof_route_id: TASK-COR-CRM-LIVE-01
  proof_mode: SANDBOX_LIVE
  target_server: Oracle Server 1
  target_service: "Oracle Server 1:8009"
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: BLOCKED_SOURCE
  verification_method: |-
    The live proof route runs a real contact/deal/pipeline sequence against Cortex on Oracle Server 1:8009 (using client timeouts ≥30s) and reads back the resulting contact, deal, and pipeline stage records rather than calling /health.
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
  - Set 12 (SET 12)
source_brief_text: |-
  Cortex executes a real end-to-end CRM workflow—creating or updating a contact, moving a deal across pipeline stages, and reading back the persisted CRM state—without stubbed or unverified store writes. The live proof route runs a real contact/deal/pipeline sequence against Cortex on Oracle Server 1:8009 (using client timeouts ≥30s) and reads back the resulting contact, deal, and pipeline stage records rather than calling /health. To complete, the task must file a merged commit SHA, CI run URL, deploy proof on Oracle Server 1:8009, a live behavioural probe showing end-to-end CRM mutation and state read-back, and a non-author independent verdict. Dependencies: TASK-CTX-001 and Oracle Server 1 persistent storage.
blocked_source_register:
  - "title: not stated in the brief heading — BLOCKED_SOURCE"
  - "acceptance_criteria: full 8-field ACs (given / when / then / measurable_assertion / failure_condition per criterion) not supplied by the brief — AC entries below carry only the brief's own claim, proof-route and evidence statements verbatim as description"
  - "live_proof_route: the following of the 13 keys are not derivable from the brief and are marked BLOCKED_SOURCE individually: target_environment, entrypoint, trigger, input_fixture, expected_observable_result, evidence_destination, safety_constraints, cleanup_procedure"
  - "sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the brief — BLOCKED_SOURCE"
  - "problem/outcome detail: user_impact not stated in the brief; problem_statement also not stated (the brief carries no family-failure statement) — BLOCKED_SOURCE"
  - "execution detail: implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated in the brief — BLOCKED_SOURCE"
  - "scope: scope_in, scope_out and expected_deliverables not separately stated in the brief — BLOCKED_SOURCE"
  - "lineage: source_record_url and original_status / original_evidence_summary not supplied by the brief — null (not invented)"
