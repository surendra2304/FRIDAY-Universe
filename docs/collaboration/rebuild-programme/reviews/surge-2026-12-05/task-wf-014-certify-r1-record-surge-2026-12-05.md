Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation pending)
# Assessed group state: 0/24 READY; CERTIFY — evidence reconciliation and independent verdict pending
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum (from member execution metadata in source).
# target_host: Oracle Server 1 — valid strict enum; source execution metadata says 'Oracle Server 1' (group table: Oracle Server 1:8006). Note: TASK-STANDARD-v1 strict enum value is 'Oracle Server 1', not 'Oracle Server 1:8006'.
# scoreboard_tier: P1_UNIVERSE — valid tier (from member execution metadata in source).
# priority: BLOCKED_SOURCE — no priority stated in the member design or group context in source.

task_id: TASK-WF-014-CERTIFY-R1
legacy_id: TASK-WF-014
title: "Receipt-to-byte binding (owner arena_engineering_01)"
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-WF-014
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
  When a Forge task completes live, the system must bind its completed software receipt to the actually verified project bytes, satisfying the receipt-to-byte binding assertion, without binding a receipt to unverified or different bytes.
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE
five_evidence_pieces_source: >-
  (1) merged_commit_sha — reconcile the original WF-014 merge SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack. (3) deploy_proof — attach deployment evidence that the WF-014 binding is in live Forge on Oracle Server 1:8006. (4) live_behavioral_probe — attach the live receipt evidence (receipt, verified bytes, read-back comparison). (5) independent_verdict — a named non-author verifier signs off.

# Sizing and execution
estimated_worker_hours: "3-6h (source sizing range)"
size_band: M
sizing_rationale: >-
  M — 3–6 hours. Receipt binding requires a full live task plus byte-level read-back and audit.
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: BLOCKED_SOURCE
test_fixtures: BLOCKED_SOURCE
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — transcribed as given in source; missing sub-fields marked BLOCKED_SOURCE.
acceptance_criteria:
  - ac_id: TASK-WF-014-CERTIFY-R1-AC-01
    description: "Receipt identifies actually verified bytes"
    given: "a real task completes live on Oracle Server 1:8006"
    when: "its receipt is issued"
    then: "the receipt must identify the actually verified project bytes"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if the receipt is issued without verification or identifies different bytes."
  - ac_id: TASK-WF-014-CERTIFY-R1-AC-02
    description: "Bound bytes match verified bytes on read-back"
    given: "the receipt is checked"
    when: "the bound bytes are read back"
    then: "they must match the verified bytes exactly"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if the bytes differ, are unverified, or cannot be read back."
  - ac_id: TASK-WF-014-CERTIFY-R1-AC-03
    description: "Binding is to verified bytes, not a substitute"
    given: "the verification is performed"
    when: "the receipt is bound"
    then: "the binding must be to the bytes that were actually verified, not to a substitute"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if the receipt binds to stale, cached, or unrelated bytes."
  - ac_id: TASK-WF-014-CERTIFY-R1-AC-04
    description: "Audit confirms receipt-to-byte binding"
    given: "the task is complete"
    when: "the receipt and bytes are audited"
    then: "the audit must confirm the binding"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if the audit cannot confirm it or if the receipt is unverifiable."

# Dependencies
dependencies: >-
  Forge live on Oracle Server 1:8006; a real completable task; the receipt and byte-verification path.
dependency_status: BLOCKED_SOURCE

# Live-proof route: 13 standard keys; unsupported keys marked BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: TASK-WF-014-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: Oracle Server 1
  target_service: >-
    Forge live service on Oracle Server 1:8006
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    Complete a real task live on Oracle Server 1:8006 and assert its receipt binds to the actually verified bytes.
  verification_method: >-
    Complete a real task live on Oracle Server 1:8006 and assert its receipt binds to the actually verified bytes.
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

End of TASK-WF-014-CERTIFY-R1 record.
