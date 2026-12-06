Surge filing 2026-12-05. Source: DESIGN_BRIEFS.md (Set 11, Set 30). Brief authored by the Dec-3/Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY — pending coordinator batch gate (Gemini review per Law 8).
# STRICT ENUM CHECK: task_class BLOCKED_SOURCE — BLOCKED_SOURCE; target_host None — BLOCKED_SOURCE; scoreboard_tier None — BLOCKED_SOURCE.

task_id: TASK-REL-131
legacy_id: TASK-REL-131
title: BLOCKED_SOURCE
task_class: BLOCKED_SOURCE
legacy_source_ids:
  - TASK-REL-131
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
target_host: BLOCKED_SOURCE
scoreboard_tier: BLOCKED_SOURCE
problem_statement: BLOCKED_SOURCE
user_impact: BLOCKED_SOURCE
desired_outcome: |-
  The Oracle FRIDAY outage root cause (CD run 46139628757, disabled S1 units, journal gap) is diagnosed and addressed.
original_claim: null
canonical_claim: |-
  The Oracle FRIDAY outage root cause (CD run 46139628757, disabled S1 units, journal gap) is diagnosed and addressed.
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
  - ac_id: TASK-REL-131-AC-01
    criterion_source: claim behaviour stated in the brief
    description: |-
      The Oracle FRIDAY outage root cause (CD run 46139628757, disabled S1 units, journal gap) is diagnosed and addressed.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-REL-131-AC-02
    criterion_source: live proof route stated in the brief
    description: |-
      Live proof still missing is live verification of service/journal state and real request handling rather than a health check.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-REL-131-AC-03
    criterion_source: evidence contract stated in the brief
    description: |-
      File merged_commit_sha, ci_run_url, deploy_proof, raw live probe/log output, and a non-author independent_verdict.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
dependencies_from_brief: "Depends on target server/FRIDAY-Server:10000 unit state."
dependencies: BLOCKED_SOURCE
dependency_status: BLOCKED_SOURCE
live_proof_route:
  proof_route_id: TASK-REL-131
  proof_mode: BLOCKED_SOURCE
  target_server: BLOCKED_SOURCE
  target_service: BLOCKED_SOURCE
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: BLOCKED_SOURCE
  verification_method: |-
    Live proof still missing is live verification of service/journal state and real request handling rather than a health check.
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
  The Oracle FRIDAY outage root cause (CD run 46139628757, disabled S1 units, journal gap) is diagnosed and addressed. Live proof still missing is live verification of service/journal state and real request handling rather than a health check. File merged_commit_sha, ci_run_url, deploy_proof, raw live probe/log output, and a non-author independent_verdict. Depends on target server/FRIDAY-Server:10000 unit state.
additional_briefs:
  - set: Set 30 (SET 30 — MERGED-state briefs, FRIDAY & voice lane, parts 1 + 2 (Gemini lane 4, 2026-12-03))
    brief_text: |-
      TASK-REL-131 — Claim: The fleet-health investigation into CD run 46139628757, disabled S1 units, and journal gaps is resolved with FRIDAY-Server:10000 operating cleanly. Live proof route: Run a live end-to-end chat/action probe on FRIDAY-Server:10000 and inspect fleet-health/unit/journal state across the affected hosts (never a health check alone) to prove the outage/gap condition is cleared; fails if S1 unit/journal/CD issues leave live execution broken or misreported. Five evidence pieces: merged commit SHA, CI run link, deploy proof on FRIDAY-Server:10000, live fleet/unit/journal + FRIDAY-Server:10000 behavioral probe output, and non-author verdict. Dependencies: bridge MCP access, S1/journal diagnostics, and FRIDAY-Server:10000 runtime.
blocked_source_register:
  - "title: not stated in the brief heading — BLOCKED_SOURCE"
  - "lane / worker_queue / priority / scoreboard_tier: lane not derivable from the brief, its set heading, or the task-ID prefix — BLOCKED_SOURCE"
  - "target_host: not uniquely derivable — brief's claim/route names 0 candidate hosts (none) — BLOCKED_SOURCE (never guessed)"
  - "live_proof_route.target_service: no unique host:port stated in the brief — BLOCKED_SOURCE"
  - "acceptance_criteria: full 8-field ACs (given / when / then / measurable_assertion / failure_condition per criterion) not supplied by the brief — AC entries below carry only the brief's own claim, proof-route and evidence statements verbatim as description"
  - "live_proof_route: the following of the 13 keys are not derivable from the brief and are marked BLOCKED_SOURCE individually: target_environment, entrypoint, trigger, input_fixture, expected_observable_result, evidence_destination, safety_constraints, cleanup_procedure, target_server, target_service"
  - "sizing: estimated_worker_hours, size_band and sizing_rationale not stated in the brief — BLOCKED_SOURCE"
  - "problem/outcome detail: user_impact not stated in the brief; problem_statement also not stated (the brief carries no family-failure statement) — BLOCKED_SOURCE"
  - "execution detail: implementation_approach, affected_files_or_services, test_fixtures, resource_requirements, risk_level and rollback_plan not stated in the brief — BLOCKED_SOURCE"
  - "scope: scope_in, scope_out and expected_deliverables not separately stated in the brief — BLOCKED_SOURCE"
  - "lineage: source_record_url and original_status / original_evidence_summary not supplied by the brief — null (not invented)"
