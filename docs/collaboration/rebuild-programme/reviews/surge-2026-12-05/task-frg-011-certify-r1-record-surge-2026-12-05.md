Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation pending)
# Assessed group state: 0/24 READY; CERTIFY — evidence reconciliation and independent verdict pending
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum (from member execution metadata in source).
# target_host: Oracle Server 1 — valid strict enum; source execution metadata says 'Oracle Server 1' (group table: Oracle Server 1:8006). Note: TASK-STANDARD-v1 strict enum value is 'Oracle Server 1', not 'Oracle Server 1:8006'.
# scoreboard_tier: P1_UNIVERSE — valid tier (from member execution metadata in source).
# priority: BLOCKED_SOURCE — no priority stated in the member design or group context in source.

task_id: TASK-FRG-011-CERTIFY-R1
legacy_id: TASK-FRG-011
title: "Authoritative verdict derivation/stamping invariant ONLY (narrowed)"
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-FRG-011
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
  When Forge finalizes a task, the system must derive and stamp exactly one authoritative verdict from Forge/app/verification/verdict.py via OrchestratorCore.apply_final_verdict, satisfying the verdict-invariant assertions, without a competing verdict surfacing.
scope_in: >-
  This member certifies ONLY the authoritative verdict derivation/stamping invariant. The /v1/task/execute E2E certifies under TASK-P12-03 / TASK-FRG-039; golden-value classification under TASK-FRG-013; short-settle bypasses under TASK-FRG-014; RecoveryEngine create-route under TASK-FRG-016. Do NOT design those into this member. The invariant itself is: verdict.py via OrchestratorCore.apply_final_verdict; propagation across delegate execute_now/status/verify; stricter-verdict precedence; PARTIAL never surfacing as SUCCESS; FAILED→SUCCESS only for positively-identified superseded gate verdicts; REL-019 guard + FORGE-002 demotion preserved.
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE
five_evidence_pieces_source: >-
  (1) merged_commit_sha — reconcile the original FRG-011 merge SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack. (3) deploy_proof — attach deployment evidence that the verdict invariant code is in live Forge on Oracle Server 1:8006. (4) live_behavioral_probe — attach the live verdict-derivation/stamping probe (finalization evidence, per-surface verdicts, precedence and PARTIAL/FAILED cases). (5) independent_verdict — a named non-author verifier signs off on the invariant only.

# Sizing and execution
estimated_worker_hours: "3-6h (source sizing range)"
size_band: M
sizing_rationale: >-
  M — 3–6 hours. The invariant has six sub-assertions across three delegate surfaces.
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: BLOCKED_SOURCE
test_fixtures: BLOCKED_SOURCE
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — transcribed as given in source; missing sub-fields marked BLOCKED_SOURCE.
acceptance_criteria:
  - ac_id: TASK-FRG-011-CERTIFY-R1-AC-01
    description: "Exactly one authoritative verdict derived and stamped"
    given: "a task reaches finalization live on Oracle Server 1:8006"
    when: "OrchestratorCore.apply_final_verdict runs"
    then: "exactly one authoritative verdict must be derived from verdict.py and stamped"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if no verdict is stamped, multiple verdicts compete, or the derivation is not from verdict.py."
  - ac_id: TASK-FRG-011-CERTIFY-R1-AC-02
    description: "Verdict propagates across delegate surfaces"
    given: "the verdict is derived"
    when: "it propagates across delegate execute_now/status/verify"
    then: "the same authoritative verdict must be visible in each surface"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if any surface shows a different verdict."
  - ac_id: TASK-FRG-011-CERTIFY-R1-AC-03
    description: "Stricter verdict precedence"
    given: "competing verdicts of different severity"
    when: "precedence is applied"
    then: "the stricter verdict must win"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if a weaker verdict overrides a stricter one."
  - ac_id: TASK-FRG-011-CERTIFY-R1-AC-04
    description: "PARTIAL never surfaces as SUCCESS"
    given: "a task is PARTIAL"
    when: "its verdict is surfaced"
    then: "it must never surface as SUCCESS"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if PARTIAL is reported as SUCCESS in any surface."
  - ac_id: TASK-FRG-011-CERTIFY-R1-AC-05
    description: "FAILED to SUCCESS only for superseded gate verdicts"
    given: "a FAILED verdict"
    when: "a SUCCESS is claimed"
    then: "it is permitted only for positively-identified superseded gate verdicts"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if any other FAILED→SUCCESS transition occurs."
  - ac_id: TASK-FRG-011-CERTIFY-R1-AC-06
    description: "REL-019 guard and FORGE-002 demotion preserved"
    given: "the REL-019 unexplained-failure guard and FORGE-002 demotion"
    when: "they apply"
    then: "both must be preserved in the final verdict"
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: "Fail if either is lost or overridden."

# Dependencies
dependencies: >-
  Forge live on Oracle Server 1:8006; verdict.py and OrchestratorCore.apply_final_verdict; delegate execute_now/status/verify surfaces; TASK-REL-019 (guard), FORGE-002 (demotion); TASK-P12-03 / TASK-FRG-039, TASK-FRG-013, TASK-FRG-014, TASK-FRG-016 are OUT OF SCOPE for this member (they certify separately).
dependency_status: BLOCKED_SOURCE

# Live-proof route: 13 standard keys; unsupported keys marked BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: TASK-FRG-011-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: Oracle Server 1
  target_service: >-
    Forge live service on Oracle Server 1:8006
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    Exercise verdict derivation/stamping live on Oracle Server 1:8006 and assert the invariant: one authoritative verdict, propagation, stricter precedence, PARTIAL never SUCCESS, FAILED→SUCCESS only for positively-identified superseded gate verdicts, REL-019 guard + FORGE-002 demotion preserved.
  verification_method: >-
    Exercise verdict derivation/stamping live on Oracle Server 1:8006 and assert the invariant: one authoritative verdict, propagation, stricter precedence, PARTIAL never SUCCESS, FAILED→SUCCESS only for positively-identified superseded gate verdicts, REL-019 guard + FORGE-002 demotion preserved.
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

End of TASK-FRG-011-CERTIFY-R1 record.
