Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation pending)
# Assessed group state: 0/24 READY; CERTIFY — evidence reconciliation and independent verdict pending
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum (from member execution metadata in source).
# target_host: Oracle Server 1 — valid strict enum; source execution metadata says 'Oracle Server 1' (group table: Oracle Server 1:8006). Note: TASK-STANDARD-v1 strict enum value is 'Oracle Server 1', not 'Oracle Server 1:8006'.
# scoreboard_tier: P1_UNIVERSE — valid tier (from member execution metadata in source).
# priority: BLOCKED_SOURCE — no priority stated in the member design or group context in source.

task_id: TASK-WF-012-CERTIFY-R1
legacy_id: TASK-WF-012
title: "Truthful artifact-path / test-exit reporting (owner arena_engineering_01)"
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-WF-012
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
  When a Forge task completes live, the system must report artifact paths that exist and the real test command and exit code, satisfying the truthful-reporting assertion, without reporting a non-existent path or a fabricated exit code.
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE
five_evidence_pieces_source: >-
  (1) merged_commit_sha — reconcile the original WF-012 merge SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack. (3) deploy_proof — attach deployment evidence that the WF-012 fix is in live Forge on Oracle Server 1:8006. (4) live_behavioral_probe — attach the live task evidence (reported vs actual artifact path, test command, exit code). (5) independent_verdict — a named non-author verifier signs off.

# Sizing and execution
estimated_worker_hours: "2-3h (source sizing range)"
size_band: S
sizing_rationale: >-
  S — 2–3 hours. Single-gap certification: one live run plus CI backfill and independent verdict.
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: BLOCKED_SOURCE
test_fixtures: BLOCKED_SOURCE
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — transcribed as given in source; missing sub-fields marked BLOCKED_SOURCE.
acceptance_criteria:
  - ac_id: TASK-WF-012-CERTIFY-R1-AC-01
    description: "Reported artifact path exists"
    given: "a real task runs live on Oracle Server 1:8006"
    when: "it reports an artifact path"
    then: "that path must exist"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if the reported path does not exist or is not the artifact produced."
  - ac_id: TASK-WF-012-CERTIFY-R1-AC-02
    description: "Reported test command is the real command"
    given: "the task runs tests"
    when: "it reports the test command"
    then: "the reported command must be the real command run"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if a different or invented command is reported."
  - ac_id: TASK-WF-012-CERTIFY-R1-AC-03
    description: "Reported exit code is the real exit code"
    given: "the tests complete"
    when: "the exit code is reported"
    then: "it must be the real exit code"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if the reported exit code differs from the actual exit code."
  - ac_id: TASK-WF-012-CERTIFY-R1-AC-04
    description: "Report consistent with live run"
    given: "the owner receives the report"
    when: "the report is checked"
    then: "artifact path, test command and exit code must all be consistent with the live run"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if any element is inconsistent."

# Dependencies
dependencies: >-
  Forge live on Oracle Server 1:8006; a real task with artifacts and tests.
dependency_status: BLOCKED_SOURCE

# Live-proof route: 13 standard keys; unsupported keys marked BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: TASK-WF-012-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: Oracle Server 1
  target_service: >-
    Forge live service on Oracle Server 1:8006
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    Run a real task live on Oracle Server 1:8006 and assert the reported artifact path exists and the reported test command/exit code are the real ones.
  verification_method: >-
    Run a real task live on Oracle Server 1:8006 and assert the reported artifact path exists and the reported test command/exit code are the real ones.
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

End of TASK-WF-012-CERTIFY-R1 record.
