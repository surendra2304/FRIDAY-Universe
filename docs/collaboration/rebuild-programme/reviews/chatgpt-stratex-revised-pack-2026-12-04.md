- browser: cloud
- declared sites:
  - chatgpt.com
- environment: Environment 1, the cloud browser environment this run used
- receipts:
  - None
- report:
  - status: completed
  - summary: Done. The challenge round was completed in the same ChatGPT conversation "Crypto Strategy Research" (https://chatgpt.com/c/6b126648-6380-83e8-9e16-8877ccf9f9d9). Note: the previous tab (t1) had been closed after the last report, so I reopened the same conversation URL in a new tab (t2), confirmed Thinking mode was ON (the "Think" button showed pressed), and sent the cross-review brief as ONE message. ChatGPT revised the three task designs and returned a complete reply. Its decisions:
    
    - TASK B — Turtle: remains IMPLEMENTATION, but explicitly reclassified as a documented house variant (not a reproduction of the video's system), with the four undefined execution details pinned as house conventions BC-01–BC-04 (completed-candle close breakout, Wilder-style N smoothing with alpha = 1/20, completed-candle close exit, stop precedence with no same-bar reversal), honest source labelling (video-derived vs classic Turtle convention vs house deviations: 4H, System-1-only, no pyramiding, 0.1% risk), and a 1D-vs-4H comparison run added (AC-B5). Sizing raised to 8 worker-hours.
    - TASK C — Double VWAP: DOWNGRADED to RESEARCH_ONLY (6 worker-hours, no live trading proof route, no Demo entry orders). The 59-second Short supports only short setups; long setups, hammers, the 5-bar swing stop and 1R partial + breakeven were removed as video attributions, and the missing rules became research questions CQ-01–CQ-09 (VWAP anchor/reset, decisive-break definition, retest expiry, confirmation, invalidation, stop placement, 1:1/1:2 meaning, short-only vs long expansion, historical evidence).
    - TASK D — Bollinger + RSI: DOWNGRADED to RESEARCH_ONLY (7 worker-hours, no live trading proof route). ATR(14)/2x ATR stops and the lowest-20%-of-120-bars squeeze rule were removed as video attributions; the RSI overlap flaw (40–60 passes both long and short point checks) is fixed by requiring a mutually exclusive multi-bar RSI regime (DQ-04), plus research questions on squeeze mathematics/timing (bar t-1 vs breakout bar), breakout-candle/swing stops, and 2R vs middle-band exit precedence.
    
    All risk limits unchanged (0.1% per trade, 2% max portfolio heat, 3% daily-loss breaker, 3x max leverage, isolated margin, demo only). A consolidated blocker register (BS-B01–BS-B03, BS-C01–BS-C09, BS-D01–BS-D08) and a final acceptance policy are included. The revised task records are carried VERBATIM below in a single report (the reply is under the 50–70KB chunk threshold, so no chunking was needed).
    
    --- VERBATIM CHATGPT REPLY BEGINS ---
    
    Revision decision:
    
    TASK B — Turtle: Remains IMPLEMENTATION, but is explicitly classified as a house variant, not a reproduction of the video's complete strategy. The four execution ambiguities are pinned as documented house conventions.
    
    TASK C — Double VWAP: Downgraded to RESEARCH_ONLY. The 59-second Short does not establish enough of a complete trading system to justify production implementation.
    
    TASK D — Bollinger + RSI: Downgraded to RESEARCH_ONLY. Its squeeze definition, RSI regime interpretation and exit mechanics need research before implementation.
    
    The shared risk specification remains unchanged: 0.1% per trade, 2% maximum portfolio heat, 3% daily-loss breaker, 3x maximum leverage, isolated margin, Binance Demo only.
    
    STRATEX — REVISED STRATEGY IMPLEMENTATION TASK RECORDS
    
    Cross-review revision: 04 December 2026
    
    Tasks: TASK B — Turtle Donchian; TASK C — Double VWAP Retest; TASK D — Bollinger Squeeze + RSI.
    
    Deployment target: Stratex-Server.
    
    Trading environment: Binance USDⓈ-M Futures Demo (demo-fapi).
    
    Shared dependency: TASK A — Central Risk Engine.
    
    REVISION SUMMARY
    
    Task | Revised status | Decision
    TASK B — Turtle Donchian | IMPLEMENTATION | Implement a documented house variant, with 1D-versus-4H validation
    TASK C — Double VWAP | RESEARCH_ONLY | Investigate missing rules before writing an executable strategy
    TASK D — Bollinger + RSI | RESEARCH_ONLY | Investigate indicator/regime/exit ambiguities before implementation
    
    Mandatory shared risk specification
    
    Any strategy subsequently approved for Demo execution must use TASK A and preserve:
    
    Risk per trade: 0.1%.
    
    Maximum portfolio heat: 2%.
    
    Daily-loss circuit-breaker: 3%.
    
    Maximum leverage: 3x.
    
    Isolated margin.
    
    Confirmed stop-loss for every open position.
    
    No martingale.
    
    No averaging down.
    
    No grid doubling.
    
    Explicit re-arm after the 3% daily breaker.
    
    Binance Demo only.
    
    Research-only tasks cannot submit entry orders. Their eventual promotion to IMPLEMENTATION requires source-gate closure and TASK A integration.
    
    TASK B — TURTLE DONCHIAN HOUSE VARIANT
    
    1. Task metadata
    
    Task ID: TASK-B-STRATEX-TURTLE-DONCHIAN
    
    Task name: Implement and validate the Turtle System-1-channel house variant.
    
    Status: IMPLEMENTATION
    
    Priority: P1, after TASK A.
    
    Target instruments: BTCUSDT and ETHUSDT.
    
    Primary execution timeframe: 4H.
    
    Comparison timeframe: 1D.
    
    Target execution environment: Binance USDⓈ-M Futures Demo (demo-fapi).
    
    1.1 Claim
    
    When the Stratex daemon evaluates BTCUSDT or ETHUSDT completed 4H candles using the approved 20/10 Donchian channel variant, the specified ATR/N calculation and the pinned execution conventions, the Turtle module must generate deterministic long/short entry and exit decisions, maintain the prescribed protective stop, prevent pyramiding and route all entries through TASK A, satisfying the 0.1% per-trade risk limit, 2% portfolio heat limit, 3% daily-loss breaker and 3x leverage ceiling, without discretionary signals, averaging down or same-bar reversal.
    
    1.2 Problem statement
    
    The previously proposed Turtle module was incorrectly presented too close to the selected video's system.
    
    The verified video facts establish that the creator:
    
    Backtested DAILY bars.
    
    Used SPY, QQQ, BTC-USD and ETH-USD.
    
    Ran System 1 (20/10) and System 2 (55/20) together.
    
    Used four-unit pyramiding.
    
    Used 1% risk per unit.
    
    Did not state that ATR period 20 was the implementation used.
    
    Therefore, the earlier 4H, no-pyramiding, System-1-only implementation must be honestly classified as a house variant.
    
    The engineering implementation must distinguish:
    
    Video-derived facts.
    
    Classic Turtle conventions.
    
    Explicit Stratex house deviations.
    
    Execution conventions selected to eliminate ambiguity.
    
    It must also compare daily and 4H performance rather than assume that the lower timeframe improves the strategy.
    
    1.3 Source classification
    
    A. Video-derived facts
    
    Source video:
    
    https://www.youtube.com/watch?v=dk9c7jC3VO4
    
    The following are attributed to the video:
    
    Property | Verified video fact
    Historical timeframe | Daily
    Instruments | SPY, QQQ, BTC-USD, ETH-USD
    System 1 | 20/10
    System 2 | 55/20
    Systems | Run together
    Pyramiding | Four units
    Unit risk | 1% per unit
    ATR period 20 | Not stated
    Breakout trigger semantics | Not established
    Exit trigger timing | Not established
    ATR smoothing method | Not established
    Same-bar collision policy | Not established
    
    The video is the research reference, not an authority for the Stratex execution conventions below.
    
    B. Classic Turtle conventions
    
    The following are identified as classic Turtle conventions, not as additional verified statements from the video:
    
    System 1 uses 20-bar breakout entry and 10-bar opposite-channel exit.
    
    System 2 uses 55-bar breakout entry and 20-bar opposite-channel exit.
    
    N represents a smoothed True Range measure.
    
    The classic initial stop uses 2N.
    
    Classic Turtle position management can pyramid into winning positions using N-based increments.
    
    Classic Turtle sizing uses unit-based risk allocation.
    
    The Stratex implementation uses the 20/10 channel structure and 2N stop concept. It does not implement the original multi-system/pyramiding portfolio.
    
    C. Stratex house deviations
    
    Deviation | Stratex decision | Reason
    4H primary timeframe | Use 4H | Intended intraday-to-short-swing application
    1D comparison | Also test daily | Identify whether the 4H adaptation changes performance
    System 1 channel variant only | 20/10 only | Isolate one system and avoid simultaneous system interactions
    No System 2 execution | Exclude 55/20 from production execution | Keep the initial module's scope controlled
    No pyramiding | One position per instrument | Respect risk controls and eliminate exposure additions
    0.1% risk per trade | Override video risk | Preserve mandatory Stratex risk policy
    Binance USDT perpetuals | BTCUSDT/ETHUSDT | Match intended Binance Demo execution environment
    Explicit breakout/exit conventions | Defined below | Make backtests and execution reproducible
    
    The implementation must not call itself a faithful reproduction of the original video's complete strategy.
    
    It should be labelled:
    
    Turtle System-1-channel house variant — 4H primary, 1D comparator, no pyramiding.
    
    The classic System 1 skip-filter rule must not be silently assumed. This initial variant uses the specified channel rules without that additional filter and must be labelled accordingly. A separate research comparison may investigate the effect of adding the classic skip filter.
    
    2. Scope in
    
    BTCUSDT and ETHUSDT.
    
    Binance USDⓈ-M Futures Demo only.
    
    Primary 4H execution.
    
    Additional 1D historical comparison.
    
    Donchian(20) entry channel.
    
    Donchian(10) exit channel.
    
    ATR/N period 20.
    
    Initial stop distance: 2N.
    
    Long and short.
    
    One open Turtle position per instrument.
    
    No pyramiding.
    
    No averaging down.
    
    Completed-candle signal processing.
    
    Central TASK A integration.
    
    Historical backtesting with cost-adjusted net expectancy.
    
    1D-versus-4H comparison.
    
    Demo forward execution on the approved 4H configuration.
    
    Actual exchange fill, position and stop records.
    
    3. Scope out
    
    System 2 production execution.
    
    Four-unit pyramiding.
    
    1% risk per unit.
    
    Additional symbols.
    
    Mainnet execution.
    
    Intrabar discretionary entries.
    
    Martingale.
    
    Averaging down.
    
    Grid doubling.
    
    Unverified ATR or transaction-cost assumptions.
    
    Claims of reproducing the complete source video's performance.
    
    4. Pinned execution conventions
    
    The following four choices are explicit Stratex HOUSE CONVENTIONS. They are not attributed to the video.
    
    BC-01 — Breakout trigger
    
    Convention: Completed-candle close breakout.
    
    Donchian channels are calculated from the preceding completed bars, excluding the candle currently being evaluated.
    
    Long:
    
    current_completed_close > previous_20_bar_highest_high
    
    Short:
    
    current_completed_close < previous_20_bar_lowest_low
    
    A touch of the channel boundary without a completed close beyond it does not create a signal.
    
    Execution:
    
    Historical backtest: enter at the following bar open, subject to modeled costs and gap handling.
    
    Live Demo: submit the authorized entry after the 4H candle is confirmed complete.
    
    No intrabar breakout orders are permitted in this variant.
    
    BC-02 — ATR/N smoothing
    
    Convention: Twenty-period smoothed True Range using recursive Wilder-style smoothing with alpha = 1/20.
    
    True Range:
    
    TR = max(high - low, abs(high - previous_close), abs(low - previous_close))
    
    Initialization:
    
    N_initial = SMA(first 20 TR values)
    
    Subsequent calculation:
    
    N_t = (19 × N_previous + TR_t) / 20
    
    This is the selected implementation convention for the Turtle N calculation.
    
    The video does not establish the ATR period or smoothing implementation. The 20-period setting is explicitly the Stratex convention, informed by the classic 20-day Turtle N approach.
    
    For the 4H implementation, the calculation uses 20 completed 4H bars.
    
    For the daily comparison, the calculation uses 20 completed daily bars.
    
    The 4H result must not be described as a 20-day ATR.
    
    BC-03 — Exit trigger timing
    
    Convention: Completed-candle close beyond the opposite Donchian(10) boundary.
    
    Long exit:
    
    current_completed_close < lowest_low(previous 10 completed bars)
    
    Short exit:
    
    current_completed_close > highest_high(previous 10 completed bars)
    
    The opposite channel is calculated excluding the candle currently being evaluated.
    
    Historical execution occurs at the following bar open, subject to documented gap and transaction-cost handling.
    
    Live Demo execution is submitted after candle completion.
    
    An intrabar touch alone does not trigger the Donchian channel exit. The independently active protective stop remains effective intrabar.
    
    BC-04 — Same-bar collision and flip policy
    
    Convention: Protective stop has precedence over a channel-based exit or opposite-direction signal occurring within the same candle.
    
    Rules:
    
    The initial protective stop is active immediately after the entry fill and successful stop confirmation.
    
    If the stop is touched during a candle, the protective stop takes precedence over a channel exit evaluated on that same candle.
    
    If the candle opens beyond the stop, historical simulated execution uses the adverse opening price rather than assuming an execution at the better stop price.
    
    Otherwise, the stop-level execution is used before applicable execution costs.
    
    If the position exits during a candle, an opposite-direction signal from that same candle cannot open a reversal position.
    
    The module must wait for the next completed candle to evaluate a new entry after becoming flat.
    
    No simultaneous long and short Turtle positions are permitted in this variant.
    
    An exchange-confirmed stop execution takes precedence in live position reconciliation.
    
    This policy must be implemented identically in the historical engine and its documented live execution equivalent.
    
    5. Acceptance criteria
    
    AC-B1 — Source classification and frozen strategy configuration
    
    Given the verified research facts and the Stratex house specification,
    
    When the Turtle module is configured and deployed,
    
    Then the implementation must carry the correct source classifications and must identify itself as a System-1-channel house variant.
    
    Measurable assertion:
    
    The module declares 20/10 channels.
    
    It declares the 4H primary timeframe and 1D comparison.
    
    It declares no pyramiding.
    
    It declares no System 2 production execution.
    
    It declares ATR/N(20) as a Stratex convention, not a verified video setting.
    
    It declares the 0.1% Stratex risk limit, not the video's 1% risk/unit.
    
    It records the Binance instrument deviation from the video's tested asset universe.
    
    Evidence to capture: Frozen configuration, source-classification record, video reference, build identity and strategy metadata.
    
    Failure condition: The module presents the 4H/no-pyramiding/System-1-channel configuration as an exact reproduction of the video's combined strategy.
    
    AC-B2 — Deterministic Donchian and N calculations
    
    Given completed Binance candles for BTCUSDT and ETHUSDT,
    
    When indicator calculations run on either 4H or 1D data,
    
    Then the module must calculate the specified Donchian(20), Donchian(10) and N(20) values using the selected conventions.
    
    Measurable assertion:
    
    Entry and exit channel values match deterministic fixtures.
    
    Current incomplete bars are excluded.
    
    N initialization uses the approved seed.
    
    Subsequent N values use the stated recurrence.
    
    Identical historical inputs produce reproducible indicator outputs.
    
    Evidence to capture: OHLCV fixtures, channel calculations, True Range values, initial N and subsequent N calculations, reproducibility report.
    
    Failure condition: Wrong lookback, smoothing method, incomplete-bar contamination or irreproducible results.
    
    AC-B3 — Enforce the four execution conventions
    
    Given the frozen house configuration,
    
    When the module evaluates breakout, exit, protective-stop and reversal conditions,
    
    Then BC-01 through BC-04 must determine the result without discretionary interpretation.
    
    Measurable assertion:
    
    Intrabar-only breakout touches are rejected.
    
    Completed-candle breakouts are accepted.
    
    Channel exits occur only on the defined completed-candle close.
    
    Protective stops take precedence in same-bar collisions.
    
    No same-bar reversal is accepted.
    
    Evidence to capture: Positive and negative breakout fixtures, channel-exit fixtures, stop-gap fixtures, same-bar collision tests, opposite-signal tests and event-order logs.
    
    Failure condition: Any of the four conventions is implemented differently in historical and Demo execution, or a same-bar reverse trade is opened.
    
    AC-B4 — Enforce position, stop and risk restrictions
    
    Given a valid Turtle signal and existing portfolio state,
    
    When the strategy proposes an entry,
    
    Then it must submit the request through TASK A, use 0.1% per-trade risk, respect 2% portfolio heat, respect the 3% daily breaker, use isolated margin and never exceed 3x leverage.
    
    The initial stop must use 2N.
    
    No pyramiding or averaging down is permitted.
    
    Measurable assertion: All entries have a valid stop, TASK A authorization and an exchange-confirmed protective stop. No second exposure increase is accepted for an existing Turtle position.
    
    Evidence to capture: Position-sizing calculations, TASK A decision identifiers, rejected repeated-entry fixtures, Demo margin and leverage confirmations, protective-stop acknowledgement.
    
    Failure condition: Risk-engine bypass, prohibited exposure addition, leverage violation, missing protection or risk-limit breach.
    
    AC-B5 — Run 1D-versus-4H comparison
    
    Given historical Binance candles for BTCUSDT and ETHUSDT over the same approved calendar period,
    
    When the historical validation runs,
    
    Then it must compare:
    
    1D house variant: Donchian(20/10), N(20), 2N stop.
    
    4H house variant: Donchian(20/10), N(20), 2N stop.
    
    Both runs must use the same instrument universe, no pyramiding, 0.1% risk per trade, common documented execution assumptions and appropriately sourced transaction costs.
    
    The daily comparison is a Stratex house benchmark, not a claim of exact video replication.
    
    Measurable assertion: Report separately for each symbol/timeframe:
    
    Trade count.
    
    Gross result.
    
    Net result after costs.
    
    Net expectancy.
    
    Profit factor.
    
    Maximum drawdown.
    
    Average holding time.
    
    Long/short breakdown.
    
    Average transaction cost.
    
    Consecutive losing trades.
    
    No profitability threshold is invented.
    
    Evidence to capture: Historical data manifest, immutable configuration for both runs, cost inputs, complete trade ledgers, side-by-side metrics and reproducibility records.
    
    Failure condition: Different unsupported cost assumptions, incomparable historical periods, omitted trades, missing net expectancy or an incorrectly represented daily backtest as the video reproduction.
    
    BLOCKED_SOURCE: Test date range, fee assumptions, funding data, slippage model and instrument conversion rules must be sourced or formally approved.
    
    AC-B6 — Complete Demo forward execution
    
    Given TASK A has passed and the 4H Turtle house variant has passed its required deterministic tests,
    
    When the module runs on Binance Futures Demo,
    
    Then it must route every entry through TASK A and record actual fills, protective stops, channel exits and stop-triggered exits.
    
    Measurable assertion: Every executed entry can be traced from the completed signal through the risk decision to the exchange fill and confirmed stop. Every exit reconciles with the exchange position state.
    
    Evidence to capture: Forward-window manifest, 4H candle IDs, strategy signals, TASK A decisions, masked exchange records, actual fills, protective-stop acknowledgements and exit reconciliation.
    
    Failure condition: Missing order records, risk-engine bypass, unconfirmed stop, unreconciled exposure or mainnet interaction.
    
    BLOCKED_SOURCE: Forward-window start/end dates, duration and required completed-trade count must be approved in the validation plan.
    
    6. Sizing
    
    Estimate: 8 worker-hours maximum.
    
    Includes:
    
    Frozen house configuration.
    
    Donchian/N calculation.
    
    Four pinned execution conventions.
    
    No-pyramiding logic.
    
    TASK A integration.
    
    Deterministic tests.
    
    1D-versus-4H backtest comparison.
    
    Demo proof instrumentation.
    
    Assumes Binance historical candle access and the existing Demo adapter are available.
    
    Missing platform capabilities must be separately identified.
    
    7. Target host
    
    Target host: Stratex-Server.
    
    The strategy runs within the Stratex daemon and uses TASK A as its mandatory authorization and risk-enforcement layer.
    
    Exact deployment service identity must be verified from the current deployment inventory.
    
    8. Live proof route
    
    Binance 4H market data → Turtle house-variant module → BC-01 to BC-04 execution policy → TASK A → Stratex execution on Stratex-Server → demo-fapi → Binance Futures Demo
    
    The 1D-versus-4H comparison is historical validation. The approved live Demo execution timeframe is 4H.
    
    No mainnet execution is permitted.
    
    9. Five-piece evidence contract
    
    Implementation identity: Commit/build identity, configuration digest, deployment identity and source-classification record.
    
    Deterministic tests: Donchian, N, breakout, exit, stop precedence, gap and no-reversal test outputs.
    
    Historical validation: 1D-versus-4H datasets, complete trade ledgers, cost sources and comparison report.
    
    Demo forward package: Signals, risk decisions, order acknowledgements, fills, protective stops and exits.
    
    Acceptance/blocker record: AC-B1–AC-B6 matrix, outstanding BLOCKED_SOURCE items and authorized acceptance.
    
    TASK C — DOUBLE VWAP RETEST RESEARCH
    
    1. Task metadata
    
    Task ID: TASK-C-STRATEX-DOUBLE-VWAP
    
    Task name: Research and specify a reproducible Double VWAP short-side strategy.
    
    Status: RESEARCH_ONLY
    
    Priority: P2, after initial TASK B research/validation work.
    
    Research reference:
    
    https://www.youtube.com/watch?v=f6c952CZ2DI
    
    Target instruments for future investigation: BTCUSDT and ETHUSDT.
    
    Candidate investigation timeframe: 15M. This remains a proposed research scope, not an established video rule.
    
    1.1 Claim
    
    When the Stratex research process examines the referenced Double VWAP Short and relevant supporting strategy sources, it must produce a source-grounded record separating video-derived facts from unverified assumptions, enumerate all missing entry, VWAP, retest, invalidation, stop and exit rules, and deliver a deterministic candidate strategy specification for review, satisfying the research acceptance criteria without submitting any trading orders or claiming that unverified rules originated in the video.
    
    1.2 Problem statement
    
    The selected video is a 59-second Short, not a full strategy demonstration or a backtest.
    
    The verified facts are limited:
    
    It presents short setups.
    
    It does not present a corresponding verified long strategy.
    
    The presenter discusses price reaching 1:1 and subsequently 1:2.
    
    It does not establish a backtested edge.
    
    The previous engineering design incorrectly added several rules that cannot be attributed to this video:
    
    Long setups.
    
    Hammer confirmation.
    
    Five-bar swing stop.
    
    Partial exit at 1R.
    
    Breakeven stop movement.
    
    Those rules must not be treated as video-derived facts.
    
    The missing state machine must be researched before a mechanical trading module is approved.
    
    1.3 Source classification
    
    Verified source facts
    
    Element | Status
    Video format | 59-second Short
    Direction | Short setups only
    Backtest | Not provided
    1:1 and 1:2 | Presenter mentions price reaching these levels
    Partial exit at 1R | Not established
    Breakeven move | Not established
    Long setup | Not established
    Hammer confirmation | Not established
    Five-bar swing stop | Not established
    VWAP session reset | Not established
    Retest expiry | Not established
    
    Former house assumptions to remove from the executable strategy specification
    
    Hammer as a long confirmation.
    
    Long-side mirrored strategy.
    
    Five-bar swing-extreme stop.
    
    A specific partial-profit fraction.
    
    Automatic breakeven movement at 1R.
    
    Treating 1R and 2R references as proof of partial exits.
    
    The previously suggested High/Low VWAP source configuration must also be verified against the source before being treated as an established rule.
    
    2. Scope in
    
    Inspect the referenced Short and supporting source material.
    
    Confirm the exact VWAP lines and their calculation sources.
    
    Research a suitable 24/7 market session convention.
    
    Document short-side decisive-break rules.
    
    Define the full breakout/retest state machine.
    
    Identify retest expiry and invalidation.
    
    Research stop placement.
    
    Clarify the meaning of the 1:1 and 1:2 references.
    
    Investigate whether partial exits or full exits are intended.
    
    Produce a deterministic candidate rules document.
    
    Produce a historical-validation plan.
    
    Record every unresolved rule as BLOCKED_SOURCE.
    
    3. Scope out
    
    Production signal-generation module.
    
    Demo entry orders.
    
    Live position management.
    
    Long-side trading implementation.
    
    Attributing hammers to the video.
    
    Attributing five-bar swing stops to the video.
    
    Attributing partial exits or breakeven movement to the video.
    
    Claiming profitability or a verified edge.
    
    Mainnet execution.
    
    4. Research questions
    
    The following items must be resolved before the task can be promoted to IMPLEMENTATION.
    
    CQ-01 — VWAP session anchor and reset
    
    Research question: What session reset should be used for a 24/7 cryptocurrency market?
    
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
    
    Research question: What exact event establishes a decisive VWAP breakout?
    
    The research must settle:
    
    Candle close versus intrabar touch.
    
    Required close distance from the VWAP boundary.
    
    Whether a candle buffer is necessary.
    
    Whether consecutive closing candles are required.
    
    Whether the breakout can occur during an existing position.
    
    Which candle becomes the reference for the subsequent retest.
    
    No arbitrary buffer or confirmation count may be invented.
    
    CQ-03 — Retest expiry in bars
    
    Research question: How long after the initial breakout can a retest remain valid?
    
    The final candidate specification must state:
    
    An exact maximum number of completed bars.
    
    What happens when expiry is exceeded.
    
    Whether a fresh breakout resets the retest window.
    
    Whether multiple retests are permitted.
    
    Until approved, the retest expiry remains unresolved.
    
    CQ-04 — Retest confirmation
    
    Research question: What exact price/candle condition confirms the retest?
    
    The research must identify whether the original short setup uses:
    
    Rejection at a VWAP boundary.
    
    A completed bearish candle.
    
    A specific candle structure.
    
    A subsequent close below a reference level.
    
    No hammer or bullish-long confirmation may be introduced as a claimed video rule.
    
    Any proposed candlestick rule must be stated as a new Stratex convention and independently validated.
    
    CQ-05 — Invalidation rule
    
    Research question: When does a previously valid breakout/retest setup stop being valid?
    
    Possible cases requiring explicit research:
    
    Close back above the relevant band.
    
    Close above the breakout reference high.
    
    Retest expiry.
    
    Opposite-side breakout.
    
    A new VWAP session.
    
    Other verified invalidation behaviour.
    
    The final design must select objective conditions rather than relying on phrases such as failed retest or weak rejection.
    
    CQ-06 — Stop placement
    
    Research question: What determines the initial short protective stop?
    
    The former five-bar swing rule is not verified.
    
    The research must establish:
    
    Whether the stop references the breakout candle.
    
    Whether it references the retest candle.
    
    Whether it references a local swing high.
    
    Whether any buffer is needed.
    
    How the stop remains compatible with TASK A's 0.1% risk sizing.
    
    The final stop formula must be mathematically deterministic.
    
    CQ-07 — Meaning of the 1:1 and 1:2 references
    
    Research question: How should the presenter's 1:1 and 1:2 references translate into position management?
    
    These references do not establish:
    
    A partial-exit percentage.
    
    Full closure at 1R.
    
    Stop movement to breakeven.
    
    Remaining-position management at 2R.
    
    Research must distinguish a target demonstration from an actual two-stage exit procedure.
    
    If partial profit-taking is proposed, its percentage must be explicitly approved as a Stratex house convention and tested.
    
    CQ-08 — Short-only versus long/short expansion
    
    Research question: Should the first approved implementation remain short-only, as shown in the source, or should a separately researched long-side strategy be developed?
    
    A long-side module cannot be added through mechanical mirroring alone without validating the assumption.
    
    CQ-09 — Historical evidence
    
    Research question: Does the resulting deterministic short-side strategy exhibit a repeatable cost-adjusted edge on Binance crypto futures data?
    
    The research must establish an appropriate validation plan, transaction-cost sources, funding treatment, sample period and out-of-sample procedure.
    
    No profitability claim may be derived from the 59-second video.
    
    5. Acceptance criteria
    
    AC-C1 — Verify and classify the source
    
    Given the referenced Short and any additional retrieved source material,
    
    When the source audit is completed,
    
    Then the research report must distinguish confirmed statements, unsupported claims and new candidate Stratex conventions.
    
    Measurable assertion: Every strategy rule in the candidate specification has an explicit provenance category. Unsupported claims are marked BLOCKED_SOURCE.
    
    Evidence to capture: Video URL, title, channel, duration, reviewed timestamps, source notes and rule-provenance table.
    
    Failure condition: The research report attributes long setups, hammers, a five-bar swing stop or partial-exit/breakeven behaviour to the Short without supporting evidence.
    
    AC-C2 — Produce the complete VWAP definition
    
    Given the verified source and Binance market-data specification,
    
    When VWAP calculation research is completed,
    
    Then the research record must define both lines, price sources, volume inputs, session anchor and reset conditions.
    
    Measurable assertion: Two independent VWAP calculation fixtures can be constructed and reproduced for a documented 24/7 session.
    
    Evidence to capture: Input OHLCV data, volume-field source, calculation formulas, session boundary and reproducibility output.
    
    Failure condition: VWAP calculations depend on an undocumented timezone, source price or volume field.
    
    BLOCKED_SOURCE: The proposed 00:00 UTC reset is not approved until its effect on the strategy is evaluated.
    
    AC-C3 — Produce a deterministic short-side state machine
    
    Given the investigated VWAP definitions and candidate breakout/retest rules,
    
    When the research team constructs the state machine,
    
    Then it must specify exact breakout, retest, expiry, invalidation and confirmation transitions.
    
    Measurable assertion: Every state transition has explicit measurable inputs and produces a deterministic result from identical candle data.
    
    Evidence to capture: State diagram, transition table, positive/negative historical fixtures and unresolved-rule register.
    
    Failure condition: Any transition depends on subjective terms, unspecified expiry or unapproved thresholds.
    
    AC-C4 — Resolve stop and 1R/2R position management
    
    Given a valid candidate short entry,
    
    When the proposed stop and exit rules are evaluated,
    
    Then the research must document one unambiguous initial-stop formula and an approved interpretation of 1R and 2R management.
    
    Measurable assertion: Candidate entry, stop distance, risk sizing, target calculations and any proposed partial quantities can be reproduced from test fixtures.
    
    Evidence to capture: Stop/target calculation examples, alternative rule comparisons, source attribution and approved house-convention decision record.
    
    Failure condition: The specification silently uses a five-bar stop, arbitrary partial percentage or breakeven rule as a video-derived fact.
    
    AC-C5 — Deliver research validation and promotion decision
    
    Given all identified candidate rules and the research evidence,
    
    When the research report is finalized,
    
    Then it must include an executable-rule proposal, cost-adjusted backtest design and explicit promotion or rejection decision.
    
    Measurable assertion: Every unresolved question has an owner/source requirement, every fixed rule has provenance, and no unapproved strategy order can be submitted.
    
    Evidence to capture: Final rule document, blocker register, historical experiment design, fee/funding/slippage source requirements and review decision.
    
    Failure condition: The task is marked IMPLEMENTATION while critical rules remain undefined or the video is presented as providing backtest proof.
    
    6. Sizing
    
    Estimate: 6 worker-hours maximum.
    
    Includes:
    
    Source audit.
    
    Rule-provenance matrix.
    
    VWAP/session research.
    
    Breakout/retest state-machine design.
    
    Stop/exit specification research.
    
    Candidate historical validation plan.
    
    Does not include production trading-code implementation or Demo execution.
    
    7. Target host
    
    Target host: Stratex-Server.
    
    Research and offline specification work may execute using the Stratex research environment.
    
    The production order-execution interface must remain disabled for this task.
    
    Exact runtime identity and deployment inventory must be verified.
    
    8. Live proof route
    
    Status: No live trading proof route.
    
    Permitted route:
    
    Binance read-only market data/historical candles → Stratex research process on Stratex-Server → VWAP/state-machine research outputs → review and approval
    
    The task must not call the entry-order execution path or create Demo positions.
    
    Promotion to Demo implementation requires:
    
    Closure of the VWAP/session source blockers.
    
    Approved deterministic short-side entry and exit specification.
    
    Explicit position-management and stop definitions.
    
    Historical validation design.
    
    TASK A integration.
    
    Mainnet execution is prohibited.
    
    9. Five-piece evidence contract
    
    Source evidence: Original Short URL, channel, duration, reviewed timestamps and supporting primary sources.
    
    Rule provenance: Video-derived facts, classic/common conventions if applicable, proposed Stratex conventions and BLOCKED_SOURCE decisions.
    
    Deterministic candidate specification: VWAP formulas, 00:00 UTC evaluation, breakout/retest transitions, expiry, invalidation and stop/exit alternatives.
    
    Research validation package: Historical data provenance, experiment plan, fee/funding/slippage sources and reproducible fixtures; no invented profitability results.
    
    Promotion decision: Research-only acceptance matrix, unresolved blockers, responsible approvals and explicit authorization or rejection of implementation.
    
    TASK D — BOLLINGER SQUEEZE + RSI RESEARCH
    
    1. Task metadata
    
    Task ID: TASK-D-STRATEX-BOLLINGER-RSI
    
    Task name: Research and formalize Bollinger breakout plus multi-bar RSI regime strategy.
    
    Status: RESEARCH_ONLY
    
    Priority: P3, after the initial TASK B validation and TASK C specification review.
    
    Research reference:
    
    https://www.youtube.com/watch?v=MduGKnBIFfU
    
    Candidate instruments: BTCUSDT, ETHUSDT and SOLUSDT.
    
    Candidate timeframe: 1H. The selected timeframe remains a Stratex research target and must not be mistaken for proof of profitability.
    
    1.1 Claim
    
    When the Stratex research process evaluates the Bollinger + RSI strategy described in the selected video and supporting sources, it must produce a mathematically deterministic candidate specification distinguishing video-derived rules from invented assumptions, define a mutually exclusive multi-bar RSI regime, investigate squeeze timing and breakout-stop behaviour, establish exit precedence and deliver a reproducible historical validation proposal without submitting trading orders or presenting unsupported ATR/squeeze-percentile rules as video-derived facts.
    
    1.2 Problem statement
    
    The previous design introduced several unsupported assumptions:
    
    ATR(14) stops.
    
    2x ATR stop multiplier.
    
    Squeeze = lowest 20% bandwidth over 120 bars.
    
    A specific combined 2R target/middle-band exit implementation without precedence.
    
    These are not established by the source video.
    
    The verified findings instead indicate:
    
    The video does not provide a backtest.
    
    Stops are beyond the breakout candle or swing.
    
    ATR is not mentioned.
    
    RSI thresholds describe a multi-bar market regime.
    
    The RSI ranges 40–80 and 20–60 overlap at 40–60.
    
    A point-in-time check inside that shared range can accept both long and short filters.
    
    The exact squeeze timing and exit precedence are undefined.
    
    The strategy must therefore remain research-only until these issues are resolved.
    
    1.3 Source classification
    
    Video-derived facts
    
    Element | Status
    Indicator family | Bollinger Bands + RSI
    Backtest shown | No
    ATR stop | Not stated
    Stop description | Beyond breakout candle/swing
    RSI interpretation | Multi-bar regime
    RSI long range | 40–80
    RSI short range | 20–60
    Squeeze percentile = lowest 20% of 120 bars | Not established
    Squeeze timing | Undefined
    Combined 2R/middle-band exit precedence | Undefined
    
    The original source must be used to confirm exact calculation settings before these are promoted to frozen executable parameters.
    
    Former house assumptions to remove from the video-derived strategy
    
    ATR(14).
    
    2x ATR stop.
    
    Lowest-20%-of-120-bars squeeze definition.
    
    Treating RSI as a single-candle point check.
    
    Treating a 2R target and middle-band exit as having a self-evident precedence.
    
    Those assumptions cannot be attributed to the video.
    
    2. Scope in
    
    Research Bollinger(20,2), subject to source confirmation.
    
    Research RSI(14), subject to source confirmation.
    
    Research the 40–80 and 20–60 directional regime ranges.
    
    Define RSI as a multi-bar condition.
    
    Resolve the overlap between RSI 40–60.
    
    Investigate the mathematical squeeze definition.
    
    Resolve whether squeeze qualification is on bar t-1 or the breakout bar.
    
    Determine the breakout confirmation rule.
    
    Research stops beyond the breakout candle/swing.
    
    Investigate 2R target and middle-band exit precedence.
    
    Design reproducible historical experiments.
    
    Document all unverified specifications as BLOCKED_SOURCE.
    
    3. Scope out
    
    Production signal-generation module.
    
    Demo entry orders.
    
    ATR-based stop implementation attributed to the source.
    
    A hardcoded 20%-of-120 squeeze rule.
    
    Point-in-time RSI-only entry decisions.
    
    Arbitrary exit precedence.
    
    Claiming backtested profitability based on the video.
    
    Mainnet execution.
    
    4. Research questions
    
    DQ-01 — Confirm exact Bollinger and RSI settings
    
    Research question: Does the primary source definitively specify Bollinger(20,2) and RSI(14)?
    
    If confirmed, record these settings as video-derived.
    
    If not, maintain them as candidates requiring explicit Stratex approval.
    
    The indicator implementation must also resolve:
    
    Bollinger standard-deviation convention.
    
    Standard-deviation calculation window.
    
    Price source.
    
    RSI averaging convention.
    
    Candle completion requirements.
    
    No source value may be replaced with an undocumented library default.
    
    DQ-02 — Define the squeeze mathematically
    
    Research question: What exactly constitutes a squeeze in the original strategy?
    
    The earlier rule:
    
    bandwidth in lowest 20% of previous 120 bars
    
    is not verified and must be removed from the attributed strategy.
    
    The research must compare possible definitions, such as:
    
    Absolute bandwidth threshold.
    
    Relative bandwidth contraction.
    
    Historical percentile-based contraction.
    
    Consecutive low-volatility conditions.
    
    If a percentile method is proposed as a new Stratex house convention, its lookback and percentile threshold must be explicitly selected and validated independently.
    
    No arbitrary 20/120 setting may be silently retained.
    
    DQ-03 — Resolve squeeze timing
    
    Research question: Must the squeeze be present:
    
    On the candle immediately before the breakout (t-1)?
    
    On the breakout candle (t)?
    
    Across a specified multi-bar window?
    
    Or during a defined recent lookback period?
    
    The eventual specification must identify the exact eligible breakout window and expiry.
    
    A breakout must not qualify merely because a historical squeeze occurred at an unspecified time.
    
    DQ-04 — Correct RSI regime interpretation
    
    Research question: How should RSI 40–80 and 20–60 be evaluated as mutually exclusive multi-bar directional regimes?
    
    The previous point-in-time implementation is rejected.
    
    The ranges overlap:
    
    [40,80] ∩ [20,60] = [40,60]
    
    Consequently, one RSI value between 40 and 60 can satisfy both point checks.
    
    The strategy must not classify the same market state as simultaneously bullish and bearish.
    
    Research must determine:
    
    The number of completed bars required for regime confirmation.
    
    Whether confirmation requires all bars or a specified proportion of bars.
    
    How the direction of the RSI regime is determined.
    
    How the shared 40–60 region is treated.
    
    Whether a neutral regime exists.
    
    Whether long and short transitions require separate confirmation.
    
    How regime changes affect an existing position.
    
    How regime state is preserved across candle boundaries.
    
    Mandatory research output: A mutually exclusive state table with long, short and, if necessary, neutral states.
    
    The final implementation must define a multi-bar directional condition rather than a point-in-time RSI-range test.
    
    The exact consecutive-bar count or persistence requirement must be researched and approved, not invented here.
    
    DQ-05 — Define long/short breakout confirmation
    
    Research question: What constitutes a qualifying breakout?
    
    The research must specify:
    
    Whether a completed close beyond the upper/lower band is mandatory.
    
    Whether intrabar touches count.
    
    Whether the breakout candle must also satisfy a volatility-expansion condition.
    
    Whether the squeeze state must already be confirmed.
    
    Whether the RSI regime must exist before or can be confirmed on the breakout candle.
    
    How duplicate signals are handled.
    
    All conditions must be executable without discretionary interpretation.
    
    DQ-06 — Define stop placement without inventing ATR
    
    Research question: How exactly is the stop placed beyond the breakout candle or swing?
    
    The source describes this kind of stop but does not establish a universal formula.
    
    The research must determine:
    
    Which breakout candle or swing is referenced.
    
    Whether the candle extreme or an identified prior swing is used.
    
    Whether an additional buffer is required.
    
    How a swing is objectively detected.
    
    Whether the stop can be placed on the other side of the breakout candle if the candle is unusually large.
    
    How TASK A sizes the position from the resulting stop distance.
    
    No ATR(14) stop or 2x ATR multiplier may be attributed to the video.
    
    DQ-07 — Resolve exit precedence
    
    Research question: If the strategy uses a 2R target and a middle-Bollinger-band close exit, which one takes precedence?
    
    The research must examine:
    
    Stop triggered before target.
    
    Target and middle-band condition occurring within the same candle.
    
    Middle-band close after target activation.
    
    Partial versus complete target execution.
    
    Gap behaviour.
    
    Exchange-confirmed execution versus historical OHLC assumptions.
    
    The eventual strategy must have a single explicit event-ordering policy.
    
    The previous design's simultaneous 2R/middle-band rules are not considered implementation-ready until this is settled.
    
    DQ-08 — Historical validation
    
    Research question: Does the fully defined Bollinger + RSI regime strategy demonstrate a reproducible cost-adjusted edge?
    
    The experiment must:
    
    Use historical Binance data.
    
    Freeze all parameters before out-of-sample evaluation.
    
    Include BTCUSDT, ETHUSDT and SOLUSDT only if their inclusion is approved.
    
    Include sourced execution costs.
    
    Examine different market regimes.
    
    Compare the main RSI-filtered model with a no-RSI ablation.
    
    Isolate the effect of squeeze definition and regime persistence where practical.
    
    Avoid selecting a parameter configuration solely because it maximizes historical performance.
    
    No profitability claim can be derived from the source video because it supplies no backtest evidence.
    
    5. Acceptance criteria
    
    AC-D1 — Produce an evidence-backed indicator specification
    
    Given the referenced video and authoritative indicator definitions,
    
    When indicator research is complete,
    
    Then the research document must identify confirmed settings, unverified settings and candidate house conventions.
    
    Measurable assertion: Every period, price source and calculation method is assigned to a provenance category. No unsupported ATR or squeeze-percentile setting remains attributed to the video.
    
    Evidence to capture: Video URL, review timestamps, indicator definition references, formula descriptions and source-provenance table.
    
    Failure condition: ATR(14), 2x ATR or a 20/120 percentile definition is presented as a verified source rule without evidence.
    
    AC-D2 — Resolve the multi-bar RSI regime
    
    Given RSI observations and the candidate 40–80 and 20–60 thresholds,
    
    When the regime specification is evaluated,
    
    Then it must produce mutually exclusive bullish, bearish and optional neutral states from multi-bar conditions.
    
    Measurable assertion: No sequence of RSI observations can produce simultaneous long and short eligibility. The state table explicitly handles values in the overlapping 40–60 region and regime transitions.
    
    Evidence to capture: RSI sequence fixtures, directional state table, transition examples, overlap tests and unresolved parameter register.
    
    Failure condition: A single RSI value between 40 and 60 passes both directions, or the regime is still calculated from one point-in-time reading.
    
    BLOCKED_SOURCE: Required multi-bar count, persistence threshold, transition rule and neutral-zone behaviour must be approved.
    
    AC-D3 — Resolve squeeze mathematics and timing
    
    Given the source description and historical Bollinger bandwidth sequences,
    
    When squeeze research is complete,
    
    Then the research report must specify the squeeze formula, qualification window and relationship between the squeeze and breakout candle.
    
    Measurable assertion: Every candidate squeeze definition generates a reproducible boolean result from a documented input window; the t-1/t ambiguity is addressed explicitly.
    
    Evidence to capture: Bandwidth fixtures, candidate squeeze calculations, t-1/t timing examples, candidate parameter comparison and source record.
    
    Failure condition: The strategy uses an undocumented 20/120 rule or permits breakout signals based on an unspecified historical squeeze.
    
    AC-D4 — Resolve stop and exit behaviour
    
    Given a candidate breakout and position,
    
    When initial protection and target/exit decisions are researched,
    
    Then the report must define a reproducible stop beyond the breakout candle or selected swing and a single event-precedence policy for the relevant exits.
    
    Measurable assertion: Stop calculations and same-candle event-order cases can be evaluated from deterministic fixtures. No ATR-based stop is claimed without independent approval.
    
    Evidence to capture: Entry/stop examples, swing-definition proposals, target examples, same-bar collision fixtures and selected precedence recommendation.
    
    Failure condition: Stop placement remains subjective or target/middle-band exits can conflict without an explicit resolution.
    
    AC-D5 — Deliver historical validation and promotion decision
    
    Given all proposed indicator, squeeze, RSI, stop and exit rules,
    
    When the research report is finalized,
    
    Then it must provide a reproducible backtest plan with an RSI ablation and cost-source requirements, together with a recommendation to promote, revise or reject the strategy.
    
    Measurable assertion:
    
    The report must specify:
    
    Frozen parameter set.
    
    Historical data source.
    
    Testing and out-of-sample periods.
    
    Cost and funding inputs.
    
    Main RSI-filtered model.
    
    No-RSI ablation.
    
    Trade-level and aggregate metrics.
    
    Reproducibility procedure.
    
    No unsupported profitability result may be reported.
    
    Evidence to capture: Experiment plan, configuration candidates, data requirements, cost-source list, paired test design and promotion decision.
    
    Failure condition: The strategy is promoted to IMPLEMENTATION with unresolved RSI, squeeze or exit rules, or without a defined cost-adjusted validation protocol.
    
    6. Sizing
    
    Estimate: 7 worker-hours maximum.
    
    Includes:
    
    Source audit.
    
    Indicator specification.
    
    Multi-bar RSI state-machine research.
    
    Squeeze definition and timing analysis.
    
    Stop/exit precedence research.
    
    Historical validation and ablation design.
    
    Promotion decision record.
    
    Does not include production trading-code implementation or Demo order execution.
    
    7. Target host
    
    Target host: Stratex-Server.
    
    Research and offline analysis run in the Stratex research environment.
    
    No production order-execution route may be enabled by this task.
    
    Exact runtime identity must be verified against deployment inventory.
    
    8. Live proof route
    
    Status: No live trading proof route.
    
    Permitted route:
    
    Binance read-only historical/market data → Stratex research process on Stratex-Server → Bollinger/RSI regime analysis → reproducible research outputs → review
    
    No trading signals may be submitted to the exchange for execution through this research task.
    
    Promotion to a Demo implementation requires:
    
    Source-backed Bollinger/RSI settings.
    
    Approved mutually exclusive multi-bar RSI regime.
    
    Approved squeeze formula and timing.
    
    Approved breakout and stop rules.
    
    Approved target/middle-band event precedence.
    
    Historical cost-adjusted validation plan.
    
    TASK A integration.
    
    Mainnet execution is prohibited.
    
    9. Five-piece evidence contract
    
    Source evidence: Original video URL, channel, duration, reviewed timestamps, verified facts and indicator sources.
    
    Indicator and regime specification: Bollinger/RSI definitions, multi-bar RSI state machine, overlap resolution and source classifications.
    
    Squeeze and execution research: Squeeze formulas, t-1/t alternatives, breakout rules, stop alternatives and exit-precedence cases.
    
    Historical validation package: Data provenance, out-of-sample design, cost/funding sources, RSI ablation plan and reproducibility requirements.
    
    Promotion/blocker record: AC-D1–AC-D5 results, unresolved BLOCKED_SOURCE register, reviewer decision and explicit authorization or rejection of implementation.
    
    CROSS-TASK RELEASE AND DEPENDENCY POLICY
    
    1. Revised task ordering
    
    Order | Task | Status | Release condition
    1 | TASK A — Shared risk engine | IMPLEMENTATION prerequisite | Risk controls pass Demo proof
    2 | TASK B — Turtle house variant | IMPLEMENTATION | Source classification, pinned conventions, backtesting and Demo proof
    3 | TASK C — Double VWAP | RESEARCH_ONLY | Complete source-grounded short-side specification
    4 | TASK D — Bollinger + RSI | RESEARCH_ONLY | Complete multi-bar RSI, squeeze, stop and exit specification
    
    TASK C and TASK D are not authorized to submit Demo trade entries in their current status.
    
    2. Consolidated source blockers
    
    ID | Task | Outstanding question
    BS-B01 | B | Historical date range and market-data provenance
    BS-B02 | B | Verified fee, funding and slippage inputs
    BS-B03 | B | Demo forward-window duration and acceptance sample
    BS-C01 | C | VWAP price source and volume-field verification
    BS-C02 | C | 00:00 UTC daily reset approval
    BS-C03 | C | Decisive-break definition
    BS-C04 | C | Retest expiry in completed bars
    BS-C05 | C | Retest confirmation and invalidation
    BS-C06 | C | Stop placement formula
    BS-C07 | C | 1:1/1:2 and partial-exit interpretation
    BS-C08 | C | Long-side strategy authorization or short-only decision
    BS-C09 | C | Historical backtest and transaction-cost specification
    BS-D01 | D | Verified Bollinger and RSI calculations
    BS-D02 | D | Multi-bar RSI persistence and overlap resolution
    BS-D03 | D | Squeeze formula and percentile/threshold choice
    BS-D04 | D | Squeeze timing relative to breakout
    BS-D05 | D | Breakout confirmation
    BS-D06 | D | Breakout candle/swing stop formula
    BS-D07 | D | 2R/middle-band exit precedence
    BS-D08 | D | Historical cost-adjusted test and ablation design
    
    3. Global safety and deployment invariants
    
    All eventual executable strategies must:
    
    Pass through the single TASK A risk engine.
    
    Use 0.1% risk per trade.
    
    Respect 2% maximum portfolio heat.
    
    Halt at 3% daily loss.
    
    Use no more than 3x leverage.
    
    Use isolated margin.
    
    Require exchange-confirmed protective stops.
    
    Prohibit martingale and averaging down.
    
    Record actual Demo exchange acknowledgements and fills.
    
    Never treat unconfirmed exchange actions as successful.
    
    Never execute against Binance mainnet.
    
    4. Final acceptance policy
    
    A research task cannot become an implementation task merely because its missing rules have been filled with plausible numbers.
    
    A rule must be either:
    
    Verified from the primary source.
    
    Grounded in a documented established convention.
    
    Explicitly approved as a new Stratex house convention and tested.
    
    No performance claim is acceptable without reproducible historical evidence, transaction costs and out-of-sample validation.
    
    Final status:
    
    TASK B: Eligible for engineering implementation under the explicitly labelled Turtle house variant.
    
    TASK C: Research only; no Demo trading authorization.
    
    TASK D: Research only; no Demo trading authorization.
    
    The shared Stratex risk limits remain unchanged and apply to every future executable strategy.
    
    Final engineering disposition
    
    The critical correction is that TASK B is the only one of these three authorized for implementation now (subject to TASK A). TASK C and TASK D should not be converted into trading modules just to meet a development schedule.
    
    This prevents three different problems: misrepresenting the Turtle video, inventing an executable Double VWAP strategy from a 59-second Short, and treating overlapping RSI conditions as independent directional signals.
    
    --- VERBATIM CHATGPT REPLY ENDS ---
    
    The conversation tab (t2) is left open for review.Done. The challenge round was completed in the same ChatGPT conversation "Crypto Strategy Research" (https://chatgpt.com/c/6b126648-6380-83e8-9e16-8877ccf9f9d9). Note: the previous tab (t1) had been closed after the last report, so I reopened the same conversation URL in a new tab (t2), confirmed Thinking mode was ON (the "Think" button showed pressed), and sent the cross-review brief as ONE message. ChatGPT revised the three task designs and returned a complete reply. Its decisions:

- TASK B — Turtle: remains IMPLEMENTATION, but explicitly reclassified as a documented house variant (not a reproduction of the video's system), with the four undefined execution details pinned as house conventions BC-01–BC-04 (completed-candle close breakout, Wilder-style N smoothing with alpha = 1/20, completed-candle close exit, stop precedence with no same-bar reversal), honest source labelling (video-derived vs classic Turtle convention vs house deviations: 4H, System-1-only, no pyramiding, 0.1% risk), and a 1D-vs-4H comparison run added (AC-B5). Sizing raised to 8 worker-hours.
- TASK C — Double VWAP: DOWNGRADED to RESEARCH_ONLY (6 worker-hours, no live trading proof route, no Demo entry orders). The 59-second Short supports only short setups; long setups, hammers, the 5-bar swing stop and 1R partial + breakeven were removed as video attributions, and the missing rules became research questions CQ-01–CQ-09 (VWAP anchor/reset, decisive-break definition, retest expiry, confirmation, invalidation, stop placement, 1:1/1:2 meaning, short-only vs long expansion, historical evidence).
- TASK D — Bollinger + RSI: DOWNGRADED to RESEARCH_ONLY (7 worker-hours, no live trading proof route). ATR(14)/2x ATR stops and the lowest-20%-of-120-bars squeeze rule were removed as video attributions; the RSI overlap flaw (40–60 passes both long and short point checks) is fixed by requiring a mutually exclusive multi-bar RSI regime (DQ-04), plus research questions on squeeze mathematics/timing (bar t-1 vs breakout bar), breakout-candle/swing stops, and 2R vs middle-band exit precedence.

All risk limits unchanged (0.1% per trade, 2% max portfolio heat, 3% daily-loss breaker, 3x max leverage, isolated margin, demo only). A consolidated blocker register (BS-B01–BS-B03, BS-C01–BS-C09, BS-D01–BS-D08) and a final acceptance policy are included. The revised task records are carried VERBATIM below in a single report (the reply is under the 50–70KB chunk threshold, so no chunking was needed).

--- VERBATIM CHATGPT REPLY BEGINS ---

Revision decision:

TASK B — Turtle: Remains IMPLEMENTATION, but is explicitly classified as a house variant, not a reproduction of the video's complete strategy. The four execution ambiguities are pinned as documented house conventions.

TASK C — Double VWAP: Downgraded to RESEARCH_ONLY. The 59-second Short does not establish enough of a complete trading system to justify production implementation.

TASK D — Bollinger + RSI: Downgraded to RESEARCH_ONLY. Its squeeze definition, RSI regime interpretation and exit mechanics need research before implementation.

The shared risk specification remains unchanged: 0.1% per trade, 2% maximum portfolio heat, 3% daily-loss breaker, 3x maximum leverage, isolated margin, Binance Demo only.

STRATEX — REVISED STRATEGY IMPLEMENTATION TASK RECORDS

Cross-review revision: 04 December 2026

Tasks: TASK B — Turtle Donchian; TASK C — Double VWAP Retest; TASK D — Bollinger Squeeze + RSI.

Deployment target: Stratex-Server.

Trading environment: Binance USDⓈ-M Futures Demo (demo-fapi).

Shared dependency: TASK A — Central Risk Engine.

REVISION SUMMARY

Task | Revised status | Decision
TASK B — Turtle Donchian | IMPLEMENTATION | Implement a documented house variant, with 1D-versus-4H validation
TASK C — Double VWAP | RESEARCH_ONLY | Investigate missing rules before writing an executable strategy
TASK D — Bollinger + RSI | RESEARCH_ONLY | Investigate indicator/regime/exit ambiguities before implementation

Mandatory shared risk specification

Any strategy subsequently approved for Demo execution must use TASK A and preserve:

Risk per trade: 0.1%.

Maximum portfolio heat: 2%.

Daily-loss circuit-breaker: 3%.

Maximum leverage: 3x.

Isolated margin.

Confirmed stop-loss for every open position.

No martingale.

No averaging down.

No grid doubling.

Explicit re-arm after the 3% daily breaker.

Binance Demo only.

Research-only tasks cannot submit entry orders. Their eventual promotion to IMPLEMENTATION requires source-gate closure and TASK A integration.

TASK B — TURTLE DONCHIAN HOUSE VARIANT

1. Task metadata

Task ID: TASK-B-STRATEX-TURTLE-DONCHIAN

Task name: Implement and validate the Turtle System-1-channel house variant.

Status: IMPLEMENTATION

Priority: P1, after TASK A.

Target instruments: BTCUSDT and ETHUSDT.

Primary execution timeframe: 4H.

Comparison timeframe: 1D.

Target execution environment: Binance USDⓈ-M Futures Demo (demo-fapi).

1.1 Claim

When the Stratex daemon evaluates BTCUSDT or ETHUSDT completed 4H candles using the approved 20/10 Donchian channel variant, the specified ATR/N calculation and the pinned execution conventions, the Turtle module must generate deterministic long/short entry and exit decisions, maintain the prescribed protective stop, prevent pyramiding and route all entries through TASK A, satisfying the 0.1% per-trade risk limit, 2% portfolio heat limit, 3% daily-loss breaker and 3x leverage ceiling, without discretionary signals, averaging down or same-bar reversal.

1.2 Problem statement

The previously proposed Turtle module was incorrectly presented too close to the selected video's system.

The verified video facts establish that the creator:

Backtested DAILY bars.

Used SPY, QQQ, BTC-USD and ETH-USD.

Ran System 1 (20/10) and System 2 (55/20) together.

Used four-unit pyramiding.

Used 1% risk per unit.

Did not state that ATR period 20 was the implementation used.

Therefore, the earlier 4H, no-pyramiding, System-1-only implementation must be honestly classified as a house variant.

The engineering implementation must distinguish:

Video-derived facts.

Classic Turtle conventions.

Explicit Stratex house deviations.

Execution conventions selected to eliminate ambiguity.

It must also compare daily and 4H performance rather than assume that the lower timeframe improves the strategy.

1.3 Source classification

A. Video-derived facts

Source video:

https://www.youtube.com/watch?v=dk9c7jC3VO4

The following are attributed to the video:

Property | Verified video fact
Historical timeframe | Daily
Instruments | SPY, QQQ, BTC-USD, ETH-USD
System 1 | 20/10
System 2 | 55/20
Systems | Run together
Pyramiding | Four units
Unit risk | 1% per unit
ATR period 20 | Not stated
Breakout trigger semantics | Not established
Exit trigger timing | Not established
ATR smoothing method | Not established
Same-bar collision policy | Not established

The video is the research reference, not an authority for the Stratex execution conventions below.

B. Classic Turtle conventions

The following are identified as classic Turtle conventions, not as additional verified statements from the video:

System 1 uses 20-bar breakout entry and 10-bar opposite-channel exit.

System 2 uses 55-bar breakout entry and 20-bar opposite-channel exit.

N represents a smoothed True Range measure.

The classic initial stop uses 2N.

Classic Turtle position management can pyramid into winning positions using N-based increments.

Classic Turtle sizing uses unit-based risk allocation.

The Stratex implementation uses the 20/10 channel structure and 2N stop concept. It does not implement the original multi-system/pyramiding portfolio.

C. Stratex house deviations

Deviation | Stratex decision | Reason
4H primary timeframe | Use 4H | Intended intraday-to-short-swing application
1D comparison | Also test daily | Identify whether the 4H adaptation changes performance
System 1 channel variant only | 20/10 only | Isolate one system and avoid simultaneous system interactions
No System 2 execution | Exclude 55/20 from production execution | Keep the initial module's scope controlled
No pyramiding | One position per instrument | Respect risk controls and eliminate exposure additions
0.1% risk per trade | Override video risk | Preserve mandatory Stratex risk policy
Binance USDT perpetuals | BTCUSDT/ETHUSDT | Match intended Binance Demo execution environment
Explicit breakout/exit conventions | Defined below | Make backtests and execution reproducible

The implementation must not call itself a faithful reproduction of the original video's complete strategy.

It should be labelled:

Turtle System-1-channel house variant — 4H primary, 1D comparator, no pyramiding.

The classic System 1 skip-filter rule must not be silently assumed. This initial variant uses the specified channel rules without that additional filter and must be labelled accordingly. A separate research comparison may investigate the effect of adding the classic skip filter.

2. Scope in

BTCUSDT and ETHUSDT.

Binance USDⓈ-M Futures Demo only.

Primary 4H execution.

Additional 1D historical comparison.

Donchian(20) entry channel.

Donchian(10) exit channel.

ATR/N period 20.

Initial stop distance: 2N.

Long and short.

One open Turtle position per instrument.

No pyramiding.

No averaging down.

Completed-candle signal processing.

Central TASK A integration.

Historical backtesting with cost-adjusted net expectancy.

1D-versus-4H comparison.

Demo forward execution on the approved 4H configuration.

Actual exchange fill, position and stop records.

3. Scope out

System 2 production execution.

Four-unit pyramiding.

1% risk per unit.

Additional symbols.

Mainnet execution.

Intrabar discretionary entries.

Martingale.

Averaging down.

Grid doubling.

Unverified ATR or transaction-cost assumptions.

Claims of reproducing the complete source video's performance.

4. Pinned execution conventions

The following four choices are explicit Stratex HOUSE CONVENTIONS. They are not attributed to the video.

BC-01 — Breakout trigger

Convention: Completed-candle close breakout.

Donchian channels are calculated from the preceding completed bars, excluding the candle currently being evaluated.

Long:

current_completed_close > previous_20_bar_highest_high

Short:

current_completed_close < previous_20_bar_lowest_low

A touch of the channel boundary without a completed close beyond it does not create a signal.

Execution:

Historical backtest: enter at the following bar open, subject to modeled costs and gap handling.

Live Demo: submit the authorized entry after the 4H candle is confirmed complete.

No intrabar breakout orders are permitted in this variant.

BC-02 — ATR/N smoothing

Convention: Twenty-period smoothed True Range using recursive Wilder-style smoothing with alpha = 1/20.

True Range:

TR = max(high - low, abs(high - previous_close), abs(low - previous_close))

Initialization:

N_initial = SMA(first 20 TR values)

Subsequent calculation:

N_t = (19 × N_previous + TR_t) / 20

This is the selected implementation convention for the Turtle N calculation.

The video does not establish the ATR period or smoothing implementation. The 20-period setting is explicitly the Stratex convention, informed by the classic 20-day Turtle N approach.

For the 4H implementation, the calculation uses 20 completed 4H bars.

For the daily comparison, the calculation uses 20 completed daily bars.

The 4H result must not be described as a 20-day ATR.

BC-03 — Exit trigger timing

Convention: Completed-candle close beyond the opposite Donchian(10) boundary.

Long exit:

current_completed_close < lowest_low(previous 10 completed bars)

Short exit:

current_completed_close > highest_high(previous 10 completed bars)

The opposite channel is calculated excluding the candle currently being evaluated.

Historical execution occurs at the following bar open, subject to documented gap and transaction-cost handling.

Live Demo execution is submitted after candle completion.

An intrabar touch alone does not trigger the Donchian channel exit. The independently active protective stop remains effective intrabar.

BC-04 — Same-bar collision and flip policy

Convention: Protective stop has precedence over a channel-based exit or opposite-direction signal occurring within the same candle.

Rules:

The initial protective stop is active immediately after the entry fill and successful stop confirmation.

If the stop is touched during a candle, the protective stop takes precedence over a channel exit evaluated on that same candle.

If the candle opens beyond the stop, historical simulated execution uses the adverse opening price rather than assuming an execution at the better stop price.

Otherwise, the stop-level execution is used before applicable execution costs.

If the position exits during a candle, an opposite-direction signal from that same candle cannot open a reversal position.

The module must wait for the next completed candle to evaluate a new entry after becoming flat.

No simultaneous long and short Turtle positions are permitted in this variant.

An exchange-confirmed stop execution takes precedence in live position reconciliation.

This policy must be implemented identically in the historical engine and its documented live execution equivalent.

5. Acceptance criteria

AC-B1 — Source classification and frozen strategy configuration

Given the verified research facts and the Stratex house specification,

When the Turtle module is configured and deployed,

Then the implementation must carry the correct source classifications and must identify itself as a System-1-channel house variant.

Measurable assertion:

The module declares 20/10 channels.

It declares the 4H primary timeframe and 1D comparison.

It declares no pyramiding.

It declares no System 2 production execution.

It declares ATR/N(20) as a Stratex convention, not a verified video setting.

It declares the 0.1% Stratex risk limit, not the video's 1% risk/unit.

It records the Binance instrument deviation from the video's tested asset universe.

Evidence to capture: Frozen configuration, source-classification record, video reference, build identity and strategy metadata.

Failure condition: The module presents the 4H/no-pyramiding/System-1-channel configuration as an exact reproduction of the video's combined strategy.

AC-B2 — Deterministic Donchian and N calculations

Given completed Binance candles for BTCUSDT and ETHUSDT,

When indicator calculations run on either 4H or 1D data,

Then the module must calculate the specified Donchian(20), Donchian(10) and N(20) values using the selected conventions.

Measurable assertion:

Entry and exit channel values match deterministic fixtures.

Current incomplete bars are excluded.

N initialization uses the approved seed.

Subsequent N values use the stated recurrence.

Identical historical inputs produce reproducible indicator outputs.

Evidence to capture: OHLCV fixtures, channel calculations, True Range values, initial N and subsequent N calculations, reproducibility report.

Failure condition: Wrong lookback, smoothing method, incomplete-bar contamination or irreproducible results.

AC-B3 — Enforce the four execution conventions

Given the frozen house configuration,

When the module evaluates breakout, exit, protective-stop and reversal conditions,

Then BC-01 through BC-04 must determine the result without discretionary interpretation.

Measurable assertion:

Intrabar-only breakout touches are rejected.

Completed-candle breakouts are accepted.

Channel exits occur only on the defined completed-candle close.

Protective stops take precedence in same-bar collisions.

No same-bar reversal is accepted.

Evidence to capture: Positive and negative breakout fixtures, channel-exit fixtures, stop-gap fixtures, same-bar collision tests, opposite-signal tests and event-order logs.

Failure condition: Any of the four conventions is implemented differently in historical and Demo execution, or a same-bar reverse trade is opened.

AC-B4 — Enforce position, stop and risk restrictions

Given a valid Turtle signal and existing portfolio state,

When the strategy proposes an entry,

Then it must submit the request through TASK A, use 0.1% per-trade risk, respect 2% portfolio heat, respect the 3% daily breaker, use isolated margin and never exceed 3x leverage.

The initial stop must use 2N.

No pyramiding or averaging down is permitted.

Measurable assertion: All entries have a valid stop, TASK A authorization and an exchange-confirmed protective stop. No second exposure increase is accepted for an existing Turtle position.

Evidence to capture: Position-sizing calculations, TASK A decision identifiers, rejected repeated-entry fixtures, Demo margin and leverage confirmations, protective-stop acknowledgement.

Failure condition: Risk-engine bypass, prohibited exposure addition, leverage violation, missing protection or risk-limit breach.

AC-B5 — Run 1D-versus-4H comparison

Given historical Binance candles for BTCUSDT and ETHUSDT over the same approved calendar period,

When the historical validation runs,

Then it must compare:

1D house variant: Donchian(20/10), N(20), 2N stop.

4H house variant: Donchian(20/10), N(20), 2N stop.

Both runs must use the same instrument universe, no pyramiding, 0.1% risk per trade, common documented execution assumptions and appropriately sourced transaction costs.

The daily comparison is a Stratex house benchmark, not a claim of exact video replication.

Measurable assertion: Report separately for each symbol/timeframe:

Trade count.

Gross result.

Net result after costs.

Net expectancy.

Profit factor.

Maximum drawdown.

Average holding time.

Long/short breakdown.

Average transaction cost.

Consecutive losing trades.

No profitability threshold is invented.

Evidence to capture: Historical data manifest, immutable configuration for both runs, cost inputs, complete trade ledgers, side-by-side metrics and reproducibility records.

Failure condition: Different unsupported cost assumptions, incomparable historical periods, omitted trades, missing net expectancy or an incorrectly represented daily backtest as the video reproduction.

BLOCKED_SOURCE: Test date range, fee assumptions, funding data, slippage model and instrument conversion rules must be sourced or formally approved.

AC-B6 — Complete Demo forward execution

Given TASK A has passed and the 4H Turtle house variant has passed its required deterministic tests,

When the module runs on Binance Futures Demo,

Then it must route every entry through TASK A and record actual fills, protective stops, channel exits and stop-triggered exits.

Measurable assertion: Every executed entry can be traced from the completed signal through the risk decision to the exchange fill and confirmed stop. Every exit reconciles with the exchange position state.

Evidence to capture: Forward-window manifest, 4H candle IDs, strategy signals, TASK A decisions, masked exchange records, actual fills, protective-stop acknowledgements and exit reconciliation.

Failure condition: Missing order records, risk-engine bypass, unconfirmed stop, unreconciled exposure or mainnet interaction.

BLOCKED_SOURCE: Forward-window start/end dates, duration and required completed-trade count must be approved in the validation plan.

6. Sizing

Estimate: 8 worker-hours maximum.

Includes:

Frozen house configuration.

Donchian/N calculation.

Four pinned execution conventions.

No-pyramiding logic.

TASK A integration.

Deterministic tests.

1D-versus-4H backtest comparison.

Demo proof instrumentation.

Assumes Binance historical candle access and the existing Demo adapter are available.

Missing platform capabilities must be separately identified.

7. Target host

Target host: Stratex-Server.

The strategy runs within the Stratex daemon and uses TASK A as its mandatory authorization and risk-enforcement layer.

Exact deployment service identity must be verified from the current deployment inventory.

8. Live proof route

Binance 4H market data → Turtle house-variant module → BC-01 to BC-04 execution policy → TASK A → Stratex execution on Stratex-Server → demo-fapi → Binance Futures Demo

The 1D-versus-4H comparison is historical validation. The approved live Demo execution timeframe is 4H.

No mainnet execution is permitted.

9. Five-piece evidence contract

Implementation identity: Commit/build identity, configuration digest, deployment identity and source-classification record.

Deterministic tests: Donchian, N, breakout, exit, stop precedence, gap and no-reversal test outputs.

Historical validation: 1D-versus-4H datasets, complete trade ledgers, cost sources and comparison report.

Demo forward package: Signals, risk decisions, order acknowledgements, fills, protective stops and exits.

Acceptance/blocker record: AC-B1–AC-B6 matrix, outstanding BLOCKED_SOURCE items and authorized acceptance.

TASK C — DOUBLE VWAP RETEST RESEARCH

1. Task metadata

Task ID: TASK-C-STRATEX-DOUBLE-VWAP

Task name: Research and specify a reproducible Double VWAP short-side strategy.

Status: RESEARCH_ONLY

Priority: P2, after initial TASK B research/validation work.

Research reference:

https://www.youtube.com/watch?v=f6c952CZ2DI

Target instruments for future investigation: BTCUSDT and ETHUSDT.

Candidate investigation timeframe: 15M. This remains a proposed research scope, not an established video rule.

1.1 Claim

When the Stratex research process examines the referenced Double VWAP Short and relevant supporting strategy sources, it must produce a source-grounded record separating video-derived facts from unverified assumptions, enumerate all missing entry, VWAP, retest, invalidation, stop and exit rules, and deliver a deterministic candidate strategy specification for review, satisfying the research acceptance criteria without submitting any trading orders or claiming that unverified rules originated in the video.

1.2 Problem statement

The selected video is a 59-second Short, not a full strategy demonstration or a backtest.

The verified facts are limited:

It presents short setups.

It does not present a corresponding verified long strategy.

The presenter discusses price reaching 1:1 and subsequently 1:2.

It does not establish a backtested edge.

The previous engineering design incorrectly added several rules that cannot be attributed to this video:

Long setups.

Hammer confirmation.

Five-bar swing stop.

Partial exit at 1R.

Breakeven stop movement.

Those rules must not be treated as video-derived facts.

The missing state machine must be researched before a mechanical trading module is approved.

1.3 Source classification

Verified source facts

Element | Status
Video format | 59-second Short
Direction | Short setups only
Backtest | Not provided
1:1 and 1:2 | Presenter mentions price reaching these levels
Partial exit at 1R | Not established
Breakeven move | Not established
Long setup | Not established
Hammer confirmation | Not established
Five-bar swing stop | Not established
VWAP session reset | Not established
Retest expiry | Not established

Former house assumptions to remove from the executable strategy specification

Hammer as a long confirmation.

Long-side mirrored strategy.

Five-bar swing-extreme stop.

A specific partial-profit fraction.

Automatic breakeven movement at 1R.

Treating 1R and 2R references as proof of partial exits.

The previously suggested High/Low VWAP source configuration must also be verified against the source before being treated as an established rule.

2. Scope in

Inspect the referenced Short and supporting source material.

Confirm the exact VWAP lines and their calculation sources.

Research a suitable 24/7 market session convention.

Document short-side decisive-break rules.

Define the full breakout/retest state machine.

Identify retest expiry and invalidation.

Research stop placement.

Clarify the meaning of the 1:1 and 1:2 references.

Investigate whether partial exits or full exits are intended.

Produce a deterministic candidate rules document.

Produce a historical-validation plan.

Record every unresolved rule as BLOCKED_SOURCE.

3. Scope out

Production signal-generation module.

Demo entry orders.

Live position management.

Long-side trading implementation.

Attributing hammers to the video.

Attributing five-bar swing stops to the video.

Attributing partial exits or breakeven movement to the video.

Claiming profitability or a verified edge.

Mainnet execution.

4. Research questions

The following items must be resolved before the task can be promoted to IMPLEMENTATION.

CQ-01 — VWAP session anchor and reset

Research question: What session reset should be used for a 24/7 cryptocurrency market?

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

Research question: What exact event establishes a decisive VWAP breakout?

The research must settle:

Candle close versus intrabar touch.

Required close distance from the VWAP boundary.

Whether a candle buffer is necessary.

Whether consecutive closing candles are required.

Whether the breakout can occur during an existing position.

Which candle becomes the reference for the subsequent retest.

No arbitrary buffer or confirmation count may be invented.

CQ-03 — Retest expiry in bars

Research question: How long after the initial breakout can a retest remain valid?

The final candidate specification must state:

An exact maximum number of completed bars.

What happens when expiry is exceeded.

Whether a fresh breakout resets the retest window.

Whether multiple retests are permitted.

Until approved, the retest expiry remains unresolved.

CQ-04 — Retest confirmation

Research question: What exact price/candle condition confirms the retest?

The research must identify whether the original short setup uses:

Rejection at a VWAP boundary.

A completed bearish candle.

A specific candle structure.

A subsequent close below a reference level.

No hammer or bullish-long confirmation may be introduced as a claimed video rule.

Any proposed candlestick rule must be stated as a new Stratex convention and independently validated.

CQ-05 — Invalidation rule

Research question: When does a previously valid breakout/retest setup stop being valid?

Possible cases requiring explicit research:

Close back above the relevant band.

Close above the breakout reference high.

Retest expiry.

Opposite-side breakout.

A new VWAP session.

Other verified invalidation behaviour.

The final design must select objective conditions rather than relying on phrases such as failed retest or weak rejection.

CQ-06 — Stop placement

Research question: What determines the initial short protective stop?

The former five-bar swing rule is not verified.

The research must establish:

Whether the stop references the breakout candle.

Whether it references the retest candle.

Whether it references a local swing high.

Whether any buffer is needed.

How the stop remains compatible with TASK A's 0.1% risk sizing.

The final stop formula must be mathematically deterministic.

CQ-07 — Meaning of the 1:1 and 1:2 references

Research question: How should the presenter's 1:1 and 1:2 references translate into position management?

These references do not establish:

A partial-exit percentage.

Full closure at 1R.

Stop movement to breakeven.

Remaining-position management at 2R.

Research must distinguish a target demonstration from an actual two-stage exit procedure.

If partial profit-taking is proposed, its percentage must be explicitly approved as a Stratex house convention and tested.

CQ-08 — Short-only versus long/short expansion

Research question: Should the first approved implementation remain short-only, as shown in the source, or should a separately researched long-side strategy be developed?

A long-side module cannot be added through mechanical mirroring alone without validating the assumption.

CQ-09 — Historical evidence

Research question: Does the resulting deterministic short-side strategy exhibit a repeatable cost-adjusted edge on Binance crypto futures data?

The research must establish an appropriate validation plan, transaction-cost sources, funding treatment, sample period and out-of-sample procedure.

No profitability claim may be derived from the 59-second video.

5. Acceptance criteria

AC-C1 — Verify and classify the source

Given the referenced Short and any additional retrieved source material,

When the source audit is completed,

Then the research report must distinguish confirmed statements, unsupported claims and new candidate Stratex conventions.

Measurable assertion: Every strategy rule in the candidate specification has an explicit provenance category. Unsupported claims are marked BLOCKED_SOURCE.

Evidence to capture: Video URL, title, channel, duration, reviewed timestamps, source notes and rule-provenance table.

Failure condition: The research report attributes long setups, hammers, a five-bar swing stop or partial-exit/breakeven behaviour to the Short without supporting evidence.

AC-C2 — Produce the complete VWAP definition

Given the verified source and Binance market-data specification,

When VWAP calculation research is completed,

Then the research record must define both lines, price sources, volume inputs, session anchor and reset conditions.

Measurable assertion: Two independent VWAP calculation fixtures can be constructed and reproduced for a documented 24/7 session.

Evidence to capture: Input OHLCV data, volume-field source, calculation formulas, session boundary and reproducibility output.

Failure condition: VWAP calculations depend on an undocumented timezone, source price or volume field.

BLOCKED_SOURCE: The proposed 00:00 UTC reset is not approved until its effect on the strategy is evaluated.

AC-C3 — Produce a deterministic short-side state machine

Given the investigated VWAP definitions and candidate breakout/retest rules,

When the research team constructs the state machine,

Then it must specify exact breakout, retest, expiry, invalidation and confirmation transitions.

Measurable assertion: Every state transition has explicit measurable inputs and produces a deterministic result from identical candle data.

Evidence to capture: State diagram, transition table, positive/negative historical fixtures and unresolved-rule register.

Failure condition: Any transition depends on subjective terms, unspecified expiry or unapproved thresholds.

AC-C4 — Resolve stop and 1R/2R position management

Given a valid candidate short entry,

When the proposed stop and exit rules are evaluated,

Then the research must document one unambiguous initial-stop formula and an approved interpretation of 1R and 2R management.

Measurable assertion: Candidate entry, stop distance, risk sizing, target calculations and any proposed partial quantities can be reproduced from test fixtures.

Evidence to capture: Stop/target calculation examples, alternative rule comparisons, source attribution and approved house-convention decision record.

Failure condition: The specification silently uses a five-bar stop, arbitrary partial percentage or breakeven rule as a video-derived fact.

AC-C5 — Deliver research validation and promotion decision

Given all identified candidate rules and the research evidence,

When the research report is finalized,

Then it must include an executable-rule proposal, cost-adjusted backtest design and explicit promotion or rejection decision.

Measurable assertion: Every unresolved question has an owner/source requirement, every fixed rule has provenance, and no unapproved strategy order can be submitted.

Evidence to capture: Final rule document, blocker register, historical experiment design, fee/funding/slippage source requirements and review decision.

Failure condition: The task is marked IMPLEMENTATION while critical rules remain undefined or the video is presented as providing backtest proof.

6. Sizing

Estimate: 6 worker-hours maximum.

Includes:

Source audit.

Rule-provenance matrix.

VWAP/session research.

Breakout/retest state-machine design.

Stop/exit specification research.

Candidate historical validation plan.

Does not include production trading-code implementation or Demo execution.

7. Target host

Target host: Stratex-Server.

Research and offline specification work may execute using the Stratex research environment.

The production order-execution interface must remain disabled for this task.

Exact runtime identity and deployment inventory must be verified.

8. Live proof route

Status: No live trading proof route.

Permitted route:

Binance read-only market data/historical candles → Stratex research process on Stratex-Server → VWAP/state-machine research outputs → review and approval

The task must not call the entry-order execution path or create Demo positions.

Promotion to Demo implementation requires:

Closure of the VWAP/session source blockers.

Approved deterministic short-side entry and exit specification.

Explicit position-management and stop definitions.

Historical validation design.

TASK A integration.

Mainnet execution is prohibited.

9. Five-piece evidence contract

Source evidence: Original Short URL, channel, duration, reviewed timestamps and supporting primary sources.

Rule provenance: Video-derived facts, classic/common conventions if applicable, proposed Stratex conventions and BLOCKED_SOURCE decisions.

Deterministic candidate specification: VWAP formulas, 00:00 UTC evaluation, breakout/retest transitions, expiry, invalidation and stop/exit alternatives.

Research validation package: Historical data provenance, experiment plan, fee/funding/slippage sources and reproducible fixtures; no invented profitability results.

Promotion decision: Research-only acceptance matrix, unresolved blockers, responsible approvals and explicit authorization or rejection of implementation.

TASK D — BOLLINGER SQUEEZE + RSI RESEARCH

1. Task metadata

Task ID: TASK-D-STRATEX-BOLLINGER-RSI

Task name: Research and formalize Bollinger breakout plus multi-bar RSI regime strategy.

Status: RESEARCH_ONLY

Priority: P3, after the initial TASK B validation and TASK C specification review.

Research reference:

https://www.youtube.com/watch?v=MduGKnBIFfU

Candidate instruments: BTCUSDT, ETHUSDT and SOLUSDT.

Candidate timeframe: 1H. The selected timeframe remains a Stratex research target and must not be mistaken for proof of profitability.

1.1 Claim

When the Stratex research process evaluates the Bollinger + RSI strategy described in the selected video and supporting sources, it must produce a mathematically deterministic candidate specification distinguishing video-derived rules from invented assumptions, define a mutually exclusive multi-bar RSI regime, investigate squeeze timing and breakout-stop behaviour, establish exit precedence and deliver a reproducible historical validation proposal without submitting trading orders or presenting unsupported ATR/squeeze-percentile rules as video-derived facts.

1.2 Problem statement

The previous design introduced several unsupported assumptions:

ATR(14) stops.

2x ATR stop multiplier.

Squeeze = lowest 20% bandwidth over 120 bars.

A specific combined 2R target/middle-band exit implementation without precedence.

These are not established by the source video.

The verified findings instead indicate:

The video does not provide a backtest.

Stops are beyond the breakout candle or swing.

ATR is not mentioned.

RSI thresholds describe a multi-bar market regime.

The RSI ranges 40–80 and 20–60 overlap at 40–60.

A point-in-time check inside that shared range can accept both long and short filters.

The exact squeeze timing and exit precedence are undefined.

The strategy must therefore remain research-only until these issues are resolved.

1.3 Source classification

Video-derived facts

Element | Status
Indicator family | Bollinger Bands + RSI
Backtest shown | No
ATR stop | Not stated
Stop description | Beyond breakout candle/swing
RSI interpretation | Multi-bar regime
RSI long range | 40–80
RSI short range | 20–60
Squeeze percentile = lowest 20% of 120 bars | Not established
Squeeze timing | Undefined
Combined 2R/middle-band exit precedence | Undefined

The original source must be used to confirm exact calculation settings before these are promoted to frozen executable parameters.

Former house assumptions to remove from the video-derived strategy

ATR(14).

2x ATR stop.

Lowest-20%-of-120-bars squeeze definition.

Treating RSI as a single-candle point check.

Treating a 2R target and middle-band exit as having a self-evident precedence.

Those assumptions cannot be attributed to the video.

2. Scope in

Research Bollinger(20,2), subject to source confirmation.

Research RSI(14), subject to source confirmation.

Research the 40–80 and 20–60 directional regime ranges.

Define RSI as a multi-bar condition.

Resolve the overlap between RSI 40–60.

Investigate the mathematical squeeze definition.

Resolve whether squeeze qualification is on bar t-1 or the breakout bar.

Determine the breakout confirmation rule.

Research stops beyond the breakout candle/swing.

Investigate 2R target and middle-band exit precedence.

Design reproducible historical experiments.

Document all unverified specifications as BLOCKED_SOURCE.

3. Scope out

Production signal-generation module.

Demo entry orders.

ATR-based stop implementation attributed to the source.

A hardcoded 20%-of-120 squeeze rule.

Point-in-time RSI-only entry decisions.

Arbitrary exit precedence.

Claiming backtested profitability based on the video.

Mainnet execution.

4. Research questions

DQ-01 — Confirm exact Bollinger and RSI settings

Research question: Does the primary source definitively specify Bollinger(20,2) and RSI(14)?

If confirmed, record these settings as video-derived.

If not, maintain them as candidates requiring explicit Stratex approval.

The indicator implementation must also resolve:

Bollinger standard-deviation convention.

Standard-deviation calculation window.

Price source.

RSI averaging convention.

Candle completion requirements.

No source value may be replaced with an undocumented library default.

DQ-02 — Define the squeeze mathematically

Research question: What exactly constitutes a squeeze in the original strategy?

The earlier rule:

bandwidth in lowest 20% of previous 120 bars

is not verified and must be removed from the attributed strategy.

The research must compare possible definitions, such as:

Absolute bandwidth threshold.

Relative bandwidth contraction.

Historical percentile-based contraction.

Consecutive low-volatility conditions.

If a percentile method is proposed as a new Stratex house convention, its lookback and percentile threshold must be explicitly selected and validated independently.

No arbitrary 20/120 setting may be silently retained.

DQ-03 — Resolve squeeze timing

Research question: Must the squeeze be present:

On the candle immediately before the breakout (t-1)?

On the breakout candle (t)?

Across a specified multi-bar window?

Or during a defined recent lookback period?

The eventual specification must identify the exact eligible breakout window and expiry.

A breakout must not qualify merely because a historical squeeze occurred at an unspecified time.

DQ-04 — Correct RSI regime interpretation

Research question: How should RSI 40–80 and 20–60 be evaluated as mutually exclusive multi-bar directional regimes?

The previous point-in-time implementation is rejected.

The ranges overlap:

[40,80] ∩ [20,60] = [40,60]

Consequently, one RSI value between 40 and 60 can satisfy both point checks.

The strategy must not classify the same market state as simultaneously bullish and bearish.

Research must determine:

The number of completed bars required for regime confirmation.

Whether confirmation requires all bars or a specified proportion of bars.

How the direction of the RSI regime is determined.

How the shared 40–60 region is treated.

Whether a neutral regime exists.

Whether long and short transitions require separate confirmation.

How regime changes affect an existing position.

How regime state is preserved across candle boundaries.

Mandatory research output: A mutually exclusive state table with long, short and, if necessary, neutral states.

The final implementation must define a multi-bar directional condition rather than a point-in-time RSI-range test.

The exact consecutive-bar count or persistence requirement must be researched and approved, not invented here.

DQ-05 — Define long/short breakout confirmation

Research question: What constitutes a qualifying breakout?

The research must specify:

Whether a completed close beyond the upper/lower band is mandatory.

Whether intrabar touches count.

Whether the breakout candle must also satisfy a volatility-expansion condition.

Whether the squeeze state must already be confirmed.

Whether the RSI regime must exist before or can be confirmed on the breakout candle.

How duplicate signals are handled.

All conditions must be executable without discretionary interpretation.

DQ-06 — Define stop placement without inventing ATR

Research question: How exactly is the stop placed beyond the breakout candle or swing?

The source describes this kind of stop but does not establish a universal formula.

The research must determine:

Which breakout candle or swing is referenced.

Whether the candle extreme or an identified prior swing is used.

Whether an additional buffer is required.

How a swing is objectively detected.

Whether the stop can be placed on the other side of the breakout candle if the candle is unusually large.

How TASK A sizes the position from the resulting stop distance.

No ATR(14) stop or 2x ATR multiplier may be attributed to the video.

DQ-07 — Resolve exit precedence

Research question: If the strategy uses a 2R target and a middle-Bollinger-band close exit, which one takes precedence?

The research must examine:

Stop triggered before target.

Target and middle-band condition occurring within the same candle.

Middle-band close after target activation.

Partial versus complete target execution.

Gap behaviour.

Exchange-confirmed execution versus historical OHLC assumptions.

The eventual strategy must have a single explicit event-ordering policy.

The previous design's simultaneous 2R/middle-band rules are not considered implementation-ready until this is settled.

DQ-08 — Historical validation

Research question: Does the fully defined Bollinger + RSI regime strategy demonstrate a reproducible cost-adjusted edge?

The experiment must:

Use historical Binance data.

Freeze all parameters before out-of-sample evaluation.

Include BTCUSDT, ETHUSDT and SOLUSDT only if their inclusion is approved.

Include sourced execution costs.

Examine different market regimes.

Compare the main RSI-filtered model with a no-RSI ablation.

Isolate the effect of squeeze definition and regime persistence where practical.

Avoid selecting a parameter configuration solely because it maximizes historical performance.

No profitability claim can be derived from the source video because it supplies no backtest evidence.

5. Acceptance criteria

AC-D1 — Produce an evidence-backed indicator specification

Given the referenced video and authoritative indicator definitions,

When indicator research is complete,

Then the research document must identify confirmed settings, unverified settings and candidate house conventions.

Measurable assertion: Every period, price source and calculation method is assigned to a provenance category. No unsupported ATR or squeeze-percentile setting remains attributed to the video.

Evidence to capture: Video URL, review timestamps, indicator definition references, formula descriptions and source-provenance table.

Failure condition: ATR(14), 2x ATR or a 20/120 percentile definition is presented as a verified source rule without evidence.

AC-D2 — Resolve the multi-bar RSI regime

Given RSI observations and the candidate 40–80 and 20–60 thresholds,

When the regime specification is evaluated,

Then it must produce mutually exclusive bullish, bearish and optional neutral states from multi-bar conditions.

Measurable assertion: No sequence of RSI observations can produce simultaneous long and short eligibility. The state table explicitly handles values in the overlapping 40–60 region and regime transitions.

Evidence to capture: RSI sequence fixtures, directional state table, transition examples, overlap tests and unresolved parameter register.

Failure condition: A single RSI value between 40 and 60 passes both directions, or the regime is still calculated from one point-in-time reading.

BLOCKED_SOURCE: Required multi-bar count, persistence threshold, transition rule and neutral-zone behaviour must be approved.

AC-D3 — Resolve squeeze mathematics and timing

Given the source description and historical Bollinger bandwidth sequences,

When squeeze research is complete,

Then the research report must specify the squeeze formula, qualification window and relationship between the squeeze and breakout candle.

Measurable assertion: Every candidate squeeze definition generates a reproducible boolean result from a documented input window; the t-1/t ambiguity is addressed explicitly.

Evidence to capture: Bandwidth fixtures, candidate squeeze calculations, t-1/t timing examples, candidate parameter comparison and source record.

Failure condition: The strategy uses an undocumented 20/120 rule or permits breakout signals based on an unspecified historical squeeze.

AC-D4 — Resolve stop and exit behaviour

Given a candidate breakout and position,

When initial protection and target/exit decisions are researched,

Then the report must define a reproducible stop beyond the breakout candle or selected swing and a single event-precedence policy for the relevant exits.

Measurable assertion: Stop calculations and same-candle event-order cases can be evaluated from deterministic fixtures. No ATR-based stop is claimed without independent approval.

Evidence to capture: Entry/stop examples, swing-definition proposals, target examples, same-bar collision fixtures and selected precedence recommendation.

Failure condition: Stop placement remains subjective or target/middle-band exits can conflict without an explicit resolution.

AC-D5 — Deliver historical validation and promotion decision

Given all proposed indicator, squeeze, RSI, stop and exit rules,

When the research report is finalized,

Then it must provide a reproducible backtest plan with an RSI ablation and cost-source requirements, together with a recommendation to promote, revise or reject the strategy.

Measurable assertion:

The report must specify:

Frozen parameter set.

Historical data source.

Testing and out-of-sample periods.

Cost and funding inputs.

Main RSI-filtered model.

No-RSI ablation.

Trade-level and aggregate metrics.

Reproducibility procedure.

No unsupported profitability result may be reported.

Evidence to capture: Experiment plan, configuration candidates, data requirements, cost-source list, paired test design and promotion decision.

Failure condition: The strategy is promoted to IMPLEMENTATION with unresolved RSI, squeeze or exit rules, or without a defined cost-adjusted validation protocol.

6. Sizing

Estimate: 7 worker-hours maximum.

Includes:

Source audit.

Indicator specification.

Multi-bar RSI state-machine research.

Squeeze definition and timing analysis.

Stop/exit precedence research.

Historical validation and ablation design.

Promotion decision record.

Does not include production trading-code implementation or Demo order execution.

7. Target host

Target host: Stratex-Server.

Research and offline analysis run in the Stratex research environment.

No production order-execution route may be enabled by this task.

Exact runtime identity must be verified against deployment inventory.

8. Live proof route

Status: No live trading proof route.

Permitted route:

Binance read-only historical/market data → Stratex research process on Stratex-Server → Bollinger/RSI regime analysis → reproducible research outputs → review

No trading signals may be submitted to the exchange for execution through this research task.

Promotion to a Demo implementation requires:

Source-backed Bollinger/RSI settings.

Approved mutually exclusive multi-bar RSI regime.

Approved squeeze formula and timing.

Approved breakout and stop rules.

Approved target/middle-band event precedence.

Historical cost-adjusted validation plan.

TASK A integration.

Mainnet execution is prohibited.

9. Five-piece evidence contract

Source evidence: Original video URL, channel, duration, reviewed timestamps, verified facts and indicator sources.

Indicator and regime specification: Bollinger/RSI definitions, multi-bar RSI state machine, overlap resolution and source classifications.

Squeeze and execution research: Squeeze formulas, t-1/t alternatives, breakout rules, stop alternatives and exit-precedence cases.

Historical validation package: Data provenance, out-of-sample design, cost/funding sources, RSI ablation plan and reproducibility requirements.

Promotion/blocker record: AC-D1–AC-D5 results, unresolved BLOCKED_SOURCE register, reviewer decision and explicit authorization or rejection of implementation.

CROSS-TASK RELEASE AND DEPENDENCY POLICY

1. Revised task ordering

Order | Task | Status | Release condition
1 | TASK A — Shared risk engine | IMPLEMENTATION prerequisite | Risk controls pass Demo proof
2 | TASK B — Turtle house variant | IMPLEMENTATION | Source classification, pinned conventions, backtesting and Demo proof
3 | TASK C — Double VWAP | RESEARCH_ONLY | Complete source-grounded short-side specification
4 | TASK D — Bollinger + RSI | RESEARCH_ONLY | Complete multi-bar RSI, squeeze, stop and exit specification

TASK C and TASK D are not authorized to submit Demo trade entries in their current status.

2. Consolidated source blockers

ID | Task | Outstanding question
BS-B01 | B | Historical date range and market-data provenance
BS-B02 | B | Verified fee, funding and slippage inputs
BS-B03 | B | Demo forward-window duration and acceptance sample
BS-C01 | C | VWAP price source and volume-field verification
BS-C02 | C | 00:00 UTC daily reset approval
BS-C03 | C | Decisive-break definition
BS-C04 | C | Retest expiry in completed bars
BS-C05 | C | Retest confirmation and invalidation
BS-C06 | C | Stop placement formula
BS-C07 | C | 1:1/1:2 and partial-exit interpretation
BS-C08 | C | Long-side strategy authorization or short-only decision
BS-C09 | C | Historical backtest and transaction-cost specification
BS-D01 | D | Verified Bollinger and RSI calculations
BS-D02 | D | Multi-bar RSI persistence and overlap resolution
BS-D03 | D | Squeeze formula and percentile/threshold choice
BS-D04 | D | Squeeze timing relative to breakout
BS-D05 | D | Breakout confirmation
BS-D06 | D | Breakout candle/swing stop formula
BS-D07 | D | 2R/middle-band exit precedence
BS-D08 | D | Historical cost-adjusted test and ablation design

3. Global safety and deployment invariants

All eventual executable strategies must:

Pass through the single TASK A risk engine.

Use 0.1% risk per trade.

Respect 2% maximum portfolio heat.

Halt at 3% daily loss.

Use no more than 3x leverage.

Use isolated margin.

Require exchange-confirmed protective stops.

Prohibit martingale and averaging down.

Record actual Demo exchange acknowledgements and fills.

Never treat unconfirmed exchange actions as successful.

Never execute against Binance mainnet.

4. Final acceptance policy

A research task cannot become an implementation task merely because its missing rules have been filled with plausible numbers.

A rule must be either:

Verified from the primary source.

Grounded in a documented established convention.

Explicitly approved as a new Stratex house convention and tested.

No performance claim is acceptable without reproducible historical evidence, transaction costs and out-of-sample validation.

Final status:

TASK B: Eligible for engineering implementation under the explicitly labelled Turtle house variant.

TASK C: Research only; no Demo trading authorization.

TASK D: Research only; no Demo trading authorization.

The shared Stratex risk limits remain unchanged and apply to every future executable strategy.

Final engineering disposition

The critical correction is that TASK B is the only one of these three authorized for implementation now (subject to TASK A). TASK C and TASK D should not be converted into trading modules just to meet a development schedule.

This prevents three different problems: misrepresenting the Turtle video, inventing an executable Double VWAP strategy from a 59-second Short, and treating overlapping RSI conditions as independent directional signals.

--- VERBATIM CHATGPT REPLY ENDS ---

The conversation tab (t2) is left open for review.