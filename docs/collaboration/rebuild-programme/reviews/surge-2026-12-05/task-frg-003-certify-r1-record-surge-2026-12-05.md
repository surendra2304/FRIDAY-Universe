Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation pending)
# Assessed group state: 0/24 READY; CERTIFY — evidence reconciliation and independent verdict pending
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum (from member execution metadata in source).
# target_host: Oracle Server 1 — valid strict enum; source execution metadata says 'Oracle Server 1' (group table: Oracle Server 1:8006). Note: TASK-STANDARD-v1 strict enum value is 'Oracle Server 1', not 'Oracle Server 1:8006'.
# scoreboard_tier: P1_UNIVERSE — valid tier (from member execution metadata in source).
# priority: BLOCKED_SOURCE — no priority stated in the member design or group context in source.

task_id: TASK-FRG-003-CERTIFY-R1
legacy_id: TASK-FRG-003
title: "Build reliability round 2: 5-goal battery, grounded synthesis, impersonation guard, unparseable-module regeneration (partially narrowed)"
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-FRG-003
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
  When the 5-goal acceptance battery is run live on Oracle Server 1:8006, the system must produce grounded test synthesis, enforce the sys.modules impersonation guard, and regenerate unparseable modules, satisfying the build-reliability assertions, without golden-value widening (which belongs to FRG-013).
scope_in: >-
  Partially narrowed — the core battery, sys.modules impersonation guard, and unparseable-module regeneration remain its own; golden-value widening belongs to FRG-013. Scope widened by FRG-013/014/016, which is exactly why group B certifies only after the supersession check.
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE
five_evidence_pieces_source: >-
  (1) merged_commit_sha — reconcile the original FRG-003 merge SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack. (3) deploy_proof — attach deployment evidence that the FRG-003 fixes are in live Forge on Oracle Server 1:8006. (4) live_behavioral_probe — attach the live 5-goal battery evidence (per-goal results, synthesis grounding, guard, regeneration). (5) independent_verdict — a named non-author verifier signs off on the narrowed core scope only.

# Sizing and execution
estimated_worker_hours: "3-6h (source sizing range)"
size_band: M
sizing_rationale: >-
  M — 3–6 hours. A 5-goal battery plus three distinct behaviours.
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: BLOCKED_SOURCE
test_fixtures: BLOCKED_SOURCE
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — transcribed as given in source; missing sub-fields marked BLOCKED_SOURCE.
acceptance_criteria:
  - ac_id: TASK-FRG-003-CERTIFY-R1-AC-01
    description: "All five battery goals pass live"
    given: "the 5-goal acceptance battery is run live on Oracle Server 1:8006"
    when: "each goal is executed"
    then: "all five goals must pass"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if any goal fails, is skipped, or is not run live."
  - ac_id: TASK-FRG-003-CERTIFY-R1-AC-02
    description: "Test synthesis is grounded"
    given: "test synthesis is exercised"
    when: "tests are synthesized"
    then: "they must be grounded in the actual code"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if synthesized tests are ungrounded, invented, or unrelated to the code under test."
  - ac_id: TASK-FRG-003-CERTIFY-R1-AC-03
    description: "sys.modules impersonation guard blocks impersonation"
    given: "the sys.modules impersonation guard is in scope"
    when: "impersonation is attempted"
    then: "the guard must block it"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if impersonation succeeds or the guard is absent."
  - ac_id: TASK-FRG-003-CERTIFY-R1-AC-04
    description: "Unparseable module is regenerated parseable"
    given: "an unparseable module is produced"
    when: "regeneration is attempted"
    then: "the module must be regenerated into a parseable form"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if it remains unparseable or is silently dropped."
  - ac_id: TASK-FRG-003-CERTIFY-R1-AC-05
    description: "No golden-value claim certified under this member"
    given: "golden-value widening is out of scope"
    when: "the battery is run"
    then: "no golden-value claim may be certified under this member"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if golden-value widening is folded into this member's evidence."

# Dependencies
dependencies: >-
  Forge live on Oracle Server 1:8006; the 5-goal acceptance battery; grounded synthesis path; sys.modules guard; regeneration path; FRG-013 is OUT OF SCOPE for golden-value widening.
dependency_status: BLOCKED_SOURCE

# Live-proof route: 13 standard keys; unsupported keys marked BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: TASK-FRG-003-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: Oracle Server 1
  target_service: >-
    Forge live service on Oracle Server 1:8006
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    Run the 5-goal acceptance battery live on Oracle Server 1:8006; assert grounded test synthesis, the impersonation guard, and unparseable-module regeneration on real behaviour.
  verification_method: >-
    Run the 5-goal acceptance battery live on Oracle Server 1:8006; assert grounded test synthesis, the impersonation guard, and unparseable-module regeneration on real behaviour.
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

End of TASK-FRG-003-CERTIFY-R1 record.
