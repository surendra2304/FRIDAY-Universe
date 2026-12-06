Surge filing 2026-12-05. Source file: reviews/chatgpt-ensemble-forward-test-pack-2026-12-04.md (programme reviews dir).
Design authored by the Dec-4 reviewer lanes (ChatGPT, per the
source file). Normalized to TASK-STANDARD-v1 shape by the surge preparer
2026-12-05. Substance not invented — gaps marked BLOCKED_SOURCE.
The source file is a pack summary; the full verbatim text lives only
in the ChatGPT conversation named in the source file (canvas
"Stratex — Ensemble Forward-Test Operations Pack").
Status: DRAFT — BLOCKED_SOURCE (11 blockers DR-BS-001…011 in the
source). READY: NO. Claimable: false.

# RE-AUTHORED 2026-12-05 — surge normalization of the Dec-4 design summary.
# Not a recovered original. Original YAML is SOURCE_NOT_RECOVERABLE.
#
# Required carried-forward statement:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."
#
# Design author: ChatGPT (forward-test operations pack lane)
# Gate status: DRAFT — BLOCKED_SOURCE
# READY: NO
# Claimable: false
#
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum; FTA
# family value (the Dec-4 FTA standalone records are all
# live_service / Stratex-Server / P0_SCOREBOARD).
# target_host: Stratex-Server — valid strict enum; as stated in the source.
# scoreboard_tier: P0_SCOREBOARD — valid tier; FTA family value.
# priority: null — not separately stated for FTA-002 in the pack
# summary (pack rates all three tasks CRITICAL risk).
#
# BLOCKED_SOURCE ITEMS
# 11 blockers DR-BS-001…011 in the source. The thresholds in the
# source are PROPOSED values, carried here as proposed — not as
# settled policy.
task_id: TASK-FTA-002
legacy_id: FTA-002
title: Behaviour-Drift Monitor (Ensemble Forward Test)
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - FTA-002
source_record_url: "https://chatgpt.com/c/6b1268f7-fdc0-83ee-88c9-0348b04ef7b8"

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
component: Ensemble behaviour-drift monitoring (decl_0044)
task_type: monitoring
priority: null
author: ChatGPT
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  The deployed decl_0044 ensemble's behaviour can drift from its
  frozen spec and baseline (signal frequency, sizing vs risk-engine
  approvals, hold durations, exit-reason taxonomy) without any
  monitor noticing.

user_impact: BLOCKED_SOURCE

desired_outcome: >-
  A behaviour-drift monitor comparing live behaviour against the
  frozen spec + baseline, with proposed thresholds: signal
  frequency ±50%; sizing beyond precision = critical if executed >
  approved; p95 hold > 2× baseline after ≥20 trades; exit-share
  shift > 20pp after ≥20 exits. Below minimum samples =
  INSUFFICIENT_OBSERVATIONS, never "healthy"; missing telemetry =
  UNKNOWN/DEGRADED.

original_claim: null

canonical_claim: >-
  Drift is reported against the frozen baseline with the stated
  sample discipline; the monitor never reports "healthy" below
  minimum samples.

scope_in:
  - Frozen spec + baseline comparison: signal frequency, sizing vs risk-engine approvals, hold durations, exit-reason taxonomy.
  - Proposed-threshold drift alerting with INSUFFICIENT_OBSERVATIONS / UNKNOWN / DEGRADED states.
scope_out:
  - Treating the proposed thresholds as settled policy (they are proposed in the source).
  - Halting trading (the stop-and-review controller is FTA-003's record, already filed separately).

expected_deliverables:
  - Drift monitor with frozen-baseline comparison and drift reports.

# Sizing and execution
estimated_worker_hours: 8
size_band: L

sizing_rationale: >-
  8h as stated in the pack summary (all three pack tasks 8h).

implementation_approach: BLOCKED_SOURCE

affected_files_or_services:
  - Stratex ensemble (decl_0044) telemetry on Stratex-Server

test_fixtures: BLOCKED_SOURCE

resource_requirements: BLOCKED_SOURCE

risk_level: CRITICAL

rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — criteria as stated in the pack summary.
# Full 8-field AC text: BLOCKED_SOURCE (conversation-only source).
acceptance_criteria:
  - ac_id: TASK-FTA-002-AC-01
    description: Frozen spec + baseline comparison live across signal frequency, sizing vs risk-engine approvals, hold durations and exit-reason taxonomy.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-FTA-002-AC-02
    description: >-
      Proposed thresholds applied as proposed — signal frequency ±50%; sizing beyond precision = critical if executed > approved; p95 hold > 2× baseline after ≥20 trades; exit-share shift > 20pp after ≥20 exits.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-FTA-002-AC-03
    description: Sample discipline — below minimum samples = INSUFFICIENT_OBSERVATIONS, never "healthy"; missing telemetry = UNKNOWN/DEGRADED.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE

# Dependencies
dependencies:
  - TASK-FTA-001
  - TASK-FTA-003
dependency_status: >-
  Hard dependencies (2026-12-06 re-gate REVISE fix): TASK-FTA-001
  and TASK-FTA-003. Basis: (1) the ratified programme sequence
  (Dec-4 Gemini 1 gate, sfta5-a) is FTA-003 → FTA-001 → FTA-002 —
  FTA-002 executes last. (2) FTA-002's AC-005 proof is defined
  against FTA-003's inbound log: that log is FTA-003's artifact
  and must exist before FTA-002's proof can be performed against
  it, which is why FTA-003 is a prerequisite; the prerequisite
  rests on the log's prior existence and the ratified sequence,
  not on any delivery direction. (3) The drift monitor compares
  live behaviour against the baseline output of FTA-001's
  scorecard, which must likewise exist first. (4) The pack
  summary's printed execution order (FTA-001 → FTA-002 → FTA-003
  → integrated proof) is superseded by that ratified sequence.
  FTA-003's record is already filed separately
  (reviews/fta003-record-authored-2026-12-05.md) and is not
  duplicated here.

# Live-proof route: full 13-key route text lives only in the design
# conversation and is not on disk.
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

End of TASK-FTA-002 record.
