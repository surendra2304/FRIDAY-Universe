Surge filing 2026-12-05. Source file: reviews/chatgpt-stratex-revised-pack-2026-12-04.md (TASK D section — the governing revision; supersedes the implementation-pack TASK D in reviews/chatgpt-stratex-implementation-pack-2026-12-04.md).
Design authored by the Dec-4 reviewer lanes (ChatGPT, per the
source file). Normalized to TASK-STANDARD-v1 shape by the surge preparer
2026-12-05. Substance not invented — gaps marked BLOCKED_SOURCE.
The revised pack carries the full record text on disk; the criteria
below carry the AC titles and substance as given there.
Status: DRAFT — BLOCKED_SOURCE (register BS-D01–BS-D08 in the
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
# trading proof route).
# target_host: Stratex-Server — valid strict enum; pack value.
# scoreboard_tier: P0_SCOREBOARD — valid tier; Stratex family value
# in the pack set; not separately restated in the TASK D section —
# flagged here.
# priority: P3 — as stated in the revised pack ("after the initial
# TASK B validation and TASK C specification review").
#
# BLOCKED_SOURCE ITEMS
# Register BS-D01–BS-D08 in the revised pack, expressed as research
# questions DQ-01–DQ-08 (Bollinger/RSI settings; squeeze
# mathematics; squeeze timing; RSI regime; breakout confirmation;
# stop placement; exit precedence; historical validation). Removed
# as video attributions by the revision: ATR(14)/2x ATR stops and
# the lowest-20%-of-120-bars squeeze rule (present in the superseded
# implementation pack — NOT carried here). RSI overlap flaw fixed by
# the revision: the 40–60 band passes both long and short point
# checks, so a mutually exclusive multi-bar RSI regime is required
# (DQ-04).
task_id: TASK-D-STRATEX-BOLLINGER-RSI
legacy_id: TASK-D-STRATEX-BOLLINGER-RSI
title: Bollinger Squeeze + RSI — Research and Formalize Breakout Plus Multi-Bar RSI Regime Strategy (TASK D)
task_class: research_only

# Identity and lineage
legacy_source_ids:
  - TASK-D-STRATEX-BOLLINGER-RSI
source_record_url: "https://www.youtube.com/watch?v=MduGKnBIFfU"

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
component: Bollinger + RSI strategy research
task_type: research
priority: P3
author: ChatGPT
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  The previous design introduced several unsupported assumptions:
  ATR(14) stops; 2x ATR stop multiplier; squeeze = lowest 20%
  bandwidth over 120 bars; a specific combined 2R target/middle-band
  exit implementation without precedence. These are not established
  by the source video. Its squeeze definition, RSI regime
  interpretation and exit mechanics need research before
  implementation. (Revised pack, TASK D §1.2 and revision decision.)

user_impact: BLOCKED_SOURCE

desired_outcome: >-
  A mathematically deterministic candidate specification
  distinguishing video-derived rules from invented assumptions, with
  a mutually exclusive multi-bar RSI regime, investigated squeeze
  timing and breakout-stop behaviour, established exit precedence,
  and a reproducible historical validation proposal — without
  submitting trading orders. Candidate instruments: BTCUSDT,
  ETHUSDT and SOLUSDT; candidate timeframe 1H (a Stratex research
  target, not proof of profitability).

original_claim: null

canonical_claim: >-
  When the Stratex research process evaluates the Bollinger + RSI
  strategy described in the selected video and supporting sources,
  it must produce a mathematically deterministic candidate
  specification distinguishing video-derived rules from invented
  assumptions, define a mutually exclusive multi-bar RSI regime,
  investigate squeeze timing and breakout-stop behaviour, establish
  exit precedence and deliver a reproducible historical validation
  proposal without submitting trading orders or presenting
  unsupported ATR/squeeze-percentile rules as video-derived facts.
  (Revised pack, TASK D §1.1.)

scope_in:
  - Research questions DQ-01–DQ-08: exact Bollinger and RSI settings; squeeze defined mathematically; squeeze timing (bar t-1 vs breakout bar); corrected mutually exclusive multi-bar RSI regime; long/short breakout confirmation; stop placement without inventing ATR; exit precedence (2R vs middle-band); historical validation.
  - Historical validation proposal with an RSI ablation (main RSI-filtered model vs no-RSI ablation) and cost-source requirements.
scope_out:
  - Any trading order submission (RESEARCH_ONLY; no Demo trading authorization).
  - Presenting ATR(14)/2x ATR stops or the lowest-20%-of-120-bars squeeze rule as video-derived facts.

expected_deliverables:
  - Evidence-backed indicator specification.
  - Resolved RSI regime, squeeze mathematics/timing, stop and exit behaviour.
  - Historical validation + promotion decision record: AC-D1–AC-D5 results, unresolved BLOCKED_SOURCE register, reviewer decision and explicit authorization or rejection of implementation (revised pack).

# Sizing and execution
estimated_worker_hours: 7
size_band: L

sizing_rationale: >-
  Estimate 7 worker-hours (revised pack, TASK D). The research
  sizing is unchanged from the implementation pack; the status
  changed to RESEARCH_ONLY.

implementation_approach: BLOCKED_SOURCE

affected_files_or_services:
  - Research artifact (offline)

test_fixtures: BLOCKED_SOURCE

resource_requirements: BLOCKED_SOURCE

risk_level: BLOCKED_SOURCE

rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — AC-D1–AC-D5 titles as given in the revised
# pack (TASK D §5); Given/When/Then prose is on disk in that section.
acceptance_criteria:
  - ac_id: AC-D1
    description: Produce an evidence-backed indicator specification (DQ-01 settings).
    given: On disk — revised pack, TASK D §5, AC-D1.
    when: On disk — revised pack, TASK D §5, AC-D1.
    then: On disk — revised pack, TASK D §5, AC-D1.
    measurable_assertion: On disk — revised pack, TASK D §5, AC-D1.
    evidence_to_capture: On disk — revised pack, TASK D §5, AC-D1.
    failure_condition: On disk — revised pack, TASK D §5, AC-D1.
  - ac_id: AC-D2
    description: Resolve the multi-bar RSI regime (DQ-04 — mutually exclusive regime replacing the flawed 40–60 point checks).
    given: On disk — revised pack, TASK D §5, AC-D2.
    when: On disk — revised pack, TASK D §5, AC-D2.
    then: On disk — revised pack, TASK D §5, AC-D2.
    measurable_assertion: On disk — revised pack, TASK D §5, AC-D2.
    evidence_to_capture: On disk — revised pack, TASK D §5, AC-D2.
    failure_condition: On disk — revised pack, TASK D §5, AC-D2.
  - ac_id: AC-D3
    description: Resolve squeeze mathematics and timing (DQ-02, DQ-03).
    given: On disk — revised pack, TASK D §5, AC-D3.
    when: On disk — revised pack, TASK D §5, AC-D3.
    then: On disk — revised pack, TASK D §5, AC-D3.
    measurable_assertion: On disk — revised pack, TASK D §5, AC-D3.
    evidence_to_capture: On disk — revised pack, TASK D §5, AC-D3.
    failure_condition: On disk — revised pack, TASK D §5, AC-D3.
  - ac_id: AC-D4
    description: Resolve stop and exit behaviour (DQ-05 breakout confirmation, DQ-06 stop placement without inventing ATR, DQ-07 exit precedence).
    given: On disk — revised pack, TASK D §5, AC-D4.
    when: On disk — revised pack, TASK D §5, AC-D4.
    then: On disk — revised pack, TASK D §5, AC-D4.
    measurable_assertion: On disk — revised pack, TASK D §5, AC-D4.
    evidence_to_capture: On disk — revised pack, TASK D §5, AC-D4.
    failure_condition: On disk — revised pack, TASK D §5, AC-D4.
  - ac_id: AC-D5
    description: >-
      Deliver historical validation and promotion decision. The
      report must specify: frozen parameter set; historical data
      source; testing and out-of-sample periods; cost and funding
      inputs; main RSI-filtered model; no-RSI ablation; trade-level
      and aggregate metrics (source, TASK D §5 AC-D5), together with
      a recommendation to promote, revise or reject the strategy.
    given: On disk — revised pack, TASK D §5, AC-D5.
    when: On disk — revised pack, TASK D §5, AC-D5.
    then: On disk — revised pack, TASK D §5, AC-D5.
    measurable_assertion: On disk — revised pack, TASK D §5, AC-D5.
    evidence_to_capture: On disk — revised pack, TASK D §5, AC-D5.
    failure_condition: On disk — revised pack, TASK D §5, AC-D5.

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

End of TASK-D-STRATEX-BOLLINGER-RSI record.
