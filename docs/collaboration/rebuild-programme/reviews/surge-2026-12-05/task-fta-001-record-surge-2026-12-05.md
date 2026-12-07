Surge filing 2026-12-05. Source file: reviews/chatgpt-ensemble-forward-test-pack-2026-12-04.md (programme reviews dir).
Design authored by the Dec-4 reviewer lanes (ChatGPT, per the
source file). Normalized to TASK-STANDARD-v1 shape by the surge preparer
2026-12-05. Substance not invented — gaps marked BLOCKED_SOURCE.
The source file is a pack summary; the full verbatim text lives only
in the ChatGPT conversation named in the source file (canvas
"Stratex — Ensemble Forward-Test Operations Pack").
Status: DRAFT — BLOCKED_SOURCE (12 blockers FTA-BS-001…012 in the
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
# priority: null — not separately stated for FTA-001 in the pack
# summary (pack rates all three tasks CRITICAL risk).
#
# BLOCKED_SOURCE ITEMS
# 12 blockers FTA-BS-001…012 in the source (deployment identity,
# epoch, history access, backtest artifact, spec, grouping method,
# violation list, schedule/recipient approvals).
task_id: TASK-FTA-001
legacy_id: FTA-001
title: Weekly Venue-Reconciled Scorecard (Ensemble Forward Test)
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - FTA-001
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
component: Ensemble forward-test scorecard (decl_0044)
task_type: scorecard
priority: null
author: ChatGPT
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  The deployed decl_0044 ensemble trades on Binance demo, but no
  venue-reconciled scorecard exists: ledger figures are not proof.
  Every scorecard figure must be Binance venue-reconciled
  (orders/fills/realized PnL/commission/funding/position snapshots).

user_impact: BLOCKED_SOURCE

desired_outcome: >-
  A weekly scorecard (Mon 00:15 UTC proposed) with trade lifecycles
  grouped (partials = one trade), win/loss on net-of-costs, max
  drawdown from a venue equity curve (not closed-trade PnL), and a
  rule-violation register linked to venue evidence. Unreconciled
  values print UNRECONCILED — never zero, never ledger-filled;
  backtest numbers labelled BACKTEST_REFERENCE only; a performance
  verdict requires 100 fully closed venue-reconciled trades of ONE
  unchanged version (below that: INSUFFICIENT_SAMPLE, report still
  generated); a version/config change starts a new epoch.

original_claim: null

canonical_claim: >-
  The first report must fully reconcile the existing smoke trade
  (order ID, fills, prices, commission, funding, venue PnL, ledger
  IDs) before it counts for anything.

scope_in:
  - Weekly venue-reconciled scorecard generation for the deployed decl_0044 ensemble on Binance demo.
  - Trade lifecycle grouping, net-of-costs win/loss, venue-equity-curve drawdown.
  - Rule-violation register linked to venue evidence.
  - UNRECONCILED printing rule and epoch discipline (version/config change = new epoch).
scope_out:
  - Any figure sourced from the ledger alone as proof.
  - Performance verdicts below 100 fully closed venue-reconciled trades of one unchanged version.

expected_deliverables:
  - Weekly scorecard report (venue-reconciled).
  - First-report full reconciliation of the existing smoke trade.

# Sizing and execution
estimated_worker_hours: 8
size_band: L

sizing_rationale: >-
  8h as stated in the pack summary (all three pack tasks 8h).

implementation_approach: BLOCKED_SOURCE

affected_files_or_services:
  - Stratex ensemble (decl_0044) on Stratex-Server
  - Binance demo venue records

test_fixtures: BLOCKED_SOURCE

resource_requirements: BLOCKED_SOURCE

risk_level: CRITICAL

rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — criteria as stated in the pack summary.
# Full 8-field AC text: BLOCKED_SOURCE (conversation-only source).
acceptance_criteria:
  - ac_id: TASK-FTA-001-AC-01
    description: Every scorecard figure is Binance venue-reconciled (orders/fills/realized PnL/commission/funding/position snapshots); unreconciled values print UNRECONCILED — never zero, never ledger-filled.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-FTA-001-AC-02
    description: First report fully reconciles the existing smoke trade (order ID, fills, prices, commission, funding, venue PnL, ledger IDs) before it counts for anything.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-FTA-001-AC-03
    description: Trade lifecycles grouped (partials = one trade); win/loss on net-of-costs; max drawdown from a venue equity curve, not closed-trade PnL.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-FTA-001-AC-04
    description: Verdict discipline — performance verdict only at 100 fully closed venue-reconciled trades of ONE unchanged version; below that INSUFFICIENT_SAMPLE with the report still generated; version/config change starts a new epoch; backtest numbers labelled BACKTEST_REFERENCE only.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE

# Dependencies
dependencies:
  - id: TASK-STR-126
    owning_lane: STRATEX
    service_resource: Venue-reconciliation machinery
    required_state: BLOCKED_SOURCE
    exact_prerequisite: >-
      Coordinator note in the source: the pack's venue-reconciliation
      contract is the same rule STR-126 enforces on the ledger —
      FTA-001's first report and STR-126 child outputs should share
      the reconciliation machinery; sequence them together when both
      reach the pool.
    independence: Shared machinery, separate deliverables.
dependency_status: >-
  Execution order in the pack: FTA-001 → FTA-002 → FTA-003 →
  integrated proof.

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

End of TASK-FTA-001 record.
