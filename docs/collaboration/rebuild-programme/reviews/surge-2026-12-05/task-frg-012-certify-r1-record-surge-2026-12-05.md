Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation pending)
# Assessed group state: 0/24 READY; CERTIFY — evidence reconciliation and independent verdict pending
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum (from member execution metadata in source).
# target_host: Oracle Server 1 — valid strict enum; source execution metadata says 'Oracle Server 1' (group table: Oracle Server 1:8006). Note: TASK-STANDARD-v1 strict enum value is 'Oracle Server 1', not 'Oracle Server 1:8006'.
# scoreboard_tier: P1_UNIVERSE — valid tier (from member execution metadata in source).
# priority: BLOCKED_SOURCE — no priority stated in the member design or group context in source.

task_id: TASK-FRG-012-CERTIFY-R1
legacy_id: TASK-FRG-012
title: "DAG drain: CLOB bind corruption + silent empty-graph fake-complete"
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-FRG-012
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
  When Forge executes a large task graph and an empty task graph live, the system must persist and load the large graph whole and must not fake-complete the empty graph, satisfying the DAG-drain assertions, without silent corruption or silent completion.
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE
five_evidence_pieces_source: >-
  (1) merged_commit_sha — reconcile the original FRG-012 merge SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack. (3) deploy_proof — attach deployment evidence that the FRG-012 fix is in live Forge on Oracle Server 1:8006. (4) live_behavioral_probe — attach the large-graph persist/load evidence and the empty-graph no-fake-complete evidence. (5) independent_verdict — a named non-author verifier signs off.

# Sizing and execution
estimated_worker_hours: "3-6h (source sizing range)"
size_band: M
sizing_rationale: >-
  M — 3–6 hours. Two distinct live cases (large graph + empty graph) plus three code seams.
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: BLOCKED_SOURCE
test_fixtures: BLOCKED_SOURCE
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — transcribed as given in source; missing sub-fields marked BLOCKED_SOURCE.
acceptance_criteria:
  - ac_id: TASK-FRG-012-CERTIFY-R1-AC-01
    description: "Large graph persists whole"
    given: "a large task graph is executed live on Oracle Server 1:8006"
    when: "it is persisted"
    then: "the graph must persist whole (chunked TO_CLOB binds in Forge/app/memory/db.py)"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if any part is corrupted, truncated, or lost."
  - ac_id: TASK-FRG-012-CERTIFY-R1-AC-02
    description: "Large graph loads complete via StateStore.get_task_graph"
    given: "the large graph is persisted"
    when: "it is loaded via StateStore.get_task_graph"
    then: "the strict nodes/edges parse must return the complete graph"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if nodes or edges are missing, mis-parsed, or silently dropped."
  - ac_id: TASK-FRG-012-CERTIFY-R1-AC-03
    description: "Empty graph does not fake-complete"
    given: "an empty-graph task is executed live"
    when: "OrchestratorCore.step_task runs"
    then: "the zero-node guard must prevent fake-completion"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if the build fake-completes after one node or reports success without executing the graph."
  - ac_id: TASK-FRG-012-CERTIFY-R1-AC-04
    description: "Both cases match stated assertions"
    given: "both cases are exercised"
    when: "the results are compared"
    then: "the large-graph and empty-graph behaviours must each match their stated assertions"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if either case is untested or misreported."

# Dependencies
dependencies: >-
  Forge live on Oracle Server 1:8006; large-graph and empty-graph task fixtures; the three code seams (db.py chunked TO_CLOB binds, StateStore.get_task_graph strict parse, OrchestratorCore.step_task zero-node guard).
dependency_status: BLOCKED_SOURCE

# Live-proof route: 13 standard keys; unsupported keys marked BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: TASK-FRG-012-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: Oracle Server 1
  target_service: >-
    Forge live service on Oracle Server 1:8006
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    Execute a large-graph task live on Oracle Server 1:8006 and assert the graph persists/loads whole; execute an empty-graph task and assert it does NOT fake-complete.
  verification_method: >-
    Execute a large-graph task live on Oracle Server 1:8006 and assert the graph persists/loads whole; execute an empty-graph task and assert it does NOT fake-complete.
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

End of TASK-FRG-012-CERTIFY-R1 record.
