Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation pending)
# Assessed group state: 0/24 READY; CERTIFY — evidence reconciliation and independent verdict pending (FRG-010: BLOCKED until companion settlement)
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum (from member execution metadata in source).
# target_host: Oracle Server 1 — valid strict enum; source execution metadata says 'Oracle Server 1' (group table: Oracle Server 1:8006). Note: TASK-STANDARD-v1 strict enum value is 'Oracle Server 1', not 'Oracle Server 1:8006'.
# scoreboard_tier: P1_UNIVERSE — valid tier (from member execution metadata in source).
# priority: BLOCKED_SOURCE — no priority stated in the member design or group context in source.

task_id: TASK-FRG-010-CERTIFY-R1
legacy_id: TASK-FRG-010
title: "Module-completeness gate, create-route healing, honest FAILED (widened; SEQUENCED)"
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-FRG-010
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
  When a live build with a missing goal/manifest module is run on Oracle Server 1:8006 after the companion fixes settle, the system must block at the module-completeness gate before the tester, heal via the create-route, and report FAILED naming the rest honestly, satisfying the completeness-gate assertions, without letting a missing module reach the tester or fake-passing.
scope_in: >-
  Widened by FRG-013/014/016 (FRG-013 expressly widens the FRG-010 completeness backstop to FAILED tasks and declared test files). They patch, not replace. SEQUENCING — this member is BLOCKED until the companion fixes settle: FRG-013 (IN_REVIEW), FRG-014 (IN_REVIEW), FRG-016 (IN_PROGRESS) must each reach a settled state (merged and deployed to live:8006, or explicitly withdrawn/superseded with a recorded decision) before this certification runs. Source header note: TASK-FRG-010-CERTIFY-R1 is BLOCKED until FRG-013, FRG-014 and FRG-016 settle (all deployed to live Forge :8006); it certifies only after companion settlement. Sizing L — 6-8 hours (the only BLOCKED member, the only L).
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE
five_evidence_pieces_source: >-
  (1) merged_commit_sha — reconcile the original FRG-010 merge SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack. (3) deploy_proof — attach deployment evidence that FRG-010 and the settled companion fixes are in live Forge on Oracle Server 1:8006, with the settlement dates. (4) live_behavioral_probe — attach the live missing-module probe run after companion settlement (gate block, healing, honest FAILED, widened backstop). (5) independent_verdict — a named non-author verifier signs off, confirming the sequencing was respected.

# Sizing and execution
estimated_worker_hours: "6-8h (source sizing range)"
size_band: L
sizing_rationale: >-
  L — 6–8 hours. Sequencing dependency plus gate, healing, honest-FAILED and widened-backstop assertions.
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: BLOCKED_SOURCE
test_fixtures: BLOCKED_SOURCE
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — transcribed as given in source; missing sub-fields marked BLOCKED_SOURCE.
acceptance_criteria:
  - ac_id: TASK-FRG-010-CERTIFY-R1-AC-01
    description: "Completeness gate blocks missing module before tester, after companions settle"
    given: "the companion fixes FRG-013, FRG-014 and FRG-016 have settled and are deployed to live:8006"
    when: "a live build with a missing goal/manifest module is run"
    then: "the module-completeness gate must block before the tester gate"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if the missing module reaches the tester, or if the probe is run before the companions settle."
  - ac_id: TASK-FRG-010-CERTIFY-R1-AC-02
    description: "Create-route healing works"
    given: "the gate blocks"
    when: "the create-route is exercised"
    then: "create-route healing must work"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if healing fails, is bypassed, or is not exercised."
  - ac_id: TASK-FRG-010-CERTIFY-R1-AC-03
    description: "FAILED reports honestly naming the rest"
    given: "the build cannot complete"
    when: "it fails"
    then: "it must report FAILED naming the rest honestly"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if it fake-passes, reports SUCCESS, or names the wrong cause."
  - ac_id: TASK-FRG-010-CERTIFY-R1-AC-04
    description: "FRG-013 widening: backstop applies to FAILED tasks and declared test files"
    given: "the FRG-013 widening"
    when: "a FAILED task or declared test file is checked"
    then: "the completeness backstop must apply to it"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if the backstop does not cover FAILED tasks or declared test files."
  - ac_id: TASK-FRG-010-CERTIFY-R1-AC-05
    description: "Sequencing evidence shows companions settled before probe"
    given: "the certification is assembled"
    when: "the sequencing is reviewed"
    then: "the evidence must show the companion fixes were settled before the probe ran"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if the probe predates the companion settlement."

# Dependencies
dependencies: >-
  Forge live on Oracle Server 1:8006; FRG-013 settled, FRG-014 settled, FRG-016 settled (all deployed to live:8006); a live build with a missing goal/manifest module; create-route healing path.
dependency_status: >-
  BLOCKED — FRG-013, FRG-014 and FRG-016 must settle (merged and deployed to live Forge :8006, or explicitly withdrawn/superseded with a recorded decision) before this certification runs, per source.

# Live-proof route: 13 standard keys; unsupported keys marked BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: TASK-FRG-010-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: Oracle Server 1
  target_service: >-
    Forge live service on Oracle Server 1:8006
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    Run a live build with a missing goal/manifest module on Oracle Server 1:8006 (only after FRG-013/014/016 settle); assert the gate blocks before the tester, create-route healing works, and FAILED names the rest honestly, including the FRG-013 widening to FAILED tasks and declared test files.
  verification_method: >-
    Run a live build with a missing goal/manifest module on Oracle Server 1:8006 (only after FRG-013/014/016 settle); assert the gate blocks before the tester, create-route healing works, and FAILED names the rest honestly, including the FRG-013 widening to FAILED tasks and declared test files.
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

End of TASK-FRG-010-CERTIFY-R1 record.
