Surge filing 2026-12-05. Source file: reviews/strategy-round13-full-research-v2-2026-12-05.md
(sha256 aa46e4bd…), cross-check verdict reviews/strategy-round13-crosscheck-verdict-2026-12-05.md
(sha256 7203cedb…, PASS-WITH-CORRECTIONS, corrections applied in v2),
confirmation reviews/round13-v2-confirmation-review-2026-12-05.md (sha256 62c40179…).
Design substance authored by the Round 13 research lane (ChatGPT CG1) and
cross-checked by Gemini 2; normalized to TASK-STANDARD-v1 shape by the
surge preparer 2026-12-05. Substance not invented — every value the
research leaves open is carried in the blocked_source_register below.
In particular the Donchian channel period is NEVER stated in the
source: the commonly used 20-period default is NOT substituted
anywhere in this record.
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

task_id: TASK-STRAT-IMPL-DONCHIAN-001
legacy_id: TASK-STRAT-IMPL-DONCHIAN-001
title: Donchian Band-Move Strategy — Demo Forward-Test Implementation (Round 13 Rank 2)
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - ROUND13-DONCHIAN-UKUTDpjFq1k
source_record_url: "https://www.youtube.com/watch?v=UKUTDpjFq1k"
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
component: Strategy implementation — Donchian band-move signal module (demo forward test)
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
  re-ranked the Donchian Channels strategy second of three candidates
  on determinism: its risk rule is explicit (stop beyond the opposite
  band, target 1.5x the stop distance), its trade timeframe (30-minute)
  is stated, and its source test is counted. No implementation of this
  band-move variant exists. The strategy must be implemented as a
  Stratex demo-only signal module and forward-tested on Binance demo
  (demo-fapi) data with shadow/paper fills read back from the daemon
  ledger, under the house risk parameters. The source (UKUTDpjFq1k,
  TRADING RUSH) never states the Donchian period, never defines
  "recently" for the pullback condition, and never states the 200 EMA
  filter's timeframe; those pins (P25-P39) are carried verbatim in the
  blocked_source_register and are NOT resolved by invention in this
  record. The source's 200-trade results are Gold USD, long-only,
  hand-picked extreme markets, fixed $150/$100 stakes, with no fees or
  slippage, and must not be presented as expected crypto results.
user_impact: >-
  Without an implementation, the Round 13 rank-2 candidate remains
  research text. A demo forward test under house risk parameters is
  the only admissible next evidence; no source figure (win rates, the
  +50% good-market figure, TR Scores) may be presented as expected
  crypto performance, and no profit is promised.
desired_outcome: >-
  A Stratex-Server Donchian signal module implementing exactly the
  source rules (200 EMA trend filter; upper-band upward move after a
  flat stretch; lower band recently moved down for longs, the mirror
  sequence for shorts; stop beyond the opposite band; target 1.5x the
  stop distance) with the channel period taken only from a recorded
  pin resolution, generating signals on demo data only, with every
  shadow/paper fill reconcilable against the daemon ledger, zero live
  orders, and house risk parameters (0.1% per trade, 2% heat cap, 5%
  DD kill, 3% daily breaker, 3x leverage) enforced by the existing
  risk layer. Scored forward-test verdicts are issued only after the
  blocking pins P25, P27 and P28 are resolved by a recorded house
  decision.
original_claim: null
canonical_claim: >-
  When the Stratex demo daemon runs the Donchian module over Binance
  demo market data, the module must generate a long signal only when
  price is above the 200 EMA, the upper band makes an upward move
  after staying flat, and the lower band has recently moved down (per
  the resolved P28 window), the mirror sequence for shorts, place the
  stop beyond the opposite band and the target at 1.5 times the stop
  distance per the source, size every position under the house risk
  parameters, record every shadow/paper fill in the daemon ledger,
  use no channel period other than the recorded pin resolution, and
  submit no live order under any condition.

scope_in:
  - Donchian channel computation (upper, middle, lower bands) with the period taken exclusively from the recorded P25 pin resolution; no default period anywhere in code or configuration.
  - Entry logic per the source (research v2, candidate 3, C3): 200 EMA trend filter; upper-band upward move after a flat stretch; lower-band recent downward move as the pullback condition for longs; the source's mirror sequence for shorts.
  - Exit per the source: stop beyond the opposite band; profit target 1.5 times the stop-loss distance (1.5:1 reward-to-risk).
  - Trade timeframe 30-minute as stated in the source for its test; the 200 EMA timeframe and the crypto instrument set come from the recorded pin resolutions (P29, P35).
  - Demo-only signal generation on Binance demo-fapi data inside the Stratex daemon; shadow/paper fills written to and read back from the daemon ledger.
  - House risk parameter enforcement on every simulated position: 0.1% per trade, 2% heat cap, 5% DD kill, 3% daily breaker, 3x leverage.
  - Pin gate: blocking pins P25, P27, P28 must be resolved by a recorded house decision before any scored forward-test verdict.
scope_out:
  - Live trading of any kind; any order on a live venue.
  - Any use of a 20-period (or any other) Donchian default not resolved through P25 — the source expressly does not state a period and this research does not adopt one.
  - The source's good/bad market classification (daily 9 EMA, "clearly staying above") as a trading filter — it is the source's test-segment classification (P32), not an entry rule; not implemented as a filter.
  - Short-side scored verdicts before P33 is resolved (the source's 200 trades were long-only; the short side has no source evidence).
  - Presenting the source's 200-trade results, win rates or TR Scores as expected crypto performance or as measured performance of this implementation.
  - Resolving any P25-P39 pin by assumption inside the implementation.
expected_deliverables:
  - Donchian band-move signal module in the Stratex daemon (demo mode only), period sourced from the pin configuration.
  - Replay test evidence: band values and signal decisions on recorded demo candles matched against hand-computed tables.
  - Forward-test run report: signals generated, shadow/paper fills, ledger read-back reconciliation, house-risk enforcement log.
  - Pin-gate report listing P25-P39 status at run time; scored verdict withheld while any blocking pin is open.

# Sizing and execution
estimated_worker_hours: 6
size_band: L
sizing_rationale: >-
  Record author's estimate (implementation sizing is not stated in
  the research): channel + band-move/pullback logic 2h; stop/target
  and house-risk wiring 1h; daemon demo integration and ledger
  read-back 1.5h; replay tests and forward-test evidence 1.5h. Band
  L per TASK-STANDARD-v1 (6-8h).
implementation_approach: >-
  Implement the channel and the source's band-move logic exactly as
  research v2 candidate 3 states it: the long signal is the point
  where, after staying flat for a while, the upper band finally makes
  an upward move, taken only when the lower band has recently moved
  in the downward direction (a decent pullback/discount); if both
  bands only moved up, no trade. The short side follows the source's
  stated sequence (upper band moves higher in a downtrend, then the
  lower band starts moving down). Every term the source leaves open —
  the period (P25), the band-move trigger definition (P27), the
  "recently" window (P28), the 200 EMA timeframe (P29), the short
  entry's truncated "at the closing of …" (P30), the stop buffer
  (P31) — is read from the recorded house pin configuration; with no
  resolution recorded, the module runs in signal-logging (unscored)
  mode only, and with no P25 resolution the module does not compute
  signals at all (no period exists to compute with). All fills are
  shadow/paper fills against demo data; the module has no live-order
  path. This strategy is distinct from TASK-B-STRATEX-TURTLE-DONCHIAN
  (Turtle band-breakout baseline): this module implements the Round
  13 band-move momentum-shift rules with the pullback condition, not
  a band-break entry.
affected_files_or_services:
  - Stratex daemon strategy modules on Stratex-Server (new Donchian band-move module, demo mode)
  - Stratex daemon ledger (shadow/paper fill read-back)
  - House risk configuration (0.1% per trade, 2% heat, 5% DD kill, 3% daily breaker, 3x leverage)
test_fixtures:
  - Recorded Binance demo 30-minute candle series with hand-computed channel bands for a stated test period used only as a fixture parameter (labelled as a fixture choice, never as the source's period)
  - Fixtures for: upper band flat then rising with lower band recently down (long signal); both bands rising (no signal); downtrend mirror sequence (short signal, unscored until P33 resolves)
  - Pin configuration fixtures with blocking pins unresolved (unscored / no-signal mode) and resolved (scored mode)
resource_requirements:
  - Stratex-Server access.
  - Binance demo-fapi market data (demo only).
  - Recorded house decision resolving blocking pins P25, P27, P28 before any scored verdict.
risk_level: CRITICAL
rollback_plan: >-
  Demo-only module: disabling the module in the daemon configuration
  removes all signal generation; no live orders or live positions can
  exist. On a failed run, preserve the signal log, ledger extract and
  pin-gate report, mark the affected criterion FAIL or BLOCKED, and
  do not issue a scored verdict from an incomplete or pin-open run.

# BLOCKED_SOURCE register — the research's own P-register for this
# candidate (Round 13 v2, candidate 3, pins P25-P39), carried
# verbatim. An unresolved blocking pin (P25, P27, P28) prevents any
# scored forward-test verdict; other unresolved pins prevent a PASS
# for the acceptance criterion they touch.
blocked_source_register:
  - "P25 — Donchian Channels period / lookback (never stated in speech or on screen). TO_BE_PINNED. BLOCKING. The commonly used 20-period default must NOT be substituted."
  - "P26 — Middle band: role in entry, exit, or neither. TO_BE_PINNED."
  - "P27 — 'Upper band makes an upward move': definition (band value rises vs prior candle? new high? on close?), and entry price (close, next open, or break). TO_BE_PINNED. BLOCKING."
  - "P28 — 'Recently moved down' (lower band): lookback window in candles. TO_BE_PINNED. BLOCKING."
  - "P29 — 200 EMA timeframe for the trend filter. TO_BE_PINNED. (Do not assume it is the 30-minute trade chart.)"
  - "P30 — Short entry: 'at the closing of …' — closing of what (which candle / which event)? Transcript truncated at 4:20. TO_BE_PINNED."
  - "P31 — Stop buffer: how far beyond the opposite band, if at all, and is the stop moved as the band moves? TO_BE_PINNED."
  - "P32 — Good/bad market classification: threshold for 'clearly staying above the 9 EMA', definition of ranging/slow, and the calendar dates of the good and bad segments. TO_BE_PINNED. (Classification is a source test-segment label, not an entry rule.)"
  - "P33 — Short side: is short trading allowed in a Stratex demo, given the video's 200 trades were long-only? TO_BE_PINNED."
  - "P34 — Risk per trade in live terms: position-sizing formula that turns a varying band-distance stop into the test's fixed $100 loss, and whether risk is 1% of starting balance or of current balance. TO_BE_PINNED in the source; at house level the demo forward test applies the house risk parameters (0.1% per trade, 2% heat cap, 5% DD kill, 3% daily breaker, 3x leverage), which are house parameters, not source rules, and not the source test's fixed $100 stake."
  - "P35 — Crypto adaptation: which crypto instrument, which timeframe, and how the daily 9-EMA market classification maps to crypto. TO_BE_PINNED (house decision; demo instruments only; the 30-minute trade timeframe is the one timeframe the source states for its test)."
  - "P36 — TR Score rubric: definition and weighting of Win Rate, Easy To Use, Reliability, Consistency and Quality, and the Mostly Good total (38 on screen) vs 'ranked third from the top'. The bad-market Win Rate score 3/10 is derived (16 - 7 - 3 - 3 - 0), not directly spoken. TO_BE_PINNED. TR Scores are the presenter's subjective scores, never measured performance."
  - "P37 — Bad-market loss % as spoken: the transcript at 7:50-7:59 does not clearly give the loss %; -25% is derived from 30 x $150 - 70 x $100 = -$2,500 on $10,000. Confirm the spoken figure. TO_BE_PINNED."
  - "P38 — Final streaks: max loss streak in the good test, and final max win / loss streaks in the bad test (only 7 in a row won in the good test and 5 in a row won in the bad test are stated). TO_BE_PINNED."
  - "P39 — Donchian indicator source / settings as used on TradingView in the video (no settings dialog is shown). TO_BE_PINNED."

# Acceptance criteria — built from the source rules (research v2,
# candidate 3, sections C1-C4 and C11).
acceptance_criteria:
  - ac_id: TASK-STRAT-IMPL-DONCHIAN-001-AC-01
    description: >-
      Channel computation uses only the pin-resolved period — no default is substituted.
    given: >-
      A recorded demo candle series and a pin configuration in which P25 is either resolved (a stated period) or unresolved.
    when: >-
      The module is configured and started in demo mode.
    then: >-
      With P25 resolved, upper, middle and lower band values match hand-computed values for the resolved period at every candle; with P25 unresolved, the module computes no signals and reports NO_PERIOD_PINNED.
    measurable_assertion: >-
      100% of compared candles match hand-computed bands for the resolved period; a configuration and code search finds zero occurrences of a hard-coded or default channel period (including 20) outside the pin configuration; unresolved-P25 start produces zero signals and the NO_PERIOD_PINNED state.
    evidence_to_capture:
      - Band comparison table, pin configuration dump and default-period search output.
    failure_condition: >-
      Any band mismatch, any default period in code or configuration, or any signal computed with P25 unresolved, is FAIL.
  - ac_id: TASK-STRAT-IMPL-DONCHIAN-001-AC-02
    description: >-
      Entry signals match the source's band-move and pullback rules on replay.
    given: >-
      Recorded 30-minute demo candle series hand-labelled for: price above/below the 200 EMA (at the resolved P29 timeframe), upper-band flat-then-upward moves (per the resolved P27 definition), and lower-band downward moves inside the resolved P28 window.
    when: >-
      The module replays the series in demo mode.
    then: >-
      A long signal is generated exactly where the trend filter passes, the upper band makes its upward move, and the lower band has recently moved down; no signal where both bands only moved up (no pullback); the mirror sequence produces short signals in the downtrend fixture (unscored until P33 resolves).
    measurable_assertion: >-
      Signal log matches the hand-labelled table candle-for-candle: zero missed signals, zero extra signals, zero signals in the both-bands-rising fixture segment.
    evidence_to_capture:
      - Signal log, hand-labelled condition table and replay run manifest.
    failure_condition: >-
      Any missed or extra signal is FAIL. If the pin configuration for P27, P28 or P29 is absent, the criterion is BLOCKED, not passed.
  - ac_id: TASK-STRAT-IMPL-DONCHIAN-001-AC-03
    description: >-
      Stop, target and house risk parameters are enforced on every simulated position.
    given: >-
      The module running in demo mode with the resolved P31 stop configuration and the house risk parameters configured.
    when: >-
      A signal opens a shadow/paper position.
    then: >-
      For a long, the stop is placed below the lower band (above the upper band for a short) per the resolved P31 buffer, the target is set at 1.5 times the stop distance per the source, position size follows the 0.1%-per-trade house parameter (not the source test's fixed $100 stake), and the 2% heat cap, 5% DD kill, 3% daily breaker and 3x leverage limits are enforced by the risk layer.
    measurable_assertion: >-
      For 100% of simulated positions in the test run: recorded target distance equals 1.5 x recorded stop distance within rounding; stop sits at or beyond the opposite band per the resolved P31; recorded size equals the house-parameter size; zero positions opened while a heat, drawdown or daily-breaker limit is breached.
    evidence_to_capture:
      - Position log with entry/stop/target/size per position and the risk-layer enforcement log.
    failure_condition: >-
      Any position with a target other than 1.5x the stop distance, a stop inside the opposite band, a size off the house parameters, or an opening during a breached limit, is FAIL. Absent a resolved P31, this criterion is BLOCKED.
  - ac_id: TASK-STRAT-IMPL-DONCHIAN-001-AC-04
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
  - ac_id: TASK-STRAT-IMPL-DONCHIAN-001-AC-05
    description: >-
      Pin gate: no scored verdict while blocking pins are open, and no source figure presented as performance.
    given: >-
      A completed forward-test window and the pin-gate report.
    when: >-
      The run report is generated.
    then: >-
      If any of P25, P27 or P28 is unresolved, the report is labelled UNSCORED — PINS OPEN and contains no strategy verdict; short-side results are labelled UNSCORED while P33 is unresolved; in all cases the report contains no win rate, profit figure, TR Score or performance claim sourced from the video, and no statement that the strategy is profitable or proven.
    measurable_assertion: >-
      Report header shows the P25-P39 status table; scored verdict field is absent or UNSCORED while a blocking pin is open; zero occurrences of a profitability or proven claim, and zero presentations of the source's 60% / 30% win rates, +50% figure or TR Scores as expected or measured performance of this implementation.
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
  - id: ROUND13-PIN-RESOLUTION-DONCHIAN
    owning_lane: STRATEX
    service_resource: Recorded house decision on pins P25, P27, P28 (and P29, P31, P33, P35 for scored runs)
    required_state: RECORDED_DECISION
    exact_prerequisite: A recorded house decision resolving the blocking pins; until P25 is resolved the module computes no signals at all, and until P27/P28 are resolved it runs in signal-logging (unscored) mode only.
    independence: Fixture and replay scaffolding can be built before the decision; no signal computation or scored verdict waits on anything else.
dependency_status: >-
  BLOCKED_PENDING_PIN_RESOLUTION for scored verdicts (P25, P27, P28
  blocking, per research v2 candidate 3 C12); signal computation
  itself is blocked until P25 resolves, because the source states no
  period and no default may be substituted. The source's determinism
  rank for this candidate is 2 of 3; it is not implementable as-is
  per the research (C11). Not a duplicate of
  TASK-B-STRATEX-TURTLE-DONCHIAN: that record is the Turtle
  band-breakout baseline; this record implements the Round 13
  band-move momentum-shift rules with the pullback condition.

# Live-proof route: demo forward test — signal generation on demo
# data, shadow/paper fills read back from the daemon ledger, no live
# orders (13 TASK-STANDARD-v1 keys).
live_proof_route:
  proof_route_id: TASK-STRAT-IMPL-DONCHIAN-001
  proof_mode: SANDBOX_LIVE
  target_server: Stratex-Server
  target_service: >-
    Stratex daemon — Donchian band-move strategy module (demo mode),
    Binance demo-fapi market data, daemon fill ledger.
  target_environment: >-
    Stratex-Server live-service runtime in DEMO mode only
    (demo-fapi). No live venue credentials are used by this module;
    the module has no live-order path.
  entrypoint: >-
    Enable the Donchian module in the daemon's demo configuration
    with the resolved pin configuration; replay fixtures first
    (AC-01, AC-02), then run the forward-test window on 30-minute
    demo candles and read the fills back from the daemon ledger.
  trigger: >-
    A recorded forward-test window over demo data after replay
    fixtures pass, or a pin-resolution decision enabling a scored run.
  input_fixture: >-
    Recorded demo candle fixtures with hand-computed channel bands
    and condition tables; the recorded pin configuration (P25-P39
    status); house risk parameter set (0.1% per trade, 2% heat, 5%
    DD kill, 3% daily breaker, 3x leverage).
  expected_observable_result: >-
    Signals exactly where the source's trend-filter, band-move and
    pullback conditions jointly hold; shadow/paper fills in the
    daemon ledger reconciling 1:1 with the module log; stops beyond
    the opposite band and targets at 1.5x the stop distance on every
    simulated position; zero live orders; zero signals computed while
    P25 is unresolved; report labelled UNSCORED — PINS OPEN while any
    blocking pin is unresolved.
  verification_method: >-
    Candle-by-candle comparison of module band values and signals
    against hand-computed tables (AC-01, AC-02); per-position
    stop/target/size audit against the source rule and house
    parameters (AC-03); ledger read-back reconciliation and
    live-path inspection (AC-04); pin-gate and claim-language check
    on the report (AC-05).
  evidence_destination: >-
    TASK-STRAT-IMPL-DONCHIAN-001 execution evidence bundle: run
    manifest (module version, pin configuration, data window),
    band comparison table, signal log, position log, ledger extract
    with reconciliation report, risk-enforcement log, and the
    pin-gate report.
  safety_constraints: >-
    Stratex-Server only. Demo-fapi data only. No live orders, no
    live positions, no live-venue credentials. House risk parameters
    govern every simulated position. No channel period other than
    the recorded P25 resolution may be used. No source figure may be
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

End of TASK-STRAT-IMPL-DONCHIAN-001 record.
