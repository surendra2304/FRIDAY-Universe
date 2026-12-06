# FULL RESEARCH RECORD v2 — Round 17 #1 Stochastic + 200 EMA Pullback (ChatGPT, 2-browser window tab t1, round 4)
Filed: 2026-12-06 ~05:47 IST (main chat, from the lane handoff text). Applies the Gemini round-1 provisional REVISE via the v2 fix spec (strategy-round17-stochastic-fixes-v2-2026-12-06.md): %K/%D periods + smoothing UNRESOLVED_SOURCE (14/3/3 never attributed to the creator); close-vs-EMA, close-only + next-bar-open, 5-bar fractal stop + 2R target all HOUSE_PIN; %K-line crossover REMOVED from baseline unless formally overridden; 80/20 + 30m PROVISIONAL SOURCE_VISUAL; diversity flag FORMAL — promotion BLOCKED; Round 16 comparison matrix present with every R16 cell marked RETRIEVE FROM FILED R16 RECORD (not invented). Verdict: CONDITIONALLY IMPLEMENTABLE. V2 status line: READY FOR FULL-TEXT RE-GATE — NOT READY for source-faithful backtest or universe promotion. V1 performance reuse PROHIBITED. Gemini full-text v2 gate owed (round 7, tab t1).

RESEARCH-BEGIN

ROUND 17 #1 — STOCHASTIC + 200 EMA PULLBACK
FULL RESEARCH RECORD — V2 (CORRECTED)

Source creator: Data Trader
Source video: https://www.youtube.com/watch?v=vLbLZWi_Ypc
Video ID: vLbLZWi_Ypc
Record version: V2 (corrected)
Date: 2026-12-06
Strategy classification: RESEARCH_ONLY
Tier: P1_UNIVERSE
Size: M (3–6h)
Candidate rank: Round 17 #1
V2 purpose: Apply all six-dimensional corrections from the Gemini Round 1 provisional REVISE verdict to the existing V1 research record. This record corrects the provenance of the Stochastic parameters, reclassifies house-defined execution and exit logic, formalises the fractal stop and 2R target, and records the Round 16 diversity overlap as a promotion blocker.
Research scope: Corrected full research record. This is not fresh video research.

1. SOURCE IDENTIFICATION AND RESEARCH SCOPE
1.1 Identified strategy
The candidate is a Stochastic oscillator and 200 EMA pullback strategy.
The V1 research identified the following strategy components:
- A Stochastic oscillator with visually identified 80/20 extreme levels.
- A 200 EMA used in the pullback/trend architecture.
- An oscillator return across the 80/20 extreme-zone boundaries.
- A 30-minute chart timeframe.
- A swing-based initial stop.
- A 2R profit target.
- One entry per setup, without additions.
- Trendline and MACD material treated as separate variants.
V2 retains this strategy identity while correcting unsupported parameter attribution, execution assumptions, and provenance labelling.
1.2 Classification
- task_class: RESEARCH_ONLY
- tier: P1_UNIVERSE
- size: M (3–6h)
- Promotion status: BLOCKED
- Source-faithful backtest status: NOT READY
- V2 research status: READY FOR FULL-TEXT RE-GATE
- V1 performance reuse: PROHIBITED
1.3 Evidence classification vocabulary
- SOURCE: Directly established by the source material
- SOURCE_VISUAL: Identified from a visual element in the original video, without claiming verbal attribution
- SOURCE-LOGIC: Interpretation of the visual/source setup, subject to confirmation
- SOURCE_SCOPE_EXCLUSION: A separate source section intentionally excluded from the baseline
- HOUSE_PIN: An implementation decision adopted for research, not attributed to the creator
- UNRESOLVED: Insufficient evidence to establish the original numerical setting or rule
- CLAIM: A statement or performance representation made by the creator, not independently established
- PROVISIONAL: Earlier research identification awaiting explicit re-gate confirmation
A HOUSE_PIN must never silently become SOURCE.

2. SOURCE PARAMETERS AND STRATEGY INTERPRETATION
2.1 Stochastic oscillator
V1 identified the Stochastic oscillator as the principal momentum indicator. The source evidence currently available does not establish all numerical parameters necessary to reproduce the original implementation. Specifically, the following remain unresolved: numerical %K period; numerical %D period; smoothing configuration.
STOCHASTIC PARAMETER SPECIFICATION — UNRESOLVED — SOURCE: The source does not currently establish the numerical %K period, %D period or smoothing configuration.
This is a deliberate unresolved pin. It is not an invitation to substitute commonly used settings.
Platform default disclaimer: PLATFORM DEFAULT DISCLAIMER: Platform defaults, saved chart templates and community comments are not evidence of the original creator's settings. TradingView's commonly encountered 14/3/3 configuration is NOT SOURCE-VERIFIED. It must never be attributed to Data Trader as the creator's original configuration. Any numerical settings adopted later must be labelled HOUSE_PIN and must receive explicit adoption and sensitivity testing.
2.2 Stochastic extreme levels
80/20 STOCHASTIC EXTREME LEVELS — SOURCE_VISUAL: The V1 research identifies 80 and 20 as visually displayed oscillator levels in the original video, on the chart axis in 00:00–02:00. Status: SOURCE_VISUAL — RE-GATE CONFIRMATION REQUIRED. The two levels are retained provisionally: upper extreme: 80; lower extreme: 20. Their visual provenance is retained. No false claim of a verbal parameter instruction is made.
2.3 Entry event: return inside the extreme zone
STOCHASTIC EXTREME-ZONE RETURN — SOURCE-VISUAL/LOGIC: The entry event is the oscillator returning inside the 80/20 extreme-zone boundaries.
Bullish setup: the oscillator returns inside the lower extreme zone from below 20. Conceptually: previous oscillator value < 20 followed by current oscillator value >= 20.
Bearish setup: the oscillator returns inside the upper extreme zone from above 80. Conceptually: previous oscillator value > 80 followed by current oscillator value <= 80.
These are the source-derived entry interpretations retained from V1, subject to re-verification against the original chart. The entry is not defined as a new %K/%D crossover strategy. No independently invented K/D crossover requirement may be added to the baseline.
2.4 200 EMA
The strategy identity retains the 200 EMA. However, the condition comparing the closing price with the EMA is a house-defined directional filter.
EMA200 DIRECTIONAL FILTER — HOUSE_PIN: The close-versus-EMA200 condition is a house-defined directional filter applied to the source-derived pullback setup.
Implementation: long setups require the signal candle close above EMA200; short setups require the signal candle close below EMA200; equality does not qualify as either direction. The directional relationship is a HOUSE_PIN. It must not be represented as a creator-confirmed verbal instruction. No additional EMA-distance threshold or independently invented percentage tolerance is included.
2.5 Pullback interpretation
The V1 strategy identity describes a 200 EMA pullback architecture. V2 retains that architectural context. The EMA200 directional filter does not itself establish a numerical pullback-distance rule. No additional rule such as a fixed percentage distance from EMA200, an ATR-based EMA distance, a mandatory wick touch, or an exact number of candles spent below or above EMA200 may be silently added as a source rule. Any additional operational definition must be independently labelled HOUSE_PIN and separately validated.

3. NUMBERED PARAMETER PINS — P01–P26
P01 — Strategy identity: Stochastic + 200 EMA Pullback. Classification: SOURCE-IDENTIFIED STRATEGY CONTEXT. V2 status: RETAINED.
P02 — Source identification: Data Trader, video vLbLZWi_Ypc. Classification: SOURCE IDENTIFICATION. V2 status: RETAINED.
P03 — Strategy classification: RESEARCH_ONLY. Classification: HOUSE / RESEARCH GOVERNANCE. V2 status: PINNED.
P04 — Stochastic lower extreme: 20. Classification: SOURCE_VISUAL. V1 identifies the lower oscillator level visually during approximately 00:00–02:00. V2 status: PROVISIONAL SOURCE_VISUAL — RE-GATE CONFIRMATION REQUIRED.
P05 — Stochastic upper extreme: 80. Classification: SOURCE_VISUAL. V1 identifies the upper oscillator level visually during approximately 00:00–02:00. V2 status: PROVISIONAL SOURCE_VISUAL — RE-GATE CONFIRMATION REQUIRED.
P06 — Numerical %K period: UNRESOLVED. Classification: UNRESOLVED. The source does not currently establish the original numerical %K period. Do not substitute 14 by convention. V2 status: UNRESOLVED.
P07 — Numerical %D period: UNRESOLVED. Classification: UNRESOLVED. The source does not currently establish the original numerical %D period. Do not substitute 3 by convention. V2 status: UNRESOLVED.
P08 — Stochastic smoothing: UNRESOLVED. Classification: UNRESOLVED. The original smoothing configuration is not established. Do not assume a 3-period smoothing configuration. V2 status: UNRESOLVED.
P09 — Platform defaults: Platform defaults are not original-source evidence. Classification: HOUSE RESEARCH GOVERNANCE. TradingView defaults, saved templates and community comments cannot establish the creator's original settings. Any future adopted settings must explicitly use the HOUSE_PIN label. V2 status: PINNED.
P10 — 200 EMA: EMA200 indicator context. Classification: SOURCE-IDENTIFIED STRATEGY CONTEXT; directional comparison separately HOUSE_PIN. V2 status: RETAINED.
P11 — Closing-price versus EMA200 condition: Close-versus-EMA200 directional filter. Classification: HOUSE_PIN. Long: Close > EMA200. Short: Close < EMA200. Equality: no directional qualification. V2 status: HOUSE_PIN — CORRECTED PROVENANCE.
P12 — Bullish extreme-zone return: Return inside the lower 20 boundary from below. Classification: SOURCE_VISUAL / SOURCE-LOGIC. The oscillator must return inside the lower extreme zone. The baseline does not require a separate K/D crossover. V2 status: PROVISIONAL SOURCE-LOGIC — RE-VERIFICATION REQUIRED.
P13 — Bearish extreme-zone return: Return inside the upper 80 boundary from above. Classification: SOURCE_VISUAL / SOURCE-LOGIC. The oscillator must return inside the upper extreme zone. The baseline does not require a separate K/D crossover. V2 status: PROVISIONAL SOURCE-LOGIC — RE-VERIFICATION REQUIRED.
P14 — Additional %K-line crossover: REMOVE FROM BASELINE. Classification: HOUSE_PIN — REMOVED UNLESS FORMALLY OVERRIDDEN. An independently added %K-line crossover is not part of the corrected baseline. A future inclusion requires an explicit formal HOUSE override, documented independently from the source. V2 status: REMOVED FROM BASELINE.
P15 — Original timeframe: 30-minute timeframe. Classification: SOURCE_VISUAL. V1 identifies 30m from the chart header. V2 status: PROVISIONAL SOURCE_VISUAL — RE-GATE CONFIRMATION REQUIRED. No alternative timeframe is substituted.
P16 — Signal-candle evaluation: Completed-candle signal determination. Classification: HOUSE_PIN. Indicator calculations use available candle data. Signal determination happens after the signal candle closes. Incomplete candles cannot independently trigger an entry. V2 status: HOUSE_PIN.
P17 — Entry execution timing: Earliest execution is the following candle open. Classification: HOUSE_PIN. A signal candle's closing price is not an assumed execution fill. No same-bar-close entry assumption is permitted. V2 status: HOUSE_PIN.
P18 — Five-bar fractal definition: Five-bar wick fractal. Classification: HOUSE_PIN. A swing-high fractal requires the central candle's wick high to be strictly greater than the wick highs of the two candles on each side. A swing-low fractal requires the central candle's wick low to be strictly lower than the wick lows of the two candles on each side. V2 status: HOUSE_PIN — FORMAL DEFINITION ADOPTED FOR RESEARCH.
P19 — Fractal confirmation delay: Two subsequent completed candles. Classification: HOUSE_PIN. The central candle is not a confirmed fractal until both subsequent candles have closed. A fractal value cannot be accessed before that confirmation point. V2 status: HOUSE_PIN — NON-REPAINTING REQUIREMENT.
P20 — Fractal selection and eligibility: Latest eligible confirmed fractal. Classification: HOUSE_PIN. Strict inequalities are required; equal wick comparisons do not qualify; a tied high or low fails the strict fractal test; select the latest confirmed eligible fractal by time, not the nearest price; fractal eligibility is assessed using information available at signal confirmation; if no eligible confirmed fractal exists, no trade is opened. V2 status: HOUSE_PIN.
P21 — Initial stop placement: Initial stop at the latest eligible confirmed fractal wick. Classification: HOUSE_PIN. Long: initial stop = selected swing-low wick. Short: initial stop = selected swing-high wick. Stop buffer: none. The stop is fixed after entry. V2 status: HOUSE_PIN — AUDIT AND RE-BACKTEST REQUIRED.
P22 — Stop execution: Wick-touch execution. Classification: HOUSE_PIN. The initial stop is triggered by price reaching the stop level, not by requiring a closing candle beyond it. The backtest must account for realistic execution costs and stop fills. Where a candle's available OHLC data cannot establish whether stop or target was reached first, use a conservative resolution. V2 status: HOUSE_PIN — BACKTEST EXECUTION CONTRACT REQUIRED.
P23 — Profit target: 2R. Classification: HOUSE_PIN. Define R = abs(EntryPrice − InitialStopPrice). Long: TP = EntryPrice + 2 × R. Short: TP = EntryPrice − 2 × R. The target uses the original initial-risk distance. The stop is not moved to recalculate R. V2 status: HOUSE_PIN — AUDIT AND RE-BACKTEST REQUIRED.
P24 — One entry, no additions: One entry per setup. Classification: HOUSE_PIN. No position additions, averaging or pyramiding. A fresh position may only be considered after the existing position is closed and another valid setup occurs. V2 status: HOUSE_PIN.
P25 — Excluded strategy variants: Trendline material, 05:12–06:50, and MACD material, 06:53–08:54. Classification: SOURCE_SCOPE_EXCLUSION. Trendline and MACD material are not part of the Round 17 #1 baseline. They must not be mixed into the Stochastic + 200 EMA implementation. V2 status: EXCLUDED.
P26 — Architectural diversity: ARCHITECTURAL DIVERSITY — PROVISIONAL OVERLAP FLAG. Round 17 #1 uses a Stochastic oscillator within a 200 EMA pullback architecture. Gemini's preliminary assessment is that this is materially the Round 16 winner's architecture with only the oscillator swapped. No verified architectural divergence is presently established. V2 ruling: RESEARCH_ONLY — DIVERSITY_REVIEW_REQUIRED — PROMOTION_BLOCKED. V2 status: UNRESOLVED — FORMAL DIVERSITY REVIEW REQUIRED.

4. EXIT ARCHITECTURE AND RISK MANAGEMENT
4.1 Initial stop
The initial stop is based on a confirmed five-bar wick fractal. The fractal definition is strictly mechanical. For a swing high at candle i: High[i] > High[i−1], High[i] > High[i−2], High[i] > High[i+1], High[i] > High[i+2]. For a swing low at candle i: Low[i] < Low[i−1], Low[i] < Low[i−2], Low[i] < Low[i+1], Low[i] < Low[i+2]. The central candle cannot be used as a confirmed stop reference until the two right-hand candles have closed. This is critical for non-repainting implementation.
Fractal selection: the system selects the latest eligible confirmed fractal. It does not select the closest fractal by price. Equal wick comparisons fail the strict fractal test. If no eligible confirmed fractal is available, the setup is rejected.
Stop placement: long position — stop = confirmed swing-low wick; short position — stop = confirmed swing-high wick. There is no additional stop buffer. The stop remains fixed after entry.
4.2 Take-profit
The target is 2R. R = |Entry − Initial Stop|. Long: target = entry + 2R. Short: target = entry − 2R. The original risk distance is retained throughout the trade. There is no target recalculation after the initial entry.
4.3 Stop and target execution assumptions
The corrected baseline uses wick-touch execution for the initial stop and take-profit. A stop is not permitted to wait for a candle close after the stop level has been reached. When both stop and target are touched within the same candle and the available data cannot establish which was reached first, use a conservative resolution. Actual results must include realistic fees, slippage and execution assumptions.
4.4 V1 exit performance
V1 performance figures are not carried into V2. The revised stop definition introduces a confirmation delay and potentially changes the entry eligibility. Consequently, historical performance from the previous implementation is not evidence for the corrected implementation. A new backtest is mandatory.

5. ARCHITECTURAL DIVERSITY — FORMAL REVIEW REQUIRED
5.1 Diversity flag
ARCHITECTURAL DIVERSITY — PROVISIONAL OVERLAP FLAG: Round 17 #1 uses a Stochastic oscillator within a 200 EMA pullback architecture. Gemini's preliminary assessment is that this is materially the Round 16 winner's architecture with only the oscillator swapped. No verified architectural divergence is presently established. Promotion is blocked pending a formal diversity review. Current ruling: RESEARCH_ONLY — DIVERSITY_REVIEW_REQUIRED — PROMOTION_BLOCKED. Changing the oscillator alone does not establish an independently differentiated strategy architecture.
5.2 Required Round 16 comparison
The actual filed Round 16 winner specification must be retrieved. No substitute architecture, remembered parameter or assumed strategy description is acceptable. The following matrix is mandatory:
- Regime filter: Round 16 winner — RETRIEVE FROM FILED R16 RECORD; Round 17 #1 — 200 EMA directional filter — HOUSE_PIN; review requirement — compare regime eligibility.
- Trend determination: Round 16 winner — RETRIEVE FROM FILED R16 RECORD; Round 17 #1 — EMA200 directional filter — HOUSE_PIN; review requirement — compare how trend direction is established.
- Pullback definition: Round 16 winner — RETRIEVE FROM FILED R16 RECORD; Round 17 #1 — source-derived pullback context; operational details retained from V1 without new assumptions; review requirement — compare pullback construction.
- Entry trigger: Round 16 winner — RETRIEVE FROM FILED R16 RECORD; Round 17 #1 — Stochastic return inside 20/80 zones; review requirement — determine whether the trigger is materially different.
- Confirmation mechanism: Round 16 winner — RETRIEVE FROM FILED R16 RECORD; Round 17 #1 — Stochastic extreme-zone return; no K/D crossover in baseline; review requirement — compare confirmation dependency.
- Exit architecture: Round 16 winner — RETRIEVE FROM FILED R16 RECORD; Round 17 #1 — confirmed five-bar fractal stop and 2R target — HOUSE_PIN; review requirement — compare trade lifecycle.
- Position management: Round 16 winner — RETRIEVE FROM FILED R16 RECORD; Round 17 #1 — one entry, no additions — HOUSE_PIN; review requirement — compare exposure management.
- Timeframe: Round 16 winner — RETRIEVE FROM FILED R16 RECORD; Round 17 #1 — 30m — provisional SOURCE_VISUAL; review requirement — compare temporal architecture.
- Indicator dependency: Round 16 winner — RETRIEVE FROM FILED R16 RECORD; Round 17 #1 — Stochastic + EMA200; review requirement — determine whether dependency structure is materially distinct.
Round 16 retrieval requirement: every Round 16 cell must be populated directly from the actual filed specification before a formal diversity decision is made. No Round 16 field is inferred in this V2 record.
5.3 Quantitative overlap protocol
The diversity test must use: identical market data; identical date ranges; identical instrument universe; identical execution costs; identical position-sizing methodology; non-repainting signals; completed-bar execution; consistent treatment of inactive periods. The two strategies must be tested under equivalent conditions.
Test A — Signal correlation: calculate the correlation between the Round 16 and Round 17 signal series. Requirements: include all eligible instrument/time observations; include periods when neither strategy has a signal; retain the inactive periods as zero observations; separate long and short directional signals; do not calculate correlation only on selected active trades. Report the full-period signal correlation and direction-specific results.
Test B — Return correlation: calculate per-bar or per-period strategy returns using identical accounting conventions. Include: active periods; inactive periods; fees; slippage; funding where applicable; the same exposure and capital-accounting methodology. Report return correlation without dropping zero-return inactive observations.
Test C — Trade-overlap percentage: identify trades that overlap in instrument, direction, and entry/exit interval. Report: number of Round 16 trades; number of Round 17 trades; number of overlapping trade intervals; percentage overlap using an explicitly documented denominator. Do not change the denominator between reports.
Test D — Simultaneous exposure: measure the proportion of eligible instrument/time observations in which both strategies have simultaneous exposure. Report: same-direction simultaneous exposure; opposite-direction simultaneous exposure; exposure by instrument; total simultaneous exposure.
Test E — Directional agreement: compare the direction of signals on shared active observations. Report: same-direction signals; opposite-direction signals; Round 16-only signals; Round 17-only signals. Do not remove periods in which only one strategy generates a signal.
Test F — Drawdown-period overlap: compare the dated drawdown periods of both implementations. Report: common drawdown intervals; separate drawdown intervals; overlap duration; instrument-level concentration; recovery-period relationships.
Test G — Performance under identical regimes: partition both strategy results using an independently specified market-regime classification. Compare: trend conditions; range conditions; volatility expansion; volatility contraction; other regimes only where their classification is formally documented. The regime definition must not be adjusted after observing the strategy results merely to demonstrate diversity.
5.4 Diversity acceptance decision
NO NUMERIC THRESHOLD HAS BEEN SUPPLIED. The research must not invent one. Before interpreting the overlap results, the owner/gate must explicitly: (1) define the acceptable quantitative overlap threshold; or (2) approve a documented qualitative architectural-divergence case. The decision must record its rationale and supporting evidence. Until that decision is made and the required comparison is completed: PROMOTION_BLOCKED. The Stochastic candidate may remain in research, but oscillator substitution alone is insufficient evidence of architectural independence.

6. CORRECTED CODEABLE V2 SPECIFICATION
6.1 Core architecture
The V2 baseline consists of: (1) the source-derived 200 EMA pullback context; (2) a house-defined EMA200 directional filter; (3) Stochastic oscillator extreme-zone return; (4) completed-candle signal determination; (5) next-candle-open execution; (6) confirmed five-bar fractal initial stop; (7) fixed 2R target; (8) one entry per setup without additions. The implementation must preserve the distinction between source-derived rules and house-defined execution rules.
6.2 Required configuration
- Strategy: Stochastic + 200 EMA Pullback — SOURCE IDENTIFICATION
- Timeframe: 30m — SOURCE_VISUAL — RE-GATE REQUIRED
- EMA length: 200 — SOURCE-IDENTIFIED CONTEXT
- EMA directional comparison: close versus EMA200 — HOUSE_PIN
- Stochastic upper level: 80 — SOURCE_VISUAL — RE-GATE REQUIRED
- Stochastic lower level: 20 — SOURCE_VISUAL — RE-GATE REQUIRED
- %K period: UNRESOLVED — UNRESOLVED
- %D period: UNRESOLVED — UNRESOLVED
- Smoothing: UNRESOLVED — UNRESOLVED
- Additional K/D crossover: removed — HOUSE_PIN
- Signal evaluation: completed candle — HOUSE_PIN
- Execution: following candle open — HOUSE_PIN
- Initial stop: latest eligible confirmed five-bar fractal wick — HOUSE_PIN
- Stop buffer: none — HOUSE_PIN
- Stop modification: fixed after entry — HOUSE_PIN
- Target: 2R — HOUSE_PIN
- Adds: none — HOUSE_PIN
- Pyramiding: disabled — HOUSE_PIN
6.3 Long-entry specification
A long setup must satisfy: Condition 1 — EMA directional filter: Close[t] > EMA200[t] (HOUSE_PIN). Condition 2 — source-derived pullback context: the setup must retain the source-derived pullback architecture; no newly invented numerical EMA-distance requirement is added. Condition 3 — bullish Stochastic return: StochPrevious < 20 and StochCurrent >= 20. The exact oscillator line used for this event must be tied to the formally adopted implementation configuration. The baseline does not independently require a %K/%D crossover. Condition 4 — signal completion: all conditions are evaluated after the signal candle closes. Condition 5 — eligible stop: a latest eligible confirmed swing-low fractal must exist; its two right-hand confirmation candles must already have closed. Condition 6 — entry: submit the long entry at the earliest available execution point following the signal candle, nominally at the next candle open. EntryPrice > InitialStopPrice must hold; otherwise reject the trade.
6.4 Short-entry specification
A short setup must satisfy: Condition 1 — EMA directional filter: Close[t] < EMA200[t] (HOUSE_PIN). Condition 2 — source-derived pullback context: retain the source-derived pullback architecture; no additional unsupported numerical proximity filter is introduced. Condition 3 — bearish Stochastic return: StochPrevious > 80 and StochCurrent <= 80. The exact oscillator line used must be established by the adopted configuration. No separate K/D crossover is required. Condition 4 — signal completion: all conditions are evaluated after the signal candle closes. Condition 5 — eligible stop: a latest eligible confirmed swing-high fractal must exist, with the two right-hand confirmation candles already closed. Condition 6 — entry: submit the short entry following the signal candle, nominally at the next candle open. EntryPrice < InitialStopPrice must hold; otherwise reject the trade.
6.5 Fractal implementation pseudocode
def is_confirmed_swing_high(high, i): return (high[i] > high[i−1] and high[i] > high[i−2] and high[i] > high[i+1] and high[i] > high[i+2]) — with the mirror definition for swing lows using Low. The functions above define the fractal shape, not its confirmation availability. A candidate at index i must not become available until index i+2 has closed.
Selection: def latest_confirmed_fractal(fractals, signal_index): eligible = [f for f in fractals if f is confirmed by signal_index]; return the latest eligible fractal by time, or none. For a long, use the selected swing-low wick. For a short, use the selected swing-high wick. No eligible confirmed fractal means no trade.
6.6 Risk and target calculation
For a long: R = abs(entry_price − initial_stop_price); if R <= 0: reject_trade(); take_profit = entry_price + 2 × R.
For a short: R = abs(entry_price − initial_stop_price); if R <= 0: reject_trade(); take_profit = entry_price − 2 × R.
The actual executed entry fill is used for R. The initial stop is not moved or reselected after entry. The target always uses the original risk distance.
6.7 Execution timing contract
The corrected timing contract is mandatory: (1) indicator calculations use information available from the relevant candle data; (2) a signal is determined only after its candle has closed; (3) incomplete candles cannot generate confirmed entries; (4) the earliest permitted entry is the following candle open; (5) no future-bar information may be used; (6) the signal candle close must never be assumed to be the execution fill; (7) fractal values are unavailable before their two-right-bar confirmation; (8) historical executions must follow the same timing contract used in forward testing.
Mandatory code audit — inspect for: future-bar access; forward shifts; unconfirmed or incomplete candles; fractal values accessed before their confirmation; same-bar entry assumptions; historical fills that differ from next-bar-open execution; repainting or revised signals; indicator values that change after a signal was supposedly confirmed. A passing audit must establish that historical signals and forward signals obey the same causal information boundary.
6.8 Backtest rerun requirements
The V2 backtest must be rerun after the corrections. Minimum requirements: confirmed non-repainting five-bar fractals; two-right-bar confirmation delay; completed-candle signal determination; next-bar-open execution; exact initial stop placement; exact original-risk 2R target; fixed stop after entry; wick-touch execution assumptions; conservative resolution of ambiguous same-candle stop/target events; realistic trading costs; appropriate instrument-specific execution conditions; formally documented Stochastic configuration. A source-faithful reproduction backtest cannot proceed until the original %K/%D configuration and smoothing are resolved. Alternatively, a separate HOUSE experiment may proceed under explicitly adopted parameter values and a sensitivity sweep. V1 performance results are not reusable as V2 validation evidence.

7. PERFORMANCE CLAIMS AND HONEST RESEARCH VERDICT
7.1 Performance-claim handling
Any performance representation made by the creator must be recorded as a CLAIM. A creator's performance statement is not independent verification of strategy profitability.
- CLAIM-01: creator's performance representations concerning the strategy — CLAIM — requires exact quotation and timestamp verification before numerical reuse.
- CLAIM-02: any performance results from the V1 implementation — SUPERSEDED V1 RESULTS — not transferable to V2.
- CLAIM-03: any anticipated V2 profitability or win rate — NOT ESTABLISHED — requires corrected independent testing.
No numerical performance claim is promoted to a verified fact in this record. No profitability promise is made.
7.2 Is V2 implementable?
CONDITIONALLY IMPLEMENTABLE. The source-derived entry architecture has sufficient structure for a research implementation, subject to the unresolved parameters. The house-defined EMA filter, execution contract, fractal stop and 2R target provide a deterministic implementation. However, the unresolved %K/%D configuration and smoothing mean that there is not yet a fully specified source-faithful implementation. Two permitted paths exist.
Path A — Original-source parameter recovery: recover the original numerical %K period, %D period and smoothing configuration from reliable primary-source evidence. Once recovered: record the evidence and timestamps; update the unresolved parameter register; re-gate the corrections; run the corrected backtest.
Path B — Explicit house-parameter experiment: adopt numerical settings explicitly as HOUSE_PIN. Requirements: record each adopted value; obtain explicit adoption approval; document the sensitivity-testing range and methodology; run a parameter sensitivity sweep; keep results separate from source-reproduction claims; do not attribute the adopted settings to Data Trader. TradingView's 14/3/3 default is not automatically authorized as the original creator's setting. Neither path removes the architectural diversity requirement.
7.3 Promotion decision
PROMOTION BLOCKED. The preliminary overlap assessment with the Round 16 winner remains unresolved. A formal comparison using the actual Round 16 filed specification is required. Until the diversity gate is satisfied, Round 17 #1 cannot be promoted into the universe as an independent strategy. Honest verdict: CONDITIONALLY IMPLEMENTABLE — RESEARCH_ONLY — DIVERSITY_REVIEW_REQUIRED — PROMOTION_BLOCKED.

8. V2 ACCEPTANCE CRITERIA AND CROSS-CHECK COMPLIANCE
AC-01 80/20 levels — original visual chart confirms both levels — PENDING RE-GATE — original chart evidence showing both levels.
AC-02 %K/%D periods and smoothing — recovered from source or segregated as house parameters — OPEN / UNRESOLVED — source recovery or approved HOUSE_PIN configuration plus sensitivity testing.
AC-03 close-versus-EMA condition correctly classified HOUSE_PIN — PASS — CORRECTED — explicit HOUSE_PIN provenance.
AC-04 entry is return across 80/20 boundary, not K/D crossover — PASS — CORRECTED BASELINE — corrected bullish and bearish entry definitions.
AC-05 %K-line crossover formally documented as house override or removed — PASS — REMOVED FROM BASELINE — baseline specification showing no independent crossover requirement.
AC-06 execution timing — completed-bar signal, next-bar-open execution, no lookahead — SPECIFIED / AUDIT PENDING — code audit and execution-consistency evidence.
AC-07 fractal stop and 2R target — formal house definition, non-repainting implementation, corrected backtest — SPECIFIED / RE-BACKTEST PENDING — fractal audit, timing evidence and fresh backtest.
AC-08 timeframe — original chart header confirms 30m — PENDING RE-GATE — original chart header evidence.
AC-09 variants excluded — trendline and MACD sections remain outside baseline — PASS — explicit scope exclusions with timestamps.
AC-10 one entry per setup, no adds/pyramiding — PASS — HOUSE_PIN — position-management specification.
AC-11 diversity — documented architecture review and acceptable quantitative overlap, or promotion remains blocked — BLOCKED — actual R16 specification, quantitative comparison and owner/gate ruling.
8.1 Governing task metadata: task_class research_only — PASS; tier P1_UNIVERSE — PASS; sizing M (3–6h) — PASS; research scope Round 17 #1 only — PASS; strategy identity Stochastic + 200 EMA Pullback — PASS; promotion BLOCKED — PASS; source-faithful backtest NOT READY — PASS.
8.2 Source-provenance compliance: %K/%D periods incorrectly assumed — explicitly UNRESOLVED — CORRECTED; smoothing incorrectly assumed — explicitly UNRESOLVED — CORRECTED; TradingView defaults potentially attributed to creator — platform default disclaimer added — CORRECTED; close-versus-EMA200 treated as source rule — explicit HOUSE_PIN — CORRECTED; entry interpretation mixed with K/D crossover — return-inside-80/20 rule retained; separate crossover removed — CORRECTED; close-only and next-open timing not sufficiently qualified — full timing contract added — CORRECTED; fractal stop not adequately formalized — strict five-bar definition and two-right-bar confirmation added — CORRECTED; stop and target not sufficiently audited — exact fractal stop and original-risk 2R definition added — CORRECTED; Round 16 diversity overlap insufficiently resolved — formal architecture comparison and quantitative protocol added — CORRECTED AS REQUIREMENT; REVIEW STILL OPEN; visual timeframe and levels over-confirmed — SOURCE_VISUAL / RE-GATE confirmation required — CORRECTED; promotion status insufficiently restrictive — DIVERSITY_REVIEW_REQUIRED / PROMOTION_BLOCKED — CORRECTED.
8.3 Eight-field acceptance evidence requirement: for any associated executable task's acceptance criterion, all eight required fields must be present: id; statement; evidence type; live proof route; pass threshold; failure action; owner; re-probe window. The AC-01–AC-11 table in this research record defines the research acceptance requirements and current status. No unsupported completion claim is made about a task-file implementation.

9. REUSE AND IMPLEMENTATION BOUNDARIES
- 80/20 extreme levels: conditional reuse — SOURCE_VISUAL re-gate confirmation.
- Stochastic %K/%D periods: no source-faithful reuse yet — recover original or adopt approved HOUSE_PIN parameters.
- Stochastic smoothing: no source-faithful reuse yet — recover original or adopt approved HOUSE_PIN parameters.
- 200 EMA indicator context: conditional reuse — preserve source/house provenance distinction.
- Close-versus-EMA200 directional filter: HOUSE_PIN reuse only — retain explicit directional-filter label.
- Return inside extreme-zone entry: conditional reuse — re-verify 80/20 visual and logic evidence.
- Independent K/D crossover: not in baseline — formal house override required.
- Completed-candle execution: HOUSE_PIN — preserve timing contract.
- Next-bar-open execution: HOUSE_PIN — no signal-close assumed fills.
- Five-bar fractal stop: HOUSE_PIN — confirmed non-repainting implementation.
- Two-right-bar fractal delay: HOUSE_PIN — mandatory.
- 2R target: HOUSE_PIN — original entry-to-stop risk distance.
- One-entry management: HOUSE_PIN — no adds or pyramiding.
- Trendline variant: do not reuse in this candidate — SOURCE_SCOPE_EXCLUSION.
- MACD variant: do not reuse in this candidate — SOURCE_SCOPE_EXCLUSION.
- V1 performance results: prohibited — V2 requires fresh backtest.
- Round 16 diversity conclusions: not yet reusable — actual filed R16 specification and review required.
9.1 Cross-candidate research rule: a shared oscillator or common EMA indicator is not sufficient evidence of architectural independence. Round 17 #1 must not be treated as a distinct universe candidate merely because its indicator dependency differs. The full strategy architecture, signal behaviour and trade-level outcomes determine the diversity assessment.

10. LIMITATIONS, OPEN ITEMS AND REQUIRED NEXT EVIDENCE
10.1 Unresolved-source register
- %K period: UNRESOLVED — Path A source recovery or Path B HOUSE_PIN adoption.
- %D period: UNRESOLVED — Path A source recovery or Path B HOUSE_PIN adoption.
- Smoothing: UNRESOLVED — Path A source recovery or Path B HOUSE_PIN adoption.
- 80/20 levels: PROVISIONAL SOURCE_VISUAL — original visual re-gate.
- 30-minute timeframe: PROVISIONAL SOURCE_VISUAL — chart-header re-gate.
- Close-versus-EMA200: HOUSE_PIN — retain as house-defined directional filter.
- %K/%D crossover: HOUSE_PIN / REMOVED UNLESS OVERRIDDEN — remain excluded unless formally authorized.
- Close-only signal: HOUSE_PIN — complete timing audit.
- Next-bar-open execution: HOUSE_PIN — confirm actual historical execution model.
- Five-bar fractals: HOUSE_PIN — verify strict and non-repainting implementation.
- Two-right-bar confirmation: HOUSE_PIN — confirm availability boundary in code.
- Stop placement: HOUSE_PIN — verify exact selected wick and no buffer.
- 2R target: HOUSE_PIN — verify original-risk calculation.
- One entry, no adds: HOUSE_PIN — verify position-management code.
- Architectural diversity: UNRESOLVED — actual R16 comparison and owner/gate decision.
10.2 Reproducibility limitations
Without numerical Stochastic settings, a unique oscillator sequence cannot be reproduced. Without a confirmed original chart header, the 30m timeframe remains provisional visual evidence. Without a formal diversity review, architectural independence cannot be claimed. Without a corrected backtest, V1 performance cannot validate V2. These limitations are preserved rather than filled through convention.
10.3 Mandatory next evidence
The remaining work is: (1) recover original Stochastic settings or formally adopt HOUSE_PIN values with explicit approval and sensitivity testing; (2) re-gate the 80/20 chart levels and 30-minute chart header; (3) complete code-level execution and fractal audits; (4) run a fresh V2 backtest with realistic execution costs; (5) retrieve the actual filed Round 16 winner specification; (6) complete all architectural and pre-registered trade-level diversity tests; (7) obtain an explicit owner/gate decision on acceptable overlap or qualitative divergence; (8) re-gate the full research record before any promotion decision. No promotion is implied by completing the source corrections alone.

11. FINAL V2 RESEARCH DECISION
Candidate: Round 17 #1 — Stochastic + 200 EMA Pullback. Version: V2 (corrected). Classification: RESEARCH_ONLY. Tier: P1_UNIVERSE. Size: M (3–6h).
Corrections applied: %K/%D periods and smoothing explicitly unresolved; platform-default disclaimer added; close-versus-EMA200 correctly classified as HOUSE_PIN; return-inside-80/20 retained as SOURCE_VISUAL/SOURCE-LOGIC; independently invented K/D crossover removed from the baseline; completed-candle and next-bar-open timing contract established; five-bar fractal formally defined using strict wick comparisons; two-right-bar confirmation delay made mandatory; latest eligible confirmed fractal selection established; no-eligible-fractal behaviour defined as no trade; zero stop buffer and fixed-stop behaviour pinned; original-risk 2R target formally defined; wick-touch execution requirement documented; V2 corrected backtest mandated; V1 results prohibited from reuse; architectural diversity overlap explicitly flagged; actual Round 16 architecture comparison required; pre-registered trade-level comparison tests documented; no numerical diversity acceptance threshold invented; visual provenance and source limitations retained; eleven acceptance criteria updated.
Final ruling: CONDITIONALLY IMPLEMENTABLE. The corrected research architecture is sufficiently defined for controlled research development, provided the unresolved parameters are handled through Path A or Path B. It is not ready for a source-faithful backtest. It is not ready for universe promotion. The Round 16 diversity issue remains a separate blocking gate.
V2 STATUS: READY FOR FULL-TEXT RE-GATE — NOT READY for source-faithful backtest or universe promotion (unresolved %K/%D parameters and blocked diversity review).

RESEARCH-END
