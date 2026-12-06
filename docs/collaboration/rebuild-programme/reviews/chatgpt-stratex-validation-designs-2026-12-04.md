- browser: cloud
- declared sites:
  - chatgpt.com
- environment: Environment 1, the cloud browser environment this run used
- receipts:
  - None
- report:
  - status: completed
  - summary: Completed: opened a NEW ChatGPT conversation at https://chatgpt.com/c/6b1268f7-fdc0-83ee-88c9-0348b04ef7b8 ("Validation Task Design"), with Thinking mode ON (the "Think" control was pressed/highlighted before sending), sent exactly ONE message containing the brief as given, and waited for the full reply ("Worked for 1m 50s"). The reply is complete and is carried VERBATIM below.
    
    --- VERBATIM CHATGPT REPLY ---
    
    The validation chain should enforce three distinct decisions:
    
    1. Historical validation: Is the evidence reproducible, sufficiently sampled, and net of realistic costs?
    2. Demo validation: Does the strategy operate correctly and respect every risk and execution rule in continuous forward testing?
    3. Strategy retirement: Does objective evidence require the strategy version to be stopped rather than continuously retuned?
    
    Critical distinction: A backtest can qualify a strategy for demo testing. It can never establish that the strategy is profitable or proven. Demo validation also does not establish live-market profitability.
    
    Binance's official documentation supports the required Futures candle intervals and provides funding-history and user-commission endpoints. However, Binance explicitly cautions that demo trading can differ from live order-book pricing and execution. These limitations are reflected in the tasks below.
    
    STRATEX — Strategy Validation and Retirement Task Records
    
    Project: Stratex
    Environment: Binance Demo Trading
    Task set: Historical Backtest, Demo Forward Test, Strategy Kill
    Strategies: B — Turtle Donchian; C — Double VWAP Retest; D — Bollinger Squeeze + RSI
    
    0. VALIDATION GOVERNANCE
    0.1 Strategy specifications under validation
    
    These are the supplied strategy specifications. The validation system must not silently change their parameters.
    
    Strategy | Market/timeframe | Entry specification | Exit specification | Stop specification
    B — Turtle Donchian | BTCUSDT, ETHUSDT; 4H | Donchian(20) breakout | Donchian(10) | 2 × ATR(20)
    C — Double VWAP Retest | 15M | VWAP(High)/VWAP(Low) band; breakout + retest + mechanical candle confirmation | Partial at 1R; full exit at 2R | 5-bar swing
    D — Bollinger Squeeze + RSI | 1H | BB(20,2), RSI(14); squeeze defined as bandwidth in the lowest 20% of the previous 120 bars | Target 2R | 2 × ATR(14)
    
    Strategy C and D symbol universes are not supplied.
    
    BLOCKED_SOURCE: Do not invent their symbol universes.
    
    0.2 Required status vocabulary
    
    Every strategy version must use one of these statuses:
    
    Status | Meaning
    BLOCKED | A required source, configuration, or approval is missing
    BACKTEST_RUNNING | Historical validation is executing
    BACKTEST_RESEARCH_ONLY | Historical validation completed; no live-profitability claim permitted
    INSUFFICIENT_SAMPLE | Minimum closed-trade requirement not satisfied
    BACKTEST_REJECTED | Historical research criteria failed
    DEMO_FORWARD_RUNNING | Continuous demo validation is in progress
    DEMO_FAILED | One or more mandatory demo conditions failed
    DEMO_VALIDATED | All required demo-operational and demo-performance gates passed
    RETIRED | This exact strategy version is prohibited from further promotion
    LIVE_CANARY_PENDING | Awaiting separate live deployment authorization
    
    The word PROVEN must never be used as a synonym for a successful backtest.
    
    If the team uses the word after completing Task 002, it must qualify it as DEMO-VALIDATED and must not imply live profitability.
    
    0.3 Global validation rules
    
    Every result belongs to a specific strategy ID, strategy version, configuration hash, and Git commit SHA.
    
    Every strategy and symbol combination is evaluated separately. Results from one symbol cannot conceal failure on another.
    
    Every completed trade includes all associated entry and exit fills, commissions, slippage, and funding costs.
    
    No future candle, indicator value, market event, or trade outcome may influence an earlier decision.
    
    A strategy parameter change creates a new strategy version.
    
    A changed version cannot reuse a previously inspected out-of-sample period as fresh validation evidence.
    
    An unresolved BLOCKED_SOURCE item prevents a PASS decision for the affected acceptance criterion.
    
    No backtest result, irrespective of its returns, authorizes live trading.
    
    TASK 001 — HISTORICAL BACKTEST VALIDATION HARNESS
    Task metadata
    
    task_id: STRATEX-VAL-001
    task_name: Historical Backtest Harness and Cost-Adjusted Strategy Evaluation
    type: VALIDATION / RESEARCH INFRASTRUCTURE
    priority: CRITICAL
    status: BLOCKED_PENDING_SOURCE_CONFIGURATION
    target_host: Stratex-Server
    estimated_size: 8 hours
    depends_on: B, C and D strategy signal modules; Binance historical market-data access; approved risk configuration.
    
    Claim
    
    When the Stratex validation engine evaluates a frozen strategy version against complete and verified historical Binance market data, the system must produce a deterministic, reproducible, cost-adjusted backtest report containing in-sample, out-of-sample, bull, bear and sideways results, satisfying the minimum closed-trade requirement of 100 trades per strategy-symbol combination before issuing any research verdict.
    
    The generated report must explicitly identify itself as historical research evidence and must not describe any strategy as profitable or proven.
    
    Problem statement
    
    The existing strategy modules require a common historical validation mechanism.
    
    A strategy must not be evaluated using:
    
    - Candle-only execution assumptions that systematically produce favorable fills.
    - Zero commissions.
    - Zero slippage.
    - Ignored funding costs.
    - Randomized train/test splitting.
    - Future information in indicators or trade execution.
    - In-sample results presented as out-of-sample evidence.
    - A small sample represented as proof.
    - Aggregated results that conceal a losing individual instrument.
    
    Build one reusable harness that evaluates B, C and D under the same accounting, cost, data-integrity and reporting standards.
    
    Scope
    IN SCOPE
    
    - Binance historical candle ingestion.
    - Strategy-specific timeframe support.
    - Data validation and provenance.
    - In-sample/out-of-sample separation.
    - Bull/bear/sideways regime classification.
    - Realistic execution and transaction-cost modeling.
    - Fee, slippage and funding calculations.
    - Deterministic trade simulation.
    - Strategy-by-strategy metrics.
    - The exact reporting table defined below.
    - Minimum 100-trade verdict gate.
    - Reproducible evidence storage.
    
    OUT OF SCOPE
    
    - Live exchange execution.
    - Strategy parameter optimization.
    - Automatic strategy tuning.
    - Capital allocation decisions.
    - Claims of real-world profitability.
    - Modifying B, C or D strategy logic to improve results.
    - Automatically promoting a backtest-passing strategy to production.
    
    BLOCKED_SOURCE — Required source decisions
    
    These items must be provided or approved before a final verdict is possible.
    
    ID | Missing source/configuration | Required resolution
    BS-001 | Binance market type | Confirm Spot or USDⓈ-M perpetual Futures. Funding modeling requires an appropriate futures instrument.
    BS-002 | C and D symbol universes | Provide the exact symbols and whether long and short trading are enabled.
    BS-003 | Historical date range | Approve a common start/end period and data-retention source.
    BS-004 | IS/OOS proportion | Approve the proposed chronological 70% in-sample / 30% out-of-sample split.
    BS-005 | Regime classification | Approve the proposed BTC benchmark classification below.
    BS-006 | Historical fee schedule | Provide applicable historical maker/taker fee assumptions and any BNB or other fee discounts.
    BS-007 | Slippage calibration | Provide historical spread/depth/trade data or approve conservative per-market slippage assumptions and sensitivity scenarios.
    BS-008 | Funding source | Confirm futures funding coverage and the funding-data treatment for every instrument.
    BS-009 | B strategy formula | Confirm channel lookback excludes the signal candle and specify ATR smoothing.
    BS-010 | C strategy formula | Specify VWAP anchor/reset, timezone, exact mechanical candle-confirmation rule, swing-pivot definition, and partial-exit percentage.
    BS-011 | D strategy formula | Specify RSI thresholds/cross conditions, long/short entry direction, squeeze-release trigger, and standard-deviation convention.
    BS-012 | Risk-engine limits | Supply trade-risk, portfolio-risk, leverage, exposure and drawdown limits.
    BS-013 | Historical execution data | Confirm availability of sufficiently granular execution data for spread, stop gaps and intrabar event ordering.
    
    Proposed default research split
    
    The initial implementation should support the following configuration, subject to approval:
    
    - Earliest 70% of the chronological data: in-sample.
    - Latest 30%: out-of-sample.
    - No random shuffling.
    - Freeze strategy logic and parameters before scoring the out-of-sample period.
    - Apply a warm-up/purging boundary sufficient to prevent indicator lookback and open-trade information leaking across the boundary.
    - Do not retune against the out-of-sample period.
    
    BLOCKED_SOURCE: The 70/30 split is a proposed policy, not a supplied existing Stratex setting. Obtain approval before the first scored execution.
    
    Proposed bull/bear/sideways classification
    
    Use BTCUSDT daily candles as the common regime benchmark, subject to approval.
    
    - Bull: daily close above SMA(200), and current SMA(200) above its value 20 completed daily candles earlier.
    - Bear: daily close below SMA(200), and current SMA(200) below its value 20 completed daily candles earlier.
    - Sideways: all other cases.
    
    The classifier must use information available at the relevant timestamp. Regime labels must not use future daily closes.
    
    BLOCKED_SOURCE: Obtain approval for the benchmark and classification convention before issuing a final research verdict.
    
    Acceptance criteria
    AC-001 — Historical data completeness and provenance
    
    Given that the approved market type, symbol universe, historical date range and timeframes are configured,
    
    When the backtest engine imports Binance candle data,
    
    Then it must:
    
    - Load B at BTCUSDT and ETHUSDT on 4H candles.
    - Load C on its approved symbols using 15M candles.
    - Load D on its approved symbols using 1H candles.
    - Preserve UTC timestamps, OHLCV values, source identity and original candle open times.
    - Detect duplicate, missing, malformed and out-of-order candles.
    - Reconcile missing periods against the source before accepting the dataset.
    
    Measurable assertion:
    
    - Zero unresolved duplicate candle timestamps.
    - Zero malformed accepted candles.
    - Zero silently ignored gaps.
    - 100% of accepted candles have valid timestamps and OHLCV fields.
    - All strategy-symbol-timeframe combinations have a recorded data-coverage percentage and source hash.
    
    Evidence: Dataset manifest, ingestion log, gap report and data checksums.
    
    Failure condition: Any unresolved required candle gap, data corruption, missing approved market source, or missing instrument specification results in BLOCKED or FAIL. The engine must not silently produce a scored report.
    
    AC-002 — Correct chronological split and market-regime reporting
    
    Given a complete approved historical dataset and frozen research split configuration,
    
    When the engine constructs its evaluation periods,
    
    Then it must separate the historical data into chronological in-sample and out-of-sample periods and assign bull, bear and sideways regime labels to the evaluated trades.
    
    Measurable assertion:
    
    - 100% of scored trades are assigned to the correct chronological evaluation period.
    - No randomized split is used.
    - No strategy configuration is altered after out-of-sample evaluation begins.
    - Every reported result includes in-sample, out-of-sample and regime-specific trade counts.
    - Regime-specific reports clearly identify insufficient samples instead of presenting misleading verdicts.
    
    Evidence: Split manifest, regime-label dataset, strategy configuration hashes and boundary-validation tests.
    
    Failure condition: Any look-ahead leakage, mixed train/test trade, post-hoc configuration change or unapproved regime convention blocks the report.
    
    AC-003 — Realistic execution, commission, slippage and funding accounting
    
    Given a frozen strategy, verified market data and approved execution-cost configuration,
    
    When the simulator executes a historical signal,
    
    Then it must calculate trade results using a documented execution model that accounts for:
    
    - Commission on every applicable entry and exit fill.
    - Maker/taker treatment based on the simulated order type.
    - Slippage on execution.
    - Funding payments or receipts at applicable funding events for futures positions.
    - Price gaps through stops.
    - Partial fills and partial exits.
    - Exchange precision and applicable instrument filters.
    
    Execution rules:
    
    - A signal generated at a completed candle close cannot fill at an earlier price.
    - A market order should use the next executable reference price, not automatically receive the signal candle close.
    - A stop crossed by a price gap must not automatically receive a favorable fill at the stop price.
    - Where intrabar data cannot determine whether both stop and target were touched first, use the adverse execution assumption or sufficiently granular data. Never assume the favorable sequence.
    - A limit target must not be treated as a maker fill without an execution rule supporting that assumption.
    - Funding must be charged or credited according to the position, notional and funding rate at the applicable funding event.
    - For USDⓈ-M Futures, use the approved historical Binance funding-rate source. For commissions, capture the applicable approved maker/taker fee assumptions; the current commission endpoint must not be represented as a complete historical account-fee timeline.
    
    Measurable assertion:
    
    - Every closed trade has a complete gross-to-net reconciliation.
    - Commission, slippage and funding are separately recorded.
    - No trade receives zero costs unless an approved cost rule explicitly permits it.
    - No stop gap receives an automatically favorable fill.
    - Cost calculations reconcile to the recorded position and fill quantities within exchange precision.
    
    Evidence: Per-fill cost ledger, fee configuration, funding dataset, execution-model test output and gap scenarios.
    
    Failure condition: Missing costs, unexplained cost differences, favorable impossible fills, unsupported funding assumptions or unavailable execution calibration produce FAIL or BLOCKED.
    
    AC-004 — Deterministic strategy simulation
    
    Given an identical candle dataset, frozen strategy configuration, cost model and simulator version,
    
    When the same historical backtest is executed twice,
    
    Then the simulator must produce identical signals, order decisions, fills, closed trades and metric results within the declared numerical precision.
    
    Measurable assertion:
    
    - Identical input hashes.
    - Identical configuration hashes.
    - Identical trade counts.
    - Identical trade sequence and directions.
    - Identical exit classifications.
    - Identical metric outputs within defined rounding precision.
    - Automated tests detect future-data access and candle-boundary leakage.
    
    Evidence: Two independent run manifests, output comparison and automated test report.
    
    Failure condition: Non-reproducible execution, look-ahead leakage, unexplained numerical differences or environment-dependent strategy decisions.
    
    AC-005 — Exact reporting table and 100-trade verdict gate
    
    Given that a strategy-symbol combination has completed a valid historical simulation,
    
    When the reporting engine generates its result,
    
    Then it must report the following exact metrics separately for in-sample, out-of-sample, aggregate results and every available regime slice.
    
    Mandatory metrics table
    Metric | Required calculation / representation
    Net expectancy after costs | Mean net closed-trade PnL after commissions, slippage and funding. Report both USDT/trade and R/trade.
    Profit factor | Sum of positive net closed-trade PnL divided by absolute sum of negative net closed-trade PnL.
    Maximum drawdown | Greatest peak-to-trough percentage reduction in the net mark-to-market equity curve.
    Win rate | Number of closed trades with positive net PnL divided by total closed trades × 100.
    Fee % of gross | Total commissions divided by gross positive PnL before costs × 100.
    Consecutive-loss worst run | Maximum number of consecutive closed trades with negative net PnL.
    
    The report must additionally include:
    
    - Closed-trade count.
    - Strategy and version ID.
    - Symbol and timeframe.
    - Test start/end timestamps.
    - Gross PnL.
    - Total commission.
    - Total slippage.
    - Total funding.
    - Net PnL.
    - Maximum open exposure.
    - Data-coverage status.
    - In-sample/out-of-sample classification.
    - Regime sample counts.
    
    Metric calculation conventions:
    
    - A partial exit belongs to its original position/trade. It must not artificially inflate the trade count.
    - Every trade's net PnL includes all of its fills and associated costs.
    - Maximum drawdown includes unrealized mark-to-market equity, not only closed trades.
    - Fee percentage uses gross positive PnL before all costs. If the denominator is zero, report N/A rather than inventing a value.
    - Profit factor must be reported as undefined/N/A where a meaningful denominator does not exist.
    
    Minimum sample rule:
    
    - Minimum 100 fully closed trades for every strategy × symbol combination in the out-of-sample period.
    - Trades cannot be pooled across different strategies to satisfy the requirement.
    - B must satisfy the sample requirement separately for BTCUSDT and ETHUSDT.
    - If a combination has fewer than 100 out-of-sample closed trades, status must be INSUFFICIENT_SAMPLE.
    - No research verdict may be issued below the minimum.
    - Regime tables must show their sample counts even when their individual samples are insufficient.
    
    Non-negotiable reporting rule:
    
    Every backtest report, dashboard, export and summary must display:
    
    BACKTEST_RESEARCH_ONLY — NOT PROVEN
    
    A positive net expectancy, profit factor above 1, high win rate or attractive equity curve cannot change this status.
    
    Measurable assertion:
    
    - All six mandatory metrics appear in every required report.
    - Each metric has the correct calculation and reporting unit.
    - All combinations with fewer than 100 out-of-sample trades return INSUFFICIENT_SAMPLE.
    - Zero outputs claim that a strategy is profitable, production-proven or live-validated solely from historical results.
    
    Evidence: Machine-readable metrics JSON, CSV results table, rendered report, sample-gate tests and status-label tests.
    
    Failure condition: Missing metrics, incorrect calculations, concealed sample deficiencies or a profitability/proven label based on backtest evidence.
    
    Sizing
    
    Estimated effort: 8 hours maximum.
    
    Suggested allocation:
    
    - Data adapter and validation: 1.5h
    - Split and regime classification: 1h
    - Execution-cost model: 2h
    - Simulation and reproducibility checks: 1.5h
    - Metrics and sample gating: 1h
    - Evidence and regression tests: 1h
    
    If the existing data infrastructure is insufficient for the scope, record the missing dependency as BLOCKED_SOURCE. Do not remove realistic cost modeling to fit the estimate.
    
    Live proof route
    
    Historical harness PASS → freeze candidate version → enter Task 002 demo forward validation.
    
    There is no direct route from historical PASS to live execution.
    
    Five-piece evidence contract
    
    - Run manifest: Git SHA, strategy version, dataset hash, simulator version, configuration hash, market type, date range and run ID.
    - Source-data bundle: Historical candles, funding records, execution data, fee assumptions, coverage reports and provenance.
    - Event ledger: Every signal, indicator input, order decision, fill, stop, cost event and closed trade.
    - Results bundle: Six-metric tables, in-sample/out-of-sample reports, three regime slices, sample-gate results and test output.
    - Decision record: Reviewer identity, timestamp, final status, unresolved BLOCKED_SOURCE items and checksums for all four preceding pieces.
    
    TASK 002 — BINANCE DEMO CONTINUOUS FORWARD VALIDATION
    Task metadata
    
    task_id: STRATEX-VAL-002
    task_name: Continuous Binance Demo Forward Test and Operational Proof
    type: VALIDATION / EXECUTION RELIABILITY
    priority: CRITICAL
    status: BLOCKED_PENDING_TASK_001_AND_RISK_CONFIGURATION
    target_host: Stratex-Server
    estimated_size: 8 hours for validator implementation and activation
    depends_on: Task 001; approved strategy configurations; configured risk engine; Binance Demo API credentials.
    
    The 8-hour estimate covers implementation and proof-run activation, not completion of the forward-test window.
    
    Claim
    
    When the Stratex demo validation controller runs a frozen, historically qualified strategy version continuously against the approved Binance Demo environment, the system must produce a fully reconciled forward-test record over at least 30 consecutive calendar days and at least 100 fully closed trades per strategy-symbol combination, satisfying every execution-correctness, stop-discipline, risk-engine, ledger-truthfulness and demo-performance condition before assigning DEMO_VALIDATED.
    
    Problem statement
    
    A historically convincing result does not demonstrate that the deployed strategy can operate safely.
    
    The demo test must establish that:
    
    - Signals are translated into correct exchange orders.
    - Orders are not duplicated.
    - Stops actually protect the open position.
    - The risk engine cannot be bypassed.
    - Exchange execution records reconcile with Stratex's ledger.
    - Trading costs and demo PnL are accurately represented.
    - The deployed strategy matches the strategy version that passed historical validation.
    
    A module that generates attractive demo PnL but mismanages stops, order state, risk or its ledger must fail validation.
    
    Scope
    IN SCOPE
    
    - Continuous Binance Demo execution.
    - Frozen strategy version and parameters.
    - Order and fill reconciliation.
    - Stop protection monitoring.
    - Risk-engine invariant monitoring.
    - Position and exposure tracking.
    - Commission and funding reconciliation where supported.
    - Forward-test performance reporting.
    - Downtime and missed-event monitoring.
    - Demo pass/fail status generation.
    
    OUT OF SCOPE
    
    - Real-money execution.
    - Live capital allocation.
    - Increasing leverage or exposure to improve results.
    - Parameter optimization during the run.
    - Changing stop rules during validation.
    - Treating simulated execution as identical to live execution.
    
    BLOCKED_SOURCE — Required source decisions
    ID | Missing source/configuration | Required resolution
    BS-101 | Binance demo product | Confirm Spot Demo or Futures Demo and exact API environment.
    BS-102 | Trading universe | Approve all B, C and D symbols and long/short permissions.
    BS-103 | Risk limits | Set numeric per-trade, daily, portfolio, leverage and drawdown limits.
    BS-104 | Stop execution rule | Approve the protective-stop order type, trigger basis and exchange-specific behavior.
    BS-105 | Ledger source | Confirm exchange order, trade, commission and realized-PnL reconciliation access.
    BS-106 | Demo funding | Confirm availability and accuracy of demo futures funding events or authorize an explicitly separate shadow-funding record.
    BS-107 | Partial fills | Specify how partial entries and exits alter protected quantity and remaining R targets.
    BS-108 | Availability threshold | Approve the proposed 99.5% runner availability threshold and maintenance-window treatment.
    BS-109 | Live canary limits | Supply any future production capital, maximum exposure and kill-switch limits.
    
    If the demo environment does not provide sufficient funding records for a futures strategy, the ledger-truthfulness gate cannot be declared passed by silently omitting funding.
    
    Minimum forward-test window
    
    Both requirements must be satisfied:
    
    - At least 30 consecutive calendar days of continuous demo validation.
    - At least 100 fully closed trades per strategy × symbol combination.
    
    The actual validation duration is whichever requirement takes longer.
    
    For example, 30 days with 42 completed trades is not sufficient.
    
    A strategy with insufficient sample size remains INSUFFICIENT_SAMPLE. The forward test must continue; it cannot be declared proven merely because the calendar window has elapsed.
    
    A partial exit is not another closed trade for sample-count purposes. All partial fills and exits belonging to one position must be grouped into the same completed trade.
    
    Acceptance criteria
    AC-001 — Continuous running and frozen deployment
    
    Given an approved strategy version and demo account,
    
    When the forward-test controller activates that version,
    
    Then the exact strategy version must run continuously with its original configuration throughout the proof period.
    
    Measurable assertion:
    
    - Minimum 30 consecutive calendar days.
    - Minimum 100 closed trades for each strategy-symbol combination.
    - Proposed runner availability ≥99.5%.
    - 100% of expected completed strategy candles are processed or explicitly accounted for.
    - Zero unhandled missing market-data intervals.
    - Zero silent strategy restarts or state resets.
    - No strategy-code or parameter modification during the measurement period.
    - A code/configuration change, corrupted state, or unreconciled restart invalidates the existing proof epoch. A new epoch must be started with a new deployment manifest.
    - A recoverable infrastructure restart may be retained only when all state and exchange-event continuity is demonstrably restored and reconciled.
    
    Evidence: Deployment manifest, uptime monitor, processed-candle counters, restart log, configuration hashes and trade-count report.
    
    Failure condition: Insufficient window, insufficient sample, undocumented restart, changed configuration or unreconciled missing market data.
    
    AC-002 — Execution correctness
    
    Given that a strategy produces an approved entry or exit signal,
    
    When Stratex submits and manages the corresponding exchange orders,
    
    Then every signal and every exchange order must have traceable, consistent execution state.
    
    Measurable assertion:
    
    - 100% of generated signals are recorded with their signal IDs.
    - 100% of submitted order intents have a corresponding exchange order ID or documented exchange rejection.
    - Zero unexplained exchange orders.
    - Zero duplicate exposure created by replaying an already processed signal.
    - Zero fills missing from the Stratex event ledger.
    - Every rejection, partial fill, cancellation and replacement has a recorded reason and final state.
    - Order quantities and prices satisfy exchange precision requirements.
    - Use idempotent client order identifiers or an equivalent duplicate-protection mechanism.
    - The controller must reconcile exchange order state after disconnects and reconnects. It must not blindly repeat uncertain order submissions.
    
    Evidence: Signal-to-order mapping, exchange order snapshots, fill ledger, duplicate-order tests and reconciliation report.
    
    Failure condition: Any unexplained duplicate, orphaned order, missing fill or incorrect strategy execution.
    
    AC-003 — Stop discipline and position protection
    
    Given that a strategy has an open position,
    
    When Stratex manages the position and its protective stop,
    
    Then the position must remain protected by the correct strategy-specific stop.
    
    Strategy-specific rules:
    
    - B: Stop distance based on 2 × ATR(20).
    - C: Stop at the approved five-bar swing level.
    - D: Stop distance based on 2 × ATR(14).
    
    All calculations must use the approved indicator definitions and correct direction.
    
    Measurable assertion:
    
    - 100% of opened positions have an accepted protective stop.
    - No position remains without confirmed protection for more than 2 seconds after its exchange fill.
    - Every stop's side, quantity and trigger price are correct after precision rounding.
    - 100% of partial exits cause the remaining protected quantity to be checked and updated.
    - Zero accidental cancellation of the only protective stop.
    - Every triggered or rejected stop produces an auditable event.
    - For multi-order stop replacement, the system must preserve protection until the replacement stop is confirmed. It must not cancel the existing protection first and leave an exposed position.
    
    Evidence: Position lifecycle trace, stop order history, trigger records, stop-to-position mapping and injected-failure test results.
    
    Failure condition: Any confirmed wrong-side stop, missing stop, unprotected exposure exceeding 2 seconds, incorrect stop quantity or stop-management logic that violates the strategy specification.
    
    AC-004 — Risk-engine compliance
    
    Given an approved risk configuration and an order request from B, C or D,
    
    When the risk engine evaluates the order,
    
    Then every order must pass all configured risk checks before execution.
    
    Measurable assertion:
    
    - 100% of orders pass the configured pre-trade risk validation.
    - Zero trades exceed the approved risk-per-trade limit.
    - Zero orders breach maximum notional or leverage constraints.
    - Zero trades bypass portfolio-level exposure checks.
    - Zero trades bypass daily loss and emergency kill-switch rules.
    - Rejected orders cannot subsequently be executed through a retry or alternate strategy path.
    - Every risk approval or rejection must contain a reason code, configuration version and relevant calculated values.
    
    Evidence: Risk-engine decision ledger, configured risk limits, rejected-order traces and automated limit-breach tests.
    
    Failure condition: Any confirmed risk-engine bypass, invalid approval, excess position risk, leverage breach or disabled mandatory protection.
    
    BLOCKED_SOURCE: Without approved numeric risk limits, AC-004 cannot pass. Zero breaches of undefined limits is not evidence of compliance.
    
    AC-005 — Ledger truthfulness and exchange reconciliation
    
    Given that Binance Demo reports trades, orders, commissions and applicable funding events,
    
    When the Stratex ledger reconciles its internal records with exchange records,
    
    Then every financial and position event must be accounted for.
    
    Measurable assertion:
    
    - 100% of exchange fills map to internal ledger entries.
    - 100% of order commissions are accounted for.
    - 100% of realized PnL entries reconcile after exchange precision normalization.
    - 100% of applicable funding entries are accounted for.
    - No unexplained missing or additional trade.
    - No duplicated commission or PnL event.
    - No position-size discrepancy remains unresolved.
    - Every reconciliation difference has a recorded reason and resolution.
    
    The ledger must distinguish:
    
    - Gross trading PnL.
    - Commission.
    - Slippage estimate.
    - Funding.
    - Net trading PnL.
    - Unrealized PnL.
    - Realized PnL.
    
    Demo-generated records and independently calculated shadow estimates must be visibly distinguished. An estimate must never be displayed as an exchange-confirmed charge.
    
    Evidence: Binance reconciliation extracts, internal ledger, per-event matching report, funding reconciliation and discrepancy-resolution log.
    
    Failure condition: Any unresolved financial or position discrepancy, unaccounted commission, missing applicable funding event, or misleading representation of estimated values as actual fills.
    
    AC-006 — Demo performance screen and validation status
    
    Given that the minimum forward-test window and sample requirements have been satisfied,
    
    When the validation controller evaluates demo performance,
    
    Then it must generate the same mandatory six-metric table used in Task 001, calculated from actual recorded demo fills and costs.
    
    Measurable assertion:
    
    A strategy-symbol combination can achieve DEMO_VALIDATED only if:
    
    - The minimum forward-test window is satisfied.
    - It has at least 100 fully closed trades.
    - All execution, stop, risk and ledger criteria pass.
    - Net expectancy after recorded costs is greater than zero.
    - Net profit factor is greater than 1.00.
    - Maximum drawdown remains within the approved configured strategy drawdown limit.
    - The evidence bundle is complete and reviewed.
    
    If the performance sample is insufficient, the status remains INSUFFICIENT_SAMPLE.
    
    If minimum sample requirements are met but the net expectancy is non-positive, profit factor is at or below 1.00, or the configured drawdown limit is breached, the strategy cannot receive DEMO_VALIDATED.
    
    A successful demo performance screen is evidence of performance in that demo environment only. It does not establish future profitability or predict actual live fills.
    
    Evidence: Forward performance table, complete position ledger, drawdown curve, risk configuration, sample count and validation status record.
    
    Failure condition: Any failed operational criterion, missing metric, insufficient sample, unapproved risk limit or failure of the specified performance screen.
    
    Sizing
    
    Estimated effort: 8 hours maximum for implementation and activation.
    
    Suggested allocation:
    
    - Demo environment and credentials integration: 1h
    - Forward-test controller and deployment lock: 1.5h
    - Order and stop reconciliation: 2h
    - Risk and ledger invariants: 1.5h
    - Performance report and status logic: 1h
    - Activation and evidence tests: 1h
    
    The 30-day/100-trade forward proof is a running validation process, not an 8-hour engineering deliverable.
    
    Live proof route
    
    Task 002 PASS → DEMO_VALIDATED → separate production authorization review → limited-capital live canary → live execution reconciliation and risk review.
    
    No automatic live promotion is permitted.
    
    Before a live canary:
    
    - Obtain separately approved live capital and risk limits.
    - Confirm production API permissions and credentials.
    - Establish maximum notional and exposure controls.
    - Confirm emergency stop and operator intervention procedures.
    - Use a separate live deployment configuration.
    - Require an explicit human go/no-go authorization.
    
    BLOCKED_SOURCE: Numeric live exposure, position-risk and drawdown limits have not been supplied. No live execution may be enabled until approved.
    
    Five-piece evidence contract
    
    - Deployment manifest: Strategy/version, configuration hash, Git SHA, Binance demo product, environment, account identifier (redacted) and proof start/end.
    - Continuous-running evidence: Uptime, candle-processing, restart, order-stream and connectivity records.
    - Execution and position ledger: Signals, exchange order IDs, fills, partial exits, stop states, risk decisions and position snapshots.
    - Financial reconciliation: Commissions, funding, gross/net PnL, reconciliation discrepancies and forward performance metrics.
    - Signed proof decision: Criterion-by-criterion PASS/FAIL/BLOCKED state, reviewer, timestamp, evidence hashes and approved next state.
    
    TASK 003 — OBJECTIVE STRATEGY KILL AND RETIREMENT SYSTEM
    Task metadata
    
    task_id: STRATEX-VAL-003
    task_name: Strategy Failure Detection, Kill Rules and Retirement Governance
    type: VALIDATION / RISK GOVERNANCE
    priority: CRITICAL
    status: BLOCKED_PENDING_VALIDATION_THRESHOLDS
    target_host: GitHub-CI
    estimated_size: 5 hours
    depends_on: Task 001 metrics contract; Task 002 forward-test ledger; approved risk limits.
    
    Claim
    
    When the Stratex validation controller detects a predefined historical-performance, demo-performance, execution-integrity or risk-control failure in a strategy version, the system must produce an objective retirement decision, prevent that version from further promotion or new entries, preserve auditable evidence and enforce the approved retirement workflow, satisfying the predefined failure thresholds without allowing indefinite discretionary retuning.
    
    Problem statement
    
    A strategy must not remain active forever because somebody believes that another parameter adjustment will eventually make it work.
    
    A failed version must not be repeatedly retested using the same failed evidence, silently modified, or reintroduced under a different display name.
    
    Stratex requires an objective decision mechanism that distinguishes:
    
    - A strategy that is not sufficiently tested.
    - A strategy that failed historical research.
    - A strategy that failed demo operation.
    - A strategy that exceeded its risk limits.
    - A strategy version that must be permanently retired from further promotion.
    
    Scope
    IN SCOPE
    
    - Historical rejection rules.
    - Demo rejection rules.
    - Immediate safety-kill conditions.
    - Drawdown and risk-limit enforcement.
    - Maximum strategy revision policy.
    - Version-level retirement records.
    - CI promotion blocking.
    - Strategy entry disablement.
    - Existing-position safety management.
    - Requalification workflow for genuinely new versions.
    
    OUT OF SCOPE
    
    - Automatic parameter optimization.
    - Automatic strategy redesign.
    - Automatic live execution.
    - Deleting historical results.
    - Hiding failed metrics.
    - Rebranding a failed strategy to bypass retirement.
    - Retrofitting a passing status after changing the evaluated version.
    
    BLOCKED_SOURCE — Required source decisions
    ID | Missing source/configuration | Required resolution
    BS-201 | Maximum strategy drawdown | Numeric approved percentage per strategy.
    BS-202 | Maximum trade risk | Numeric approved percentage or amount.
    BS-203 | Maximum portfolio exposure | Numeric approved limit.
    BS-204 | Maximum daily loss | Numeric approved threshold.
    BS-205 | Revision policy approval | Approve maximum two replacement versions after the initial failed version.
    BS-206 | Emergency position procedure | Specify how existing open positions are safely managed after a kill.
    BS-207 | Decision authority | Identify the person authorized to approve a retirement override or new strategy-family requalification.
    BS-208 | Demo funding reconciliation | Confirm whether the relevant demo product supplies sufficient funding evidence.
    
    No threshold may be quietly invented to create a retirement PASS.
    
    Objective retirement rules
    Rule K-001 — Historical research failure
    
    Condition:
    
    An approved strategy-symbol version has at least 100 valid out-of-sample closed trades and:
    
    - Net expectancy after all costs ≤ 0, OR
    - Net profit factor ≤ 1.00.
    
    Action:
    
    - Mark the exact strategy version BACKTEST_REJECTED.
    - Block progression to demo validation for that version.
    - Do not interpret this result as a statement that every future implementation of the strategy family must fail.
    
    Rule K-002 — Demo performance failure
    
    Condition:
    
    The strategy has completed at least 30 consecutive calendar days and at least 100 closed trades per strategy-symbol combination, and:
    
    - Demo net expectancy after recorded costs ≤ 0, OR
    - Demo profit factor ≤ 1.00, OR
    - The approved maximum drawdown limit has been breached.
    
    Action:
    
    - Mark the exact strategy version DEMO_FAILED.
    - If the failure is a confirmed strategy-design or strategy-execution defect, retire that version and block further promotion.
    - An insufficient trade count cannot be treated as a performance failure. It remains INSUFFICIENT_SAMPLE.
    
    Rule K-003 — Immediate safety kill
    
    The following confirmed events require immediate strategy disablement:
    
    - The strategy submits a wrong-direction order.
    - The strategy exceeds its configured risk limit.
    - The strategy bypasses the mandatory risk engine.
    - An open position remains without accepted protective stop protection for more than the allowed 2-second interval.
    - The strategy creates duplicate exposure through repeated or replayed signals.
    - The strategy continues opening positions after a kill-switch event.
    - A confirmed internal position state is materially inconsistent with exchange position state.
    
    Action:
    
    - Freeze new entries from the affected strategy immediately.
    - Mark the strategy HALTED_PENDING_REVIEW.
    - Preserve all existing protective stops while determining the position state.
    - Cancel strategy-owned pending entry orders.
    - Reconcile exchange positions and open orders.
    - Manage existing positions using the approved emergency position procedure.
    - Record the precise event and affected strategy version.
    - Retire the version when the defect is confirmed to be in its strategy or execution implementation.
    - Do not remove protective stops from open positions merely because the strategy has been killed.
    - Do not blindly submit market-closing orders without checking current exchange position state and the approved emergency procedure.
    
    Rule K-004 — Risk-limit breach
    
    Condition:
    
    The strategy exceeds an approved maximum drawdown, daily-loss, per-trade-risk, leverage or aggregate exposure limit.
    
    Action:
    
    - Immediately disable new entries.
    - Record the breached threshold, actual exposure and breach time.
    - A repeated or confirmed strategy-caused breach is grounds for retirement.
    - The system must not continue trading while waiting for a discretionary performance review.
    
    BLOCKED_SOURCE: Numeric risk limits must be supplied before this rule can receive full acceptance.
    
    Rule K-005 — No indefinite tuning
    
    The initial strategy version is the baseline version.
    
    Following a failed baseline, permit at most two replacement versions for the same strategy family.
    
    Each replacement must:
    
    - Have a new immutable strategy version.
    - Have a new configuration hash.
    - Include a documented explanation for every changed parameter or logic rule.
    - Pass historical validation using a fresh, previously unused out-of-sample evaluation period.
    - Meet the complete historical sample requirement.
    - Enter a new independent demo forward-test epoch if it passes historical validation.
    
    A previously inspected failed out-of-sample period cannot be reused as fresh evidence after tuning.
    
    After two replacement versions also fail the applicable validation gates, mark the strategy family RETIRED_PENDING_NEW_RESEARCH.
    
    A new strategy family cannot be used as a naming trick for an unchanged failed strategy.
    
    Proposed policy: Maximum two replacement versions after the baseline. This limit requires explicit approval under BS-205.
    
    Acceptance criteria
    AC-001 — Objective historical and demo retirement conditions
    
    Given that a strategy version has a completed and valid historical or demo evaluation,
    
    When the retirement controller evaluates its metrics against the mandatory thresholds,
    
    Then the correct state transition must occur automatically.
    
    Measurable assertion:
    
    - At least 100 valid out-of-sample trades are required before a historical verdict.
    - Historical net expectancy ≤ 0 or profit factor ≤ 1.00 produces BACKTEST_REJECTED.
    - The full demo window and 100-trade requirements are required before a demo performance verdict.
    - Demo net expectancy ≤ 0 or profit factor ≤ 1.00 produces DEMO_FAILED.
    - A configured maximum drawdown breach produces the required kill action.
    - An insufficient sample produces INSUFFICIENT_SAMPLE, not RETIRED.
    
    Evidence: Historical metrics, demo metrics, threshold configuration, state transition event and automated boundary tests.
    
    Failure condition: A strategy receives the wrong status, a failed strategy is promoted, or a low-sample strategy is incorrectly judged using an unsupported verdict.
    
    AC-002 — Immediate safety kill enforcement
    
    Given that an immediate safety-kill condition occurs,
    
    When the kill controller receives the verified incident event,
    
    Then it must immediately block new entries and initiate the approved position-safety procedure.
    
    Measurable assertion:
    
    - Zero new strategy entry orders are allowed after the kill state is activated.
    - Pending entry-order cancellation is recorded.
    - Protective-stop state is preserved and verified.
    - Existing positions are reconciled.
    - The incident records the original order IDs, position and stop states, trigger condition and timestamps.
    - The strategy cannot restart through a normal process restart or repeated signal.
    
    Evidence: Injected kill-event tests, strategy state records, exchange order snapshots and emergency handling logs.
    
    Failure condition: Any new entry after kill activation, unprotected existing position, missing kill record or accidental deletion of required protective orders.
    
    AC-003 — Bounded revision and fresh-evidence enforcement
    
    Given that a strategy version has been rejected or retired,
    
    When a new strategy configuration is submitted for validation,
    
    Then the system must recognize it as a new immutable version and apply the approved revision limit.
    
    Measurable assertion:
    
    - Every parameter/logic revision has a new version ID and configuration hash.
    - The original failed version remains immutable.
    - Reused out-of-sample evidence is rejected as fresh validation evidence.
    - No more than two replacement versions are approved after the failed baseline under the proposed policy.
    - A further failed replacement results in retirement of the strategy family pending genuinely new research.
    - CI blocks promotion of a prohibited strategy version.
    
    Evidence: Strategy version history, configuration diffs, run manifests, holdout identifiers and CI rejection logs.
    
    Failure condition: Reuse of a failed holdout, untracked configuration changes, bypassed revision limit or promotion of a retired version.
    
    AC-004 — Retirement record and audit trail
    
    Given that the controller has detected a valid retirement event,
    
    When the retirement state transition is committed,
    
    Then Stratex must create an immutable, machine-readable retirement record.
    
    The record must contain:
    
    - Strategy family ID.
    - Exact strategy version.
    - Symbol and timeframe.
    - Git commit SHA.
    - Configuration hash.
    - Failure rule ID.
    - Exact failed metric or incident.
    - Required threshold and observed value.
    - Number of closed trades.
    - Historical or demo run IDs.
    - Incident timestamp.
    - Kill-action timestamp, where applicable.
    - Existing position and order reconciliation status.
    - Reviewer identity.
    - Final decision.
    - Evidence hashes.
    
    Measurable assertion:
    
    - 100% of retirement transitions produce a retirement record.
    - Every record references a valid evidence bundle.
    - Every retirement decision can be reconstructed from the stored metrics and rule.
    - Historical retirement records cannot be silently overwritten.
    - Every override is separately attributable to an authorized reviewer.
    
    Evidence: Retirement JSON record, audit log, referenced evidence hashes, reviewer approval and immutable-state test.
    
    Failure condition: Missing evidence, mutable retirement history, unverifiable threshold, missing decision authority or unexplained override.
    
    AC-005 — Promotion and operational blocking
    
    Given that a strategy version is marked RETIRED or HALTED_PENDING_REVIEW,
    
    When an operator, deployment pipeline or automated process attempts to enable the strategy,
    
    Then Stratex must reject promotion of that version until the authorized requalification process has been completed.
    
    Measurable assertion:
    
    - CI rejects deployment of retired versions.
    - The runtime rejects new entry signals from a retired strategy.
    - Normal restarts cannot reactivate a retired version.
    - Existing positions and protective orders remain visible to the reconciliation system.
    - A genuinely new version must pass Tasks 001 and 002 before a live authorization review.
    
    Evidence: CI protection tests, runtime rejection logs, restart tests, open-position checks and requalification trace.
    
    Failure condition: Any retired version is reactivated through configuration drift, restart, deployment or alternate entry path.
    
    Sizing
    
    Estimated effort: 5 hours.
    
    Suggested allocation:
    
    - Retirement rule evaluator: 1.5h
    - Kill-state enforcement and entry blocking: 1h
    - Revision-limit enforcement: 1h
    - Retirement record and audit output: 0.75h
    - CI and state-transition tests: 0.75h
    
    Live proof route
    
    Retired strategy version → permanent promotion block.
    
    A replacement version requires fresh historical evidence and a fresh demo forward-test epoch.
    
    A non-retired DEMO_VALIDATED version can proceed to a separate LIVE_CANARY_PENDING approval review.
    
    No strategy may move directly from BACKTEST_RESEARCH_ONLY or BACKTEST_REJECTED to live execution.
    
    Five-piece evidence contract
    
    - Retirement trigger manifest: Strategy version, Git SHA, configuration hash, trigger rule and detection time.
    - Underlying evidence: Backtest/demo runs, metric tables, order/fill records, stops, risk checks and reconciliation results.
    - Kill-action trace: Entry freeze, pending-entry cancellations, stop preservation, open-position reconciliation and restart/promotion blocking.
    - Decision record: Thresholds, actual values, rule result, reviewer, approved final status and any override.
    - Audit and CI bundle: Immutable retirement record, checksums, version history, CI tests and blocked-deployment evidence.
    
    1. REQUIRED FINAL VALIDATION STATE MACHINE
    
    The three tasks must operate as one controlled validation lifecycle.
    
    STRATEGY VERSION CREATED
              |
              v
         SOURCE CHECK
              |
              +---- Missing source/config ----> BLOCKED
              |
              v
      HISTORICAL BACKTEST
              |
              +---- Less than 100 OOS trades --> INSUFFICIENT_SAMPLE
              |
              +---- Failed research criteria --> BACKTEST_REJECTED
              |
              +---- Valid research evidence --> BACKTEST_RESEARCH_ONLY
                                                    |
                                                    v
                                           DEMO FORWARD TEST
                                                    |
                          +-------------------------+---------------------+
                          |                         |                     |
                          v                         v                     v
                    Insufficient              Safety failure       Operational or
                      samples                    / risk breach      performance failure
                          |                         |                     |
                          v                         v                     v
                   INSUFFICIENT_SAMPLE        HALTED/REVIEW          DEMO_FAILED
                          |                         |                     |
                          |                         v                     v
                          |                    RETIREMENT             RETIRED
                          |
                          v
                   Continue testing
    
    BACKTEST_RESEARCH_ONLY
              |
              v
       DEMO VALIDATION PASS
              |
              v
         DEMO_VALIDATED
              |
              v
       SEPARATE HUMAN AUTHORIZATION
              |
              v
       LIVE_CANARY_PENDING
              |
              v
       LIMITED LIVE VALIDATION
    
    The state machine must never contain a direct transition from historical backtest success to live execution.
    
    2. CROSS-TASK FINAL GATES
    Control | Task 001 | Task 002 | Task 003
    Historical candle integrity | Mandatory | Reuses validated source/config | Evidence reference
    Commission accounting | Historical model | Exchange reconciliation | Failure trigger
    Slippage accounting | Historical model | Recorded execution and estimates | Evidence reference
    Funding accounting | Historical model | Applicable demo reconciliation | Failure trigger
    100-trade minimum | OOS per strategy-symbol | Forward per strategy-symbol | Required before performance verdict
    Execution correctness | Simulated execution | Exchange demo execution | Hard-kill condition
    Stop discipline | Simulated stop handling | Actual demo stop confirmation | Hard-kill condition
    Risk-engine compliance | Frozen approved risk assumptions | Mandatory operational test | Retirement trigger
    Ledger truthfulness | Reproducible simulated ledger | Exchange-to-internal reconciliation | Retirement evidence
    Profitability claim | PROHIBITED | Demo-only performance screen | Cannot override previous restriction
    Live authorization | Not allowed | Separate review required | Blocks retired versions
    
    3. DELIVERY DEFINITION
    
    The engineering team has completed this validation programme only when:
    
    - Task 001 creates the required historical harness, metrics table, cost model and reproducible evidence bundle.
    - Every unresolved historical source is explicitly identified as BLOCKED_SOURCE.
    - Each eligible strategy passes the 100-trade out-of-sample research gate before receiving any research verdict.
    - Task 002 records a continuous demo proof epoch of at least 30 calendar days and at least 100 closed trades per strategy-symbol combination.
    - Execution, stop discipline, risk-engine and ledger conditions all pass.
    - The demo performance screen passes.
    - Task 003 enforces all retirement conditions, version limits, entry freezes and immutable retirement evidence.
    - CI prevents retired or unqualified versions from being promoted.
    - The final records contain all five evidence-contract components.
    
    Final non-negotiable rule:
    
    A backtest is historical evidence, not proof of profitability. A successful demo test is evidence of operational and simulated forward-test performance, not proof of live profitability. Only a separately authorized and independently evaluated live validation process can establish how the deployed system performs under actual trading conditions.
    
    No evidence, no PASS. No sample, no verdict. No risk control, no trading.
    
    Implementation note
    
    The most important blockers to resolve before engineering starts are the Binance market type, strategy C/D symbols, missing entry/exit definitions, historical fee/slippage sources and numeric risk limits. Those are not minor implementation details: without them, a technically successful test could still validate the wrong strategy or produce misleading results.
    
    The Binance documentation is available here for the engineering team: Futures candle data, funding-rate history, user commission rate, and Binance Demo Trading.
    
    --- END OF VERBATIM REPLY ---
    
    Notes: the reply was delivered in ChatGPT as a canvas/document ("Writing") titled STRATEX — Strategy Validation and Retirement Task Records; the text above reproduces its full content as shown on the page. The conversation tab (t1) is retained. No further message was sent.Completed: opened a NEW ChatGPT conversation at https://chatgpt.com/c/6b1268f7-fdc0-83ee-88c9-0348b04ef7b8 ("Validation Task Design"), with Thinking mode ON (the "Think" control was pressed/highlighted before sending), sent exactly ONE message containing the brief as given, and waited for the full reply ("Worked for 1m 50s"). The reply is complete and is carried VERBATIM below.

--- VERBATIM CHATGPT REPLY ---

The validation chain should enforce three distinct decisions:

1. Historical validation: Is the evidence reproducible, sufficiently sampled, and net of realistic costs?
2. Demo validation: Does the strategy operate correctly and respect every risk and execution rule in continuous forward testing?
3. Strategy retirement: Does objective evidence require the strategy version to be stopped rather than continuously retuned?

Critical distinction: A backtest can qualify a strategy for demo testing. It can never establish that the strategy is profitable or proven. Demo validation also does not establish live-market profitability.

Binance's official documentation supports the required Futures candle intervals and provides funding-history and user-commission endpoints. However, Binance explicitly cautions that demo trading can differ from live order-book pricing and execution. These limitations are reflected in the tasks below.

STRATEX — Strategy Validation and Retirement Task Records

Project: Stratex
Environment: Binance Demo Trading
Task set: Historical Backtest, Demo Forward Test, Strategy Kill
Strategies: B — Turtle Donchian; C — Double VWAP Retest; D — Bollinger Squeeze + RSI

0. VALIDATION GOVERNANCE
0.1 Strategy specifications under validation

These are the supplied strategy specifications. The validation system must not silently change their parameters.

Strategy | Market/timeframe | Entry specification | Exit specification | Stop specification
B — Turtle Donchian | BTCUSDT, ETHUSDT; 4H | Donchian(20) breakout | Donchian(10) | 2 × ATR(20)
C — Double VWAP Retest | 15M | VWAP(High)/VWAP(Low) band; breakout + retest + mechanical candle confirmation | Partial at 1R; full exit at 2R | 5-bar swing
D — Bollinger Squeeze + RSI | 1H | BB(20,2), RSI(14); squeeze defined as bandwidth in the lowest 20% of the previous 120 bars | Target 2R | 2 × ATR(14)

Strategy C and D symbol universes are not supplied.

BLOCKED_SOURCE: Do not invent their symbol universes.

0.2 Required status vocabulary

Every strategy version must use one of these statuses:

Status | Meaning
BLOCKED | A required source, configuration, or approval is missing
BACKTEST_RUNNING | Historical validation is executing
BACKTEST_RESEARCH_ONLY | Historical validation completed; no live-profitability claim permitted
INSUFFICIENT_SAMPLE | Minimum closed-trade requirement not satisfied
BACKTEST_REJECTED | Historical research criteria failed
DEMO_FORWARD_RUNNING | Continuous demo validation is in progress
DEMO_FAILED | One or more mandatory demo conditions failed
DEMO_VALIDATED | All required demo-operational and demo-performance gates passed
RETIRED | This exact strategy version is prohibited from further promotion
LIVE_CANARY_PENDING | Awaiting separate live deployment authorization

The word PROVEN must never be used as a synonym for a successful backtest.

If the team uses the word after completing Task 002, it must qualify it as DEMO-VALIDATED and must not imply live profitability.

0.3 Global validation rules

Every result belongs to a specific strategy ID, strategy version, configuration hash, and Git commit SHA.

Every strategy and symbol combination is evaluated separately. Results from one symbol cannot conceal failure on another.

Every completed trade includes all associated entry and exit fills, commissions, slippage, and funding costs.

No future candle, indicator value, market event, or trade outcome may influence an earlier decision.

A strategy parameter change creates a new strategy version.

A changed version cannot reuse a previously inspected out-of-sample period as fresh validation evidence.

An unresolved BLOCKED_SOURCE item prevents a PASS decision for the affected acceptance criterion.

No backtest result, irrespective of its returns, authorizes live trading.

TASK 001 — HISTORICAL BACKTEST VALIDATION HARNESS
Task metadata

task_id: STRATEX-VAL-001
task_name: Historical Backtest Harness and Cost-Adjusted Strategy Evaluation
type: VALIDATION / RESEARCH INFRASTRUCTURE
priority: CRITICAL
status: BLOCKED_PENDING_SOURCE_CONFIGURATION
target_host: Stratex-Server
estimated_size: 8 hours
depends_on: B, C and D strategy signal modules; Binance historical market-data access; approved risk configuration.

Claim

When the Stratex validation engine evaluates a frozen strategy version against complete and verified historical Binance market data, the system must produce a deterministic, reproducible, cost-adjusted backtest report containing in-sample, out-of-sample, bull, bear and sideways results, satisfying the minimum closed-trade requirement of 100 trades per strategy-symbol combination before issuing any research verdict.

The generated report must explicitly identify itself as historical research evidence and must not describe any strategy as profitable or proven.

Problem statement

The existing strategy modules require a common historical validation mechanism.

A strategy must not be evaluated using:

- Candle-only execution assumptions that systematically produce favorable fills.
- Zero commissions.
- Zero slippage.
- Ignored funding costs.
- Randomized train/test splitting.
- Future information in indicators or trade execution.
- In-sample results presented as out-of-sample evidence.
- A small sample represented as proof.
- Aggregated results that conceal a losing individual instrument.

Build one reusable harness that evaluates B, C and D under the same accounting, cost, data-integrity and reporting standards.

Scope
IN SCOPE

- Binance historical candle ingestion.
- Strategy-specific timeframe support.
- Data validation and provenance.
- In-sample/out-of-sample separation.
- Bull/bear/sideways regime classification.
- Realistic execution and transaction-cost modeling.
- Fee, slippage and funding calculations.
- Deterministic trade simulation.
- Strategy-by-strategy metrics.
- The exact reporting table defined below.
- Minimum 100-trade verdict gate.
- Reproducible evidence storage.

OUT OF SCOPE

- Live exchange execution.
- Strategy parameter optimization.
- Automatic strategy tuning.
- Capital allocation decisions.
- Claims of real-world profitability.
- Modifying B, C or D strategy logic to improve results.
- Automatically promoting a backtest-passing strategy to production.

BLOCKED_SOURCE — Required source decisions

These items must be provided or approved before a final verdict is possible.

ID | Missing source/configuration | Required resolution
BS-001 | Binance market type | Confirm Spot or USDⓈ-M perpetual Futures. Funding modeling requires an appropriate futures instrument.
BS-002 | C and D symbol universes | Provide the exact symbols and whether long and short trading are enabled.
BS-003 | Historical date range | Approve a common start/end period and data-retention source.
BS-004 | IS/OOS proportion | Approve the proposed chronological 70% in-sample / 30% out-of-sample split.
BS-005 | Regime classification | Approve the proposed BTC benchmark classification below.
BS-006 | Historical fee schedule | Provide applicable historical maker/taker fee assumptions and any BNB or other fee discounts.
BS-007 | Slippage calibration | Provide historical spread/depth/trade data or approve conservative per-market slippage assumptions and sensitivity scenarios.
BS-008 | Funding source | Confirm futures funding coverage and the funding-data treatment for every instrument.
BS-009 | B strategy formula | Confirm channel lookback excludes the signal candle and specify ATR smoothing.
BS-010 | C strategy formula | Specify VWAP anchor/reset, timezone, exact mechanical candle-confirmation rule, swing-pivot definition, and partial-exit percentage.
BS-011 | D strategy formula | Specify RSI thresholds/cross conditions, long/short entry direction, squeeze-release trigger, and standard-deviation convention.
BS-012 | Risk-engine limits | Supply trade-risk, portfolio-risk, leverage, exposure and drawdown limits.
BS-013 | Historical execution data | Confirm availability of sufficiently granular execution data for spread, stop gaps and intrabar event ordering.

Proposed default research split

The initial implementation should support the following configuration, subject to approval:

- Earliest 70% of the chronological data: in-sample.
- Latest 30%: out-of-sample.
- No random shuffling.
- Freeze strategy logic and parameters before scoring the out-of-sample period.
- Apply a warm-up/purging boundary sufficient to prevent indicator lookback and open-trade information leaking across the boundary.
- Do not retune against the out-of-sample period.

BLOCKED_SOURCE: The 70/30 split is a proposed policy, not a supplied existing Stratex setting. Obtain approval before the first scored execution.

Proposed bull/bear/sideways classification

Use BTCUSDT daily candles as the common regime benchmark, subject to approval.

- Bull: daily close above SMA(200), and current SMA(200) above its value 20 completed daily candles earlier.
- Bear: daily close below SMA(200), and current SMA(200) below its value 20 completed daily candles earlier.
- Sideways: all other cases.

The classifier must use information available at the relevant timestamp. Regime labels must not use future daily closes.

BLOCKED_SOURCE: Obtain approval for the benchmark and classification convention before issuing a final research verdict.

Acceptance criteria
AC-001 — Historical data completeness and provenance

Given that the approved market type, symbol universe, historical date range and timeframes are configured,

When the backtest engine imports Binance candle data,

Then it must:

- Load B at BTCUSDT and ETHUSDT on 4H candles.
- Load C on its approved symbols using 15M candles.
- Load D on its approved symbols using 1H candles.
- Preserve UTC timestamps, OHLCV values, source identity and original candle open times.
- Detect duplicate, missing, malformed and out-of-order candles.
- Reconcile missing periods against the source before accepting the dataset.

Measurable assertion:

- Zero unresolved duplicate candle timestamps.
- Zero malformed accepted candles.
- Zero silently ignored gaps.
- 100% of accepted candles have valid timestamps and OHLCV fields.
- All strategy-symbol-timeframe combinations have a recorded data-coverage percentage and source hash.

Evidence: Dataset manifest, ingestion log, gap report and data checksums.

Failure condition: Any unresolved required candle gap, data corruption, missing approved market source, or missing instrument specification results in BLOCKED or FAIL. The engine must not silently produce a scored report.

AC-002 — Correct chronological split and market-regime reporting

Given a complete approved historical dataset and frozen research split configuration,

When the engine constructs its evaluation periods,

Then it must separate the historical data into chronological in-sample and out-of-sample periods and assign bull, bear and sideways regime labels to the evaluated trades.

Measurable assertion:

- 100% of scored trades are assigned to the correct chronological evaluation period.
- No randomized split is used.
- No strategy configuration is altered after out-of-sample evaluation begins.
- Every reported result includes in-sample, out-of-sample and regime-specific trade counts.
- Regime-specific reports clearly identify insufficient samples instead of presenting misleading verdicts.

Evidence: Split manifest, regime-label dataset, strategy configuration hashes and boundary-validation tests.

Failure condition: Any look-ahead leakage, mixed train/test trade, post-hoc configuration change or unapproved regime convention blocks the report.

AC-003 — Realistic execution, commission, slippage and funding accounting

Given a frozen strategy, verified market data and approved execution-cost configuration,

When the simulator executes a historical signal,

Then it must calculate trade results using a documented execution model that accounts for:

- Commission on every applicable entry and exit fill.
- Maker/taker treatment based on the simulated order type.
- Slippage on execution.
- Funding payments or receipts at applicable funding events for futures positions.
- Price gaps through stops.
- Partial fills and partial exits.
- Exchange precision and applicable instrument filters.

Execution rules:

- A signal generated at a completed candle close cannot fill at an earlier price.
- A market order should use the next executable reference price, not automatically receive the signal candle close.
- A stop crossed by a price gap must not automatically receive a favorable fill at the stop price.
- Where intrabar data cannot determine whether both stop and target were touched first, use the adverse execution assumption or sufficiently granular data. Never assume the favorable sequence.
- A limit target must not be treated as a maker fill without an execution rule supporting that assumption.
- Funding must be charged or credited according to the position, notional and funding rate at the applicable funding event.
- For USDⓈ-M Futures, use the approved historical Binance funding-rate source. For commissions, capture the applicable approved maker/taker fee assumptions; the current commission endpoint must not be represented as a complete historical account-fee timeline.

Measurable assertion:

- Every closed trade has a complete gross-to-net reconciliation.
- Commission, slippage and funding are separately recorded.
- No trade receives zero costs unless an approved cost rule explicitly permits it.
- No stop gap receives an automatically favorable fill.
- Cost calculations reconcile to the recorded position and fill quantities within exchange precision.

Evidence: Per-fill cost ledger, fee configuration, funding dataset, execution-model test output and gap scenarios.

Failure condition: Missing costs, unexplained cost differences, favorable impossible fills, unsupported funding assumptions or unavailable execution calibration produce FAIL or BLOCKED.

AC-004 — Deterministic strategy simulation

Given an identical candle dataset, frozen strategy configuration, cost model and simulator version,

When the same historical backtest is executed twice,

Then the simulator must produce identical signals, order decisions, fills, closed trades and metric results within the declared numerical precision.

Measurable assertion:

- Identical input hashes.
- Identical configuration hashes.
- Identical trade counts.
- Identical trade sequence and directions.
- Identical exit classifications.
- Identical metric outputs within defined rounding precision.
- Automated tests detect future-data access and candle-boundary leakage.

Evidence: Two independent run manifests, output comparison and automated test report.

Failure condition: Non-reproducible execution, look-ahead leakage, unexplained numerical differences or environment-dependent strategy decisions.

AC-005 — Exact reporting table and 100-trade verdict gate

Given that a strategy-symbol combination has completed a valid historical simulation,

When the reporting engine generates its result,

Then it must report the following exact metrics separately for in-sample, out-of-sample, aggregate results and every available regime slice.

Mandatory metrics table
Metric | Required calculation / representation
Net expectancy after costs | Mean net closed-trade PnL after commissions, slippage and funding. Report both USDT/trade and R/trade.
Profit factor | Sum of positive net closed-trade PnL divided by absolute sum of negative net closed-trade PnL.
Maximum drawdown | Greatest peak-to-trough percentage reduction in the net mark-to-market equity curve.
Win rate | Number of closed trades with positive net PnL divided by total closed trades × 100.
Fee % of gross | Total commissions divided by gross positive PnL before costs × 100.
Consecutive-loss worst run | Maximum number of consecutive closed trades with negative net PnL.

The report must additionally include:

- Closed-trade count.
- Strategy and version ID.
- Symbol and timeframe.
- Test start/end timestamps.
- Gross PnL.
- Total commission.
- Total slippage.
- Total funding.
- Net PnL.
- Maximum open exposure.
- Data-coverage status.
- In-sample/out-of-sample classification.
- Regime sample counts.

Metric calculation conventions:

- A partial exit belongs to its original position/trade. It must not artificially inflate the trade count.
- Every trade's net PnL includes all of its fills and associated costs.
- Maximum drawdown includes unrealized mark-to-market equity, not only closed trades.
- Fee percentage uses gross positive PnL before all costs. If the denominator is zero, report N/A rather than inventing a value.
- Profit factor must be reported as undefined/N/A where a meaningful denominator does not exist.

Minimum sample rule:

- Minimum 100 fully closed trades for every strategy × symbol combination in the out-of-sample period.
- Trades cannot be pooled across different strategies to satisfy the requirement.
- B must satisfy the sample requirement separately for BTCUSDT and ETHUSDT.
- If a combination has fewer than 100 out-of-sample closed trades, status must be INSUFFICIENT_SAMPLE.
- No research verdict may be issued below the minimum.
- Regime tables must show their sample counts even when their individual samples are insufficient.

Non-negotiable reporting rule:

Every backtest report, dashboard, export and summary must display:

BACKTEST_RESEARCH_ONLY — NOT PROVEN

A positive net expectancy, profit factor above 1, high win rate or attractive equity curve cannot change this status.

Measurable assertion:

- All six mandatory metrics appear in every required report.
- Each metric has the correct calculation and reporting unit.
- All combinations with fewer than 100 out-of-sample trades return INSUFFICIENT_SAMPLE.
- Zero outputs claim that a strategy is profitable, production-proven or live-validated solely from historical results.

Evidence: Machine-readable metrics JSON, CSV results table, rendered report, sample-gate tests and status-label tests.

Failure condition: Missing metrics, incorrect calculations, concealed sample deficiencies or a profitability/proven label based on backtest evidence.

Sizing

Estimated effort: 8 hours maximum.

Suggested allocation:

- Data adapter and validation: 1.5h
- Split and regime classification: 1h
- Execution-cost model: 2h
- Simulation and reproducibility checks: 1.5h
- Metrics and sample gating: 1h
- Evidence and regression tests: 1h

If the existing data infrastructure is insufficient for the scope, record the missing dependency as BLOCKED_SOURCE. Do not remove realistic cost modeling to fit the estimate.

Live proof route

Historical harness PASS → freeze candidate version → enter Task 002 demo forward validation.

There is no direct route from historical PASS to live execution.

Five-piece evidence contract

- Run manifest: Git SHA, strategy version, dataset hash, simulator version, configuration hash, market type, date range and run ID.
- Source-data bundle: Historical candles, funding records, execution data, fee assumptions, coverage reports and provenance.
- Event ledger: Every signal, indicator input, order decision, fill, stop, cost event and closed trade.
- Results bundle: Six-metric tables, in-sample/out-of-sample reports, three regime slices, sample-gate results and test output.
- Decision record: Reviewer identity, timestamp, final status, unresolved BLOCKED_SOURCE items and checksums for all four preceding pieces.

TASK 002 — BINANCE DEMO CONTINUOUS FORWARD VALIDATION
Task metadata

task_id: STRATEX-VAL-002
task_name: Continuous Binance Demo Forward Test and Operational Proof
type: VALIDATION / EXECUTION RELIABILITY
priority: CRITICAL
status: BLOCKED_PENDING_TASK_001_AND_RISK_CONFIGURATION
target_host: Stratex-Server
estimated_size: 8 hours for validator implementation and activation
depends_on: Task 001; approved strategy configurations; configured risk engine; Binance Demo API credentials.

The 8-hour estimate covers implementation and proof-run activation, not completion of the forward-test window.

Claim

When the Stratex demo validation controller runs a frozen, historically qualified strategy version continuously against the approved Binance Demo environment, the system must produce a fully reconciled forward-test record over at least 30 consecutive calendar days and at least 100 fully closed trades per strategy-symbol combination, satisfying every execution-correctness, stop-discipline, risk-engine, ledger-truthfulness and demo-performance condition before assigning DEMO_VALIDATED.

Problem statement

A historically convincing result does not demonstrate that the deployed strategy can operate safely.

The demo test must establish that:

- Signals are translated into correct exchange orders.
- Orders are not duplicated.
- Stops actually protect the open position.
- The risk engine cannot be bypassed.
- Exchange execution records reconcile with Stratex's ledger.
- Trading costs and demo PnL are accurately represented.
- The deployed strategy matches the strategy version that passed historical validation.

A module that generates attractive demo PnL but mismanages stops, order state, risk or its ledger must fail validation.

Scope
IN SCOPE

- Continuous Binance Demo execution.
- Frozen strategy version and parameters.
- Order and fill reconciliation.
- Stop protection monitoring.
- Risk-engine invariant monitoring.
- Position and exposure tracking.
- Commission and funding reconciliation where supported.
- Forward-test performance reporting.
- Downtime and missed-event monitoring.
- Demo pass/fail status generation.

OUT OF SCOPE

- Real-money execution.
- Live capital allocation.
- Increasing leverage or exposure to improve results.
- Parameter optimization during the run.
- Changing stop rules during validation.
- Treating simulated execution as identical to live execution.

BLOCKED_SOURCE — Required source decisions
ID | Missing source/configuration | Required resolution
BS-101 | Binance demo product | Confirm Spot Demo or Futures Demo and exact API environment.
BS-102 | Trading universe | Approve all B, C and D symbols and long/short permissions.
BS-103 | Risk limits | Set numeric per-trade, daily, portfolio, leverage and drawdown limits.
BS-104 | Stop execution rule | Approve the protective-stop order type, trigger basis and exchange-specific behavior.
BS-105 | Ledger source | Confirm exchange order, trade, commission and realized-PnL reconciliation access.
BS-106 | Demo funding | Confirm availability and accuracy of demo futures funding events or authorize an explicitly separate shadow-funding record.
BS-107 | Partial fills | Specify how partial entries and exits alter protected quantity and remaining R targets.
BS-108 | Availability threshold | Approve the proposed 99.5% runner availability threshold and maintenance-window treatment.
BS-109 | Live canary limits | Supply any future production capital, maximum exposure and kill-switch limits.

If the demo environment does not provide sufficient funding records for a futures strategy, the ledger-truthfulness gate cannot be declared passed by silently omitting funding.

Minimum forward-test window

Both requirements must be satisfied:

- At least 30 consecutive calendar days of continuous demo validation.
- At least 100 fully closed trades per strategy × symbol combination.

The actual validation duration is whichever requirement takes longer.

For example, 30 days with 42 completed trades is not sufficient.

A strategy with insufficient sample size remains INSUFFICIENT_SAMPLE. The forward test must continue; it cannot be declared proven merely because the calendar window has elapsed.

A partial exit is not another closed trade for sample-count purposes. All partial fills and exits belonging to one position must be grouped into the same completed trade.

Acceptance criteria
AC-001 — Continuous running and frozen deployment

Given an approved strategy version and demo account,

When the forward-test controller activates that version,

Then the exact strategy version must run continuously with its original configuration throughout the proof period.

Measurable assertion:

- Minimum 30 consecutive calendar days.
- Minimum 100 closed trades for each strategy-symbol combination.
- Proposed runner availability ≥99.5%.
- 100% of expected completed strategy candles are processed or explicitly accounted for.
- Zero unhandled missing market-data intervals.
- Zero silent strategy restarts or state resets.
- No strategy-code or parameter modification during the measurement period.
- A code/configuration change, corrupted state, or unreconciled restart invalidates the existing proof epoch. A new epoch must be started with a new deployment manifest.
- A recoverable infrastructure restart may be retained only when all state and exchange-event continuity is demonstrably restored and reconciled.

Evidence: Deployment manifest, uptime monitor, processed-candle counters, restart log, configuration hashes and trade-count report.

Failure condition: Insufficient window, insufficient sample, undocumented restart, changed configuration or unreconciled missing market data.

AC-002 — Execution correctness

Given that a strategy produces an approved entry or exit signal,

When Stratex submits and manages the corresponding exchange orders,

Then every signal and every exchange order must have traceable, consistent execution state.

Measurable assertion:

- 100% of generated signals are recorded with their signal IDs.
- 100% of submitted order intents have a corresponding exchange order ID or documented exchange rejection.
- Zero unexplained exchange orders.
- Zero duplicate exposure created by replaying an already processed signal.
- Zero fills missing from the Stratex event ledger.
- Every rejection, partial fill, cancellation and replacement has a recorded reason and final state.
- Order quantities and prices satisfy exchange precision requirements.
- Use idempotent client order identifiers or an equivalent duplicate-protection mechanism.
- The controller must reconcile exchange order state after disconnects and reconnects. It must not blindly repeat uncertain order submissions.

Evidence: Signal-to-order mapping, exchange order snapshots, fill ledger, duplicate-order tests and reconciliation report.

Failure condition: Any unexplained duplicate, orphaned order, missing fill or incorrect strategy execution.

AC-003 — Stop discipline and position protection

Given that a strategy has an open position,

When Stratex manages the position and its protective stop,

Then the position must remain protected by the correct strategy-specific stop.

Strategy-specific rules:

- B: Stop distance based on 2 × ATR(20).
- C: Stop at the approved five-bar swing level.
- D: Stop distance based on 2 × ATR(14).

All calculations must use the approved indicator definitions and correct direction.

Measurable assertion:

- 100% of opened positions have an accepted protective stop.
- No position remains without confirmed protection for more than 2 seconds after its exchange fill.
- Every stop's side, quantity and trigger price are correct after precision rounding.
- 100% of partial exits cause the remaining protected quantity to be checked and updated.
- Zero accidental cancellation of the only protective stop.
- Every triggered or rejected stop produces an auditable event.
- For multi-order stop replacement, the system must preserve protection until the replacement stop is confirmed. It must not cancel the existing protection first and leave an exposed position.

Evidence: Position lifecycle trace, stop order history, trigger records, stop-to-position mapping and injected-failure test results.

Failure condition: Any confirmed wrong-side stop, missing stop, unprotected exposure exceeding 2 seconds, incorrect stop quantity or stop-management logic that violates the strategy specification.

AC-004 — Risk-engine compliance

Given an approved risk configuration and an order request from B, C or D,

When the risk engine evaluates the order,

Then every order must pass all configured risk checks before execution.

Measurable assertion:

- 100% of orders pass the configured pre-trade risk validation.
- Zero trades exceed the approved risk-per-trade limit.
- Zero orders breach maximum notional or leverage constraints.
- Zero trades bypass portfolio-level exposure checks.
- Zero trades bypass daily loss and emergency kill-switch rules.
- Rejected orders cannot subsequently be executed through a retry or alternate strategy path.
- Every risk approval or rejection must contain a reason code, configuration version and relevant calculated values.

Evidence: Risk-engine decision ledger, configured risk limits, rejected-order traces and automated limit-breach tests.

Failure condition: Any confirmed risk-engine bypass, invalid approval, excess position risk, leverage breach or disabled mandatory protection.

BLOCKED_SOURCE: Without approved numeric risk limits, AC-004 cannot pass. Zero breaches of undefined limits is not evidence of compliance.

AC-005 — Ledger truthfulness and exchange reconciliation

Given that Binance Demo reports trades, orders, commissions and applicable funding events,

When the Stratex ledger reconciles its internal records with exchange records,

Then every financial and position event must be accounted for.

Measurable assertion:

- 100% of exchange fills map to internal ledger entries.
- 100% of order commissions are accounted for.
- 100% of realized PnL entries reconcile after exchange precision normalization.
- 100% of applicable funding entries are accounted for.
- No unexplained missing or additional trade.
- No duplicated commission or PnL event.
- No position-size discrepancy remains unresolved.
- Every reconciliation difference has a recorded reason and resolution.

The ledger must distinguish:

- Gross trading PnL.
- Commission.
- Slippage estimate.
- Funding.
- Net trading PnL.
- Unrealized PnL.
- Realized PnL.

Demo-generated records and independently calculated shadow estimates must be visibly distinguished. An estimate must never be displayed as an exchange-confirmed charge.

Evidence: Binance reconciliation extracts, internal ledger, per-event matching report, funding reconciliation and discrepancy-resolution log.

Failure condition: Any unresolved financial or position discrepancy, unaccounted commission, missing applicable funding event, or misleading representation of estimated values as actual fills.

AC-006 — Demo performance screen and validation status

Given that the minimum forward-test window and sample requirements have been satisfied,

When the validation controller evaluates demo performance,

Then it must generate the same mandatory six-metric table used in Task 001, calculated from actual recorded demo fills and costs.

Measurable assertion:

A strategy-symbol combination can achieve DEMO_VALIDATED only if:

- The minimum forward-test window is satisfied.
- It has at least 100 fully closed trades.
- All execution, stop, risk and ledger criteria pass.
- Net expectancy after recorded costs is greater than zero.
- Net profit factor is greater than 1.00.
- Maximum drawdown remains within the approved configured strategy drawdown limit.
- The evidence bundle is complete and reviewed.

If the performance sample is insufficient, the status remains INSUFFICIENT_SAMPLE.

If minimum sample requirements are met but the net expectancy is non-positive, profit factor is at or below 1.00, or the configured drawdown limit is breached, the strategy cannot receive DEMO_VALIDATED.

A successful demo performance screen is evidence of performance in that demo environment only. It does not establish future profitability or predict actual live fills.

Evidence: Forward performance table, complete position ledger, drawdown curve, risk configuration, sample count and validation status record.

Failure condition: Any failed operational criterion, missing metric, insufficient sample, unapproved risk limit or failure of the specified performance screen.

Sizing

Estimated effort: 8 hours maximum for implementation and activation.

Suggested allocation:

- Demo environment and credentials integration: 1h
- Forward-test controller and deployment lock: 1.5h
- Order and stop reconciliation: 2h
- Risk and ledger invariants: 1.5h
- Performance report and status logic: 1h
- Activation and evidence tests: 1h

The 30-day/100-trade forward proof is a running validation process, not an 8-hour engineering deliverable.

Live proof route

Task 002 PASS → DEMO_VALIDATED → separate production authorization review → limited-capital live canary → live execution reconciliation and risk review.

No automatic live promotion is permitted.

Before a live canary:

- Obtain separately approved live capital and risk limits.
- Confirm production API permissions and credentials.
- Establish maximum notional and exposure controls.
- Confirm emergency stop and operator intervention procedures.
- Use a separate live deployment configuration.
- Require an explicit human go/no-go authorization.

BLOCKED_SOURCE: Numeric live exposure, position-risk and drawdown limits have not been supplied. No live execution may be enabled until approved.

Five-piece evidence contract

- Deployment manifest: Strategy/version, configuration hash, Git SHA, Binance demo product, environment, account identifier (redacted) and proof start/end.
- Continuous-running evidence: Uptime, candle-processing, restart, order-stream and connectivity records.
- Execution and position ledger: Signals, exchange order IDs, fills, partial exits, stop states, risk decisions and position snapshots.
- Financial reconciliation: Commissions, funding, gross/net PnL, reconciliation discrepancies and forward performance metrics.
- Signed proof decision: Criterion-by-criterion PASS/FAIL/BLOCKED state, reviewer, timestamp, evidence hashes and approved next state.

TASK 003 — OBJECTIVE STRATEGY KILL AND RETIREMENT SYSTEM
Task metadata

task_id: STRATEX-VAL-003
task_name: Strategy Failure Detection, Kill Rules and Retirement Governance
type: VALIDATION / RISK GOVERNANCE
priority: CRITICAL
status: BLOCKED_PENDING_VALIDATION_THRESHOLDS
target_host: GitHub-CI
estimated_size: 5 hours
depends_on: Task 001 metrics contract; Task 002 forward-test ledger; approved risk limits.

Claim

When the Stratex validation controller detects a predefined historical-performance, demo-performance, execution-integrity or risk-control failure in a strategy version, the system must produce an objective retirement decision, prevent that version from further promotion or new entries, preserve auditable evidence and enforce the approved retirement workflow, satisfying the predefined failure thresholds without allowing indefinite discretionary retuning.

Problem statement

A strategy must not remain active forever because somebody believes that another parameter adjustment will eventually make it work.

A failed version must not be repeatedly retested using the same failed evidence, silently modified, or reintroduced under a different display name.

Stratex requires an objective decision mechanism that distinguishes:

- A strategy that is not sufficiently tested.
- A strategy that failed historical research.
- A strategy that failed demo operation.
- A strategy that exceeded its risk limits.
- A strategy version that must be permanently retired from further promotion.

Scope
IN SCOPE

- Historical rejection rules.
- Demo rejection rules.
- Immediate safety-kill conditions.
- Drawdown and risk-limit enforcement.
- Maximum strategy revision policy.
- Version-level retirement records.
- CI promotion blocking.
- Strategy entry disablement.
- Existing-position safety management.
- Requalification workflow for genuinely new versions.

OUT OF SCOPE

- Automatic parameter optimization.
- Automatic strategy redesign.
- Automatic live execution.
- Deleting historical results.
- Hiding failed metrics.
- Rebranding a failed strategy to bypass retirement.
- Retrofitting a passing status after changing the evaluated version.

BLOCKED_SOURCE — Required source decisions
ID | Missing source/configuration | Required resolution
BS-201 | Maximum strategy drawdown | Numeric approved percentage per strategy.
BS-202 | Maximum trade risk | Numeric approved percentage or amount.
BS-203 | Maximum portfolio exposure | Numeric approved limit.
BS-204 | Maximum daily loss | Numeric approved threshold.
BS-205 | Revision policy approval | Approve maximum two replacement versions after the initial failed version.
BS-206 | Emergency position procedure | Specify how existing open positions are safely managed after a kill.
BS-207 | Decision authority | Identify the person authorized to approve a retirement override or new strategy-family requalification.
BS-208 | Demo funding reconciliation | Confirm whether the relevant demo product supplies sufficient funding evidence.

No threshold may be quietly invented to create a retirement PASS.

Objective retirement rules
Rule K-001 — Historical research failure

Condition:

An approved strategy-symbol version has at least 100 valid out-of-sample closed trades and:

- Net expectancy after all costs ≤ 0, OR
- Net profit factor ≤ 1.00.

Action:

- Mark the exact strategy version BACKTEST_REJECTED.
- Block progression to demo validation for that version.
- Do not interpret this result as a statement that every future implementation of the strategy family must fail.

Rule K-002 — Demo performance failure

Condition:

The strategy has completed at least 30 consecutive calendar days and at least 100 closed trades per strategy-symbol combination, and:

- Demo net expectancy after recorded costs ≤ 0, OR
- Demo profit factor ≤ 1.00, OR
- The approved maximum drawdown limit has been breached.

Action:

- Mark the exact strategy version DEMO_FAILED.
- If the failure is a confirmed strategy-design or strategy-execution defect, retire that version and block further promotion.
- An insufficient trade count cannot be treated as a performance failure. It remains INSUFFICIENT_SAMPLE.

Rule K-003 — Immediate safety kill

The following confirmed events require immediate strategy disablement:

- The strategy submits a wrong-direction order.
- The strategy exceeds its configured risk limit.
- The strategy bypasses the mandatory risk engine.
- An open position remains without accepted protective stop protection for more than the allowed 2-second interval.
- The strategy creates duplicate exposure through repeated or replayed signals.
- The strategy continues opening positions after a kill-switch event.
- A confirmed internal position state is materially inconsistent with exchange position state.

Action:

- Freeze new entries from the affected strategy immediately.
- Mark the strategy HALTED_PENDING_REVIEW.
- Preserve all existing protective stops while determining the position state.
- Cancel strategy-owned pending entry orders.
- Reconcile exchange positions and open orders.
- Manage existing positions using the approved emergency position procedure.
- Record the precise event and affected strategy version.
- Retire the version when the defect is confirmed to be in its strategy or execution implementation.
- Do not remove protective stops from open positions merely because the strategy has been killed.
- Do not blindly submit market-closing orders without checking current exchange position state and the approved emergency procedure.

Rule K-004 — Risk-limit breach

Condition:

The strategy exceeds an approved maximum drawdown, daily-loss, per-trade-risk, leverage or aggregate exposure limit.

Action:

- Immediately disable new entries.
- Record the breached threshold, actual exposure and breach time.
- A repeated or confirmed strategy-caused breach is grounds for retirement.
- The system must not continue trading while waiting for a discretionary performance review.

BLOCKED_SOURCE: Numeric risk limits must be supplied before this rule can receive full acceptance.

Rule K-005 — No indefinite tuning

The initial strategy version is the baseline version.

Following a failed baseline, permit at most two replacement versions for the same strategy family.

Each replacement must:

- Have a new immutable strategy version.
- Have a new configuration hash.
- Include a documented explanation for every changed parameter or logic rule.
- Pass historical validation using a fresh, previously unused out-of-sample evaluation period.
- Meet the complete historical sample requirement.
- Enter a new independent demo forward-test epoch if it passes historical validation.

A previously inspected failed out-of-sample period cannot be reused as fresh evidence after tuning.

After two replacement versions also fail the applicable validation gates, mark the strategy family RETIRED_PENDING_NEW_RESEARCH.

A new strategy family cannot be used as a naming trick for an unchanged failed strategy.

Proposed policy: Maximum two replacement versions after the baseline. This limit requires explicit approval under BS-205.

Acceptance criteria
AC-001 — Objective historical and demo retirement conditions

Given that a strategy version has a completed and valid historical or demo evaluation,

When the retirement controller evaluates its metrics against the mandatory thresholds,

Then the correct state transition must occur automatically.

Measurable assertion:

- At least 100 valid out-of-sample trades are required before a historical verdict.
- Historical net expectancy ≤ 0 or profit factor ≤ 1.00 produces BACKTEST_REJECTED.
- The full demo window and 100-trade requirements are required before a demo performance verdict.
- Demo net expectancy ≤ 0 or profit factor ≤ 1.00 produces DEMO_FAILED.
- A configured maximum drawdown breach produces the required kill action.
- An insufficient sample produces INSUFFICIENT_SAMPLE, not RETIRED.

Evidence: Historical metrics, demo metrics, threshold configuration, state transition event and automated boundary tests.

Failure condition: A strategy receives the wrong status, a failed strategy is promoted, or a low-sample strategy is incorrectly judged using an unsupported verdict.

AC-002 — Immediate safety kill enforcement

Given that an immediate safety-kill condition occurs,

When the kill controller receives the verified incident event,

Then it must immediately block new entries and initiate the approved position-safety procedure.

Measurable assertion:

- Zero new strategy entry orders are allowed after the kill state is activated.
- Pending entry-order cancellation is recorded.
- Protective-stop state is preserved and verified.
- Existing positions are reconciled.
- The incident records the original order IDs, position and stop states, trigger condition and timestamps.
- The strategy cannot restart through a normal process restart or repeated signal.

Evidence: Injected kill-event tests, strategy state records, exchange order snapshots and emergency handling logs.

Failure condition: Any new entry after kill activation, unprotected existing position, missing kill record or accidental deletion of required protective orders.

AC-003 — Bounded revision and fresh-evidence enforcement

Given that a strategy version has been rejected or retired,

When a new strategy configuration is submitted for validation,

Then the system must recognize it as a new immutable version and apply the approved revision limit.

Measurable assertion:

- Every parameter/logic revision has a new version ID and configuration hash.
- The original failed version remains immutable.
- Reused out-of-sample evidence is rejected as fresh validation evidence.
- No more than two replacement versions are approved after the failed baseline under the proposed policy.
- A further failed replacement results in retirement of the strategy family pending genuinely new research.
- CI blocks promotion of a prohibited strategy version.

Evidence: Strategy version history, configuration diffs, run manifests, holdout identifiers and CI rejection logs.

Failure condition: Reuse of a failed holdout, untracked configuration changes, bypassed revision limit or promotion of a retired version.

AC-004 — Retirement record and audit trail

Given that the controller has detected a valid retirement event,

When the retirement state transition is committed,

Then Stratex must create an immutable, machine-readable retirement record.

The record must contain:

- Strategy family ID.
- Exact strategy version.
- Symbol and timeframe.
- Git commit SHA.
- Configuration hash.
- Failure rule ID.
- Exact failed metric or incident.
- Required threshold and observed value.
- Number of closed trades.
- Historical or demo run IDs.
- Incident timestamp.
- Kill-action timestamp, where applicable.
- Existing position and order reconciliation status.
- Reviewer identity.
- Final decision.
- Evidence hashes.

Measurable assertion:

- 100% of retirement transitions produce a retirement record.
- Every record references a valid evidence bundle.
- Every retirement decision can be reconstructed from the stored metrics and rule.
- Historical retirement records cannot be silently overwritten.
- Every override is separately attributable to an authorized reviewer.

Evidence: Retirement JSON record, audit log, referenced evidence hashes, reviewer approval and immutable-state test.

Failure condition: Missing evidence, mutable retirement history, unverifiable threshold, missing decision authority or unexplained override.

AC-005 — Promotion and operational blocking

Given that a strategy version is marked RETIRED or HALTED_PENDING_REVIEW,

When an operator, deployment pipeline or automated process attempts to enable the strategy,

Then Stratex must reject promotion of that version until the authorized requalification process has been completed.

Measurable assertion:

- CI rejects deployment of retired versions.
- The runtime rejects new entry signals from a retired strategy.
- Normal restarts cannot reactivate a retired version.
- Existing positions and protective orders remain visible to the reconciliation system.
- A genuinely new version must pass Tasks 001 and 002 before a live authorization review.

Evidence: CI protection tests, runtime rejection logs, restart tests, open-position checks and requalification trace.

Failure condition: Any retired version is reactivated through configuration drift, restart, deployment or alternate entry path.

Sizing

Estimated effort: 5 hours.

Suggested allocation:

- Retirement rule evaluator: 1.5h
- Kill-state enforcement and entry blocking: 1h
- Revision-limit enforcement: 1h
- Retirement record and audit output: 0.75h
- CI and state-transition tests: 0.75h

Live proof route

Retired strategy version → permanent promotion block.

A replacement version requires fresh historical evidence and a fresh demo forward-test epoch.

A non-retired DEMO_VALIDATED version can proceed to a separate LIVE_CANARY_PENDING approval review.

No strategy may move directly from BACKTEST_RESEARCH_ONLY or BACKTEST_REJECTED to live execution.

Five-piece evidence contract

- Retirement trigger manifest: Strategy version, Git SHA, configuration hash, trigger rule and detection time.
- Underlying evidence: Backtest/demo runs, metric tables, order/fill records, stops, risk checks and reconciliation results.
- Kill-action trace: Entry freeze, pending-entry cancellations, stop preservation, open-position reconciliation and restart/promotion blocking.
- Decision record: Thresholds, actual values, rule result, reviewer, approved final status and any override.
- Audit and CI bundle: Immutable retirement record, checksums, version history, CI tests and blocked-deployment evidence.

1. REQUIRED FINAL VALIDATION STATE MACHINE

The three tasks must operate as one controlled validation lifecycle.

STRATEGY VERSION CREATED
          |
          v
     SOURCE CHECK
          |
          +---- Missing source/config ----> BLOCKED
          |
          v
  HISTORICAL BACKTEST
          |
          +---- Less than 100 OOS trades --> INSUFFICIENT_SAMPLE
          |
          +---- Failed research criteria --> BACKTEST_REJECTED
          |
          +---- Valid research evidence --> BACKTEST_RESEARCH_ONLY
                                                |
                                                v
                                       DEMO FORWARD TEST
                                                |
                      +-------------------------+---------------------+
                      |                         |                     |
                      v                         v                     v
                Insufficient              Safety failure       Operational or
                  samples                    / risk breach      performance failure
                      |                         |                     |
                      v                         v                     v
               INSUFFICIENT_SAMPLE        HALTED/REVIEW          DEMO_FAILED
                      |                         |                     |
                      |                         v                     v
                      |                    RETIREMENT             RETIRED
                      |
                      v
               Continue testing

BACKTEST_RESEARCH_ONLY
          |
          v
   DEMO VALIDATION PASS
          |
          v
     DEMO_VALIDATED
          |
          v
   SEPARATE HUMAN AUTHORIZATION
          |
          v
   LIVE_CANARY_PENDING
          |
          v
   LIMITED LIVE VALIDATION

The state machine must never contain a direct transition from historical backtest success to live execution.

2. CROSS-TASK FINAL GATES
Control | Task 001 | Task 002 | Task 003
Historical candle integrity | Mandatory | Reuses validated source/config | Evidence reference
Commission accounting | Historical model | Exchange reconciliation | Failure trigger
Slippage accounting | Historical model | Recorded execution and estimates | Evidence reference
Funding accounting | Historical model | Applicable demo reconciliation | Failure trigger
100-trade minimum | OOS per strategy-symbol | Forward per strategy-symbol | Required before performance verdict
Execution correctness | Simulated execution | Exchange demo execution | Hard-kill condition
Stop discipline | Simulated stop handling | Actual demo stop confirmation | Hard-kill condition
Risk-engine compliance | Frozen approved risk assumptions | Mandatory operational test | Retirement trigger
Ledger truthfulness | Reproducible simulated ledger | Exchange-to-internal reconciliation | Retirement evidence
Profitability claim | PROHIBITED | Demo-only performance screen | Cannot override previous restriction
Live authorization | Not allowed | Separate review required | Blocks retired versions

3. DELIVERY DEFINITION

The engineering team has completed this validation programme only when:

- Task 001 creates the required historical harness, metrics table, cost model and reproducible evidence bundle.
- Every unresolved historical source is explicitly identified as BLOCKED_SOURCE.
- Each eligible strategy passes the 100-trade out-of-sample research gate before receiving any research verdict.
- Task 002 records a continuous demo proof epoch of at least 30 calendar days and at least 100 closed trades per strategy-symbol combination.
- Execution, stop discipline, risk-engine and ledger conditions all pass.
- The demo performance screen passes.
- Task 003 enforces all retirement conditions, version limits, entry freezes and immutable retirement evidence.
- CI prevents retired or unqualified versions from being promoted.
- The final records contain all five evidence-contract components.

Final non-negotiable rule:

A backtest is historical evidence, not proof of profitability. A successful demo test is evidence of operational and simulated forward-test performance, not proof of live profitability. Only a separately authorized and independently evaluated live validation process can establish how the deployed system performs under actual trading conditions.

No evidence, no PASS. No sample, no verdict. No risk control, no trading.

Implementation note

The most important blockers to resolve before engineering starts are the Binance market type, strategy C/D symbols, missing entry/exit definitions, historical fee/slippage sources and numeric risk limits. Those are not minor implementation details: without them, a technically successful test could still validate the wrong strategy or produce misleading results.

The Binance documentation is available here for the engineering team: Futures candle data, funding-rate history, user commission rate, and Binance Demo Trading.

--- END OF VERBATIM REPLY ---

Notes: the reply was delivered in ChatGPT as a canvas/document ("Writing") titled STRATEX — Strategy Validation and Retirement Task Records; the text above reproduces its full content as shown on the page. The conversation tab (t1) is retained. No further message was sent.