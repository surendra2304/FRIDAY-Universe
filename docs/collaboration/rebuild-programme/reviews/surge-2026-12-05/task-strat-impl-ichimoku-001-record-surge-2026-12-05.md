Surge filing 2026-12-05. Source file: reviews/strategy-round13-full-research-v2-2026-12-05.md
(sha256 aa46e4bd…), cross-check verdict reviews/strategy-round13-crosscheck-verdict-2026-12-05.md
(sha256 7203cedb…, PASS-WITH-CORRECTIONS, corrections applied in v2),
confirmation reviews/round13-v2-confirmation-review-2026-12-05.md (sha256 62c40179…).
Design substance authored by the Round 13 research lane (ChatGPT CG1) and
cross-checked by Gemini 2; normalized to TASK-STANDARD-v1 shape by the
surge preparer 2026-12-05. Substance not invented — every value the
research leaves open is carried in the blocked_source_register below.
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

task_id: TASK-STRAT-IMPL-ICHIMOKU-001
legacy_id: TASK-STRAT-IMPL-ICHIMOKU-001
title: Ichimoku Four-Criteria Strategy — Demo Forward-Test Implementation (Round 13 Rank 1)
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - ROUND13-ICHIMOKU-KE_SAzserLE
source_record_url: "https://www.youtube.com/watch?v=KE_SAzserLE"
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
component: Strategy implementation — Ichimoku four-criteria signal module (demo forward test)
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
  re-ranked the Ichimoku Cloud strategy first of three candidates on
  determinism: its entry is four binary, close-based conditions with
  exact indicator settings shown on screen in the source video
  (KE_SAzserLE, Trade Pro), a stated stop rule and a stated 2x-risk
  target. No implementation exists. The strategy must be implemented
  as a Stratex demo-only signal module and forward-tested on Binance
  demo (demo-fapi) data with shadow/paper fills read back from the
  daemon ledger, under the house risk parameters, before any verdict
  about the strategy is possible. The source video demonstrates
  EURUSD only, states no timeframe, and leaves pins P13-P24 open;
  those pins are carried verbatim in the blocked_source_register and
  are NOT resolved by invention in this record.
user_impact: >-
  Without an implementation, the Round 13 rank-1 candidate remains
  research text. A demo forward test under house risk parameters is
  the only admissible next evidence; no figure from the source video
  (which contains no backtest and no win rate) may be presented as
  expected crypto performance, and no profit is promised.
desired_outcome: >-
  A Stratex-Server Ichimoku signal module implementing exactly the
  four-criteria entry, the on-screen settings (Conversion 9, Base 26,
  Lagging Span 2 Periods 52, Displacement 26), the stop just beyond
  the cloud and the 2x-risk target from the source, generating signals
  on demo data only, with every shadow/paper fill reconcilable against
  the daemon ledger, zero live orders, and house risk parameters
  (0.1% per trade, 2% heat cap, 5% DD kill, 3% daily breaker, 3x
  leverage) enforced by the existing risk layer. Scored forward-test
  verdicts are issued only after the blocking pins P13, P14 and P15
  are resolved by a recorded house decision.
original_claim: null
canonical_claim: >-
  When the Stratex demo daemon runs the Ichimoku module over Binance
  demo market data, the module must generate a long signal only on a
  candle close where all four source criteria hold (close above the
  cloud; future cloud green at its leading edge 26 periods ahead;
  Tenkan above Kijun; Chikou crossed above the cloud), the mirror for
  shorts, place the stop just beyond the cloud and the target at two
  times the risk per the source, size every position under the house
  risk parameters, record every shadow/paper fill in the daemon
  ledger, and submit no live order under any condition.

scope_in:
  - Ichimoku indicator computation with the source settings: Conversion Line Periods 9, Base Line Periods 26, Lagging Span 2 Periods 52, Displacement 26.
  - Four-criteria entry evaluation at candle close, long and mirror short, exactly as stated in research v2 section C3 for candidate 2.
  - Standard exit per the source: stop just beyond the cloud; target two times the risk (1:2 risk-to-reward).
  - Demo-only signal generation on Binance demo-fapi data inside the Stratex daemon; shadow/paper fills written to and read back from the daemon ledger.
  - House risk parameter enforcement on every simulated position: 0.1% per trade, 2% heat cap, 5% DD kill, 3% daily breaker, 3x leverage.
  - Pin gate: blocking pins P13, P14, P15 must be resolved by a recorded house decision before any scored forward-test verdict; unresolved advanced-exit pins P19, P20 keep those optional exits unimplemented.
scope_out:
  - Live trading of any kind; any order on a live venue.
  - The source's optional advanced exits (lagging-span early exit, base-line trend-follow exit) — presented in the source as optional ideas with unpinned triggers (P19, P20); not implemented until pinned.
  - The ATR stop alternative mentioned in the source at 14:11-14:20 (P23) — an idea in the source, not a rule; not implemented.
  - Presenting the source's seven hand-replayed EURUSD examples as a backtest, a win rate, or expected crypto performance.
  - Resolving any P13-P24 pin by assumption inside the implementation.
expected_deliverables:
  - Ichimoku signal module in the Stratex daemon (demo mode only) with the source settings and four-criteria entry.
  - Replay test evidence: signal decisions on recorded demo candles matched candle-by-candle against hand-computed criteria states.
  - Forward-test run report: signals generated, shadow/paper fills, ledger read-back reconciliation, house-risk enforcement log.
  - Pin-gate report listing P13-P24 status at run time; scored verdict withheld while any blocking pin is open.

# Sizing and execution
estimated_worker_hours: 6
size_band: L
sizing_rationale: >-
  Record author's estimate (implementation sizing is not stated in
  the research): indicator + criteria engine 2h; stop/target and
  house-risk wiring 1h; daemon demo integration and ledger read-back
  1.5h; replay tests and forward-test evidence 1.5h. Band L per
  TASK-STANDARD-v1 (6-8h). The estimate covers the standard rule
  only; the optional advanced exits are out of scope (P19, P20).
implementation_approach: >-
  Implement the indicator exactly as the source's on-screen
  TradingView Inputs dialog at 1:03 shows it: Conversion 9, Base 26,
  Lagging Span 2 Periods 52, Displacement 26. The spoken wording
  ("lagging span sticks 26 periods behind") is the Chikou
  displacement, not a period setting, and must not change the
  settings (research v2, candidate 2, C8 item 2). Evaluate the four
  criteria at each candle close; enter on the candle on which the
  last missing criterion becomes true, per the source examples.
  Where a criterion's exact reading is pinned (P15, P16, P17, P18,
  P24), the module reads the resolved value from the recorded house
  pin configuration; with no resolution recorded, the module runs in
  signal-logging (unscored) mode only. Stop placement reads the
  resolved cloud edge and buffer from the same pin configuration
  (P14). All fills are shadow/paper fills against demo data; the
  module has no live-order path.
affected_files_or_services:
  - Stratex daemon strategy modules on Stratex-Server (new Ichimoku module, demo mode)
  - Stratex daemon ledger (shadow/paper fill read-back)
  - House risk configuration (0.1% per trade, 2% heat, 5% DD kill, 3% daily breaker, 3x leverage)
test_fixtures:
  - Recorded Binance demo candle series with hand-computed Ichimoku values (9/26/52/26) for criteria-state verification
  - Recorded candle series reproducing each of the four criteria becoming true at different candles (last-criterion entry timing)
  - Pin configuration fixture with P13/P14/P15 unresolved (unscored mode) and resolved (scored mode)
resource_requirements:
  - Stratex-Server access.
  - Binance demo-fapi market data (demo only).
  - Recorded house decision resolving blocking pins P13, P14, P15 before any scored verdict.
risk_level: CRITICAL
rollback_plan: >-
  Demo-only module: disabling the module in the daemon configuration
  removes all signal generation; no live orders or live positions can
  exist. On a failed run, preserve the signal log, ledger extract and
  pin-gate report, mark the affected criterion FAIL or BLOCKED, and
  do not issue a scored verdict from an incomplete or pin-open run.

# BLOCKED_SOURCE register — the research's own P-register for this
# candidate (Round 13 v2, candidate 2, pins P13-P24), carried
# verbatim. An unresolved blocking pin (P13, P14, P15) prevents any
# scored forward-test verdict; other unresolved pins prevent a PASS
# for the acceptance criterion they touch.
blocked_source_register:
  - "P13 — Entry-chart timeframe (the video never states it; on-screen charts are intraday EURUSD). TO_BE_PINNED. BLOCKING."
  - "P14 — Stop placement: which cloud edge (Senkou A, Senkou B, or the nearer edge) and what buffer, if any, in price / pips / ATR? TO_BE_PINNED. BLOCKING."
  - "P15 — Lagging-span criterion: must Chikou be above/below the price, or above/below the cloud? Which governs when they disagree? TO_BE_PINNED. BLOCKING. (The formal four-criteria rule in the source compares Chikou with the cloud; the introduction compares it with price — the source does not resolve this.)"
  - "P16 — Simultaneity / lookback: must all four criteria be true on the same closing candle, or may earlier criteria stand? If earlier, for how many candles? TO_BE_PINNED."
  - "P17 — Tenkan/Kijun cross: must the cross have occurred within a stated number of candles, or is it enough that Tenkan is currently above/below Kijun? TO_BE_PINNED."
  - "P18 — Future cloud colour: at which point in the future cloud is the colour judged (leading edge, 26 periods ahead, or the cloud at the entry candle's projection)? TO_BE_PINNED. (Source states: look at the most current colour of the cloud at its leading edge, 26 periods in front.)"
  - "P19 — Lagging-span early exit: exact trigger — contact with price, fully above/below price, or a cross of price? And the mirror rule for longs. TO_BE_PINNED. (Advanced exit is out of scope until pinned.)"
  - "P20 — Base-line trend-follow exit: exact trigger — a price close back across the Kijun, or a Tenkan cross back across the Kijun? The source's 10:45 sentence is garbled in the transcript. TO_BE_PINNED. (Advanced exit is out of scope until pinned.)"
  - "P21 — Risk per trade (% of account) and position sizing. TO_BE_PINNED in the source; at house level the demo forward test applies the house risk parameters (0.1% per trade, 2% heat cap, 5% DD kill, 3% daily breaker, 3x leverage), which are house parameters, not source rules."
  - "P22 — Stratex crypto instrument(s) and timeframe: only EURUSD is demonstrated in the source. TO_BE_PINNED (house decision; demo instruments only)."
  - "P23 — ATR stop: is the ATR stop an alternative rule, and if so with what ATR period and multiplier? Only mentioned as an idea at 14:11-14:20. TO_BE_PINNED. Not implemented."
  - "P24 — Entry execution: enter at the close of the signal candle, or at the open of the next candle? TO_BE_PINNED."

# Acceptance criteria — built from the source rules (research v2,
# candidate 2, sections C1-C4 and C11).
acceptance_criteria:
  - ac_id: TASK-STRAT-IMPL-ICHIMOKU-001-AC-01
    description: >-
      Indicator computation matches the source settings exactly.
    given: >-
      A recorded demo candle series and the source settings from the on-screen Inputs dialog (research v2, candidate 2, C2).
    when: >-
      The module computes the Ichimoku lines and cloud over the series.
    then: >-
      Conversion (9), Base (26), Leading Span A, Leading Span B (52) and the displaced cloud (Displacement 26) and Chikou span match hand-computed values at every candle, and the spoken "26 periods behind" wording has not been applied as a period setting.
    measurable_assertion: >-
      100% of compared candles match hand-computed Tenkan, Kijun, Senkou A, Senkou B and Chikou values within declared rounding precision; configuration shows exactly Conversion 9 / Base 26 / Lagging Span 2 Periods 52 / Displacement 26.
    evidence_to_capture:
      - Indicator comparison table (module vs hand-computed) and module configuration dump.
    failure_condition: >-
      Any candle mismatch, or any setting differing from 9/26/52/26, is FAIL.
  - ac_id: TASK-STRAT-IMPL-ICHIMOKU-001-AC-02
    description: >-
      Four-criteria entry signals match the source rule on replay.
    given: >-
      Recorded demo candle series in which the four criteria become true at different candles, with the resolved pin configuration (P15, P16, P17, P18, P24) recorded.
    when: >-
      The module replays the series in demo mode.
    then: >-
      A long signal is generated exactly on the candle close where all four criteria first jointly hold (close above cloud; future cloud green at the leading edge; Tenkan above Kijun; Chikou crossed above the cloud), the mirror for shorts, and no signal is generated on any candle where any criterion is false.
    measurable_assertion: >-
      Signal log matches the hand-labelled criteria-state table candle-for-candle: zero missed signals, zero extra signals, across both long and short fixtures.
    evidence_to_capture:
      - Signal log, criteria-state table and replay run manifest.
    failure_condition: >-
      Any missed or extra signal, or a signal generated while a criterion is false, is FAIL. If the pin configuration for P15/P16/P17/P18/P24 is absent, the criterion is BLOCKED, not passed.
  - ac_id: TASK-STRAT-IMPL-ICHIMOKU-001-AC-03
    description: >-
      Stop, target and house risk parameters are enforced on every simulated position.
    given: >-
      The module running in demo mode with the resolved P14 stop configuration and the house risk parameters configured.
    when: >-
      A signal opens a shadow/paper position.
    then: >-
      The stop is placed just beyond the cloud per the resolved P14 edge/buffer, the target is set at two times the risk per the source's standard rule, position size follows the 0.1%-per-trade house parameter, and the 2% heat cap, 5% DD kill, 3% daily breaker and 3x leverage limits are enforced by the risk layer.
    measurable_assertion: >-
      For 100% of simulated positions in the test run: recorded stop distance and target distance satisfy target = 2 x stop distance within rounding; recorded size equals the house-parameter size; zero positions opened while a heat, drawdown or daily-breaker limit is breached.
    evidence_to_capture:
      - Position log with entry/stop/target/size per position and the risk-layer enforcement log.
    failure_condition: >-
      Any position with a target other than 2x risk, a stop not derived from the resolved P14 configuration, a size off the house parameters, or an opening during a breached limit, is FAIL. Absent a resolved P14, this criterion is BLOCKED.
  - ac_id: TASK-STRAT-IMPL-ICHIMOKU-001-AC-04
    description: >-
      Demo forward-test fills reconcile with the daemon ledger and no live order path exists.
    given: >-
      The module enabled in the Stratex daemon in demo mode against Binance demo-fapi data.
    when: >-
      A forward-test window completes.
    then: >-
      Every signal that produced a shadow/paper fill appears in the daemon ledger with matching direction, quantity and price basis; the module's fill count equals the ledger's fill count for the module; and a code and configuration inspection shows the module has no live-order submission path.
    measurable_assertion: >-
      Ledger read-back reconciles 1:1 with the module signal/fill log for the window (zero unmatched entries either way); zero live-venue order calls in the daemon log for the window.
    evidence_to_capture:
      - Ledger extract, module fill log, reconciliation report and live-path inspection note.
    failure_condition: >-
      Any unreconciled fill, any missing ledger entry, or any live-order call is FAIL.
  - ac_id: TASK-STRAT-IMPL-ICHIMOKU-001-AC-05
    description: >-
      Pin gate: no scored verdict while blocking pins are open, and no source figure presented as performance.
    given: >-
      A completed forward-test window and the pin-gate report.
    when: >-
      The run report is generated.
    then: >-
      If any of P13, P14 or P15 is unresolved, the report is labelled UNSCORED — PINS OPEN and contains no strategy verdict; in all cases the report contains no win rate, profit figure or performance claim sourced from the video, and no statement that the strategy is profitable or proven.
    measurable_assertion: >-
      Report header shows the P13-P24 status table; scored verdict field is absent or UNSCORED while a blocking pin is open; zero occurrences of a profitability or proven claim in the report.
    evidence_to_capture:
      - Forward-test run report and pin-gate report.
    failure_condition: >-
      A scored verdict issued with a blocking pin open, or any presentation of a source figure as expected crypto performance, is FAIL.

# Dependencies
dependencies:
  - id: STRATEX-DEMO-DAEMON-LEDGER
    owning_lane: STRATEX
    service_resource: Stratex daemon on Stratex-Server with Binance demo-fapi data and the fill ledger
    required_state: RUNNING_DEMO_MODE
    exact_prerequisite: The single systemd Stratex daemon is running in demo mode and its ledger accepts shadow/paper fill records attributable to a named strategy module.
    independence: This task adds one strategy module; it does not modify the daemon's other strategies or the ledger schema.
  - id: ROUND13-PIN-RESOLUTION-ICHIMOKU
    owning_lane: STRATEX
    service_resource: Recorded house decision on pins P13, P14, P15 (and P16-P18, P22, P24 for scored runs)
    required_state: RECORDED_DECISION
    exact_prerequisite: A recorded house decision resolving the blocking pins; until then the module runs in signal-logging (unscored) mode only.
    independence: The implementation can be built and replay-tested before the decision; only scored forward-test verdicts wait on it.
dependency_status: >-
  BLOCKED_PENDING_PIN_RESOLUTION for scored verdicts (P13, P14, P15
  blocking, per research v2 candidate 2 C12). Build and replay work
  is not blocked. The source's determinism rank for this candidate is
  1 of 3 (highest); it is still not implementable as-is per the
  research (C11).

# Live-proof route: demo forward test — signal generation on demo
# data, shadow/paper fills read back from the daemon ledger, no live
# orders (13 TASK-STANDARD-v1 keys).
live_proof_route:
  proof_route_id: TASK-STRAT-IMPL-ICHIMOKU-001
  proof_mode: SANDBOX_LIVE
  target_server: Stratex-Server
  target_service: >-
    Stratex daemon — Ichimoku four-criteria strategy module (demo
    mode), Binance demo-fapi market data, daemon fill ledger.
  target_environment: >-
    Stratex-Server live-service runtime in DEMO mode only
    (demo-fapi). No live venue credentials are used by this module;
    the module has no live-order path.
  entrypoint: >-
    Enable the Ichimoku module in the daemon's demo configuration
    with the resolved pin configuration; replay fixtures first
    (AC-01, AC-02), then run the forward-test window and read the
    fills back from the daemon ledger.
  trigger: >-
    A recorded forward-test window over demo data after replay
    fixtures pass, or a pin-resolution decision enabling a scored run.
  input_fixture: >-
    Recorded demo candle fixtures with hand-computed Ichimoku values
    and criteria-state tables; the recorded pin configuration
    (P13-P24 status); house risk parameter set (0.1% per trade, 2%
    heat, 5% DD kill, 3% daily breaker, 3x leverage).
  expected_observable_result: >-
    Signals exactly on the candle closes where the four source
    criteria jointly hold; shadow/paper fills in the daemon ledger
    reconciling 1:1 with the module log; stops just beyond the cloud
    and targets at 2x risk on every simulated position; zero live
    orders; report labelled UNSCORED — PINS OPEN while any blocking
    pin is unresolved.
  verification_method: >-
    Candle-by-candle comparison of module indicator values and
    signals against hand-computed tables (AC-01, AC-02); per-position
    stop/target/size audit against the source rule and house
    parameters (AC-03); ledger read-back reconciliation and
    live-path inspection (AC-04); pin-gate and claim-language check
    on the report (AC-05).
  evidence_destination: >-
    TASK-STRAT-IMPL-ICHIMOKU-001 execution evidence bundle: run
    manifest (module version, pin configuration, data window),
    indicator comparison table, signal log, position log, ledger
    extract with reconciliation report, risk-enforcement log, and
    the pin-gate report.
  safety_constraints: >-
    Stratex-Server only. Demo-fapi data only. No live orders, no
    live positions, no live-venue credentials. House risk parameters
    govern every simulated position. No source figure may be
    presented as expected crypto performance; no profit is promised.
    Unresolved blocking pins prevent any scored verdict.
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

End of TASK-STRAT-IMPL-ICHIMOKU-001 record.
