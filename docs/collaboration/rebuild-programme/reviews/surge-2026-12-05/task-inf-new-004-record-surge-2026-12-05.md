Surge filing 2026-12-05. Source file: reviews/chatgpt-set4-relabel-pack-2026-12-04.md (programme reviews dir) — Set 4 Tier 1 RE-LABEL record pack, Records for TASK-INF-NEW-004.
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

task_id: TASK-INF-NEW-004
legacy_id: TASK-INF-005
title: "Inference token, budget, and context bounds for long/heavy prompts"
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-INF-005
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
component: "Token accounting, caller-visible output budgets, context-fit enforcement, and resource bounds"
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
  Per the source identity distinction: the old board record TASK-INF-005 describes a fixed test-set model quality benchmark across the verified catalogue, which remains attached to its own ID and companion re-proof proposal TASK-RP-INF-005. This re-labelled record carries the distinct implementation design concerning token, budget, and context bounds for long/heavy prompts.
user_impact: BLOCKED_SOURCE
desired_outcome: >-
  The token/budget/context design is implemented under TASK-INF-NEW-004 and proven live: caller budgets enforced truthfully, context limits enforced at the recovered boundaries, and truncation/latency/memory outcomes observable against approved limits.
original_claim: null
canonical_claim: >-
  When long/heavy requests are submitted through live Inference with declared caller budgets, Inference must honour the visible-output budget and report actual usage truthfully, select only a model whose declared context limit fits the tokenised request (or explicitly disclose no eligible model), and make truncation, latency and memory outcomes observable against the approved limits, without silent budget reduction, silent truncation, or undisclosed overflow.

scope_in:
  - Caller-visible output-budget enforcement and truthful usage reporting.
  - Context-fit model selection at the recovered context boundaries.
  - Truncation, latency and memory observability for long/heavy prompts.
scope_out:
  - The original TASK-INF-005 board-row behaviour (fixed test-set model quality benchmarking), which remains with TASK-INF-005 and TASK-RP-INF-005 (source).
expected_deliverables:
  - Implementation of the re-labelled design under TASK-INF-NEW-004 on the live Inference path (FRIDAY-Server:8001), proven by the live_proof_route below.

# Sizing and execution
estimated_worker_hours: BLOCKED_SOURCE
size_band: BLOCKED_SOURCE
sizing_rationale: >-
  Per the source: the estimate must be carried over from the original
  TASK-INF-005 design in SET4_DESIGNS.md; that full design body was not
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
# - Numeric policy limits and tokenizer contract (per the source consolidated register).

# Acceptance criteria — three criteria, as given in the source.
acceptance_criteria:
  - ac_id: TASK-INF-NEW-004-AC-01
    description: >-
      Caller budget is enforced truthfully. (source label AC-1; ID normalized to the programme AC-ID form.)
    given: >-
      The approved long/heavy request fixtures and explicit caller-visible output-budget values are available.
    when: >-
      The verifier submits each request through live Inference with its declared budget.
    then: >-
      Inference honours the applicable visible-output budget and reports the actual completion usage/outcome.
    measurable_assertion: >-
      The caller's requested budget is preserved in the request path; returned usage and completion metadata reconcile under the approved token-counting contract.
    evidence_to_capture:
      - Input budget, token-counting result, returned completion, visible-output usage, completion metadata.
    failure_condition: >-
      The caller's budget is silently reduced, usage is misreported, or an unexplained truncation occurs.
  - ac_id: TASK-INF-NEW-004-AC-02
    description: >-
      Context limits are enforced for long/heavy prompts. (source label AC-2; ID normalized to the programme AC-ID form.)
    given: >-
      The deployed tokenizer and approved model context-window metadata are available.
    when: >-
      The verifier submits the approved prompt cases at the recovered context boundaries through the live selection/completion path.
    then: >-
      Inference selects only a model that can fit the request under the applicable declared context rules, or explicitly discloses that no eligible model can fit.
    measurable_assertion: >-
      Each selected model's declared context limit satisfies the applicable tokenised request size; every no-fit case returns the approved overflow/limit outcome.
    evidence_to_capture:
      - Tokenizer identity, request token count, model context metadata, selected route, overflow result.
    failure_condition: >-
      An ineligible model is selected or the request overflows without explicit disclosure.
  - ac_id: TASK-INF-NEW-004-AC-03
    description: >-
      Truncation, latency, and memory outcomes are observable. (source label AC-3; ID normalized to the programme AC-ID form.)
    given: >-
      The approved long/heavy cases and resource acceptance thresholds have been recovered.
    when: >-
      Those cases are executed through real Inference generation.
    then: >-
      Completion truncation and resource outcomes are observable and evaluated against the approved limits.
    measurable_assertion: >-
      Each request has a terminal completion/truncation result, a latency measurement, and a memory/resource observation that can be compared with its source-defined limit.
    evidence_to_capture:
      - Raw completion/finish metadata, truncation status, latency measurements, memory observations, and threshold comparison.
    failure_condition: >-
      Any request is silently truncated, lacks required resource telemetry, or breaches an approved threshold without the defined safe outcome.

# Dependencies
dependencies:
  - id: TASK-INF-013
    owning_lane: INFERENCE
    service_resource: model='auto' route behaviour (INFERENCE / FRIDAY-Server:8001)
    required_state: AVAILABLE
    exact_prerequisite: >-
      The model='auto' route must avoid silently applying the 60-token fast-lane default so the caller's explicit budget can be tested through the actual selection path.
    independence: >-
      This record consumes the corrected auto-route behaviour; it does not redefine it.
  - id: TASK-INF-CANON-01
    owning_lane: INFERENCE
    service_resource: Canonical token/context/budget rules (INFERENCE / FRIDAY-Server:8001)
    required_state: AVAILABLE
    exact_prerequisite: >-
      The canonical token/context/budget rules referenced by the original design must be available before implementing the acceptance boundaries.
    independence: >-
      This implementation must align to the canonical rules rather than introducing an independent policy.
dependency_status: >-
  Dependencies as stated in the source; numeric policy limits and the tokenizer contract are BLOCKED_SOURCE (see register).

# Live-proof route: route id and mode as given in the source; the
# remaining keys are as stated in the source record or BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: INF-NEW-004-LIVE-01
  proof_mode: PRODUCTION_LIVE
  target_server: FRIDAY-Server
  target_service: Inference service (:8001) — Token accounting, caller-visible output budgets, context-fit enforcement, and resource bounds
  target_environment: Live Inference service on FRIDAY-Server.
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE — exact fixture and schema/parameter assertions from SET4_DESIGNS.md and the dependency contracts (source).
  expected_observable_result: The acceptance criteria above pass against the real service with attributable request traces.
  verification_method: BLOCKED_SOURCE
  evidence_destination: "SET4/RELABEL/TASK-INF-NEW-004/ (per the source)"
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

End of TASK-INF-NEW-004 record.
