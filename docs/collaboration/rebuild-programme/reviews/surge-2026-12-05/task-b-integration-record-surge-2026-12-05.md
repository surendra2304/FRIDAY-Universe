Surge filing 2026-12-05. Source file: reviews/chatgpt-task-b-split-records-2026-12-04.md (programme reviews dir).
Design authored by the Dec-4 reviewer lanes (ChatGPT 2, per the
source file). Normalized to TASK-STANDARD-v1 shape by the surge preparer
2026-12-05. Substance not invented — gaps marked BLOCKED_SOURCE.
The source file is a structured summary; the full verbatim record text
lives only in the ChatGPT conversation named in the source file.
Status: DRAFT — BLOCKED_SOURCE (VAL-001 manifest pin block open in
the source). READY: NO. Claimable: false.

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
# task_class: live_service — valid TASK-STANDARD-v1 enum; TASK B
# family value (standalone record). Not separately stated for
# B-INTEGRATION in the split source — flagged here, not hidden.
# target_host: Stratex-Server — valid strict enum; TASK B family value.
# scoreboard_tier: P0_SCOREBOARD — valid tier; TASK B family value.
# priority: P0 — TASK B family value.
#
# BLOCKED_SOURCE ITEMS
# VAL-001 manifest pin block (logical 1.0.0 / StrategyAdapterV1 /
# VAL001.MetricsRow@1.0.0 / FIXED_BPS_V1 / classifier + import paths)
# is BLOCKED_SOURCE in the source; Integration carries the same pin.
task_id: TASK-B-INTEGRATION
legacy_id: TASK-B-INTEGRATION
title: TASK B Integration — TASK A Authorization, Execution and Demo Deployment Proof
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-B-INTEGRATION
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
component: Turtle strategy execution integration
task_type: integration
priority: P0
author: ChatGPT 2
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  TASK B is split at the boundary stated in the source: B-INTEGRATION
  owns every execution concern between B-CORE's frozen package and
  the demo venue, exclusively through TASK A.

user_impact: BLOCKED_SOURCE

desired_outcome: >-
  B-INTEGRATION delivers TASK A authorization, symbol reservation,
  entry execution, actual-fill stop anchoring, Algo lifecycle,
  reduce-only exits, HALTED behaviour, B caller migration and demo
  deployment proof, returning authorization/fill/stop/close/
  reconciliation evidence.

original_claim: null

canonical_claim: >-
  All TASK B order flow executes only through TASK A authorization,
  with stops anchored to actual fills and reconciled closes.

scope_in:
  - TASK A authorization and symbol reservation.
  - Entry execution and actual-fill stop anchoring.
  - Algo order lifecycle (placement via Binance Algo Service, owned by TASK A).
  - Reduce-only exits and HALTED behaviour.
  - B caller migration and demo deployment proof.
scope_out:
  - Strategy logic (owned by TASK-B-CORE).
  - Building another ATR (Integration consumes Core's frozen ATR contract).
  - Invoking the VAL-001 harness (Integration carries the pin only).

expected_deliverables:
  - Authorization/fill/stop/close/reconciliation evidence bundle.
  - Demo deployment proof.

# Sizing and execution
estimated_worker_hours: 6
size_band: L

sizing_rationale: >-
  6h per the split source. B-CORE + B-INTEGRATION total 12h; D6's
  60-day observation stays a post-deployment milestone outside both
  estimates.

implementation_approach: >-
  Consume B-CORE's frozen package + canonical parameter JSON +
  intent schema + ATR/N + VAL-001 pin; wire execution through TASK A
  only.

affected_files_or_services:
  - Stratex daemon on Stratex-Server
  - TASK A authorization interface
  - Binance USDⓈ-M Futures Demo (demo-fapi)

test_fixtures: BLOCKED_SOURCE

resource_requirements: BLOCKED_SOURCE

risk_level: BLOCKED_SOURCE

rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — criteria as stated in the split source.
# Full 8-field AC text: BLOCKED_SOURCE (conversation-only source).
acceptance_criteria:
  - ac_id: TASK-B-INTEGRATION-AC-01
    description: TASK A authorization path — every entry authorized through TASK A's six-field contract; symbol reservation honoured; no direct order path.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-B-INTEGRATION-AC-02
    description: Actual-fill stop anchoring + Algo lifecycle — protective stop anchored to the actual average entry fill and managed through the Algo Service lifecycle owned by TASK A.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-B-INTEGRATION-AC-03
    description: Reduce-only exits + HALTED behaviour — exits execute reduce-only via TASK A; while HALTED, no new entries.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-B-INTEGRATION-AC-04
    description: Demo deployment proof — B caller migration completed and the deployed integration proven on demo-fapi with fill/stop/close reconciliation evidence.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE

# Dependencies
dependencies:
  - id: TASK-A-STRATEX-CENTRAL-RISK-001
    owning_lane: STRATEX
    service_resource: TASK A authorization interface
    required_state: OPERATIONAL
    exact_prerequisite: TASK A hard for Integration only.
    independence: Integration never bypasses TASK A.
  - id: TASK-B-CORE
    owning_lane: STRATEX
    service_resource: Frozen strategy package + canonical parameter JSON + intent schema + ATR/N + VAL-001 pin
    required_state: FILED_AND_AVAILABLE
    exact_prerequisite: Consumes Core's frozen handoff artifact.
    independence: Integration builds no strategy logic and no second ATR.
dependency_status: >-
  TASK A hard; B-CORE frozen package required; VAL-001 pin carried
  (BLOCKED_SOURCE in the source).

# Live-proof route: SANDBOX_LIVE demo deployment proof; full 13-key
# route text is not on disk in the assigned sources.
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

End of TASK-B-INTEGRATION record.
