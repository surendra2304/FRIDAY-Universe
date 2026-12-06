Surge filing 2026-12-05. Source file: reviews/chatgpt-set4-relabel-pack-2026-12-04.md (programme reviews dir) — Set 4 Tier 1 RE-LABEL record pack, Records for TASK-INF-NEW-002.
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

task_id: TASK-INF-NEW-002
legacy_id: TASK-INF-001
title: "Inference core chat/completion serving with truthful provider attribution"
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-INF-001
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
component: "Core chat/completion gateway, provider routing, response attribution, and error handling"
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
  Per the source identity distinction: the original board export describes TASK-INF-001 as an audit of both Oracle VMs and their service/resource posture; that behaviour stays with the old ID and its companion re-proof record TASK-RP-INF-001. This re-labelled record carries the core Inference chat/completion implementation design from the Set 4 design brief.
user_impact: BLOCKED_SOURCE
desired_outcome: >-
  Core chat/completion serving is implemented under TASK-INF-NEW-002 and proven live: real requests served through the gateway, truthful model/provider attribution, and clean provider-failure handling.
original_claim: null
canonical_claim: >-
  When a valid chat/completion request is served through the real Inference gateway on FRIDAY-Server, the response must satisfy the gateway contract, the caller-facing model/provider attribution must match the actual selected and serving model/provider, and provider failures must produce the defined safe fallback or clean terminal error, without leaked provider exceptions or falsely successful completions.

scope_in:
  - Real chat/completion serving through the Inference gateway.
  - Truthful model/provider attribution against live route/provider receipts.
  - Clean provider-failure handling (defined fallback or terminal error).
scope_out:
  - The original TASK-INF-001 board-row behaviour (audit of both Oracle VMs and service/resource posture), which remains with TASK-INF-001 and TASK-RP-INF-001 (source).
expected_deliverables:
  - Implementation of the re-labelled design under TASK-INF-NEW-002 on the live Inference path (FRIDAY-Server:8001), proven by the live_proof_route below.

# Sizing and execution
estimated_worker_hours: BLOCKED_SOURCE
size_band: BLOCKED_SOURCE
sizing_rationale: >-
  Per the source: the estimate must be carried over from the original
  TASK-INF-001 design in SET4_DESIGNS.md; that full design body was not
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
# - Endpoint/schema detail and provider test matrix (per the source consolidated register).

# Acceptance criteria — three criteria, as given in the source.
acceptance_criteria:
  - ac_id: TASK-INF-NEW-002-AC-01
    description: >-
      Real chat/completion request is served. (source label AC-1; ID normalized to the programme AC-ID form.)
    given: >-
      The Inference service is running on FRIDAY-Server and the approved provider credentials are available.
    when: >-
      The verifier submits a valid chat/completion request through the real gateway entrypoint.
    then: >-
      Inference returns a valid completion response according to the gateway contract.
    measurable_assertion: >-
      The response satisfies the required response schema and contains the expected application-level completion outcome.
    evidence_to_capture:
      - Sanitised request and response, request ID, route trace, provider result reference.
    failure_condition: >-
      The request is not served by a real provider, the response violates the contract, or only a health/process result is available.
  - ac_id: TASK-INF-NEW-002-AC-02
    description: >-
      Model/provider attribution is truthful. (source label AC-2; ID normalized to the programme AC-ID form.)
    given: >-
      AC-1 has produced a real completion and the route/provider trace is available.
    when: >-
      The verifier compares the caller-facing attribution with the actual selected and serving model/provider.
    then: >-
      The response and its trace accurately identify the real model/provider used under the deployed attribution contract.
    measurable_assertion: >-
      Every required attribution field matches the corresponding live route/provider receipt.
    evidence_to_capture:
      - Caller-facing attribution, selected route, serving provider/model receipt, and correlation ID.
    failure_condition: >-
      Attribution is missing, contradictory, stale, or claims a provider/model that did not serve the request.
  - ac_id: TASK-INF-NEW-002-AC-03
    description: >-
      Provider failures are handled cleanly. (source label AC-3; ID normalized to the programme AC-ID form.)
    given: >-
      The approved provider failure cases and expected gateway error/fallback contract are available.
    when: >-
      A real request traverses the gateway under an approved provider failure condition.
    then: >-
      Inference returns the defined safe fallback or clean terminal error.
    measurable_assertion: >-
      Each source-defined failure case has an attributable caller-visible outcome; raw provider exceptions and secret material are not exposed.
    evidence_to_capture:
      - Failure fixture ID, provider/gateway trace, caller-visible status/body, fallback attribution where applicable.
    failure_condition: >-
      The gateway leaks raw provider errors, silently reports success without a completion, or fails to produce the required terminal outcome.

# Dependencies
dependencies:
dependency_status: >-
  BLOCKED_SOURCE — the pack's dependency detail for this record was not extractable by this preparer beyond the consolidated register items below; no dependency is invented.

# Live-proof route: route id and mode as given in the source; the
# remaining keys are as stated in the source record or BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: INF-NEW-002-LIVE-01
  proof_mode: PRODUCTION_LIVE
  target_server: FRIDAY-Server
  target_service: Inference service (:8001) — Core chat/completion gateway, provider routing, response attribution, and error handling
  target_environment: Live Inference service on FRIDAY-Server.
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE — exact fixture and schema/parameter assertions from SET4_DESIGNS.md and the dependency contracts (source).
  expected_observable_result: The acceptance criteria above pass against the real service with attributable request traces.
  verification_method: BLOCKED_SOURCE
  evidence_destination: "SET4/RELABEL/TASK-INF-NEW-002/ (per the source)"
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

End of TASK-INF-NEW-002 record.
