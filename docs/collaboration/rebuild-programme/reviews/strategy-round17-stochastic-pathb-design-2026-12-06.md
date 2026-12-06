# DESIGN — Stochastic Path B house-parameter experiment (ChatGPT, 2-browser window tab t3, round 5)
Filed: 2026-12-06 ~06:35 IST (main chat, from the lane handoff text). Status: DESIGN COMPLETE — READY FOR IMPLEMENTATION AS A HOUSE EXPERIMENT. Path A: BLOCKED. Promotion: BLOCKED pending diversity review (Tests A–G). Adopted HOUSE_PIN set 14/3/3 (explicit adoption, never Data Trader's); full-factorial 16-configuration sweep (%K 5/9/14/21 × %D 3/5 × smoothing 1/3); robustness rule: ≥12 of 16 profitable after costs, base within the interquartile range of sweep profit factors, no single-parameter dependence, long/short reported separately (ROBUST / FRAGILE verdict). Data universe BTCUSDT / ETHUSDT / SOLUSDT (Binance USDⓈ-M futures, demo), 1 Jan 2021 – 30 Nov 2026 (HOUSE experiment decisions, not v2-record quotations); costs 5 bps/side fee, 2 bps/side slippage; risk 0.1%/trade, heat 2%, daily breaker 3%, leverage ≤3x. COORDINATOR NOTE: the design's Tests A–G ordering differs from the v2 record's §5.3 ordering (v2: A signal correlation, B return correlation, C trade overlap, D simultaneous exposure, E directional agreement, F drawdown-period overlap, G regime performance; design: A signal, B trade overlap, C return, D drawdown, E instrument, F time-period, G final diversity) — the orderings MUST be reconciled and the reconciled ordering recorded in the diversity test log before the diversity test is run. Gemini gate of this design owed (round 8, tab t3).

DESIGN-BEGIN

STOCHASTIC PATH B — HOUSE-PARAMETER EXPERIMENT
DESIGN SPECIFICATION

Experiment: Round 17 #1 Stochastic + 200 EMA Pullback — Path B
Source strategy: Data Trader, video vLbLZWi_Ypc
Source record: Round 17 #1 research v2 (CONDITIONALLY IMPLEMENTABLE, Gemini round 7, 0 defects)
Experiment type: Controlled house-parameter experiment — NOT a source-faithful reproduction
Classification: RESEARCH_ONLY
Tier: P1_UNIVERSE
Size: M (3–6h) for the design; the experiment run itself is a separate implementation task
Path A status: BLOCKED — original %K/%D periods + smoothing are UNRESOLVED
Path B status: ALLOWED — under the conditions in this spec
Promotion status: BLOCKED — pending the diversity review (Tests A–G vs the Round 16 winner)
Purpose: Test a fully specified, explicitly house-adopted implementation of the v2 strategy, and measure its sensitivity to the unresolved Stochastic parameters, without ever claiming the results reproduce Data Trader's original strategy.

0. PROVENANCE AND BOUNDARY STATEMENT
Every numerical Stochastic setting in this experiment is a HOUSE_PIN adoption. TradingView 14/3/3 is a familiar platform default; it is NOT Data Trader's setting, and it must never be described as such in any report, chart, table or task file. Path B results are HOUSE experiment results. They answer the question: "How does this explicitly specified house implementation behave?" They do not answer: "How did Data Trader's original strategy perform?" The two questions must never be conflated. If the original %K/%D parameters are later recovered (Path A), Path B results must not be re-labelled as source-faithful. They remain a separate house experiment.
Connector note: the complete v2 document and the Tests A–G definitions were not surfaced through the /opt/friday_universe connector search in this session. The task-supplied rules are therefore treated as binding, and the additional execution/data choices in this spec are documented as HOUSE experiment decisions, not as v2-record quotations.

1. ADOPTED HOUSE_PIN PARAMETER SET
1.1 Base adopted set (the reference configuration)
- %K period: 14 — HOUSE_PIN (explicit adoption)
- %D period: 3 — HOUSE_PIN (explicit adoption)
- Smoothing: 3 — HOUSE_PIN (explicit adoption)
- Shorthand: 14/3/3 — HOUSE_PIN, never "Data Trader's 14/3/3", never "the original 14/3/3", never "source 14/3/3".
1.2 Adoption rationale
TradingView 14/3/3 is adopted as the reference configuration for three reasons, none of which is source evidence: (1) it is the most widely used Stochastic default, so it is the natural neutral starting point for a house experiment; (2) it is the configuration most readers would assume, so testing it explicitly and labelling it as house removes the silent-assumption risk identified in the Gemini round-1 REVISE; (3) it gives the sensitivity sweep a central, familiar anchor from which faster and slower variants can be compared. The adoption is a research choice. It is not a claim about the creator. The v2 record's platform-default disclaimer applies in full: "PLATFORM DEFAULT DISCLAIMER: Platform defaults, saved chart templates and community comments are not evidence of the original creator's settings."
1.3 Sensitivity sweep ranges (as briefed — justified, with one correction)
- %K: 5 / 9 / 14 / 21 — JUSTIFIED. The range spans a fast oscillator (5), a fast-medium oscillator (9), the adopted base (14), and a slow oscillator (21). It tests whether the strategy's behaviour depends on a fast or slow %K, rather than on one arbitrary value.
- %D: 3 / 5 — JUSTIFIED. %D 3 is the base smoothing of the %K line; %D 5 tests a slower signal line. A wider %D range (e.g. 1, 3, 5, 9) was considered and rejected for this experiment: %D 1 would make %D identical to %K and would not test a distinct signal line, and %D 9 would over-smooth the signal line beyond the plausible range for a 30-minute pullback strategy.
- Smoothing: 1 / 3 — JUSTIFIED, with a clarification. Smoothing 1 means no additional smoothing beyond the %K calculation itself; smoothing 3 is the base adopted value. The sweep therefore tests "unsmoothed vs base-smoothed" %K. A smoothing value of 5 was considered and rejected: it would conflate the smoothing test with the %D test and would make the sweep harder to interpret.
- Total sweep configurations: 4 (%K) × 2 (%D) × 2 (smoothing) = 16 configurations, including the base 14/3/3.
- Correction to the brief: the sweep must be run as a full factorial (all 16 combinations), not as one-parameter-at-a-time variations from the base. One-at-a-time testing would hide interactions between %K speed, %D smoothing and %K smoothing. The full factorial is required.
- Every sweep configuration is a HOUSE_PIN configuration. No sweep result may be described as "the source configuration" or "the best source configuration". The sweep identifies which house configurations are robust; it does not identify Data Trader's settings.
1.4 What is NOT varied in the sweep
The following are held fixed across all 16 configurations, so that the sweep measures Stochastic-parameter sensitivity only: timeframe 30m; 80/20 levels; close-vs-EMA200 filter; completed-candle + next-bar-open execution; confirmed 5-bar fractal stop with 2-bar delay; 2R target; one entry, no adds; data universe, date range, costs and execution model (see §3). Any future experiment that varies the stop, target, timeframe or EMA filter must be a separate, separately labelled experiment.

2. EXACT V2 IMPLEMENTATION SPEC TO TEST (compact restatement from the v2 record)
2.1 Indicators
- Stochastic oscillator: %K / %D with the adopted HOUSE_PIN parameters (base 14/3/3; sweep per §1.3).
- Bollinger-style levels are NOT used in this strategy; the 80/20 levels are Stochastic extreme levels.
- EMA 200: built-in EMA, length 200, close price.
- Fractal stop: five-bar wick fractal, strict inequalities, 2-bar confirmation delay.
2.2 Timeframe
- 30-minute candles — SOURCE_VISUAL (provisional, re-gate confirmation required). Held fixed for Path B.
2.3 Entry — long
All conditions must hold on the completed signal candle: (1) Close > EMA200 (HOUSE_PIN filter); (2) Stochastic returns inside the lower extreme zone: previous Stochastic value < 20 and current Stochastic value >= 20 (SOURCE_VISUAL / SOURCE-LOGIC, 80/20 return-inside entry); (3) no separate %K/%D crossover is required (removed from the baseline unless formally overridden); (4) a latest eligible confirmed swing-low fractal exists (its two right-hand confirmation candles have closed); (5) EntryPrice > InitialStopPrice, otherwise reject the trade. Entry is submitted at the next candle open (HOUSE_PIN, completed-candle + next-bar-open). No intrabar entry; no signal-close fill assumption.
2.4 Entry — short
All conditions must hold on the completed signal candle: (1) Close < EMA200 (HOUSE_PIN filter); (2) Stochastic returns inside the upper extreme zone: previous Stochastic value > 80 and current Stochastic value <= 80; (3) no separate %K/%D crossover is required; (4) a latest eligible confirmed swing-high fractal exists; (5) EntryPrice < InitialStopPrice, otherwise reject the trade. Entry at the next candle open.
2.5 Fractal stop (HOUSE_PIN, formal definition)
- Swing-high fractal at candle i: High[i] > High[i−1], High[i] > High[i−2], High[i] > High[i+1], High[i] > High[i+2] (wick highs, strict).
- Swing-low fractal at candle i: Low[i] < Low[i−1], Low[i] < Low[i−2], Low[i] < Low[i+1], Low[i] < Low[i+2] (wick lows, strict).
- A fractal is NOT confirmed until the two subsequent candles have closed. It must not be used before that point.
- Selection: latest eligible confirmed fractal by time, not nearest by price. Equal wick comparisons fail the strict test. If no eligible confirmed fractal exists, no trade.
- Long stop: selected swing-low wick. Short stop: selected swing-high wick. Stop buffer: none. Stop is fixed after entry.
- Stop execution: wick-touch. If stop and target are both touched in the same candle and the data cannot establish order, use the conservative resolution (stop first).
2.6 Target
- R = |EntryPrice − InitialStopPrice| (actual executed fill). Long TP = Entry + 2R. Short TP = Entry − 2R. The target uses the original risk distance; the stop is not moved to recalculate R.
2.7 Position management
- One entry per setup. No adds, no pyramiding, no averaging, no partial exits. A fresh position may only be considered after the existing position closes and another valid setup occurs.
2.8 What is excluded
- Trendline material (05:12–06:50) and MACD material (06:53–08:54) are SOURCE_SCOPE_EXCLUSION and are not part of this experiment.
- No K/D crossover requirement, no EMA-distance rule, no slope filter, no session filter is added.

3. BACKTEST PROTOCOL
3.1 Data universe (HOUSE experiment decision — not a v2-record quotation)
- Instruments: BTCUSDT, ETHUSDT, SOLUSDT (Binance USDⓈ-M futures, demo data). These three give a liquid, high-volatility crypto universe with different volatility regimes. No other instrument may be added without a separately documented experiment amendment.
- Timeframe: 30-minute candles, as specified in §2.2.
- Date range: 1 January 2021 – 30 November 2026. Rationale: covers multiple crypto market regimes (bull, bear, range) while ending before the experiment design date. The range must be fixed before the run; it must not be adjusted after seeing results.
- Data source: Binance USDⓈ-M futures klines, 30m. Record the exact data snapshot (exchange, symbol, timeframe, start/end, retrieval date) in the run log.
3.2 Costs and execution model (HOUSE experiment decisions)
- Trading fee: 5 basis points per side (0.05%). Slippage: 2 basis points per side. Funding: include actual funding payments where applicable, or record explicitly if funding is excluded and why.
- Execution: next-bar-open fill at the open price of the candle following the signal candle. No signal-close fills. Stop/target fills use wick-touch within the candle; if both are touched, conservative resolution (stop first).
- Position sizing: fixed fractional risk per trade — 0.1% risk per trade (house risk governance, demo only). Heat: 2% maximum simultaneous open risk. Daily breaker: 3% daily loss halts new entries for the day. Leverage ≤3x. These are house risk rules, not source rules.
- No lookahead: all signals, indicator values and fractal values must use only information available at the signal candle close (plus the two-bar fractal confirmation delay).
3.3 Non-repainting checks (mandatory, before any result is reported)
- Re-run the signal generation with an expanding data window and confirm that historical signals do not change when later candles are appended.
- Confirm that no fractal value is used before its two-right-bar confirmation.
- Confirm that no indicator value changes after its signal candle closes.
- Confirm that entry fills are next-bar-open, never signal-close.
- Any repainting or lookahead failure invalidates the run. The run must be fixed and re-run; the failed run must be retained in the log as a failed run, not deleted.
3.4 §6.7 timing-contract audit list (from the v2 record §6.7 — mandatory code audit)
Inspect the implementation for: (1) future-bar access; (2) forward shifts; (3) unconfirmed or incomplete candles; (4) fractal values accessed before their confirmation; (5) same-bar entry assumptions; (6) historical fills that differ from next-bar-open execution; (7) repainting or revised signals; (8) indicator values that change after a signal was supposedly confirmed. A passing audit must establish that historical signals and forward signals obey the same causal information boundary. The audit result (PASS/FAIL with the evidence) must be recorded in the run log before results are reported.
3.5 Run logging (minimum)
- Adopted HOUSE_PIN parameter set and sweep configuration; data snapshot; date range; costs; execution model; timing-audit result; non-repainting check result; trade list (see §5); per-bar returns; signal series; all 16 sweep results, not only the base.

4. SENSITIVITY ANALYSIS
4.1 What varies
- %K: 5 / 9 / 14 / 21. %D: 3 / 5. Smoothing: 1 / 3. Full factorial: 16 configurations. Everything else is held fixed (§1.4).
4.2 Metrics (reported for every configuration, not only the base)
- Number of trades (long and short separately); win rate; profit factor; total return; maximum drawdown; average R per trade; Sharpe ratio (or state explicitly if not computed); worst trade; best trade; trades per instrument.
4.3 Robustness decision rule
Performance must hold across the sweep, not just at 14/3/3. The experiment is ROBUST only if: (1) at least 12 of the 16 configurations are profitable after costs (or the owner/gate sets a different threshold in advance — no threshold may be set after seeing results); (2) the base 14/3/3 configuration is not an outlier — its profit factor must be within the interquartile range of the sweep's profit factors; (3) no single parameter value drives the result — removing any one %K value must not turn a profitable sweep unprofitable; (4) long and short results are reported separately — a sweep that is profitable only on one side is not robust. If these conditions are not met, the experiment is FRAGILE: the result is parameter-dependent and must be reported as such. A fragile result is a valid research finding; it must not be hidden by reporting only the base configuration.
4.4 What the sweep does NOT decide
The sweep does not identify Data Trader's original parameters. It does not authorise promoting 14/3/3 (or any other sweep value) to "the source setting". It does not clear the diversity review. It does not authorise live trading.

5. DIVERSITY TEST HOOKS (Tests A–G vs the Round 16 winner)
The Path B run must log the outputs the diversity review needs. Without these logs, Tests A–G cannot be run and promotion stays blocked.
Required logged outputs (for the base configuration AND for each sweep configuration, or at minimum for the base): (1) signal series — timestamp-aligned long/short signals per instrument and timeframe, including zero-signal periods; (2) trade list — every trade with entry timestamp, exit timestamp, direction, instrument, entry price, exit price, stop, target, R multiple, and exit reason (stop / target / other); (3) per-bar returns — per-bar or per-period strategy returns using identical accounting conventions, including inactive (zero-return) periods, fees, slippage and funding.
Test hooks (as briefed for this design): Test A — signal correlation: correlate the Path B signal series with the Round 16 winner's signal series on identical data/date ranges. Test B — trade-overlap percentage: identify overlapping trades (same instrument, direction, entry/exit interval) and report the overlap percentage with an explicitly documented denominator. Test C — return correlation: correlate per-bar returns, including inactive periods. Test D — drawdown-period overlap: compare dated drawdown intervals. Test E — instrument-level comparison: report results per instrument (BTCUSDT / ETHUSDT / SOLUSDT) for both strategies. Test F — time-period comparison: report results per regime/period for both strategies. Test G — final diversity decision: the owner/gate must define the acceptable overlap threshold in advance or approve a documented qualitative divergence case; until then, promotion stays BLOCKED.
Note: the Tests A–G ordering in this design differs from the v2 record's §5.3 ordering. The v2 record's ordering must be reconciled with this design's ordering before the diversity test is run, and the reconciled ordering must be recorded in the diversity test log. No threshold may be invented.

6. ACCEPTANCE CRITERIA (8-field evidence requirement per criterion)
Each acceptance criterion needs all 8 fields: id, statement, evidence type, live proof route, pass threshold, failure action, owner, re-probe window. The criteria below are stated in summary; the full 8-field record must be completed in the experiment task file before the run.
- AC-PB-01 — Base configuration runs cleanly: the 14/3/3 HOUSE_PIN configuration completes the full backtest with no repainting, no lookahead, and a PASS timing-contract audit. Failure action: fix and re-run; do not report results from a failed run.
- AC-PB-02 — Full factorial sweep completes: all 16 configurations run on identical data, date range, costs and execution model. Failure action: complete the missing configurations; do not report a partial sweep as a sweep.
- AC-PB-03 — Robustness rule applied: the §4.3 robustness decision (12 of 16 profitable; base within the interquartile range; no single-parameter dependence; long/short reported separately) is applied and the ROBUST / FRAGILE verdict is recorded. Failure action: report FRAGILE; do not cherry-pick the base.
- AC-PB-04 — Timing-contract audit PASS: the §6.7 audit list is checked and passes. Failure action: fix the implementation; re-run.
- AC-PB-05 — Non-repainting checks PASS: expanding-window signals are stable. Failure action: fix and re-run.
- AC-PB-06 — Diversity logs complete: signal series, trade list with entry/exit timestamps, and per-bar returns are logged for the base (and sweep) configurations. Failure action: re-run with logging; Tests A–G cannot proceed without these logs.
- AC-PB-07 — Provenance labelling correct: every report, chart and table labels 14/3/3 and all sweep values as HOUSE_PIN and never attributes them to Data Trader. Failure action: correct the labelling; do not publish mislabelled results.
- AC-PB-08 — No promotion implication: the experiment report states explicitly that Path B results do not clear the diversity review and do not authorise promotion or live trading. Failure action: add the statement; do not present the experiment as a promotion case.

7. HARD BOUNDARIES
- Path B results are HOUSE experiment results, never source-reproduction claims. The phrase "Data Trader's strategy returned X" must never appear in any Path B report.
- No Path B result clears Path A. Path A stays BLOCKED until the original %K/%D parameters are recovered from a cited source.
- No Path B result clears the diversity review. Promotion stays BLOCKED until Tests A–G are run against the actual Round 16 winner specification and the owner/gate rules on the threshold or qualitative divergence case.
- No Path B result authorises live trading, real-money deployment, or a profit promise. The experiment is demo-only research.
- The base 14/3/3 configuration must never be presented as "the best" or "the original" configuration without the full sweep context. If the base is reported alone, the report must state that the sweep results are reported separately and give the sweep verdict (ROBUST / FRAGILE).
- Any change to the data universe, date range, costs, execution model or risk rules after the run starts must be recorded as an experiment amendment, with the reason, and the run must be re-done if the change affects comparability. Silent post-hoc changes are prohibited.

Experiment status: DESIGN COMPLETE — READY FOR IMPLEMENTATION AS A HOUSE EXPERIMENT. Path A: BLOCKED. Promotion: BLOCKED pending diversity review (Tests A–G).

DESIGN-END
