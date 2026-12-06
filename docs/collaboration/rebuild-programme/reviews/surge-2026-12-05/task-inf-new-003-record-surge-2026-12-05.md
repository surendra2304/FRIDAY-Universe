Surge filing 2026-12-05. Source file: reviews/chatgpt-set4-relabel-pack-2026-12-04.md (programme reviews dir) — Set 4 Tier 1 RE-LABEL record pack, Records for TASK-INF-NEW-003.
Design authored by the Dec-4 reviewer lanes (ChatGPT 1, "Reverification programme design" conversation 6b113014-a3b8-83ee-9596-905344937861); normalized to TASK-STANDARD-v1 shape by the surge preparer (Surge Preparer 8) 2026-12-05. Substance not invented — gaps marked BLOCKED_SOURCE.
Status: DRAFT — BLOCKED_SOURCE (see register). READY: NO. Claimable: false.
Source caveats carried: this task_id is PROPOSAL_ONLY in the source (a proposed new ID, not a reservation); the source sizing is BLOCKED_SOURCE (the full original design body in SET4_DESIGNS.md was not accessible to the pack author, and no replacement estimate was invented).

# RE-AUTHORED 2026-12-05 — surge normalization of the Dec-4 design sources.
# Not a recovered original. Original YAML is SOURCE_NOT_RECOVERABLE.
#
# Required carried-forward statement:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."
#
# Design author: ChatGPT 1
# Gate status: DRAFT — BLOCKED_SOURCE
# READY: NO
# Claimable: false
#
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum (Inference
# service behaviour on the live FRIDAY-Server path, PRODUCTION_LIVE
# route as stated in the source).
# target_host: FRIDAY-Server — valid strict enum; as stated in the source.
# scoreboard_tier: P1_UNIVERSE — valid tier (Inference lane is P1).
# priority: P1 — as stated in the source.

task_id: TASK-INF-NEW-003
legacy_id: TASK-INF-003-W5
title: "Inference Wave 5 routing and execution under live load"
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-INF-003-W5
source_record_url: "https://chatgpt.com/c/6b113014-a3b8-83ee-9596-905344937861"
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
lane: INFERENCE
affected_agents:
  - INFERENCE
component: "Wave 5 routing and live execution path"
task_type: implementation
priority: P1
author: ChatGPT 1
worker_queue: INFERENCE
assigned_worker: ""

# Host and scoreboard
target_host: FRIDAY-Server
scoreboard_tier: P1_UNIVERSE

# Problem and outcome
problem_statement: >-
  Per the source identity distinction: the existing board title for TASK-INF-003-W5 is a Wave 5 key-pool health monitor (per-key live/dead/exhausted probing, separation of the third-party pool, fingerprints-only identity), which remains under TASK-INF-003-W5 and its companion re-proof TASK-RP-INF-003-W5. This re-labelled record carries the distinct Wave 5 routing and execution design under live load.
user_impact: BLOCKED_SOURCE
desired_outcome: >-
  The Wave 5 routing and execution design is implemented under TASK-INF-NEW-003 and proven live: routing per the Wave 5 standard, valid completion outcomes under the approved live-load profile, and attributable latency telemetry evaluated against approved criteria.
original_claim: null
canonical_claim: >-
  When the approved Wave 5 request set is executed through the live Inference routing path under the approved live-load profile, each selected route/model/tier must match the Wave 5 routing standard, each request must produce the valid completion or explicit terminal outcome the Wave 5 contract specifies, and per-request latency telemetry must be captured and evaluated against the approved criteria, without silent misrouting, dropped requests, or invented thresholds.

scope_in:
  - Wave 5 routing per the TASK-INF-016 / TASK-INF-CANON-01 contracts.
  - Live execution of the Wave 5 request set under the approved live-load profile.
  - Per-request latency telemetry and evaluation.
scope_out:
  - The old board row's per-key live/dead/exhausted health monitor, which remains under TASK-INF-003-W5 and is covered by TASK-RP-INF-003-W5 (source scope_out).
expected_deliverables:
  - Implementation of the re-labelled design under TASK-INF-NEW-003 on the live Inference path (FRIDAY-Server:8001), proven by the live_proof_route below.

# Sizing and execution
estimated_worker_hours: BLOCKED_SOURCE
size_band: BLOCKED_SOURCE
sizing_rationale: >-
  Per the source: the estimate must be carried over from the original
  TASK-INF-003-W5 design in SET4_DESIGNS.md; that full design body was not
  accessible to the pack author and no replacement estimate is invented.
implementation_approach: BLOCKED_SOURCE
affected_files_or_services:
  - Inference service on FRIDAY-Server (:8001)
test_fixtures:
  - BLOCKED_SOURCE — exact fixtures from the original SET4_DESIGNS.md design body (see BLOCKED_SOURCE register).
resource_requirements:
  - FRIDAY-Server / Inference (:8001) access.
  - The dependency contracts named below.
risk_level: HIGH
rollback_plan: BLOCKED_SOURCE

# BLOCKED_SOURCE register (from the source pack's consolidated
# six-piece register for this record):
# - Full design body and original estimate from SET4_DESIGNS.md.
# - Wave 5 load profile and latency criteria (per the source consolidated register).

# Acceptance criteria — three criteria, as given in the source.
acceptance_criteria:
  - ac_id: TASK-INF-NEW-003-AC-01
    description: >-
      Routing follows the Wave 5 standard. (source label AC-1; ID normalized to the programme AC-ID form.)
    given: >-
      The approved Wave 5 case set, routing oracle, and applicable TASK-INF-016/TASK-INF-CANON-01 contracts are available.
    when: >-
      Each approved Wave 5 request is submitted through the live Inference routing path.
    then: >-
      The selected route/model/tier matches the expected Wave 5 routing result for that case.
    measurable_assertion: >-
      Every case in the recovered Wave 5 routing matrix has an attributable route result and comparison outcome; no unapproved route is accepted.
    evidence_to_capture:
      - Case ID, input fixture, expected route, actual route, request trace, comparison result.
    failure_condition: >-
      Any case is silently misrouted, lacks an attributable routing result, or is judged against an invented expectation.
  - ac_id: TASK-INF-NEW-003-AC-02
    description: >-
      Live executions produce valid completion outcomes. (source label AC-2; ID normalized to the programme AC-ID form.)
    given: >-
      The approved Wave 5 live execution fixtures and completion criteria are available.
    when: >-
      The Wave 5 request set is executed through the real Inference service under the approved live-load profile.
    then: >-
      Each request produces the valid completion or explicit terminal outcome specified by the Wave 5 contract.
    measurable_assertion: >-
      All requests have attributable terminal outcomes; every result marked successful satisfies the recovered completion contract.
    evidence_to_capture:
      - Request/correlation IDs, completion outcomes, response validation, and failure/terminal-state records.
    failure_condition: >-
      Any request is silently dropped, falsely reported as complete, or has no attributable terminal outcome.
  - ac_id: TASK-INF-NEW-003-AC-03
    description: >-
      Latency telemetry is observable and evaluated. (source label AC-3; ID normalized to the programme AC-ID form.)
    given: >-
      The approved Wave 5 latency measurement method and thresholds have been recovered.
    when: >-
      The live execution probe runs and captures per-request latency.
    then: >-
      The required latency telemetry is attributable to the Wave 5 requests and is evaluated against the approved criteria.
    measurable_assertion: >-
      Every request included in the Wave 5 latency population has a valid measurement and a PASS/FAIL comparison against its applicable approved limit.
    evidence_to_capture:
      - Measurement method/version, request population, per-request latency, aggregate result, and comparison to approved thresholds.
    failure_condition: >-
      Measurements are absent, not attributable, collected from synthetic-only runs, or compared against an invented threshold.

# Dependencies
dependencies:
  - id: TASK-INF-016
    owning_lane: INFERENCE
    service_resource: Adaptive routing policy (INFERENCE / FRIDAY-Server:8001)
    required_state: AVAILABLE
    exact_prerequisite: >-
      The current adaptive-routing policy must be available and its expected model/tier decisions used where relevant to the Wave 5 routing standard.
    independence: >-
      This task consumes the routing policy; it does not replace or redefine it.
  - id: TASK-INF-CANON-01
    owning_lane: INFERENCE
    service_resource: Canonical Inference routing/execution contract (INFERENCE / FRIDAY-Server:8001)
    required_state: AVAILABLE
    exact_prerequisite: >-
      The canonical Inference routing/execution contract referenced by the original design must be available.
    independence: >-
      This design must implement against the canonical contract rather than creating a parallel rule.
dependency_status: >-
  Dependencies as stated in the source; the Wave 5 load profile and latency criteria are BLOCKED_SOURCE (see register).

# Live-proof route: route id and mode as given in the source; the
# remaining keys are as stated in the source record or BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: INF-NEW-003-LIVE-01
  proof_mode: PRODUCTION_LIVE
  target_server: FRIDAY-Server
  target_service: Inference service (:8001) — Wave 5 routing and live execution path
  target_environment: Live Inference service on FRIDAY-Server.
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE — exact fixture and schema/parameter assertions from SET4_DESIGNS.md and the dependency contracts (source).
  expected_observable_result: The acceptance criteria above pass against the real service with attributable request traces.
  verification_method: BLOCKED_SOURCE
  evidence_destination: "SET4/RELABEL/TASK-INF-NEW-003/ (per the source)"
  safety_constraints: No mock-only substitution for the dependency contracts (source); health/process-up results are never proof (TASK-STANDARD-v1).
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

End of TASK-INF-NEW-003 record.
