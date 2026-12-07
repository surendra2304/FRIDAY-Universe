- browser: cloud
- declared sites:
  - chatgpt.com
- environment: Environment 1, the cloud browser environment this run used
- receipts:
  - None
- report:
  - status: completed
  - summary: Done. In the same ChatGPT conversation "Crypto Strategy Research" (https://chatgpt.com/c/6b126648-6380-83e8-9e16-8877ccf9f9d9), with Thinking mode ON, I sent the follow-up brief asking ChatGPT to design the implementation tasks for the three shortlisted strategies plus one shared task, in full task-record format. ChatGPT worked for 2m 15s and returned a complete task pack: TASK A (shared central risk engine, 8 worker-hours), TASK B (Turtle Donchian, 6 hours), TASK C (Double VWAP retest, 8 hours), TASK D (Bollinger squeeze + RSI with ablation, 7 hours) — 29 hours total, all targeting Stratex-Server, demo-only on Binance USDⓈ-M Futures Demo (demo-fapi), each with claim, problem statement, scope in/out, Given/When/Then acceptance criteria with measurable assertion + evidence + failure condition, sizing, target_host, live proof route and a five-piece evidence contract, plus a cross-task dependency/release-gate section and a consolidated BLOCKED_SOURCE register (BS-01–BS-18). The four task designs are carried VERBATIM below, in a single report (the reply is well under the 50–70KB chunk threshold, so no chunking was needed). One fidelity note: ChatGPT also generated a shareable canvas document titled "Stratex — TASK A–D Implementation Pack" containing the same four task records; the verbatim text below is the chat reply itself.
    
    --- VERBATIM CHATGPT REPLY BEGINS ---
    
    Stratex implementation task pack — TASK A–D
    
    Implementation design · Source gates identified
    
    The four tasks below are designed as an integrated Stratex delivery. TASK A is the shared prerequisite. TASKS B, C and D are independent strategy modules that must use TASK A's risk engine without bypassing it.
    
    Important execution rule: BLOCKED_SOURCE means the team must obtain the missing authoritative source or an explicit approved specification before enabling the affected behaviour. It does not authorize an engineer to choose a convenient default.
    
    The supplied strategy parameters and risk limits are preserved.
    
    STRATEX — IMPLEMENTATION TASK RECORDS
    
    Task set: TASK A (Shared Risk Engine), TASK B (Turtle Donchian), TASK C (Double VWAP Retest), TASK D (Bollinger Squeeze + RSI)
    
    Environment: Binance USDⓈ-M Futures Demo, adapter label demo-fapi
    
    Deployment target: Stratex daemon on Stratex-Server
    
    Delivery order: TASK A must pass before strategy tasks may submit demo orders. TASKS B, C and D can be developed independently, but each requires TASK A's accepted integration contract.
    
    Execution restriction: Demo only. No mainnet trading or real-money execution is within scope.
    
    Source discipline: Any unspecified operational setting, exchange behaviour, API mapping, calculation convention or test threshold that cannot be grounded in the supplied specifications, identified strategy research or a verifiable source is marked BLOCKED_SOURCE. Such a blocker must not be silently replaced by an assumed value.
    
    TASK A — SHARED CENTRAL RISK ENGINE
    
    1. Task metadata
    
    Task ID: TASK-A-STRATEX-CENTRAL-RISK
    
    Task name: Implement central risk engine and mandatory order-control enforcement for the Stratex daemon.
    
    Claim
    
    When the Stratex daemon submits, modifies or manages a trading order under an account, position and risk state, the central risk engine must calculate and enforce the specified per-trade risk, portfolio heat, daily loss, leverage, margin and position-protection restrictions, producing an auditable accept, resize, reject or halt outcome, satisfying all configured risk limits and preventing any strategy from bypassing enforcement.
    
    Problem statement
    
    The three strategy modules must not implement separate or inconsistent risk controls.
    
    Without one shared enforcement point, separate strategies could each pass their own checks while collectively exceeding portfolio heat, continuing after the daily loss threshold, increasing position size following losses, or creating positions without confirmed stop-loss protection.
    
    The Stratex daemon needs one central risk authority between every strategy's signal generation and exchange execution.
    
    It must enforce:
    
    Control | Mandatory specification
    Risk per trade | 0.1%
    Maximum portfolio heat | 2%
    Daily loss circuit-breaker | 3%
    Maximum leverage | 3x
    Margin mode | Isolated
    Position protection | Confirmed stop-loss required
    Martingale | Prohibited
    Averaging down | Prohibited
    
    The daily circuit-breaker must:
    
    - Cancel outstanding entry orders.
    - Close open positions using reduce-only orders.
    - Disable all new entries.
    - Remain disabled after the next UTC day begins.
    - Require an explicit re-arm before entries are permitted again.
    
    2. Scope in
    
    - One shared risk evaluation and enforcement service within the Stratex daemon.
    - Risk-based position sizing derived from entry-to-stop distance.
    - Central aggregation and enforcement of portfolio heat.
    - Daily-loss circuit-breaker and persistent halted state.
    - Entry-order cancellation when the circuit-breaker activates.
    - Reduce-only position closing after circuit-breaker activation.
    - Leverage restriction to 3x maximum.
    - Isolated-margin enforcement.
    - Mandatory confirmed stop-loss protection for every open position.
    - Rejection or safe handling of orders when stop protection cannot be confirmed.
    - Prevention of martingale sizing and averaging down.
    - Central authorization of all strategy-originated entry requests.
    - Controlled Binance Demo account tests demonstrating actual refusal and halt behaviour.
    - Structured risk-decision and exchange-execution audit evidence.
    
    3. Scope out
    
    - Strategy-specific indicator calculations.
    - Optimizing any strategy's entry or exit parameters.
    - Mainnet execution.
    - Raising the 0.1% trade-risk allowance.
    - Raising the 2% portfolio heat ceiling.
    - Raising the 3% daily loss threshold.
    - Raising the 3x leverage ceiling.
    - Martingale, grid doubling or recovery sizing.
    - Averaging down or increasing exposure to rescue a losing trade.
    - Replacing exchange-confirmed order state with an assumed successful order.
    - Inventing commission rates, slippage assumptions, funding rates, account equity semantics or Binance endpoint paths.
    
    4. Acceptance criteria
    
    AC-A1 — Enforce position sizing from stop distance
    
    Given a valid account-risk input, proposed entry price, stop-loss price and verified exchange instrument metadata,
    
    When a strategy requests a position,
    
    Then the risk engine must calculate the maximum permitted position using:
    
    risk_budget = 0.001 × risk_equity
    
    stop_distance = abs(entry_price - stop_price)
    
    quantity = risk_budget / (stop_distance × contract_multiplier)
    
    The submitted quantity must be rounded down to exchange-permitted precision and must not produce planned entry-to-stop price risk greater than 0.1% of the selected risk equity.
    
    Measurable assertion: Every accepted entry has a recorded risk budget, entry, stop, contract multiplier, calculated quantity and resulting planned stop risk. Requests with invalid or missing stop distance are rejected. Requests that cannot satisfy the risk limit after exchange quantity rounding are rejected rather than rounded upwards.
    
    Evidence to capture: Deterministic sizing test output; input/output fixtures; calculated risk budget; stop distance; quantity before and after exchange rounding; risk-engine decision log; demo order record where applicable.
    
    Failure condition: Any accepted order exceeds the 0.1% planned price-risk allowance, uses an unverified multiplier or quantity filter, or is accepted without a valid stop.
    
    BLOCKED_SOURCE: The authoritative definition of risk_equity (wallet balance, account equity, margin equity or another approved basis), contract multiplier/quantity conversion, exchange precision filters, and whether transaction costs must be included in the 0.1% allowance must be sourced before activation. Ground these from the approved risk policy, Binance account/instrument metadata and commission information.
    
    AC-A2 — Enforce maximum 2% portfolio heat
    
    Given the current portfolio's recorded open-position risk and a new proposed position's calculated risk,
    
    When the engine evaluates the additional exposure,
    
    Then the resulting portfolio heat must never exceed 2%.
    
    Measurable assertion: An order that would take calculated heat above 2% is rejected. An order whose resulting calculated heat is within the 2% limit may be accepted, subject to all other controls. The reported heat must be reproducible from the recorded position and stop data.
    
    Evidence to capture: Portfolio heat calculation snapshots; individual position-risk records; new-order risk reservation; accepted/rejected decision logs; controlled demo account state before and after the request.
    
    Failure condition: The engine accepts an order that takes calculated heat above 2%, omits an existing position from the calculation, or cannot reproduce its heat calculation from recorded inputs.
    
    BLOCKED_SOURCE: The approved definition of portfolio heat must specify the denominator, treatment of working entry orders, reserved/unfilled orders, simultaneous strategies, hedge-mode positions and cross-position offsets. Until specified, use no undocumented netting or offset assumption and do not enable order submission with an ambiguous heat calculation.
    
    AC-A3 — Enforce the 3% daily-loss circuit-breaker
    
    Given an active demo account, existing positions, outstanding entry orders and an authoritative daily-loss state,
    
    When the recorded daily loss reaches or exceeds 3%,
    
    Then the engine must:
    
    - Activate the daily halt.
    - Cancel outstanding entry orders.
    - Submit reduce-only closing orders for open positions.
    - Refuse all new entry requests.
    - Preserve the disabled state across the next UTC day boundary.
    - Permit new entries only after an explicit re-arm.
    
    Measurable assertion: At the 3% trigger, the halt state changes to active; all identified outstanding entries receive cancellation requests; all identified open positions receive reduce-only closing requests; and subsequent entry requests are rejected. Advancing the simulated clock to the next UTC day does not clear the halt. An explicit authorized re-arm is required before entries are accepted.
    
    Evidence to capture: Pre-trigger account state; daily-loss input; breaker transition event; exchange cancellation acknowledgements; reduce-only order acknowledgements and fills; post-trigger account position state; next-UTC-day test; explicit re-arm event; subsequent entry decision.
    
    Failure condition: The engine allows a new entry after the trigger, omits an outstanding entry from cancellation, attempts a non-reduce-only emergency close, silently clears the halt at UTC rollover, or reports successful closure without exchange confirmation.
    
    BLOCKED_SOURCE: The daily equity anchor, realized/unrealized PnL inclusion, fees/funding treatment, exact daily-loss computation and authorized re-arm mechanism/actor must be grounded in the approved risk policy and exchange/account data semantics. The 3% trigger and UTC rollover behaviour are fixed requirements.
    
    AC-A4 — Enforce isolated margin and maximum 3x leverage
    
    Given an instrument and an entry request from any strategy,
    
    When the risk engine prepares the order,
    
    Then the instrument must use isolated margin and configured leverage must not exceed 3x.
    
    Measurable assertion: Every accepted demo position has verified isolated margin mode and leverage at or below 3x. Requests requiring leverage above 3x or for which isolated margin cannot be verified are rejected.
    
    Evidence to capture: Pre-order margin configuration; leverage configuration; exchange acknowledgements; post-order position information; risk-engine decision log.
    
    Failure condition: An order is accepted without confirmed isolated margin or with configured leverage greater than 3x.
    
    BLOCKED_SOURCE: Exact Binance Demo API operations, acknowledgement fields, supported account/position mode and configured demo-fapi mappings must be obtained from the current official Binance documentation and deployed adapter configuration. Do not invent endpoint names.
    
    AC-A5 — Never leave an open position without a confirmed stop-loss
    
    Given an accepted entry request,
    
    When the exchange reports a position fill,
    
    Then the engine must establish and verify the corresponding protective stop-loss before considering the position protected or permitting continued normal operation.
    
    If protection cannot be confirmed, the engine must prevent further entries and initiate a reduce-only close of the unprotected exposure.
    
    Measurable assertion: Every open position recorded as protected has a matching exchange-confirmed stop-loss with the correct instrument, side and quantity coverage. Failed, rejected, missing or unconfirmed protective orders cannot be treated as successful protection.
    
    Evidence to capture: Entry order and fill records; protective-stop request; exchange response; stop order identifier and state; matched position snapshot; induced stop-rejection test; emergency reduce-only closing requests and fills.
    
    Failure condition: Any open position is accepted as protected without an exchange-confirmed matching stop, or the engine continues opening new positions after a protection failure.
    
    BLOCKED_SOURCE: Exact exchange stop-order type, trigger-price basis, order-status acknowledgement semantics, partial-fill quantity updates, amendment behaviour and emergency-close API mapping must be grounded in Binance documentation and the existing adapter.
    
    AC-A6 — Prevent martingale and averaging down
    
    Given a previous losing trade, an existing losing position or a strategy request to increase exposure at a worse average entry price,
    
    When the strategy requests a new position or additional quantity,
    
    Then the engine must not increase risk in response to prior losses and must reject averaging-down exposure.
    
    Measurable assertion: The configured per-trade risk allowance remains 0.1% irrespective of consecutive losses or previous trade outcomes. An exposure-increasing request that averages down into a losing position is rejected. The engine produces a reason code for each rejection.
    
    Evidence to capture: Sequential-loss test fixtures; calculated risk budgets before and after losses; attempted averaging-down request; rejection log; position and quantity snapshots.
    
    Failure condition: Position risk increases because of a previous loss, the engine enlarges quantity as a recovery mechanism, or an averaging-down request is accepted.
    
    AC-A7 — Make the central risk engine mandatory for all strategies
    
    Given an entry request originating from Turtle, Double VWAP or Bollinger + RSI,
    
    When the request reaches Stratex order execution,
    
    Then it must pass through the same central risk evaluation and enforcement path.
    
    Measurable assertion: All three strategy-originated entry flows produce a central risk decision identifier before exchange submission. No strategy has a callable execution path that submits an entry without this decision.
    
    Evidence to capture: Integration tests for all three strategy interfaces; decision-to-order correlation logs; code/dependency review; negative test demonstrating that a missing or denied risk authorization prevents exchange submission.
    
    Failure condition: A strategy can submit an order without a successful TASK A authorization, or uses a separate risk implementation with different limits.
    
    5. Sizing
    
    Estimate: 8 worker-hours maximum.
    
    Includes central enforcement logic, deterministic tests, strategy integration contract and controlled demo-account proof.
    
    Does not include a new Binance adapter, new account infrastructure or a separate data-platform build. If any of those are absent, record a separate BLOCKED_SOURCE dependency rather than hiding it inside this estimate.
    
    6. Target host
    
    Target host: Stratex-Server
    
    The engine must run within the Stratex daemon deployment on this host.
    
    Exact VM identifier, deployment service identity and runtime process mapping must be verified against the deployment inventory. Do not invent a hostname or file path.
    
    7. Live proof route
    
    Stratex daemon on Stratex-Server → central risk engine → configured Binance USDⓈ-M Futures Demo adapter (demo-fapi) → Demo account
    
    Perform controlled demo-account scenarios demonstrating:
    
    - Position sizing at the 0.1% risk boundary.
    - Rejection when proposed portfolio heat exceeds 2%.
    - Daily-loss trigger at 3%, including cancellation, reduce-only closing and persistent halt.
    - Refusal of leverage above 3x and confirmation of isolated margin.
    - Stop-loss confirmation and induced protection failure.
    - Martingale/averaging-down refusal.
    
    Risk-state injection may be used to make threshold tests deterministic, but synthetic injected state must be labelled as such. Exchange actions and their resulting states must still be verified through the Demo account.
    
    No mainnet calls are permitted.
    
    8. Five-piece evidence contract
    
    - Implementation identity: Commit/build identity, deployed build identity, configuration digest and dirty/clean state.
    - Deterministic risk evidence: Test report, fixtures and outputs for sizing, portfolio heat, circuit-breaker, leverage, margin, stop protection and prohibited sizing behaviour.
    - Controlled demo scenario manifest: Scenario IDs, initial account state, injected conditions where used, triggering inputs, timestamps and expected outcomes.
    - Exchange audit evidence: Masked request/response records, order identifiers, cancellation acknowledgements, reduce-only closing orders, fills, protective-stop confirmations and final position snapshots.
    - Acceptance and blocker record: Completed AC-A1–AC-A7 matrix, evidence references, outstanding BLOCKED_SOURCE items and authorized approval.
    
    TASK B — TURTLE DONCHIAN STRATEGY MODULE
    
    1. Task metadata
    
    Task ID: TASK-B-STRATEX-TURTLE-DONCHIAN
    
    Task name: Implement deterministic Turtle Donchian breakout strategy for Binance Demo.
    
    Claim
    
    When the Stratex daemon evaluates BTCUSDT or ETHUSDT market data on completed 4H candles under the specified Donchian and ATR settings, the Turtle module must produce long and short breakout/exit decisions, calculate the specified protective stop, prevent pyramiding and route all permitted entries through TASK A, satisfying the strategy's fixed parameters and shared risk restrictions.
    
    Research reference: Turtle Trading implementation research and the selected video:
    
    https://www.youtube.com/watch?v=dk9c7jC3VO4
    
    The task's required parameters below are authoritative implementation inputs; any remaining execution semantics must be grounded separately.
    
    2. Problem statement
    
    Stratex needs a deterministic trend-following strategy that can identify Donchian channel breakouts, protect positions using an ATR-based stop and exit when the opposing channel is breached.
    
    The module must not use discretionary trend assessments, manual confirmation or pyramiding.
    
    3. Scope in
    
    - BTCUSDT and ETHUSDT only.
    - 4H timeframe.
    - Donchian(20) entry channel.
    - Donchian(10) exit channel.
    - ATR(20), stop multiplier 2x.
    - Long and short directions.
    - No pyramiding.
    - Completed-candle evaluation.
    - Central risk-engine integration.
    - Binance historical candle backtesting.
    - Net expectancy after costs reporting.
    - Binance Futures Demo forward execution.
    - Recording actual demo fills and order events.
    
    4. Scope out
    
    - Additional instruments.
    - Additional timeframes.
    - Alternative Turtle parameter sets.
    - Pyramiding or scaling into positions.
    - Martingale or averaging down.
    - Discretionary entry confirmation.
    - Optimization of channel lengths or ATR multipliers.
    - Mainnet execution.
    - Unverified fee, funding or slippage assumptions.
    
    5. Acceptance criteria
    
    AC-B1 — Enforce instruments, timeframe and channel calculations
    
    Given historical or live Binance candles for BTCUSDT or ETHUSDT,
    
    When the Turtle module evaluates the 4H strategy,
    
    Then it must use Donchian(20) for entries and Donchian(10) for exits.
    
    The channel levels are:
    
    - Entry upper boundary: highest high of the preceding 20 completed bars.
    - Entry lower boundary: lowest low of the preceding 20 completed bars.
    - Long exit boundary: lowest low of the preceding 10 completed bars.
    - Short exit boundary: highest high of the preceding 10 completed bars.
    
    The current incomplete candle must not contaminate completed-bar channel calculations.
    
    Measurable assertion: Indicator outputs match deterministic candle fixtures for each required boundary. The module does not generate strategy calculations for unsupported instruments or timeframes.
    
    Evidence to capture: Candle fixture; timestamped calculation output; exact lookback inputs; resulting channel values; unsupported-symbol/timeframe rejection test.
    
    Failure condition: Wrong lookback, wrong direction, current-incomplete-bar contamination, unsupported market activation or inconsistent indicator calculations.
    
    AC-B2 — Produce deterministic breakout and channel-exit decisions
    
    Given completed 4H candles and the Donchian channel boundaries,
    
    When an entry or exit breakout occurs,
    
    Then the module must emit the corresponding long, short or exit intent using the approved breakout and execution interpretation.
    
    Measurable assertion: Identical input candles and configuration always produce identical signal decisions. The module records the triggering candle, relevant channel boundary, direction and signal time. No signal is generated from incomplete candles.
    
    Evidence to capture: Entry/exit fixture sets for both directions; channel values; emitted signal records; replay test demonstrating deterministic output.
    
    Failure condition: Signals depend on discretionary judgment, current incomplete candles, or an undocumented breakout interpretation.
    
    BLOCKED_SOURCE: The source material describes a price breakout but does not fully establish whether the live trigger is an intrabar touch or completed-candle close, nor the exact order-submission/fill timing. Obtain the relevant video/code evidence or an approved strategy specification. The module must not be enabled for exchange orders while this is unresolved.
    
    AC-B3 — Apply ATR(20) stop and Donchian(10) exits
    
    Given a permitted strategy entry and verified ATR data,
    
    When the module calculates the initial protective stop and monitors the position,
    
    Then the initial stop distance must use exactly 2 × ATR(20), and the opposite Donchian(10) boundary must be used for channel-based exit decisions.
    
    Long stop: entry price minus 2 × ATR(20).
    
    Short stop: entry price plus 2 × ATR(20).
    
    Measurable assertion: Recorded stop prices reproduce the required ATR multiplier and direction. Exit decisions reference the required opposite Donchian(10) boundary.
    
    Evidence to capture: ATR fixture; selected entry price; stop calculation; channel exit fixture; resulting stop and exit decision logs.
    
    Failure condition: Incorrect ATR period, incorrect multiplier, reversed stop direction or use of an unapproved exit boundary.
    
    BLOCKED_SOURCE: ATR smoothing/calculation method (for example, the authoritative implementation convention) is not completely established by the task inputs. Same-candle stop/channel-exit precedence and historical intrabar ordering also require a grounded execution specification.
    
    AC-B4 — Enforce long/short support and no pyramiding
    
    Given an existing Turtle position on an instrument,
    
    When another entry signal arrives for that same instrument and strategy,
    
    Then the module must not add further quantity or pyramid into the existing position.
    
    Measurable assertion: The strategy maintains no more than one active Turtle position per instrument and does not increase its exposure through a second same-direction signal while that position remains open. Both long and short entry logic must pass deterministic tests.
    
    Evidence to capture: Long signal fixtures; short signal fixtures; repeated-signal test; open-position snapshot; rejected additional-entry log.
    
    Failure condition: Repeated signals increase position size, pyramiding occurs, or either direction is unsupported.
    
    AC-B5 — Produce a Binance historical backtest with net expectancy after costs
    
    Given historical Binance candles for both required instruments, the frozen strategy configuration and verified cost inputs,
    
    When the historical backtest executes,
    
    Then it must report gross and net performance, including net expectancy after costs, with reproducible trade-level results.
    
    Measurable assertion: The report identifies the tested symbols, 4H timeframe, Donchian settings, ATR settings, data period, cost assumptions, complete trade records and calculated net expectancy. Re-running the same backtest against the same immutable inputs must reproduce the results within the explicitly documented calculation precision.
    
    Net expectancy must not be reported as cost-adjusted if the required cost inputs are missing.
    
    Evidence to capture: Data provenance; immutable strategy configuration; backtest run identity; trade ledger; entry/exit prices; costs per trade; aggregate net expectancy calculation; run reproducibility result.
    
    Failure condition: Missing historical data provenance, silent zero-fee assumptions, omitted costs, missing trades or unreproducible expectancy calculations.
    
    BLOCKED_SOURCE: Historical test date range, authoritative fee schedule for the Demo-equivalent execution assumptions, funding treatment, slippage model and any applicable contract conversion must be sourced. No fee or performance value may be fabricated.
    
    AC-B6 — Complete the Binance Demo forward proof
    
    Given TASK A has passed, the Turtle module's source gates have been cleared and the strategy is enabled for Demo,
    
    When the daemon evaluates the live 4H market stream over an approved forward-testing window,
    
    Then each strategy signal must be risk-authorized before order submission, and every executed fill must be recorded with its associated protective stop and position state.
    
    Measurable assertion: Every observed signal has a recorded decision; every submitted entry has a TASK A authorization; every fill has a corresponding exchange fill record and confirmed protective stop; every exit has a reconciled exchange outcome.
    
    The forward report must distinguish signals, rejected orders, submitted orders, partial fills, completed fills and periods with no trades.
    
    Evidence to capture: Forward-window start/end; market candle identifiers; signal logs; risk decisions; order acknowledgements; fill records; stop acknowledgements; resulting position snapshots; execution reconciliation report.
    
    Failure condition: Any strategy-originated order bypasses TASK A, any fill lacks corresponding recorded protection, or exchange fills cannot be reconciled.
    
    BLOCKED_SOURCE: Forward-window duration, calendar dates and minimum acceptable number of filled trades have not been supplied. These must be approved in the test plan; do not invent a minimum or claim success from an incomplete window.
    
    6. Sizing
    
    Estimate: 6 worker-hours maximum.
    
    Includes indicator/module implementation, deterministic tests, TASK A integration, historical backtest reporting integration and Demo proof instrumentation.
    
    Assumes an existing verified Binance historical data feed and demo-fapi adapter. Missing platform capabilities are separate source blockers.
    
    7. Target host
    
    Target host: Stratex-Server
    
    The strategy runs within the Stratex daemon and must use the shared risk engine hosted there.
    
    Exact deployed service mapping and runtime identity must be verified against deployment inventory.
    
    8. Live proof route
    
    Binance historical 4H candles → Turtle signal module → TASK A risk engine → Stratex execution layer on Stratex-Server → demo-fapi → Binance Futures Demo
    
    Historical proof must use Binance historical candles. Forward proof must use the configured Demo market-data and order-execution route.
    
    Mainnet execution is prohibited.
    
    9. Five-piece evidence contract
    
    - Implementation identity: Build/commit identity, deployed module identity, frozen configuration and instrument/timeframe declaration.
    - Deterministic signal evidence: Donchian calculation fixtures, ATR stop fixtures, long/short signal fixtures, exit fixtures and no-pyramiding tests.
    - Historical backtest package: Binance data provenance, date range, configuration digest, trade ledger, cost assumptions, net expectancy calculation and reproducibility record.
    - Demo forward package: Window manifest, signal log, TASK A decisions, masked exchange requests/responses, actual fill records, protective stops and exit reconciliation.
    - Acceptance and blocker record: AC-B1–AC-B6 results, unresolved source decisions, evidence references and acceptance approval.
    
    TASK C — DOUBLE VWAP RETEST STRATEGY MODULE
    
    1. Task metadata
    
    Task ID: TASK-C-STRATEX-DOUBLE-VWAP
    
    Task name: Implement mechanical Double VWAP breakout-and-retest strategy for Binance Demo.
    
    Claim
    
    When the Stratex daemon evaluates BTCUSDT or ETHUSDT 15M candles under the High/Low VWAP band and specified mechanical confirmation patterns, the Double VWAP module must produce deterministic breakout/retest entries, calculate the five-bar swing stop, manage the 1R partial exit and breakeven stop movement, and close the remaining position at 2R, satisfying TASK A's risk controls and all specified strategy rules.
    
    Research reference: Double VWAP retest research:
    
    https://www.youtube.com/watch?v=f6c952CZ2DI
    
    2. Problem statement
    
    The strategy requires a deterministic implementation of a two-line VWAP band, a breakout followed by a retest and objective candlestick confirmation.
    
    The original discretionary descriptions must not be converted into vague instructions such as "strong rejection", "good support" or "institutional buying".
    
    The strategy must use explicit price and candle conditions, and must not invent unprovided retest tolerances, partial-exit quantities or execution semantics.
    
    3. Scope in
    
    - BTCUSDT and ETHUSDT only.
    - 15M timeframe.
    - VWAP(source = High).
    - VWAP(source = Low).
    - Daily session VWAP calculation.
    - Breakout followed by retest.
    - Mechanical engulfing confirmation.
    - Mechanical shooting-star confirmation.
    - Mechanical hammer confirmation.
    - Stop at the five-bar swing extreme.
    - Partial exit at 1R.
    - Move remaining-position stop to breakeven after confirmed partial execution.
    - Full exit of remaining position at 2R.
    - Central TASK A risk-engine integration.
    - Binance historical backtest with net expectancy after costs.
    - Binance Demo forward execution and fill recording.
    
    4. Scope out
    
    - Other symbols or timeframes.
    - Subjective candle interpretation.
    - Discretionary trend confirmation.
    - Additional indicators.
    - Unspecified retest tolerance or expiry assumptions.
    - Unspecified partial-exit percentages.
    - Martingale or averaging down.
    - Mainnet trading.
    - Unverified transaction-cost inputs.
    
    5. Acceptance criteria
    
    AC-C1 — Calculate the two-line VWAP band
    
    Given completed Binance 15M candles with valid high, low and volume data,
    
    When the strategy calculates its two VWAP lines,
    
    Then it must calculate:
    
    - VWAP High using source High.
    - VWAP Low using source Low.
    
    For each daily session, the corresponding VWAP uses its selected price source weighted by volume.
    
    Measurable assertion: The calculated high-source and low-source VWAP values match deterministic volume-weighted fixtures. Both lines are independently recorded and are not swapped or replaced by ordinary close-source VWAP.
    
    Evidence to capture: Input OHLCV fixtures; daily VWAP calculation logs; session identifier; output for both lines; calculation comparison test.
    
    Failure condition: Either VWAP uses the wrong price source, wrong volume input, missing volume is silently accepted, or the two lines cannot be independently reproduced.
    
    BLOCKED_SOURCE: Although the research describes daily session VWAP, the exact daily session reset timezone/anchor and the authoritative Binance futures volume field mapping must be verified. Do not assume UTC, IST or another boundary without an approved source.
    
    AC-C2 — Detect breakout followed by a retest
    
    Given a valid two-line VWAP band and completed 15M candles,
    
    When price breaks above the upper VWAP or below the lower VWAP and later returns to the relevant band,
    
    Then the module must recognize the appropriate long-side or short-side retest setup and wait for the required mechanical confirmation before emitting an entry signal.
    
    Measurable assertion: The module records the original breakout candle, breakout side, relevant VWAP boundary, retest event and confirmation event. A breakout without a subsequent qualifying retest cannot independently generate an entry.
    
    Evidence to capture: Long and short breakout fixtures; retest fixtures; non-retest negative fixtures; event sequence log; signal/no-signal comparison.
    
    Failure condition: The module enters on breakout alone, enters before retest confirmation, or uses discretionary interpretation.
    
    BLOCKED_SOURCE: The exact retest tolerance, whether the retest requires a touch or close inside the band, maximum breakout-to-retest validity window, and confirmation order timing are unspecified. Obtain these from the original video/code or an approved deterministic specification. The module must not issue Demo entries while these parameters remain unresolved.
    
    AC-C3 — Enforce mechanical candle confirmation
    
    Given a qualifying VWAP retest,
    
    When the confirmation candle completes,
    
    Then the strategy must accept only its directionally appropriate, mechanically defined pattern.
    
    Engulfing:
    
    - The current candle body must fully engulf the previous candle body.
    - Current bullish direction is required for long confirmation.
    - Current bearish direction is required for short confirmation.
    
    Shooting star for short confirmation:
    
    - Upper wick is at least 2x the candle body.
    - The body is in the lower third of the candle range.
    
    Hammer for long confirmation:
    
    - Lower wick is at least 2x the candle body.
    - The body is in the upper third of the candle range.
    
    Measurable assertion: Each pattern passes/fails according to the stated body, wick and location calculations. Invalid or incomplete candles do not create a confirmation. Identical OHLC values always produce identical pattern decisions.
    
    Evidence to capture: Positive and negative fixtures for each accepted pattern; calculations of body size, wick size and range location; confirmation event logs.
    
    Failure condition: A subjective candle label is used instead of the mathematical definition, a wrong directional pattern is accepted, or the mechanical ratio/location rules are violated.
    
    BLOCKED_SOURCE: Candle-body edge cases, doji handling, zero-body candles and any requirement for the previous candle to have the opposite colour in an engulfing pattern must be resolved against the accepted pattern specification. No additional engulfing condition should be silently added.
    
    AC-C4 — Place the stop at the five-bar swing extreme
    
    Given an accepted long or short setup and the preceding completed 15M candles,
    
    When the initial stop-loss is calculated,
    
    Then it must use the five-bar swing extreme:
    
    - Long stop: lowest low of the preceding five completed candles.
    - Short stop: highest high of the preceding five completed candles.
    
    Measurable assertion: Stop prices match deterministic five-bar high/low fixtures and correspond to the correct side of the trade. The stop is routed through TASK A before entry execution.
    
    Evidence to capture: Five-bar input window; swing-extreme calculation; selected stop; initial risk calculation; TASK A authorization record.
    
    Failure condition: Current incomplete candle contamination, an incorrect lookback, reversed swing selection, or an entry accepted without risk-engine authorization.
    
    AC-C5 — Execute the 1R partial exit, breakeven move and 2R final exit
    
    Given an open strategy position with a confirmed initial protective stop,
    
    When the market reaches 1R,
    
    Then the configured partial quantity must be closed, and after the partial fill is confirmed the remaining position's stop must move to breakeven.
    
    When the market subsequently reaches 2R,
    
    Then the remaining position must be fully exited.
    
    Measurable assertion: The engine records the initial R calculation, partial-exit trigger, requested quantity, actual partial fills, breakeven stop amendment and final 2R exit. The remaining position quantity must reconcile with exchange position state after each event.
    
    Evidence to capture: Initial entry/stop/R calculation; 1R trigger; partial order request and fill; amended stop request and confirmation; remaining position snapshot; 2R target and final close record.
    
    Failure condition: Partial closure is not recorded, stop moves to breakeven before the required partial fill is confirmed, the remaining quantity is inconsistent, or the final target leaves an untracked residual position.
    
    BLOCKED_SOURCE: The partial-exit percentage/quantity is not specified. The exact definition of breakeven (raw entry price versus cost-adjusted break-even) and partial-quantity rounding must also be approved. The trigger must not be implemented using an invented fraction or fee assumption.
    
    AC-C6 — Produce historical backtest and Demo forward proof
    
    Given TASK A has passed, all VWAP session/retest/partial-exit blockers have been cleared and verified market data and cost inputs are available,
    
    When the strategy is backtested and subsequently run on Binance Futures Demo,
    
    Then its historical net expectancy after costs must be reported, and its Demo forward run must record signals, submitted orders, actual fills, protective stops, partial exits, breakeven changes and final exits.
    
    Measurable assertion: Historical trades and costs are traceable from source data to final net expectancy. During Demo forward execution, every executed fill and subsequent position-management event has a timestamped exchange record and reconciled quantity.
    
    Evidence to capture: Binance historical data manifest; frozen configuration; cost model; backtest trade ledger; net expectancy calculation; Demo forward-window manifest; signal logs; fill records; stop and exit order records; reconciliation report.
    
    Failure condition: Net expectancy is presented without verified costs, Demo orders bypass TASK A, or partial and final execution events cannot be reconciled.
    
    BLOCKED_SOURCE: Historical date range, actual commission assumptions, funding treatment, slippage model, forward-window duration and minimum acceptable fill count must be sourced or explicitly approved.
    
    6. Sizing
    
    Estimate: 8 worker-hours maximum.
    
    Includes dual VWAP calculation, retest state machine, mechanical pattern recognition, swing-stop calculation, partial/final position management, TASK A integration and proof instrumentation.
    
    Assumes the existing Binance candle feed and Demo execution adapter are available. Missing infrastructure requires a separately recorded dependency.
    
    7. Target host
    
    Target host: Stratex-Server
    
    Runs as an independent strategy module inside the Stratex daemon and uses TASK A for all entry authorization and risk enforcement.
    
    Exact deployment service identity must be verified against deployment inventory.
    
    8. Live proof route
    
    Binance 15M OHLCV → Double VWAP module → breakout/retest state machine → mechanical confirmation → TASK A risk engine → Stratex execution layer on Stratex-Server → demo-fapi → Binance Futures Demo
    
    The forward proof must capture complete trade lifecycle events, not merely screenshots of entry signals.
    
    Mainnet execution is prohibited.
    
    9. Five-piece evidence contract
    
    - Implementation identity: Build/commit identity, deployed module identity, frozen 15M configuration and instrument list.
    - Deterministic strategy tests: VWAP calculation fixtures, breakout/retest state tests, engulfing/shooting-star/hammer tests, five-bar stop tests and position-management tests.
    - Historical backtest package: Binance data provenance, test period, VWAP session configuration, pattern definitions, trade ledger, verified cost assumptions and net expectancy calculation.
    - Demo forward package: Window manifest, signal and retest events, TASK A decisions, entry/partial/final fills, stop confirmations, breakeven amendment and final position reconciliation.
    - Acceptance and blocker record: AC-C1–AC-C6 status, outstanding BLOCKED_SOURCE decisions, evidence references and acceptance approval.
    
    TASK D — BOLLINGER SQUEEZE + RSI STRATEGY MODULE
    
    1. Task metadata
    
    Task ID: TASK-D-STRATEX-BOLLINGER-RSI
    
    Task name: Implement Bollinger squeeze breakout strategy with RSI filter and ablation testing.
    
    Claim
    
    When the Stratex daemon evaluates BTCUSDT, ETHUSDT or SOLUSDT using completed 1H candles under Bollinger(20,2), RSI(14) and the specified squeeze/entry/exit conditions, the strategy must generate deterministic long/short breakout decisions, enforce the ATR(14)-based stop and 2R target, exit on the specified middle-band close, and produce a paired no-RSI-filter ablation backtest, satisfying TASK A's risk restrictions and preserving identical non-RSI conditions between the two backtest legs.
    
    Research reference: Bollinger Bands + RSI crypto breakout research:
    
    https://www.youtube.com/watch?v=MduGKnBIFfU
    
    2. Problem statement
    
    The module must test whether a Bollinger squeeze breakout system benefits from an RSI directional filter.
    
    Two comparable backtests are required:
    
    - Main strategy: Bollinger squeeze + breakout + RSI filter.
    - Ablation strategy: Same Bollinger squeeze/breakout and position-management rules, without the RSI filter.
    
    The ablation must isolate the effect of the RSI condition instead of introducing other parameter changes.
    
    3. Scope in
    
    - BTCUSDT, ETHUSDT and SOLUSDT only.
    - 1H timeframe.
    - Bollinger Bands(20,2).
    - RSI(14).
    - Squeeze: bandwidth in the lowest 20% of the preceding 120 bars.
    - Long entry: completed-candle close above upper Bollinger Band with RSI 40–80.
    - Short entry: completed-candle close below lower Bollinger Band with RSI 20–60.
    - Initial stop: 2 × ATR(14).
    - Profit target: 2R.
    - Exit on middle-band close.
    - Ablation backtest without RSI filter.
    - TASK A integration.
    - Historical Binance backtesting with cost-adjusted net expectancy reporting.
    - Binance Futures Demo forward proof for the main strategy.
    
    4. Scope out
    
    - Additional symbols.
    - Other timeframes.
    - Alternative indicator periods or multipliers.
    - RSI optimization.
    - Alternative squeeze thresholds.
    - Martingale, grid doubling or averaging down.
    - Discretionary trade filters.
    - Mainnet execution.
    - Claiming the RSI filter has value without the paired ablation evidence.
    
    5. Acceptance criteria
    
    AC-D1 — Calculate Bollinger Bands, RSI and squeeze condition
    
    Given completed Binance 1H candles for BTCUSDT, ETHUSDT or SOLUSDT,
    
    When the module calculates its indicators,
    
    Then it must use:
    
    - Bollinger Bands: period 20, standard-deviation multiplier 2.
    - RSI: period 14.
    - Squeeze: bandwidth in the lowest 20% of the preceding 120 bars.
    
    Measurable assertion: Indicator outputs match deterministic calculation fixtures. The squeeze output identifies whether the bandwidth meets the specified percentile condition. The module records the input window and resulting condition for every evaluated candle.
    
    Evidence to capture: OHLCV fixtures; Bollinger middle/upper/lower values; RSI values; bandwidth sequence; 120-bar comparison window; squeeze decision logs.
    
    Failure condition: Incorrect period, multiplier, timeframe, squeeze lookback, percentile threshold or use of an incomplete candle in the completed-candle signal.
    
    BLOCKED_SOURCE: The exact Bollinger standard-deviation convention, bandwidth formula/normalization, percentile calculation/interpolation and tie handling are not completely grounded in the supplied video description. These must be fixed from an authoritative implementation/source specification. Do not silently choose a percentile algorithm.
    
    AC-D2 — Enforce long and short breakout conditions with RSI
    
    Given a completed 1H candle, its Bollinger values, squeeze state and RSI value,
    
    When the close breaks above the upper band or below the lower band,
    
    Then the main strategy must apply these exact filters:
    
    Long:
    
    - Close above upper Bollinger Band.
    - RSI between 40 and 80.
    
    Short:
    
    - Close below lower Bollinger Band.
    - RSI between 20 and 60.
    
    Measurable assertion: Boundary tests include RSI equal to 40, 80, 20 and 60; values outside the relevant range do not qualify. The signal log records the close, band boundary, RSI value, squeeze state and direction.
    
    Evidence to capture: Long and short valid-signal fixtures; upper/lower boundary tests; out-of-range rejection tests; signal decision records.
    
    Failure condition: A trade is generated outside the relevant RSI range, uses the wrong directional filter or evaluates an incomplete candle.
    
    BLOCKED_SOURCE: The exact period during which a prior squeeze qualifies a subsequent breakout has not been supplied. The module must not invent a squeeze-expiry window or silently assume that a squeeze must be active on the breakout candle. Obtain an explicit source-backed rule before enabling order generation.
    
    AC-D3 — Enforce ATR stop, 2R target and middle-band exit
    
    Given a risk-authorized long or short position,
    
    When its protective stop and exit conditions are calculated,
    
    Then the module must use ATR(14) with a 2x initial stop distance, a 2R profit target and a middle-band close exit.
    
    Long initial stop: entry minus 2 × ATR(14).
    
    Short initial stop: entry plus 2 × ATR(14).
    
    Long middle-band exit: completed candle closes below the middle band.
    
    Short middle-band exit: completed candle closes above the middle band.
    
    Profit target: 2R.
    
    Measurable assertion: Stop and target prices reproduce the required calculations; the middle-band exit is triggered only by the applicable completed-candle close; all exit decisions are recorded.
    
    Evidence to capture: ATR fixture; entry/stop/R computation; long and short target calculations; middle-band exit fixtures; event log and exit reconciliation.
    
    Failure condition: Incorrect ATR period or multiplier, incorrect stop direction, target not equal to 2R, or an exit based on an incomplete candle.
    
    BLOCKED_SOURCE: ATR smoothing method and priority where the stop, target and middle-band condition overlap within a candle require a grounded execution policy. Historical OHLC candles alone may not establish the sequence of intrabar events.
    
    AC-D4 — Run a paired RSI ablation without changing other rules
    
    Given the same historical Binance candle data, same Bollinger calculations, same squeeze rules, same breakout rules, same stop/target logic, same execution assumptions and same cost model,
    
    When the ablation backtest is executed,
    
    Then the only strategy rule removed must be the RSI entry filter.
    
    The ablation leg must therefore evaluate breakout entries without the RSI 40–80 and RSI 20–60 restrictions, while retaining the same non-RSI strategy rules.
    
    Measurable assertion: Both runs use identical data identifiers, time ranges, symbols, timeframe, indicator calculations, squeeze configuration, cost inputs, position-management rules and risk restrictions. The report separately shows results for the RSI-filtered and no-RSI legs and calculates their differences.
    
    At minimum, report:
    
    - Number of trades.
    - Net expectancy after costs.
    - Profit factor.
    - Maximum drawdown.
    - Net result.
    
    No profitability or improvement threshold is invented for acceptance.
    
    Evidence to capture: Two run manifests; configuration-difference report showing RSI as the sole intentional rule difference; both trade ledgers; both cost-adjusted metric outputs; side-by-side comparison report.
    
    Failure condition: The ablation changes any non-RSI setting, uses a different data window, omits costs from either leg or fails to report the comparative results.
    
    AC-D5 — Produce a reproducible Binance historical backtest with costs
    
    Given historical Binance candles, the frozen strategy settings and verified transaction-cost inputs,
    
    When the main and ablation backtests run,
    
    Then both must produce trade-level and aggregate performance reports with net expectancy after costs.
    
    Measurable assertion: Every reported performance value can be traced to the underlying trades, cost inputs and data manifest. Re-running with identical inputs reproduces results within the documented calculation precision.
    
    Evidence to capture: Historical data manifest; main and ablation configuration digests; trade ledgers; fee/funding/slippage assumptions and sources; gross/net metrics; expectancy calculations; reproducibility record.
    
    Failure condition: Zero-cost assumptions are silently used, transaction costs are missing, main and ablation data windows differ, or a metric cannot be reconstructed from its trade ledger.
    
    BLOCKED_SOURCE: Historical test date range, fee schedule, funding treatment, slippage model, applicable instrument conversion and cost calculation conventions must be sourced. No performance result or fee number may be fabricated.
    
    AC-D6 — Complete TASK A integration and Demo forward proof
    
    Given TASK A has passed, all strategy source gates are cleared and the main Bollinger + RSI module is enabled in Demo,
    
    When the module evaluates live 1H candles and submits strategy signals,
    
    Then every entry must pass TASK A, must contain a confirmed stop-loss and must produce a recorded execution lifecycle.
    
    Measurable assertion: The Demo forward report reconciles signals, risk decisions, submitted orders, fills, protective stops and position exits. The strategy must not submit an entry without the central risk decision.
    
    Evidence to capture: Forward-window manifest; symbol/timeframe event logs; Bollinger/RSI values; squeeze and breakout decisions; TASK A authorizations; masked exchange responses; fill and stop records; final position reconciliation.
    
    Failure condition: A strategy order bypasses TASK A, protective stop confirmation is missing, or fills and resulting positions cannot be reconciled.
    
    BLOCKED_SOURCE: Forward-window duration, dates and minimum fill count must be approved in the test plan. No assumed duration or trade count may be presented as an accepted standard.
    
    6. Sizing
    
    Estimate: 7 worker-hours maximum.
    
    Includes indicator calculations, squeeze state, entry/exit logic, paired ablation implementation, deterministic tests, risk-engine integration and Demo proof instrumentation.
    
    Assumes existing historical Binance data and Demo execution facilities. New exchange infrastructure is not hidden within this estimate.
    
    7. Target host
    
    Target host: Stratex-Server
    
    Runs within the Stratex daemon and uses TASK A as the mandatory execution and risk-control authority.
    
    Exact deployment service identity and runtime mapping must be verified.
    
    8. Live proof route
    
    Binance 1H OHLCV → Bollinger/RSI module → squeeze and breakout evaluator → TASK A risk engine → Stratex execution layer on Stratex-Server → demo-fapi → Binance Futures Demo
    
    The main strategy receives Demo forward proof. The ablation requirement is specifically a paired historical backtest; no separate live trading account or additional deployment is required for the ablation leg.
    
    Mainnet execution is prohibited.
    
    9. Five-piece evidence contract
    
    - Implementation identity: Build/commit identity, deployed strategy identity, exact symbol/timeframe configuration and frozen indicator settings.
    - Deterministic strategy tests: Bollinger/RSI calculation fixtures, squeeze percentile fixtures, entry-boundary tests, stop/target/middle-band exit tests and TASK A integration tests.
    - Paired historical research package: Binance data provenance, main and ablation run manifests, isolated RSI configuration difference, trade ledgers, verified cost assumptions and comparative net expectancy report.
    - Demo forward package: Window manifest, signal records, TASK A decisions, masked exchange order/fill responses, stop acknowledgements and position reconciliation.
    - Acceptance and blocker record: AC-D1–AC-D6 results, outstanding BLOCKED_SOURCE decisions, evidence references and acceptance approval.
    
    CROSS-TASK DEPENDENCIES AND RELEASE GATES
    
    Dependency order
    
    - TASK A must pass its risk-enforcement acceptance criteria before any strategy can submit Demo entries.
    - TASK B, TASK C and TASK D must independently pass their deterministic strategy tests.
    - Every strategy must use the same TASK A enforcement interface.
    - All required strategy-specific BLOCKED_SOURCE items must be resolved before the corresponding module is enabled for Demo execution.
    - Historical backtest cost inputs must be verified before cost-adjusted net expectancy is reported.
    - Demo forward-window acceptance must use an explicitly approved test plan.
    
    Consolidated BLOCKED_SOURCE register
    
    ID | Unresolved source requirement | Required grounding
    BS-01 | Risk equity and portfolio-heat denominator | Approved Stratex risk policy and Binance account data semantics
    BS-02 | Definition of daily loss | Approved policy specifying equity anchor, PnL inclusion, fees and funding
    BS-03 | Portfolio heat treatment of open orders, reservations and hedge positions | Approved portfolio-risk specification
    BS-04 | Binance Demo API route and order acknowledgement semantics | Current official Binance USDⓈ-M documentation and deployed demo-fapi adapter configuration
    BS-05 | Contract multiplier, quantity step and precision | Current exchange instrument metadata
    BS-06 | Stop-order semantics, protection confirmation and emergency closing | Official Binance order documentation and adapter behaviour
    BS-07 | Commission, funding and slippage inputs | Applicable account fee schedule, historical funding information and sourced execution-cost model
    BS-08 | Backtest date ranges and Demo forward-window acceptance criteria | Approved experiment/test plan
    BS-09 | Turtle breakout/exit trigger timing and ATR calculation convention | Selected Turtle source/code or approved strategy specification
    BS-10 | VWAP daily reset timezone and volume field mapping | Authoritative Binance market-data specification and approved VWAP definition
    BS-11 | Double VWAP retest tolerance/expiry and partial-exit fraction | Original strategy source or explicitly approved rule specification
    BS-12 | VWAP breakeven convention and order-rounding behaviour | Approved position-management policy and exchange metadata
    BS-13 | Candle-pattern edge-case handling | Approved mechanical candlestick definitions
    BS-14 | Bollinger bandwidth formula and percentile calculation | Authoritative indicator implementation specification
    BS-15 | Squeeze-to-breakout validity window | Original strategy rule source or approved specification
    BS-16 | Same-candle conflict resolution for stops and targets | Approved execution/backtest policy and required market-data granularity
    BS-17 | Re-arm permissions and mechanism | Approved operator authorization policy
    BS-18 | Actual deployment service identity for each module | Current Stratex deployment inventory
    
    Final acceptance rule
    
    A strategy must not be marked fully accepted merely because it compiles, passes isolated indicator tests or generates visually plausible chart signals.
    
    Acceptance requires all of the following:
    
    - Its specified rules are deterministic.
    - Its calculations match evidence-backed test fixtures.
    - All mandatory TASK A risk controls are enforced.
    - Historical net expectancy is reported with verified transaction-cost assumptions.
    - Binance Demo execution records actual exchange acknowledgements and fills.
    - Open positions have confirmed protective stops.
    - The five-piece evidence contract is complete.
    - No release-blocking BLOCKED_SOURCE item remains unresolved.
    
    Task ordering: TASK A → TASK B / TASK C / TASK D.
    
    Execution environment: Binance Futures Demo only.
    
    Non-negotiable constraints: 0.1% risk per trade, 2% maximum portfolio heat, 3% daily loss circuit-breaker, 3x maximum leverage, isolated margin, confirmed stop-loss protection, no martingale and no averaging down.
    
    Dependency and sizing summary
    
    Task | Worker hours | Target host | Dependency
    TASK A — Central Risk Engine | 8 | Stratex-Server | None
    TASK B — Turtle Donchian | 6 | Stratex-Server | TASK A
    TASK C — Double VWAP | 8 | Stratex-Server | TASK A
    TASK D — Bollinger + RSI | 7 | Stratex-Server | TASK A
    Total | 29 | |
    
    These are scoped engineering estimates, not commitments that unresolved infrastructure or source blockers can be resolved within those hours.
    
    Important implementation decisions
    
    Three decisions deserve particular attention before an engineering team starts exchange integration:
    
    1. Daily loss calculation: Define precisely whether the 3% trigger includes unrealized PnL, realized PnL, fees and funding. A circuit-breaker cannot be correctly tested without an authoritative loss calculation.
    
    2. VWAP partial exit: The strategy has an exact 1R trigger but no partial quantity. The engineering team must not choose an arbitrary 50% or other fraction.
    
    3. Backtest cost model: All three strategies need real, sourced fee and funding assumptions. Reporting a positive expectancy with zero or invented transaction costs would invalidate the research.
    
    The design is intentionally strict about these dependencies because a strategy can produce correct signals while the overall trading system remains unsafe or its reported profitability remains misleading.
    
    This is the complete engineering handoff. The following shareable version contains the same four task records and source-gating requirements.
    
    Stratex — TASK A–D Implementation Pack
    
    Four engineering task records covering central risk controls, three deterministic trading strategies, demo proof and source blockers.
    
    --- VERBATIM CHATGPT REPLY ENDS ---
    
    The conversation tab (t1) is left open for review; the shareable canvas document "Stratex — TASK A–D Implementation Pack" is also available in the conversation.Done. In the same ChatGPT conversation "Crypto Strategy Research" (https://chatgpt.com/c/6b126648-6380-83e8-9e16-8877ccf9f9d9), with Thinking mode ON, I sent the follow-up brief asking ChatGPT to design the implementation tasks for the three shortlisted strategies plus one shared task, in full task-record format. ChatGPT worked for 2m 15s and returned a complete task pack: TASK A (shared central risk engine, 8 worker-hours), TASK B (Turtle Donchian, 6 hours), TASK C (Double VWAP retest, 8 hours), TASK D (Bollinger squeeze + RSI with ablation, 7 hours) — 29 hours total, all targeting Stratex-Server, demo-only on Binance USDⓈ-M Futures Demo (demo-fapi), each with claim, problem statement, scope in/out, Given/When/Then acceptance criteria with measurable assertion + evidence + failure condition, sizing, target_host, live proof route and a five-piece evidence contract, plus a cross-task dependency/release-gate section and a consolidated BLOCKED_SOURCE register (BS-01–BS-18). The four task designs are carried VERBATIM below, in a single report (the reply is well under the 50–70KB chunk threshold, so no chunking was needed). One fidelity note: ChatGPT also generated a shareable canvas document titled "Stratex — TASK A–D Implementation Pack" containing the same four task records; the verbatim text below is the chat reply itself.

--- VERBATIM CHATGPT REPLY BEGINS ---

Stratex implementation task pack — TASK A–D

Implementation design · Source gates identified

The four tasks below are designed as an integrated Stratex delivery. TASK A is the shared prerequisite. TASKS B, C and D are independent strategy modules that must use TASK A's risk engine without bypassing it.

Important execution rule: BLOCKED_SOURCE means the team must obtain the missing authoritative source or an explicit approved specification before enabling the affected behaviour. It does not authorize an engineer to choose a convenient default.

The supplied strategy parameters and risk limits are preserved.

STRATEX — IMPLEMENTATION TASK RECORDS

Task set: TASK A (Shared Risk Engine), TASK B (Turtle Donchian), TASK C (Double VWAP Retest), TASK D (Bollinger Squeeze + RSI)

Environment: Binance USDⓈ-M Futures Demo, adapter label demo-fapi

Deployment target: Stratex daemon on Stratex-Server

Delivery order: TASK A must pass before strategy tasks may submit demo orders. TASKS B, C and D can be developed independently, but each requires TASK A's accepted integration contract.

Execution restriction: Demo only. No mainnet trading or real-money execution is within scope.

Source discipline: Any unspecified operational setting, exchange behaviour, API mapping, calculation convention or test threshold that cannot be grounded in the supplied specifications, identified strategy research or a verifiable source is marked BLOCKED_SOURCE. Such a blocker must not be silently replaced by an assumed value.

TASK A — SHARED CENTRAL RISK ENGINE

1. Task metadata

Task ID: TASK-A-STRATEX-CENTRAL-RISK

Task name: Implement central risk engine and mandatory order-control enforcement for the Stratex daemon.

Claim

When the Stratex daemon submits, modifies or manages a trading order under an account, position and risk state, the central risk engine must calculate and enforce the specified per-trade risk, portfolio heat, daily loss, leverage, margin and position-protection restrictions, producing an auditable accept, resize, reject or halt outcome, satisfying all configured risk limits and preventing any strategy from bypassing enforcement.

Problem statement

The three strategy modules must not implement separate or inconsistent risk controls.

Without one shared enforcement point, separate strategies could each pass their own checks while collectively exceeding portfolio heat, continuing after the daily loss threshold, increasing position size following losses, or creating positions without confirmed stop-loss protection.

The Stratex daemon needs one central risk authority between every strategy's signal generation and exchange execution.

It must enforce:

Control | Mandatory specification
Risk per trade | 0.1%
Maximum portfolio heat | 2%
Daily loss circuit-breaker | 3%
Maximum leverage | 3x
Margin mode | Isolated
Position protection | Confirmed stop-loss required
Martingale | Prohibited
Averaging down | Prohibited

The daily circuit-breaker must:

- Cancel outstanding entry orders.
- Close open positions using reduce-only orders.
- Disable all new entries.
- Remain disabled after the next UTC day begins.
- Require an explicit re-arm before entries are permitted again.

2. Scope in

- One shared risk evaluation and enforcement service within the Stratex daemon.
- Risk-based position sizing derived from entry-to-stop distance.
- Central aggregation and enforcement of portfolio heat.
- Daily-loss circuit-breaker and persistent halted state.
- Entry-order cancellation when the circuit-breaker activates.
- Reduce-only position closing after circuit-breaker activation.
- Leverage restriction to 3x maximum.
- Isolated-margin enforcement.
- Mandatory confirmed stop-loss protection for every open position.
- Rejection or safe handling of orders when stop protection cannot be confirmed.
- Prevention of martingale sizing and averaging down.
- Central authorization of all strategy-originated entry requests.
- Controlled Binance Demo account tests demonstrating actual refusal and halt behaviour.
- Structured risk-decision and exchange-execution audit evidence.

3. Scope out

- Strategy-specific indicator calculations.
- Optimizing any strategy's entry or exit parameters.
- Mainnet execution.
- Raising the 0.1% trade-risk allowance.
- Raising the 2% portfolio heat ceiling.
- Raising the 3% daily loss threshold.
- Raising the 3x leverage ceiling.
- Martingale, grid doubling or recovery sizing.
- Averaging down or increasing exposure to rescue a losing trade.
- Replacing exchange-confirmed order state with an assumed successful order.
- Inventing commission rates, slippage assumptions, funding rates, account equity semantics or Binance endpoint paths.

4. Acceptance criteria

AC-A1 — Enforce position sizing from stop distance

Given a valid account-risk input, proposed entry price, stop-loss price and verified exchange instrument metadata,

When a strategy requests a position,

Then the risk engine must calculate the maximum permitted position using:

risk_budget = 0.001 × risk_equity

stop_distance = abs(entry_price - stop_price)

quantity = risk_budget / (stop_distance × contract_multiplier)

The submitted quantity must be rounded down to exchange-permitted precision and must not produce planned entry-to-stop price risk greater than 0.1% of the selected risk equity.

Measurable assertion: Every accepted entry has a recorded risk budget, entry, stop, contract multiplier, calculated quantity and resulting planned stop risk. Requests with invalid or missing stop distance are rejected. Requests that cannot satisfy the risk limit after exchange quantity rounding are rejected rather than rounded upwards.

Evidence to capture: Deterministic sizing test output; input/output fixtures; calculated risk budget; stop distance; quantity before and after exchange rounding; risk-engine decision log; demo order record where applicable.

Failure condition: Any accepted order exceeds the 0.1% planned price-risk allowance, uses an unverified multiplier or quantity filter, or is accepted without a valid stop.

BLOCKED_SOURCE: The authoritative definition of risk_equity (wallet balance, account equity, margin equity or another approved basis), contract multiplier/quantity conversion, exchange precision filters, and whether transaction costs must be included in the 0.1% allowance must be sourced before activation. Ground these from the approved risk policy, Binance account/instrument metadata and commission information.

AC-A2 — Enforce maximum 2% portfolio heat

Given the current portfolio's recorded open-position risk and a new proposed position's calculated risk,

When the engine evaluates the additional exposure,

Then the resulting portfolio heat must never exceed 2%.

Measurable assertion: An order that would take calculated heat above 2% is rejected. An order whose resulting calculated heat is within the 2% limit may be accepted, subject to all other controls. The reported heat must be reproducible from the recorded position and stop data.

Evidence to capture: Portfolio heat calculation snapshots; individual position-risk records; new-order risk reservation; accepted/rejected decision logs; controlled demo account state before and after the request.

Failure condition: The engine accepts an order that takes calculated heat above 2%, omits an existing position from the calculation, or cannot reproduce its heat calculation from recorded inputs.

BLOCKED_SOURCE: The approved definition of portfolio heat must specify the denominator, treatment of working entry orders, reserved/unfilled orders, simultaneous strategies, hedge-mode positions and cross-position offsets. Until specified, use no undocumented netting or offset assumption and do not enable order submission with an ambiguous heat calculation.

AC-A3 — Enforce the 3% daily-loss circuit-breaker

Given an active demo account, existing positions, outstanding entry orders and an authoritative daily-loss state,

When the recorded daily loss reaches or exceeds 3%,

Then the engine must:

- Activate the daily halt.
- Cancel outstanding entry orders.
- Submit reduce-only closing orders for open positions.
- Refuse all new entry requests.
- Preserve the disabled state across the next UTC day boundary.
- Permit new entries only after an explicit re-arm.

Measurable assertion: At the 3% trigger, the halt state changes to active; all identified outstanding entries receive cancellation requests; all identified open positions receive reduce-only closing requests; and subsequent entry requests are rejected. Advancing the simulated clock to the next UTC day does not clear the halt. An explicit authorized re-arm is required before entries are accepted.

Evidence to capture: Pre-trigger account state; daily-loss input; breaker transition event; exchange cancellation acknowledgements; reduce-only order acknowledgements and fills; post-trigger account position state; next-UTC-day test; explicit re-arm event; subsequent entry decision.

Failure condition: The engine allows a new entry after the trigger, omits an outstanding entry from cancellation, attempts a non-reduce-only emergency close, silently clears the halt at UTC rollover, or reports successful closure without exchange confirmation.

BLOCKED_SOURCE: The daily equity anchor, realized/unrealized PnL inclusion, fees/funding treatment, exact daily-loss computation and authorized re-arm mechanism/actor must be grounded in the approved risk policy and exchange/account data semantics. The 3% trigger and UTC rollover behaviour are fixed requirements.

AC-A4 — Enforce isolated margin and maximum 3x leverage

Given an instrument and an entry request from any strategy,

When the risk engine prepares the order,

Then the instrument must use isolated margin and configured leverage must not exceed 3x.

Measurable assertion: Every accepted demo position has verified isolated margin mode and leverage at or below 3x. Requests requiring leverage above 3x or for which isolated margin cannot be verified are rejected.

Evidence to capture: Pre-order margin configuration; leverage configuration; exchange acknowledgements; post-order position information; risk-engine decision log.

Failure condition: An order is accepted without confirmed isolated margin or with configured leverage greater than 3x.

BLOCKED_SOURCE: Exact Binance Demo API operations, acknowledgement fields, supported account/position mode and configured demo-fapi mappings must be obtained from the current official Binance documentation and deployed adapter configuration. Do not invent endpoint names.

AC-A5 — Never leave an open position without a confirmed stop-loss

Given an accepted entry request,

When the exchange reports a position fill,

Then the engine must establish and verify the corresponding protective stop-loss before considering the position protected or permitting continued normal operation.

If protection cannot be confirmed, the engine must prevent further entries and initiate a reduce-only close of the unprotected exposure.

Measurable assertion: Every open position recorded as protected has a matching exchange-confirmed stop-loss with the correct instrument, side and quantity coverage. Failed, rejected, missing or unconfirmed protective orders cannot be treated as successful protection.

Evidence to capture: Entry order and fill records; protective-stop request; exchange response; stop order identifier and state; matched position snapshot; induced stop-rejection test; emergency reduce-only closing requests and fills.

Failure condition: Any open position is accepted as protected without an exchange-confirmed matching stop, or the engine continues opening new positions after a protection failure.

BLOCKED_SOURCE: Exact exchange stop-order type, trigger-price basis, order-status acknowledgement semantics, partial-fill quantity updates, amendment behaviour and emergency-close API mapping must be grounded in Binance documentation and the existing adapter.

AC-A6 — Prevent martingale and averaging down

Given a previous losing trade, an existing losing position or a strategy request to increase exposure at a worse average entry price,

When the strategy requests a new position or additional quantity,

Then the engine must not increase risk in response to prior losses and must reject averaging-down exposure.

Measurable assertion: The configured per-trade risk allowance remains 0.1% irrespective of consecutive losses or previous trade outcomes. An exposure-increasing request that averages down into a losing position is rejected. The engine produces a reason code for each rejection.

Evidence to capture: Sequential-loss test fixtures; calculated risk budgets before and after losses; attempted averaging-down request; rejection log; position and quantity snapshots.

Failure condition: Position risk increases because of a previous loss, the engine enlarges quantity as a recovery mechanism, or an averaging-down request is accepted.

AC-A7 — Make the central risk engine mandatory for all strategies

Given an entry request originating from Turtle, Double VWAP or Bollinger + RSI,

When the request reaches Stratex order execution,

Then it must pass through the same central risk evaluation and enforcement path.

Measurable assertion: All three strategy-originated entry flows produce a central risk decision identifier before exchange submission. No strategy has a callable execution path that submits an entry without this decision.

Evidence to capture: Integration tests for all three strategy interfaces; decision-to-order correlation logs; code/dependency review; negative test demonstrating that a missing or denied risk authorization prevents exchange submission.

Failure condition: A strategy can submit an order without a successful TASK A authorization, or uses a separate risk implementation with different limits.

5. Sizing

Estimate: 8 worker-hours maximum.

Includes central enforcement logic, deterministic tests, strategy integration contract and controlled demo-account proof.

Does not include a new Binance adapter, new account infrastructure or a separate data-platform build. If any of those are absent, record a separate BLOCKED_SOURCE dependency rather than hiding it inside this estimate.

6. Target host

Target host: Stratex-Server

The engine must run within the Stratex daemon deployment on this host.

Exact VM identifier, deployment service identity and runtime process mapping must be verified against the deployment inventory. Do not invent a hostname or file path.

7. Live proof route

Stratex daemon on Stratex-Server → central risk engine → configured Binance USDⓈ-M Futures Demo adapter (demo-fapi) → Demo account

Perform controlled demo-account scenarios demonstrating:

- Position sizing at the 0.1% risk boundary.
- Rejection when proposed portfolio heat exceeds 2%.
- Daily-loss trigger at 3%, including cancellation, reduce-only closing and persistent halt.
- Refusal of leverage above 3x and confirmation of isolated margin.
- Stop-loss confirmation and induced protection failure.
- Martingale/averaging-down refusal.

Risk-state injection may be used to make threshold tests deterministic, but synthetic injected state must be labelled as such. Exchange actions and their resulting states must still be verified through the Demo account.

No mainnet calls are permitted.

8. Five-piece evidence contract

- Implementation identity: Commit/build identity, deployed build identity, configuration digest and dirty/clean state.
- Deterministic risk evidence: Test report, fixtures and outputs for sizing, portfolio heat, circuit-breaker, leverage, margin, stop protection and prohibited sizing behaviour.
- Controlled demo scenario manifest: Scenario IDs, initial account state, injected conditions where used, triggering inputs, timestamps and expected outcomes.
- Exchange audit evidence: Masked request/response records, order identifiers, cancellation acknowledgements, reduce-only closing orders, fills, protective-stop confirmations and final position snapshots.
- Acceptance and blocker record: Completed AC-A1–AC-A7 matrix, evidence references, outstanding BLOCKED_SOURCE items and authorized approval.

TASK B — TURTLE DONCHIAN STRATEGY MODULE

1. Task metadata

Task ID: TASK-B-STRATEX-TURTLE-DONCHIAN

Task name: Implement deterministic Turtle Donchian breakout strategy for Binance Demo.

Claim

When the Stratex daemon evaluates BTCUSDT or ETHUSDT market data on completed 4H candles under the specified Donchian and ATR settings, the Turtle module must produce long and short breakout/exit decisions, calculate the specified protective stop, prevent pyramiding and route all permitted entries through TASK A, satisfying the strategy's fixed parameters and shared risk restrictions.

Research reference: Turtle Trading implementation research and the selected video:

https://www.youtube.com/watch?v=dk9c7jC3VO4

The task's required parameters below are authoritative implementation inputs; any remaining execution semantics must be grounded separately.

2. Problem statement

Stratex needs a deterministic trend-following strategy that can identify Donchian channel breakouts, protect positions using an ATR-based stop and exit when the opposing channel is breached.

The module must not use discretionary trend assessments, manual confirmation or pyramiding.

3. Scope in

- BTCUSDT and ETHUSDT only.
- 4H timeframe.
- Donchian(20) entry channel.
- Donchian(10) exit channel.
- ATR(20), stop multiplier 2x.
- Long and short directions.
- No pyramiding.
- Completed-candle evaluation.
- Central risk-engine integration.
- Binance historical candle backtesting.
- Net expectancy after costs reporting.
- Binance Futures Demo forward execution.
- Recording actual demo fills and order events.

4. Scope out

- Additional instruments.
- Additional timeframes.
- Alternative Turtle parameter sets.
- Pyramiding or scaling into positions.
- Martingale or averaging down.
- Discretionary entry confirmation.
- Optimization of channel lengths or ATR multipliers.
- Mainnet execution.
- Unverified fee, funding or slippage assumptions.

5. Acceptance criteria

AC-B1 — Enforce instruments, timeframe and channel calculations

Given historical or live Binance candles for BTCUSDT or ETHUSDT,

When the Turtle module evaluates the 4H strategy,

Then it must use Donchian(20) for entries and Donchian(10) for exits.

The channel levels are:

- Entry upper boundary: highest high of the preceding 20 completed bars.
- Entry lower boundary: lowest low of the preceding 20 completed bars.
- Long exit boundary: lowest low of the preceding 10 completed bars.
- Short exit boundary: highest high of the preceding 10 completed bars.

The current incomplete candle must not contaminate completed-bar channel calculations.

Measurable assertion: Indicator outputs match deterministic candle fixtures for each required boundary. The module does not generate strategy calculations for unsupported instruments or timeframes.

Evidence to capture: Candle fixture; timestamped calculation output; exact lookback inputs; resulting channel values; unsupported-symbol/timeframe rejection test.

Failure condition: Wrong lookback, wrong direction, current-incomplete-bar contamination, unsupported market activation or inconsistent indicator calculations.

AC-B2 — Produce deterministic breakout and channel-exit decisions

Given completed 4H candles and the Donchian channel boundaries,

When an entry or exit breakout occurs,

Then the module must emit the corresponding long, short or exit intent using the approved breakout and execution interpretation.

Measurable assertion: Identical input candles and configuration always produce identical signal decisions. The module records the triggering candle, relevant channel boundary, direction and signal time. No signal is generated from incomplete candles.

Evidence to capture: Entry/exit fixture sets for both directions; channel values; emitted signal records; replay test demonstrating deterministic output.

Failure condition: Signals depend on discretionary judgment, current incomplete candles, or an undocumented breakout interpretation.

BLOCKED_SOURCE: The source material describes a price breakout but does not fully establish whether the live trigger is an intrabar touch or completed-candle close, nor the exact order-submission/fill timing. Obtain the relevant video/code evidence or an approved strategy specification. The module must not be enabled for exchange orders while this is unresolved.

AC-B3 — Apply ATR(20) stop and Donchian(10) exits

Given a permitted strategy entry and verified ATR data,

When the module calculates the initial protective stop and monitors the position,

Then the initial stop distance must use exactly 2 × ATR(20), and the opposite Donchian(10) boundary must be used for channel-based exit decisions.

Long stop: entry price minus 2 × ATR(20).

Short stop: entry price plus 2 × ATR(20).

Measurable assertion: Recorded stop prices reproduce the required ATR multiplier and direction. Exit decisions reference the required opposite Donchian(10) boundary.

Evidence to capture: ATR fixture; selected entry price; stop calculation; channel exit fixture; resulting stop and exit decision logs.

Failure condition: Incorrect ATR period, incorrect multiplier, reversed stop direction or use of an unapproved exit boundary.

BLOCKED_SOURCE: ATR smoothing/calculation method (for example, the authoritative implementation convention) is not completely established by the task inputs. Same-candle stop/channel-exit precedence and historical intrabar ordering also require a grounded execution specification.

AC-B4 — Enforce long/short support and no pyramiding

Given an existing Turtle position on an instrument,

When another entry signal arrives for that same instrument and strategy,

Then the module must not add further quantity or pyramid into the existing position.

Measurable assertion: The strategy maintains no more than one active Turtle position per instrument and does not increase its exposure through a second same-direction signal while that position remains open. Both long and short entry logic must pass deterministic tests.

Evidence to capture: Long signal fixtures; short signal fixtures; repeated-signal test; open-position snapshot; rejected additional-entry log.

Failure condition: Repeated signals increase position size, pyramiding occurs, or either direction is unsupported.

AC-B5 — Produce a Binance historical backtest with net expectancy after costs

Given historical Binance candles for both required instruments, the frozen strategy configuration and verified cost inputs,

When the historical backtest executes,

Then it must report gross and net performance, including net expectancy after costs, with reproducible trade-level results.

Measurable assertion: The report identifies the tested symbols, 4H timeframe, Donchian settings, ATR settings, data period, cost assumptions, complete trade records and calculated net expectancy. Re-running the same backtest against the same immutable inputs must reproduce the results within the explicitly documented calculation precision.

Net expectancy must not be reported as cost-adjusted if the required cost inputs are missing.

Evidence to capture: Data provenance; immutable strategy configuration; backtest run identity; trade ledger; entry/exit prices; costs per trade; aggregate net expectancy calculation; run reproducibility result.

Failure condition: Missing historical data provenance, silent zero-fee assumptions, omitted costs, missing trades or unreproducible expectancy calculations.

BLOCKED_SOURCE: Historical test date range, authoritative fee schedule for the Demo-equivalent execution assumptions, funding treatment, slippage model and any applicable contract conversion must be sourced. No fee or performance value may be fabricated.

AC-B6 — Complete the Binance Demo forward proof

Given TASK A has passed, the Turtle module's source gates have been cleared and the strategy is enabled for Demo,

When the daemon evaluates the live 4H market stream over an approved forward-testing window,

Then each strategy signal must be risk-authorized before order submission, and every executed fill must be recorded with its associated protective stop and position state.

Measurable assertion: Every observed signal has a recorded decision; every submitted entry has a TASK A authorization; every fill has a corresponding exchange fill record and confirmed protective stop; every exit has a reconciled exchange outcome.

The forward report must distinguish signals, rejected orders, submitted orders, partial fills, completed fills and periods with no trades.

Evidence to capture: Forward-window start/end; market candle identifiers; signal logs; risk decisions; order acknowledgements; fill records; stop acknowledgements; resulting position snapshots; execution reconciliation report.

Failure condition: Any strategy-originated order bypasses TASK A, any fill lacks corresponding recorded protection, or exchange fills cannot be reconciled.

BLOCKED_SOURCE: Forward-window duration, calendar dates and minimum acceptable number of filled trades have not been supplied. These must be approved in the test plan; do not invent a minimum or claim success from an incomplete window.

6. Sizing

Estimate: 6 worker-hours maximum.

Includes indicator/module implementation, deterministic tests, TASK A integration, historical backtest reporting integration and Demo proof instrumentation.

Assumes an existing verified Binance historical data feed and demo-fapi adapter. Missing platform capabilities are separate source blockers.

7. Target host

Target host: Stratex-Server

The strategy runs within the Stratex daemon and must use the shared risk engine hosted there.

Exact deployed service mapping and runtime identity must be verified against deployment inventory.

8. Live proof route

Binance historical 4H candles → Turtle signal module → TASK A risk engine → Stratex execution layer on Stratex-Server → demo-fapi → Binance Futures Demo

Historical proof must use Binance historical candles. Forward proof must use the configured Demo market-data and order-execution route.

Mainnet execution is prohibited.

9. Five-piece evidence contract

- Implementation identity: Build/commit identity, deployed module identity, frozen configuration and instrument/timeframe declaration.
- Deterministic signal evidence: Donchian calculation fixtures, ATR stop fixtures, long/short signal fixtures, exit fixtures and no-pyramiding tests.
- Historical backtest package: Binance data provenance, date range, configuration digest, trade ledger, cost assumptions, net expectancy calculation and reproducibility record.
- Demo forward package: Window manifest, signal log, TASK A decisions, masked exchange requests/responses, actual fill records, protective stops and exit reconciliation.
- Acceptance and blocker record: AC-B1–AC-B6 results, unresolved source decisions, evidence references and acceptance approval.

TASK C — DOUBLE VWAP RETEST STRATEGY MODULE

1. Task metadata

Task ID: TASK-C-STRATEX-DOUBLE-VWAP

Task name: Implement mechanical Double VWAP breakout-and-retest strategy for Binance Demo.

Claim

When the Stratex daemon evaluates BTCUSDT or ETHUSDT 15M candles under the High/Low VWAP band and specified mechanical confirmation patterns, the Double VWAP module must produce deterministic breakout/retest entries, calculate the five-bar swing stop, manage the 1R partial exit and breakeven stop movement, and close the remaining position at 2R, satisfying TASK A's risk controls and all specified strategy rules.

Research reference: Double VWAP retest research:

https://www.youtube.com/watch?v=f6c952CZ2DI

2. Problem statement

The strategy requires a deterministic implementation of a two-line VWAP band, a breakout followed by a retest and objective candlestick confirmation.

The original discretionary descriptions must not be converted into vague instructions such as "strong rejection", "good support" or "institutional buying".

The strategy must use explicit price and candle conditions, and must not invent unprovided retest tolerances, partial-exit quantities or execution semantics.

3. Scope in

- BTCUSDT and ETHUSDT only.
- 15M timeframe.
- VWAP(source = High).
- VWAP(source = Low).
- Daily session VWAP calculation.
- Breakout followed by retest.
- Mechanical engulfing confirmation.
- Mechanical shooting-star confirmation.
- Mechanical hammer confirmation.
- Stop at the five-bar swing extreme.
- Partial exit at 1R.
- Move remaining-position stop to breakeven after confirmed partial execution.
- Full exit of remaining position at 2R.
- Central TASK A risk-engine integration.
- Binance historical backtest with net expectancy after costs.
- Binance Demo forward execution and fill recording.

4. Scope out

- Other symbols or timeframes.
- Subjective candle interpretation.
- Discretionary trend confirmation.
- Additional indicators.
- Unspecified retest tolerance or expiry assumptions.
- Unspecified partial-exit percentages.
- Martingale or averaging down.
- Mainnet trading.
- Unverified transaction-cost inputs.

5. Acceptance criteria

AC-C1 — Calculate the two-line VWAP band

Given completed Binance 15M candles with valid high, low and volume data,

When the strategy calculates its two VWAP lines,

Then it must calculate:

- VWAP High using source High.
- VWAP Low using source Low.

For each daily session, the corresponding VWAP uses its selected price source weighted by volume.

Measurable assertion: The calculated high-source and low-source VWAP values match deterministic volume-weighted fixtures. Both lines are independently recorded and are not swapped or replaced by ordinary close-source VWAP.

Evidence to capture: Input OHLCV fixtures; daily VWAP calculation logs; session identifier; output for both lines; calculation comparison test.

Failure condition: Either VWAP uses the wrong price source, wrong volume input, missing volume is silently accepted, or the two lines cannot be independently reproduced.

BLOCKED_SOURCE: Although the research describes daily session VWAP, the exact daily session reset timezone/anchor and the authoritative Binance futures volume field mapping must be verified. Do not assume UTC, IST or another boundary without an approved source.

AC-C2 — Detect breakout followed by a retest

Given a valid two-line VWAP band and completed 15M candles,

When price breaks above the upper VWAP or below the lower VWAP and later returns to the relevant band,

Then the module must recognize the appropriate long-side or short-side retest setup and wait for the required mechanical confirmation before emitting an entry signal.

Measurable assertion: The module records the original breakout candle, breakout side, relevant VWAP boundary, retest event and confirmation event. A breakout without a subsequent qualifying retest cannot independently generate an entry.

Evidence to capture: Long and short breakout fixtures; retest fixtures; non-retest negative fixtures; event sequence log; signal/no-signal comparison.

Failure condition: The module enters on breakout alone, enters before retest confirmation, or uses discretionary interpretation.

BLOCKED_SOURCE: The exact retest tolerance, whether the retest requires a touch or close inside the band, maximum breakout-to-retest validity window, and confirmation order timing are unspecified. Obtain these from the original video/code or an approved deterministic specification. The module must not issue Demo entries while these parameters remain unresolved.

AC-C3 — Enforce mechanical candle confirmation

Given a qualifying VWAP retest,

When the confirmation candle completes,

Then the strategy must accept only its directionally appropriate, mechanically defined pattern.

Engulfing:

- The current candle body must fully engulf the previous candle body.
- Current bullish direction is required for long confirmation.
- Current bearish direction is required for short confirmation.

Shooting star for short confirmation:

- Upper wick is at least 2x the candle body.
- The body is in the lower third of the candle range.

Hammer for long confirmation:

- Lower wick is at least 2x the candle body.
- The body is in the upper third of the candle range.

Measurable assertion: Each pattern passes/fails according to the stated body, wick and location calculations. Invalid or incomplete candles do not create a confirmation. Identical OHLC values always produce identical pattern decisions.

Evidence to capture: Positive and negative fixtures for each accepted pattern; calculations of body size, wick size and range location; confirmation event logs.

Failure condition: A subjective candle label is used instead of the mathematical definition, a wrong directional pattern is accepted, or the mechanical ratio/location rules are violated.

BLOCKED_SOURCE: Candle-body edge cases, doji handling, zero-body candles and any requirement for the previous candle to have the opposite colour in an engulfing pattern must be resolved against the accepted pattern specification. No additional engulfing condition should be silently added.

AC-C4 — Place the stop at the five-bar swing extreme

Given an accepted long or short setup and the preceding completed 15M candles,

When the initial stop-loss is calculated,

Then it must use the five-bar swing extreme:

- Long stop: lowest low of the preceding five completed candles.
- Short stop: highest high of the preceding five completed candles.

Measurable assertion: Stop prices match deterministic five-bar high/low fixtures and correspond to the correct side of the trade. The stop is routed through TASK A before entry execution.

Evidence to capture: Five-bar input window; swing-extreme calculation; selected stop; initial risk calculation; TASK A authorization record.

Failure condition: Current incomplete candle contamination, an incorrect lookback, reversed swing selection, or an entry accepted without risk-engine authorization.

AC-C5 — Execute the 1R partial exit, breakeven move and 2R final exit

Given an open strategy position with a confirmed initial protective stop,

When the market reaches 1R,

Then the configured partial quantity must be closed, and after the partial fill is confirmed the remaining position's stop must move to breakeven.

When the market subsequently reaches 2R,

Then the remaining position must be fully exited.

Measurable assertion: The engine records the initial R calculation, partial-exit trigger, requested quantity, actual partial fills, breakeven stop amendment and final 2R exit. The remaining position quantity must reconcile with exchange position state after each event.

Evidence to capture: Initial entry/stop/R calculation; 1R trigger; partial order request and fill; amended stop request and confirmation; remaining position snapshot; 2R target and final close record.

Failure condition: Partial closure is not recorded, stop moves to breakeven before the required partial fill is confirmed, the remaining quantity is inconsistent, or the final target leaves an untracked residual position.

BLOCKED_SOURCE: The partial-exit percentage/quantity is not specified. The exact definition of breakeven (raw entry price versus cost-adjusted break-even) and partial-quantity rounding must also be approved. The trigger must not be implemented using an invented fraction or fee assumption.

AC-C6 — Produce historical backtest and Demo forward proof

Given TASK A has passed, all VWAP session/retest/partial-exit blockers have been cleared and verified market data and cost inputs are available,

When the strategy is backtested and subsequently run on Binance Futures Demo,

Then its historical net expectancy after costs must be reported, and its Demo forward run must record signals, submitted orders, actual fills, protective stops, partial exits, breakeven changes and final exits.

Measurable assertion: Historical trades and costs are traceable from source data to final net expectancy. During Demo forward execution, every executed fill and subsequent position-management event has a timestamped exchange record and reconciled quantity.

Evidence to capture: Binance historical data manifest; frozen configuration; cost model; backtest trade ledger; net expectancy calculation; Demo forward-window manifest; signal logs; fill records; stop and exit order records; reconciliation report.

Failure condition: Net expectancy is presented without verified costs, Demo orders bypass TASK A, or partial and final execution events cannot be reconciled.

BLOCKED_SOURCE: Historical date range, actual commission assumptions, funding treatment, slippage model, forward-window duration and minimum acceptable fill count must be sourced or explicitly approved.

6. Sizing

Estimate: 8 worker-hours maximum.

Includes dual VWAP calculation, retest state machine, mechanical pattern recognition, swing-stop calculation, partial/final position management, TASK A integration and proof instrumentation.

Assumes the existing Binance candle feed and Demo execution adapter are available. Missing infrastructure requires a separately recorded dependency.

7. Target host

Target host: Stratex-Server

Runs as an independent strategy module inside the Stratex daemon and uses TASK A for all entry authorization and risk enforcement.

Exact deployment service identity must be verified against deployment inventory.

8. Live proof route

Binance 15M OHLCV → Double VWAP module → breakout/retest state machine → mechanical confirmation → TASK A risk engine → Stratex execution layer on Stratex-Server → demo-fapi → Binance Futures Demo

The forward proof must capture complete trade lifecycle events, not merely screenshots of entry signals.

Mainnet execution is prohibited.

9. Five-piece evidence contract

- Implementation identity: Build/commit identity, deployed module identity, frozen 15M configuration and instrument list.
- Deterministic strategy tests: VWAP calculation fixtures, breakout/retest state tests, engulfing/shooting-star/hammer tests, five-bar stop tests and position-management tests.
- Historical backtest package: Binance data provenance, test period, VWAP session configuration, pattern definitions, trade ledger, verified cost assumptions and net expectancy calculation.
- Demo forward package: Window manifest, signal and retest events, TASK A decisions, entry/partial/final fills, stop confirmations, breakeven amendment and final position reconciliation.
- Acceptance and blocker record: AC-C1–AC-C6 status, outstanding BLOCKED_SOURCE decisions, evidence references and acceptance approval.

TASK D — BOLLINGER SQUEEZE + RSI STRATEGY MODULE

1. Task metadata

Task ID: TASK-D-STRATEX-BOLLINGER-RSI

Task name: Implement Bollinger squeeze breakout strategy with RSI filter and ablation testing.

Claim

When the Stratex daemon evaluates BTCUSDT, ETHUSDT or SOLUSDT using completed 1H candles under Bollinger(20,2), RSI(14) and the specified squeeze/entry/exit conditions, the strategy must generate deterministic long/short breakout decisions, enforce the ATR(14)-based stop and 2R target, exit on the specified middle-band close, and produce a paired no-RSI-filter ablation backtest, satisfying TASK A's risk restrictions and preserving identical non-RSI conditions between the two backtest legs.

Research reference: Bollinger Bands + RSI crypto breakout research:

https://www.youtube.com/watch?v=MduGKnBIFfU

2. Problem statement

The module must test whether a Bollinger squeeze breakout system benefits from an RSI directional filter.

Two comparable backtests are required:

- Main strategy: Bollinger squeeze + breakout + RSI filter.
- Ablation strategy: Same Bollinger squeeze/breakout and position-management rules, without the RSI filter.

The ablation must isolate the effect of the RSI condition instead of introducing other parameter changes.

3. Scope in

- BTCUSDT, ETHUSDT and SOLUSDT only.
- 1H timeframe.
- Bollinger Bands(20,2).
- RSI(14).
- Squeeze: bandwidth in the lowest 20% of the preceding 120 bars.
- Long entry: completed-candle close above upper Bollinger Band with RSI 40–80.
- Short entry: completed-candle close below lower Bollinger Band with RSI 20–60.
- Initial stop: 2 × ATR(14).
- Profit target: 2R.
- Exit on middle-band close.
- Ablation backtest without RSI filter.
- TASK A integration.
- Historical Binance backtesting with cost-adjusted net expectancy reporting.
- Binance Futures Demo forward proof for the main strategy.

4. Scope out

- Additional symbols.
- Other timeframes.
- Alternative indicator periods or multipliers.
- RSI optimization.
- Alternative squeeze thresholds.
- Martingale, grid doubling or averaging down.
- Discretionary trade filters.
- Mainnet execution.
- Claiming the RSI filter has value without the paired ablation evidence.

5. Acceptance criteria

AC-D1 — Calculate Bollinger Bands, RSI and squeeze condition

Given completed Binance 1H candles for BTCUSDT, ETHUSDT or SOLUSDT,

When the module calculates its indicators,

Then it must use:

- Bollinger Bands: period 20, standard-deviation multiplier 2.
- RSI: period 14.
- Squeeze: bandwidth in the lowest 20% of the preceding 120 bars.

Measurable assertion: Indicator outputs match deterministic calculation fixtures. The squeeze output identifies whether the bandwidth meets the specified percentile condition. The module records the input window and resulting condition for every evaluated candle.

Evidence to capture: OHLCV fixtures; Bollinger middle/upper/lower values; RSI values; bandwidth sequence; 120-bar comparison window; squeeze decision logs.

Failure condition: Incorrect period, multiplier, timeframe, squeeze lookback, percentile threshold or use of an incomplete candle in the completed-candle signal.

BLOCKED_SOURCE: The exact Bollinger standard-deviation convention, bandwidth formula/normalization, percentile calculation/interpolation and tie handling are not completely grounded in the supplied video description. These must be fixed from an authoritative implementation/source specification. Do not silently choose a percentile algorithm.

AC-D2 — Enforce long and short breakout conditions with RSI

Given a completed 1H candle, its Bollinger values, squeeze state and RSI value,

When the close breaks above the upper band or below the lower band,

Then the main strategy must apply these exact filters:

Long:

- Close above upper Bollinger Band.
- RSI between 40 and 80.

Short:

- Close below lower Bollinger Band.
- RSI between 20 and 60.

Measurable assertion: Boundary tests include RSI equal to 40, 80, 20 and 60; values outside the relevant range do not qualify. The signal log records the close, band boundary, RSI value, squeeze state and direction.

Evidence to capture: Long and short valid-signal fixtures; upper/lower boundary tests; out-of-range rejection tests; signal decision records.

Failure condition: A trade is generated outside the relevant RSI range, uses the wrong directional filter or evaluates an incomplete candle.

BLOCKED_SOURCE: The exact period during which a prior squeeze qualifies a subsequent breakout has not been supplied. The module must not invent a squeeze-expiry window or silently assume that a squeeze must be active on the breakout candle. Obtain an explicit source-backed rule before enabling order generation.

AC-D3 — Enforce ATR stop, 2R target and middle-band exit

Given a risk-authorized long or short position,

When its protective stop and exit conditions are calculated,

Then the module must use ATR(14) with a 2x initial stop distance, a 2R profit target and a middle-band close exit.

Long initial stop: entry minus 2 × ATR(14).

Short initial stop: entry plus 2 × ATR(14).

Long middle-band exit: completed candle closes below the middle band.

Short middle-band exit: completed candle closes above the middle band.

Profit target: 2R.

Measurable assertion: Stop and target prices reproduce the required calculations; the middle-band exit is triggered only by the applicable completed-candle close; all exit decisions are recorded.

Evidence to capture: ATR fixture; entry/stop/R computation; long and short target calculations; middle-band exit fixtures; event log and exit reconciliation.

Failure condition: Incorrect ATR period or multiplier, incorrect stop direction, target not equal to 2R, or an exit based on an incomplete candle.

BLOCKED_SOURCE: ATR smoothing method and priority where the stop, target and middle-band condition overlap within a candle require a grounded execution policy. Historical OHLC candles alone may not establish the sequence of intrabar events.

AC-D4 — Run a paired RSI ablation without changing other rules

Given the same historical Binance candle data, same Bollinger calculations, same squeeze rules, same breakout rules, same stop/target logic, same execution assumptions and same cost model,

When the ablation backtest is executed,

Then the only strategy rule removed must be the RSI entry filter.

The ablation leg must therefore evaluate breakout entries without the RSI 40–80 and RSI 20–60 restrictions, while retaining the same non-RSI strategy rules.

Measurable assertion: Both runs use identical data identifiers, time ranges, symbols, timeframe, indicator calculations, squeeze configuration, cost inputs, position-management rules and risk restrictions. The report separately shows results for the RSI-filtered and no-RSI legs and calculates their differences.

At minimum, report:

- Number of trades.
- Net expectancy after costs.
- Profit factor.
- Maximum drawdown.
- Net result.

No profitability or improvement threshold is invented for acceptance.

Evidence to capture: Two run manifests; configuration-difference report showing RSI as the sole intentional rule difference; both trade ledgers; both cost-adjusted metric outputs; side-by-side comparison report.

Failure condition: The ablation changes any non-RSI setting, uses a different data window, omits costs from either leg or fails to report the comparative results.

AC-D5 — Produce a reproducible Binance historical backtest with costs

Given historical Binance candles, the frozen strategy settings and verified transaction-cost inputs,

When the main and ablation backtests run,

Then both must produce trade-level and aggregate performance reports with net expectancy after costs.

Measurable assertion: Every reported performance value can be traced to the underlying trades, cost inputs and data manifest. Re-running with identical inputs reproduces results within the documented calculation precision.

Evidence to capture: Historical data manifest; main and ablation configuration digests; trade ledgers; fee/funding/slippage assumptions and sources; gross/net metrics; expectancy calculations; reproducibility record.

Failure condition: Zero-cost assumptions are silently used, transaction costs are missing, main and ablation data windows differ, or a metric cannot be reconstructed from its trade ledger.

BLOCKED_SOURCE: Historical test date range, fee schedule, funding treatment, slippage model, applicable instrument conversion and cost calculation conventions must be sourced. No performance result or fee number may be fabricated.

AC-D6 — Complete TASK A integration and Demo forward proof

Given TASK A has passed, all strategy source gates are cleared and the main Bollinger + RSI module is enabled in Demo,

When the module evaluates live 1H candles and submits strategy signals,

Then every entry must pass TASK A, must contain a confirmed stop-loss and must produce a recorded execution lifecycle.

Measurable assertion: The Demo forward report reconciles signals, risk decisions, submitted orders, fills, protective stops and position exits. The strategy must not submit an entry without the central risk decision.

Evidence to capture: Forward-window manifest; symbol/timeframe event logs; Bollinger/RSI values; squeeze and breakout decisions; TASK A authorizations; masked exchange responses; fill and stop records; final position reconciliation.

Failure condition: A strategy order bypasses TASK A, protective stop confirmation is missing, or fills and resulting positions cannot be reconciled.

BLOCKED_SOURCE: Forward-window duration, dates and minimum fill count must be approved in the test plan. No assumed duration or trade count may be presented as an accepted standard.

6. Sizing

Estimate: 7 worker-hours maximum.

Includes indicator calculations, squeeze state, entry/exit logic, paired ablation implementation, deterministic tests, risk-engine integration and Demo proof instrumentation.

Assumes existing historical Binance data and Demo execution facilities. New exchange infrastructure is not hidden within this estimate.

7. Target host

Target host: Stratex-Server

Runs within the Stratex daemon and uses TASK A as the mandatory execution and risk-control authority.

Exact deployment service identity and runtime mapping must be verified.

8. Live proof route

Binance 1H OHLCV → Bollinger/RSI module → squeeze and breakout evaluator → TASK A risk engine → Stratex execution layer on Stratex-Server → demo-fapi → Binance Futures Demo

The main strategy receives Demo forward proof. The ablation requirement is specifically a paired historical backtest; no separate live trading account or additional deployment is required for the ablation leg.

Mainnet execution is prohibited.

9. Five-piece evidence contract

- Implementation identity: Build/commit identity, deployed strategy identity, exact symbol/timeframe configuration and frozen indicator settings.
- Deterministic strategy tests: Bollinger/RSI calculation fixtures, squeeze percentile fixtures, entry-boundary tests, stop/target/middle-band exit tests and TASK A integration tests.
- Paired historical research package: Binance data provenance, main and ablation run manifests, isolated RSI configuration difference, trade ledgers, verified cost assumptions and comparative net expectancy report.
- Demo forward package: Window manifest, signal records, TASK A decisions, masked exchange order/fill responses, stop acknowledgements and position reconciliation.
- Acceptance and blocker record: AC-D1–AC-D6 results, outstanding BLOCKED_SOURCE decisions, evidence references and acceptance approval.

CROSS-TASK DEPENDENCIES AND RELEASE GATES

Dependency order

- TASK A must pass its risk-enforcement acceptance criteria before any strategy can submit Demo entries.
- TASK B, TASK C and TASK D must independently pass their deterministic strategy tests.
- Every strategy must use the same TASK A enforcement interface.
- All required strategy-specific BLOCKED_SOURCE items must be resolved before the corresponding module is enabled for Demo execution.
- Historical backtest cost inputs must be verified before cost-adjusted net expectancy is reported.
- Demo forward-window acceptance must use an explicitly approved test plan.

Consolidated BLOCKED_SOURCE register

ID | Unresolved source requirement | Required grounding
BS-01 | Risk equity and portfolio-heat denominator | Approved Stratex risk policy and Binance account data semantics
BS-02 | Definition of daily loss | Approved policy specifying equity anchor, PnL inclusion, fees and funding
BS-03 | Portfolio heat treatment of open orders, reservations and hedge positions | Approved portfolio-risk specification
BS-04 | Binance Demo API route and order acknowledgement semantics | Current official Binance USDⓈ-M documentation and deployed demo-fapi adapter configuration
BS-05 | Contract multiplier, quantity step and precision | Current exchange instrument metadata
BS-06 | Stop-order semantics, protection confirmation and emergency closing | Official Binance order documentation and adapter behaviour
BS-07 | Commission, funding and slippage inputs | Applicable account fee schedule, historical funding information and sourced execution-cost model
BS-08 | Backtest date ranges and Demo forward-window acceptance criteria | Approved experiment/test plan
BS-09 | Turtle breakout/exit trigger timing and ATR calculation convention | Selected Turtle source/code or approved strategy specification
BS-10 | VWAP daily reset timezone and volume field mapping | Authoritative Binance market-data specification and approved VWAP definition
BS-11 | Double VWAP retest tolerance/expiry and partial-exit fraction | Original strategy source or explicitly approved rule specification
BS-12 | VWAP breakeven convention and order-rounding behaviour | Approved position-management policy and exchange metadata
BS-13 | Candle-pattern edge-case handling | Approved mechanical candlestick definitions
BS-14 | Bollinger bandwidth formula and percentile calculation | Authoritative indicator implementation specification
BS-15 | Squeeze-to-breakout validity window | Original strategy rule source or approved specification
BS-16 | Same-candle conflict resolution for stops and targets | Approved execution/backtest policy and required market-data granularity
BS-17 | Re-arm permissions and mechanism | Approved operator authorization policy
BS-18 | Actual deployment service identity for each module | Current Stratex deployment inventory

Final acceptance rule

A strategy must not be marked fully accepted merely because it compiles, passes isolated indicator tests or generates visually plausible chart signals.

Acceptance requires all of the following:

- Its specified rules are deterministic.
- Its calculations match evidence-backed test fixtures.
- All mandatory TASK A risk controls are enforced.
- Historical net expectancy is reported with verified transaction-cost assumptions.
- Binance Demo execution records actual exchange acknowledgements and fills.
- Open positions have confirmed protective stops.
- The five-piece evidence contract is complete.
- No release-blocking BLOCKED_SOURCE item remains unresolved.

Task ordering: TASK A → TASK B / TASK C / TASK D.

Execution environment: Binance Futures Demo only.

Non-negotiable constraints: 0.1% risk per trade, 2% maximum portfolio heat, 3% daily loss circuit-breaker, 3x maximum leverage, isolated margin, confirmed stop-loss protection, no martingale and no averaging down.

Dependency and sizing summary

Task | Worker hours | Target host | Dependency
TASK A — Central Risk Engine | 8 | Stratex-Server | None
TASK B — Turtle Donchian | 6 | Stratex-Server | TASK A
TASK C — Double VWAP | 8 | Stratex-Server | TASK A
TASK D — Bollinger + RSI | 7 | Stratex-Server | TASK A
Total | 29 | |

These are scoped engineering estimates, not commitments that unresolved infrastructure or source blockers can be resolved within those hours.

Important implementation decisions

Three decisions deserve particular attention before an engineering team starts exchange integration:

1. Daily loss calculation: Define precisely whether the 3% trigger includes unrealized PnL, realized PnL, fees and funding. A circuit-breaker cannot be correctly tested without an authoritative loss calculation.

2. VWAP partial exit: The strategy has an exact 1R trigger but no partial quantity. The engineering team must not choose an arbitrary 50% or other fraction.

3. Backtest cost model: All three strategies need real, sourced fee and funding assumptions. Reporting a positive expectancy with zero or invented transaction costs would invalidate the research.

The design is intentionally strict about these dependencies because a strategy can produce correct signals while the overall trading system remains unsafe or its reported profitability remains misleading.

This is the complete engineering handoff. The following shareable version contains the same four task records and source-gating requirements.

Stratex — TASK A–D Implementation Pack

Four engineering task records covering central risk controls, three deterministic trading strategies, demo proof and source blockers.

--- VERBATIM CHATGPT REPLY ENDS ---

The conversation tab (t1) is left open for review; the shareable canvas document "Stratex — TASK A–D Implementation Pack" is also available in the conversation.