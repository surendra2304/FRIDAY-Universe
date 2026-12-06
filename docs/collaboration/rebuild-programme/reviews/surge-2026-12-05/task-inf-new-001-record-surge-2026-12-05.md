Surge filing 2026-12-05. Source file: reviews/chatgpt-set4-relabel-pack-2026-12-04.md (programme reviews dir) — Set 4 Tier 1 RE-LABEL record pack, Records for TASK-INF-NEW-001.
Design authored by the Dec-4 reviewer lanes (ChatGPT 1, "Reverification programme design" conversation 6b113014-a3b8-83ee-9596-905344937861); normalized to TASK-STANDARD-v1 shape by the surge preparer (Surge Preparer 8) 2026-12-05. Substance not invented — gaps marked BLOCKED_SOURCE.
Status: DRAFT — BLOCKED_SOURCE (see register). READY: NO. Claimable: false.
Source caveats carried: this task_id is PROPOSAL_ONLY in the source (a proposed new ID, not a reservation); the source sizing is BLOCKED_SOURCE (the full original design body in SET4_DESIGNS.md was not accessible to the pack author, and no replacement estimate was invented).

# RE-AUTHORED 2026-12-05 — surge normalization of the Dec-4 design sources.
# Not a recovered original. Original YAML is SOURCE_NOT_RECOVERABLE.
#
# Required carried-forward statement:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."
#
# Design author: ChatGPT 1
# Gate status: DRAFT — BLOCKED_SOURCE
# READY: NO
# Claimable: false
#
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum (Inference
# service behaviour on the live FRIDAY-Server path, PRODUCTION_LIVE
# route as stated in the source).
# target_host: FRIDAY-Server — valid strict enum; as stated in the source.
# scoreboard_tier: P1_UNIVERSE — valid tier (Inference lane is P1).
# priority: P1 — as stated in the source.

task_id: TASK-INF-NEW-001
legacy_id: TASK-WF-015-INFERENCE-001
title: "Inference workflow contract — real multi-step and tool-routed execution"
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-WF-015-INFERENCE-001
source_record_url: "https://chatgpt.com/c/6b113014-a3b8-83ee-9596-905344937861"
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
lane: INFERENCE
affected_agents:
  - INFERENCE
component: "Inference workflow execution and tool-routing contract"
task_type: implementation
priority: P1
author: ChatGPT 1
worker_queue: INFERENCE
assigned_worker: ""

# Host and scoreboard
target_host: FRIDAY-Server
scoreboard_tier: P1_UNIVERSE

# Problem and outcome
problem_statement: >-
  Per the source identity distinction: the old board record TASK-WF-015-INFERENCE-001 carries a different board-row behaviour (preserving explicit inference model and honest completion metadata through cache), which stays with that ID and its companion re-proof record TASK-RP-WF-015-INFERENCE-001. This re-labelled record carries the workflow-contract implementation design: real multi-step, tool-routed execution through Inference must preserve the applicable workflow contract end to end.
user_impact: BLOCKED_SOURCE
desired_outcome: >-
  The workflow-contract design is implemented under TASK-INF-NEW-001 and proven live: contract-conformant structured results, parameters intact across tool-routing boundaries, and explicit fallback/error outcomes.
original_claim: null
canonical_claim: >-
  When a real multi-step, tool-routed workflow request is executed through Inference under the applicable TASK-WF-004/TASK-WF-005 contracts, the returned structured result must conform to the contract, every required parameter must survive each tool-routing boundary with its contract-defined value, and every failure case must produce the contract-defined explicit failure or permitted fallback outcome, without silent substitution, dropped parameters, or falsely successful completion.

scope_in:
  - Real multi-step workflow execution through Inference under the TASK-WF-004/TASK-WF-005 contracts.
  - Parameter preservation across tool-routing boundaries.
  - Explicit fallback and error outcomes for the approved failure cases.
scope_out:
  - Re-proof of the old board-row cache behaviour, which belongs to TASK-RP-WF-015-INFERENCE-001 (source scope_out).
  - Redefining the TASK-WF-004/TASK-WF-005 contracts; this design consumes them.
expected_deliverables:
  - Implementation of the re-labelled design under TASK-INF-NEW-001 on the live Inference path (FRIDAY-Server:8001), proven by the live_proof_route below.

# Sizing and execution
estimated_worker_hours: BLOCKED_SOURCE
size_band: BLOCKED_SOURCE
sizing_rationale: >-
  Per the source: the estimate must be carried over from the original
  TASK-WF-015-INFERENCE-001 design in SET4_DESIGNS.md; that full design body was not
  accessible to the pack author and no replacement estimate is invented.
implementation_approach: BLOCKED_SOURCE
affected_files_or_services:
  - Inference service on FRIDAY-Server (:8001)
test_fixtures:
  - BLOCKED_SOURCE — exact fixtures from the original SET4_DESIGNS.md design body (see BLOCKED_SOURCE register).
resource_requirements:
  - FRIDAY-Server / Inference (:8001) access.
  - The dependency contracts named below.
risk_level: HIGH
rollback_plan: BLOCKED_SOURCE

# BLOCKED_SOURCE register (from the source pack's consolidated
# six-piece register for this record):
# - Full design body and original estimate from SET4_DESIGNS.md.
# - Full owner/service mapping for TASK-WF-004 and TASK-WF-005.
# - Exact fixture and schema/parameter assertions from SET4_DESIGNS.md and TASK-WF-004/TASK-WF-005 (source input_fixture).

# Acceptance criteria — three criteria, as given in the source.
acceptance_criteria:
  - ac_id: TASK-INF-NEW-001-AC-01
    description: >-
      Workflow contract is preserved across the real execution. (source label AC-1; ID normalized to the programme AC-ID form.)
    given: >-
      The applicable TASK-WF-004 and TASK-WF-005 contracts and the approved workflow input fixture are available.
    when: >-
      The real multi-step workflow request is submitted through Inference.
    then: >-
      The returned structured result conforms to the applicable workflow contract.
    measurable_assertion: >-
      Every required schema field specified by the source contracts is present and valid; no unapproved schema substitution occurs.
    evidence_to_capture:
      - Input fixture ID, contract version, raw/sanitised response, schema-validation result, request trace.
    failure_condition: >-
      Any required schema field is missing, malformed, or silently substituted.
  - ac_id: TASK-INF-NEW-001-AC-02
    description: >-
      Required parameters survive tool-routing boundaries. (source label AC-2; ID normalized to the programme AC-ID form.)
    given: >-
      The workflow fixture contains the complete set of parameters required by the recovered workflow contract.
    when: >-
      Inference dispatches the real tool-routed workflow and receives the downstream result.
    then: >-
      Every required parameter reaches the corresponding downstream step with the contract-defined value.
    measurable_assertion: >-
      The parameter comparison for every field named by the source contract passes at each required boundary.
    evidence_to_capture:
      - Sanitised ingress payload, downstream invocation receipt, parameter comparison, trace/correlation ID.
    failure_condition: >-
      Any required parameter is dropped, altered, or cannot be traced across the relevant boundary.
  - ac_id: TASK-INF-NEW-001-AC-03
    description: >-
      Fallback and error outcomes remain explicit. (source label AC-3; ID normalized to the programme AC-ID form.)
    given: >-
      The approved failure/negative-control cases from the original design are available.
    when: >-
      The workflow is exercised under each defined failure case.
    then: >-
      Inference reports the contract-defined explicit failure or permitted fallback outcome.
    measurable_assertion: >-
      Every injected/observed failure case has an attributable terminal status and no unreported fallback or falsely successful completion.
    evidence_to_capture:
      - Failure case ID, route/tool trace, terminal response, fallback metadata and comparison to the contract.
    failure_condition: >-
      The workflow silently falls back, hides a failed step, or reports success without valid completion.

# Dependencies
dependencies:
  - id: TASK-WF-004
    owning_lane: INFERENCE
    service_resource: Workflow contract (owner/service mapping BLOCKED_SOURCE in source)
    required_state: CONTRACT_AVAILABLE
    exact_prerequisite: >-
      The applicable workflow contract must be available and its required request/response schema identified before implementation acceptance.
    independence: >-
      Independent prerequisite; this design must consume the contract rather than redefine it.
  - id: TASK-WF-005
    owning_lane: INFERENCE
    service_resource: Workflow/tool-routing contract (owner/service mapping BLOCKED_SOURCE in source)
    required_state: CONTRACT_AVAILABLE
    exact_prerequisite: >-
      The applicable workflow/tool-routing contract must be available, including required parameters and execution semantics.
    independence: >-
      Independent prerequisite; no mock-only substitution.
  - id: TASK-INF-016
    owning_lane: INFERENCE
    service_resource: Adaptive routing policy (INFERENCE / FRIDAY-Server:8001)
    required_state: AVAILABLE
    exact_prerequisite: >-
      The adaptive routing policy must be available so the workflow's model/tier expectations can be evaluated against the current policy.
    independence: >-
      This task integrates with the policy; it does not replace or redefine it.
dependency_status: >-
  Dependencies carry BLOCKED_SOURCE items (workflow owner/service mapping for TASK-WF-004 and TASK-WF-005) per the source.

# Live-proof route: route id and mode as given in the source; the
# remaining keys are as stated in the source record or BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: INF-NEW-001-LIVE-01
  proof_mode: PRODUCTION_LIVE
  target_server: FRIDAY-Server
  target_service: Inference service (:8001) — Inference workflow execution and tool-routing contract
  target_environment: Live Inference service on FRIDAY-Server.
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE — exact fixture and schema/parameter assertions from SET4_DESIGNS.md and the dependency contracts (source).
  expected_observable_result: The acceptance criteria above pass against the real service with attributable request traces.
  verification_method: BLOCKED_SOURCE
  evidence_destination: "SET4/RELABEL/TASK-INF-NEW-001/ (per the source)"
  safety_constraints: No mock-only substitution for the dependency contracts (source); health/process-up results are never proof (TASK-STANDARD-v1).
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

End of TASK-INF-NEW-001 record.
