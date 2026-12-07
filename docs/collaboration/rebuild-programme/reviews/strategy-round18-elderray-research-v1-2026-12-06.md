# Round 18 #2 — Elder Ray Trend D1 — Full Research Record v1
Filed: 2026-12-06 · Source: ChatGPT window, round 6, tab t4
Video: Project Trade, BAMxEWZnIg4 — "Elder Ray Trend D1 Strategy - Part 1"
Verdict: CONDITIONALLY IMPLEMENTABLE — REVISE · Classification: research_only / P1_UNIVERSE / M
Note: Full verbatim timestamped transcript NOT RECOVERED (routes tried are logged in the record); no dialogue invented. REVISE because the trailing-stop mechanics (a core exit rule) are UNRESOLVED.

RESEARCH-BEGIN
ROUND 18 #2 — ELDER RAY TREND D1
FULL RESEARCH RECORD — V1

Creator: Project Trade
Video: Elder Ray Trend D1 Strategy - Part 1
Video ID: BAMxEWZnIg4
Published: April 23, 2023
Record version: V1
Research date: 2026-12-06
Candidate: Round 18 #2
Rank: 2
Research order: Second
Cross-check: Gemini round-8: PASS-WITH-CORRECTIONS
Classification: RESEARCH_ONLY
Tier: P1_UNIVERSE
Size: M (3–6h)
Scope: Full research record from the accessible indexed video description and metadata. No invented dialogue. No invented timestamps.

1. SOURCE IDENTIFICATION AND EVIDENCE STATUS
1.1 Strategy identity
The candidate is the Project Trade Elder Ray Trend D1 strategy.
The video is Part 1 of the Elder Ray Trend series.
The strategy is a trend-following system based on Alexander Elder's Elder Ray Index and an exponential moving average.
The description identifies the strategy as a trend strategy on the daily timeframe.
1.2 Evidence status
Transcript recovery result: NOT RECOVERED.
The complete timestamped verbatim transcript was not recovered.
The research therefore relies on:
The indexed video title.
The indexed video description.
The published video metadata.
The Gemini round-8 cross-check.
No spoken wording has been invented.
No timestamp has been invented.
1.3 Evidence labels
Label | Meaning
SOURCE | Stated in the indexed video description or video title
SOURCE_VISUAL | Supported by an identified visual element, pending required frame verification
SOURCE-DESCRIPTION | Stated in the indexed video description
HOUSE | Explicit implementation decision where the source does not establish a mechanical rule
HOUSE_PIN | House-adopted numerical or structural value, not a source statement
UNRESOLVED | Insufficient evidence to establish the original parameter or rule
CLAIM | Creator performance statement, not independently verified
2. TRANSCRIPT RECOVERY
2.1 Recovery routes attempted
Route | Result
YouTubeToTranscript.com | The tool reported that its homepage could not be reached, or the host blocked access. No transcript was returned.
Glasp | The service describes support for timestamps and transcript copying, but its video-specific transcript reader could not be opened. No transcript was returned.
Filmot | The page could not be opened. No transcript was returned.
Scribe / PickScribe | The service's search result provided the video title, creator and description. The direct video route returned an access error. The page's normal workflow requires submitting the YouTube URL through its input interface.
vidIQ | NOT ATTEMPTED. The connected account has 0 credits. The transcript tool was intentionally not attempted.
2.2 Indexed description facts
The video title uses the following exact wording:
"Elder Ray Trend D1 Strategy - Part 1"
The indexed description states:
Elder Ray Index = Bulls Power + Bears Power.
EMA period = 13.
Timeframe = Daily (D1).
Long setup: EMA 13 sloping up, Bears Power below zero, Bulls Power increasing, Bears Power increasing, buy-stop slightly above the signal candle high.
Short setup: EMA 13 sloping down, Bulls Power above zero, Bulls Power decreasing, Bears Power decreasing, sell-stop slightly below the signal candle low.
Initial stop: Long below the lowest low of the previous two candles; short above the highest high of the previous two candles.
Position split: First half fixed 1R target; second half trailing stop.
Entry timing: Stop-order trigger.
2.3 Description-derived rule extraction — SOURCE-DESCRIPTION ONLY
Indicator / Rule | Value | Evidence
Elder Ray Index | Bulls Power + Bears Power | SOURCE-DESCRIPTION
EMA | 13 | SOURCE-DESCRIPTION
Timeframe | Daily (D1) | SOURCE-DESCRIPTION
Long entry | EMA 13 up + Bears Power < 0 + Bulls Power increasing + Bears Power increasing + buy-stop slightly above signal-candle high | SOURCE-DESCRIPTION
Short entry | EMA 13 down + Bulls Power > 0 + Bulls Power decreasing + Bears Power decreasing + sell-stop slightly below signal-candle low | SOURCE-DESCRIPTION
Entry buffer | "Slightly above/below" — exact value UNRESOLVED | SOURCE-DESCRIPTION / UNRESOLVED
Initial stop | Long: below lowest low of previous two candles. Short: above highest high of previous two candles. | SOURCE-DESCRIPTION
Position split | First half 1R; second half trailing stop | SOURCE-DESCRIPTION
Trailing-stop mechanics | UNRESOLVED | No mechanics recovered
Entry timing | Stop-order trigger | SOURCE-DESCRIPTION
Re-entry rule | UNRESOLVED | No re-entry rule recovered
Session filter | UNRESOLVED | No session filter recovered
2.4 Transcript limitation
The transcript was NOT recovered.
The indexed video description was used only to establish the strategy identity and the named indicator stack.
It cannot establish the exact entry buffer, the trailing-stop mechanics, the re-entry rule or the session filter.
Any text presented as a direct quotation is limited to the exact title, indicator names, timeframes and instrument recorded in the indexed description.
No dialogue has been invented.
No transcript wording has been reconstructed.
3. INDICATOR PINS
3.1 EMA 13
Status: SOURCE-DESCRIPTION.
The strategy uses a 13-period exponential moving average.
The indexed description identifies the EMA period as 13.
The EMA is used as a trend filter.
A long setup requires EMA 13 sloping up.
A short setup requires EMA 13 sloping down.
The EMA calculation source is not specified.
The standard close price is assumed as a HOUSE_PIN only.
The EMA period is frozen at 13.
The exact slope definition is UNRESOLVED.
The description does not state whether "sloping up" means:
EMA_t > EMA_{t-1}.
EMA_t > EMA_{t-2}.
EMA angle above a threshold.
A visual slope judgment.
The slope definition must be frozen before implementation.
The most conservative HOUSE adoption is:
EMA_t > EMA_{t-1}.
This is a HOUSE_PIN, not a source rule.
3.2 Elder Ray Index — Bulls Power and Bears Power
Status: SOURCE-DESCRIPTION.
The Elder Ray Index consists of two histograms:
Bulls Power.
Bears Power.
The indexed description identifies the Elder Ray Index as the second indicator and describes its two power components by name.
The description does not state the exact indicator implementation.
The description does not state the data source.
The standard Elder Ray formulas are:
Bulls Power = High − EMA13.
Bears Power = Low − EMA13.
These formulas are consistent with the Elder Ray definition documented by TradingView and other technical-analysis references.
They are recorded here as the standard definition, not as a confirmed creator statement.
The implementation must be frozen before use:
Exact indicator version.
Data source.
Price source for the EMA.
Histogram calculation method.
The version and implementation must be confirmed from the TradingView indicator page or from a direct frame inspection before implementation.
3.3 Elder Ray trend logic
The long setup requires:
EMA 13 sloping up.
Bears Power below zero.
Bulls Power increasing.
Bears Power increasing.
The short setup requires:
EMA 13 sloping down.
Bulls Power above zero.
Bulls Power decreasing.
Bears Power decreasing.
The "increasing" and "decreasing" conditions are not defined in the description.
The following remain UNRESOLVED:
Whether "increasing" means value_t > value_{t-1}.
Whether "increasing" requires two consecutive increases.
Whether "increasing" is a visual judgment.
The most conservative HOUSE adoption is:
value_t > value_{t-1}.
This is a HOUSE_PIN, not a source rule.
4. ENTRY RULES
4.1 Long entry — SOURCE-DESCRIPTION
LongSetup = (EMA13 sloping up) AND (Bears Power < 0) AND (Bulls Power increasing) AND (Bears Power increasing) AND (buy-stop slightly above signal-candle high)
All five conditions must be satisfied.
The order of the conditions is not specified.
No hierarchy is established.
The conjunction is the only established rule.
4.2 Short entry — SOURCE-DESCRIPTION
ShortSetup = (EMA13 sloping down) AND (Bulls Power > 0) AND (Bulls Power decreasing) AND (Bears Power decreasing) AND (sell-stop slightly below signal-candle low)
All five conditions must be satisfied.
The order of the conditions is not specified.
No hierarchy is established.
The conjunction is the only established rule.
4.3 Entry buffer — UNRESOLVED
The description states that the buy-stop is placed "slightly above" the signal-candle high.
The description states that the sell-stop is placed "slightly below" the signal-candle low.
The exact buffer value is UNRESOLVED.
The following remain UNRESOLVED:
Whether the buffer is a fixed price distance.
Whether the buffer is a percentage of price.
Whether the buffer is an ATR-based distance.
Whether the buffer is a tick-based distance.
The buffer must be frozen before implementation.
The most conservative HOUSE adoption is:
Buffer = 0 (stop at the signal-candle high/low exactly).
This is a HOUSE_PIN, not a source rule.
4.4 Entry timing — SOURCE-DESCRIPTION
The entry uses a stop order.
The stop order is triggered when price reaches the buy-stop or sell-stop level.
The order is not a market order at the signal-candle close.
The order is not a limit order.
The stop-order trigger behaviour is:
The buy-stop is placed above the signal-candle high.
The sell-stop is placed below the signal-candle low.
The order is triggered when price trades at or through the stop level.
The exact fill behaviour is UNRESOLVED.
The following remain UNRESOLVED:
Whether the fill is at the stop price exactly.
Whether the fill is at the next available price after the stop is triggered.
Whether gaps are handled.
The HOUSE execution contract is:
Model a gap through the trigger price as an execution at the first available executable price, rather than assuming a fill at the stop price.
This is a HOUSE decision, not a source instruction.
4.5 Re-entry rule — UNRESOLVED
No re-entry rule was recovered.
The following remain UNRESOLVED:
Whether a new signal may be taken after the first half exits at 1R.
Whether a new signal may be taken after the second half exits.
Whether a new signal may be taken after a stop-loss exit.
Whether multiple positions may be open simultaneously.
The baseline HOUSE rule is:
One position per valid setup.
No second entry while a position is open.
A new signal may be evaluated only after the existing position closes.
This rule is HOUSE, not a source instruction.
4.6 Session filter — UNRESOLVED
No session filter was recovered.
The video description does not identify a trading session, a time-of-day restriction or a day-of-week restriction.
The absence of a session filter in the description must not be treated as proof that no session filter exists.
The session filter is UNRESOLVED.
5. STOP-LOSS AND TAKE-PROFIT RULES
5.1 Initial stop — SOURCE-DESCRIPTION
Long stop:
Below the lowest low of the previous two candles.
Short stop:
Above the highest high of the previous two candles.
The description states the stop location relative to the previous two candles.
The stop is defined by the previous two candles, not the signal candle.
5.2 Stop-loss position
The stop is placed below the lowest low of the previous two candles for a long.
The stop is placed above the highest high of the previous two candles for a short.
The description does not state whether the stop is:
Exactly at the lowest low / highest high.
The lowest low / highest high plus a buffer.
A fixed distance below or above the extreme.
The buffer value is UNRESOLVED.
The most conservative HOUSE adoption is:
Long stop: at the lowest low of the previous two candles.
Short stop: at the highest high of the previous two candles.
This is a HOUSE_PIN, not a source rule.
5.3 Position split — SOURCE-DESCRIPTION
First half:
Fixed 1R target.
Second half:
Trailing stop.
The position is split into two halves.
The first half exits at a fixed 1R target.
The second half is managed with a trailing stop.
The R value is defined as:
R = |EntryPrice − StopPrice|
The entry and stop prices must be frozen before R can be calculated.
5.4 Trailing-stop mechanics — UNRESOLVED
The trailing-stop mechanics were not recovered.
The following remain UNRESOLVED:
Whether the trailing stop moves on candle close.
Whether the trailing stop moves intrabar.
Whether the trailing stop is based on the previous candle's low/high.
Whether the trailing stop is based on a fixed ATR distance.
Whether the trailing stop is based on the EMA.
Whether the trailing stop moves by a fixed step.
The trailing-stop update rule must be frozen before implementation.
A separate HOUSE experiment may compare candidate trailing mechanisms, but the original-source rule is not established.
The source does not explicitly resolve how partial fills, gaps and fees affect the target calculation.
5.5 First-half target execution
The first half exits at 1R.
The description does not state whether the 1R target is executed on wick-touch.
The description does not state whether the 1R target is executed on candle close.
The HOUSE execution contract is:
Use wick-touch as the initial execution convention for the 1R target.
Account for gaps and execution costs.
This is a HOUSE decision, not a source instruction.
5.6 Stop-loss execution
The stop-loss execution rule was not recovered.
The following remain UNRESOLVED:
Whether the stop is executed on wick-touch.
Whether the stop is executed on candle close.
Whether the stop is a hard stop or a mental stop.
The HOUSE execution contract is:
Use wick-touch as the initial execution convention.
Account for gaps and execution costs.
Do not retrospectively move the stop.
This is a HOUSE decision, not a source instruction.
6. TIMEFRAME AND INSTRUMENT
6.1 Timeframe — SOURCE-DESCRIPTION
The strategy uses the daily timeframe (D1).
The indexed description identifies D1 as the timeframe.
The description does not state whether other timeframes are used.
The description does not state whether a higher timeframe is used as a filter.
6.2 Instrument — SOURCE-DESCRIPTION
The original test market is not explicitly identified in the indexed description.
The description does not state whether the strategy was tested on forex, crypto or another market.
The instrument universe is therefore UNRESOLVED from the description alone.
6.3 Crypto transfer path — HOUSE
The crypto transfer path is a HOUSE decision.
Reproduce the strategy on:
BTCUSDT daily candles.
ETHUSDT daily candles.
The transfer preserves:
EMA 13.
Elder Ray Index (Bulls Power + Bears Power).
The 1R + trailing-stop position split.
The transfer does not claim that the creator tested the strategy on crypto.
The transfer must be independently validated before any implementation.
7. PERFORMANCE CLAIMS
7.1 Creator claims
The video title and description do not state a win rate, profit factor or return figure.
No performance claim was recovered.
No test result was recovered.
No trade list was recovered.
7.2 No verified performance
No verified performance metric is established by this record.
The following are NOT established:
Win rate.
Profit factor.
Expected return.
Maximum drawdown.
Average trade duration.
Trade count by instrument.
The record does not present any performance figure as fact.
8. CODEABLE SPECIFICATION
8.1 Indicator configuration
Elder Ray Index:
Bulls Power = High − EMA13.
Bears Power = Low − EMA13.
Exact version and implementation: PARTIAL — must be frozen before implementation.
EMA 13:
Period: 13.
Price source: Close — HOUSE_PIN.
Slope definition: EMA_t > EMA_{t-1} — HOUSE_PIN.
8.2 Long entry
LongSetup = (EMA13 sloping up) AND (Bears Power < 0) AND (Bulls Power increasing) AND (Bears Power decreasing? No — Bears Power increasing) AND (buy-stop slightly above signal-candle high)
[As delivered: LongSetup = (EMA13 sloping up) AND (Bears Power < 0) AND (Bulls Power increasing) AND (Bears Power increasing) AND (buy-stop slightly above signal-candle high)]
HOUSE timing:
Stop-order trigger at the buy-stop level.
Buffer: 0 — HOUSE_PIN.
8.3 Short entry
ShortSetup = (EMA13 sloping down) AND (Bulls Power > 0) AND (Bulls Power decreasing) AND (Bears Power decreasing) AND (sell-stop slightly below signal-candle low)
HOUSE timing:
Stop-order trigger at the sell-stop level.
Buffer: 0 — HOUSE_PIN.
8.4 Initial stop
Long stop: below the lowest low of the previous two candles.
HOUSE adoption: at the lowest low.
Short stop: above the highest high of the previous two candles.
HOUSE adoption: at the highest high.
8.5 Position split
First half: 1R fixed target.
Second half: trailing stop — mechanics UNRESOLVED.
R = |EntryPrice − StopPrice|
8.6 Position management
One position per valid setup.
No second entry while a position is open.
No adds.
No pyramiding.
No averaging.
A new signal may be evaluated only after the existing position closes.
8.7 Risk parameters — HOUSE
Risk per trade: 0.1% — HOUSE.
Portfolio heat: 2% — HOUSE.
Daily breaker: 3% — HOUSE.
Leverage: ≤3x — HOUSE.
Demo only.
These are house risk parameters, not source instructions.
9. DEFECTS
9.1 Defect list
Defect | Description | Status
D-01 | Full verbatim timestamped transcript not recovered. | OPEN
D-02 | Elder Ray exact version and implementation not frozen. | OPEN
D-03 | EMA 13 slope definition not established. | OPEN
D-04 | "Increasing" / "decreasing" definitions for Bulls/Bears Power not established. | OPEN
D-05 | Exact entry buffer ("slightly above/below") not defined. | OPEN
D-06 | Trailing-stop mechanics not established. | OPEN
D-07 | Stop buffer (at the extreme vs beyond it) not established. | OPEN
D-08 | Re-entry rule not established. | OPEN
D-09 | Session filter not established. | OPEN
D-10 | Original test instrument not identified. | OPEN
D-11 | Stop-order fill behaviour (gap handling) not established. | OPEN
D-12 | First-half 1R target execution convention (wick-touch vs candle-close) not established. | OPEN
9.2 Defect summary
Twelve defects remain open.
The most material defects are:
The transcript was not recovered.
The trailing-stop mechanics are not established.
The entry buffer is not defined.
The EMA slope definition is not established.
The concept is recognisable and substantially mechanical. The remaining gaps are specific and closable, but the trailing stop is a core management rule and its absence is material.
10. VERDICT
10.1 Final verdict
CONDITIONALLY IMPLEMENTABLE — REVISE.
The strategy is conditionally implementable because:
The indicator stack is named and identifiable.
The entry stack is conjunctive and mechanical.
The initial stop is defined relative to the previous two candles.
The position split is defined.
The remaining gaps are material:
The transcript was not recovered.
The trailing-stop mechanics are not established.
The entry buffer is not defined.
The EMA slope definition is not established.
The "increasing" / "decreasing" definitions are not established.
The verdict is REVISE because the trailing stop is a core exit rule and its mechanics are UNRESOLVED.
10.2 Conditions for implementation
The following must be completed before implementation:
Recover the full verbatim timestamped transcript, or confirm the rule set from the indexed description and direct frame inspection.
Freeze the Elder Ray version and implementation.
Freeze the EMA 13 slope definition.
Freeze the "increasing" / "decreasing" definitions.
Freeze the exact entry buffer.
Freeze the trailing-stop mechanics.
Freeze the stop buffer.
Freeze the re-entry rule.
Establish whether a session filter exists.
Identify the original test instrument.
Freeze the stop-order fill behaviour.
Freeze the first-half 1R target execution convention.
10.3 Cross-check corrections
The Gemini round-8 cross-check returned PASS-WITH-CORRECTIONS.
The corrections have been applied:
The entry buffer is recorded as UNRESOLVED, not assumed.
The trailing-stop mechanics are recorded as UNRESOLVED, not assumed.
The EMA slope definition is recorded as UNRESOLVED, not assumed.
The "increasing" / "decreasing" definitions are recorded as UNRESOLVED, not assumed.
The original test instrument is recorded as UNRESOLVED, not assumed.
11. LIMITATIONS AND UNRESOLVED GAPS
11.1 Source limitations
The full verbatim timestamped transcript was not recovered.
The exact Elder Ray implementation was not recovered.
The EMA 13 slope definition was not recovered.
The "increasing" / "decreasing" definitions were not recovered.
The exact entry buffer was not recovered.
The trailing-stop mechanics were not recovered.
The stop buffer was not recovered.
The re-entry rule was not recovered.
The session filter was not recovered.
The original test instrument was not recovered.
11.2 House assumptions
The following are HOUSE decisions, not source instructions:
Close price as the EMA source.
EMA_t > EMA_{t-1} as the slope definition.
value_t > value_{t-1} as the "increasing" definition.
Buffer = 0 as the entry buffer.
Stop at the previous-two-candle extreme.
One position per setup.
No adds or pyramiding.
Wick-touch stop execution.
Wick-touch 1R target execution.
Gap fill at the first available executable price.
11.3 Transcript-derived limitations
The absence of a transcript means:
No spoken rule can be quoted with a timestamp.
No indicator implementation can be confirmed from spoken text.
No entry-buffer value can be confirmed from spoken text.
No trailing-stop mechanic can be confirmed from spoken text.
No re-entry rule can be confirmed from spoken text.
No session filter can be confirmed from spoken text.
11.4 Research disposition
The available source material establishes a recognisable and substantially mechanical trading system, but the trailing-stop mechanics are a core management rule and remain UNRESOLVED. The candidate is not yet ready for a source-faithful implementation or for an unconditional backtest.
Research disposition: Retain Round 18 #2 at Rank 2 and research order second. Proceed with the indicator and signal-layer verification so the remaining UNRESOLVED and PARTIAL items can be closed.
Strategy | Elder Ray Trend D1
Creator | Project Trade
Video ID | BAMxEWZnIg4
Rank | 2
Research order | Second
Cross-check | Gemini round-8: PASS-WITH-CORRECTIONS
Classification | RESEARCH_ONLY
Tier | P1_UNIVERSE
Size | M (3–6h)
Verdict | CONDITIONALLY IMPLEMENTABLE — REVISE
RESEARCH-END
