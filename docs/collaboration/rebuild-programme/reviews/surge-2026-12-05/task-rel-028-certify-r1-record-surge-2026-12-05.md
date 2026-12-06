Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation pending)
# Assessed group state: 0/24 READY; CERTIFY — evidence reconciliation and independent verdict pending
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum (from member execution metadata in source).
# target_host: Oracle Server 1 — valid strict enum; source execution metadata says 'Oracle Server 1' (group table: Oracle Server 1:8006). Note: TASK-STANDARD-v1 strict enum value is 'Oracle Server 1', not 'Oracle Server 1:8006'.
# scoreboard_tier: P1_UNIVERSE — valid tier (from member execution metadata in source).
# priority: BLOCKED_SOURCE — no priority stated in the member design or group context in source.

task_id: TASK-REL-028-CERTIFY-R1
legacy_id: TASK-REL-028
title: "Synthesis escaping: real newlines, not literal \\n"
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-REL-028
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
  When Forge synthesizes a module live, the system must persist it with real newlines, satisfying the byte-level newline assertion, without literal backslash-n text or any of the three sibling-seam defects.
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE
five_evidence_pieces_source: >-
  (1) merged_commit_sha — reconcile the original REL-028 merge SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack. (3) deploy_proof — attach deployment evidence that the REL-028 fix is in live Forge on Oracle Server 1:8006. (4) live_behavioral_probe — attach the live synthesis evidence (synthesized module bytes, newline inspection, sibling-seam results). (5) independent_verdict — a named non-author verifier signs off.

# Sizing and execution
estimated_worker_hours: "3-6h (source sizing range)"
size_band: M
sizing_rationale: >-
  M — 3–6 hours. Byte-level verification plus three sibling seams is broader than a single probe.
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: BLOCKED_SOURCE
test_fixtures: BLOCKED_SOURCE
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — transcribed as given in source; missing sub-fields marked BLOCKED_SOURCE.
acceptance_criteria:
  - ac_id: TASK-REL-028-CERTIFY-R1-AC-01
    description: "Persisted synthesis contains real newlines"
    given: "a live synthesis is run on Oracle Server 1:8006"
    when: "the synthesized module is persisted"
    then: "its bytes must contain real newlines"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if the persisted bytes contain literal \\n text."
  - ac_id: TASK-REL-028-CERTIFY-R1-AC-02
    description: "No literal backslash-n where newline required"
    given: "the persisted module is read back"
    when: "its bytes are inspected"
    then: "no literal backslash-n sequence may appear where a newline is required"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if any such literal text is present."
  - ac_id: TASK-REL-028-CERTIFY-R1-AC-03
    description: "Three sibling seams pass"
    given: "the three sibling seams exposed by the acceptance runs"
    when: "each is exercised"
    then: "each must pass its stated assertion"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if any sibling seam fails or is not exercised."
  - ac_id: TASK-REL-028-CERTIFY-R1-AC-04
    description: "Persisted module loads as valid module"
    given: "the module is persisted"
    when: "it is loaded/executed as a real module"
    then: "it must behave as a valid module"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if the persisted text is unparseable or behaves differently from the intended module."

# Dependencies
dependencies: >-
  Forge live on Oracle Server 1:8006; a live synthesis path; the three sibling-seam definitions from the acceptance runs.
dependency_status: BLOCKED_SOURCE

# Live-proof route: 13 standard keys; unsupported keys marked BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: TASK-REL-028-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: Oracle Server 1
  target_service: >-
    Forge live service on Oracle Server 1:8006
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    Run a live synthesis on Oracle Server 1:8006 and read back the persisted module bytes; assert real newlines and no literal \n text, and assert each sibling seam.
  verification_method: >-
    Run a live synthesis on Oracle Server 1:8006 and read back the persisted module bytes; assert real newlines and no literal \n text, and assert each sibling seam.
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

End of TASK-REL-028-CERTIFY-R1 record.
