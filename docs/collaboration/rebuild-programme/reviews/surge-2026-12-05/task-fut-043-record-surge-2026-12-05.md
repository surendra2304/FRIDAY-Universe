Surge filing 2026-12-05. Source: DESIGN_BRIEFS.md (Set 33). Brief authored by the Dec-3/Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).
# STRICT ENUM CHECK: task_class live_service — valid TASK-STANDARD-v1 enum; target_host IntelX-Server — valid strict enum; scoreboard_tier P1_UNIVERSE — valid.

task_id: TASK-FUT-043
legacy_id: TASK-FUT-043
title: |-
  Futuris: live-class forecast interval coverage - fix the standing 0.0 coverage_90 on friday:fleet:forecast_demand_24h.
task_class: live_service
legacy_source_ids:
  - TASK-FUT-043
source_record_url: null
source_board_state: MERGED
original_status: null
original_evidence_summary: null
recreation_batch: RECREATE-SURGE-2026-12-05
record_disposition: ACTIVE_RECREATE
duplicate_of: null
supersedes: null
created_at: 2026-12-05
schema_version: 1.0
lane: FUTURIS
affected_agents:
  - Futuris
component: BLOCKED_SOURCE
task_type: BLOCKED_SOURCE
priority: P2
author: "Gemini reviewer lanes (design brief, 2026-12-03) — normalized by surge preparer 2026-12-05"
worker_queue: FUTURIS
assigned_worker: ""
target_host: IntelX-Server
scoreboard_tier: P1_UNIVERSE
problem_statement: |-
  Family failure note: coverage_90 stuck at 0.0 or undefined/NaN, or claiming quality proof without verified actuals.
user_impact: BLOCKED_SOURCE
desired_outcome: |-
  coverage_90 on friday:fleet:forecast_demand_24h moves off the broken 0.0 baseline and computes valid live-class interval coverage (QUALITY_PROOF only when live probe measures actual forecast interval error/coverage against real outcomes).
original_claim: null
canonical_claim: |-
  coverage_90 on friday:fleet:forecast_demand_24h moves off the broken 0.0 baseline and computes valid live-class interval coverage (QUALITY_PROOF only when live probe measures actual forecast interval error/coverage against real outcomes).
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
  - ac_id: TASK-FUT-043-AC-01
    criterion_source: claim behaviour stated in the brief
    description: |-
      coverage_90 on friday:fleet:forecast_demand_24h moves off the broken 0.0 baseline and computes valid live-class interval coverage (QUALITY_PROOF only when live probe measures actual forecast interval error/coverage against real outcomes).
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-FUT-043-AC-02
    criterion_source: live proof route stated in the brief
    description: |-
      Live proof route: deploy to Futuris on IntelX-Server:8004 with >=30s probe timeout (never a health check), run a live behavioural probe evaluating friday:fleet:forecast_demand_24h interval coverage on real data, and verify non-broken coverage_90 calculation and persisted output rather than a health ping.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-FUT-043-AC-03
    criterion_source: evidence contract stated in the brief
    description: |-
      Five evidence pieces: merged_commit_sha, ci_run_url, deploy_proof, raw live behavioural probe output, and a non-author independent_verdict.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
dependencies_from_brief: |-
  Dependencies: friday:fleet:forecast_demand_24h series/outcomes and IntelX-Server:8004 calibration/scoring code.
dependencies: BLOCKED_SOURCE
dependency_status: BLOCKED_SOURCE
live_proof_route:
  proof_route_id: TASK-FUT-043
  proof_mode: SANDBOX_LIVE
  target_server: IntelX-Server
  target_service: "IntelX-Server:8004"
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: BLOCKED_SOURCE
  verification_method: |-
    Live proof route: deploy to Futuris on IntelX-Server:8004 with >=30s probe timeout (never a health check), run a live behavioural probe evaluating friday:fleet:forecast_demand_24h interval coverage on real data, and verify non-broken coverage_90 calculation and persisted output rather than a health ping.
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
  - Set 33 (SET 33 — MERGED-state briefs, Futuris lane (Gemini lane 3, 2026-12-03))
source_brief_text: |-
  TASK-FUT-043 (MERGED)— Futuris: live-class forecast interval coverage - fix the standing 0.0 coverage_90 on friday:fleet:forecast_demand_24h. Family: calibration/coverage (canonical anchor: TASK-FUT-043). Claim: coverage_90 on friday:fleet:forecast_demand_24h moves off the broken 0.0 baseline and computes valid live-class interval coverage (QUALITY_PROOF only when live probe measures actual forecast interval error/coverage against real outcomes). Live proof route: deploy to Futuris on IntelX-Server:8004 with >=30s probe timeout (never a health check), run a live behavioural probe evaluating friday:fleet:forecast_demand_24h interval coverage on real data, and verify non-broken coverage_90 calculation and persisted output rather than a health ping. Five evidence pieces: merged_commit_sha, ci_run_url, deploy_proof, raw live behavioural probe output, and a non-author independent_verdict. Dependencies: friday:fleet:forecast_demand_24h series/outcomes and IntelX-Server:8004 calibration/scoring code. Family failure note: coverage_90 stuck at 0.0 or undefined/NaN, or claiming quality proof without verified actuals.
blocked_source_register:
  - "acceptance_criteria: full 8-field ACs (given / when / then / measurable_assertion / failure_condition per criterion) not supplied by the brief — AC entries below carry only the brief's own claim, proof-route and evidence statements verbatim as description"
  - "live_proof_route: the following of the 13 keys are not derivable from the brief and are marked BLOCKED_SOURCE individually: target_environment, entrypoint, trigger, input_fixture, expected_observable_result, evidence_destination, safety_constraints, cleanup_procedure"
  - "sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the brief — BLOCKED_SOURCE"
  - "problem/outcome detail: user_impact not stated in the brief — BLOCKED_SOURCE"
  - "execution detail: implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated in the brief — BLOCKED_SOURCE"
  - "scope: scope_in, scope_out and expected_deliverables not separately stated in the brief — BLOCKED_SOURCE"
  - "lineage: source_record_url and original_status / original_evidence_summary not supplied by the brief — null (not invented)"
