Surge filing 2026-12-05. Source file: reviews/chatgpt-task-b0-record-2026-12-04.md (programme reviews dir).
Design authored by the Dec-4 reviewer lanes (ChatGPT 2, per the
source file). Normalized to TASK-STANDARD-v1 shape by the surge preparer
2026-12-05. Substance not invented — gaps marked BLOCKED_SOURCE.
The source file is a structured extract; the full verbatim record text
lives only in the ChatGPT conversation named in the source file.
The source states 7 ACs; their full enumeration is conversation-only,
so the criteria below carry the acceptance substance the extract
states.
Status: DRAFT — BLOCKED_SOURCE (register BS-B0-01…15 open in the
source). READY: NO. Claimable: false.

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
# task_class: live_service — valid TASK-STANDARD-v1 enum; as stated in the source.
# target_host: Stratex-Server — valid strict enum; as stated in the source.
# scoreboard_tier: P0_SCOREBOARD — valid tier; as stated in the source.
# priority: P0 — as stated in the source (P0_SCOREBOARD record).
#
# BLOCKED_SOURCE ITEMS
# Register BS-B0-01…15 in the source (registered strategy_id,
# config_hash, TASK A interface + Algo contract, close-only test
# path, caller paths, migration receipt, demo routing, warning
# surfaces, evidence destination, commission/funding evidence, venue
# precision).
task_id: TASK-B0-STRATEX-DONCHIAN-PIPELINE-SMOKE-001
legacy_id: TASK-B0-STRATEX-DONCHIAN-PIPELINE-SMOKE-001
title: Modified Close-Only Donchian 1H Pipeline Smoke Test (TASK B0, House Spec)
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-B0-STRATEX-DONCHIAN-PIPELINE-SMOKE-001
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
component: Donchian 1H pipeline smoke test
task_type: pipeline_smoke
priority: P0
author: ChatGPT 2
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  Prove the end-to-end Stratex pipeline (authorization → fill →
  stop → close → venue reconciliation) on a modified close-only
  Donchian 1H house-spec smoke strategy, claiming pipeline integrity
  only — never performance.

user_impact: BLOCKED_SOURCE

desired_outcome: >-
  Source facts pinned (close-only, close[1] shift, window =
  length−1, default 72, plateau ≥48, always-in, no stop/TP;
  ncJKep-6vU8). HOUSE deviations labelled: N=20 HOUSE_SMOKE_CHOICE
  with the verbatim warning "SMOKE TEST ONLY — N=20 is inside the
  source's fee-loss cliff; any edge evaluation uses length 72 (or
  ≥48)" required in record + deployment manifest + runtime logs +
  model header; 2×ATR(20) Wilder stop anchored to the actual average
  fill via TASK A's Algo Service; always-in reversal DISABLED (one
  position/symbol, opposite signal ignored, never queued); synthetic
  injection B0-only with synthetic: true preserved through the
  authorization trace, identical six-field authorize_entry + heat
  reservation, no risk exemption.

original_claim: null

canonical_claim: >-
  The pipeline-integrity smoke test completes its D5 round trips
  with confirmed authorization/fill/stop/close and venue
  reconciliation, under verdicts PASS_PIPELINE_INTEGRITY_ONLY /
  INCONCLUSIVE / FAIL_PIPELINE_INTEGRITY — a PASS claims pipeline
  integrity ONLY, never performance; production_verified stays false
  (sandbox_live_verified is the terminal state).

scope_in:
  - Close-only Donchian 1H smoke strategy per the pinned source facts and labelled house deviations.
  - D5 window: clock starts only at deployment_ready_at (TASK A operational + SANDBOX_LIVE-proven + migration done + warning on all four surfaces); ≥2 round trips (≥1 long + ≥1 short, both BTCUSDT+ETHUSDT represented), each with confirmed authorization/fill/stop/close + venue reconciliation; shortfall = INCONCLUSIVE + safe clean redeployment, never a failure or kill trigger.
scope_out:
  - Caller migration (owned by TASK-A-CALLER-MIGRATION-001 at B0's deployment boundary).
  - Any performance/edge claim.

expected_deliverables:
  - Deployed B0 smoke strategy with the N=20 warning on all four surfaces.
  - D5 round-trip evidence with venue reconciliation.
  - Verdict record (pipeline integrity only).

# Sizing and execution
estimated_worker_hours: 6
size_band: L

sizing_rationale: >-
  SIZING per the source: 6.0 ACTIVE hours (WP-1…WP-6) + a separate
  72h asynchronous D5 window — this CORRECTS the earlier pack
  estimate (8h) and the readiness map's "7h"; the record governs.

implementation_approach: BLOCKED_SOURCE

affected_files_or_services:
  - Stratex daemon on Stratex-Server
  - TASK A authorization + Algo Service
  - Binance USDⓈ-M Futures Demo (demo-fapi)

test_fixtures:
  - Synthetic injection (B0-only, synthetic: true preserved through the authorization trace)

resource_requirements:
  - Stratex-Server access.
  - Binance demo-fapi access.

risk_level: CRITICAL

rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — the source states 7 ACs; the extract carries
# the acceptance substance below. Full enumeration: BLOCKED_SOURCE.
acceptance_criteria:
  - ac_id: TASK-B0-STRATEX-DONCHIAN-PIPELINE-SMOKE-001-AC-01
    description: D5 round trips — ≥2 round trips (≥1 long + ≥1 short, both BTCUSDT+ETHUSDT represented), each with confirmed authorization/fill/stop/close + venue reconciliation.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: Shortfall = INCONCLUSIVE + safe clean redeployment, never a failure or kill trigger (source).
  - ac_id: TASK-B0-STRATEX-DONCHIAN-PIPELINE-SMOKE-001-AC-02
    description: Warning surfaces — the verbatim N=20 smoke warning present in record + deployment manifest + runtime logs + model header before the D5 clock starts.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-B0-STRATEX-DONCHIAN-PIPELINE-SMOKE-001-AC-03
    description: >-
      Synthetic-injection integrity — synthetic flag (synthetic: true) preserved through the authorization trace; identical six-field authorize_entry + heat reservation; no risk exemption.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-B0-STRATEX-DONCHIAN-PIPELINE-SMOKE-001-AC-04
    description: Verdict discipline — verdict is one of PASS_PIPELINE_INTEGRITY_ONLY / INCONCLUSIVE / FAIL_PIPELINE_INTEGRITY; a PASS claims pipeline integrity only, never performance; production_verified stays false.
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
    service_resource: TASK A authorization interface + Algo Service stop placement
    required_state: OPERATIONAL_AND_SANDBOX_LIVE_PROVEN
    exact_prerequisite: D5 clock starts only at deployment_ready_at (TASK A operational + SANDBOX_LIVE-proven + migration done + warning on all four surfaces).
    independence: B0 never bypasses TASK A.
  - id: TASK-A-CALLER-MIGRATION-001
    owning_lane: STRATEX
    service_resource: Caller migration at B0's deployment boundary
    required_state: COMPLETE
    exact_prerequisite: Migration done before the D5 clock starts.
    independence: Migration itself is owned by the migration record, not B0.
dependency_status: >-
  Dependent on TASK A and the caller migration.

# Live-proof route: route id and mode as given in the source; full
# 13-key route text is not on disk in the assigned sources.
live_proof_route:
  proof_route_id: TASK-B0-DONCHIAN-SANDBOX-LIVE-01
  proof_mode: SANDBOX_LIVE
  target_server: Stratex-Server
  target_service: Stratex daemon B0 smoke strategy via TASK A
  target_environment: Binance USDⓈ-M Futures Demo (demo-fapi)
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: Synthetic injection (B0-only) + natural signals per the house spec
  expected_observable_result: D5 round trips with confirmed authorization/fill/stop/close + venue reconciliation
  verification_method: BLOCKED_SOURCE
  evidence_destination: BLOCKED_SOURCE
  safety_constraints: Demo only; PASS claims pipeline integrity only, never performance.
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

End of TASK-B0-STRATEX-DONCHIAN-PIPELINE-SMOKE-001 record.
