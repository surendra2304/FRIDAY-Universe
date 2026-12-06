# Round 18 #1 — Trend Finder Signals — Full Research Record v1
Filed: 2026-12-06 · Source: ChatGPT window, round 6, tab t3
Video: Trader's Landing, jnRLW7QemNg — "Trend Finder Signals Tested 200 Times"
Verdict: CONDITIONALLY IMPLEMENTABLE · Classification: research_only / P1_UNIVERSE / M
Note: Full verbatim timestamped transcript NOT RECOVERED (routes tried are logged in the record); no dialogue invented. Creator's "200 trades tested" treated as an UNVERIFIED CLAIM.

RESEARCH-BEGIN
ROUND 18 #1 — TREND FINDER SIGNALS
FULL RESEARCH RECORD — V1

Creator: Trader's Landing
Video: Trend Finder Signals Tested 200 Times
Video ID: jnRLW7QemNg
Published: August 13, 2021
Record version: V1
Research date: 2026-12-06
Candidate: Round 18 #1
Rank: 1
Research order: First
Cross-check: Gemini round-8: PASS-WITH-CORRECTIONS
Classification: RESEARCH_ONLY
Tier: P1_UNIVERSE
Size: M (3–6h)
Scope: Full research record from the accessible source description and indexed video information.

1. SOURCE IDENTIFICATION AND EVIDENCE STATUS
1.1 Strategy identity
The candidate is the Trader's Landing Trend Finder Signals strategy.
The video presents a trend-following indicator combination tested across 200 trades.
The creator's stated test claim is:
The strategy was tested 200 times.
That statement is treated as an UNVERIFIED CLAIM, not as independent verification.
The test result is not independently confirmed by this record.
1.2 Evidence status
Transcript recovery result: NOT RECOVERED.
The full verbatim timestamped transcript was not recovered.
The research therefore relies on:
The indexed video title.
The indexed video description.
The published video metadata.
The Gemini round-8 cross-check.
No spoken wording has been invented.
No transcript dialogue has been reconstructed.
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
YouTubeToTranscript.com | The video page could not be opened because the host blocked access. No transcript was returned.
Glasp | A preview excerpt was found, but the complete transcript was not accessible. No video-specific transcript was returned.
Filmot | The page was inaccessible. No transcript was returned.
Scribe / PickScribe | The direct video route failed to load, and the tool reported an access error.
vidIQ | NOT ATTEMPTED. The connected account has 0 credits. The transcript tool was intentionally not attempted.
2.2 Indexed description facts
The following source facts are established from the indexed video page and description. They do not establish the complete executable rule set.
The indexed video description identifies the following:
QQE Mod (Default, Mihkel00).
SSL Hybrid (Default, Mihkel00).
EMA 200 (built-in).
Timeframes: 30m and 1h.
Instrument: EUR/USD.
A long entry stack.
A short entry stack.
A stop-loss rule.
A take-profit structure.
2.3 Transcript limitation
The transcript was NOT recovered.
The indexed video description was used only to establish the strategy identity and the named indicator stack.
It cannot establish the exact entry timing, stop-price rule, re-entry rule or session filter.
Any text presented as a direct quotation is limited to the exact title, indicator names, timeframes and instrument recorded in the indexed description.
No dialogue has been invented.
No transcript wording has been reconstructed.
2.4 Description-derived rule extraction — SOURCE-DESCRIPTION ONLY
Indicator | Setting | Evidence
QQE Mod | Default, Mihkel00 | SOURCE-DESCRIPTION
SSL Hybrid | Default, Mihkel00 | SOURCE-DESCRIPTION
EMA 200 | Built-in | SOURCE-DESCRIPTION
Timeframe | 30m / 1h | SOURCE-DESCRIPTION
Instrument | EUR/USD | SOURCE-DESCRIPTION
Long entry stack | Price above EMA 200 + QQE blue bar + SSL channel blue + solid blue candle + SSL Hybrid buy signal | SOURCE-DESCRIPTION
Short entry stack | Price below EMA 200 + QQE red bar + SSL channel red + solid red candle + SSL Hybrid sell signal | SOURCE-DESCRIPTION
Stop loss | Long: below buy signal arrow. Short: above sell signal arrow. | SOURCE-DESCRIPTION
Take profit | TP1: 1R, close half. Move remaining stop to breakeven. TP2: 2R. | SOURCE-DESCRIPTION
Entry timing | UNRESOLVED | No exact timing rule recovered
Re-entry rule | UNRESOLVED | No re-entry rule recovered
Session filter | UNRESOLVED | No session filter recovered
The description does not identify a separate risk-per-trade value, a maximum position size or a maximum drawdown rule.
3. INDICATOR PINS
3.1 QQE Mod (Default, Mihkel00)
Status: SOURCE-DESCRIPTION.
The strategy uses the QQE Mod indicator.
The indexed description identifies it as:
QQE Mod (Default, Mihkel00).
The creator is Mihkel00.
The indicator is used with its Default configuration.
The exact numerical parameters were not recovered.
QQE Mod has several configurable settings.
The default values were not recovered from the accessible source.
The parameter freeze therefore remains PARTIAL.
Required freeze items:
Exact QQE Mod version.
RSI period.
Smoothing factor.
Fast QQE factor.
Threshold value.
Alert configuration.
The version and parameter values must be confirmed from the TradingView indicator page or from a direct frame inspection before implementation.
3.2 SSL Hybrid (Default, Mihkel00)
Status: SOURCE-DESCRIPTION.
The strategy uses the SSL Hybrid indicator.
The indexed description identifies it as:
SSL Hybrid (Default, Mihkel00).
The creator is Mihkel00.
The indicator is used with its Default configuration.
The exact numerical parameters were not recovered.
SSL Hybrid has several configurable settings.
The default values were not recovered from the accessible source.
The parameter freeze therefore remains PARTIAL.
Required freeze items:
Exact SSL Hybrid version.
ATR period.
ATR multiplier.
Baseline and channel settings.
Alert configuration.
The version and parameter values must be confirmed from the TradingView indicator page or from a direct frame inspection before implementation.
3.3 EMA 200
Status: SOURCE-DESCRIPTION.
The strategy uses a 200-period exponential moving average.
The indexed description identifies it as EMA 200 (built-in).
The EMA is used as a trend filter.
A long setup requires price above EMA 200.
A short setup requires price below EMA 200.
The EMA calculation source is not specified.
The standard close price is assumed as a HOUSE_PIN only.
The EMA period is frozen at 200.
3.4 Indicator interaction
The three indicators form a combined confirmation stack.
A valid long signal requires all five conditions:
Price above EMA 200.
QQE blue bar.
SSL channel blue.
Solid blue candle.
SSL Hybrid buy signal.
A valid short signal requires all five conditions:
Price below EMA 200.
QQE red bar.
SSL channel red.
Solid red candle.
SSL Hybrid sell signal.
No partial signal is sufficient.
No single indicator is sufficient.
The stack is conjunctive.
4. ENTRY RULES
4.1 Long entry — SOURCE-DESCRIPTION
LongSetup = (Price > EMA200) AND (QQE = blue bar) AND (SSL channel = blue) AND (Candle = solid blue) AND (SSL Hybrid = buy signal)
All five conditions must be satisfied.
The order of the conditions is not specified.
No hierarchy is established.
The conjunction is the only established rule.
4.2 Short entry — SOURCE-DESCRIPTION
ShortSetup = (Price < EMA200) AND (QQE = red bar) AND (SSL channel = red) AND (Candle = solid red) AND (SSL Hybrid = sell signal)
All five conditions must be satisfied.
The order of the conditions is not specified.
No hierarchy is established.
The conjunction is the only established rule.
4.3 Entry timing — UNRESOLVED
The exact entry timing was not recovered.
The following remain UNRESOLVED:
Whether the signal must be evaluated on a completed candle.
Whether intrabar entry is permitted.
Whether the entry is taken at the next candle open.
Whether the entry is taken at the signal-candle close.
The video description does not define a completed-candle rule.
The video description does not define a next-bar-open rule.
The HOUSE timing contract must be adopted before implementation:
Evaluate the signal after the candle completes.
Use the completed candle as the signal candle.
Submit the order at the following candle open.
Do not assume a fill at the signal candle's closing price.
This timing contract is HOUSE, not a source instruction.
4.4 Re-entry rule — UNRESOLVED
No re-entry rule was recovered.
The following remain UNRESOLVED:
Whether a new signal may be taken after TP1.
Whether a new signal may be taken after TP2.
Whether a new signal may be taken after a stop-loss exit.
Whether multiple positions may be open simultaneously.
The baseline HOUSE rule is:
One position per valid setup.
No second entry while a position is open.
A new signal may be evaluated only after the existing position closes.
This rule is HOUSE, not a source instruction.
4.5 Session filter — UNRESOLVED
No session filter was recovered.
The video description does not identify a trading session, a time-of-day restriction or a day-of-week restriction.
The absence of a session filter in the description must not be treated as proof that no session filter exists.
The session filter is UNRESOLVED.
5. STOP-LOSS AND TAKE-PROFIT RULES
5.1 Stop loss — SOURCE-DESCRIPTION / PARTIAL
Long stop:
Below the buy signal arrow.
Short stop:
Above the sell signal arrow.
The description states the stop location relative to the signal arrow.
It does not define the exact stop price.
5.2 Stop-loss position
The video description identifies the stop as:
Long: below the buy signal arrow.
Short: above the sell signal arrow.
The description does not state whether the stop is:
The arrow tip price.
The signal-candle low or high.
The signal-candle low or high plus a buffer.
A fixed distance below or above the arrow.
A percentage-based distance.
The exact stop price is therefore UNRESOLVED.
Rationale: The video does not define the stop price, and the only available source statement is that the stop is "below the buy signal".
5.3 Exact stop-price resolution
The following alternatives remain possible:
Arrow-tip price.
Signal-candle low.
Signal-candle low minus a buffer.
Signal-candle high.
Signal-candle high plus a buffer.
The buffer value is UNRESOLVED.
The reference candle is UNRESOLVED.
The stop price must be frozen before implementation.
The most conservative HOUSE adoption is:
Long stop: below the signal-candle low.
Short stop: above the signal-candle high.
This is a HOUSE_PIN, not a source rule.
5.4 Take-profit structure — SOURCE-DESCRIPTION
TP1:
1R.
Close half the position.
Move the remaining position's stop to breakeven.
TP2:
2R.
Close the remaining position.
The take-profit structure is:
TP1 = 1R, close 50%.
Breakeven move after TP1.
TP2 = 2R, close remaining 50%.
The R value is defined as:
R = |EntryPrice − StopPrice|
The entry and stop prices must be frozen before R can be calculated.
5.5 Breakeven definition
The description states that the remaining stop moves to breakeven after TP1.
The exact breakeven price is not defined.
The standard HOUSE adoption is:
Breakeven = EntryPrice.
The breakeven definition must be frozen before implementation.
It is a HOUSE_PIN, not a source rule.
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
6.1 Timeframes — SOURCE-DESCRIPTION
The strategy uses two timeframes:
30m.
1h.
The indexed description identifies both timeframes.
The description does not state whether the two timeframes are used simultaneously.
The description does not state whether the 1h timeframe is used as a higher-timeframe filter.
The description does not state whether the 30m and 1h signals must agree.
The timeframe relationship is UNRESOLVED.
6.2 Instrument — SOURCE-DESCRIPTION
The original test market is EUR/USD.
The indexed description identifies EUR/USD as the instrument.
The description does not state whether the strategy was tested on other instruments.
The description does not state whether the strategy is intended for other instruments.
6.3 Crypto transfer path — HOUSE
The crypto transfer path is a HOUSE decision.
Reproduce the strategy on:
BTCUSDT at 30m and 1h.
ETHUSDT at 30m and 1h.
The transfer preserves:
QQE Mod (Default, Mihkel00).
SSL Hybrid (Default, Mihkel00).
EMA 200.
The five-condition entry stack.
The stop-loss and take-profit structure.
The transfer does not claim that the creator tested the strategy on crypto.
The transfer must be independently validated before any implementation.
7. PERFORMANCE CLAIMS
7.1 Creator claims
Claim | Evidence status
"Trend Finder Signals Tested 200 Times" | CLAIM — UNVERIFIED
200 trades tested | CLAIM — UNVERIFIED
The video title states that the strategy was tested 200 times.
No test methodology was recovered.
No test results were recovered.
No win rate was recovered.
No profit factor was recovered.
No drawdown was recovered.
No trade list was recovered.
The 200-trade claim is treated as an UNVERIFIED CLAIM, not as verification.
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
QQE Mod:
Default, Mihkel00.
Exact version and parameters: PARTIAL — must be frozen before implementation.
SSL Hybrid:
Default, Mihkel00.
Exact version and parameters: PARTIAL — must be frozen before implementation.
EMA 200:
Built-in.
Period: 200.
Price source: Close — HOUSE_PIN.
8.2 Long entry
LongSetup = (Price > EMA200) AND (QQE = blue bar) AND (SSL channel = blue) AND (Candle = solid blue) AND (SSL Hybrid = buy signal)
HOUSE timing:
Complete the signal candle.
Confirm all five conditions.
Submit the order at the following candle open.
8.3 Short entry
ShortSetup = (Price < EMA200) AND (QQE = red bar) AND (SSL channel = red) AND (Candle = solid red) AND (SSL Hybrid = sell signal)
HOUSE timing:
Complete the signal candle.
Confirm all five conditions.
Submit the order at the following candle open.
8.4 Stop loss
Long stop: below the buy signal arrow.
HOUSE adoption: below the signal-candle low.
Short stop: above the sell signal arrow.
HOUSE adoption: above the signal-candle high.
The exact stop price is UNRESOLVED.
The buffer value is UNRESOLVED.
8.5 Take profit
TP1: 1R, close 50%.
Move the remaining stop to breakeven.
TP2: 2R, close remaining 50%.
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
D-02 | QQE Mod exact version and parameters not frozen. | OPEN
D-03 | SSL Hybrid exact version and parameters not frozen. | OPEN
D-04 | Exact stop price not defined (arrow tip vs candle low/high vs buffer). | OPEN
D-05 | Entry timing not established (completed-candle vs intrabar; next-bar-open vs signal-candle close). | OPEN
D-06 | Re-entry rule not established. | OPEN
D-07 | Session filter not established. | OPEN
D-08 | Timeframe relationship (30m vs 1h) not established. | OPEN
D-09 | Breakeven price definition not established. | OPEN
D-10 | Stop-loss execution convention (wick-touch vs candle-close) not established. | OPEN
D-11 | "200 trades tested" claim not independently verified. | OPEN
9.2 Defect summary
Eleven defects remain open.
The most material defects are:
The transcript was not recovered.
The indicator parameters are not frozen.
The exact stop price is not defined.
The entry timing is not established.
The concept has an identifiable and reproducible indicator stack. Most indicator defaults can be recovered from the TradingView indicator pages, and the entry and management rules are substantially mechanical. The remaining gaps are specific and closable.
10. VERDICT
10.1 Final verdict
CONDITIONALLY IMPLEMENTABLE.
The strategy is conditionally implementable because:
The indicator stack is named and identifiable.
The entry stack is conjunctive and mechanical.
The take-profit structure is defined.
The stop-loss location is defined relative to the signal arrow.
The remaining gaps are specific:
The transcript was not recovered.
The indicator parameters are not frozen.
The exact stop price is not defined.
The entry timing is not established.
The re-entry rule is not established.
The session filter is not established.
10.2 Conditions for implementation
The following must be completed before implementation:
Recover the full verbatim timestamped transcript, or confirm the rule set from the indexed description and direct frame inspection.
Freeze the QQE Mod version and parameters.
Freeze the SSL Hybrid version and parameters.
Freeze the exact stop price and buffer.
Freeze the entry timing contract.
Freeze the re-entry rule.
Establish whether a session filter exists.
Establish the 30m/1h timeframe relationship.
Freeze the breakeven price definition.
Freeze the stop-loss execution convention.
10.3 Cross-check corrections
The Gemini round-8 cross-check returned PASS-WITH-CORRECTIONS.
The corrections have been applied:
The "200 trades tested" claim is treated as UNVERIFIED CLAIM, not verification.
The indicator parameters are recorded as PARTIAL, not frozen.
The stop price is recorded as UNRESOLVED, not defined.
The entry timing is recorded as UNRESOLVED, not assumed.
The re-entry rule is recorded as UNRESOLVED, not assumed.
The session filter is recorded as UNRESOLVED, not assumed.
The timeframe relationship is recorded as UNRESOLVED, not assumed.
11. LIMITATIONS AND UNRESOLVED GAPS
11.1 Source limitations
The full verbatim timestamped transcript was not recovered.
The exact QQE Mod parameters were not recovered.
The exact SSL Hybrid parameters were not recovered.
The exact stop price was not recovered.
The exact entry timing was not recovered.
The re-entry rule was not recovered.
The session filter was not recovered.
The timeframe relationship was not recovered.
11.2 House assumptions
The following are HOUSE decisions, not source instructions:
Close price as the EMA source.
Completed-candle signal evaluation.
Next-bar-open entry execution.
One position per setup.
No adds or pyramiding.
Wick-touch stop execution.
Breakeven at entry price.
Signal-candle low/high as the stop reference.
11.3 Transcript-derived limitations
The absence of a transcript means:
No spoken rule can be quoted with a timestamp.
No indicator parameter can be confirmed from spoken text.
No entry-timing rule can be confirmed from spoken text.
No re-entry rule can be confirmed from spoken text.
No session filter can be confirmed from spoken text.
11.4 Research disposition
A few supporting details remain unresolved, so the candidate is not yet ready for a source-faithful implementation or for an unconditional backtest.
Research disposition
Retain Rank 1 and research order first. Proceed to a targeted indicator and signal-layer verification so the remaining UNRESOLVED or PARTIAL items can be closed.
Strategy | Trend Finder Signals
Creator | Trader's Landing
Video ID | jnRLW7QemNg
Rank | 1
Research order | First
Cross-check | Gemini round-8: PASS-WITH-CORRECTIONS
Classification | RESEARCH_ONLY
Tier | P1_UNIVERSE
Size | M (3–6h)
Verdict | CONDITIONALLY IMPLEMENTABLE
RESEARCH-END
