# STRATEX STRATEGY RESEARCH — ROUND 16 FULL RESEARCH v1 (ChatGPT lane 0330388d)
Filed: 2026-12-06 (IST, main chat). Winner: Parabolic SAR + 200 EMA (Data Trader, rr8gRzM4Ngk), cross-check corrections applied as PINS. Extraction basis honestly recorded in the document: two agreeing timestamped transcripts + sampled frames; the FRIDAY connector contributed metadata only. Demo-only; all source performance figures are CLAIMs.

# STRATEX STRATEGY RESEARCH — ROUND 16 FULL RESEARCH v1
## Winner only: Parabolic SAR + 200 EMA
## Video rr8gRzM4Ngk — Data Trader

**Demo-only research. Never promise profit. Every performance figure in the source is a CLAIM, not a fact. No live trading, no account, no order and no payment was involved in this research.**

---

## 1. SOURCE IDENTIFICATION — WHAT WAS ACTUALLY WATCHED / READ

**Source video (the only source for the rule set)**
- Title: "BEST Parabolic SAR Indicator Strategy for Daytrading Crypto, Forex & Stocks (High Profit Strategy)"
- Creator / channel: Data Trader (verified), 943k subscribers at time of check
- Video ID: `rr8gRzM4Ngk`
- URL: https://www.youtube.com/watch?v=rr8gRzM4Ngk
- Published: 3 September 2021 (YouTube "Video details": 3 Sept 2021)
- Duration: 10 minutes 54 seconds (10:54)
- Views / likes at check on 6 Dec 2026: 332,874 views; 7,199 likes; 133 comments
- Platform shown on screen: TradingView charts, OANDA data
- Round 16 context (from the assignment, not from the video): this video was ranked #1 in the Round 16 shortlist, ahead of (2) MACD + 200 EMA — rf_EQvubKlk by TradingLab, and (3) Keltner Channel strong-trend — iAgRoQFIqVE by TopDogTrading. An independent Gemini cross-check PASSED all three WITH CORRECTIONS and confirmed #1 as the winner. This document covers the WINNER ONLY.

**What was actually watched / read — transcript coverage**
- Full transcript, 00:00:00–00:10:53, read in full from YouTubeToTranscript.com (https://youtubetotranscript.com/transcript?v=rr8gRzM4Ngk) with timestamps ON.
- Cross-checked against YouTube's own native transcript ("Show transcript" panel on the watch page). The two transcripts agree word-for-word, including timestamps, apart from auto-caption spellings ("parabolic star" for Parabolic SAR). That agreement is the transcript-verification basis for every timestamp below.
- Video frames were visually sampled at 3:22, 4:22–4:47, 5:32, 6:41, 7:11 and 8:31, to read the chart header (symbol / timeframe), the on-screen step labels, and the "Long/Buy", "Short/Sell" and "200 EMA" annotations. The video was not watched linearly second-by-second; every spoken rule below is taken from the complete timestamped transcript, and every chart fact is taken from a sampled frame named in the pin.
- Video description read in full (expanded "…more"). It says: "In this video, I'm revealing the best strategy that you can use with the Parabolic SAR indicator, The Parabolic SAR or also known as the Parabolic Stop & Reverse, is a simple to use trend indicator that does a very good job of providing us with both Entry & Exit signals." It also links an Excel sheet "I used for back testing" (MediaFire link, truncated in the page view). No backtest results, win rate, return or trade count appear in the description.
- Chapters (YouTube): Intro 0:00; High Winrate Parabolic SAR Strategy 0:14; Parabolic SAR Strategies 1:47; Step 1. Identify the long term trend 3:54; Parabolic SAR Divergence 7:06; Cryptocurrency market 9:45.

**FRIDAY x Claude x ChatGPT connector — attempt, honestly recorded**
- Bridge endpoint: https://friday-universe.duckdns.org/bridge/mcp
- Direct browser GET to that endpoint returned: "406 Not Acceptable — This MCP server only supports Streamable HTTP transport. Please use Accept: text/event-stream for SSE-based MCP communication." That is the expected response for an MCP endpoint in a plain browser GET, not a transcript source.
- In ChatGPT (signed in, chat "Fetch Strategy Rules", https://chatgpt.com/c/6b14649d-015c-83ec-a445-ff800baffa56), I asked ChatGPT to use the FRIDAY connector to fetch the transcript for rr8gRzM4Ngk and extract the rules with timestamps. ChatGPT replied that it could access the FRIDAY connector namespace, but "its available tools do not expose a YouTube transcript-fetch operation" and "the direct YouTube watch-page request also failed". It verified only the video metadata (title, Data Trader, published 3 September 2021, description mentioning Parabolic SAR entry/exit signals and an Excel backtesting spreadsheet) and deliberately left every trading rule "Unavailable / Not disclosed on accessible page", concluding "Extraction status: INCOMPLETE — do not implement as a strategy specification."
- No FRIDAY entry was visible in ChatGPT's "More" menu (only Images, Maps, GPTs, Figma, vidIQ). The FRIDAY route therefore contributed metadata only. The rule extraction in this document does NOT rest on ChatGPT/FRIDAY; it rests on the two agreeing transcripts and the sampled video frames above. No rule below is taken from ChatGPT.

**Scope boundary**
- The video teaches THREE things: (a) the naive SAR-only strategy, which it criticises; (b) the Parabolic SAR + 200 EMA strategy — the Round 16 winner, the subject of this document; (c) a separate Parabolic SAR divergence strategy (7:06–9:35). Only (b) is the primary rule set. (a) is recorded as REJECTED. (c) is recorded separately in §2 (P24) and is NOT part of the primary implementation.
- The first ~10 seconds and the last ~1 minute are a Bitget sponsorship. Sponsor claims are listed in §6 as sponsor CLAIMS, not strategy rules.

---

## 2. COMPLETE RULE SET — NUMBERED PINS

Label key: **SOURCE** = the presenter says / shows it in the video, with a timestamp. **HOUSE/PIN** = a house/coordinator decision recorded over the source; it is NOT a source rule. **UNRESOLVED** = the video does not pin it down; no gap has been filled from general knowledge.

### P01 — Indicators used: Parabolic SAR + 200-period EMA — SOURCE
- "you need to combine the parabolic SAR with another indicator that can detect the long term trend … an example of that would be the 200 period exponential moving average" — 3:35–3:52.
- Application: "go to the indicator section type in parabolic and click the one that says parabolic SAR" — 0:28–0:36. The EMA is added the same way (named, not shown step-by-step).
- No other indicator is part of the winner. No RSI, MACD, volume or ATR filter is stated.

### P02 — Parabolic SAR settings: "leave it as the default settings" — SOURCE (wording); numeric values UNRESOLVED
- "for the settings i prefer to leave it as is, use the default settings" — 0:36–0:43.
- The video does NOT state any numbers. AF start 0.02 / increment 0.02 / maximum 0.2 are the standard TradingView Parabolic SAR defaults, not words spoken in the video. Do not quote them as a SOURCE statement. For implementation, use the platform default and label the numeric values as "platform default, not stated in the video" — see §4.
- No SAR setting is ever changed on screen in the sampled frames.

### P03 — Reading the SAR dots: below candle = uptrend; above candle = downtrend — SOURCE
- "if the dots are positioned below the candle it indicates that the current market is on an uptrend and if the dots are positioned above the candle it indicates that the market is on a downtrend" — 0:50–1:06.

### P04 — SAR dot-to-candle distance reflects trend strength — SOURCE (qualitative only, not codeable as a threshold)
- "the distance between the dot and the candle also reflects how strong the trend is — the further the dot is away from the candle the stronger the trend" — 1:06–1:14; illustrated 1:14–1:39 (distance widens as momentum gains, narrows as momentum weakens, then the dot switches above the candle = trend reversed to the downside).
- No distance number, ratio or threshold is given. It cannot be coded as an entry/exit condition. UNRESOLVED as a filter.

### P05 — Trend filter, long side: price above the 200 EMA = long-term trend up — SOURCE
- "the first step is you want to identify the long-term trend and you can do that by looking at the position of the price relative to the 200 EMA … if the price is above the 200 EMA it indicates that the long term trend is up" — 3:52–4:09 (Chapter 4, "Step 1. Identify the long term trend", starts 3:54).

### P06 — Trend filter, short side: price below the 200 EMA = long-term trend down — SOURCE
- "and if the price is below the 200 EMA it indicates that the long term trend is down" — 4:02–4:09, same passage as P05.

### P07 — WHICH price is compared with the 200 EMA — UNRESOLVED in the source; PIN-1 applies
- The video says only "the price is above / below the 200 EMA" (P05/P06). It never says close, open, high, low or current/tick price, and never says "on candle close".
- **PIN-1 (HOUSE/PIN): "close vs price" for the trend filter is a house decision.** Implementation: compare the candle CLOSE with the 200 EMA. This is NOT a source rule and must be labelled HOUSE/PIN wherever used. Any backtest using a different price (e.g. current price intrabar) is a different implementation and must be named as such.

### P08 — LONG entry: price above 200 EMA AND Parabolic SAR flips/moves below the candle, then take a long — SOURCE
- "now it's the same for long positions as well … here we can see that the price is above the 200 EMA indicating that the long term trend is up next you want to wait for the parabolic SAR to also show bullish momentum by waiting for it to go below the candle once this happens you take a long position" — 4:36–4:52.
- On-screen at 4:47 (AUD/JPY frame): "Long/Buy" annotation with the blue "200 EMA" line below price.
- Order matters: filter first (P05), then wait for the SAR signal in the same direction. A SAR-below-candle signal while price is below the EMA is NOT a long entry under this strategy.

### P09 — SHORT entry: price below 200 EMA AND Parabolic SAR flips/moves above the candle, then take a short — SOURCE
- "for example here we can see that the price is below the 200 EMA indicating that the long term trend is down we're waiting for the parabolic SAR to also show bearish momentum by waiting for it to go above the candle" — 4:18–4:36 (the sentence continues into the long example; the short entry is stated here, on the AUD/JPY chart at 4:22).
- On-screen at 3:22 (EUR/JPY 2h frame): "Short/Sell" annotation — that frame illustrates the earlier counter-trend problem, not this entry; do not cite it as the P09 example.

### P10 — Entry confirmation: candle close vs. intrabar SAR flip — UNRESOLVED
- The video says "wait for it to go above / below the candle … once this happens you take a [long/short] position" (P08/P09). It never says "wait for the candle to close", never says "enter intrabar as soon as the dot prints", and never says "enter at the open of the next candle".
- The SAR dot can move / flip intrabar. A developer must choose a confirmation rule and label it HOUSE/PIN. Recommended house choice (not source): enter on the close of the first candle on which, at its close, the SAR is on the trend side and the close is on the trend side of the 200 EMA. Until that pin is formally adopted, P10 stays UNRESOLVED. Do not fill it from general SAR knowledge without the HOUSE/PIN label.

### P11 — Directional exclusion: no long against a down filter, no short against an up filter — SOURCE (by construction)
- The strategy is defined as "wait for the parabolic SAR to show the same signal as the long-term trend" (4:09–4:18). Combined with P05/P06/P08/P09, only trend-aligned entries are taken. There is no stated rule for what to do with a counter-trend SAR flip (ignore it — the only reading consistent with the video). No "reverse on opposite flip" rule is stated for the primary strategy.

### P12 — The naive SAR-only entry (dot switches below = long; above = short, with no filter) — SOURCE as REJECTED, not to be implemented as the primary
- "a common strategy that is often used by beginners is to take long or short entries based on the position of the dots alone … when the dot switches to below the candle they take long positions and when the dot switches to above the candle they take short positions" — 1:54–2:08.
- The presenter then gives two problems with it (see P13 and the counter-trend problem at 3:05–3:44). It is presented to be superseded, not as the winner. Any implementation that trades SAR flips alone is NOT this strategy.

### P13 — Regime warning: SAR "only works on trending markets"; in a ranging market it shows many false signals — SOURCE (warning); no codeable range filter — UNRESOLVED
- "there are actually a couple of problems if you use the indicator alone … first … it only works on trending markets remember markets aren't always trending it can also range and when the market is ranging the parabolic SAR is constantly showing signals non-stop … it'll also show signals even when the market is not trending … every signal that the indicator displays on this ranging market ends up being a loss so in short the parabolic SAR only works when the market is trending, if the market is on a range like this it will display many false signals" — 2:08–3:05.
- The 200 EMA filter (P05/P06) is the video's only stated answer to this problem. No ranging-market definition, ATR, ADX, chop or sideways threshold is given. A developer must NOT invent one and call it SOURCE. If a range filter is added, it is HOUSE/PIN and must be named as an addition.

### P14 — PRIMARY EXIT (the video's preferred exit): stop-loss at the SAR + take-profit at 1.5× the stop-loss; exit on whichever is hit first — SOURCE
- "instead of waiting for the parabolic SAR to switch positions you can instead set a stop loss at the parabolic SAR itself … and for profit target you can set it at 1.5 times your stop loss and then all you need to do is let your trades run until the price hits one of the target" — 5:56–6:28.
- "using this exit strategy actually results in an earlier exit compared to if you waited for the dots to switch positions" — 6:20–6:28. See §3 for the full exit analysis.
- Note the wording: the exit is the pair (SL at SAR, TP 1.5× SL). Neither leg is optional in the video's presentation.

### P15 — Stop-loss, long: at the Parabolic SAR, below the entry candle — SOURCE
- "so if you enter a long position you set your stop loss below here at parabolic SAR" — 6:03–6:12, on the EUR/JPY 1h chart (frame at 6:41).
- Exact placement: "at the parabolic SAR itself" — i.e. at the SAR dot value. No buffer, no offset in pips/points, no "below the dot by X" is stated. UNRESOLVED: whether the stop is the SAR value at entry (fixed) or the SAR value as it moves (see P19). The video's words "set a stop loss at the parabolic SAR itself" + "let your trades run until the price hits one of the target" read most naturally as a stop set at entry, but the video does not say "do not move it" or "move it with the SAR". That ambiguity is recorded, not resolved by assumption.

### P16 — Stop-loss, short: at the Parabolic SAR, above the entry candle — SOURCE (divergence section) / implied by symmetry in the main section
- In the main SAR + 200 EMA section the presenter works the long example only; a short stop is not separately spoken there. In the divergence section he states the same stop rule for a short: "now for your stop loss you can place it at the parabolic SAR" — 9:28–9:35, for a short after a bearish divergence.
- Label honestly: short stop-at-SAR is SOURCE in the video as a whole, but for the primary (non-divergence) strategy it rests on symmetry with P15, not on a separately spoken short example. A developer implementing a short stop at the entry-time SAR value should note that basis.

### P17 — Take-profit: 1.5 times the stop-loss — SOURCE
- Main strategy: "for profit target you can set it at 1.5 times your stop loss" — 6:12–6:20.
- Repeated identically for the divergence trades: "set your profit target at 1.5 times your stop loss" — 8:45–8:52 (long) and 9:28–9:35 (short).
- Interpretation note (not a separate rule): "1.5 times your stop loss" is read as 1.5× the stop-loss DISTANCE (entry − SL for a long; SL − entry for a short), giving a 1.5:1 reward-to-risk per trade. The video does not spell out the distance arithmetic; that is the only coherent reading of "1.5 times your stop loss" as a price target, and it should be stated as an interpretation in the code, not quoted as the presenter's words.
- No partial profit-taking, no trailing target and no second target are stated. UNRESOLVED / not in the source.

### P18 — Exit on the opposite SAR flip (wait for the SAR to switch positions, then exit) — SOURCE as the common exit, REJECTED by the presenter — VARIANT only, never the primary
- "one of the most common ways that traders use it as an exit strategy is by simply waiting for the parabolic SAR to switch positions … you can let the trades run until the parabolic SAR switches positions so once it switches you can exit your trade" — 5:09–5:40. Long example: "here we can see that the price is above the 200 EMA while the parabolic SAR is below the candle and according to the strategy this would be your long entry now for your exit strategy you can let the trades run until the parabolic SAR switches positions" — 5:17–5:40.
- **PIN-3 (HOUSE/PIN, applied as instructed): exit on the opposite SAR flip is the video's REJECTED exit — demote it to a named VARIANT, never the primary exit.** See §3.
- The presenter's rejection: "however by doing this notice that the price had already made a significant downwards movement before the parabolic SAR displayed the exit signal meaning that you already lost a portion of your profits because of the late exit signal" — 5:40–5:56.

### P19 — Trailing stop — NOT a source rule; HOUSE/PIN if used at all, or delete it
- **PIN-2 (HOUSE/PIN, applied as instructed): a trailing stop is HOUSE/PIN if used at all — or delete it; it is not a source rule.**
- The video never says "move the stop loss as the SAR moves", never says "trail", and never shows a stop being moved. The primary exit (P14) is a fixed stop at the entry-time SAR plus a 1.5× target. A trailing stop must NOT appear in the primary specification. If a later test wants a trailing variant, it must be a separately named HOUSE/PIN variant, with its own update rule (e.g. update SL to each new SAR dot) stated as a house choice.

### P20 — Stop discretion: if the SAR is "too far", you "can just adjust it depending on your personal risk tolerance" — SOURCE (the discretion is stated); implementation PIN-4 applies
- "now there are times where the parabolic SAR is placed too far from the candle like in this example here we can see that the parabolic SAR is way below the candle so if you set your stop loss all the way down here you'll be risking a huge amount if the trade ends up being a loss so if you think that the stop loss is placed way too far you can just adjust it depending on your personal risk tolerance" — 6:28–6:53.
- **PIN-4 (HOUSE/PIN, applied as instructed): stop discretion is recorded; the implementation tests stop-at-SAR only.** That means: the discretionary adjustment is a SOURCE statement about what a discretionary trader may do, but it is NOT codeable (no "too far" distance, no adjustment formula is given) and it is EXCLUDED from the tested implementation. A test that allowed discretionary stop moves would not be testing the video's rule. Record P20 as SOURCE-discretion / NOT-IMPLEMENTED in the primary test.

### P21 — Timeframe — UNRESOLVED in speech; visual charts vary; PIN-5 applies with a verification flag
- The presenter NEVER states a timeframe in the spoken transcript (0:00–10:53). No "use the 15-minute chart", "use the 1-hour chart" or any other timeframe instruction occurs.
- Corroboration: multiple viewers ask in the comments "what time frame is best to use this on", "in which time frame i can use this strategy?", "What time frame should I used when making this ANALYSIS?", "on which chart timeframe we should use this to work better" — the question is unanswered in the video.
- Visual sampling (frames actually seen in this research):
  - 3:22 — Euro / Japanese Yen · 2h · OANDA
  - 4:22–4:47 — Australian Dollar / Japanese Yen · 1 · OANDA (header token reads "1"; the time axis is in minutes, 04:35–05:15, so this is an intraday chart, not a daily chart)
  - 5:32 — U.S. Dollar / Japanese Yen · 1h · OANDA
  - 6:41 and 7:11 — Euro / Japanese Yen · 1h · OANDA (the stop-loss / take-profit example)
  - 8:31 — U.S. Dollar / Japanese Yen · 1h · OANDA, line chart (divergence example)
- **PIN-5 (HOUSE/PIN, applied as instructed, with a verification flag): the 15-minute timeframe is a HOUSE/PIN adaptation. State both: the house adaptation is 15-minute; the video's worked-example chart was recorded in the assignment as EUR/JPY 45-minute.**
- **VERIFICATION FLAG on the 45-minute half of PIN-5:** in the six frames sampled in this direct check I did NOT see a 45-minute chart. The EUR/JPY frames I saw were 1h (6:41, 7:11) and 2h (3:22). A 45-minute chart may occur at a moment I did not sample, or the 45-minute record may be mistaken. Either way, "EUR/JPY 45-minute" is NOT confirmed as SOURCE by this research and must not be presented as verified. The SOURCE position is: timeframe UNRESOLVED; charts shown vary (1 / 1h / 2h as above). The 15-minute choice remains HOUSE/PIN either way.

### P22 — Instruments shown / claimed — SOURCE (title claim) vs. visual evidence
- Title CLAIM: "for Daytrading Crypto, Forex & Stocks". The spoken video says the crypto market "have begun trending lately which means it is the perfect time to trade using the parabolic SAR" (9:42–9:50), in the sponsorship segment.
- Charts actually shown in the sampled frames are FOREX ONLY: AUD/JPY, USD/JPY, EUR/JPY (all OANDA, TradingView). No crypto chart and no stock chart was seen in the sampled frames, and no specific crypto pair or stock is named in the transcript.
- Implementation consequence: the strategy as shown is demonstrated on forex (JPY pairs). Extending it to crypto or stocks is an extrapolation of the title CLAIM, not a demonstrated SOURCE rule. Instrument universe for a test must be stated as a HOUSE/PIN choice.

### P23 — Risk per trade, position sizing, heat / breaker / leverage — UNRESOLVED in the source; HOUSE risk applies
- The video states NO risk percentage, NO position-size formula, NO maximum number of concurrent trades, NO daily loss limit and NO leverage. The only risk-related statement is P20 (discretionary stop adjustment, "personal risk tolerance").
- **House risk (always, from the assignment): 0.1% risk per trade, heat cap 2%, daily breaker 3%, max leverage 3x, demo only.** These are HOUSE/PIN risk controls, not source rules. Position size is therefore derived as: size = (0.1% of demo equity) / (entry − stop distance), subject to the heat cap, daily breaker and leverage cap. That formula is a house construction, not a video statement.

### P24 — Parabolic SAR divergence strategy (7:06–9:35) — SOURCE, but SEPARATE from the winner; NOT part of the primary rule set
- Definition: "a parabolic SAR divergence is when the price is moving in the opposite direction of the indicator" — 7:06–7:15. "usually if the price is heading upwards the parabolic SAR will follow that direction … similarly if the price is heading downwards the parabolic SAR will follow that direction … however there are times where they move in the opposite direction instead … this is what's called a divergence and usually when a divergence has been formed it may indicate that the trend will form a continuation giving you a possible trade opportunity" — 7:15–7:48.
- Method: "change my chart type into a line chart next you want to find instances where the parabolic SAR is moving in the opposite direction of the price" — 7:48–8:04.
- Bullish divergence: SAR heading downwards but price heading upwards = divergence; "look at the direction of the price as the divergence is forming … price is heading upwards meaning this is a bullish divergence" — 8:04–8:29. Confirmation: "after the bullish divergence has been formed you want to further confirm the bullish momentum by waiting for the parabolic SAR to switch below the price so once this happens you enter a long position … for your stop loss you can place it at the parabolic SAR and set your profit target at 1.5 times your stop loss" — 8:29–8:52.
- Bearish divergence: SAR heading upwards but price heading downwards; price moving downwards as the divergence forms = bearish divergence; confirm by "waiting for the parabolic SAR to go above the candle so once this happens [take a short] … for your stop loss you can place it at the parabolic SAR and set your profit target at 1.5 times your stop loss … and as you can see this trade ended up being profitable" — 9:02–9:35.
- Status: SOURCE as a second strategy in the same video, but OUT OF SCOPE for the Round 16 winner implementation (Parabolic SAR + 200 EMA). Do not merge its divergence condition into P08/P09. If it is ever tested, it is a separate, named variant with its own pins.

### P25 — Re-entry, pyramiding, multiple concurrent signals, session / time-of-day filter, news filter — UNRESOLVED
- None of these is stated in the video. No rule says "take every signal", "take only the first signal after the filter aligns", "add to a winner" or "do not trade at [time]". A developer must choose and label each as HOUSE/PIN, or leave it as "take every qualifying signal, one position per instrument at a time" as an explicit house assumption (see §4). Do not present any of these as SOURCE.

### P26 — Backtesting / Excel sheet — SOURCE that a sheet exists; results UNRESOLVED
- Description: "Download the Excel Sheet I used for back testing" (MediaFire link). The video itself shows no backtest table, no trade list, no win-rate number and no equity curve. The sheet was not downloaded or verified in this research (it is a third-party file link, not part of the transcript). No performance figure from it can be quoted. UNRESOLVED.

---

## 3. EXIT-RULE ANALYSIS — PRIMARY vs. THE REJECTED VARIANT

**Primary exit — stop at SAR + 1.5× target (P14–P17) — SOURCE, preferred by the presenter**
- How it works: on entry, set the stop-loss at the Parabolic SAR dot (P15/P16) and the take-profit at 1.5× the stop-loss distance (P17). "Let your trades run until the price hits one of the target" (6:20–6:28). The trade therefore ends in exactly one of two ways: stopped out at the SAR, or target hit at 1.5R. There is no third, time-based or indicator-based exit in the primary rule.
- Why the presenter prefers it: "using this exit strategy actually results in an earlier exit compared to if you waited for the dots to switch positions" (6:20–6:28). Earlier here means the loss is capped at the SAR and the win is banked at the target, rather than waiting for the lagging flip.
- What it is NOT: it is not a trailing stop (P19). The video never instructs moving the stop. A fixed stop at the entry-time SAR value is the primary reading; if a developer instead updates the stop to each new SAR dot, that is a trailing-stop variant and must be labelled HOUSE/PIN (PIN-2).

**Rejected / variant exit — wait for the opposite SAR flip (P18) — SOURCE as a common method, REJECTED by the presenter**
- How it works: enter long (price above 200 EMA, SAR below candle), then "let the trades run until the parabolic SAR switches positions so once it switches you can exit your trade" (5:26–5:40). The same logic in reverse for a short.
- Why the presenter rejects it: "by doing this notice that the price had already made a significant downwards movement before the parabolic SAR displayed the exit signal meaning that you already lost a portion of your profits because of the late exit signal" (5:40–5:56). The flip is lagging: the SAR only switches after price has already moved against the position.
- Status — **PIN-3: exit on the opposite SAR flip is the video's REJECTED exit — demote it to a named VARIANT, never the primary exit.** Name it "VARIANT-EXIT-FLIP" if it is tested at all. A test that used the flip as its exit would be testing the exit the video criticises, not the video's preferred exit, and its results must not be reported as the winner's results.
- The naive SAR-only entry (P12) and the flip exit are a matched pair in the video: both are "common" practice, both are criticised, and both are replaced — the entry by the 200 EMA filter, the exit by the SAR stop + 1.5× target. Do not mix them: do not pair the filtered entry with the rejected exit in the primary test.

**Interaction with P20 (stop discretion)**
- P20 is the presenter's only qualification of the primary exit: if the SAR is "way below the candle" the stop would be "all the way down here" and "you'll be risking a huge amount if the trade ends up being a loss". His remedy is discretionary ("you can just adjust it depending on your personal risk tolerance", 6:35–6:53). That remedy is unquantified and therefore untestable as stated. PIN-4 resolves it for implementation: record the discretion, test stop-at-SAR only. A trade whose SAR stop is very wide is therefore a large-distance, small-size trade under the house 0.1% risk rule (P23) — the position size shrinks; the stop itself does not move. That is a house consequence, not a video instruction.

**Exit summary table**
| Exit | Status | Basis |
|---|---|---|
| Stop-loss hit at entry-time SAR | PRIMARY | SOURCE 5:56–6:20 |
| Take-profit hit at 1.5× SL distance | PRIMARY | SOURCE 6:12–6:20 |
| Opposite SAR flip | VARIANT-EXIT-FLIP only, REJECTED | SOURCE 5:09–5:56, PIN-3 |
| Trailing stop (move SL with SAR) | NOT SOURCE; HOUSE/PIN variant only, or deleted | PIN-2 |
| Discretionary stop adjustment | SOURCE statement; NOT implemented in primary test | SOURCE 6:35–6:53, PIN-4 |
| Time-based / indicator-based exit other than above | Not stated | UNRESOLVED |

---

## 4. CODEABLE SPECIFICATION SUMMARY — FOR A DEVELOPER, WITHOUT RE-WATCHING THE VIDEO

**Instruments / data**
- Indicators: Parabolic SAR (platform default settings; video: "leave it as the default settings", 0:36–0:43; numeric AF 0.02 / 0.02 / 0.2 NOT stated in the video — use the TradingView default and record that the numbers are a platform default, not a SOURCE quote) + 200-period EMA.
- Universe: HOUSE/PIN choice. Video demonstrates forex JPY pairs only (AUD/JPY, USD/JPY, EUR/JPY, OANDA). Title claims crypto/forex/stocks — that is a CLAIM, not a demonstrated universe.
- Timeframe: HOUSE/PIN — 15-minute (PIN-5). The video does not state a timeframe; its charts show "1", 1h and 2h. Do not hard-code 45-minute as a SOURCE fact (see the verification flag in P21).

**State, per instrument, per bar (HOUSE/PIN choices flagged)**
- `ema200` = EMA(close, 200) — period 200 is SOURCE (3:44); the price series the EMA is computed on is the chart's standard close series (standard platform behaviour; not separately stated in the video).
- `sar` = Parabolic SAR value for the bar (default settings).
- `sar_below` = sar < low of the bar (dot below the candle); `sar_above` = sar > high of the bar (dot above the candle). The video speaks of dots "below / above the candle" (P03) without defining high/low vs. close; using the candle's high/low is the literal reading of "below/above the candle".
- Trend filter (PIN-1 HOUSE/PIN: use CLOSE): `trend_up = close > ema200`; `trend_down = close < ema200`. Equality (close == ema200) is UNRESOLVED — no signal on equality is the safe house choice; record it.

**Entry — long**
```
IF trend_up (close > ema200)              # SOURCE P05, comparison price HOUSE/PIN P07
AND sar flips to below the candle         # SOURCE P08
   (sar_above on the previous bar AND sar_below on this bar,
    or, if no flip is required, sar_below on this bar after having been above)
THEN enter LONG at the next bar's open    # entry price / timing: HOUSE/PIN — see P10
```
**Entry — short (mirror)**
```
IF trend_down (close < ema200)            # SOURCE P06
AND sar flips to above the candle         # SOURCE P09
THEN enter SHORT at the next bar's open   # timing HOUSE/PIN — see P10
```
- No entry against the filter (P11). No SAR-only entry (P12 — rejected). No divergence condition in the primary (P24 — separate strategy).
- Confirmation: the video does not state candle-close confirmation (P10 UNRESOLVED). The pseudocode above evaluates the filter and the SAR on a CLOSED bar and enters at the next open — that is a HOUSE/PIN confirmation choice and must be labelled as such in the code. An intrabar version is a different implementation.
- One position per instrument at a time; take every qualifying signal while flat (HOUSE/PIN assumption — P25 UNRESOLVED). No pyramiding unless a house rule adds it.

**Stops and targets — primary exit (SOURCE P14–P17)**
```
long:  sl = sar_at_entry_bar        # SAR dot value at entry; no buffer — SOURCE P15
       risk = entry_price - sl      # must be > 0, else no trade (HOUSE/PIN guard)
       tp = entry_price + 1.5 * risk  # SOURCE P17
short: sl = sar_at_entry_bar        # SOURCE P16 (see its symmetry note)
       risk = sl - entry_price
       tp = entry_price - 1.5 * risk
Exit on the FIRST of: price touches sl, price touches tp.
Do NOT exit on the opposite SAR flip in the primary (P18 — VARIANT-EXIT-FLIP only).
Do NOT trail the stop (P19 — not a source rule).
Do NOT discretionarily move the stop (P20 — recorded, PIN-4: test stop-at-SAR only).
```
- If `risk <= 0` (SAR on the wrong side at entry) or the SAR is so far that the house risk rule cannot size the trade, skip the trade and log it — that is a HOUSE/PIN guard, not a video rule.

**Risk — HOUSE (P23)**
- Risk 0.1% of demo equity per trade; heat cap 2% (maximum total open risk); daily breaker 3% (stop trading for the day at −3% demo equity); max leverage 3x; demo only.
- Position size = (0.1% × equity) / risk_distance, capped by the heat and leverage limits. No video risk rule exists to contradict or confirm this.

**What the developer must NOT add and call SOURCE**
- No trailing stop, no flip exit as primary, no range/ADX filter, no session filter, no partial profits, no re-entry rule, no timeframe other than the HOUSE/PIN 15-minute, no "close vs. price" other than the HOUSE/PIN close, no numeric SAR settings quoted as the presenter's words. Every such addition is HOUSE/PIN or UNRESOLVED and must be labelled in the code and in any results.

---

## 5. HONEST VERDICT: CONDITIONALLY IMPLEMENTABLE

**Verdict: CONDITIONALLY IMPLEMENTABLE.**

The core of the strategy IS faithfully implementable from the source: two indicators (P01), default SAR settings as a wording (P02), the dot reading (P03), the 200 EMA trend filter (P05/P06), the trend-aligned SAR-flip entries (P08/P09), and the primary exit of stop-at-SAR plus 1.5× take-profit (P14–P17). Those pins are SOURCE with timestamps, and a developer could code them without re-watching the video using §4.

It is NOT "faithfully implementable" without conditions, because the following pins are UNRESOLVED in the source and can only be closed by HOUSE/PIN decisions — and a different choice on any of them produces a different strategy and different backtest results:

**Unresolved pins (must be closed by a named HOUSE/PIN before a test is run, or the test is not a test of this video)**
- P07 — which price is compared with the 200 EMA. Closed by PIN-1 (HOUSE/PIN: close).
- P10 — entry confirmation: candle-close vs. intrabar SAR flip; entry at next open vs. at the flip. No house pin has been formally adopted in this document beyond the recommended closed-bar reading in §4.
- P15 (part) — whether the stop is the SAR value at entry (fixed) or is updated as the SAR moves. The primary reading is fixed; the moving reading is a trailing stop and is NOT source (PIN-2).
- P02 (part) — the numeric SAR values AF 0.02 / increment 0.02 / max 0.2 are not spoken in the video; only "default settings" is SOURCE.
- P04 — SAR distance as a trend-strength measure: qualitative only, no threshold.
- P13 — no codeable ranging-market filter; the 200 EMA is the video's only stated answer.
- P17 (part) — the distance arithmetic for "1.5 times your stop loss" is an interpretation, not a spoken formula.
- P20 — stop discretion ("adjust it depending on your personal risk tolerance") is unquantified and is excluded from the tested implementation by PIN-4.
- P21 — timeframe: UNRESOLVED in speech; charts vary (1 / 1h / 2h); 15-minute is HOUSE/PIN (PIN-5); the assignment's "EUR/JPY 45-minute" was NOT confirmed in the six frames sampled here (see the verification flag in P21).
- P22 — instrument universe beyond the forex charts shown: title CLAIM only.
- P23 — all risk / sizing / heat / breaker / leverage rules: no source rule; house risk only.
- P25 — re-entry, pyramiding, session and news filters: not stated.
- P26 — backtest results: the Excel sheet is mentioned in the description; no results are in the video or description.

**What would make it FAITHFULLY IMPLEMENTABLE:** a single, written house-pin sheet adopting P07, P10, the fixed-stop reading of P15, the timeframe (PIN-5) and the §4 confirmation/entry-timing choices, with each pin labelled HOUSE/PIN — and no other additions. With that sheet, the implementation is a faithful implementation *of the video plus named house pins*, not of the video alone.

**What would make it NOT IMPLEMENTABLE:** using the opposite SAR flip as the exit, adding a trailing stop, trading SAR flips without the 200 EMA filter, or quoting a win rate / return for the strategy. Each of those contradicts or goes beyond the source.

---

## 6. EVERY PERFORMANCE NUMBER — ATTRIBUTED AS THE VIDEO'S CLAIM

Demo-only research; never promise profit. No performance figure below is a fact, and none was verified in this research. There is NO numeric win rate, NO numeric return, NO trade count, NO backtest table and NO equity curve anywhere in the transcript or the description as read.

| Claim as stated in the source | Where | Status |
|---|---|---|
| "a simple and high win rate parabolic SAR strategy" / "simple high win rate … indicator strategy" | 0:07–0:14; chapter title "High Winrate Parabolic SAR Strategy" 0:14 | CLAIM — "high win rate" is unquantified; no percentage is given anywhere in the video |
| "(High Profit Strategy)" | Video title | CLAIM — title wording, not a measured result |
| "the next high win rate strategy that you can use with the parabolic SAR" (divergence strategy) | 7:00–7:06 | CLAIM — unquantified, and it refers to the separate divergence strategy (P24), not the primary |
| "you can now safely trade the parabolic SAR while making sure that you're still aligned with the long term trend" | 4:52–5:00 | CLAIM — "safely" is the presenter's word; no risk figure supports it in the video |
| "this trade ended up being profitable" (one bearish-divergence short example) | 9:28–9:35 | CLAIM — a single example trade, no amount, no percentage, no win/loss record |
| "you already lost a portion of your profits because of the late exit signal" (flip-exit critique) | 5:40–5:56 | CLAIM — qualitative, about the rejected exit; no amount |
| "earn up to $630" / "rewards worth up to $630 for completing tasks" (Bitget sponsorship) | 0:00–0:07; description | SPONSOR CLAIM — Bitget's offer, not a strategy result |
| "over 1.5 million users" / "ranked number 8 worldwide on coin market cap" (Bitget) | 10:14–10:29 | SPONSOR CLAIM — Bitget's figures, not a strategy result |
| Excel sheet "I used for back testing" | Video description | No results quoted — UNRESOLVED (P26). The existence of a sheet is not a performance figure |
| 332,874 views; 7,199 likes; 133 comments; 943k subscribers | YouTube page, 6 Dec 2026 | Page metrics, not strategy performance. They measure popularity, not profitability |

No other performance number appears in the source. In particular, do not report any win rate, return, profit factor, drawdown or "accuracy" for Parabolic SAR + 200 EMA from this video — the video does not give one.

---

## 7. HOUSE PINS APPLIED (recap — all labelled HOUSE/PIN, none is a source rule)

- **PIN-1:** "close vs price" for the trend filter is HOUSE/PIN (the video does not pin which price the EMA comparison uses). Applied at P07 / §4: close.
- **PIN-2:** a trailing stop is HOUSE/PIN if used at all — or delete it; it is not a source rule. Applied at P19 / §3 / §4: deleted from the primary specification.
- **PIN-3:** exit on the opposite SAR flip is the video's REJECTED exit — demote it to a named VARIANT (VARIANT-EXIT-FLIP), never the primary exit. Applied at P18 / §3.
- **PIN-4:** stop discretion is recorded; the implementation tests stop-at-SAR only. Applied at P20 / §3 / §4.
- **PIN-5:** the 15-minute timeframe is a HOUSE/PIN adaptation — the video's worked example chart was recorded as EUR/JPY 45-minute. Applied at P21 / §4, WITH the verification flag: no 45-minute chart was seen in the six frames sampled in this research (EUR/JPY 1h at 6:41/7:11 and 2h at 3:22; USD/JPY 1h; AUD/JPY "1"); "EUR/JPY 45-minute" is therefore NOT confirmed as SOURCE here.
- **House risk (always):** 0.1% risk per trade, heat cap 2%, daily breaker 3%, max leverage 3x, demo only. Applied at P23 / §4. No source risk rule exists.

---

## 8. LIMITATIONS AND WHAT WAS NOT DONE

- The FRIDAY bridge has no YouTube transcript-fetch tool in the ChatGPT connector as accessed (see §1); the direct browser GET to the MCP endpoint returns 406 for a non-SSE request. The transcript work was therefore done directly from YouTube / YouTubeToTranscript.com, with the two transcripts agreeing.
- The MediaFire Excel backtesting sheet linked in the description was not downloaded or verified.
- Chart/timeframe sampling was six frames, not a frame-by-frame watch; a 45-minute chart could in principle appear at an unsampled moment — that is why P21 carries a verification flag rather than a flat denial.
- Auto-caption wording ("parabolic star", "powerball xr") is a transcription artefact of "Parabolic SAR" in both transcript sources; it does not change any rule.
- This document is research only. It is not trading advice, not a recommendation to trade, and not a promise of profit. Any test must be demo-only under the house risk rules in P23.

**Sources consulted for this document**
- https://www.youtube.com/watch?v=rr8gRzM4Ngk (video, description, chapters, native transcript, sampled frames)
- https://youtubetotranscript.com/transcript?v=rr8gRzM4Ngk (timestamped transcript, timestamps ON)
- https://friday-universe.duckdns.org/bridge/mcp (direct GET — 406, MCP SSE only)
- https://chatgpt.com/c/6b14649d-015c-83ec-a445-ff800baffa56 (ChatGPT via the FRIDAY connector — metadata only, rules left unverified by ChatGPT)
- Research date: 6 December 2026 (IST).
