Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation pending)
# Assessed group state: 0/24 READY; CERTIFY — evidence reconciliation and independent verdict pending
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum (from member execution metadata in source).
# target_host: Oracle Server 1 — valid strict enum; source execution metadata says 'Oracle Server 1' (group table: Oracle Server 1:8006). Note: TASK-STANDARD-v1 strict enum value is 'Oracle Server 1', not 'Oracle Server 1:8006'.
# scoreboard_tier: P1_UNIVERSE — valid tier (from member execution metadata in source).
# priority: BLOCKED_SOURCE — no priority stated in the member design or group context in source.

task_id: TASK-REL-019-CERTIFY-R1
legacy_id: TASK-REL-019
title: "Task-status truthfulness across all modes"
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-REL-019
source_record_url: null
source_board_state: null
original_status: null
original_evidence_summary: null
recreation_batch: RECREATE-SURGE-2026-12-05
record_disposition: ACTIVE_RECREATE
duplicate_of: null
supersedes: null
created_at: "2026-12-05"
schema_version: "1.0"

# Ownership
lane: FORGE
affected_agents:
  - FORGE
component: BLOCKED_SOURCE
task_type: BLOCKED_SOURCE
priority: BLOCKED_SOURCE
author: ChatGPT
worker_queue: FORGE
assigned_worker: ""

# Host and scoreboard
target_host: Oracle Server 1
scoreboard_tier: P1_UNIVERSE

# Problem and outcome
problem_statement: BLOCKED_SOURCE
user_impact: BLOCKED_SOURCE
desired_outcome: BLOCKED_SOURCE
original_claim: null
canonical_claim: >-
  When a Forge task is driven through plan_only, verify_only, status polling and cancel, the system must report the task's real state in every mode, satisfying the status-truthfulness assertion in each mode, without masking an unexplained failure.
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE
five_evidence_pieces_source: >-
  (1) merged_commit_sha — reconcile the original REL-019 merge SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack. (3) deploy_proof — attach deployment evidence that the REL-019 fix is in live Forge on Oracle Server 1:8006. (4) live_behavioral_probe — attach the four-mode live probe (task IDs, mode-by-mode status vs real state, guard firing evidence). (5) independent_verdict — a named non-author verifier signs off on the four-mode evidence.

# Sizing and execution
estimated_worker_hours: "3-6h (source sizing range)"
size_band: M
sizing_rationale: >-
  M — 3–6 hours. Four modes plus the guard require a broader live probe than a single-gap check.
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: BLOCKED_SOURCE
test_fixtures: BLOCKED_SOURCE
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — transcribed as given in source; missing sub-fields marked BLOCKED_SOURCE.
acceptance_criteria:
  - ac_id: TASK-REL-019-CERTIFY-R1-AC-01
    description: "plan_only mode reports real state"
    given: "a live Forge task on Oracle Server 1:8006"
    when: "it is driven in plan_only mode"
    then: "the reported status must match its real state"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if the reported status diverges from the real state or if the mode is not exercised live."
  - ac_id: TASK-REL-019-CERTIFY-R1-AC-02
    description: "verify_only mode reports real state"
    given: "the same task lifecycle"
    when: "it is driven in verify_only mode"
    then: "the reported status must match its real state"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if the reported status diverges."
  - ac_id: TASK-REL-019-CERTIFY-R1-AC-03
    description: "Status polling reflects real state"
    given: "status polling is in use"
    when: "the task state changes"
    then: "each polled status must reflect the real state at that time"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if polling returns stale or invented status."
  - ac_id: TASK-REL-019-CERTIFY-R1-AC-04
    description: "Cancel reports true cancelled state"
    given: "a task is cancelled"
    when: "the cancel is issued"
    then: "the reported status must become the true cancelled state and remain consistent thereafter"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if cancel is reported as success, still running, or ambiguous."
  - ac_id: TASK-REL-019-CERTIFY-R1-AC-05
    description: "Unexplained-failure guard fires honestly"
    given: "the unexplained-failure guard is part of REL-019"
    when: "an unexplained failure occurs"
    then: "the guard must fire and the status must reflect it honestly. This guard is expressly preserved by TASK-FRG-011"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if the guard is silent or the failure is masked."

# Dependencies
dependencies: >-
  Forge live on Oracle Server 1:8006; ability to drive a real task through all four modes; REL-019 guard definition; TASK-FRG-011 (guard preservation).
dependency_status: BLOCKED_SOURCE

# Live-proof route: 13 standard keys; unsupported keys marked BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: TASK-REL-019-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: Oracle Server 1
  target_service: >-
    Forge live service on Oracle Server 1:8006
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    Drive a real task through plan_only, verify_only, status polling and cancel live on Oracle Server 1:8006; assert the reported status matches real state in every mode, including the unexplained-failure guard firing.
  verification_method: >-
    Drive a real task through plan_only, verify_only, status polling and cancel live on Oracle Server 1:8006; assert the reported status matches real state in every mode, including the unexplained-failure guard firing.
  evidence_destination: BLOCKED_SOURCE
  safety_constraints: BLOCKED_SOURCE
  cleanup_procedure: BLOCKED_SOURCE

# Lifecycle and evidence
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

End of TASK-REL-019-CERTIFY-R1 record.
