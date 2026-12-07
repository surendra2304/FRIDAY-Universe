Surge filing 2026-12-05. Source: DESIGN_BRIEFS.md (Set 11, Set 30). Brief authored by the Dec-3/Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).
# STRICT ENUM CHECK: task_class live_service — valid TASK-STANDARD-v1 enum; target_host FRIDAY-Server — valid strict enum; scoreboard_tier None — BLOCKED_SOURCE.

task_id: TASK-REL-002
legacy_id: TASK-REL-002
title: BLOCKED_SOURCE
task_class: live_service
legacy_source_ids:
  - TASK-REL-002
source_record_url: null
source_board_state: null
original_status: null
original_evidence_summary: null
recreation_batch: RECREATE-SURGE-2026-12-05
record_disposition: ACTIVE_RECREATE
duplicate_of: null
supersedes: null
created_at: 2026-12-05
schema_version: 1.0
lane: BLOCKED_SOURCE
affected_agents: BLOCKED_SOURCE
component: BLOCKED_SOURCE
task_type: BLOCKED_SOURCE
priority: BLOCKED_SOURCE
author: "Gemini reviewer lanes (design brief, 2026-12-03) — normalized by surge preparer 2026-12-05"
worker_queue: BLOCKED_SOURCE
assigned_worker: ""
target_host: FRIDAY-Server
scoreboard_tier: BLOCKED_SOURCE
problem_statement: BLOCKED_SOURCE
user_impact: BLOCKED_SOURCE
desired_outcome: The failing voice-regressions CI job root cause is fixed so voice regression checks pass reliably.
original_claim: null
canonical_claim: The failing voice-regressions CI job root cause is fixed so voice regression checks pass reliably.
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE
estimated_worker_hours: BLOCKED_SOURCE
size_band: BLOCKED_SOURCE
sizing_rationale: BLOCKED_SOURCE
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: BLOCKED_SOURCE
test_fixtures: BLOCKED_SOURCE
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: BLOCKED_SOURCE
acceptance_criteria:
  - ac_id: TASK-REL-002-AC-01
    criterion_source: claim behaviour stated in the brief
    description: The failing voice-regressions CI job root cause is fixed so voice regression checks pass reliably.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-REL-002-AC-02
    criterion_source: live proof route stated in the brief
    description: |-
      Live proof still missing is a green voice-regressions CI run paired with live FRIDAY-Server:10000 voice session behaviour (never a health check), where Surendra's real-use re-test governs voice acceptance and probes are supporting evidence only.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-REL-002-AC-03
    criterion_source: evidence contract stated in the brief
    description: |-
      File merged_commit_sha, ci_run_url, deploy_proof, raw CI + live session/probe evidence, and a non-author independent_verdict. Coordinates with TASK-REL-149 and FRIDAY-Server:10000.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
dependencies: BLOCKED_SOURCE
dependency_status: BLOCKED_SOURCE
live_proof_route:
  proof_route_id: TASK-REL-002
  proof_mode: SANDBOX_LIVE
  target_server: FRIDAY-Server
  target_service: "FRIDAY-Server:10000"
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: BLOCKED_SOURCE
  verification_method: |-
    Live proof still missing is a green voice-regressions CI run paired with live FRIDAY-Server:10000 voice session behaviour (never a health check), where Surendra's real-use re-test governs voice acceptance and probes are supporting evidence only.
  evidence_destination: BLOCKED_SOURCE
  safety_constraints: BLOCKED_SOURCE
  cleanup_procedure: BLOCKED_SOURCE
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
brief_sets:
  - Set 11 (SET 11)
  - Set 30 (SET 30 — MERGED-state briefs, FRIDAY & voice lane, parts 1 + 2 (Gemini lane 4, 2026-12-03))
source_brief_text: |-
  The failing voice-regressions CI job root cause is fixed so voice regression checks pass reliably. Live proof still missing is a green voice-regressions CI run paired with live FRIDAY-Server:10000 voice session behaviour (never a health check), where Surendra's real-use re-test governs voice acceptance and probes are supporting evidence only. File merged_commit_sha, ci_run_url, deploy_proof, raw CI + live session/probe evidence, and a non-author independent_verdict. Coordinates with TASK-REL-149 and FRIDAY-Server:10000.
additional_briefs:
  - set: Set 30 (SET 30 — MERGED-state briefs, FRIDAY & voice lane, parts 1 + 2 (Gemini lane 4, 2026-12-03))
    brief_text: |-
      TASK-REL-002 — Claim: The voice-regressions CI job failure is root-caused and fixed so voice regression checks pass reliably. Live proof route: Run the voice-regressions CI check on the merged commit and pair it with the owner's real-use voice re-test on FRIDAY-Server:10000 (with supporting voice turn probes) to confirm live voice behavior matches passing regression tests; fails if voice-regressions CI fails or live voice exhibits the regression. Five evidence pieces: merged commit SHA, passing CI run link, deploy proof on FRIDAY-Server:10000, owner real-use voice re-test + supporting probe output, and non-author verdict. Dependencies: CI voice-regression test suite and FRIDAY-Server:10000 voice runtime.
blocked_source_register:
  - "title: not stated in the brief heading — BLOCKED_SOURCE"
  - "lane / worker_queue / priority / scoreboard_tier: lane not derivable from the brief, its set heading, or the task-ID prefix — BLOCKED_SOURCE"
  - "acceptance_criteria: full 8-field ACs (given / when / then / measurable_assertion / failure_condition per criterion) not supplied by the brief — AC entries below carry only the brief's own claim, proof-route and evidence statements verbatim as description"
  - "live_proof_route: the following of the 13 keys are not derivable from the brief and are marked BLOCKED_SOURCE individually: target_environment, entrypoint, trigger, input_fixture, expected_observable_result, evidence_destination, safety_constraints, cleanup_procedure"
  - "sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the brief — BLOCKED_SOURCE"
  - "problem/outcome detail: user_impact not stated in the brief; problem_statement also not stated (the brief carries no family-failure statement) — BLOCKED_SOURCE"
  - "execution detail: implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated in the brief — BLOCKED_SOURCE"
  - "scope: scope_in, scope_out and expected_deliverables not separately stated in the brief — BLOCKED_SOURCE"
  - "lineage: source_record_url and original_status / original_evidence_summary not supplied by the brief — null (not invented)"
  - "dependencies: no dependency statement in the brief — BLOCKED_SOURCE"
