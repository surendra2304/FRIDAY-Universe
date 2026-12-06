Surge filing 2026-12-05. Source files: reviews/chatgpt-task-b-standalone-record-2026-12-04.md (governing standalone record); reviews/chatgpt-stratex-revised-pack-2026-12-04.md (TASK B revision — house variant, BC-01–BC-04, sizing 8h); reviews/chatgpt-stratex-implementation-pack-2026-12-04.md (TASK B original pack record, AC-B1–AC-B6 titles).
Design authored by the Dec-4 reviewer lanes (ChatGPT 2, per the
source files). Normalized to TASK-STANDARD-v1 shape by the surge
preparer 2026-12-05. Substance not invented — gaps marked
BLOCKED_SOURCE.
The standalone source is a structured extract; full verbatim text
lives in the ChatGPT conversation named in the source file.
Status: DRAFT — BLOCKED_SOURCE (dependency-record blockers flagged in
the source). READY: NO. Claimable: false.

# RE-AUTHORED 2026-12-05 — surge normalization of the Dec-4 design sources.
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
# priority: P0 — as stated in the source.
#
# BLOCKED_SOURCE ITEMS
# DEP-B02 in the source: VAL-001's exact record/status/interface is a
# dependency-record blocker to pin at filing (NOT permission to
# rebuild the harness). Coordinator note carried in the source: §9.4's
# protective stop is placed via the Binance Algo Service
# (POST /fapi/v1/algoOrder) and TASK A owns placement; TASK B passes
# stop_price through the contract and never places the stop itself.
task_id: TASK-B-STRATEX-TURTLE-DONCHIAN
legacy_id: TASK-B-STRATEX-TURTLE-DONCHIAN
title: Turtle Donchian 4H House Variant Implementation (TASK B)
task_class: live_service

# Identity and lineage
legacy_source_ids:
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
component: Turtle Donchian strategy module (4H house variant)
task_type: strategy_module
priority: P0
author: ChatGPT 2
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  Implement the Turtle Donchian strategy as an explicitly documented
  HOUSE VARIANT (not a reproduction of the source video's system) on
  the Stratex daemon, submitting entries only through TASK A.

user_impact: BLOCKED_SOURCE

desired_outcome: >-
  BTCUSDT + ETHUSDT 4H, completed candles only; Donchian(20) entry /
  Donchian(10) exit channels over the preceding completed bars
  (current candle excluded); BC-01 close-breakout entries (touch
  without close = no entry); BC-02 N = Wilder ATR alpha 1/20 using
  the shared approved ATR(20) implementation; initial stop 2N
  anchored to the actual average entry fill using the signal candle's
  N (partial fills re-anchor to the weighted average, stop covers
  total filled quantity); BC-03 close-through-exit-channel exits,
  executed next opportunity as reduce-only via TASK A, flat only
  after fill reconciliation; BC-04 exchange-side stop governs
  intrabar, stop beats same-bar channel exit, no same-bar reversal,
  gap-through-stop modelled at the adverse open in backtests. One
  position per symbol; signals while positioned are discarded (never
  queued).

original_claim: null

canonical_claim: >-
  The 4H Turtle Donchian house variant produces deterministic
  breakout and channel-exit decisions under BC-01–BC-04 and submits
  entries only through TASK A's authorization contract.

scope_in:
  - Strategy adapter/config/fixtures/comparison for the 4H house variant (per DEP-B02 boundary).
  - Costs model D1–D4: partitions IS 2021–2023 freeze / validation 2024 / OOS Jan 2025–Nov 2026 (warm-up excluded); D2 per-symbol commissionRate with ASSUMED_VIP0_FALLBACK labelled, triggered ONLY when the endpoint successfully returns no data; D3 5 bps baseline / 10 bps stress separate; D4 actual funding events only, missing = INCOMPLETE never zero.
  - Reporting per symbol/direction/partition, never combined into one headline.
scope_out:
  - Pyramiding, averaging-down, grid, martingale.
  - System 2, the skip filter and the 55-day failsafe — these belong EXCLUSIVELY to TASK B-1D and must not exist in TASK B even as config flags.
  - Placing protective stops directly (TASK A owns placement via the Algo Service).

expected_deliverables:
  - 4H Turtle house-variant strategy module integrated with TASK A.
  - AC-B5 provenance comparison report (1D vs 4H).
  - Acceptance and blocker record (implementation pack).

# Sizing and execution
estimated_worker_hours: 8
size_band: L

sizing_rationale: >-
  Sizing CONFIRMED in the standalone source: 8h (L) with breakdown
  (raised from the pack's 6h by the revised pack). The D6 forward
  observation (60 days, one extension to 90, ≥6 natural round trips
  ≥2 long ≥2 short ≥1 per symbol, NO synthetic entries, shortfall =
  INCONCLUSIVE_FORWARD_SAMPLE) is a post-deployment MILESTONE — it
  does not inflate the 8h or block implementation acceptance.

implementation_approach: >-
  Build only the strategy adapter/config/fixtures/comparison; the
  shared backtest harness is VAL-001's. HOUSE-deviation table is part
  of the record (System 2 excluded, skip filter excluded, 1D→4H,
  1%/unit → 0.1% via TASK A, etc.).

affected_files_or_services:
  - Stratex daemon on Stratex-Server
  - Binance USDⓈ-M Futures Demo (demo-fapi)

test_fixtures: BLOCKED_SOURCE

resource_requirements:
  - Stratex-Server access.
  - Binance demo-fapi + historical data access.

risk_level: CRITICAL

rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — AC-B1–AC-B6 titles as given in the
# implementation pack; AC-B5 carries the standalone record's
# provenance-comparison definition. Full 8-field text: BLOCKED_SOURCE
# (extract/conversation sources).
acceptance_criteria:
  - ac_id: AC-B1
    description: Enforce instruments, timeframe and channel calculations (BTCUSDT + ETHUSDT 4H, completed candles only, Donchian 20/10 over preceding completed bars).
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: AC-B2
    description: Produce deterministic breakout and channel-exit decisions (BC-01 close-breakout; BC-03 close-through exits).
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: AC-B3
    description: Apply ATR(20) stop and Donchian(10) exits (2N initial stop anchored to the actual average entry fill; BC-04 stop precedence, no same-bar reversal).
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: AC-B4
    description: Enforce long/short support and no pyramiding (one position per symbol; signals while positioned discarded, never queued).
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: AC-B5
    description: >-
      1D-vs-4H provenance comparison (standalone record definition):
      a documented provenance comparison, NOT a controlled
      timeframe-only experiment — the report must say so; B-1D numbers
      never imported into B's ledger; if B-1D is unavailable the
      comparison records BASELINE_NOT_YET_AVAILABLE without blocking
      the implementation. (Pack title: "Produce a Binance historical
      backtest with net expectancy after costs" — superseded in this
      position by the standalone/split records.)
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: AC-B6
    description: Complete the Binance Demo forward proof.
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
    service_resource: TASK A full six-field authorization contract
    required_state: OPERATIONAL_AND_SANDBOX_LIVE_PROVEN
    exact_prerequisite: DEP-B01 — TASK A HARD; B supplies no quantity; entries disabled until A is operational and SANDBOX_LIVE-proven.
    independence: B never bypasses TASK A.
  - id: TASK-VAL-001
    owning_lane: STRATEX
    service_resource: VAL-001 shared backtest harness
    required_state: BLOCKED_SOURCE
    exact_prerequisite: DEP-B02 — B builds only its strategy adapter/config/fixtures/comparison; backtest acceptance pending if VAL-001 is unavailable; VAL-001's exact record/status/interface is a dependency-record blocker to pin at filing.
    independence: B must not rebuild the harness.
  - id: TASK-B-1D
    owning_lane: STRATEX
    service_resource: B-1D baseline numbers for the AC-B5 comparison
    required_state: REFERENCE_ONLY
    exact_prerequisite: DEP-B03 — reference-only for AC-B5; unavailability records BASELINE_NOT_YET_AVAILABLE and does not block.
    independence: Reference only.
dependency_status: >-
  TASK A hard dependency; VAL-001 pin BLOCKED_SOURCE; B-1D
  reference-only.

# Live-proof route: SANDBOX_LIVE demo forward proof per AC-B6; full
# 13-key route text is not on disk in the assigned sources.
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

End of TASK-B-STRATEX-TURTLE-DONCHIAN record.
