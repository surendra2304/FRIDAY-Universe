# Stochastic Path B — Tests A–G Reconciliation (v2 §5.3 Governing)
Filed: 2026-12-06 · Source: ChatGPT window, round 6, tab t2 (re-post, complete)
Store: ~/workspace/agents/d3d1b97d-a7e3-44b3-b33c-9541b63e0e3c/subagent-output/2ad75ff2-d22f-4f84-a5ef-1d3a5384c3aa-result-fc14408f0b0c.txt
Note: All seven v2 Tests A–G retained, none dropped, none deprecated. Tests D (Simultaneous exposure) and E (Directional agreement) restored in full. Instrument-level and time-period comparisons are sub-analyses under Tests C and G, not standalone tests. Closes the Gemini round-8 Path B gate defect; promotion stays BLOCKED pending the owner/gate diversity threshold or a documented qualitative divergence case.

RECONCILE-BEGIN
SECTION 5 — STRATEGY DIVERSITY VALIDATION
Reconciled Stochastic Path B Tests A–G
Governing specification: Round 17 #1 — Stochastic + 200 EMA Pullback Research v2, §5.3.
Reconciliation target: Stochastic Path B House-Parameter Experiment Design, §5.
Reconciliation decision: Round 17 #1 Research v2 §5.3 is the governing test specification. All seven governing tests A–G are retained in their original ordering and lettering. The previous design's instrument-level and chronological time-period comparisons are retained as mandatory sub-analyses under the appropriate governing tests. The previously omitted Tests D (Simultaneous exposure) and E (Directional agreement) are restored in full.
Final test count: 7.
Seven governing tests retained.
Zero governing tests deprecated.
Zero new standalone tests.
Instrument-level comparison incorporated under Test C §5.4.3 and Test G §5.4.7.
Chronological time-period comparison incorporated under Test G §5.4.7.
Final diversity decision retained as a separate owner/gate acceptance requirement under §5.5.
5.1 Test mapping and reconciliation
The following table maps every test from the previous Path B design to the governing Round 17 v2 framework.
Previous Path B design | Governing v2 §5.3 test | Reconciliation and destination
Design Test A — Signal correlation | Test A — Signal correlation | Direct mapping; retained as Test A, §5.4.1
Design Test B — Trade-overlap percentage | Test C — Trade overlap | Direct mapping; retained as Test C, §5.4.3
Design Test C — Return correlation | Test B — Return correlation | Direct mapping; reordered to governing v2 Test B, §5.4.2
Design Test D — Drawdown-period overlap | Test F — Drawdown-period overlap | Direct mapping; retained as Test F, §5.4.6
Design Test E — Instrument-level comparison | No separate v2 test | Folded into the instrument-level breakdown under Test C §5.4.3 and Test G §5.4.7
Design Test F — Time-period comparison | No separate v2 test | Folded into Test G §5.4.7 as chronological-period analysis
Design Test G — Final diversity decision | Owner/gate decision | Preserved as mandatory final acceptance requirement under §5.5
5.1.1 Governing v2 tests restored
The previous Path B design omitted two tests that are explicitly present in Round 17 #1 Research v2 §5.3.
Both are restored as independent, mandatory tests.
Governing v2 test | Name | Reconciliation decision
Test D | Simultaneous exposure | RESTORED — §5.4.4
Test E | Directional agreement | RESTORED — §5.4.5
Test D — Simultaneous exposure
Trade overlap and simultaneous exposure measure different things.
Trade overlap identifies matching executed trades according to instrument, direction and entry/exit interval.
Simultaneous exposure identifies concurrent open-position exposure, including cases in which both strategies hold positions at the same time but their trades do not qualify as matching trades under Test C.
It is therefore not valid to replace simultaneous exposure with trade-overlap percentage.
Test E — Directional agreement
Signal correlation and directional agreement also measure different things.
Signal correlation measures the statistical relationship between complete encoded signal series.
Directional agreement measures whether the two strategies actually produce matching LONG or SHORT signals when both produce non-neutral directional signals.
A correlation coefficient cannot replace a direct directional-agreement calculation.
Both tests provide distinct information necessary to evaluate whether combining the strategies would increase or reduce portfolio concentration.
5.1.2 Instrument-level comparison retained
The previous design's standalone instrument-level comparison is retained as a required reporting dimension.
The BTCUSDT, ETHUSDT and SOLUSDT comparison is incorporated into:
Test C §5.4.3 — instrument-level trade-overlap analysis.
Test G §5.4.7 — instrument-level regime-performance analysis.
The individual results must remain separately identifiable. An aggregate result must not conceal a high-overlap instrument or a strategy whose apparent diversity comes from one exceptional instrument.
5.1.3 Chronological time-period comparison retained
The previous design's standalone time-period comparison is retained under Test G §5.4.7.
It is included alongside the regime-performance analysis.
Both strategies must be evaluated across identical, predefined chronological periods. Period boundaries must be established before comparative outcomes are examined.
The comparison must not select favorable periods retrospectively.
5.1.4 Final diversity decision retained
The previous design's Test G is not discarded.
Its owner/gate decision requirement is preserved under §5.5.
The owner/gate must define the acceptable overlap threshold in advance or explicitly approve a documented qualitative divergence case.
Neither the completion of statistical tests nor a favorable result on an individual test automatically authorizes promotion.
5.1.5 Deprecation register
Governing v2 test | Status
A — Signal correlation | RETAINED
B — Return correlation | RETAINED
C — Trade overlap | RETAINED
D — Simultaneous exposure | RESTORED
E — Directional agreement | RESTORED
F — Drawdown-period overlap | RETAINED
G — Regime performance | RETAINED
Deprecated governing tests: NONE.
No coordinator-approved rationale exists for removing any of the seven governing tests. Accordingly, no test is deprecated in this reconciliation.
5.2 Shared comparison methodology
5.2.1 Strategies under comparison
The comparison evaluates:
Path B: Stochastic + 200 EMA Pullback, using its frozen house-parameter configuration.
Benchmark: The Round 16 winner, using its established research configuration.
The comparison must not alter either strategy's entry, exit or indicator rules to artificially increase or decrease measured divergence.
Each strategy's identity, version, parameters and configuration must be recorded in the evidence package.
5.2.2 Common instruments
The comparison must include:
BTCUSDT
ETHUSDT
SOLUSDT
Both strategies must use the same underlying market-data snapshots, candle timestamps, date ranges and eligible trading intervals.
The comparison must use the intersection of available data for both strategies.
Missing observations, unavailable history and differences in market-data coverage must be reported.
Neither strategy may receive a longer or more favorable evaluation period.
5.2.3 Common evaluation requirements
Both strategies must be evaluated using:
Identical instrument/date-range intersections.
Identical candle timestamps and bar boundaries.
Consistent timestamp and timezone handling.
Consistent price and return conventions.
Identical execution-cost assumptions.
Identical treatment of fees and slippage.
Applicable funding costs.
Consistent mark-to-market and equity-curve calculations.
No lookahead or future-data leakage.
No selective omission of inactive trading periods.
Signal generation, executed trades, open positions and equity returns must be maintained as separate datasets.
An unexecuted signal must not be incorrectly classified as an executed trade or open position.
Signals rejected by an execution or risk filter must retain their original signal classification and separately record the rejection reason.
5.2.4 Common timestamp alignment
All comparisons must use a common timestamp convention.
For each eligible instrument and bar:
Both strategies must be evaluated using the same bar boundaries.
Signal timestamps must represent when the signal became available.
Position snapshots must represent actual exposure during the defined bar interval.
Trade entries and exits must use their actual execution timestamps.
Equity returns must use consistent mark-to-market boundaries.
Future information must not influence an earlier signal, position or return observation.
Where timestamps cannot be matched, affected observations must be excluded from the common comparison and the exclusion count disclosed.
5.2.5 Instrument-level reporting
The following instruments must remain individually identifiable throughout the applicable comparisons:
Instrument | Required
BTCUSDT | Separate Path B and Round 16 results
ETHUSDT | Separate Path B and Round 16 results
SOLUSDT | Separate Path B and Round 16 results
Aggregate statistics may supplement individual results but must not replace them.
5.2.6 Regime and chronological-period reporting
All predefined market regimes must be applied consistently to both strategies.
The regime classifier must be causal and must not use future price information.
Chronological evaluation periods must be:
Identical for both strategies.
Established before reviewing comparative outcomes.
Non-overlapping.
Explicitly identified by start and end timestamps.
Supported by the common eligible market-data coverage.
Test G §5.4.7 combines instrument, regime and chronological-period analysis.
5.2.7 Statistical reporting
Every reported percentage, correlation and comparative metric must include:
Calculation method.
Observation count.
Numerator and denominator where applicable.
Instrument.
Evaluation period.
Missing-data treatment.
Undefined or insufficient-sample status where applicable.
Undefined metrics must not be converted into zero.
A zero correlation resulting from a constant series must not be interpreted as evidence of independence.
Low trade overlap must not independently establish portfolio diversity.
5.3 Governing test sequence
The governing Round 17 #1 Research v2 §5.3 ordering is preserved exactly.
Test | Governing name | Primary purpose
A | Signal correlation | Compare strategy-generated directional signal series
B | Return correlation | Compare per-bar return behavior, including inactive periods
C | Trade overlap | Compare overlapping executed trade intervals
D | Simultaneous exposure | Compare concurrent open-position exposure
E | Directional agreement | Compare matching and conflicting non-neutral directional signals
F | Drawdown-period overlap | Compare dated equity drawdown intervals
G | Regime performance | Compare strategy performance across market regimes, instruments and chronological periods
The seven tests are independent analyses. Their findings must be evaluated together.
5.4 Individual diversity tests
5.4.1 Test A — Signal correlation
Purpose
Measure how closely the Path B signal series follows the Round 16 winner's signal series.
The objective is to quantify the statistical relationship between the directional states generated by both strategies.
Inputs
For both strategies, collect:
Instrument identifier.
Bar timestamp.
Signal-availability timestamp.
Directional signal.
Signal-generation status.
Risk/execution rejection status, if applicable.
Common eligible evaluation date range.
Required directional encoding:
Signal | Encoded value
LONG | +1
FLAT / NO SIGNAL | 0
SHORT | −1
The same encoding must be used for both strategies.
Method
Generate timestamp-aligned, per-bar signal series for both strategies using identical underlying market data.
For each instrument and common bar, encode the strategy's directional state.
Calculate the Pearson correlation coefficient between the two aligned signal series.
All eligible bars must be included, including those on which either strategy is inactive.
The signal must be timestamped according to when it became available, not according to a future execution or confirmation event.
A signal rejected by an execution or risk filter remains part of the signal series, provided it was genuinely generated by the strategy.
Where a signal is not generated, represent the strategy's state as FLAT / NO SIGNAL rather than silently deleting the observation.
Calculate the correlation separately for each instrument.
Where sufficient observations exist, calculate supplementary correlation values across predefined chronological periods.
The calculation must use the same observations for both strategies.
Outputs
For each of BTCUSDT, ETHUSDT and SOLUSDT, report:
Path B signal frequency.
Round 16 winner signal frequency.
LONG signal proportion.
SHORT signal proportion.
FLAT / NO SIGNAL proportion.
Signal correlation coefficient.
Number of aligned observations.
Missing-data count.
Constant-series status, if applicable.
Correlation availability/status.
Also provide an overall result using the declared aggregation method.
Instrument-level results must remain independently visible.
Where predefined chronological-period calculations are possible, include period-stratified signal correlation as a supplementary output.
Interpretation
High positive correlation suggests that both strategies tend to generate similar directional states.
Low correlation or negative correlation may indicate different signal behavior.
Neither result alone establishes portfolio independence.
A zero or undefined correlation caused by a constant signal series must not be reported as evidence of diversification.
Signal correlation must be evaluated alongside directional agreement, executed-trade overlap, simultaneous exposure and return correlation.
Required evidence
Timestamped signal-series exports for both strategies.
Strategy version and configuration identifiers.
Underlying market-data identity.
Data-coverage records.
Signal-generation and rejection records.
Reproducible correlation calculations.
5.4.2 Test B — Return correlation
Purpose
Measure the relationship between the actual per-bar return streams of Path B and the Round 16 winner.
This test evaluates return dependence, not merely trade-level profitability correlation.
Its central requirement is that inactive periods must remain included so that the comparison reflects the complete return behavior of both strategies.
Inputs
For both strategies, collect:
Timestamped per-bar equity values.
Per-bar portfolio and instrument returns.
Position-state information.
Mark-to-market valuations.
Entry and exit costs.
Applicable funding costs.
Common instrument/date-range coverage.
Inactive-period records.
Method
Construct per-bar return series for both strategies using the same market-data timestamps and evaluation period.
Include inactive periods.
When a strategy has no open position and no position-related return during a bar, its return for that bar is recorded as zero.
When a strategy holds an open position, include the corresponding mark-to-market return.
Account for applicable trading costs, including:
Entry fees.
Exit fees.
Slippage.
Spread, where included in the execution-cost model.
Applicable funding costs.
Calculate the Pearson correlation coefficient between the two aligned per-bar return series.
Do not calculate the governing return correlation using only completed trade returns.
Using only completed trades removes inactive periods and changes the statistical population being compared.
Calculate separate instrument-level return correlations and an overall result using the declared portfolio weighting and aggregation method.
Where sufficient observations exist, provide predefined chronological-period return correlations as supplementary analysis.
Outputs
For each instrument, report:
Path B per-bar return series.
Round 16 per-bar return series.
Return correlation coefficient.
Number of aligned bars.
Number of active observations.
Number of inactive observations.
Missing-data count.
Net return over the evaluation period.
Correlation availability/status.
For the overall portfolio comparison, report:
Portfolio return series for both strategies.
Portfolio return correlation.
Declared portfolio weighting.
Capital-allocation methodology.
Observation count.
Cost treatment.
Missing-data treatment.
Interpretation
High positive return correlation indicates that the strategies tend to experience gains and losses during similar periods.
Low return correlation may indicate different return behavior.
Negative return correlation may indicate opposing return behavior, but must be examined for unstable exposures, contradictory positions and differing risk profiles.
Low trade overlap cannot compensate for highly correlated return streams.
A low or undefined coefficient caused by insufficient data or a constant return series must not be interpreted as positive evidence of diversification.
Required evidence
Per-bar equity and return series.
Position-state records.
Entry and exit cost records.
Funding calculations.
Mark-to-market calculations.
Declared portfolio aggregation methodology.
Reproducible statistical output.
5.4.3 Test C — Trade overlap
Purpose
Measure how frequently the two strategies execute trades that materially overlap.
The objective is to determine whether the strategies repeatedly participate in the same market opportunities.
Inputs
For both strategy trade ledgers, collect:
Trade identifier.
Instrument.
Direction.
Entry timestamp.
Exit timestamp.
Execution status.
Trade closure status.
Evaluation period.
Only eligible executed trades are included.
Unexecuted signals are excluded from the trade-overlap calculation and are handled under Tests A and E.
Trade-matching definition
Two trades qualify as overlapping only when all three conditions are satisfied:
They involve the same instrument.
They have the same direction.
Their entry-to-exit time intervals intersect.
The trade interval is defined as: [entry_timestamp, exit_timestamp]
Two qualifying trade intervals overlap when: max(entry_A, entry_B) ≤ min(exit_A, exit_B)
Trades on different instruments do not count as matching trades.
Opposite-direction trades do not count as matching trades in this test. Their interaction is evaluated separately under Tests D and E.
Method
For each Path B trade, determine whether at least one Round 16 trade satisfies all three matching conditions.
For each Round 16 trade, independently determine whether at least one Path B trade satisfies all three conditions.
Each trade is counted at most once in its own strategy's matched-trade numerator, even if it overlaps multiple trades from the other strategy.
Count matching trade pairs separately.
Calculate both directional overlap percentages.
Path B overlap coverage: O_PB = (Path B trades with at least one matching Round 16 trade / Total eligible Path B trades) × 100
Round 16 overlap coverage: O_R16 = (Round 16 trades with at least one matching Path B trade / Total eligible Round 16 trades) × 100
The denominator for each percentage is explicitly the total eligible executed trades belonging to that strategy over the identical evaluation period.
When a strategy has zero eligible trades, its overlap percentage must be recorded as NOT APPLICABLE, not zero.
Instrument-level breakdown
The previous design's separate instrument-level comparison is incorporated here as a mandatory reporting dimension.
Calculate the complete trade-overlap analysis separately for:
BTCUSDT.
ETHUSDT.
SOLUSDT.
For every instrument, report both directional coverage percentages and the matching trade-pair count.
Also provide overall evaluation-period results and results for predefined chronological sub-periods where the trade samples permit them.
Do not allow an aggregate result to conceal a high-overlap instrument.
Outputs
For each instrument and the combined evaluation period, report:
Total eligible Path B trades.
Total eligible Round 16 trades.
Number of matched Path B trades.
Number of matched Round 16 trades.
Number of matching trade pairs.
Path B overlap percentage.
Round 16 overlap percentage.
Number of non-overlapping Path B trades.
Number of non-overlapping Round 16 trades.
Matched instrument, direction and interval details.
Insufficient-sample or NOT APPLICABLE status, where relevant.
Also report chronological-period breakdowns using the same matching definition.
Interpretation
High trade overlap indicates that the strategies frequently participate in similar same-direction market opportunities.
Low trade overlap may be favorable but does not independently establish diversification.
The results must be interpreted alongside:
Signal correlation under Test A.
Return correlation under Test B.
Simultaneous exposure under Test D.
Directional agreement under Test E.
Drawdown overlap under Test F.
Regime performance under Test G.
A low overlap percentage accompanied by high simultaneous exposure or highly correlated returns must not be treated as proof of meaningful portfolio diversity.
Required evidence
Complete executed trade ledgers for both strategies.
Instrument, direction, entry and exit timestamps.
Execution-status records.
Trade-matching calculations.
Explicit overlap numerators and denominators.
Reproducible instrument-level and overall results.
5.4.4 Test D — Simultaneous exposure
Status: RESTORED FROM GOVERNING ROUND 17 V2 §5.3.
Purpose
Determine how frequently Path B and the Round 16 winner hold open positions at the same time and whether their concurrent exposures reinforce, offset or otherwise interact with one another.
This test measures actual concurrent position exposure.
It is distinct from Test C.
Test C identifies matching executed trade intervals based on instrument, direction and interval intersection.
Test D examines open-position exposure, including situations in which both strategies hold positions concurrently but their trades do not satisfy the matching conditions in Test C.
The purpose is to identify situations in which apparently different strategies are simultaneously consuming capital or contributing to the same portfolio risk.
Inputs
For both strategies, collect timestamped position-state records containing:
Strategy identifier.
Instrument.
Bar timestamp.
Position identifier.
Position direction.
Signed position quantity.
Position notional or equivalent exposure measure.
Position opening timestamp.
Position closing timestamp, where applicable.
Position status.
Mark-to-market value.
Allocated capital or margin.
Stop-based risk exposure, where available.
Portfolio equity.
Execution and risk-rejection records.
The position-state records must use common bar timestamps and the same evaluation period.
A strategy is considered exposed to an instrument when it holds a non-zero open position in that instrument during the relevant bar.
A generated signal without an executed position does not count as open-position exposure.
Method
For each instrument, identify the bars during which each strategy has non-zero open exposure.
Define:
E_A = Set of bars with non-zero Round 16 exposure
E_B = Set of bars with non-zero Path B exposure
E_AB = Set of bars with non-zero exposure in both
Calculate the simultaneous-exposure percentage:
S = |E_A ∩ E_B| / |E_A ∪ E_B| × 100
The numerator is the number of instrument-bars on which both strategies have an open position.
The denominator is the number of instrument-bars on which at least one strategy has an open position.
This is a union-based exposure measure, and its denominator must be explicitly reported.
If the union contains zero exposed bars, report the metric as NOT APPLICABLE.
Directional exposure classification
For every simultaneous-exposure bar, classify the position directions:
Round 16 exposure | Path B exposure | Classification
LONG | LONG | Same-direction exposure
SHORT | SHORT | Same-direction exposure
LONG | SHORT | Opposite-direction exposure
SHORT | LONG | Opposite-direction exposure
Where a strategy holds multiple simultaneous positions, calculate the classification using the position-level records. Preserve the gross and net exposure information rather than collapsing conflicting positions into a single direction without disclosure.
Report same-direction and opposite-direction exposure separately.
Portfolio-level simultaneous exposure
In addition to instrument-level analysis, identify every common evaluation bar on which both strategy portfolios hold at least one open position.
Define:
P_A = Bars with at least one open Round 16 portfolio position
P_B = Bars with at least one open Path B portfolio position
P_AB = P_A ∩ P_B
Calculate:
S_portfolio = |P_A ∩ P_B| / |P_A ∪ P_B| × 100
The denominator is the union of portfolio bars during which at least one of the strategies holds an open position.
If the union contains zero exposed portfolio bars, record NOT APPLICABLE.
Report the number of simultaneous positions and the duration of concurrent portfolio exposure.
Exposure concentration analysis
Where exposure values are available, additionally compare:
Gross concurrent notional.
Net directional exposure.
Capital or margin committed by each strategy.
Combined capital utilization.
Combined stop-based risk exposure.
Peak concurrent exposure.
Periods when concurrent positions materially concentrate risk.
Do not assume that two simultaneous positions have equal risk merely because they occupy the same instrument.
A position's size, leverage, stop distance and portfolio allocation must be considered.
Outputs
For BTCUSDT, ETHUSDT and SOLUSDT, report:
Round 16 exposed bars.
Path B exposed bars.
Shared exposed bars.
Union of exposed bars.
Simultaneous-exposure percentage.
Same-direction exposure bars.
Opposite-direction exposure bars.
Concurrent position counts.
Exposure duration.
Gross exposure.
Net directional exposure.
Peak concurrent exposure, where measurable.
Missing-data and insufficient-sample status.
At portfolio level, report:
Round 16 exposed portfolio bars.
Path B exposed portfolio bars.
Shared exposed portfolio bars.
Union of exposed portfolio bars.
Portfolio simultaneous-exposure percentage.
Concurrent position counts.
Combined capital/margin usage.
Combined gross and net exposure.
Combined stop-based risk exposure, where available.
Periods of material simultaneous exposure.
Where the analysis is segmented chronologically, apply the same exposure methodology to each predefined period.
Interpretation
High simultaneous exposure indicates that both strategies may be participating in the market at the same time, even when their trades do not satisfy Test C's trade-matching definition.
High same-direction exposure may increase directional concentration.
High opposite-direction exposure may indicate offsetting positions, but must not automatically be interpreted as diversification. It may instead represent contradictory signals, unnecessary costs, inefficient capital usage or operational complexity.
Low simultaneous exposure does not independently prove portfolio diversity if the strategies still have highly correlated return streams or overlapping drawdown periods.
Test D must be interpreted jointly with Tests A, B, C, E and F.
Required evidence
Timestamped open-position ledgers.
Position direction and signed quantity.
Position notional and exposure calculations.
Position open/close timestamps.
Portfolio equity and capital allocation records.
Common timestamp coverage.
Reproducible simultaneous-exposure calculations.
Instrument-level and portfolio-level outputs.
5.4.5 Test E — Directional agreement
Status: RESTORED FROM GOVERNING ROUND 17 V2 §5.3.
Purpose
Measure whether Path B and the Round 16 winner agree on market direction when both strategies generate actionable, non-neutral directional signals.
This test directly evaluates directional agreement and disagreement.
It is distinct from Test A:
Test A measures statistical correlation across the full encoded signal series.
Test E measures conditional directional agreement when both strategies have non-neutral signals.
The purpose is to establish whether the strategies genuinely seek different market directions or merely differ in how often they issue signals.
Inputs
For both strategies, collect:
Instrument identifier.
Bar timestamp.
Signal-availability timestamp.
Directional signal.
Signal-generation status.
Execution status.
Risk-filter status.
Rejection reason, where applicable.
Common eligible evaluation period.
Directional states must be classified as:
LONG.
SHORT.
FLAT / NO SIGNAL.
A rejected signal remains part of this test if the underlying strategy genuinely generated it.
Execution or risk rejection must be recorded separately and must not silently convert a LONG or SHORT signal into FLAT.
Method
For each instrument and eligible common bar, align the directional states generated by both strategies.
Identify bars on which both strategies generate non-neutral signals.
Classify those observations as follows:
Round 16 winner | Path B | Classification
LONG | LONG | Directional agreement
SHORT | SHORT | Directional agreement
LONG | SHORT | Directional disagreement
SHORT | LONG | Directional disagreement
Calculate directional agreement:
DA = (Bars with matching non-neutral directions / Bars with both strategies non-neutral) × 100
Calculate directional disagreement:
DD = (Bars with opposing non-neutral directions / Bars with both strategies non-neutral) × 100
The two percentages use the same denominator.
When the denominator is greater than zero: DA + DD = 100%
The denominator is explicitly the number of common bars on which both strategies generate non-neutral signals.
Bars where only one strategy produces a directional signal are excluded from this conditional agreement denominator but must be reported separately.
Bars where both strategies are FLAT must also be reported separately.
If no common non-neutral signal bars exist, agreement and disagreement percentages are recorded as NOT APPLICABLE, not zero.
Coverage and participation analysis
For each instrument, also calculate:
Bars on which only Round 16 produces a non-neutral signal.
Bars on which only Path B produces a non-neutral signal.
Bars on which both produce a non-neutral signal.
Bars on which both are FLAT.
Total eligible common bars.
These counts explain whether a seemingly low directional agreement is driven by genuine directional differences or simply sparse simultaneous signal generation.
Outputs
For BTCUSDT, ETHUSDT and SOLUSDT, report:
Concurrent non-neutral signal bars.
LONG/LONG count.
SHORT/SHORT count.
LONG/SHORT count.
SHORT/LONG count.
Directional agreement percentage.
Directional disagreement percentage.
Round 16-only signal count.
Path B-only signal count.
Both-flat signal count.
Total eligible bars.
Missing-data count.
Agreement availability/status.
Where appropriate, also provide chronological-period breakdowns using identical predefined boundaries.
The reporting must preserve individual instrument results and must not combine directional disagreements across different instruments into one unexplained aggregate.
Interpretation
High directional agreement indicates that the strategies tend to seek the same market direction when both are active.
High directional disagreement indicates opposing directional decisions and requires further investigation.
A high disagreement percentage does not automatically establish diversification. It may expose contradictory trading behavior or offsetting positions that generate unnecessary trading costs.
Likewise, low directional agreement caused by very few simultaneous signals does not establish meaningful diversification.
Test E must be considered together with:
Signal correlation under Test A.
Return correlation under Test B.
Trade overlap under Test C.
Simultaneous exposure under Test D.
Drawdown overlap under Test F.
Regime performance under Test G.
Required evidence
Timestamp-aligned directional signal records.
Signal-generation timestamps.
LONG/SHORT/FLAT classifications.
Signals rejected by execution or risk filters.
Rejection reasons.
Common instrument/date-range coverage.
Reproducible directional-agreement calculations.
5.4.6 Test F — Drawdown-period overlap
Purpose
Determine whether Path B and the Round 16 winner experience drawdowns during the same market periods.
This test identifies whether combining the strategies may fail to protect portfolio equity during adverse conditions.
Two strategies can have low trade overlap and different entry conditions but still lose money simultaneously.
Inputs
For both strategies, collect:
Timestamped mark-to-market equity curves.
Running equity high-water marks.
Drawdown values.
Instrument-level equity curves.
Portfolio-level equity curves.
Evaluation-period boundaries.
Position and return records.
Applicable fees, slippage and funding costs.
Equity measurement conventions must be consistent between the strategies.
Method
Construct a mark-to-market equity curve for each strategy.
For each strategy, calculate its running equity high-water mark.
Identify each drawdown episode using the following definitions:
A drawdown episode begins when equity falls below its previous running peak.
It continues while equity remains below that peak.
It ends when the previous high-water mark is recovered.
An unrecovered drawdown remains open through the end of the evaluation period.
Record the start and end timestamps of every episode.
Compare the dated drawdown intervals between both strategies.
Two drawdown episodes overlap when their calendar-time intervals intersect.
Calculate the number of drawdown episodes for each strategy and the number of overlapping episodes.
Shared underwater-bar analysis
Define:
D_A = Bars when Round 16 is below its high-water mark
D_B = Bars when Path B is below its high-water mark
Calculate the common underwater bars: D_AB = D_A ∩ D_B
Calculate the total underwater union: D_U = D_A ∪ D_B
The drawdown-period overlap percentage is:
DO = |D_A ∩ D_B| / |D_A ∪ D_B| × 100
The denominator is explicitly the union of bars during which at least one strategy is underwater.
If neither strategy experiences a drawdown during the evaluation period, the denominator is zero and the result must be NOT APPLICABLE.
Instrument-level analysis
Where individual instrument equity curves are available, perform the same dated drawdown analysis independently for:
BTCUSDT.
ETHUSDT.
SOLUSDT.
Calculate the portfolio-level drawdown result separately.
Individual instrument results must not be substituted with the aggregate portfolio result.
Outputs
Report:
Number of drawdown episodes for Round 16.
Number of drawdown episodes for Path B.
Number of episodes intersecting between strategies.
Dates and durations of overlapping drawdowns.
Shared underwater bars.
Union of underwater bars.
Drawdown-period overlap percentage.
Maximum drawdown for each strategy.
Average drawdown duration.
Longest drawdown duration.
Recovery time, where available.
Unrecovered drawdowns at evaluation end.
Instrument-level drawdown results.
Portfolio-level drawdown results.
Where sufficient observations exist, provide chronological-period breakdowns using the predefined evaluation periods.
Interpretation
High drawdown overlap indicates that combining the strategies may fail to protect portfolio equity during adverse market conditions.
Low drawdown overlap may indicate different loss periods, but must be checked against drawdown severity, duration, capital usage and return behavior.
Different drawdown dates alone do not prove that combined portfolio risk improves.
A strategy may have lower drawdown overlap simply because it trades infrequently or has inadequate observations. Such a result must not automatically be considered favorable.
Required evidence
Dated equity curves.
Running high-water marks.
Drawdown episode records.
Instrument-level and portfolio-level equity calculations.
Interval-overlap calculations.
Reproducible drawdown statistics.
5.4.7 Test G — Regime performance
Purpose
Determine whether Path B and the Round 16 winner exhibit materially different behavior across market regimes, instruments and chronological evaluation periods.
This test incorporates the previous design's time-period comparison without replacing the governing v2 regime-performance test.
Its objective is to determine whether Path B provides consistently different strategy behavior rather than apparent diversity concentrated in a particular instrument, isolated market period or exceptional result.
Inputs
For both strategies, collect:
Strategy identifier and frozen configuration.
Instrument.
Timestamped executed trades.
LONG/SHORT signal records.
Per-bar equity and return series.
Open-position and exposure records.
Execution-cost records.
Causal market-regime labels.
Predefined chronological evaluation-period boundaries.
Common market-data coverage.
The same regime classifications must be applied to both strategies.
Method — Market-regime analysis
Use the same independently established and pre-registered market-regime labels for both strategies.
The classification must be causal.
Its inputs must be available at the time the relevant trading decision was made.
Future price information must not influence an earlier regime label.
For every predefined market regime:
Identify eligible evaluation bars.
Identify trades and positions belonging to that regime.
Calculate Path B performance.
Calculate Round 16 performance.
Compare their performance and risk metrics.
Record sample sizes and data coverage.
Identify missing or insufficient observations.
Regime classifications must not be changed retrospectively based on the observed performance of either strategy.
Required regime-level performance measures
For each strategy and each instrument, report:
Number of eligible trades.
Number of LONG trades.
Number of SHORT trades.
Net return after applicable costs.
Net expectancy.
Profit factor.
Win rate.
Maximum drawdown.
Average trade duration.
Exposure duration.
Number of active bars.
Return contribution by regime.
Where a measure cannot be computed because the sample is insufficient, contains no qualifying observations or has a mathematically undefined denominator, record it as UNDEFINED or NOT APPLICABLE.
Do not manufacture values.
Instrument-level comparison
The previous design's separate instrument-level comparison is incorporated here as a mandatory reporting dimension.
Perform separate regime-performance analyses for:
BTCUSDT.
ETHUSDT.
SOLUSDT.
For each instrument, compare the performance of Path B and Round 16 within every eligible predefined market regime.
A combined result may also be reported, but its portfolio weighting and aggregation methodology must be explicitly declared.
The aggregate result must not conceal:
An instrument on which both strategies behave almost identically.
An instrument where Path B materially increases drawdown.
An instrument whose result dominates the overall performance.
An instrument with insufficient observations.
An instrument where the apparent difference is driven by a small number of trades.
Method — Chronological-period comparison
The previous design's time-period comparison is retained here.
Divide the common evaluation range into predefined chronological periods.
The periods must:
Use identical boundaries for both strategies.
Be established before reviewing comparative results.
Be non-overlapping.
Have explicitly recorded start and end timestamps.
Use identical eligible market-data coverage.
For each chronological period, report the same performance metrics for both strategies:
Number of trades.
Net return after applicable costs.
Net expectancy.
Profit factor.
Win rate.
Maximum drawdown.
Average trade duration.
Exposure duration.
Active-bar count.
Do not select periods retrospectively based on favorable strategy outcomes.
The chronological analysis supplements rather than replaces the regime analysis.
Combined regime and chronological-period analysis
Where adequate sample sizes exist, provide a cross-analysis using:
Instrument × Market Regime × Chronological Period
This analysis must identify whether the observed diversity is:
Consistent across BTCUSDT, ETHUSDT and SOLUSDT.
Limited to particular market regimes.
Concentrated in specific chronological periods.
Dependent on one instrument's performance.
Unstable across changing market conditions.
Associated with materially different drawdown or exposure behavior.
Insufficient samples must be explicitly reported.
A result based on one isolated period or a small number of trades must not be presented as robust evidence of diversity.
Outputs
For each instrument and market regime, report:
Eligible evaluation bars.
Number of trades for each strategy.
LONG and SHORT trade counts.
Net return.
Net expectancy.
Profit factor.
Win rate.
Maximum drawdown.
Average trade duration.
Exposure duration.
Active-bar count.
Return contribution.
Sample sufficiency/status.
For each chronological period, report:
Period start timestamp.
Period end timestamp.
Eligible observation count.
Path B performance metrics.
Round 16 performance metrics.
Instrument-level results.
Missing observations.
Insufficient-sample status.
For the combined regime and period analysis, report the declared aggregation method and the cross-analysis results wherever sufficient observations exist.
Interpretation
The objective is to establish whether Path B contributes genuinely different behavior across instruments, regimes and chronological periods.
A strategy that appears diversified overall but duplicates the Round 16 winner during adverse regimes may not provide useful portfolio protection.
A strategy that performs differently only in one isolated period may exhibit unstable behavior rather than robust diversity.
An aggregate improvement concentrated in a single instrument must not be treated as evidence of broadly applicable diversification.
Regime performance must be interpreted jointly with Tests A–F.
Required evidence
Per-strategy trade ledgers.
Per-bar equity and return series.
Open-position records.
Common causal market-regime labels.
Predefined chronological-period boundaries.
Instrument identifiers.
Common evaluation data coverage.
Execution-cost records.
Reproducible regime and chronological-period performance calculations.
5.5 Final diversity decision and acceptance gate
The final diversity decision must occur only after all seven governing tests are completed.
The previous design's final decision requirement is retained as a mandatory owner/gate approval condition.
It is not a replacement for governing v2 Test G, which remains the regime-performance test under §5.4.7.
5.5.1 Pre-registered overlap acceptance threshold
Before diversity results are evaluated for promotion, the owner/gate must define and approve the acceptable overlap threshold.
The threshold must be recorded before the final comparative outcomes are reviewed.
The approval must identify:
The selected overlap metric.
Its calculation methodology.
Its numerator and denominator.
Whether the threshold applies to Path B coverage, Round 16 coverage or both.
Whether separate instrument-level limits apply.
Whether simultaneous-exposure results impose additional constraints.
The treatment of insufficient sample sizes.
The consequences of exceeding the threshold.
No numerical threshold is assumed or invented in this section.
The threshold must not be retrospectively adjusted after reviewing the results to make Path B appear more diverse.
5.5.2 Qualitative divergence alternative
The owner/gate may alternatively approve a documented qualitative divergence case.
Such approval must be explicit and supported by completed results from the governing tests.
The justification must explain why Path B provides meaningful behavior distinct from the Round 16 winner.
It must address, where applicable:
Different signal behavior.
Different per-bar return behavior.
Different trade participation.
Different simultaneous exposure.
Different directional agreement or disagreement.
Different drawdown timing.
Different regime performance.
Instrument-specific divergence.
Chronological stability.
Combined portfolio-risk implications.
A qualitative approval cannot be inferred from a low correlation coefficient, a visually different equity curve or a low trade-overlap percentage alone.
The justification must identify the evidence supporting the decision and any material limitations.
5.5.3 Decision requirements
The owner/gate must review all seven tests before making the final diversity decision.
No single favorable metric can independently establish portfolio diversity.
In particular:
Low signal correlation does not automatically prove return diversification.
Low trade overlap does not automatically prove low simultaneous exposure.
Different entry directions do not automatically reduce portfolio risk.
Different drawdown dates do not automatically establish improved combined equity performance.
Favorable aggregate results must not conceal unfavorable instrument-level results.
Favorable results in one market regime must not conceal dependence in adverse regimes.
Insufficient sample sizes must not be interpreted as positive evidence.
Different strategy labels or indicator combinations do not establish meaningful economic diversification.
The final decision must consider the combined evidence from Tests A–G.
5.5.4 Blocking condition
PROMOTION STATUS: BLOCKED
Path B promotion remains BLOCKED until one of the following conditions is explicitly completed:
The owner/gate defines and approves the acceptable overlap threshold in advance; or
The owner/gate explicitly approves a documented qualitative divergence case.
This condition remains in force even if all seven calculations have been completed and their results appear favorable.
Completing the research calculations is not equivalent to authorizing strategy promotion.
Owner/gate approval must be documented and linked to the completed evidence package.
5.6 Required reconciliation outputs
The research implementation must generate a complete, reproducible comparison evidence package.
Deliverable | Mandatory content
Test A — Signal comparison | Encoded signal series, aligned observations, correlation coefficients and signal coverage
Test B — Return comparison | Per-bar returns including inactive periods, return correlations and cost-adjusted results
Test C — Trade-overlap report | Matching trades, both directional denominators, overlap percentages and instrument-level breakdown
Test D — Exposure report | Simultaneous exposure, direction classification, exposure duration and portfolio concentration
Test E — Direction report | Directional agreement, disagreement, simultaneous non-neutral signals and signal coverage
Test F — Drawdown report | Dated drawdown episodes, underwater-bar overlap, severity and duration
Test G — Regime report | Regime performance, instrument-level comparison and chronological-period breakdown
Final diversity decision | Owner/gate-approved threshold or documented qualitative divergence approval
5.6.1 Reproducibility requirements
Every output must be reproducible using the underlying source datasets.
The evidence package must identify:
Both strategy versions.
Both frozen strategy configurations.
Market-data source.
Dataset identity and applicable date range.
Instrument coverage.
Common timestamp alignment.
Calculation methodology.
Missing-data treatment.
Execution-cost assumptions.
Applicable funding treatment.
Position and exposure methodology.
Portfolio weighting and aggregation rules.
Output files and calculation results.
Unavailable or insufficient metrics.
Owner/gate decision and supporting evidence.
Identical frozen inputs and calculation methodology must produce identical reported comparison results.
5.6.2 No selective reporting
All seven governing tests must be reported.
An unfavorable result, failed calculation, undefined metric or insufficient-sample result must not be silently omitted.
Results must not be selectively reported only for favorable:
Instruments.
Market regimes.
Chronological periods.
Directional states.
Trade samples.
Instrument-level and chronological-period results must remain visible wherever required, even when aggregate results are also provided.
5.6.3 Incomplete evidence handling
Where a required test cannot be completed because of missing data, incomplete position records, insufficient observations or an unavailable calculation:
Identify the missing requirement.
Record the affected instrument and period.
State the reason the calculation is incomplete.
Mark the result BLOCKED, UNDEFINED or NOT APPLICABLE as appropriate.
Do not replace missing evidence with estimates or assumptions.
Do not treat the affected test as passed.
5.6.4 Final promotion status
Condition | Promotion consequence
One or more governing tests missing | BLOCKED
Required instrument-level analysis missing | BLOCKED
Required chronological/regime analysis missing | BLOCKED
Critical source data or calculation unavailable | BLOCKED
Simultaneous-exposure evidence missing | BLOCKED
Directional-agreement evidence missing | BLOCKED
Overlap threshold not pre-approved | BLOCKED
Qualitative divergence case not explicitly approved | BLOCKED
Evidence package incomplete | BLOCKED
Seven tests completed and decision gate approved | Eligible for subsequent review; not automatic promotion
Completion of this section does not authorize deployment, production trading or changes to Stratex's existing risk controls.
5.7 Reconciliation integrity statement
This reconciled section supersedes the previous Stochastic Path B design §5 wherever its test lettering, ordering, coverage or methodology conflicts with Round 17 #1 Research v2 §5.3.
The governing test sequence is preserved exactly:
Governing test | Mandatory test
A | Signal correlation
B | Return correlation
C | Trade overlap
D | Simultaneous exposure
E | Directional agreement
F | Drawdown-period overlap
G | Regime performance
The previous design's instrument-level comparison is retained under:
Test C §5.4.3.
Test G §5.4.7.
The previous design's chronological time-period comparison is retained under:
- Test G §5.4.7.
The previous design's final diversity decision is retained as an owner/gate acceptance requirement under §5.5.
Tests D and E have been explicitly restored with complete purpose, inputs, methodology, outputs, interpretation and evidence requirements.
Neither is deprecated.
Final reconciliation status: COMPLETE — ALL SEVEN GOVERNING V2 TESTS PRESERVED.
Promotion status: BLOCKED until the owner/gate approves the required diversity threshold or an explicitly documented qualitative divergence case.
RECONCILE-END
