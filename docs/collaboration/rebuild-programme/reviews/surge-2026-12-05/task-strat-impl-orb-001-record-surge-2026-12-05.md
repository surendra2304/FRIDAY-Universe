Surge filing 2026-12-05. Source file: reviews/strategy-round13-full-research-v2-2026-12-05.md
(sha256 aa46e4bd…), cross-check verdict reviews/strategy-round13-crosscheck-verdict-2026-12-05.md
(sha256 7203cedb…, PASS-WITH-CORRECTIONS — all four corrections are on
this candidate and are applied in v2: comments 450, published 6 Jun
2025, chapter "Intro 0:00", 1:1.5 citation at 1:27–1:37),
confirmation reviews/round13-v2-confirmation-review-2026-12-05.md (sha256 62c40179…).
Design substance authored by the Round 13 research lane (ChatGPT CG1) and
cross-checked by Gemini 2; normalized to TASK-STANDARD-v1 shape by the
surge preparer 2026-12-05. Substance not invented — every value the
research leaves open is carried in the blocked_source_register below.
This record implements ONLY the source's plain, codable ORB core. The
source's "fix" (higher-timeframe trend filter, fakeout re-entry,
confirmation tools) is NOT codable from the source and is out of
scope; the source's own thesis is that the plain version loses, and
this forward test exists to measure the plain core on demo data —
no profit is promised and no contrary claim is made.
Status: DRAFT. READY: NO. Claimable: false.

# AUTHORED 2026-12-05 — implementation task record for a Round 13
# research winner. Not a recovered original.
#
# Source statement carried from the research:
# "Round 13 full research v2 — DEMO-ONLY research. No trading, no live
# order, no profit promise, no endorsement of any figure in the source.
# Any profit, win-rate, return or score figure in the source is the
# video's own claim only."
#
# Design author: ChatGPT CG1 (Round 13 research); cross-check: Gemini 2
# Gate status: DRAFT
# READY: NO
# Claimable: false

# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum (strategy runs
# in the Stratex demo daemon; forward test on demo data only).
# target_host: Stratex-Server — valid strict enum.
# scoreboard_tier: P0_SCOREBOARD — valid tier (Stratex lane, P0).
# priority: P0 — Stratex scoreboard lane.

task_id: TASK-STRAT-IMPL-ORB-001
legacy_id: TASK-STRAT-IMPL-ORB-001
title: 15-Minute Opening Range Breakout, Plain Core — Demo Forward-Test Implementation (Round 13 Rank 3)
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - ROUND13-ORB-jlShztsY3oA
source_record_url: "https://www.youtube.com/watch?v=jlShztsY3oA"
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
component: Strategy implementation — 15-minute ORB plain-core signal module (demo forward test)
task_type: strategy_implementation_demo_forward_test
priority: P0
author: ChatGPT CG1 (Round 13 research, cross-checked Gemini 2)
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  Round 13 strategy research (v2, cross-checked PASS-WITH-CORRECTIONS)
  re-ranked the 15-minute Opening Range Breakout strategy third of
  three candidates on determinism: only its plain core is codable —
  mark the high and low of the first 15-minute candle of the session,
  go long on a candle close above the range and short on a close
  below, never trade inside the range, stop below the range for a
  long — while the source's "fix" (trade only with the
  higher-timeframe trend, trade the fakeout re-entry, add structure /
  liquidity-sweep / trendline / Fibonacci confirmation) is directional
  guidance with no codable definitions. No implementation exists. The
  plain core must be implemented as a Stratex demo-only signal module
  and forward-tested on Binance demo (demo-fapi) data with
  shadow/paper fills read back from the daemon ledger, under the
  house risk parameters. Crypto has no New York equity open, so the
  session definition itself is a pin (P11); all pins P01-P12 are
  carried verbatim in the blocked_source_register and are NOT
  resolved by invention in this record. The source's only evidence —
  an 8-trading-day gold run whose stated figures (1:1.5, 2 wins, 5
  losses, +4.5% / -5%) do not reconcile at fixed risk — is the
  video's own claim, is internally inconsistent per the research,
  and must not be presented as expected crypto performance.
user_impact: >-
  Without an implementation, the Round 13 rank-3 candidate remains
  research text. A demo forward test of the plain core under house
  risk parameters is the only admissible next evidence about that
  core; the source's own thesis is that the plain version loses, so
  the test is a measurement, not an endorsement, and no profit is
  promised.
desired_outcome: >-
  A Stratex-Server ORB signal module implementing exactly the plain
  core from the source (session's first 15-minute candle as the
  range; long on a candle close above the range, short on a close
  below; no trades inside the range; stop below the range for a
  long, with the short stop and the target read from the recorded
  pin resolutions P03 and P04), with the session definition read
  from the recorded P11 crypto-session resolution, generating
  signals on demo data only, with every shadow/paper fill
  reconcilable against the daemon ledger, zero live orders, and
  house risk parameters (0.1% per trade, 2% heat cap, 5% DD kill,
  3% daily breaker, 3x leverage) enforced by the existing risk
  layer. Scored forward-test verdicts are issued only after the
  blocking pins P07, P08 and P09 are dispositioned (the "fix" stays
  unimplemented while they are open — the scored object is the plain
  core, labelled as such) and P01, P02 and P11 are resolved by a
  recorded house decision.
original_claim: null
canonical_claim: >-
  When the Stratex demo daemon runs the ORB module over Binance demo
  market data, the module must build the range from the first
  15-minute candle of the pin-defined crypto session, generate a long
  signal only on a candle close above the range and a short signal
  only on a candle close below it, generate no signal inside the
  range, place the stop below the range for a long (mirror per the
  resolved P03) and the target per the resolved P04, implement no
  part of the source's undefined "fix", size every position under
  the house risk parameters, record every shadow/paper fill in the
  daemon ledger, and submit no live order under any condition.

scope_in:
  - "Range construction per the source: high and low of the first 15-minute candle of the session (source: 9:30-9:45 at the New York open; the crypto session replacing it comes only from the recorded P11 resolution)."
  - Plain-core entries per the source (research v2, candidate 1, C3 items 1-4): long on a candle close above the range, short on a candle close below the range, no trades within the range, one breakout trade per session unless the recorded P06 resolution states otherwise.
  - Plain-core exit per the source: stop below the range for a long; short stop per the recorded P03 resolution; target per the recorded P04 resolution on whether the source's gold-example 1:1.5 risk-to-reward is the rule for every trade.
  - Entry trigger reading (break vs close, P02) taken from the recorded pin resolution; the source states both and the gold example uses the close.
  - Demo-only signal generation on Binance demo-fapi data inside the Stratex daemon; shadow/paper fills written to and read back from the daemon ledger.
  - House risk parameter enforcement on every simulated position: 0.1% per trade, 2% heat cap, 5% DD kill, 3% daily breaker, 3x leverage.
  - Scope guard: the build contains no trend-filter, re-entry, structure-break, liquidity-sweep, trendline or Fibonacci logic (P07, P08, P09 unresolved), and no use of the source's unnamed lower-panel oscillator (P10).
scope_out:
  - Live trading of any kind; any order on a live venue.
  - The source's "fix" in full: higher-timeframe trend filtering (P07), fakeout re-entry trades (P08), and confirmation by structure breaks, liquidity sweeps, trendlines or Fibonacci levels (P09) — none is defined codably in the source.
  - The Fibonacci levels visible on screen at 3:16 in the source (0, 0.382, 0.5, 0.618, 0.78, 1, -0.5, -0.618, -1) — visible but never named in speech as a rule; not adopted.
  - The unnamed lower-panel oscillator on the source's gold charts (P10) — never identified in the source; not implemented or assumed to be any named indicator.
  - Rules appearing only in viewer comments under the source video (for example a 15-minute bias / 5-minute breakout / 1-minute entry, an EMA 100, fair-value gaps) — comments are not source rules.
  - Presenting the source's 8-day gold run or its figures as a backtest, a win rate, or expected crypto performance; the figures are internally inconsistent per the research (C8 item 2) and are not reconciled by inventing a risk figure.
  - Resolving any P01-P12 pin by assumption inside the implementation.
expected_deliverables:
  - ORB plain-core signal module in the Stratex daemon (demo mode only), session and trigger read from the pin configuration.
  - Replay test evidence: range construction and signal decisions on recorded demo candles matched against hand-computed tables, including no-signal candles inside the range.
  - Forward-test run report labelled as measuring the PLAIN CORE ONLY (the version the source says loses), with signals, shadow/paper fills, ledger read-back reconciliation and house-risk enforcement log.
  - Pin-gate report listing P01-P12 status at run time; scored verdict withheld while P01, P02 or P11 is open, and the P07/P08/P09 disposition recorded.

# Sizing and execution
estimated_worker_hours: 4
size_band: M
sizing_rationale: >-
  Record author's estimate (implementation sizing is not stated in
  the research): range construction + close-trigger logic 1h;
  stop/target and house-risk wiring 0.5h; daemon demo integration
  and ledger read-back 1h; replay tests (including the scope-guard
  checks) and forward-test evidence 1.5h. Band M per
  TASK-STANDARD-v1 (3-6h). The small size reflects the plain core
  only; the "fix" is out of scope, not estimated.
implementation_approach: >-
  Implement the plain core exactly as research v2 candidate 1 states
  it: at the session open take the first 15-minute candle, record
  its high and low as the range; a candle that breaks out and closes
  above the range signals long, a close below signals short; do not
  trade within the range. The session itself (P11), the window's
  timezone reading (P01), the break-vs-close trigger (P02), the
  short-side stop (P03), the target rule (P04), and the entry window
  / trade limit (P06) are read from the recorded house pin
  configuration; with no resolution recorded for P11 or P02, the
  module runs in signal-logging (unscored) mode only, and with no
  P11 resolution it cannot define a session and computes no signals.
  Risk per trade follows the house parameters, resolving P05 at
  house level only. The build deliberately contains no code path
  for the trend filter, the re-entry, or any confirmation tool: the
  source does not define them, and adding them would be inventing a
  different strategy than the one researched. All fills are
  shadow/paper fills against demo data; the module has no
  live-order path.
affected_files_or_services:
  - Stratex daemon strategy modules on Stratex-Server (new ORB plain-core module, demo mode)
  - Stratex daemon ledger (shadow/paper fill read-back)
  - House risk configuration (0.1% per trade, 2% heat, 5% DD kill, 3% daily breaker, 3x leverage)
test_fixtures:
  - Recorded Binance demo candle series with hand-computed session ranges and close-beyond-range labels, including candles that break the range intra-candle but close inside it (no signal under the close reading)
  - Fixtures for: long close above range; short close below range; in-range closes (no signal); a second breakout in the same session (behaviour per the recorded P06 resolution)
  - Pin configuration fixtures with P11/P02 unresolved (no-signal / unscored mode) and resolved (scored mode)
  - Scope-guard fixture: a strong counter-trend breakout that the plain core must still signal (proving no trend filter was smuggled in)
resource_requirements:
  - Stratex-Server access.
  - Binance demo-fapi market data (demo only).
  - Recorded house decision resolving P01, P02 and P11, and dispositioning P07, P08, P09, before any scored verdict.
risk_level: CRITICAL
rollback_plan: >-
  Demo-only module: disabling the module in the daemon configuration
  removes all signal generation; no live orders or live positions can
  exist. On a failed run, preserve the signal log, ledger extract and
  pin-gate report, mark the affected criterion FAIL or BLOCKED, and
  do not issue a scored verdict from an incomplete or pin-open run.

# BLOCKED_SOURCE register — the research's own P-register for this
# candidate (Round 13 v2, candidate 1, pins P01-P12), carried
# verbatim. P07, P08 and P09 are the research's blocking pins for the
# "fixed" strategy (which this record does not implement); P01, P02
# and P11 block any scored verdict on the plain core.
blocked_source_register:
  - "P01 — ORB window / timezone: is the range candle 9:30-9:45 New York local time year-round, or literally EST? Is it the first 15-minute candle of the day or the first after the open? TO_BE_PINNED. (The source states 'Eastern Standard Time' over a late-May/early-June gold example, when New York observes EDT.)"
  - "P02 — Entry trigger: break of the range, or close beyond the range? Entry at the close, or at the next candle's open? TO_BE_PINNED. (The source states 'breaks above' at 0:40 and 'breaks out and closes above' in the gold example at 1:13-1:27.)"
  - "P03 — Short stop: where is the stop for a short (above the range? by what buffer)? Only 'below the range' for a long is stated. TO_BE_PINNED."
  - "P04 — Target: is 1:1.5 risk-to-reward the rule for every trade, or only the gold example's setting (stated at 1:27–1:37)? TO_BE_PINNED."
  - "P05 — Risk per trade (% of account) and position sizing. TO_BE_PINNED in the source; at house level the demo forward test applies the house risk parameters (0.1% per trade, 2% heat cap, 5% DD kill, 3% daily breaker, 3x leverage), which are house parameters, not source rules."
  - "P06 — Entry window and trade limit: how long after 9:45 is a breakout valid? One trade per morning only, or are re-entries additional trades? TO_BE_PINNED. (Re-entries belong to the unimplemented 'fix'; see P08.)"
  - "P07 — Higher-timeframe trend: 15-minute or 1-hour? How is trend defined (which indicator / which candles)? TO_BE_PINNED. BLOCKING for the 'fixed' strategy, which is out of scope in this record."
  - "P08 — Re-entry after a fakeout: trigger, direction, confirmation, entry price, stop and target. TO_BE_PINNED. BLOCKING for the 'fixed' strategy; the source's 'back inside' wording is truncated and ambiguous, and no re-entry logic is implemented in this record."
  - "P09 — Confirmation: definition of a structure break and a liquidity sweep; trendline rules; which Fibonacci levels to use. TO_BE_PINNED. BLOCKING for the 'fixed' strategy; no confirmation logic is implemented in this record."
  - "P10 — Lower-panel indicator on the gold charts: name and settings. TO_BE_PINNED. Never identified in the source; not implemented and not assumed to be RSI, Stochastic or anything else."
  - "P11 — Crypto adaptation: which crypto instrument, which session / open time replaces the New York open, and which 15-minute candle is the range candle. TO_BE_PINNED. BLOCKING for any scored run: crypto has no New York equity open."
  - "P12 — 8-day figures: risk per trade and the basis of '+4.5% profits but 5% losses' (account % or price %), to reconcile with 1:1.5 and 2 wins / 5 losses. TO_BE_PINNED. The research does not resolve the inconsistency and no corrected ratio is used."

# Acceptance criteria — built from the source rules (research v2,
# candidate 1, sections C1-C4 and C11).
acceptance_criteria:
  - ac_id: TASK-STRAT-IMPL-ORB-001-AC-01
    description: >-
      Range construction matches the source rule under the resolved session definition.
    given: >-
      A recorded demo candle series and a pin configuration with P11 (crypto session) and P01 (window reading) resolved.
    when: >-
      The module processes a session in demo mode.
    then: >-
      The range high and low equal the high and low of the first 15-minute candle of the pin-defined session, for every session in the fixture.
    measurable_assertion: >-
      100% of fixture sessions show module range high/low identical to the hand-computed first-candle high/low; with P11 unresolved the module computes no signals and reports NO_SESSION_PINNED.
    evidence_to_capture:
      - Range comparison table (module vs hand-computed) and pin configuration dump.
    failure_condition: >-
      Any session range mismatch, or any signal computed with P11 unresolved, is FAIL. Absent a resolved P01/P11, this criterion is BLOCKED.
  - ac_id: TASK-STRAT-IMPL-ORB-001-AC-02
    description: >-
      Plain-core entry signals match the source rule on replay, with no in-range trades.
    given: >-
      Recorded demo candle series hand-labelled for closes above the range, closes below the range, closes inside the range, and intra-candle breaks that close back inside.
    when: >-
      The module replays the series in demo mode under the resolved P02 trigger reading.
    then: >-
      A long signal is generated exactly on each candle that closes above the range and a short signal exactly on each candle that closes below it (under the close reading), and no signal is generated on any in-range close.
    measurable_assertion: >-
      Signal log matches the hand-labelled table candle-for-candle: zero missed signals, zero extra signals, zero signals on in-range closes across the whole fixture.
    evidence_to_capture:
      - Signal log, hand-labelled candle table and replay run manifest.
    failure_condition: >-
      Any missed or extra signal, or any signal on an in-range close, is FAIL. If the P02 pin configuration is absent, the criterion is BLOCKED, not passed.
  - ac_id: TASK-STRAT-IMPL-ORB-001-AC-03
    description: >-
      Stop, target and house risk parameters are enforced on every simulated position.
    given: >-
      The module running in demo mode with the resolved P03 (short stop) and P04 (target rule) configurations and the house risk parameters configured.
    when: >-
      A signal opens a shadow/paper position.
    then: >-
      A long's stop is placed below the range per the source (short's stop per the resolved P03), the target follows the resolved P04 rule, position size follows the 0.1%-per-trade house parameter, the per-session trade count follows the resolved P06, and the 2% heat cap, 5% DD kill, 3% daily breaker and 3x leverage limits are enforced by the risk layer.
    measurable_assertion: >-
      For 100% of simulated positions in the test run: recorded stop sits below the range (long) or per the resolved P03 (short); recorded target satisfies the resolved P04 rule; recorded size equals the house-parameter size; session trade count never exceeds the resolved P06 limit; zero positions opened while a heat, drawdown or daily-breaker limit is breached.
    evidence_to_capture:
      - Position log with entry/stop/target/size per position and the risk-layer enforcement log.
    failure_condition: >-
      Any position breaching a measurable assertion above is FAIL. Absent a resolved P03, P04 or P06, this criterion is BLOCKED.
  - ac_id: TASK-STRAT-IMPL-ORB-001-AC-04
    description: >-
      Scope guard: the build implements the plain core only — no part of the undefined "fix" is present.
    given: >-
      The built module and the scope-guard fixture (a strong counter-trend breakout, and a fakeout-then-re-entry sequence).
    when: >-
      The module replays the scope-guard fixture and its code and configuration are inspected.
    then: >-
      The counter-trend breakout still produces a plain-core signal (no trend filter suppressed it), the fakeout sequence produces no re-entry trade, and inspection finds no trend-filter, re-entry, structure-break, liquidity-sweep, trendline, Fibonacci or lower-panel-oscillator logic in the module.
    measurable_assertion: >-
      Scope-guard fixture signals match the plain-core expectation exactly (signal on the counter-trend breakout; zero re-entry trades); inspection checklist for the seven excluded logic families shows zero present.
    evidence_to_capture:
      - Scope-guard replay log and code/configuration inspection checklist.
    failure_condition: >-
      Any suppressed plain-core signal, any re-entry trade, or any excluded logic family found in the build, is FAIL.
  - ac_id: TASK-STRAT-IMPL-ORB-001-AC-05
    description: >-
      Demo forward-test fills reconcile with the daemon ledger, no live order path exists, and the pin gate and claim language hold.
    given: >-
      The module enabled in the Stratex daemon in demo mode against Binance demo-fapi data, and a completed forward-test window.
    when: >-
      The fills are read back and the run report is generated.
    then: >-
      Every shadow/paper fill reconciles 1:1 with the daemon ledger; no live-order path exists; the report is labelled as measuring the PLAIN CORE ONLY; if any of P01, P02 or P11 is unresolved the report is labelled UNSCORED — PINS OPEN with no strategy verdict; the P07/P08/P09 disposition (fix unimplemented) is recorded; and the report contains no win rate, profit figure or performance claim sourced from the video (including the 8-day gold figures) and no statement that the strategy is profitable or proven.
    measurable_assertion: >-
      Ledger reconciliation shows zero unmatched entries either way and zero live-venue order calls in the window; report header shows the P01-P12 status table and the PLAIN CORE ONLY label; scored verdict field is absent or UNSCORED while P01, P02 or P11 is open; zero occurrences of a profitability or proven claim.
    evidence_to_capture:
      - Ledger extract, module fill log, reconciliation report, live-path inspection note, forward-test run report and pin-gate report.
    failure_condition: >-
      Any unreconciled fill, any live-order call, a scored verdict issued with P01, P02 or P11 open, a report not labelled PLAIN CORE ONLY, or any presentation of a source figure as expected crypto performance, is FAIL.

# Dependencies
dependencies:
  - id: STRATEX-DEMO-DAEMON-LEDGER
    owning_lane: STRATEX
    service_resource: Stratex daemon on Stratex-Server with Binance demo-fapi data and the fill ledger
    required_state: RUNNING_DEMO_MODE
    exact_prerequisite: The single systemd Stratex daemon is running in demo mode and its ledger accepts shadow/paper fill records attributable to a named strategy module.
    independence: This task adds one strategy module; it does not modify the daemon's other strategies or the ledger schema.
  - id: ROUND13-PIN-RESOLUTION-ORB
    owning_lane: STRATEX
    service_resource: Recorded house decision on pins P01, P02, P11 and disposition of P07, P08, P09 (plus P03, P04, P06 for scored runs)
    required_state: RECORDED_DECISION
    exact_prerequisite: A recorded house decision resolving P01, P02 and P11 and recording that the "fix" (P07, P08, P09) stays unimplemented; until P11 is resolved the module cannot define a session and computes no signals, and until P02 is resolved it runs in signal-logging (unscored) mode only.
    independence: Fixture and replay scaffolding can be built before the decision; no session definition, signal computation on a scored basis, or scored verdict waits on anything else.
dependency_status: >-
  BLOCKED_PENDING_PIN_RESOLUTION for scored verdicts (P01, P02, P11
  blocking for the plain core; P07, P08, P09 blocking for the
  source's "fixed" strategy, which this record deliberately does not
  implement, per research v2 candidate 1 C11 and C12). The source's
  determinism rank for this candidate is 3 of 3 (lowest): the plain
  version is the version the source says loses, and the fix is not
  codable from the source.

# Live-proof route: demo forward test — signal generation on demo
# data, shadow/paper fills read back from the daemon ledger, no live
# orders (13 TASK-STANDARD-v1 keys).
live_proof_route:
  proof_route_id: TASK-STRAT-IMPL-ORB-001
  proof_mode: SANDBOX_LIVE
  target_server: Stratex-Server
  target_service: >-
    Stratex daemon — ORB plain-core strategy module (demo mode),
    Binance demo-fapi market data, daemon fill ledger.
  target_environment: >-
    Stratex-Server live-service runtime in DEMO mode only
    (demo-fapi). No live venue credentials are used by this module;
    the module has no live-order path.
  entrypoint: >-
    Enable the ORB module in the daemon's demo configuration with
    the resolved pin configuration; replay fixtures first (AC-01,
    AC-02, AC-04), then run the forward-test window and read the
    fills back from the daemon ledger.
  trigger: >-
    A recorded forward-test window over demo data after replay
    fixtures pass, or a pin-resolution decision enabling a scored run.
  input_fixture: >-
    Recorded demo candle fixtures with hand-computed session ranges
    and close labels, including the scope-guard fixture; the
    recorded pin configuration (P01-P12 status); house risk
    parameter set (0.1% per trade, 2% heat, 5% DD kill, 3% daily
    breaker, 3x leverage).
  expected_observable_result: >-
    Ranges identical to the first 15-minute candle of the
    pin-defined session; signals exactly on closes beyond the range
    and none inside it; no re-entry or trend-filtered behaviour;
    shadow/paper fills in the daemon ledger reconciling 1:1 with
    the module log; stops and targets per the source rule and the
    resolved pins; zero live orders; report labelled PLAIN CORE
    ONLY and UNSCORED — PINS OPEN while P01, P02 or P11 is
    unresolved.
  verification_method: >-
    Candle-by-candle comparison of module ranges and signals
    against hand-computed tables (AC-01, AC-02); per-position
    stop/target/size audit against the source rule, resolved pins
    and house parameters (AC-03); scope-guard replay and build
    inspection (AC-04); ledger read-back reconciliation, live-path
    inspection, pin-gate and claim-language check (AC-05).
  evidence_destination: >-
    TASK-STRAT-IMPL-ORB-001 execution evidence bundle: run manifest
    (module version, pin configuration, data window), range
    comparison table, signal log, scope-guard inspection checklist,
    position log, ledger extract with reconciliation report,
    risk-enforcement log, and the pin-gate report.
  safety_constraints: >-
    Stratex-Server only. Demo-fapi data only. No live orders, no
    live positions, no live-venue credentials. House risk parameters
    govern every simulated position. No part of the source's
    undefined "fix" may be implemented. No source figure may be
    presented as expected crypto performance; no profit is promised.
    Unresolved P01, P02 or P11 prevents any scored verdict.
  cleanup_procedure: >-
    Disable the module in the daemon demo configuration; preserve
    the signal log, ledger extract and reports as evidence; no
    exchange state exists to clean up.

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

End of TASK-STRAT-IMPL-ORB-001 record.
