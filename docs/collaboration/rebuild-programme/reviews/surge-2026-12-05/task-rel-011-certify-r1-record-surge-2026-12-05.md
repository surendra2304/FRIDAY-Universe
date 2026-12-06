Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation pending)
# Assessed group state: 0/24 READY; CERTIFY — evidence reconciliation and independent verdict pending
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum (from member execution metadata in source).
# target_host: Oracle Server 1 — valid strict enum; source execution metadata says 'Oracle Server 1' (group table: Oracle Server 1:8006). Note: TASK-STANDARD-v1 strict enum value is 'Oracle Server 1', not 'Oracle Server 1:8006'.
# scoreboard_tier: P1_UNIVERSE — valid tier (from member execution metadata in source).
# priority: BLOCKED_SOURCE — no priority stated in the member design or group context in source.

task_id: TASK-REL-011-CERTIFY-R1
legacy_id: TASK-REL-011
title: "Shared HTTP pool cross-loop failure + delegate READY parking"
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-REL-011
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
  When the FRIDAY shared HTTP pool … [truncated in page view] — BLOCKED_SOURCE: claim rule truncated in source page view; remainder not recoverable from source.
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE
five_evidence_pieces_source: >-
  (1) merged_commit_sha — reconcile the original REL-011 merge SHA from the evidence pack or repository history; do not leave the export-face absence as the final record. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL if it is located in the evidence pack; 'no CI run exists' is not a pass. (3) deploy_proof — attach deployment evidence showing the REL-011 fix is in the live Forge on Oracle Server 1:8006 (service identity, deployed SHA, start/restart evidence). (4) live_behavioral_probe — attach the live shared-pool and delegate-transition probe evidence (task IDs, status transitions, timestamps, no cross-loop failure, no READY parking). (5) independent_verdict — a named non-author verifier reviews the probe and CI evidence and signs off; the original self-reported evidence is insufficient.

# Sizing and execution
estimated_worker_hours: "2-3h (source sizing range)"
size_band: S
sizing_rationale: >-
  S — 2–3 hours. This is a single-gap certification: a focused live re-probe plus CI backfill and independent verdict.
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: BLOCKED_SOURCE
test_fixtures: BLOCKED_SOURCE
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — transcribed as given in source; missing sub-fields marked BLOCKED_SOURCE.
acceptance_criteria:
  - ac_id: TASK-REL-011-CERTIFY-R1-AC-01
    description: "Shared HTTP pool path completes without cross-loop failure"
    given: "the live Forge service on Oracle Server 1:8006"
    when: "a task exercises the shared HTTP pool path"
    then: "it must complete without a cross-loop failure"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if a cross-loop failure occurs, the pool is exercised only in a local/sandbox context, or no live evidence is attached."
  - ac_id: TASK-REL-011-CERTIFY-R1-AC-02
    description: "Delegate READY task does not remain parked"
    given: "a live delegate task has entered READY"
    when: "it is allowed to progress"
    then: "it must transition to running within the agreed timeout and must not remain parked in READY forever"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if it never leaves READY or if the observation window is not recorded."
  - ac_id: TASK-REL-011-CERTIFY-R1-AC-03
    description: "No regression of either reported defect"
    given: "both defects were reported as fixed"
    when: "each is exercised live"
    then: "no regression of either defect may appear"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if either defect recurs, even if the other passes."
  - ac_id: TASK-REL-011-CERTIFY-R1-AC-04
    description: "Five evidence pieces present or produced/backfilled"
    given: "the certification evidence is assembled"
    when: "the five evidence pieces are reviewed"
    then: "each piece must be present or explicitly produced/backfilled as specified below"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if any piece is missing, stale, or represented only by prose."

# Dependencies
dependencies: >-
  Forge live on Oracle Server 1:8006; access to the shared HTTP pool path and delegate READY→running transition; evidence-pack access for the original REL-011 fix, if available.
dependency_status: BLOCKED_SOURCE

# Live-proof route: 13 standard keys; unsupported keys marked BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: TASK-REL-011-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: Oracle Server 1
  target_service: >-
    Forge live service on Oracle Server 1:8006
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    On live Forge at Oracle Server 1:8006, exercise the shared HTTP pool path and the delegate READY→running transition; assert no cross-loop failure and no task parked in READY forever.
  verification_method: >-
    On live Forge at Oracle Server 1:8006, exercise the shared HTTP pool path and the delegate READY→running transition; assert no cross-loop failure and no task parked in READY forever.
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

End of TASK-REL-011-CERTIFY-R1 record.
