Surge filing 2026-12-05. Source file: reviews/chatgpt-stratex-revised-pack-2026-12-04.md (TASK C section — the governing revision; supersedes the implementation-pack TASK C in reviews/chatgpt-stratex-implementation-pack-2026-12-04.md).
Design authored by the Dec-4 reviewer lanes (ChatGPT, per the
source file). Normalized to TASK-STANDARD-v1 shape by the surge preparer
2026-12-05. Substance not invented — gaps marked BLOCKED_SOURCE.
The revised pack carries the full record text on disk; the criteria
below carry the AC titles and substance as given there.
Status: DRAFT — BLOCKED_SOURCE (register BS-C01–BS-C09 in the
revised pack). READY: NO. Claimable: false.

# RE-AUTHORED 2026-12-05 — surge normalization of the Dec-4 design sources.
# Not a recovered original. Original YAML is SOURCE_NOT_RECOVERABLE.
#
# Required carried-forward statement:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."
#
# Design author: ChatGPT (Crypto Strategy Research lane)
# Gate status: DRAFT — BLOCKED_SOURCE
# READY: NO
# Claimable: false
#
# STRICT ENUM CHECK
# task_class: research_only — valid TASK-STANDARD-v1 enum; the
# revised pack DOWNGRADED this task to RESEARCH_ONLY (no live
# trading proof route, no Demo entry orders).
# target_host: Stratex-Server — valid strict enum; pack value.
# scoreboard_tier: P0_SCOREBOARD — valid tier; Stratex family value
# in the pack set; not separately restated in the TASK C section —
# flagged here.
# priority: P2 — as stated in the revised pack ("after initial TASK
# B research/validation work").
#
# BLOCKED_SOURCE ITEMS
# Register BS-C01–BS-C09 in the revised pack, expressed as research
# questions CQ-01–CQ-09: VWAP anchor/reset, decisive-break
# definition, retest expiry, confirmation, invalidation, stop
# placement, 1:1/1:2 meaning, short-only vs long expansion,
# historical evidence. Removed as video attributions by the
# revision: long setups, hammers, the 5-bar swing stop and 1R
# partial + breakeven (present in the superseded implementation
# pack — NOT carried here).
task_id: TASK-C-STRATEX-DOUBLE-VWAP
legacy_id: TASK-C-STRATEX-DOUBLE-VWAP
title: Double VWAP Retest — Research and Specify a Reproducible Short-Side Strategy (TASK C)
task_class: research_only

# Identity and lineage
legacy_source_ids:
  - TASK-C-STRATEX-DOUBLE-VWAP
source_record_url: "https://www.youtube.com/watch?v=f6c952CZ2DI"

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
component: Double VWAP strategy research
task_type: research
priority: P2
author: ChatGPT
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  The selected video is a 59-second Short, not a full strategy
  demonstration or a backtest. The verified facts are limited: it
  presents short setups; it does not present a corresponding
  verified long strategy. The 59-second Short does not establish
  enough of a complete trading system to justify production
  implementation. (Revised pack, TASK C §1.2 and revision decision.)

user_impact: BLOCKED_SOURCE

desired_outcome: >-
  A source-grounded research record separating video-derived facts
  from unverified assumptions, enumerating all missing entry, VWAP,
  retest, invalidation, stop and exit rules (CQ-01–CQ-09), and
  delivering a deterministic candidate short-side strategy
  specification for review — without submitting any trading orders
  or claiming unverified rules originated in the video.
  Target instruments for future investigation: BTCUSDT and
  ETHUSDT; candidate investigation timeframe 15M (a proposed
  research scope, not an established video rule).

original_claim: null

canonical_claim: >-
  When the Stratex research process examines the referenced Double
  VWAP Short and relevant supporting strategy sources, it must
  produce a source-grounded record separating video-derived facts
  from unverified assumptions, enumerate all missing entry, VWAP,
  retest, invalidation, stop and exit rules, and deliver a
  deterministic candidate strategy specification for review,
  satisfying the research acceptance criteria without submitting any
  trading orders or claiming that unverified rules originated in
  the video. (Revised pack, TASK C §1.1.)

scope_in:
  - Source audit and rule-provenance matrix for the Double VWAP Short.
  - Research questions CQ-01–CQ-09 (VWAP session anchor and reset; decisive-break definition; retest expiry in bars; retest confirmation; invalidation rule; stop placement; meaning of the 1:1 and 1:2 references; short-only versus long/short expansion; historical evidence).
  - Deterministic short-side state machine and stop/1R/2R position-management resolution.
  - Research validation plan and promotion decision (no profitability claim may be derived from the 59-second video).
scope_out:
  - Any trading order submission (RESEARCH_ONLY; no Demo entry orders).
  - Implementation of an executable strategy module (requires a later promotion decision).

expected_deliverables:
  - Final rule document with provenance for every fixed rule.
  - Blocker register (BS-C01–BS-C09 / CQ-01–CQ-09) with owner/source requirement per unresolved question.
  - Historical experiment design with fee/funding/slippage source requirements.
  - Explicit promotion or rejection decision.

# Sizing and execution
estimated_worker_hours: 6
size_band: L

sizing_rationale: >-
  Estimate 6 worker-hours maximum (revised pack, TASK C §6) —
  includes source audit and rule-provenance matrix. (Supersedes the
  implementation pack's 8h implementation estimate.)

implementation_approach: BLOCKED_SOURCE

affected_files_or_services:
  - Research artifact (offline)

test_fixtures: BLOCKED_SOURCE

resource_requirements: BLOCKED_SOURCE

risk_level: BLOCKED_SOURCE

rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — AC-C1–AC-C5 titles as given in the revised
# pack (TASK C §5); Given/When/Then prose is on disk in that section.
acceptance_criteria:
  - ac_id: AC-C1
    description: Verify and classify the source (separate video-derived facts from unverified assumptions).
    given: On disk — revised pack, TASK C §5, AC-C1.
    when: On disk — revised pack, TASK C §5, AC-C1.
    then: On disk — revised pack, TASK C §5, AC-C1.
    measurable_assertion: On disk — revised pack, TASK C §5, AC-C1.
    evidence_to_capture: On disk — revised pack, TASK C §5, AC-C1.
    failure_condition: On disk — revised pack, TASK C §5, AC-C1.
  - ac_id: AC-C2
    description: Produce the complete VWAP definition (resolves CQ-01 anchor/reset and CQ-02 decisive-break definition).
    given: On disk — revised pack, TASK C §5, AC-C2.
    when: On disk — revised pack, TASK C §5, AC-C2.
    then: On disk — revised pack, TASK C §5, AC-C2.
    measurable_assertion: On disk — revised pack, TASK C §5, AC-C2.
    evidence_to_capture: On disk — revised pack, TASK C §5, AC-C2.
    failure_condition: On disk — revised pack, TASK C §5, AC-C2.
  - ac_id: AC-C3
    description: Produce a deterministic short-side state machine (retest expiry, confirmation, invalidation — CQ-03/CQ-04/CQ-05).
    given: On disk — revised pack, TASK C §5, AC-C3.
    when: On disk — revised pack, TASK C §5, AC-C3.
    then: On disk — revised pack, TASK C §5, AC-C3.
    measurable_assertion: On disk — revised pack, TASK C §5, AC-C3.
    evidence_to_capture: On disk — revised pack, TASK C §5, AC-C3.
    failure_condition: On disk — revised pack, TASK C §5, AC-C3.
  - ac_id: AC-C4
    description: Resolve stop and 1R/2R position management (CQ-06 stop placement, CQ-07 meaning of the 1:1 and 1:2 references).
    given: On disk — revised pack, TASK C §5, AC-C4.
    when: On disk — revised pack, TASK C §5, AC-C4.
    then: On disk — revised pack, TASK C §5, AC-C4.
    measurable_assertion: On disk — revised pack, TASK C §5, AC-C4.
    evidence_to_capture: On disk — revised pack, TASK C §5, AC-C4.
    failure_condition: On disk — revised pack, TASK C §5, AC-C4.
  - ac_id: AC-C5
    description: >-
      Deliver research validation and promotion decision. Measurable
      assertion (verbatim from source): "Every unresolved question
      has an owner/source requirement, every fixed rule has
      provenance, and no unapproved strategy order can be submitted."
      Failure condition (source): "The task is marked IMPLEMENTATION
      while critical rules remain undefined or the video is presented
      as providing backtest proof."
    given: On disk — revised pack, TASK C §5, AC-C5.
    when: On disk — revised pack, TASK C §5, AC-C5.
    then: On disk — revised pack, TASK C §5, AC-C5.
    measurable_assertion: On disk — revised pack, TASK C §5, AC-C5.
    evidence_to_capture: >-
      "Final rule document, blocker register, historical experiment design, fee/funding/slippage source requirements and review decision." (source)
    failure_condition: On disk — revised pack, TASK C §5, AC-C5.

# Dependencies
dependencies:
  - id: TASK-A-STRATEX-CENTRAL-RISK-001
    owning_lane: STRATEX
    service_resource: Shared risk specification (0.1% per trade, 2% heat, 3% daily-loss breaker, 3x leverage, isolated margin, demo only)
    required_state: REFERENCE
    exact_prerequisite: Any strategy subsequently approved for Demo execution must use TASK A and preserve the shared risk specification (revised pack). The research itself submits no orders.
    independence: Research only; no Demo trading authorization in current status.
dependency_status: >-
  Delivery order in the revised pack: TASK A (1), TASK B (2),
  TASK C (3), TASK D (4).

# Live-proof route: none by design — RESEARCH_ONLY, no live trading
# proof route (revised pack). Deliverable is the research artifact +
# promotion decision.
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

End of TASK-C-STRATEX-DOUBLE-VWAP record.
