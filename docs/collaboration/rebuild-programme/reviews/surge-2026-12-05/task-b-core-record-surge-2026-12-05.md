Surge filing 2026-12-05. Source file: reviews/chatgpt-task-b-split-records-2026-12-04.md (programme reviews dir).
Design authored by the Dec-4 reviewer lanes (ChatGPT 2, per the
source file). Normalized to TASK-STANDARD-v1 shape by the surge preparer
2026-12-05. Substance not invented — gaps marked BLOCKED_SOURCE.
The source file is a structured summary; the full verbatim record text
lives only in the ChatGPT conversation named in the source file.
Status: DRAFT — BLOCKED_SOURCE (shared-ATR blockers BS-B-CORE-01/02
and the VAL-001 manifest pin block are open in the source).
READY: NO. Claimable: false.

# RE-AUTHORED 2026-12-05 — surge normalization of the Dec-4 design summary.
# Not a recovered original. Original YAML is SOURCE_NOT_RECOVERABLE.
#
# Required carried-forward statement:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."
#
# Design author: ChatGPT 2
# Gate status: DRAFT — BLOCKED_SOURCE
# READY: NO
# Claimable: false
#
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum; the TASK B
# family is live_service per the standalone record. Not separately
# stated for B-CORE in the split source — flagged here, not hidden.
# target_host: Stratex-Server — valid strict enum; TASK B family value.
# scoreboard_tier: P0_SCOREBOARD — valid tier; TASK B family value.
# priority: P0 — TASK B family value.
#
# BLOCKED_SOURCE ITEMS
# BS-B-CORE-01/02 (source): no verified deployed module path for the
# shared ATR → the standalone 1h ATR(20) Wilder prerequisite precedes
# B-CORE. VAL-001 manifest pin block (logical 1.0.0 /
# StrategyAdapterV1 / VAL001.MetricsRow@1.0.0 / FIXED_BPS_V1 /
# classifier + import paths) is BLOCKED_SOURCE in the source.
task_id: TASK-B-CORE
legacy_id: TASK-B-CORE
title: TASK B Core — Pure 4H Turtle System 1 Logic
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-B-CORE
  - TASK-B-STRATEX-TURTLE-DONCHIAN
source_record_url: "https://chatgpt.com/c/6b126648-6380-83e8-9e16-8877ccf9f9d9"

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
lane: STRATEX
affected_agents:
  - STRATEX
component: Turtle System 1 strategy logic (core)
task_type: strategy_logic
priority: P0
author: ChatGPT 2
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  TASK B is split at the boundary stated in the source: B-CORE owns
  the pure strategy logic so it can be implemented and signal-tested
  without TASK A; B-INTEGRATION owns all execution concerns.

user_impact: BLOCKED_SOURCE

desired_outcome: >-
  B-CORE delivers pure 4H Turtle System 1 logic (Donchian 20/10,
  ATR/N, signals, position state), the VAL-001 adapter/metrics
  contract, D1 validation and the AC-B5 provenance comparison, and
  hands off a frozen package + canonical parameter JSON + intent
  schema + ATR/N + VAL-001 pin to B-INTEGRATION.

original_claim: null

canonical_claim: >-
  B-CORE implements and signal-tests the pure 4H Turtle System 1
  logic without submitting orders.

scope_in:
  - Pure 4H Turtle System 1 logic: Donchian 20/10, ATR/N, signals, position state.
  - VAL-001 adapter/metrics contract and D1 validation.
  - AC-B5 provenance comparison, labelled PROVENANCE_COMPARISON, with BASELINE_NOT_YET_AVAILABLE non-blocking.
  - Costs D1/D2/D3/D4 exactly as the decision sheet (VIP-0 fallback ONLY on a successful empty response).
  - §9.4 Algo-Service exclusivity wording carried (TASK A owns stop placement).
scope_out:
  - Order submission of any kind (Core's proof submits no orders).
  - System 2 / 55-day / skip filter anywhere, not even as disabled flags (forbidden-scope audit in the source).

expected_deliverables:
  - Frozen strategy package + canonical parameter JSON + intent schema + ATR/N + VAL-001 pin (handoff to B-INTEGRATION).

# Sizing and execution
estimated_worker_hours: 6
size_band: L

sizing_rationale: >-
  6h per the split source. B-CORE + B-INTEGRATION total 12h; D6's
  60-day observation stays a post-deployment milestone outside both
  estimates.

implementation_approach: >-
  Core implements + signal-tests without TASK A. The shared-ATR
  blocker belongs to CORE (BS-B-CORE-01/02): no verified deployed
  module path → the standalone 1h ATR(20) Wilder prerequisite
  precedes B; Integration consumes Core's frozen ATR contract and
  must not build another ATR.

affected_files_or_services:
  - Stratex strategy core package (Stratex-Server)

test_fixtures: BLOCKED_SOURCE

resource_requirements: BLOCKED_SOURCE

risk_level: BLOCKED_SOURCE

rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — criteria as stated in the split source.
# Full 8-field AC text: BLOCKED_SOURCE (conversation-only source).
acceptance_criteria:
  - ac_id: TASK-B-CORE-AC-01
    description: Pure 4H Turtle System 1 logic (Donchian 20/10, ATR/N, signals, position state) implemented and signal-tested without order submission.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-B-CORE-AC-02
    description: VAL-001 adapter/metrics contract honoured and D1 validation partitions applied (IS 2021–2023 freeze / validation 2024 / OOS Jan 2025–Nov 2026).
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-B-CORE-AC-03
    description: AC-B5 provenance comparison delivered, labelled PROVENANCE_COMPARISON (not a controlled timeframe-only experiment); BASELINE_NOT_YET_AVAILABLE recorded without blocking if B-1D is unavailable.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-B-CORE-AC-04
    description: Forbidden-scope audit passes — no System 2 / 55-day / skip filter anywhere in the package, not even as disabled flags.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE

# Dependencies
dependencies:
  - id: TASK-VAL-001
    owning_lane: STRATEX
    service_resource: VAL-001 harness adapter/validation
    required_state: BLOCKED_SOURCE
    exact_prerequisite: VAL-001 hard for Core's adapter/validation; the manifest pin block (logical 1.0.0 / StrategyAdapterV1 / VAL001.MetricsRow@1.0.0 / FIXED_BPS_V1 / classifier + import paths) is BLOCKED_SOURCE in the source.
    independence: Core never invokes TASK A; Integration carries the same VAL-001 pin and never invokes the harness.
dependency_status: >-
  TASK A is NOT a dependency of B-CORE (hard for Integration only).

# Live-proof route: Core's proof submits no orders (signal tests +
# VAL-001 harness validation); the full route text is not on disk.
live_proof_route: BLOCKED_SOURCE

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

End of TASK-B-CORE record.
