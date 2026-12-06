Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation pending)
# Assessed group state: 0/24 READY; CERTIFY — evidence reconciliation and independent verdict pending
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum (from member execution metadata in source).
# target_host: Oracle Server 1 — valid strict enum; source execution metadata says 'Oracle Server 1' (group table: Oracle Server 1:8006). Note: TASK-STANDARD-v1 strict enum value is 'Oracle Server 1', not 'Oracle Server 1:8006'.
# scoreboard_tier: P1_UNIVERSE — valid tier (from member execution metadata in source).
# priority: BLOCKED_SOURCE — no priority stated in the member design or group context in source.

task_id: TASK-WF-011-CERTIFY-R1
legacy_id: TASK-WF-011
title: "Real source-backed debugger repair with immutable tests (owner arena_engineering_01)"
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-WF-011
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
  When the debugger repair is exercised live on Oracle Server 1:8006, the system must produce a real source-backed repair with immutable tests and API guards, satisfying the repair assertions, without weakening test logic or fabricating failure evidence.
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE
five_evidence_pieces_source: >-
  (1) merged_commit_sha — reconcile the original WF-011 merge SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack. (3) deploy_proof — attach deployment evidence that the WF-011 repair is in live Forge on Oracle Server 1:8006. (4) live_behavioral_probe — attach the live debugger-repair probe (repair behaviour, immutable-test results, API-guard results, complete failure evidence). (5) independent_verdict — a named non-author verifier signs off; arena_engineering_01 is the owner, not the verifier.

# Sizing and execution
estimated_worker_hours: "3-6h (source sizing range)"
size_band: M
sizing_rationale: >-
  M — 3–6 hours. Repair + immutable tests + API guards + failure evidence is broader than a single probe.
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: BLOCKED_SOURCE
test_fixtures: BLOCKED_SOURCE
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — transcribed as given in source; missing sub-fields marked BLOCKED_SOURCE.
acceptance_criteria:
  - ac_id: TASK-WF-011-CERTIFY-R1-AC-01
    description: "Debugger repair is source-backed and live-observable"
    given: "a live Forge task on Oracle Server 1:8006"
    when: "the debugger repair path is exercised"
    then: "the repair must be source-backed and observable in the repaired behaviour"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if the repair is claimed without live behaviour, or if it only passes in a sandbox."
  - ac_id: TASK-WF-011-CERTIFY-R1-AC-02
    description: "Immutable tests pass unmodified"
    given: "the repair is applied"
    when: "the immutable tests are run"
    then: "they must pass unmodified"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if any immutable test is modified, skipped, or weakened to pass."
  - ac_id: TASK-WF-011-CERTIFY-R1-AC-03
    description: "API guards hold"
    given: "the API guards are in scope"
    when: "the guarded APIs are exercised"
    then: "the guards must hold"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if a guard is bypassed or absent."
  - ac_id: TASK-WF-011-CERTIFY-R1-AC-04
    description: "Failure evidence is complete"
    given: "a failure occurs"
    when: "failure evidence is produced"
    then: "it must be complete"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if failure evidence is partial, missing, or fabricated."

# Dependencies
dependencies: >-
  Forge live on Oracle Server 1:8006; the debugger repair path; immutable test set; API guard definitions.
dependency_status: BLOCKED_SOURCE

# Live-proof route: 13 standard keys; unsupported keys marked BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: TASK-WF-011-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: Oracle Server 1
  target_service: >-
    Forge live service on Oracle Server 1:8006
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    Exercise the debugger repair live on Oracle Server 1:8006; assert the repair, the immutable tests, and the API guards on real behaviour.
  verification_method: >-
    Exercise the debugger repair live on Oracle Server 1:8006; assert the repair, the immutable tests, and the API guards on real behaviour.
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

End of TASK-WF-011-CERTIFY-R1 record.
