# FULL RESEARCH v1 — Round 17 #2 Bollinger Band + RSI Mean Reversion (ChatGPT, 2-browser window tab t1)
Filed: 2026-12-06 ~04:07 IST (main chat, from the lane handoff text). STATUS: PARTIAL — verbatim transcript NOT recovered (only one short excerpt; all other timestamp ranges are named GAPs). The connector/transcript route was unavailable/out of credits in that session. SOURCE entries are supported by indexed timestamped material, not independently verified video frames. Full end-to-end verbatim transcript + frame-by-frame visual verification remain owed before this record can be gated as complete.

RESEARCH-BEGIN

FULL RESEARCH v1 — Round 17 #2
Bollinger Band + RSI Mean Reversion — TradingLab

Original video: Bollinger Band + RSI Trading Strategy That Actually Works
Creator: TradingLab
Video ID: pCmJ8wsAS_w
Published: October 7, 2021
Duration: Approximately 6 minutes 40 seconds.
Candidate: Round 17 #2
Scope: Bollinger Band + RSI mean-reversion strategy only.

1. Evidence and transcript limitations

There is an important distinction between what could be recovered and what could be independently verified.

The original YouTube page was accessible for its metadata, but full playback and frame-by-frame inspection were not available in this session. The connected caption-retrieval route was also unavailable.

The available evidence consists of:
- An indexed transcript preview from Glasp, which exposes only the beginning of the transcript.
- Timestamped video notes from Video Highlight, which provide the strategy sections and approximate timestamps. The page explicitly identifies its summaries as AI-generated and potentially inaccurate.
- The original YouTube video metadata.

Consequently, I cannot honestly represent this as an end-to-end verified verbatim transcript or claim to have inspected every on-screen frame. I also cannot reproduce the entire copyrighted subtitle track verbatim. The available short quotation is retained below; the remaining material is identified as unrecovered.

The research pins distinguish evidence-supported SOURCE information from HOUSE implementation decisions. SOURCE entries below are supported by the indexed timestamped material, not independently verified video frames.

2. Verbatim transcript and on-screen text record

2.1 Recovered verbatim excerpt

[00:00] — Introduction
The recoverable transcript preview contains the following exact excerpt:
"pretty high success rate if you use it correctly"
This is a short excerpt, not the complete opening subtitle sequence.

2.2 Explicit transcript gaps and chronological content record
The following is a timestamped evidence index, not a verbatim transcript. It identifies the content indicated by the available timestamped notes without inventing missing dialogue.
- 00:00–00:20 — Introduction to a Bollinger Band and RSI trading strategy — GAP — remaining exact subtitles
- 00:20–00:33 — TradingView indicator setup begins — GAP — exact dialogue and screen text
- 00:33–01:08 — Bollinger Band length 30 and standard deviation 2; explanation of the three bands — GAP — exact subtitles and setting labels
- 01:08–01:41 — RSI is added; settings include 70/30 and length 13 — GAP — exact subtitles and setting labels
- 01:41–02:00 — Explanation of RSI and overbought/oversold conditions — GAP — exact dialogue
- 02:00–02:19 — Mean-reversion concept and price returning towards its average — GAP — exact dialogue
- 02:14–02:38 — Initial Bollinger-only long and short examples — GAP — exact dialogue
- 02:38–03:17 — Warning about relying exclusively on Bollinger Band signals; RSI filtering introduced — GAP — exact dialogue
- 03:17–03:52 — Combined Bollinger Band and RSI entry conditions — GAP — exact dialogue
- 03:52–04:18 — Discussion of sideways market conditions — GAP — exact dialogue
- 04:18–04:54 — Narrow Bollinger Bands, RSI behaviour and market-condition warnings — GAP — exact dialogue
- 04:54–05:39 — Concluding discussion and transition to additional strategy insight — GAP — exact dialogue
- 05:39–05:59 — Divergence introduced as an additional trading signal — GAP — exact dialogue
- 05:59–06:40 — Bullish divergence and potential upward reversal discussed — GAP — exact dialogue and ending

2.3 On-screen text record
The following numeric information is recoverable from the timestamped video notes:
- Approximately 00:33 — Bollinger Band length: 30
- Approximately 00:33 — Bollinger Band standard deviation: 2
- Approximately 01:08 — RSI upper level: 70
- Approximately 01:08 — RSI lower level: 30
- Approximately 01:08 — RSI length changed from 14 to 13
- Approximately 03:17 — Entry threshold references: 25 and 75

ON-SCREEN TEXT GAP: 00:00–06:40.
The exact wording, formatting, chart annotations, indicator-panel values and all other visual overlays have not been independently captured. The table above must not be treated as a complete inventory of the video's displayed text.

3. Source-supported strategy extraction

3.1 Bollinger Bands
The available timestamped notes establish:
Length: 30.
Standard deviation: 2.
Three components: middle moving-average line, upper band and lower band.
The middle line represents the moving average over the selected length.
The outer bands represent standard-deviation distances from the moving average.
SOURCE timestamps: Approximately 00:33–01:08.
The available evidence does not establish the exact middle-line calculation type or the price-source selection.

3.2 RSI
The source-supported settings are:
RSI length: 13.
Upper displayed reference: 70.
Lower displayed reference: 30.
Long-entry threshold: below 25.
Short-entry threshold: above 75.
The 70/30 levels are the displayed reference levels. The 25/75 levels are the more extreme thresholds used for the combined trading setup.
SOURCE timestamps: RSI configuration: approximately 01:08–01:41. Entry thresholds: approximately 03:17–03:52.

3.3 Mean-reversion principle
The strategy is based on the idea that price can move excessively away from its average and subsequently revert towards that average.
The Bollinger Bands identify relatively extended price movement. RSI is added as a second condition to filter potential reversal signals.
SOURCE timestamp: Approximately 02:00–02:38.

3.4 Initial Bollinger-only setup
The video notes describe an initial version:
Price above the upper band: potential short.
Price below the lower band: potential long.
The presenter subsequently adds RSI requirements to filter these signals.
This unfiltered version is not the selected Round 17 #2 implementation.
SOURCE timestamps: Approximately 02:14–02:38.

3.5 Combined Bollinger Band + RSI entries
Long: Price moves below the lower Bollinger Band, while RSI moves below 25.
Short: Price moves above the upper Bollinger Band, while RSI moves above 75.
Both conditions are required for the selected combined setup.
SOURCE timestamp: Approximately 03:17–03:52.

3.6 Market-condition warnings
The presenter discusses problems with applying the strategy in sideways conditions.
The available notes identify: Narrow Bollinger Bands. Relatively stable or contained RSI behaviour. Sideways market conditions. The possibility of adverse movement when volatility subsequently expands.
The notes characterize narrow bands as a warning sign rather than establishing an exact numerical volatility filter.
SOURCE timestamps: Approximately 03:52–04:54.

3.7 Divergence
The final section introduces bullish divergence:
Price makes a lower low.
RSI makes a higher low.
The available timestamped notes identify this as an additional favourable reversal signal, particularly when RSI was previously below 25 and price had moved below the lower Bollinger Band.
SOURCE timestamps: Approximately 05:39–06:40.
The source material does not provide a complete mechanical divergence specification, including pivot length, confirmation window, or a symmetrical bearish-divergence procedure.

4. SOURCE vs HOUSE parameter pins
The following pins are intended to turn the incomplete source setup into a deterministic research implementation.
SOURCE means the parameter or condition is supported by the available video-related evidence.
HOUSE means the presenter does not specify a sufficiently precise rule, and the implementation decision is being made for Stratex.

4.1 Indicator configuration
- Bollinger period: 30 — SOURCE — 00:33–01:08
- Bollinger standard deviation: 2 — SOURCE — 00:33–01:08
- Bollinger basis type: SMA — HOUSE — Exact averaging type not established
- Bollinger price source: Close — HOUSE — Exact source not established
- RSI period: 13 — SOURCE — 01:08–01:41
- RSI upper reference: 70 — SOURCE — 01:08–01:41
- RSI lower reference: 30 — SOURCE — 01:08–01:41
- RSI long-entry threshold: RSI < 25 — SOURCE — 03:17–03:52
- RSI short-entry threshold: RSI > 75 — SOURCE — 03:17–03:52
- RSI calculation: Wilder's RMA — HOUSE — Use the standard built-in RSI calculation
- RSI price source: Close — HOUSE — Exact source not established

Pinned HOUSE configuration:
Bollinger Bands: SMA(30), 2 standard deviations, Close.
RSI: 13-period RSI calculated from Close using Wilder's smoothing.
The 70/30 levels are retained for display and analysis. They must not replace the stricter 25/75 entry thresholds.

4.2 Timeframe
- Original video timeframe: Not established — SOURCE GAP
- Stratex research timeframe: 1H — HOUSE
The 1H timeframe is selected as the initial implementation timeframe for this candidate.
It is not claimed to be the timeframe used by TradingLab.
No automatic transfer of the results to 15M, 4H or daily charts is permitted. Each alternative timeframe would constitute a separate validation configuration.

4.3 Price and candle-close rules
- Price source: Close — HOUSE
- Bollinger evaluation: Completed candle — HOUSE
- RSI evaluation: Completed candle — HOUSE
- Entry signal confirmation: Candle close — HOUSE
- Entry execution: Following candle open — HOUSE
- Intrabar entry: Disabled — HOUSE

The available source notes say price moves above or below the bands. They do not establish whether the presenter requires a candle close beyond the bands or accepts an intrabar wick.
For Stratex, use the following deterministic interpretation:
Long signal: completed candle close below the lower band and RSI below 25.
Short signal: completed candle close above the upper band and RSI above 75.
Both conditions must hold on the same completed signal candle.
This avoids entering merely because a candle temporarily crosses a band and then returns inside it before closing.

5. Entry rules — pinned implementation

5.1 Long entry — SOURCE conditions + HOUSE execution
All conditions must be satisfied:
Bollinger Bands use SMA(30), standard deviation 2.
Signal candle closes below the lower Bollinger Band.
RSI(13) is below 25 on that same completed candle.
The completed-candle conditions are confirmed.
Entry is submitted for the next candle's opening price.
Codeable condition: Close_t < BBLower_t and RSI(13,t) < 25; LongSignal_t = (Close_t < BBLower_t) AND (RSI(13,t) < 25)
The actual fill price is the subsequent execution price, not an assumed signal-candle close.

5.2 Short entry
All conditions must be satisfied:
Bollinger Bands use SMA(30), standard deviation 2.
Signal candle closes above the upper Bollinger Band.
RSI(13) is above 75 on that same completed candle.
The completed-candle conditions are confirmed.
Entry is submitted for the next candle's opening price.
Codeable condition: Close_t > BBUpper_t and RSI(13,t) > 75; ShortSignal_t = (Close_t > BBUpper_t) AND (RSI(13,t) > 75)
These are the combined Bollinger + RSI conditions, not the earlier unfiltered Bollinger-only setup.

6. Exit rules — source omissions and HOUSE decisions
The source material introduces mean reversion towards the average, but the available evidence does not establish an explicit mechanical exit instruction.
It does not provide an exact stop-loss or take-profit placement.
Therefore, exits must be pinned separately.

6.1 Take-profit — HOUSE — not explicitly established in the video
Take-profit target: Bollinger Band middle line.
For a long: TP_long = BBBasis. Exit when a completed candle closes at or above the middle band.
For a short: TP_short = BBBasis. Exit when a completed candle closes at or below the middle band.
The exit signal is evaluated on a completed candle. Execution occurs on the next available opening price.
Rationale: the middle line represents the average towards which the source's mean-reversion explanation points.
This is a HOUSE interpretation of the mean-reversion objective, not a claim that TradingLab explicitly instructed viewers to close at the middle line.

6.2 Stop-loss — HOUSE — absent from available source evidence
Use an initial ATR-based stop.
- ATR period: 14
- ATR calculation: Wilder's RMA
- Stop distance: 2 × ATR(14)
- Long stop: Entry fill − 2 × ATR
- Short stop: Entry fill + 2 × ATR
- Stop type: Initial protective stop
- Pyramiding: Disabled
The ATR is calculated using information available at the signal-candle close. The resulting distance is applied to the actual entry fill.
The stop must not be retrospectively adjusted to make the trade look better.

6.3 Partial take-profit — HOUSE: Disabled.
There is no sufficiently specified source rule for: 1R partial profit; 50% position closure; multi-stage exits; trailing take-profit; scaling out.
None of these should be attributed to TradingLab.

6.4 Time-based exit — HOUSE: No additional time-based exit in the initial research configuration.
The principal exit mechanisms are the middle-band target and initial ATR stop.
A maximum-holding-period rule can be evaluated in a separate experiment, but should not be silently introduced into the core strategy.

7. Market-regime filter
The source discusses sideways conditions and narrow Bollinger Bands as potential problems.
It does not specify a numerical threshold for identifying a squeeze.
For an implementable first version, use this HOUSE interpretation:
- BB width: (Upper − Lower) / Basis
- Width lookback: 120 completed candles
- Squeeze threshold: Lowest 20th percentile
- Action: Reject new entries when width is at or below the threshold
Codeable condition: BBWidth_t = (BBUpper_t − BBLower_t) / BBBasis_t; Squeeze_t = BBWidthPercentile(120,t) ≤ 20; AllowEntry_t = NOT Squeeze_t
This is a HOUSE quantification of the presenter's qualitative warning. The 20% threshold and 120-candle lookback are not video-sourced parameters.
The RSI behaviour during sideways markets is retained as a research observation, not given an additional subjective discretionary rule.

8. One entry vs adds / scaling
- Initial entry: One position — HOUSE
- Multiple entries into same signal: No — HOUSE
- Averaging down: Disabled — HOUSE
- Averaging up: Disabled — HOUSE
- Pyramiding: Disabled — HOUSE
- Partial position additions: Disabled — HOUSE
- Re-entry: Only after previous position closes and a new valid signal occurs — HOUSE
The available source material does not establish an adds/scaling procedure.
The selected implementation is strictly one-entry-per-trade.
A second signal while a position remains open must not create another position or increase existing exposure.

9. Variants scoped out
The following ideas are deliberately excluded from this candidate's core v1 implementation.
- Bollinger-only mean reversion — Discussed before RSI filtering — EXCLUDED
- BB + RSI long/short — Main combined setup — INCLUDED
- Bullish RSI divergence — Discussed near the end — EXCLUDED from mechanical core
- Bearish RSI divergence — No sufficiently complete symmetrical rule recovered — EXCLUDED
- Divergence-only entries — Not sufficiently specified — EXCLUDED
- MACD strategy — Separate strategy referenced in the video — EXCLUDED
- Alternative BB periods — Not established in the available source — EXCLUDED
- Alternative RSI periods — Not established — EXCLUDED
- Alternative timeframes — Not established — EXCLUDED

Divergence decision
Bullish divergence is retained as a source-documented research idea.
However, the video notes do not establish: pivot detection method; minimum pivot separation; maximum pivot separation; required RSI difference; confirmation candle; exact entry execution; a corresponding bearish divergence procedure.
Therefore, divergence is not part of the executable v1 rule set.
A future divergence experiment must have its own configuration and validation record.

10. Final consolidated v1 parameter sheet — Pinned research configuration
- Bollinger, Period: 30 — SOURCE
- Bollinger, Standard deviation: 2 — SOURCE
- Bollinger, Basis: SMA — HOUSE
- Bollinger, Price source: Close — HOUSE
- RSI, Period: 13 — SOURCE
- RSI, Upper reference: 70 — SOURCE
- RSI, Lower reference: 30 — SOURCE
- RSI, Long threshold: Below 25 — SOURCE
- RSI, Short threshold: Above 75 — SOURCE
- RSI, Calculation: Wilder's RMA — HOUSE
- Timeframe, Initial timeframe: 1H — HOUSE
- Long, Price condition: Close below lower band — HOUSE interpretation of SOURCE
- Long, RSI condition: RSI below 25 — SOURCE
- Short, Price condition: Close above upper band — HOUSE interpretation of SOURCE
- Short, RSI condition: RSI above 75 — SOURCE
- Execution, Confirmation: Completed candle — HOUSE
- Execution, Fill: Next candle open — HOUSE
- Exit, Take-profit: Middle Bollinger Band — HOUSE
- Stop, ATR period: 14 — HOUSE
- Stop, Distance: 2 × ATR — HOUSE
- Regime, Squeeze lookback: 120 bars — HOUSE
- Regime, Squeeze threshold: Lowest 20% — HOUSE
- Position, Entries per trade: One — HOUSE
- Position, Adds/scaling: Disabled — HOUSE
- Position, Averaging: Disabled — HOUSE
- Divergence, Core requirement: No — HOUSE
- Time exit, Additional time stop: Disabled — HOUSE

11. Codeable strategy specification
The following is the final deterministic interpretation for the initial Stratex research implementation.
Indicators
BB = SMA(30), 2 standard deviations, Close.
RSI = 13-period RSI, Close, Wilder's RMA.
ATR = 14-period ATR, Wilder's RMA.
Long: Close_t < BBLower_t; RSI_t < 25; Squeeze_t = False
Short: Close_t > BBUpper_t; RSI_t > 75; Squeeze_t = False
Execution: Evaluate only completed candles. Submit the order for the next candle's open. Do not use intrabar signals or lookahead data.
Position management: One position per trade. No adds. No pyramiding. No averaging. Initial stop: 2 × ATR(14). Target: middle Bollinger Band. No additional time-based exit.
Exit orders must respect the completed-candle decision and actual execution price.
Regime: Reject new entries when BB width is at or below its trailing 120-bar 20th-percentile threshold.
The squeeze filter is a HOUSE addition, not a claimed original-video setting.

12. Research limitations and interpretation
The video introduces an understandable mean-reversion concept, but it does not establish a fully specified execution and risk-management system in the material recovered here.
The main missing items are:
Exact original timeframe.
Explicit Bollinger price source and basis calculation.
Exact RSI input source and calculation implementation.
Whether band breaches require candle closes or intrabar penetration.
Mechanical profit-taking procedure.
Stop-loss placement and sizing.
Position sizing and scaling rules.
Numerical definition of sideways or compressed conditions.
Formal divergence confirmation rules.
Demonstrated backtest methodology, sample size and independently verified performance.
The introductory performance description is qualitative. It does not establish a numerical win rate or a verified trading edge. The separately referenced MACD performance claim must not be attributed to this Bollinger + RSI strategy.
The timestamped secondary summary also reports the AAPL chart as an example, but that does not establish that the parameters are optimal for cryptocurrency futures.

Final research decision
Round 17 #2 — Bollinger Band + RSI Mean Reversion: RESEARCH v1 PINNED, WITH SOURCE GAPS.
The source-supported core is:
Bollinger Bands (30, 2).
RSI (13).
Long when price is below the lower band and RSI is below 25.
Short when price is above the upper band and RSI is above 75.
Mean-reversion objective.
Caution around sideways markets and narrow bands.
Bullish divergence as an additional, non-core signal.
All unspecified execution, exit, stop-loss, timeframe, price-source and scaling decisions are explicitly HOUSE parameters.
This is a research configuration, not evidence of profitability. For Stratex, it remains a demo-only candidate for forward testing, not a live-money strategy or profit promise.
RESEARCH STATUS: SOURCE RULES EXTRACTED; HOUSE PARAMETERS PINNED; VERBATIM TRANSCRIPT AND FRAME-BY-FRAME VISUAL VERIFICATION REMAIN GAPS.

RESEARCH-END
