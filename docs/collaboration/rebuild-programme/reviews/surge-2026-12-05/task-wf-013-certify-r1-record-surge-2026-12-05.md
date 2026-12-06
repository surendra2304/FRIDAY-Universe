Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation pending)
# Assessed group state: 0/24 READY; CERTIFY — evidence reconciliation and independent verdict pending
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum (from member execution metadata in source).
# target_host: Oracle Server 1 — valid strict enum; source execution metadata says 'Oracle Server 1' (group table: Oracle Server 1:8006). Note: TASK-STANDARD-v1 strict enum value is 'Oracle Server 1', not 'Oracle Server 1:8006'.
# scoreboard_tier: P1_UNIVERSE — valid tier (from member execution metadata in source).
# priority: BLOCKED_SOURCE — no priority stated in the member design or group context in source.

task_id: TASK-WF-013-CERTIFY-R1
legacy_id: TASK-WF-013
title: "Portable source-backed repair without weakening test logic (owner arena_engineering_01)"
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-WF-013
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
  When the repaired path is executed live on Oracle Server 1:8006, the system must produce a complete portable source-backed repair, satisfying the repair assertions, without weakening test logic. Distinct from FRG-013's golden-literal work — do not fold the two together.
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE
five_evidence_pieces_source: >-
  (1) merged_commit_sha — reconcile the original WF-013 merge SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack. (3) deploy_proof — attach deployment evidence that the WF-013 repair is in live Forge on Oracle Server 1:8006. (4) live_behavioral_probe — attach the live repaired-path evidence and the test-logic comparison (before/after assertions). (5) independent_verdict — a named non-author verifier signs off.

# Sizing and execution
estimated_worker_hours: "3-6h (source sizing range)"
size_band: M
sizing_rationale: >-
  M — 3–6 hours. Portability + completeness + unweakened test logic requires more than a single probe.
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: BLOCKED_SOURCE
test_fixtures: BLOCKED_SOURCE
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — transcribed as given in source; missing sub-fields marked BLOCKED_SOURCE.
acceptance_criteria:
  - ac_id: TASK-WF-013-CERTIFY-R1-AC-01
    description: "Repair holds on real live behaviour"
    given: "the repaired path is executed live on Oracle Server 1:8006"
    when: "the repair is checked"
    then: "it must hold on real behaviour"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if the repair only holds in a sandbox or on a single host-specific path."
  - ac_id: TASK-WF-013-CERTIFY-R1-AC-02
    description: "Repair is portable"
    given: "the repair is portable"
    when: "it is exercised"
    then: "it must not depend on host-specific or non-portable assumptions"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if portability is claimed without evidence or if a host-specific workaround is used."
  - ac_id: TASK-WF-013-CERTIFY-R1-AC-03
    description: "Test logic unweakened"
    given: "the tests are run"
    when: "test logic is inspected"
    then: "it must be unweakened"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if any test assertion, coverage, or strictness was reduced to make the repair pass."
  - ac_id: TASK-WF-013-CERTIFY-R1-AC-04
    description: "Repair complete and matches intended behaviour"
    given: "the repair is complete"
    when: "the repaired behaviour is compared with the intended behaviour"
    then: "they must match"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if the repair is partial or leaves the defect in place."

# Dependencies
dependencies: >-
  Forge live on Oracle Server 1:8006; the repaired path; the unweakened test set; FRG-013 is OUT OF SCOPE (golden-literal work certifies separately).
dependency_status: BLOCKED_SOURCE

# Live-proof route: 13 standard keys; unsupported keys marked BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: TASK-WF-013-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: Oracle Server 1
  target_service: >-
    Forge live service on Oracle Server 1:8006
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    Execute the repaired path live on Oracle Server 1:8006; assert the repair holds and test logic is unweakened.
  verification_method: >-
    Execute the repaired path live on Oracle Server 1:8006; assert the repair holds and test logic is unweakened.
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

End of TASK-WF-013-CERTIFY-R1 record.
