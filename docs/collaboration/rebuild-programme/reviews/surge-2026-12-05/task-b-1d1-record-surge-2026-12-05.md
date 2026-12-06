Surge filing 2026-12-05. Source file: reviews/chatgpt-task-b1d-split-records-2026-12-04.md (programme reviews dir); parent design in reviews/chatgpt-task-b1d-turtle-baseline-2026-12-04.md.
Design authored by the Dec-4 reviewer lanes (ChatGPT 2, per the
source files). Normalized to TASK-STANDARD-v1 shape by the surge
preparer 2026-12-05. Substance not invented — gaps marked
BLOCKED_SOURCE.
The split source is a structured extract; full verbatim record texts
live only in the ChatGPT conversation named in the source file.
FILER CORRECTION carried from the source: the record's §1
legacy_source_ids cite source video dk9c7jC3VO4 (the Turtle video) —
an earlier draft citation of ncJKep-6vU8 was wrong and is corrected
at filing per the source's own flag.
Status: DRAFT — BLOCKED_SOURCE (register B1D-BS-01…09 allocated to
this record in the source). READY: NO. Claimable: false.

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
# task_class: research_only — valid TASK-STANDARD-v1 enum (added by
# coordinator amendment 2026-12-04, used by TASK-B-1D1/B-1D2 per the
# standard); as stated in the split source.
# target_host: Stratex-Server — valid strict enum; research is
# offline — the host value is the family value carried in the source
# set; no orders are submitted from any host.
# scoreboard_tier: P0_SCOREBOARD — valid tier; TASK B family value.
# Not separately stated for B-1D1 in the split source — flagged here.
# priority: null — not stated in the source.
#
# BLOCKED_SOURCE ITEMS
# Register B1D-BS-01…09 allocated to B-1D1 in the source (provenance
# gaps in the source video's own code/methodology — they limit
# claim-reproduction verdicts, not the reconstruction).
task_id: TASK-B-1D1
legacy_id: TASK-B-1D1
title: Turtle Provenance Baseline Part 1 — Spot Data, Shared Engine, Classic System 1
task_class: research_only

# Identity and lineage
legacy_source_ids:
  - TASK-B-1D1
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
component: Turtle provenance reconstruction (part 1)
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
  Reconstruct the source Turtle system on daily Binance Spot data so
  the video's headline claims can be tested per-claim, with the
  classic corrected skip rule as the primary run. Part 1 builds the
  data + shared engine + System 1 and freezes the handoff artifact
  for Part 2.

user_impact: BLOCKED_SOURCE

desired_outcome: >-
  Binance Spot daily data + shared Turtle engine + classic System 1
  (20/10, classic skip rule reconstructed with shadow outcomes +
  55-day failsafe, per-asset independent state; ATR(20) Wilder
  labelled ASSUMPTION + ATR(14) HOUSE sensitivity; pyramiding 4
  units, 0.5N adds, 2N stops, HOUSE ratchet; dual risk modes strictly
  separated; campaign vs unit-fill sub-ledgers separate; Spot
  commission via /api/v3/account/commission, 5/10 bps, short-borrow
  incompleteness = INCOMPLETE never zero) → frozen handoff artifact.

original_claim: null

canonical_claim: >-
  B-1D1 produces the frozen engine + System 1 artifact from which
  B-1D2 completes the per-asset claim verdicts; campaign verdicts are
  NOT_COMPARABLE_BY_CONSTRUCTION where the source counts campaigns
  and the reconstruction counts unit fills.

scope_in:
  - Binance Spot daily data for BTCUSDT + ETHUSDT.
  - Shared Turtle engine with per-asset independent state.
  - Classic System 1 20/10 with the classic corrected skip rule (shadow outcomes tracked) + 55-day failsafe.
  - Pyramiding to 4 units, adds every 0.5N from the actual previous fill, stops ratchet +0.5N per add, initial stop 2N.
  - Dual risk modes strictly separated; campaign vs unit-fill sub-ledgers separate.
  - Partitions IS 2021–2023 / validation 2024 / OOS Jan 2025–Nov 2026, pre-roll excluded (parent baseline).
scope_out:
  - Any order submission (offline research, NO order permission of any kind).
  - System 2 and the reversed-skip diagnostic (owned by TASK-B-1D2).
  - Picking the better of ATR(20)/ATR(14) results (no result-picking per the parent baseline).

expected_deliverables:
  - Frozen handoff artifact: data + shared engine + System 1 ledgers.

# Sizing and execution
estimated_worker_hours: 8
size_band: L

sizing_rationale: >-
  8h per the split source.

implementation_approach: >-
  Reconstruct per the parent baseline design
  (chatgpt-task-b1d-turtle-baseline-2026-12-04.md): N = ATR(20)
  Wilder is an explicitly labelled ASSUMPTION (the video never
  states the period) with an ATR(14) sensitivity. Unit risk reported
  under BOTH interpretations (video-literal 1%-at-the-2N-stop vs
  classic 1N ≈ 1% of equity ⇒ ~2% at the stop). Costs: recovered
  Binance SPOT commission (GET /api/v3/account/commission — NOT the
  futures rate), 5 bps baseline / 10 bps stress slippage; funding
  NOT APPLICABLE (spot); synthetic shorts labelled as such.

affected_files_or_services:
  - Research artifact (offline; Binance Spot daily data)

test_fixtures: BLOCKED_SOURCE

resource_requirements: BLOCKED_SOURCE

risk_level: BLOCKED_SOURCE

rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — criteria as stated in the split source.
# Full 8-field AC text: BLOCKED_SOURCE (conversation-only source).
acceptance_criteria:
  - ac_id: TASK-B-1D1-AC-01
    description: Binance Spot daily data + shared Turtle engine built with per-asset independent state.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-B-1D1-AC-02
    description: Classic System 1 (20/10) implemented with the classic corrected skip rule reconstructed with shadow outcomes + 55-day failsafe.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-B-1D1-AC-03
    description: Pyramiding and risk discipline — 4 units max, 0.5N adds, 2N stops, HOUSE ratchet; dual risk modes strictly separated; ATR(20) Wilder labelled ASSUMPTION with ATR(14) HOUSE sensitivity and no result-picking.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-B-1D1-AC-04
    description: Ledgers and costs — campaign vs unit-fill sub-ledgers kept separate; Spot commission via /api/v3/account/commission at 5/10 bps; short-borrow incompleteness = INCOMPLETE, never zero.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-B-1D1-AC-05
    description: Frozen handoff artifact delivered for TASK-B-1D2.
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
  None stated. B-1D2 is hard-dependent on this record's frozen
  artifact.

# Live-proof route: REPRODUCIBLE_ARTIFACT per the split source
# (research_only adapted contract); production_verified permanently
# false.
live_proof_route:
  proof_route_id: TASK-B-1D1
  proof_mode: REPRODUCIBLE_ARTIFACT
  target_server: Stratex-Server
  target_service: Offline Turtle reconstruction artifact
  target_environment: Offline research (Binance Spot daily data)
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: Frozen engine + System 1 artifact with separate campaign/unit-fill sub-ledgers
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

End of TASK-B-1D1 record.
