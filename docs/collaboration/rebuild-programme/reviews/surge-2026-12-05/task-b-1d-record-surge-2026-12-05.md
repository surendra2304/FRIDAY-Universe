Surge filing 2026-12-05. Source file: reviews/chatgpt-task-b1d-turtle-baseline-2026-12-04.md (programme reviews dir).
Design authored by the Dec-4 reviewer lanes (ChatGPT 2, per the
source file). Normalized to TASK-STANDARD-v1 shape by the surge preparer
2026-12-05. Substance not invented — gaps marked BLOCKED_SOURCE.
The source file is a design summary; the full verbatim text lives in
the ChatGPT conversation named in the source file.
NOTE: this is the pre-split parent baseline. The split records
TASK-B-1D1 and TASK-B-1D2 (reviews/chatgpt-task-b1d-split-records-
2026-12-04.md) supersede it as the executable split; this record is
filed for lineage completeness and is NOT independently claimable.
Status: DRAFT — BLOCKED_SOURCE (register B1D-BS-01…17 in the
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
# task_class: research_only — valid TASK-STANDARD-v1 enum; as
# stated in the source (RESEARCH_ONLY, offline).
# target_host: Stratex-Server — valid strict enum; family value;
# research is offline with NO order permission of any kind.
# scoreboard_tier: P0_SCOREBOARD — valid tier; TASK B family value,
# not separately stated in this source — flagged here.
# priority: null — not stated in the source.
#
# BLOCKED_SOURCE ITEMS
# Register B1D-BS-01…17 in the source = provenance gaps in the
# video's own code/methodology (dates, trade-count definition,
# allocation, sizing formula, Sharpe convention, tick sizes,
# intraday sequencing data) — they limit claim-reproduction
# verdicts, not the reconstruction. Closing rule from the source:
# until code+data reproduce them, the four headline figures remain
# reported video claims, not verified Stratex results.
task_id: TASK-B-1D
legacy_id: TASK-B-1D
title: Turtle Provenance Baseline — Source System Reconstruction on Daily Spot (Parent, Pre-Split)
task_class: research_only

# Identity and lineage
legacy_source_ids:
  - TASK-B-1D
  - "source video dk9c7jC3VO4"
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
component: Turtle provenance baseline (parent design)
task_type: research
priority: null
author: ChatGPT 2
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  Reconstruct the source Turtle system on BTCUSDT + ETHUSDT DAILY
  Binance SPOT so the video's headline claims can be tested
  per-claim instead of trusted.

user_impact: BLOCKED_SOURCE

desired_outcome: >-
  System 1 20/10 with the CLASSIC corrected skip filter (skip after
  a winner; direction-independent; skipped breakouts still tracked;
  55-day failsafe) + System 2 55/20 unconditional; pyramiding to 4
  units, adds every 0.5N from the actual previous fill, stops
  ratchet +0.5N per add, initial stop 2N. The video states the skip
  filter BACKWARDS — the primary run uses the classic rule; a
  separately labelled VIDEO_LITERAL_REVERSED_SKIP_DIAGNOSTIC
  measures the impact.

original_claim: null

canonical_claim: >-
  Four standalone system/symbol ledgers + comparison vs the video's
  claims (799 trades / 40.3% win / 0.39 Sharpe / BTC +24% vs B&H)
  with per-claim verdicts REPRODUCED / NOT_REPRODUCED /
  NOT_COMPARABLE / UNVERIFIABLE_FROM_SOURCE (campaigns vs unit fills
  counted separately — 799 may not be "reproduced" by summing fills)
  + a structural comparison vs TASK B's 4H house variant.

scope_in:
  - Full reconstruction per desired_outcome, on daily Binance Spot data.
  - N: ATR(20) Wilder as an explicitly labelled ASSUMPTION (the video never states the period) with an ATR(14) sensitivity; no picking the better result.
  - Unit risk reported under BOTH interpretations (video-literal 1%-at-the-2N-stop vs classic 1N ≈ 1% of equity ⇒ ~2% at the stop).
  - Costs: recovered Binance SPOT commission (GET /api/v3/account/commission — NOT the futures rate), 5 bps baseline / 10 bps stress slippage; funding NOT APPLICABLE (spot); synthetic shorts labelled as such, borrow costs sourced or short results labelled incomplete.
  - Partitions IS 2021–2023 / validation 2024 / OOS Jan 2025–Nov 2026, pre-roll excluded.
scope_out:
  - Any order submission (RESEARCH_ONLY, offline, NO order permission of any kind).
  - Independent claiming — superseded as the executable split by TASK-B-1D1 + TASK-B-1D2.

expected_deliverables:
  - Four standalone system/symbol ledgers.
  - Per-claim verdict table vs the video's headline figures.
  - Structural comparison vs TASK B's 4H house variant.

# Sizing and execution
estimated_worker_hours: 8
size_band: L

sizing_rationale: >-
  Sizing 8h as stated in the source. (The later split records
  re-size the work as B-1D1 8h + B-1D2 8h.)

implementation_approach: BLOCKED_SOURCE

affected_files_or_services:
  - Research artifact (offline; Binance Spot daily data)

test_fixtures: BLOCKED_SOURCE

resource_requirements: BLOCKED_SOURCE

risk_level: BLOCKED_SOURCE

rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — criteria as stated in the source summary.
# Full 8-field AC text: BLOCKED_SOURCE (conversation-only source).
acceptance_criteria:
  - ac_id: TASK-B-1D-AC-01
    description: Reconstruction complete — System 1 (classic corrected skip + 55-day failsafe) and System 2 (55/20) run on daily Spot data with pyramiding/ratchet rules as specified.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-B-1D-AC-02
    description: Per-claim verdicts delivered for the four headline figures (799 trades / 40.3% win / 0.39 Sharpe / BTC +24% vs B&H), campaigns vs unit fills counted separately.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-B-1D-AC-03
    description: VIDEO_LITERAL_REVERSED_SKIP_DIAGNOSTIC reported separately from the classic-rule primary run.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-B-1D-AC-04
    description: Structural comparison vs TASK B's 4H house variant delivered.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE

# Dependencies
dependencies:
  []
dependency_status: >-
  None. Superseded as the executable split by TASK-B-1D1 and
  TASK-B-1D2; filed for lineage only, not independently claimable.

# Live-proof route: REPRODUCIBLE_ARTIFACT (research_only adapted
# contract, per the split records); production_verified permanently
# false.
live_proof_route:
  proof_route_id: TASK-B-1D
  proof_mode: REPRODUCIBLE_ARTIFACT
  target_server: Stratex-Server
  target_service: Offline Turtle reconstruction artifact
  target_environment: Offline research (Binance Spot daily data)
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: Four system/symbol ledgers + per-claim verdicts
  verification_method: Reproducible-artifact replay
  evidence_destination: BLOCKED_SOURCE
  safety_constraints: No order permission of any kind; production_verified permanently false.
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

End of TASK-B-1D record.
