Surge filing 2026-12-05. Source: DESIGN_BRIEFS.md (Set 33). Brief authored by the Dec-3/Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).
# STRICT ENUM CHECK: task_class live_service — valid TASK-STANDARD-v1 enum; target_host IntelX-Server — valid strict enum; scoreboard_tier P1_UNIVERSE — valid.

task_id: TASK-FUT-018
legacy_id: TASK-FUT-018
title: |-
  Futuris: forecast quality - verify the last 3 scheduler cycles produced real forecasts and score the oldest unscored forecasts against outcomes.
task_class: live_service
legacy_source_ids:
  - TASK-FUT-018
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
  Family failure note: synthetic/empty scheduler outputs, stale/unscored backlog, or conflating scoring machinery with forecast quality.
user_impact: BLOCKED_SOURCE
desired_outcome: |-
  the last 3 scheduler cycles on IntelX-Server:8004 produce real forecasts (not synthetic/fallback) and oldest unscored forecasts are scored against outcomes, without claiming forecast quality proof from scoring machinery alone.
original_claim: null
canonical_claim: |-
  the last 3 scheduler cycles on IntelX-Server:8004 produce real forecasts (not synthetic/fallback) and oldest unscored forecasts are scored against outcomes, without claiming forecast quality proof from scoring machinery alone.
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
  - ac_id: TASK-FUT-018-AC-01
    criterion_source: claim behaviour stated in the brief
    description: |-
      the last 3 scheduler cycles on IntelX-Server:8004 produce real forecasts (not synthetic/fallback) and oldest unscored forecasts are scored against outcomes, without claiming forecast quality proof from scoring machinery alone.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-FUT-018-AC-02
    criterion_source: live proof route stated in the brief
    description: |-
      Live proof route: deploy to Futuris on IntelX-Server:8004 with >=30s probe timeout (never a health check), run a live behavioural probe inspecting real forecasts produced by the last 3 scheduler cycles and scoring oldest unscored forecasts, and verify persisted score state rather than a health ping.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-FUT-018-AC-03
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
  Dependencies: IntelX-Server:8004 scheduler, honesty/provenance rules (TASK-FUT-002), and scoring store.
dependency_ids_mentioned_in_brief:
  - TASK-FUT-002
dependencies: BLOCKED_SOURCE
dependency_status: BLOCKED_SOURCE
live_proof_route:
  proof_route_id: TASK-FUT-018
  proof_mode: SANDBOX_LIVE
  target_server: IntelX-Server
  target_service: BLOCKED_SOURCE
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: BLOCKED_SOURCE
  verification_method: |-
    Live proof route: deploy to Futuris on IntelX-Server:8004 with >=30s probe timeout (never a health check), run a live behavioural probe inspecting real forecasts produced by the last 3 scheduler cycles and scoring oldest unscored forecasts, and verify persisted score state rather than a health ping.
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
  TASK-FUT-018 (MERGED)— Futuris: forecast quality - verify the last 3 scheduler cycles produced real forecasts and score the oldest unscored forecasts against outcomes. Family: forecast accuracy scoring (canonical anchor: TASK-FUT-017). Claim: the last 3 scheduler cycles on IntelX-Server:8004 produce real forecasts (not synthetic/fallback) and oldest unscored forecasts are scored against outcomes, without claiming forecast quality proof from scoring machinery alone. Live proof route: deploy to Futuris on IntelX-Server:8004 with >=30s probe timeout (never a health check), run a live behavioural probe inspecting real forecasts produced by the last 3 scheduler cycles and scoring oldest unscored forecasts, and verify persisted score state rather than a health ping. Five evidence pieces: merged_commit_sha, ci_run_url, deploy_proof, raw live behavioural probe output, and a non-author independent_verdict. Dependencies: IntelX-Server:8004 scheduler, honesty/provenance rules (TASK-FUT-002), and scoring store. Family failure note: synthetic/empty scheduler outputs, stale/unscored backlog, or conflating scoring machinery with forecast quality.
blocked_source_register:
  - "live_proof_route.target_service: no unique host:port stated in the brief — BLOCKED_SOURCE"
  - "acceptance_criteria: full 8-field ACs (given / when / then / measurable_assertion / failure_condition per criterion) not supplied by the brief — AC entries below carry only the brief's own claim, proof-route and evidence statements verbatim as description"
  - "live_proof_route: the following of the 13 keys are not derivable from the brief and are marked BLOCKED_SOURCE individually: target_environment, entrypoint, trigger, input_fixture, expected_observable_result, evidence_destination, safety_constraints, cleanup_procedure, target_service"
  - "sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the brief — BLOCKED_SOURCE"
  - "problem/outcome detail: user_impact not stated in the brief — BLOCKED_SOURCE"
  - "execution detail: implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated in the brief — BLOCKED_SOURCE"
  - "scope: scope_in, scope_out and expected_deliverables not separately stated in the brief — BLOCKED_SOURCE"
  - "lineage: source_record_url and original_status / original_evidence_summary not supplied by the brief — null (not invented)"
