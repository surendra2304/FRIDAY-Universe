- browser: cloud
- declared sites:
  - chatgpt.com
- environment: Environment 1, the cloud browser environment this run used
- receipts:
  - None
- report:
  - status: completed
  - summary: Done. In the same ChatGPT conversation "Crypto Strategy Research" (https://chatgpt.com/c/6b126648-6380-83e8-9e16-8877ccf9f9d9), with Thinking mode ON, I sent the update brief as ONE message. ChatGPT applied both changes and returned a complete reply. Summary of the outcome:
    
    - TASK C (Double VWAP) is now CLOSED_DROPPED, superseding RESEARCH_ONLY: ranked last of six in the merged ranking — sole source a 59-second Short, zero backtest, and 15-minute taker fees estimated at ~0.2R per trade. The closed record keeps all nine research questions (CQ-01–CQ-09) on file and sets five reopening requirements (RR-01–RR-05): a full-length source, a complete deterministic ruleset, a reproducible backtest, demonstrated cost viability, and formal reopening authorization.
    - TASK B0 is added ahead of TASK B as a new P0 IMPLEMENTATION task: a HOUSE-SPEC Modified Close-Only Donchian pipeline smoke test on 1H (channel from closes only, shifted t-1; NO SMA filter, labelled mechanically redundant; exchange-side 2×ATR stop; long and short mirrored; entries through TASK A with the standing limits), sized at 8 worker-hours, with the purpose of proving the execution pipeline with live demo fills within days.
    - TASK B (Turtle house variant) and TASK D (Bollinger + RSI, RESEARCH_ONLY) stand as revised. Execution order is now TASK A → TASK B0 → TASK B; TASK D remains research-only and does not block TASK B; TASK C blocks nothing.
    - One source gate ChatGPT flagged explicitly: the B0 channel lookback N and the ATR period/smoothing were not specified in the update, so both are BLOCKED_SOURCE in the record — the team must get those values from the merged ranking's approved configuration rather than invent them.
    
    The TASK C closure record and the TASK B0 record are carried VERBATIM below in a single report (the reply is under the 50–70KB chunk threshold, so no chunking was needed). TASK B and TASK D records are not repeated here, since the update left them unchanged and they were carried verbatim in the previous report.
    
    --- VERBATIM CHATGPT REPLY BEGINS ---
    
    Update applied to the task plan:
    
    Task | Status | Decision
    TASK A | IMPLEMENTATION | Shared risk engine; unchanged
    TASK B0 | IMPLEMENTATION | New 1H pipeline smoke test; precedes TASK B
    TASK B | IMPLEMENTATION | Turtle house variant; unchanged
    TASK C | CLOSED_DROPPED | Removed from active development; research retained
    TASK D | RESEARCH_ONLY | Bollinger + RSI; unchanged
    
    Execution order: TASK A → TASK B0 → TASK B. TASK D remains research-only. TASK C cannot consume implementation capacity unless formally reopened.
    
    The 15-minute VWAP fee assessment and six-strategy ranking below are recorded as findings from your merged review, not independently recalculated figures.
    
    STRATEX — TASK B0 ADDITION AND TASK C CLOSURE RECORD
    
    Revision: 05 December 2026
    Scope: Add TASK B0 before TASK B; close and drop TASK C; preserve existing TASK B and TASK D specifications.
    
    Environment: Binance USDⓈ-M Futures Demo (demo-fapi).
    
    Target host: Stratex-Server.
    
    Shared dependency: TASK A — Central Risk Engine.
    
    TASK B0 — MODIFIED CLOSE-ONLY DONCHIAN PIPELINE SMOKE TEST
    1. Task metadata
    
    Task ID: TASK-B0-STRATEX-CLOSE-ONLY-DONCHIAN-SMOKE
    
    Task name: Modified Close-Only Donchian 1H pipeline smoke test.
    
    Status: IMPLEMENTATION
    
    Classification: HOUSE SPECIFICATION — NOT ATTRIBUTED TO ANY YOUTUBE VIDEO.
    
    Priority: P0 — Execute after TASK A and before TASK B.
    
    Instruments: BTCUSDT and ETHUSDT, inherited from TASK B.
    
    Timeframe: 1H.
    
    Execution environment: Binance USDⓈ-M Futures Demo (demo-fapi) only.
    
    1.1 Claim
    
    When the Stratex daemon evaluates BTCUSDT and ETHUSDT completed 1H candles using the Modified Close-Only Donchian house specification, the module must generate deterministic mirrored long and short entry signals from the preceding shifted close-only channel, attach an exchange-side 2xATR protective stop, and route every entry through TASK A, producing actual Binance Demo fills and confirmed protective orders while satisfying 0.1% per-trade risk, 2% portfolio heat, 3% daily-loss protection, isolated margin and maximum 3x leverage, without SMA filtering, martingale, averaging down or mainnet execution.
    
    1.2 Problem statement
    
    Before implementing the complete Turtle house variant and more complex strategy modules, Stratex needs a minimal, mechanical strategy that proves the execution pipeline works end to end.
    
    The smoke test must demonstrate observable exchange behaviour, not merely signal generation.
    
    It must verify:
    
    Completed-candle signal generation.
    
    Correct shifted close-only Donchian calculations.
    
    Long and short order execution.
    
    Central risk-engine authorization.
    
    Position sizing from stop distance.
    
    Isolated-margin configuration.
    
    Maximum 3x leverage enforcement.
    
    Exchange-side protective-stop placement and confirmation.
    
    Portfolio heat rejection.
    
    Daily-loss circuit-breaker behaviour.
    
    Correct exchange fill and position reconciliation.
    
    This is intentionally a HOUSE SPECIFICATION. It is not a reproduction of the Turtle video or any other video strategy.
    
    1.3 Source and specification classification
    
    HOUSE SPECIFICATION — MODIFIED CLOSE-ONLY DONCHIAN
    
    Component | Approved specification
    Timeframe | 1H
    Channel source | Closing prices only
    Channel positioning | Shifted t-1
    Entry | Completed close beyond previous close-only channel
    Direction | Long and short, mirrored
    SMA filter | Excluded
    Stop | Exchange-side 2xATR
    Risk authority | TASK A
    Execution | Binance Futures Demo
    Main purpose | Prove order and risk pipeline
    
    The specification is owned by Stratex. It must not be described as a video-derived or classic Turtle implementation.
    
    2. Scope in
    
    BTCUSDT and ETHUSDT.
    
    1H completed-candle processing.
    
    Close-only Donchian upper and lower channels.
    
    Channel shifted by one completed candle.
    
    Long and short mirrored signals.
    
    No SMA filter.
    
    Exchange-side protective stop at 2xATR.
    
    TASK A mandatory entry authorization.
    
    0.1% per-trade risk.
    
    2% maximum portfolio heat.
    
    3% daily-loss circuit-breaker.
    
    Maximum 3x leverage.
    
    Isolated margin.
    
    Actual Binance Demo entry fills.
    
    Protective-stop acknowledgements.
    
    Demo position and order reconciliation.
    
    Controlled heat-cap rejection testing.
    
    Controlled daily-loss circuit-breaker testing.
    
    Explicit distinction between actual market signals and injected test signals.
    
    3. Scope out
    
    Mainnet execution.
    
    Strategy profitability claims.
    
    Turtle System 1 or System 2 reproduction.
    
    SMA filtering.
    
    Additional indicators.
    
    Pyramiding.
    
    Martingale.
    
    Grid doubling.
    
    Averaging down.
    
    Additional instruments or timeframes.
    
    Strategy optimization.
    
    Unverified fees or slippage assumptions.
    
    4. Conventions pinned
    B0-01 — Close-only Donchian channel
    
    HOUSE CONVENTION
    
    Use closing prices only, never candle highs or lows.
    
    For evaluated candle t:
    
    upper_t = max(close[t-N], ..., close[t-1])
    
    lower_t = min(close[t-N], ..., close[t-1])
    
    The channel uses the preceding N completed candles and is shifted by one candle relative to the current evaluation candle.
    
    The current candle's close must not be included in its own reference channel.
    
    BLOCKED_SOURCE: The numerical channel lookback N was not supplied in this update. It must be obtained from the approved merged-strategy specification or explicitly approved as a Stratex house parameter. No lookback number may be invented.
    
    B0-02 — Entry trigger
    
    HOUSE CONVENTION
    
    Only completed 1H candles can generate entries.
    
    Long:
    
    current_completed_close > upper_t
    
    Short:
    
    current_completed_close < lower_t
    
    A boundary touch without a closing breakout does not generate an entry.
    
    The same candle cannot generate an entry using its incomplete close.
    
    Orders are submitted only after candle completion and successful TASK A authorization.
    
    B0-03 — SMA filter
    
    HOUSE CONVENTION
    
    NO SMA FILTER.
    
    The merged strategy specification excludes the SMA filter because it is treated as mechanically redundant for this selected smoke-test design.
    
    No SMA condition may block or authorize an entry.
    
    This is an explicit omission, not an undocumented default.
    
    B0-04 — Exchange-side protective stop
    
    HOUSE CONVENTION
    
    The initial protective stop is placed through an exchange-side protective-stop order using exactly 2xATR.
    
    Long:
    
    stop_price = entry_price - 2 × ATR
    
    Short:
    
    stop_price = entry_price + 2 × ATR
    
    The ATR must be calculated from the approved 1H candle series.
    
    The stop must be confirmed by the exchange before the position can be treated as protected.
    
    If the stop is rejected, missing or unconfirmed:
    
    Prevent new entries.
    
    Initiate the approved reduce-only close for unprotected exposure.
    
    Record the failure and exchange response.
    
    Do not report the position as protected.
    
    BLOCKED_SOURCE: ATR period, smoothing method, initialization convention, price trigger basis, stop-order type and exact exchange acknowledgement semantics require approval from the strategy configuration and current Binance documentation. The 2x multiplier is fixed.
    
    B0-05 — Mirrored long and short logic
    
    HOUSE CONVENTION
    
    Long and short entries use the same absolute channel logic with reversed direction.
    
    The same channel lookback, candle-completion rule, TASK A authorization and stop multiplier apply to both.
    
    No direction-specific SMA or discretionary filter may be introduced.
    
    B0-06 — Shared risk engine
    
    All entries must pass through TASK A.
    
    Mandatory restrictions:
    
    Control | Limit
    Risk per trade | 0.1%
    Maximum portfolio heat | 2%
    Daily loss breaker | 3%
    Maximum leverage | 3x
    Margin | Isolated
    Stop protection | Exchange-confirmed
    Martingale | Prohibited
    Averaging down | Prohibited
    
    Position quantity is derived from stop distance under TASK A's approved risk-equity and instrument-conversion definitions.
    
    B0-07 — Controlled smoke-test signals
    
    HOUSE CONVENTION
    
    If ordinary completed-candle signals do not produce both directions within the approved short forward-testing window, controlled test-only signal injection may be used.
    
    Injected signals must:
    
    Be explicitly marked synthetic.
    
    Enter through the same strategy-to-TASK A authorization interface.
    
    Use the same order-execution path as ordinary signals.
    
    Operate on Binance Demo only.
    
    Be distinguishable from natural market-generated signals in all logs.
    
    A synthetic signal may prove execution plumbing. It does not demonstrate a profitable strategy or validate the predictive value of Donchian signals.
    
    B0-08 — Smoke-test position containment
    
    HOUSE CONVENTION
    
    The smoke test uses one active position per instrument at a time.
    
    No pyramiding, martingale, averaging down or duplicate entry may be used to manufacture a pipeline test.
    
    The next directional test begins only after the previous position has been closed and its exchange state reconciled.
    
    5. Acceptance criteria
    AC-B0-1 — Deterministic close-only shifted channel
    
    Given completed 1H Binance candles for BTCUSDT or ETHUSDT,
    
    When the channel is calculated,
    
    Then the upper and lower boundaries must use only the preceding N completed closes, shifted t-1.
    
    Measurable assertion:
    
    Current candle close is excluded from its own reference channel.
    
    Highs and lows are never used as channel inputs.
    
    Identical input candles and configuration produce identical channel values.
    
    Incomplete candles cannot generate a strategy decision.
    
    Evidence to capture:
    
    Completed OHLCV fixture.
    
    Extracted closing-price sequence.
    
    Previous-N-bar channel values.
    
    Current candle timestamp.
    
    Calculation output and reproducibility test.
    
    Failure condition:
    
    The current candle contaminates its own channel, candle highs/lows are used, the shift is missing or calculations cannot be reproduced.
    
    BLOCKED_SOURCE: Numerical N must be approved before signal generation is enabled.
    
    AC-B0-2 — Mirrored long/short signals and no SMA filter
    
    Given an eligible shifted channel and completed 1H candle,
    
    When the close breaches the upper or lower channel,
    
    Then the module must generate the corresponding long or short intent using the pinned close-only conditions, without SMA filtering.
    
    Measurable assertion:
    
    Close above upper channel produces long intent.
    
    Close below lower channel produces short intent.
    
    Touches without close confirmation produce no entry.
    
    No SMA calculation or SMA condition influences entry eligibility.
    
    The same rules work in both directions.
    
    Evidence to capture:
    
    Long signal fixture.
    
    Short signal fixture.
    
    Boundary-touch rejection fixture.
    
    Non-breakout fixture.
    
    Signal event logs and configuration declaration.
    
    Failure condition:
    
    Wrong direction, intrabar-only signal, incomplete candle use, SMA filtering or asymmetric conditions.
    
    AC-B0-3 — Exchange-side 2xATR stop confirmation
    
    Given an authorized and filled Demo entry,
    
    When the protective stop is submitted,
    
    Then the long or short stop must be at the specified 2xATR distance and be confirmed by Binance Demo.
    
    Measurable assertion:
    
    Every open test position has a corresponding exchange-confirmed protective-stop record with the correct symbol, direction, position quantity and stop price.
    
    An unconfirmed protective stop triggers the TASK A protection-failure behaviour.
    
    Evidence to capture:
    
    Entry fill.
    
    ATR calculation and source values.
    
    Stop-price calculation.
    
    Stop submission record.
    
    Exchange acknowledgement.
    
    Position snapshot.
    
    Stop-rejection handling test.
    
    Failure condition:
    
    Missing stop, incorrect 2x multiplier, wrong direction, unconfirmed protection or acceptance of an unprotected position.
    
    BLOCKED_SOURCE: ATR period and smoothing, exchange trigger-price basis, stop type and acknowledgement contract must be approved before live Demo activation.
    
    AC-B0-4 — TASK A risk and isolated-margin integration
    
    Given a long or short strategy intent,
    
    When it reaches the order-execution layer,
    
    Then it must pass through TASK A and satisfy all standing restrictions.
    
    Measurable assertion:
    
    Planned stop risk is at or below 0.1%.
    
    Proposed portfolio heat does not exceed 2%.
    
    Leverage never exceeds 3x.
    
    Isolated margin is confirmed.
    
    Invalid stops are refused.
    
    No entry is submitted without risk authorization.
    
    Quantity is calculated from stop distance and verified instrument metadata.
    
    Evidence to capture:
    
    Risk budget.
    
    Entry/stop distance.
    
    Quantity calculation and exchange rounding.
    
    TASK A authorization identifier.
    
    Isolated-margin acknowledgement.
    
    Leverage confirmation.
    
    Position snapshot.
    
    Failure condition:
    
    Risk-engine bypass, oversizing, leverage above 3x, non-isolated margin, invalid quantity or missing stop.
    
    BLOCKED_SOURCE: The account-equity basis, contract multiplier, instrument precision and applicable order semantics must use approved TASK A and Binance sources.
    
    AC-B0-5 — Complete long and short Demo execution cycles
    
    Given TASK A has passed and the B0 source blockers affecting signal generation and stop placement have been resolved,
    
    When the smoke test runs through Binance Futures Demo,
    
    Then it must complete a controlled long execution cycle and a controlled short execution cycle.
    
    Each cycle must demonstrate:
    
    Authorized signal.
    
    TASK A risk decision.
    
    Submitted entry.
    
    Actual Demo exchange fill.
    
    Exchange-side 2xATR stop submission.
    
    Confirmed protective-stop acknowledgement.
    
    Controlled exit.
    
    Final exchange position reconciliation.
    
    If natural market conditions do not produce both directions within the approved short forward window, B0-07 test-only signal injection may be used.
    
    Measurable assertion:
    
    At least one actual entry fill and a reconciled closing fill are recorded for each direction, with corresponding confirmed protective-stop records.
    
    Natural and synthetic signals are reported separately.
    
    The objective is execution-pipeline proof within days, not weeks. The exact calendar deadline must be approved in the execution plan.
    
    Evidence to capture:
    
    Forward-window timestamps.
    
    Signal provenance.
    
    TASK A decision records.
    
    Masked exchange order requests and responses.
    
    Actual entry fills.
    
    Protective-stop acknowledgements.
    
    Closing fills.
    
    Final position snapshots.
    
    Failure condition:
    
    No actual Demo fills, missing stop acknowledgements, failed risk authorization, missing directional test evidence or unreconciled final position state.
    
    AC-B0-6 — Demonstrate portfolio heat and daily circuit-breaker behaviour
    
    Given the shared risk engine, a controlled Demo test position and explicitly injected test risk state,
    
    When the portfolio heat threshold and daily-loss threshold are exercised,
    
    Then the engine must demonstrate:
    
    Portfolio heat:
    
    Reject a proposed order that would exceed 2% portfolio heat.
    
    Daily loss:
    
    Activate at the 3% threshold.
    
    Cancel entry orders.
    
    Close open positions through reduce-only requests.
    
    Reject new entries.
    
    Preserve the halt across UTC rollover.
    
    Require explicit re-arm.
    
    The test harness may inject threshold state so that the account does not need to incur an actual 3% loss to demonstrate breaker behaviour.
    
    Measurable assertion:
    
    The heat-limit test produces an explicit refusal. The daily-loss test produces the halt transition, cancellation acknowledgements, reduce-only closing evidence, persistent disabled state and explicit re-arm record.
    
    No real account loss of 3% is required to test the circuit-breaker.
    
    Evidence to capture:
    
    Initial Demo state.
    
    Injected state manifest, clearly marked synthetic.
    
    Heat calculation and refusal.
    
    Daily-loss trigger.
    
    Cancellation records.
    
    Reduce-only closing orders/fills.
    
    Post-close position snapshot.
    
    UTC rollover test.
    
    Explicit re-arm and subsequent authorization result.
    
    Failure condition:
    
    Heat above 2% is accepted, a real position remains exposed after the required close operation, entries continue after the daily breaker, the halt disappears at rollover or re-arm is bypassed.
    
    6. Sizing
    
    Estimate: 8 worker-hours maximum.
    
    Includes:
    
    Close-only shifted Donchian calculation.
    
    Long/short mirrored signal generation.
    
    Removal of SMA logic.
    
    Exchange-side 2xATR stop integration.
    
    TASK A authorization integration.
    
    Demo order and fill reconciliation.
    
    Isolated-margin verification.
    
    Controlled heat-cap test.
    
    Controlled daily circuit-breaker proof.
    
    Evidence collection.
    
    The estimate assumes that TASK A and the Binance Demo adapter already exist and are operational.
    
    Missing infrastructure or unresolved source parameters must be recorded separately rather than hidden inside this estimate.
    
    7. Target host
    
    Target host: Stratex-Server.
    
    The module runs inside the Stratex daemon.
    
    All trading entries must use TASK A's central risk authorization and existing Binance Demo execution adapter.
    
    The actual deployed service identity must be verified against the deployment inventory.
    
    8. Live proof route
    
    Binance 1H market data → Modified Close-Only Donchian module → completed-candle signal → TASK A central risk engine → Stratex execution on Stratex-Server → demo-fapi → Binance USDⓈ-M Futures Demo
    
    Required proof:
    
    Actual long Demo fill.
    
    Actual short Demo fill.
    
    Exchange-confirmed 2xATR protective stops.
    
    Isolated-margin confirmation.
    
    Risk sizing and leverage verification.
    
    Heat-cap refusal.
    
    Daily-loss circuit-breaker exercise.
    
    Reduce-only close evidence.
    
    Explicit re-arm evidence.
    
    Final position reconciliation.
    
    Controlled signal injection is allowed only through the Demo test path and must be labelled synthetic.
    
    No mainnet endpoint or live-money execution is permitted.
    
    9. Five-piece evidence contract
    
    Implementation identity: Commit/build identity, deployed module identity, frozen house configuration, channel lookback approval and deployment target verification.
    
    Deterministic strategy evidence: Close-only shifted channel fixtures, long/short signal fixtures, boundary rejection, SMA-absence verification and stop calculations.
    
    Risk-engine evidence: TASK A decision IDs, 0.1% sizing calculations, portfolio heat refusal, isolated-margin acknowledgement, 3x leverage check and daily circuit-breaker results.
    
    Live Demo execution evidence: Signal provenance, actual long/short exchange fills, stop acknowledgements, exit fills, order identifiers and reconciled position snapshots.
    
    Acceptance/blocker record: AC-B0-1–AC-B0-6 matrix, outstanding BLOCKED_SOURCE register, synthetic-test declarations and authorized sign-off.
    
    TASK C — DOUBLE VWAP RETEST: CLOSED / DROPPED RECORD
    1. Task metadata
    
    Task ID: TASK-C-STRATEX-DOUBLE-VWAP
    
    Task name: Double VWAP breakout/retest strategy.
    
    Status: CLOSED_DROPPED
    
    Disposition: DROP — removed from active strategy implementation and research queues.
    
    Previous status: RESEARCH_ONLY.
    
    Ranking source: Merged six-strategy ranking supplied for the Stratex strategy-selection review.
    
    Original research video:
    
    https://www.youtube.com/watch?v=f6c952CZ2DI
    
    2. Closure decision
    
    TASK C is formally dropped.
    
    It is not waiting for engineering implementation and must not consume active implementation capacity.
    
    Its research work, source notes and unresolved research questions remain preserved inside this closed record.
    
    The task may only return to consideration through the explicit reopening conditions documented below.
    
    3. Ranking reasoning
    
    The merged six-strategy ranking placed Double VWAP last of the six strategies.
    
    The principal reasons are:
    
    CR-01 — Insufficient primary source
    
    The sole identified source was a 59-second YouTube Short.
    
    The material is not a full-length strategy tutorial and does not supply a complete deterministic trading specification.
    
    CR-02 — No backtest evidence
    
    The source provides no strategy backtest.
    
    There is no verified trade ledger, historical performance record, cost-adjusted expectancy or out-of-sample evidence establishing a repeatable edge.
    
    CR-03 — High short-timeframe execution-cost burden
    
    The merged ranking estimates that 15-minute taker fees consume approximately 0.2R per trade.
    
    This is a material cost burden relative to the intended trade-risk/reward structure.
    
    The strategy would need compelling independently reproducible evidence of gross edge to justify further engineering and execution complexity.
    
    CR-04 — Missing deterministic state machine
    
    The source does not establish the complete rules required for reliable automation, including:
    
    VWAP session anchor and daily reset.
    
    Decisive-break definition.
    
    Retest validity period.
    
    Retest expiry.
    
    Invalidation.
    
    Confirmation rules.
    
    Protective-stop calculation.
    
    Partial-exit percentage.
    
    Full exit behaviour.
    
    Long-side implementation.
    
    The previously proposed long setups, hammer confirmation, five-bar swing stop and partial exit at 1R with breakeven movement were not established by the video.
    
    They must not be represented as source-derived facts.
    
    CR-05 — Opportunity cost
    
    The strategy ranked last in the merged comparison and does not currently justify allocating engineering, backtesting or Demo execution capacity ahead of better-supported candidates.
    
    Final ranking decision: DROP.
    
    No implementation task is authorized.
    
    4. Previously identified research questions — retained on file
    
    The following research questions are deliberately preserved. They are historical research work, not active execution instructions.
    
    CQ-01 — VWAP session anchor and reset
    
    What session reset should be used for a 24/7 cryptocurrency market?
    
    Candidate to investigate:
    
    00:00 UTC daily VWAP reset
    
    This is a proposed Stratex research convention, not a verified video setting.
    
    The research must determine:
    
    Whether both VWAP lines reset at the same daily boundary.
    
    Which price source each line uses.
    
    Whether the strategy requires High/Low source VWAPs or different inputs.
    
    Which Binance volume field is appropriate.
    
    How missing or incomplete volume observations are handled.
    
    CQ-02 — Decisive-break definition
    
    What exact event establishes a decisive VWAP breakout?
    
    The research must settle:
    
    Candle close versus intrabar touch.
    
    Required close distance from the VWAP boundary.
    
    Whether a candle buffer is necessary.
    
    Whether consecutive closing candles are required.
    
    Whether the breakout can occur during an existing position.
    
    Which candle becomes the reference for the subsequent retest.
    
    No arbitrary buffer or confirmation count may be invented.
    
    CQ-03 — Retest expiry in bars
    
    How long after the initial breakout can a retest remain valid?
    
    The final candidate specification must state:
    
    An exact maximum number of completed bars.
    
    What happens when expiry is exceeded.
    
    Whether a fresh breakout resets the retest window.
    
    Whether multiple retests are permitted.
    
    CQ-04 — Retest confirmation
    
    What exact price/candle condition confirms the retest?
    
    The research must identify whether the original short setup uses:
    
    Rejection at a VWAP boundary.
    
    A completed bearish candle.
    
    A specific candle structure.
    
    A subsequent close below a reference level.
    
    No hammer or bullish-long confirmation may be introduced as a claimed video rule.
    
    Any proposed candlestick rule must be stated as a new Stratex convention and independently validated.
    
    CQ-05 — Invalidation rule
    
    When does a previously valid breakout/retest setup stop being valid?
    
    Possible cases requiring explicit research:
    
    Close back above the relevant band.
    
    Close above the breakout reference high.
    
    Retest expiry.
    
    Opposite-side breakout.
    
    A new VWAP session.
    
    Other verified invalidation behaviour.
    
    The final design must select objective conditions rather than relying on phrases such as failed retest or weak rejection.
    
    CQ-06 — Stop placement
    
    What determines the initial short protective stop?
    
    The former five-bar swing rule is not verified.
    
    The research must establish:
    
    Whether the stop references the breakout candle.
    
    Whether it references the retest candle.
    
    Whether it references a local swing high.
    
    Whether any buffer is needed.
    
    How the stop remains compatible with TASK A's 0.1% risk sizing.
    
    The final stop formula must be mathematically deterministic.
    
    CQ-07 — Meaning of the 1:1 and 1:2 references
    
    How should the presenter's 1:1 and 1:2 references translate into position management?
    
    These references do not establish:
    
    A partial-exit percentage.
    
    Full closure at 1R.
    
    Stop movement to breakeven.
    
    Remaining-position management at 2R.
    
    Research must distinguish a target demonstration from an actual two-stage exit procedure.
    
    If partial profit-taking is proposed, its percentage must be explicitly approved as a Stratex house convention and tested.
    
    CQ-08 — Short-only versus long/short expansion
    
    Should the first approved implementation remain short-only, as shown in the source, or should a separately researched long-side strategy be developed?
    
    A long-side module cannot be added through mechanical mirroring alone without validating the assumption.
    
    CQ-09 — Historical evidence
    
    Does the resulting deterministic short-side strategy exhibit a repeatable cost-adjusted edge on Binance crypto futures data?
    
    Research requirements:
    
    Binance historical market data.
    
    Documented symbols and timeframe.
    
    Defined historical and out-of-sample periods.
    
    Full trade ledger.
    
    Taker/maker fee treatment.
    
    Spread and slippage treatment.
    
    Funding treatment.
    
    Performance after all applicable transaction costs.
    
    Reproducible calculations.
    
    No profitability claim may be derived from the 59-second video.
    
    5. Reopening requirements
    
    TASK C must remain CLOSED_DROPPED unless new evidence is submitted and formally reviewed.
    
    All the following are required to request reopening.
    
    RR-01 — Full-length primary source
    
    Provide a full-length source explaining the complete strategy.
    
    The sole 59-second Short is insufficient.
    
    RR-02 — Complete deterministic ruleset
    
    The new source must establish, or support an independently approved convention for:
    
    VWAP lines and source prices.
    
    Volume input.
    
    Session anchor and reset.
    
    Decisive breakout.
    
    Retest confirmation.
    
    Retest expiry in bars.
    
    Invalidation.
    
    Entry timing.
    
    Stop placement.
    
    Target calculations.
    
    Partial-exit percentage, if applicable.
    
    Breakeven behaviour, if applicable.
    
    Final position exit.
    
    Short-only or long/short scope.
    
    Duplicate signals and position rules.
    
    Every condition must be objectively codable.
    
    RR-03 — Actual backtest evidence
    
    Provide a reproducible backtest, not screenshots or isolated examples.
    
    It must include:
    
    Historical Binance data provenance.
    
    Symbols and timeframe.
    
    Date range.
    
    Trade-by-trade entry and exit records.
    
    Full position-management records.
    
    Taker/maker fee assumptions.
    
    Spread and slippage.
    
    Funding.
    
    Net expectancy after all applicable costs.
    
    Out-of-sample evaluation.
    
    Reproducible calculation methodology.
    
    RR-04 — Demonstrated cost viability
    
    The reported 15-minute taker-fee burden of approximately 0.2R per trade must be addressed explicitly.
    
    The reopening package must establish whether a repeatable edge remains after transaction costs under realistic execution assumptions.
    
    A gross-profit backtest or zero-cost simulation is insufficient.
    
    RR-05 — Formal reopening authorization
    
    A new review must evaluate the full-length source, deterministic ruleset and backtest.
    
    Only an explicit approval can change the status from CLOSED_DROPPED to a new research or implementation task.
    
    Reopening is not automatic when new material is discovered.
    
    6. Closure evidence contract
    
    Closure identity: Task ID, prior status, new CLOSED_DROPPED status and ranking decision.
    
    Ranking evidence: Six-strategy placement, sole-source limitation, absent backtest and estimated 15-minute taker-fee burden of approximately 0.2R per trade.
    
    Preserved research: CQ-01 through CQ-09 retained in full.
    
    Reopening specification: Full-length source, complete deterministic ruleset and reproducible cost-adjusted backtest requirements.
    
    Disposition record: No active implementation authorization, no Demo entry permission, no current engineering allocation and the required formal reopening decision.
    
    7. Final disposition
    
    CLOSED_DROPPED.
    
    TASK C is removed from the active Stratex engineering pipeline.
    
    The research is retained for historical traceability and possible future reconsideration only if the reopening evidence requirements are satisfied.
    
    No Demo trading is authorized under TASK C.
    
    UPDATED STRATEX TASK ORDER
    Order | Task | Status | Decision
    1 | TASK A — Shared Central Risk Engine | IMPLEMENTATION prerequisite | Unchanged
    2 | TASK B0 — Close-Only Donchian Smoke Test | IMPLEMENTATION | New priority
    3 | TASK B — Turtle System-1-channel house variant | IMPLEMENTATION | Unchanged from revised specification
    4 | TASK C — Double VWAP | CLOSED_DROPPED | Retain research archive; no active work
    5 | TASK D — Bollinger + RSI | RESEARCH_ONLY | Unchanged from revised specification
    
    Execution dependency:
    
    TASK A → TASK B0 → TASK B
    
    TASK D remains research-only and does not block TASK B.
    
    TASK C is closed and does not block any active task.
    
    Global trading restrictions remain unchanged:
    
    0.1% risk per trade.
    
    2% maximum portfolio heat.
    
    3% daily-loss circuit-breaker.
    
    Maximum 3x leverage.
    
    Isolated margin.
    
    Exchange-confirmed protective stops.
    
    No martingale.
    
    No averaging down.
    
    Binance Futures Demo only.
    
    Final engineering objective: TASK B0 must demonstrate real Demo execution and risk-control enforcement before the team advances to the larger Turtle implementation. This is an execution-pipeline proof, not a profitability claim.
    
    One important source gate before B0 starts: the channel lookback and ATR period/smoothing were not specified in your update. They are explicitly blocked in the record; the team must get those values from the merged ranking's approved configuration rather than invent them.
    
    --- VERBATIM CHATGPT REPLY ENDS ---
    
    The conversation tab (t2) is left open for review.Done. In the same ChatGPT conversation "Crypto Strategy Research" (https://chatgpt.com/c/6b126648-6380-83e8-9e16-8877ccf9f9d9), with Thinking mode ON, I sent the update brief as ONE message. ChatGPT applied both changes and returned a complete reply. Summary of the outcome:

- TASK C (Double VWAP) is now CLOSED_DROPPED, superseding RESEARCH_ONLY: ranked last of six in the merged ranking — sole source a 59-second Short, zero backtest, and 15-minute taker fees estimated at ~0.2R per trade. The closed record keeps all nine research questions (CQ-01–CQ-09) on file and sets five reopening requirements (RR-01–RR-05): a full-length source, a complete deterministic ruleset, a reproducible backtest, demonstrated cost viability, and formal reopening authorization.
- TASK B0 is added ahead of TASK B as a new P0 IMPLEMENTATION task: a HOUSE-SPEC Modified Close-Only Donchian pipeline smoke test on 1H (channel from closes only, shifted t-1; NO SMA filter, labelled mechanically redundant; exchange-side 2×ATR stop; long and short mirrored; entries through TASK A with the standing limits), sized at 8 worker-hours, with the purpose of proving the execution pipeline with live demo fills within days.
- TASK B (Turtle house variant) and TASK D (Bollinger + RSI, RESEARCH_ONLY) stand as revised. Execution order is now TASK A → TASK B0 → TASK B; TASK D remains research-only and does not block TASK B; TASK C blocks nothing.
- One source gate ChatGPT flagged explicitly: the B0 channel lookback N and the ATR period/smoothing were not specified in the update, so both are BLOCKED_SOURCE in the record — the team must get those values from the merged ranking's approved configuration rather than invent them.

The TASK C closure record and the TASK B0 record are carried VERBATIM below in a single report (the reply is under the 50–70KB chunk threshold, so no chunking was needed). TASK B and TASK D records are not repeated here, since the update left them unchanged and they were carried verbatim in the previous report.

--- VERBATIM CHATGPT REPLY BEGINS ---

Update applied to the task plan:

Task | Status | Decision
TASK A | IMPLEMENTATION | Shared risk engine; unchanged
TASK B0 | IMPLEMENTATION | New 1H pipeline smoke test; precedes TASK B
TASK B | IMPLEMENTATION | Turtle house variant; unchanged
TASK C | CLOSED_DROPPED | Removed from active development; research retained
TASK D | RESEARCH_ONLY | Bollinger + RSI; unchanged

Execution order: TASK A → TASK B0 → TASK B. TASK D remains research-only. TASK C cannot consume implementation capacity unless formally reopened.

The 15-minute VWAP fee assessment and six-strategy ranking below are recorded as findings from your merged review, not independently recalculated figures.

STRATEX — TASK B0 ADDITION AND TASK C CLOSURE RECORD

Revision: 05 December 2026
Scope: Add TASK B0 before TASK B; close and drop TASK C; preserve existing TASK B and TASK D specifications.

Environment: Binance USDⓈ-M Futures Demo (demo-fapi).

Target host: Stratex-Server.

Shared dependency: TASK A — Central Risk Engine.

TASK B0 — MODIFIED CLOSE-ONLY DONCHIAN PIPELINE SMOKE TEST
1. Task metadata

Task ID: TASK-B0-STRATEX-CLOSE-ONLY-DONCHIAN-SMOKE

Task name: Modified Close-Only Donchian 1H pipeline smoke test.

Status: IMPLEMENTATION

Classification: HOUSE SPECIFICATION — NOT ATTRIBUTED TO ANY YOUTUBE VIDEO.

Priority: P0 — Execute after TASK A and before TASK B.

Instruments: BTCUSDT and ETHUSDT, inherited from TASK B.

Timeframe: 1H.

Execution environment: Binance USDⓈ-M Futures Demo (demo-fapi) only.

1.1 Claim

When the Stratex daemon evaluates BTCUSDT and ETHUSDT completed 1H candles using the Modified Close-Only Donchian house specification, the module must generate deterministic mirrored long and short entry signals from the preceding shifted close-only channel, attach an exchange-side 2xATR protective stop, and route every entry through TASK A, producing actual Binance Demo fills and confirmed protective orders while satisfying 0.1% per-trade risk, 2% portfolio heat, 3% daily-loss protection, isolated margin and maximum 3x leverage, without SMA filtering, martingale, averaging down or mainnet execution.

1.2 Problem statement

Before implementing the complete Turtle house variant and more complex strategy modules, Stratex needs a minimal, mechanical strategy that proves the execution pipeline works end to end.

The smoke test must demonstrate observable exchange behaviour, not merely signal generation.

It must verify:

Completed-candle signal generation.

Correct shifted close-only Donchian calculations.

Long and short order execution.

Central risk-engine authorization.

Position sizing from stop distance.

Isolated-margin configuration.

Maximum 3x leverage enforcement.

Exchange-side protective-stop placement and confirmation.

Portfolio heat rejection.

Daily-loss circuit-breaker behaviour.

Correct exchange fill and position reconciliation.

This is intentionally a HOUSE SPECIFICATION. It is not a reproduction of the Turtle video or any other video strategy.

1.3 Source and specification classification

HOUSE SPECIFICATION — MODIFIED CLOSE-ONLY DONCHIAN

Component | Approved specification
Timeframe | 1H
Channel source | Closing prices only
Channel positioning | Shifted t-1
Entry | Completed close beyond previous close-only channel
Direction | Long and short, mirrored
SMA filter | Excluded
Stop | Exchange-side 2xATR
Risk authority | TASK A
Execution | Binance Futures Demo
Main purpose | Prove order and risk pipeline

The specification is owned by Stratex. It must not be described as a video-derived or classic Turtle implementation.

2. Scope in

BTCUSDT and ETHUSDT.

1H completed-candle processing.

Close-only Donchian upper and lower channels.

Channel shifted by one completed candle.

Long and short mirrored signals.

No SMA filter.

Exchange-side protective stop at 2xATR.

TASK A mandatory entry authorization.

0.1% per-trade risk.

2% maximum portfolio heat.

3% daily-loss circuit-breaker.

Maximum 3x leverage.

Isolated margin.

Actual Binance Demo entry fills.

Protective-stop acknowledgements.

Demo position and order reconciliation.

Controlled heat-cap rejection testing.

Controlled daily-loss circuit-breaker testing.

Explicit distinction between actual market signals and injected test signals.

3. Scope out

Mainnet execution.

Strategy profitability claims.

Turtle System 1 or System 2 reproduction.

SMA filtering.

Additional indicators.

Pyramiding.

Martingale.

Grid doubling.

Averaging down.

Additional instruments or timeframes.

Strategy optimization.

Unverified fees or slippage assumptions.

4. Conventions pinned
B0-01 — Close-only Donchian channel

HOUSE CONVENTION

Use closing prices only, never candle highs or lows.

For evaluated candle t:

upper_t = max(close[t-N], ..., close[t-1])

lower_t = min(close[t-N], ..., close[t-1])

The channel uses the preceding N completed candles and is shifted by one candle relative to the current evaluation candle.

The current candle's close must not be included in its own reference channel.

BLOCKED_SOURCE: The numerical channel lookback N was not supplied in this update. It must be obtained from the approved merged-strategy specification or explicitly approved as a Stratex house parameter. No lookback number may be invented.

B0-02 — Entry trigger

HOUSE CONVENTION

Only completed 1H candles can generate entries.

Long:

current_completed_close > upper_t

Short:

current_completed_close < lower_t

A boundary touch without a closing breakout does not generate an entry.

The same candle cannot generate an entry using its incomplete close.

Orders are submitted only after candle completion and successful TASK A authorization.

B0-03 — SMA filter

HOUSE CONVENTION

NO SMA FILTER.

The merged strategy specification excludes the SMA filter because it is treated as mechanically redundant for this selected smoke-test design.

No SMA condition may block or authorize an entry.

This is an explicit omission, not an undocumented default.

B0-04 — Exchange-side protective stop

HOUSE CONVENTION

The initial protective stop is placed through an exchange-side protective-stop order using exactly 2xATR.

Long:

stop_price = entry_price - 2 × ATR

Short:

stop_price = entry_price + 2 × ATR

The ATR must be calculated from the approved 1H candle series.

The stop must be confirmed by the exchange before the position can be treated as protected.

If the stop is rejected, missing or unconfirmed:

Prevent new entries.

Initiate the approved reduce-only close for unprotected exposure.

Record the failure and exchange response.

Do not report the position as protected.

BLOCKED_SOURCE: ATR period, smoothing method, initialization convention, price trigger basis, stop-order type and exact exchange acknowledgement semantics require approval from the strategy configuration and current Binance documentation. The 2x multiplier is fixed.

B0-05 — Mirrored long and short logic

HOUSE CONVENTION

Long and short entries use the same absolute channel logic with reversed direction.

The same channel lookback, candle-completion rule, TASK A authorization and stop multiplier apply to both.

No direction-specific SMA or discretionary filter may be introduced.

B0-06 — Shared risk engine

All entries must pass through TASK A.

Mandatory restrictions:

Control | Limit
Risk per trade | 0.1%
Maximum portfolio heat | 2%
Daily loss breaker | 3%
Maximum leverage | 3x
Margin | Isolated
Stop protection | Exchange-confirmed
Martingale | Prohibited
Averaging down | Prohibited

Position quantity is derived from stop distance under TASK A's approved risk-equity and instrument-conversion definitions.

B0-07 — Controlled smoke-test signals

HOUSE CONVENTION

If ordinary completed-candle signals do not produce both directions within the approved short forward-testing window, controlled test-only signal injection may be used.

Injected signals must:

Be explicitly marked synthetic.

Enter through the same strategy-to-TASK A authorization interface.

Use the same order-execution path as ordinary signals.

Operate on Binance Demo only.

Be distinguishable from natural market-generated signals in all logs.

A synthetic signal may prove execution plumbing. It does not demonstrate a profitable strategy or validate the predictive value of Donchian signals.

B0-08 — Smoke-test position containment

HOUSE CONVENTION

The smoke test uses one active position per instrument at a time.

No pyramiding, martingale, averaging down or duplicate entry may be used to manufacture a pipeline test.

The next directional test begins only after the previous position has been closed and its exchange state reconciled.

5. Acceptance criteria
AC-B0-1 — Deterministic close-only shifted channel

Given completed 1H Binance candles for BTCUSDT or ETHUSDT,

When the channel is calculated,

Then the upper and lower boundaries must use only the preceding N completed closes, shifted t-1.

Measurable assertion:

Current candle close is excluded from its own reference channel.

Highs and lows are never used as channel inputs.

Identical input candles and configuration produce identical channel values.

Incomplete candles cannot generate a strategy decision.

Evidence to capture:

Completed OHLCV fixture.

Extracted closing-price sequence.

Previous-N-bar channel values.

Current candle timestamp.

Calculation output and reproducibility test.

Failure condition:

The current candle contaminates its own channel, candle highs/lows are used, the shift is missing or calculations cannot be reproduced.

BLOCKED_SOURCE: Numerical N must be approved before signal generation is enabled.

AC-B0-2 — Mirrored long/short signals and no SMA filter

Given an eligible shifted channel and completed 1H candle,

When the close breaches the upper or lower channel,

Then the module must generate the corresponding long or short intent using the pinned close-only conditions, without SMA filtering.

Measurable assertion:

Close above upper channel produces long intent.

Close below lower channel produces short intent.

Touches without close confirmation produce no entry.

No SMA calculation or SMA condition influences entry eligibility.

The same rules work in both directions.

Evidence to capture:

Long signal fixture.

Short signal fixture.

Boundary-touch rejection fixture.

Non-breakout fixture.

Signal event logs and configuration declaration.

Failure condition:

Wrong direction, intrabar-only signal, incomplete candle use, SMA filtering or asymmetric conditions.

AC-B0-3 — Exchange-side 2xATR stop confirmation

Given an authorized and filled Demo entry,

When the protective stop is submitted,

Then the long or short stop must be at the specified 2xATR distance and be confirmed by Binance Demo.

Measurable assertion:

Every open test position has a corresponding exchange-confirmed protective-stop record with the correct symbol, direction, position quantity and stop price.

An unconfirmed protective stop triggers the TASK A protection-failure behaviour.

Evidence to capture:

Entry fill.

ATR calculation and source values.

Stop-price calculation.

Stop submission record.

Exchange acknowledgement.

Position snapshot.

Stop-rejection handling test.

Failure condition:

Missing stop, incorrect 2x multiplier, wrong direction, unconfirmed protection or acceptance of an unprotected position.

BLOCKED_SOURCE: ATR period and smoothing, exchange trigger-price basis, stop type and acknowledgement contract must be approved before live Demo activation.

AC-B0-4 — TASK A risk and isolated-margin integration

Given a long or short strategy intent,

When it reaches the order-execution layer,

Then it must pass through TASK A and satisfy all standing restrictions.

Measurable assertion:

Planned stop risk is at or below 0.1%.

Proposed portfolio heat does not exceed 2%.

Leverage never exceeds 3x.

Isolated margin is confirmed.

Invalid stops are refused.

No entry is submitted without risk authorization.

Quantity is calculated from stop distance and verified instrument metadata.

Evidence to capture:

Risk budget.

Entry/stop distance.

Quantity calculation and exchange rounding.

TASK A authorization identifier.

Isolated-margin acknowledgement.

Leverage confirmation.

Position snapshot.

Failure condition:

Risk-engine bypass, oversizing, leverage above 3x, non-isolated margin, invalid quantity or missing stop.

BLOCKED_SOURCE: The account-equity basis, contract multiplier, instrument precision and applicable order semantics must use approved TASK A and Binance sources.

AC-B0-5 — Complete long and short Demo execution cycles

Given TASK A has passed and the B0 source blockers affecting signal generation and stop placement have been resolved,

When the smoke test runs through Binance Futures Demo,

Then it must complete a controlled long execution cycle and a controlled short execution cycle.

Each cycle must demonstrate:

Authorized signal.

TASK A risk decision.

Submitted entry.

Actual Demo exchange fill.

Exchange-side 2xATR stop submission.

Confirmed protective-stop acknowledgement.

Controlled exit.

Final exchange position reconciliation.

If natural market conditions do not produce both directions within the approved short forward window, B0-07 test-only signal injection may be used.

Measurable assertion:

At least one actual entry fill and a reconciled closing fill are recorded for each direction, with corresponding confirmed protective-stop records.

Natural and synthetic signals are reported separately.

The objective is execution-pipeline proof within days, not weeks. The exact calendar deadline must be approved in the execution plan.

Evidence to capture:

Forward-window timestamps.

Signal provenance.

TASK A decision records.

Masked exchange order requests and responses.

Actual entry fills.

Protective-stop acknowledgements.

Closing fills.

Final position snapshots.

Failure condition:

No actual Demo fills, missing stop acknowledgements, failed risk authorization, missing directional test evidence or unreconciled final position state.

AC-B0-6 — Demonstrate portfolio heat and daily circuit-breaker behaviour

Given the shared risk engine, a controlled Demo test position and explicitly injected test risk state,

When the portfolio heat threshold and daily-loss threshold are exercised,

Then the engine must demonstrate:

Portfolio heat:

Reject a proposed order that would exceed 2% portfolio heat.

Daily loss:

Activate at the 3% threshold.

Cancel entry orders.

Close open positions through reduce-only requests.

Reject new entries.

Preserve the halt across UTC rollover.

Require explicit re-arm.

The test harness may inject threshold state so that the account does not need to incur an actual 3% loss to demonstrate breaker behaviour.

Measurable assertion:

The heat-limit test produces an explicit refusal. The daily-loss test produces the halt transition, cancellation acknowledgements, reduce-only closing evidence, persistent disabled state and explicit re-arm record.

No real account loss of 3% is required to test the circuit-breaker.

Evidence to capture:

Initial Demo state.

Injected state manifest, clearly marked synthetic.

Heat calculation and refusal.

Daily-loss trigger.

Cancellation records.

Reduce-only closing orders/fills.

Post-close position snapshot.

UTC rollover test.

Explicit re-arm and subsequent authorization result.

Failure condition:

Heat above 2% is accepted, a real position remains exposed after the required close operation, entries continue after the daily breaker, the halt disappears at rollover or re-arm is bypassed.

6. Sizing

Estimate: 8 worker-hours maximum.

Includes:

Close-only shifted Donchian calculation.

Long/short mirrored signal generation.

Removal of SMA logic.

Exchange-side 2xATR stop integration.

TASK A authorization integration.

Demo order and fill reconciliation.

Isolated-margin verification.

Controlled heat-cap test.

Controlled daily circuit-breaker proof.

Evidence collection.

The estimate assumes that TASK A and the Binance Demo adapter already exist and are operational.

Missing infrastructure or unresolved source parameters must be recorded separately rather than hidden inside this estimate.

7. Target host

Target host: Stratex-Server.

The module runs inside the Stratex daemon.

All trading entries must use TASK A's central risk authorization and existing Binance Demo execution adapter.

The actual deployed service identity must be verified against the deployment inventory.

8. Live proof route

Binance 1H market data → Modified Close-Only Donchian module → completed-candle signal → TASK A central risk engine → Stratex execution on Stratex-Server → demo-fapi → Binance USDⓈ-M Futures Demo

Required proof:

Actual long Demo fill.

Actual short Demo fill.

Exchange-confirmed 2xATR protective stops.

Isolated-margin confirmation.

Risk sizing and leverage verification.

Heat-cap refusal.

Daily-loss circuit-breaker exercise.

Reduce-only close evidence.

Explicit re-arm evidence.

Final position reconciliation.

Controlled signal injection is allowed only through the Demo test path and must be labelled synthetic.

No mainnet endpoint or live-money execution is permitted.

9. Five-piece evidence contract

Implementation identity: Commit/build identity, deployed module identity, frozen house configuration, channel lookback approval and deployment target verification.

Deterministic strategy evidence: Close-only shifted channel fixtures, long/short signal fixtures, boundary rejection, SMA-absence verification and stop calculations.

Risk-engine evidence: TASK A decision IDs, 0.1% sizing calculations, portfolio heat refusal, isolated-margin acknowledgement, 3x leverage check and daily circuit-breaker results.

Live Demo execution evidence: Signal provenance, actual long/short exchange fills, stop acknowledgements, exit fills, order identifiers and reconciled position snapshots.

Acceptance/blocker record: AC-B0-1–AC-B0-6 matrix, outstanding BLOCKED_SOURCE register, synthetic-test declarations and authorized sign-off.

TASK C — DOUBLE VWAP RETEST: CLOSED / DROPPED RECORD
1. Task metadata

Task ID: TASK-C-STRATEX-DOUBLE-VWAP

Task name: Double VWAP breakout/retest strategy.

Status: CLOSED_DROPPED

Disposition: DROP — removed from active strategy implementation and research queues.

Previous status: RESEARCH_ONLY.

Ranking source: Merged six-strategy ranking supplied for the Stratex strategy-selection review.

Original research video:

https://www.youtube.com/watch?v=f6c952CZ2DI

2. Closure decision

TASK C is formally dropped.

It is not waiting for engineering implementation and must not consume active implementation capacity.

Its research work, source notes and unresolved research questions remain preserved inside this closed record.

The task may only return to consideration through the explicit reopening conditions documented below.

3. Ranking reasoning

The merged six-strategy ranking placed Double VWAP last of the six strategies.

The principal reasons are:

CR-01 — Insufficient primary source

The sole identified source was a 59-second YouTube Short.

The material is not a full-length strategy tutorial and does not supply a complete deterministic trading specification.

CR-02 — No backtest evidence

The source provides no strategy backtest.

There is no verified trade ledger, historical performance record, cost-adjusted expectancy or out-of-sample evidence establishing a repeatable edge.

CR-03 — High short-timeframe execution-cost burden

The merged ranking estimates that 15-minute taker fees consume approximately 0.2R per trade.

This is a material cost burden relative to the intended trade-risk/reward structure.

The strategy would need compelling independently reproducible evidence of gross edge to justify further engineering and execution complexity.

CR-04 — Missing deterministic state machine

The source does not establish the complete rules required for reliable automation, including:

VWAP session anchor and daily reset.

Decisive-break definition.

Retest validity period.

Retest expiry.

Invalidation.

Confirmation rules.

Protective-stop calculation.

Partial-exit percentage.

Full exit behaviour.

Long-side implementation.

The previously proposed long setups, hammer confirmation, five-bar swing stop and partial exit at 1R with breakeven movement were not established by the video.

They must not be represented as source-derived facts.

CR-05 — Opportunity cost

The strategy ranked last in the merged comparison and does not currently justify allocating engineering, backtesting or Demo execution capacity ahead of better-supported candidates.

Final ranking decision: DROP.

No implementation task is authorized.

4. Previously identified research questions — retained on file

The following research questions are deliberately preserved. They are historical research work, not active execution instructions.

CQ-01 — VWAP session anchor and reset

What session reset should be used for a 24/7 cryptocurrency market?

Candidate to investigate:

00:00 UTC daily VWAP reset

This is a proposed Stratex research convention, not a verified video setting.

The research must determine:

Whether both VWAP lines reset at the same daily boundary.

Which price source each line uses.

Whether the strategy requires High/Low source VWAPs or different inputs.

Which Binance volume field is appropriate.

How missing or incomplete volume observations are handled.

CQ-02 — Decisive-break definition

What exact event establishes a decisive VWAP breakout?

The research must settle:

Candle close versus intrabar touch.

Required close distance from the VWAP boundary.

Whether a candle buffer is necessary.

Whether consecutive closing candles are required.

Whether the breakout can occur during an existing position.

Which candle becomes the reference for the subsequent retest.

No arbitrary buffer or confirmation count may be invented.

CQ-03 — Retest expiry in bars

How long after the initial breakout can a retest remain valid?

The final candidate specification must state:

An exact maximum number of completed bars.

What happens when expiry is exceeded.

Whether a fresh breakout resets the retest window.

Whether multiple retests are permitted.

CQ-04 — Retest confirmation

What exact price/candle condition confirms the retest?

The research must identify whether the original short setup uses:

Rejection at a VWAP boundary.

A completed bearish candle.

A specific candle structure.

A subsequent close below a reference level.

No hammer or bullish-long confirmation may be introduced as a claimed video rule.

Any proposed candlestick rule must be stated as a new Stratex convention and independently validated.

CQ-05 — Invalidation rule

When does a previously valid breakout/retest setup stop being valid?

Possible cases requiring explicit research:

Close back above the relevant band.

Close above the breakout reference high.

Retest expiry.

Opposite-side breakout.

A new VWAP session.

Other verified invalidation behaviour.

The final design must select objective conditions rather than relying on phrases such as failed retest or weak rejection.

CQ-06 — Stop placement

What determines the initial short protective stop?

The former five-bar swing rule is not verified.

The research must establish:

Whether the stop references the breakout candle.

Whether it references the retest candle.

Whether it references a local swing high.

Whether any buffer is needed.

How the stop remains compatible with TASK A's 0.1% risk sizing.

The final stop formula must be mathematically deterministic.

CQ-07 — Meaning of the 1:1 and 1:2 references

How should the presenter's 1:1 and 1:2 references translate into position management?

These references do not establish:

A partial-exit percentage.

Full closure at 1R.

Stop movement to breakeven.

Remaining-position management at 2R.

Research must distinguish a target demonstration from an actual two-stage exit procedure.

If partial profit-taking is proposed, its percentage must be explicitly approved as a Stratex house convention and tested.

CQ-08 — Short-only versus long/short expansion

Should the first approved implementation remain short-only, as shown in the source, or should a separately researched long-side strategy be developed?

A long-side module cannot be added through mechanical mirroring alone without validating the assumption.

CQ-09 — Historical evidence

Does the resulting deterministic short-side strategy exhibit a repeatable cost-adjusted edge on Binance crypto futures data?

Research requirements:

Binance historical market data.

Documented symbols and timeframe.

Defined historical and out-of-sample periods.

Full trade ledger.

Taker/maker fee treatment.

Spread and slippage treatment.

Funding treatment.

Performance after all applicable transaction costs.

Reproducible calculations.

No profitability claim may be derived from the 59-second video.

5. Reopening requirements

TASK C must remain CLOSED_DROPPED unless new evidence is submitted and formally reviewed.

All the following are required to request reopening.

RR-01 — Full-length primary source

Provide a full-length source explaining the complete strategy.

The sole 59-second Short is insufficient.

RR-02 — Complete deterministic ruleset

The new source must establish, or support an independently approved convention for:

VWAP lines and source prices.

Volume input.

Session anchor and reset.

Decisive breakout.

Retest confirmation.

Retest expiry in bars.

Invalidation.

Entry timing.

Stop placement.

Target calculations.

Partial-exit percentage, if applicable.

Breakeven behaviour, if applicable.

Final position exit.

Short-only or long/short scope.

Duplicate signals and position rules.

Every condition must be objectively codable.

RR-03 — Actual backtest evidence

Provide a reproducible backtest, not screenshots or isolated examples.

It must include:

Historical Binance data provenance.

Symbols and timeframe.

Date range.

Trade-by-trade entry and exit records.

Full position-management records.

Taker/maker fee assumptions.

Spread and slippage.

Funding.

Net expectancy after all applicable costs.

Out-of-sample evaluation.

Reproducible calculation methodology.

RR-04 — Demonstrated cost viability

The reported 15-minute taker-fee burden of approximately 0.2R per trade must be addressed explicitly.

The reopening package must establish whether a repeatable edge remains after transaction costs under realistic execution assumptions.

A gross-profit backtest or zero-cost simulation is insufficient.

RR-05 — Formal reopening authorization

A new review must evaluate the full-length source, deterministic ruleset and backtest.

Only an explicit approval can change the status from CLOSED_DROPPED to a new research or implementation task.

Reopening is not automatic when new material is discovered.

6. Closure evidence contract

Closure identity: Task ID, prior status, new CLOSED_DROPPED status and ranking decision.

Ranking evidence: Six-strategy placement, sole-source limitation, absent backtest and estimated 15-minute taker-fee burden of approximately 0.2R per trade.

Preserved research: CQ-01 through CQ-09 retained in full.

Reopening specification: Full-length source, complete deterministic ruleset and reproducible cost-adjusted backtest requirements.

Disposition record: No active implementation authorization, no Demo entry permission, no current engineering allocation and the required formal reopening decision.

7. Final disposition

CLOSED_DROPPED.

TASK C is removed from the active Stratex engineering pipeline.

The research is retained for historical traceability and possible future reconsideration only if the reopening evidence requirements are satisfied.

No Demo trading is authorized under TASK C.

UPDATED STRATEX TASK ORDER
Order | Task | Status | Decision
1 | TASK A — Shared Central Risk Engine | IMPLEMENTATION prerequisite | Unchanged
2 | TASK B0 — Close-Only Donchian Smoke Test | IMPLEMENTATION | New priority
3 | TASK B — Turtle System-1-channel house variant | IMPLEMENTATION | Unchanged from revised specification
4 | TASK C — Double VWAP | CLOSED_DROPPED | Retain research archive; no active work
5 | TASK D — Bollinger + RSI | RESEARCH_ONLY | Unchanged from revised specification

Execution dependency:

TASK A → TASK B0 → TASK B

TASK D remains research-only and does not block TASK B.

TASK C is closed and does not block any active task.

Global trading restrictions remain unchanged:

0.1% risk per trade.

2% maximum portfolio heat.

3% daily-loss circuit-breaker.

Maximum 3x leverage.

Isolated margin.

Exchange-confirmed protective stops.

No martingale.

No averaging down.

Binance Futures Demo only.

Final engineering objective: TASK B0 must demonstrate real Demo execution and risk-control enforcement before the team advances to the larger Turtle implementation. This is an execution-pipeline proof, not a profitability claim.

One important source gate before B0 starts: the channel lookback and ATR period/smoothing were not specified in your update. They are explicitly blocked in the record; the team must get those values from the merged ranking's approved configuration rather than invent them.

--- VERBATIM CHATGPT REPLY ENDS ---

The conversation tab (t2) is left open for review.
---
COORDINATOR DECISIONS (2026-12-04, Muse — Head Manager), resolving B0's two BLOCKED_SOURCE items as labelled HOUSE PARAMETERS:
- Channel lookback N = 20 (1H closes). Rationale: B0 is a pipeline smoke test; the value is not an edge claim. The parameter-surface question belongs to the later Hawkes/Turtle validation work, not the smoke test.
- ATR = period 20, Wilder-style recursive smoothing (alpha = 1/20), seeded with the SMA of the first 20 true ranges — identical convention to TASK B's BC-02, so one ATR implementation serves both tasks.
With these pinned, TASK B0 has no remaining source blockers except the TASK A dependency itself. Strategy pack state: TASK A (risk engine) → TASK B0 (smoke test, P0) → TASK B (Turtle house variant); TASK D RESEARCH_ONLY; TASK C CLOSED_DROPPED (reopening requirements RR-01–RR-05 on file). Next: Gemini gate of A/B0/B, then pool release via the hub.
