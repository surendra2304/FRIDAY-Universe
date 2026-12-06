ROUND 12 FULL RESEARCH v2 — Crypto Strategy Research — Stratex DEMO-ONLY
    
    Scope, method and conventions
    This is DEMO-ONLY research for Stratex. No strategy is endorsed for live trading, no profit figure in this research is endorsed, and no profit figure is evidence. Any profit, win-rate or return figure stated in a video is that video's own claim only, labelled in this research as CLAIM — NOT EVIDENCE.
    Research date: 5 December 2026. Each candidate was checked live on its YouTube page on 5 December 2026, including title, channel, date, views, likes, description, chapters, transcript and on-screen content visible in the player and transcript panel. The shortlist filed as strategy-round12-shortlist-2026-12-05.md, sha 142f17cf, was used only as the starting shortlist; every rule below was checked against the live page. Where the live page and the shortlist differ, the live page is recorded and the difference is flagged.
    Every unconfirmed value is marked TO_BE_PINNED. No unconfirmed value has been invented, estimated or filled in by assumption. A value stated in the video is given as stated; a value not stated is not supplied.
    Verdict rule applied throughout: NEEDS-PINS unless every C-section is fully determined from the video. All three candidates are NEEDS-PINS.
    Determinism means: how precisely the rules as shown can be coded without adding a rule, threshold, timing choice or parameter that the video does not give.
    
    Sources checked live
    1. https://www.youtube.com/watch?v=g-PLctW8aU0 — "Highly Profitable DEMA + SuperTrend Trading Strategy", TradingLab, 18 Nov 2021, 8:23, 623,950 views, 18,028 likes, 2.06m subscribers, 760 comments shown.
    2. https://www.youtube.com/watch?v=Q_ZBMYo8yfQ — "Simple BB + VWAP Crypto Strategy for the 15 Minute Chart", Dr. et al., 26 Nov 2026, 10:51, 87 views, 5 likes, 6.82k subscribers, 0 comments shown.
    3. https://www.youtube.com/watch?v=Wt6tmtNoTKo — "EMA-13 + MA-100 Band Strategy That Almost Always Wins on Crypto", CoinSwitch, Ahmed Ali Khan, 16 Jun 2026, 12:10, 7,520 views, 258 likes, 243k subscribers, 27 comments shown.
    
    RANKING BY DETERMINISM — ALL THREE NEEDS-PINS
    Rank 1 — Candidate 2, Q_ZBMYo8yfQ, BB + VWAP. Most codable. Four explicit conditions per side, entry at candle close, stop at the signal candle's extreme, fixed 1:2 R target, 1% risk example with a worked position-size calculation. Main undetermined items are the numeric band-slope test, the exact higher-timeframe trend definition, the VWAP anchor/reset, and the choice between the two exit plans.
    Rank 2 — Candidate 1, g-PLctW8aU0, DEMA + SuperTrend. Indicators and the core flip rule are exact, and entry after the signal candle closes is explicit. It falls below Candidate 2 because there is no fixed target, no risk percentage, no position sizing, no trailing-stop update rule, and the "secret tips" add an alternative entry and an optional, unbacktested Fibonacci Bollinger Bands exit that are not part of the backtested core.
    Rank 3 — Candidate 3, Wt6tmtNoTKo, EMA-34 Band + MA-100. Least codable. The band and bias filter are named, but the entry trigger itself — how long price must spend inside the band, what counts as inside, what counts as a breakout or a retest, and at what price entry occurs — has no numeric definition. The stop has two alternatives, the target is stated as approximately 1:5 in one example and as 1:1.5 / 1:2 in another passage, the MA-100 type is called both Moving Average and EMA/DMA in the transcript, and there is no backtest at all.
    No candidate is fully determined. Do not code any candidate for Stratex demo-only use until its P1–P13 pins are resolved from a stated source decision, not by inventing values.
    
    ================================================================
    CANDIDATE 1 — g-PLctW8aU0
    "Highly Profitable DEMA + SuperTrend Trading Strategy" — TradingLab
    https://www.youtube.com/watch?v=g-PLctW8aU0
    18 Nov 2021, 8:23, 623,950 views, 18,028 likes. Channel: TradingLab, 2.06m subscribers.
    Chapters shown: 0:00 Start; 0:46 Indicators; 2:20 Long Examples; 4:46 Short Examples; 5:06 Secret Trading Tips; 7:19 BackTest Results.
    Verdict: NEEDS-PINS.
    
    C1 — Description + codable rules
    A 15-minute trend-following strategy on TradingView using two free indicators. Long only when price is above DEMA 200 and SuperTrend gives a buy signal; short is the stated exact opposite. Entry only after the signal candle closes. Stop-loss is placed at the SuperTrend line at entry and is then trailed with that line. Exit is on the opposite SuperTrend flip. No fixed take-profit is used in the core strategy. The video also presents two optional "secret tips" that are not the core rule: (a) if the SuperTrend signal arrives before price crosses DEMA 200, wait for the DEMA cross and then enter; (b) optionally add Fibonacci Bollinger Bands as an extra exit. Those tips were, by the video's own statement, not backtested with the strategy. The codable core, as stated, is: DEMA-200 filter + SuperTrend flip on a closed candle + SuperTrend-line stop/trailing + opposite-flip exit.
    
    C2 — Indicators + exact settings
    - DEMA (Double Exponential Moving Average): length 200. Colour changed to blue in the Style tab for visibility only. Source (close / HL2 / other): TO_BE_PINNED — the video does not state it. TradingView default is not treated here as a video fact.
    - SuperTrend: ATR period 12, ATR multiplier 3. Stated at 2:11 in the transcript: "change the ATR period to 12 and the ATR multiplier to 3." The video says to choose the SuperTrend indicator shown on screen; the specific SuperTrend implementation / author / source code: TO_BE_PINNED — no author, version or source is named in the transcript or description as observed. ATR calculation variant and SuperTrend source price: TO_BE_PINNED.
    - No other indicator is part of the core. Fibonacci Bollinger Bands are optional only: the video says to uncheck all boxes besides the boxes with the 1s, and that those lines act as absolute highs/lows. Its length, multiplier, basis and source: TO_BE_PINNED. It is not in the backtest.
    
    C3 — Entry rules
    Long, as stated at 2:25–3:16 and 3:50–4:14:
    1. Trade on DOGE/USD on the 15-minute timeframe in the worked example; the video says the strategy "works with basically any security" and "works in all markets" — see C6/C8.
    2. Price / close must be above DEMA 200. The video says "price is above the dema, the blue line" and "if the price isn't above the blue line, we will not enter." Whether the test uses the candle close, the current price, or the close of the signal candle: TO_BE_PINNED — the video does not define the exact price tested against DEMA 200 at the moment of entry, beyond the worked examples.
    3. SuperTrend must give a buy signal.
    4. Wait for the buy-signal candle to close before entering. The transcript states this explicitly and warns a signal can change before close.
    5. Enter after that close. Entry price: TO_BE_PINNED — open of the next candle, close of the signal candle, or market price at the moment of confirmation is not stated.
    Short, as stated at 4:46–5:02: the exact opposite — price below DEMA 200, wait for a sell signal, enter after the signal candle closes, stop at the sell-signal SuperTrend line, stay in until a buy signal.
    Secret-tip alternative entry: if the SuperTrend buy signal comes before price crosses DEMA 200, the video recommends waiting for price to cross DEMA 200 and then entering, rather than skipping the trade. Whether that entry is on the crossing candle's close, the next open, or on the cross itself, and whether the original SuperTrend signal must still be active at that moment: TO_BE_PINNED. This alternative is a second, different entry timing from the core rule and is not reconciled with it in the video.
    
    C4 — Exit / stop rules
    - Initial stop-loss: at the SuperTrend buy-signal line for a long, and at the SuperTrend sell-signal line for a short. Stated at 3:16 and 4:50–4:58.
    - Trailing: the video says the strategy has an in-built trailing stop because the stop follows the SuperTrend line. The exact trailing update rule is NOT stated: whether the stop moves only on candle close, on every SuperTrend-line move including intrabar, whether it moves only in the favourable direction, and whether it is ever moved to breakeven: TO_BE_PINNED.
    - Exit: wait for a sell signal from SuperTrend for a long, and a buy signal for a short, then exit. One worked long example is shown with a 4.1 profit ratio — see C5; that is an example outcome, not a target.
    - No fixed take-profit, no fixed R target, no time-based exit, no exit on DEMA cross, and no partial exit are stated for the core strategy.
    - Optional Fibonacci Bollinger Bands exit: if price touches the red (upper) Fibonacci Bollinger Band line, sell immediately even if SuperTrend is still green; the video says price usually reflects off it. Which band value, whether the touch is tested on wick, close or intrabar, whether this applies to shorts symmetrically, and whether it replaces or only supplements the SuperTrend exit: TO_BE_PINNED. The video states this addition was not backtested.
    
    C5 — Backtest / evidence as shown in the video
    As shown at 7:19–8:10, and on screen as "Total Profit 130.14%":
    - Instruments backtested: DOGE/USD and LTC/USD.
    - Number of trades: 100 trades.
    - Period: "around 2.5 months" in the backtest chapter; the description says "130.14% in just 2 and half months"; the opening narration says "130% in just 2 months" — see C8 for this 2 vs 2.5 months inconsistency.
    - Win rate: 60% — 60 winning trades and 40 losing trades. CLAIM — NOT EVIDENCE.
    - Total profit: 130.14%. CLAIM — NOT EVIDENCE. The description repeats 130.14%.
    - Most wins in a row: 8. Most losses in a row: 3.
    - One worked long example: 4.1 profit ratio.
    - What is NOT shown: start and end dates of the backtest, starting capital, position size or risk per trade, whether the 100 trades are split between DOGE/USD and LTC/USD and in what proportion, fees, spread, slippage, leverage, long/short split, maximum drawdown, average win, average loss, profit factor, equity curve data, trade log, or the backtesting method/tool. The video refers viewers to another video for how to backtest. No independent verification is shown. None of the above figures is endorsed here.
    
    C6 — Timeframe + instruments
    - Worked example and stated timeframe: 15-minute chart, DOGE/USD.
    - Backtest instruments: DOGE/USD and LTC/USD.
    - Claimed scope: "works with basically any security" and "works in all markets" (transcript 0:06 and 0:29). That broad claim is NOT supported by the evidence shown, which covers only DOGE/USD and LTC/USD on the 15-minute chart. Whether the strategy is valid on other timeframes, other crypto pairs, spot vs perpetual/futures, or other asset classes: TO_BE_PINNED / not shown.
    - Exchange / data feed / TradingView symbol / session: TO_BE_PINNED — not stated.
    - The video is on TradingView. No Stratex venue, symbol mapping or data source is given.
    
    C7 — Risk / money management
    - None stated as a rule. No risk per trade percentage, no position-size formula, no maximum number of concurrent trades, no daily loss limit, no maximum drawdown rule, no leverage, no account-size assumption, and no rule for what to do after consecutive losses is given.
    - The only risk control shown is the SuperTrend-line stop-loss and its trailing, with no numeric risk attached.
    - The video says at 3:30–3:40 that instead of setting a 1.5 or 2 profit ratio, the strategy does something different — i.e. it lets the trade run to the opposite SuperTrend flip. That is a rejection of a fixed target, not a risk rule.
    - Position size, risk %, and capital: TO_BE_PINNED.
    
    C8 — Contradictions + unresolved source facts
    1. Period inconsistency: opening narration "130% in just 2 months" vs backtest chapter and description "2.5 months" / "2 and half months". Which period the 130.14% claim covers: TO_BE_PINNED.
    2. "130.14%" precision vs "130%" rounding in narration — the precise figure is shown on screen and in the description; the 2-month wording is not reconciled.
    3. Core rule vs secret-tip entry: core rule requires price above DEMA 200 before the SuperTrend signal is acted on; the tip allows a signal that arrived before the DEMA cross to be taken after the cross. The video does not state whether the tip replaces the core timing, whether the signal must be re-confirmed, or whether the backtest used the core rule, the tip, or both.
    4. Fibonacci Bollinger Bands: presented as a tip that "was more profitable a majority of the time" in a couple of examples checked by the presenter, but explicitly not backtested. It is therefore not part of the evidenced core, and its inclusion would change the exit rule and the backtest result. Whether it is in or out for Stratex: TO_BE_PINNED.
    5. DEMA vs EMA: the video says DEMA performed better than a normal moving average in its backtest, but no comparative numbers are shown.
    6. Comment-level alternative settings are NOT video rules and are not adopted here: e.g. a comment suggesting ATR 12, multiplier 2, and another suggesting SuperTrend 20 & 6. Those are viewer comments, not the video's settings.
    7. "Works in all markets" vs evidence on two crypto pairs only — unresolved scope claim.
    8. The video says both indicators are "completely free on TradingView" — that is a 2021 availability statement, not a current Stratex availability fact.
    
    C9 — What is NOT shown
    No trade log, no dates, no capital, no position sizing, no fees/slippage, no drawdown, no losing-trade worked example with numbers, no sideways/range-market handling beyond the general claim, no rule for a SuperTrend flip that occurs while price is on the wrong side of DEMA 200, no rule for re-entry after an exit on the same flip, no rule for multiple consecutive signals, no session/time filter, no news/volatility filter, no definition of the DEMA test price, no trailing-stop update timing, no Fibonacci Bollinger Bands parameters, and no code or indicator settings file.
    
    C10 — Determinism assessment
    High for indicator identity and settings (DEMA 200; SuperTrend ATR 12, multiplier 3) and for the closed-candle flip concept. Medium for entry (filter + flip are clear; entry price and DEMA test price are not). Low for exit/trailing (opposite flip is clear; trailing mechanics and the optional Fibonacci exit are not) and for risk (no numeric risk rule at all). Overall: codable as a skeleton only; a coder would have to invent entry price, trailing update timing, risk sizing and the in/out status of the two secret tips. That is why the verdict is NEEDS-PINS.
    
    C11 — Implementability for Stratex demo-only
    Implementable in demo only as a clearly labelled skeleton, after pins are resolved: 15-minute bars, DEMA 200, SuperTrend (ATR 12, multiplier 3), long/short flip logic, stop at SuperTrend line, exit on opposite flip. Before any demo implementation: pin entry price, DEMA test price, trailing update rule, risk per trade, instrument/venue mapping, and whether Fibonacci Bollinger Bands are excluded. The 2021 TradingView setting names must be mapped to the Stratex indicator library; equivalence of the Stratex SuperTrend and DEMA implementations to TradingView's: TO_BE_PINNED. No live use is in scope.
    
    C12 — Open pins
    See P1–P13 below. The blocking pins for any demo build are P2 (entry price), P4/P5 (trailing and target), P7 (risk sizing) and P12 (Fibonacci Bollinger Bands in/out).
    
    P1–P13 — Required-pins register, Candidate 1
    P1. DEMA source price (close / other) — TO_BE_PINNED.
    P2. Entry price: signal-candle close vs next-candle open vs market on confirmation — TO_BE_PINNED.
    P3. DEMA test: which price (close / last price) is tested against DEMA 200, and on which candle — TO_BE_PINNED.
    P4. Trailing-stop update rule: on close only vs intrabar, favourable-direction only or not, breakeven rule — TO_BE_PINNED.
    P5. Take-profit: confirm no fixed target in core, or pin a fixed R if one is to be added — TO_BE_PINNED.
    P6. SuperTrend implementation identity, source price and ATR variant in Stratex — TO_BE_PINNED.
    P7. Risk per trade %, position-size formula, leverage, maximum concurrent trades — TO_BE_PINNED.
    P8. Backtest period: 2 months vs 2.5 months; start/end dates, capital, fees — TO_BE_PINNED.
    P9. Instruments/timeframes beyond DOGE/USD, LTC/USD, 15-minute — TO_BE_PINNED.
    P10. Re-entry rule after an opposite-flip exit; handling of a flip while price is on the wrong side of DEMA 200 — TO_BE_PINNED.
    P11. Secret-tip entry: is the DEMA-cross-after-signal entry in or out, and its exact timing — TO_BE_PINNED.
    P12. Fibonacci Bollinger Bands: in or out; if in, length, multiplier, basis, source, touch test (wick/close/intrabar) and symmetric short rule — TO_BE_PINNED.
    P13. Session/time filter, if any; exchange/venue and symbol mapping for Stratex demo — TO_BE_PINNED.
    
    ================================================================
    CANDIDATE 2 — Q_ZBMYo8yfQ
    "Simple BB + VWAP Crypto Strategy for the 15 Minute Chart" — Dr. et al.
    https://www.youtube.com/watch?v=Q_ZBMYo8yfQ
    26 Nov 2026, 10:51, 87 views, 5 likes. Channel: Dr. et al., 6.82k subscribers.
    Chapters shown: 0:00 Intro; 0:25 Chart setup (Bollinger Bands + VWAP); 1:27 Why these two indicators; 1:54 The trend filter; 2:29 The sell setup; 3:38 The buy setup; 4:28 The hidden filter; 5:33 Worked examples; 6:55 Taking profit; 7:38 Risk and position size; 8:23 The funded account angle; 8:52 Common mistakes; 9:31 Your testing roadmap; 10:01 Pre-trade checklist; 10:27 Outro.
    Verdict: NEEDS-PINS.
    
    C1 — Description + codable rules
    A 15-minute (or 5-minute) Bollinger Bands + VWAP strategy for Bitcoin/Ethereum and other crypto pairs. A higher-timeframe (1-hour or 4-hour) trend filter allows only longs in a bullish higher timeframe and only shorts in a bearish higher timeframe. On the trading timeframe, a signal candle must satisfy four conditions. Long: candle opens below VWAP, closes above the upper Bollinger Band, VWAP sits below the upper band, and the upper band slopes up. Enter at the candle close, stop at the candle low, target 1:2 R. Short is the exact mirror. A separate "hidden filter" requires the bands to be angled/sloping, not flat — flat bands mean chop and the trade is passed. The video shows two exit plans (full exit at 1:2 R, or partial profit at 1:2 R then trail the rest below/above VWAP) and says to decide before entry and stick to it, but does not choose one as the single rule.
    
    C2 — Indicators + exact settings
    - Bollinger Bands: length 20, multiplier 1 (changed from 2 "for tighter bands"). Style: middle line and fill turned off, so only the two outer bands remain. Basis (SMA) and source (close): TO_BE_PINNED — the video states length and multiplier only; the TradingView default basis/source is not stated in the video and is not treated here as a video fact.
    - VWAP: "Keep the default settings. Just change the color so it stands out from the bands. I like white and a little thicker." Anchor / reset (session / daily / other), source, and whether it is the standard TradingView VWAP: TO_BE_PINNED. The transcript describes VWAP as "average price weighted by volume" and "a fair price line for the day", which points to a daily/session VWAP, but the anchor is not named explicitly and is therefore pinned, not assumed.
    - No other indicator is used. The video says "Two lines, nothing else" in the setup chapter, referring to the two outer bands plus VWAP as shown.
    - On-screen note: the chart shown at 0:28 is labelled in the video frame "BTCUSDT 15 Illustrative data" and "MOCK INTERFACE". The charts are therefore illustrative/mock, not a live TradingView chart as shown. That affects evidence weight; see C5/C8.
    
    C3 — Entry rules
    Long (buy setup, 3:38–4:20), all four conditions on the same candle, plus the higher-timeframe filter:
    1. Higher timeframe (1-hour or 4-hour) must be bullish. Definition of bullish: TO_BE_PINNED — see C8.
    2. The candle opens below VWAP.
    3. The candle closes above the upper Bollinger Band.
    4. VWAP sits below that upper band.
    5. The band slopes up, not flat. The band whose slope is tested (upper band only, both bands, or the band in the trade direction): TO_BE_PINNED in wording, though the buy passage says "the band slope up" in the context of the upper band; the numeric slope test is in any case unpinned — see P3.
    6. Buy at the candle's close.
    Short (sell setup, 2:29–3:26) is the mirror:
    1. Higher timeframe bearish; only sells.
    2. Candle opens above VWAP.
    3. It closes below the lower Bollinger Band. The transcript at 2:44–2:55 is truncated in the panel ("Two, it close…"), but the buy mirror, the worked sell examples and the description's "four conditions" make the close-below-lower-band condition the stated mirror; the exact wording of condition two for the short is recorded from the mirror + examples, not from a complete short-condition sentence in the transcript panel.
    4. VWAP sits above that lower band.
    5. The band slopes down, not flat.
    6. Enter short at the candle's close.
    Entry price is therefore the signal candle's close, as stated for both sides. Whether a signal candle that meets the four conditions but closes exactly on the band, or a VWAP exactly equal to the band, counts as a pass: TO_BE_PINNED — no equality/boundary rule is stated.
    
    C4 — Exit / stop rules
    - Long stop: at the signal candle's low. Short stop: at the signal candle's high. Stated at 3:05 and 4:13. Whether the stop is placed exactly at the extreme, with any buffer/tick offset, and whether it is moved before the target is hit: TO_BE_PINNED — no buffer is stated.
    - Target: 1:2 R. Long: "aim for at least one to two"; short: "set the target at 1 to 2". Whether "at least 1:2" means the target is exactly 1:2 R or a minimum that may be held longer: TO_BE_PINNED — the two exit plans differ on this point.
    - Exit Plan A (6:55–7:33): close everything for +2 R at the 1:2 target. Simple.
    - Exit Plan B: close half, move the stop to entry, and trail the rest below VWAP (for a long; above VWAP for a short by mirror). Trailing rule: the video says "trails the rest below the VWAP" but does not state the trailing step, update timing (close only vs intrabar), or the final exit trigger for the trailed portion — whether it exits on a VWAP cross, on a close beyond VWAP, or on another condition: TO_BE_PINNED.
    - The video says "Whichever you choose, decide before you enter and stick to it." No single exit plan is selected as the strategy rule. Which plan is the coded rule for Stratex demo: TO_BE_PINNED.
    - No time-based exit and no exit on a band/VWAP cross before the target is stated, other than Plan B trailing.
    
    C5 — Backtest / evidence as shown in the video
    No formal backtest is shown. The evidence is four worked examples at 5:33–6:50:
    - Example 1: Bitcoin, 15-minute, sell; candle closes below the lower band; entry, stop and 1:2 target reached; +2 R.
    - Example 2: Bitcoin, buy; candle closes above the upper band; entry, stop at the low, 1:2 target; +2 R.
    - Example 3: Ethereum, 5-minute, sell; bands are flat; same entry, stop and target; stop is hit; "a small planned loss of 1 R" (transcript: "A small planned loss of 1" / "1 hour" in the auto-transcript — the R loss is 1 R by the 1:2 structure; the transcript wording is garbled at that point and is not relied on for a separate figure).
    - Example 4: Ethereum, 5-minute, sell; band slopes down; entry, stop, target; target reached; +2 R.
    - Summary stated at 6:41–6:50: "Put the four trades together. Three winners and one loser. Each winner was twice the size of [the loser]. Net +5 R with madeup numbers. Yours will differ." The words "with madeup numbers" are the video's own words. Net +5 R is therefore an arithmetic illustration from four selected examples with made-up numbers — CLAIM — NOT EVIDENCE, and not a backtest result.
    - No backtest period, sample size beyond those four examples, win rate, drawdown, instrument split, dates, fees, or trade log is shown. The video's own testing roadmap chapter (9:31) says: do not trust any strategy until you have tested it yourself — step one backtest by replaying charts and logging every trade, step two forward test on demo, step three trade small and scale up only when your own data supports it. No results from that roadmap are shown in the video.
    
    C6 — Timeframe + instruments
    - Trading timeframe: 15-minute chart as the title and main setup (Bitcoin on the 15-minute chart at 0:28); 5-minute is also used and stated as an alternative ("drop to the 15minut or 5 minute chart", and Ethereum examples are on the 5-minute chart). Which timeframe is the primary coded timeframe, and whether 5-minute and 15-minute are interchangeable or separate variants: TO_BE_PINNED.
    - Higher timeframe: 1-hour or 4-hour. Which one, or whether either may be used, and whether they must agree with each other: TO_BE_PINNED.
    - Instruments: Bitcoin (BTCUSDT in the on-screen mock) and Ethereum, "and it works on any crypto pair" / "any crypto pair" (1:14, description). The only instruments shown in examples are Bitcoin and Ethereum. Whether "any crypto pair" is valid: not shown; TO_BE_PINNED.
    - Description states: "Use it on Bitcoin, Ethereum and other crypto pairs on the 15-minute or 5-minute chart." No exchange, spot vs perpetual, or symbol mapping is stated.
    
    C7 — Risk / money management
    - Worked risk example at 7:38–8:15: account $10,000, risk 1% per trade = $100. Entry $74,000, stop 300 away, so position size = money at risk divided by stop distance. That is the video's example arithmetic, not a verified live trade. The formula itself (risk amount / stop distance) is stated.
    - The video warns: at 3% risk, three losses in a row cost almost 9%; at 1%, the same streak costs about 3%. "Keep your risk small and fixed."
    - Funded-account example at 8:23–8:52: loss limit in the example is 5% a day. Risk 1% per trade and three losses are still inside the limit; risk 2% and three losses use 6% and break the limit. The video adds: "Every program is different. So check its daily loss limit, maximum draw down and [other rules]." No specific funded program is named, and no funded-account rule is part of the core strategy.
    - What is not stated: whether 1% is the required risk for the strategy or only an example; maximum concurrent trades; daily loss limit for a non-funded account; position-size rounding / minimum size; leverage; or a rule for increasing/decreasing size after wins/losses. Risk % as a fixed coded rule: TO_BE_PINNED — the video presents 1% as an example ("Say the account is $10,000 and you risk 1%"), not as "the strategy risks 1%".
    
    C8 — Contradictions + unresolved source facts
    1. Higher-timeframe trend definition is missing: the video says "Look at the 1 hour or 4hour chart. If it's bullish, we only look for buys. If it's bearish, only sells." No indicator, price comparison, candle structure, or threshold defines bullish/bearish on that timeframe. A coder cannot determine the filter from the video alone.
    2. Timeframe choice is open: 1-hour OR 4-hour for the filter; 15-minute OR 5-minute for entries. No rule chooses between them or requires agreement.
    3. Band-slope test is visual only: "angled bands" vs "flat bands", "Flat bands usually mean chop", "The slope of the bands tells you whether the market has momentum". No lookback, no slope calculation, no threshold, no "flat" definition, and no statement of which band's slope is measured for a long vs a short, beyond the direction in the four conditions.
    4. Exit-plan conflict: Plan A and Plan B give different outcomes for the same trade; the video does not select one. "At least one to two" (buy) vs "target at 1 to 2" (sell) also leaves the target as exact vs minimum unresolved.
    5. Mock/illustrative charts: the on-screen chart is labelled "MOCK INTERFACE" and "Illustrative data". The worked examples are therefore illustrations on mock data, not live-market trades. The video does not state the dates, prices or source of the example candles beyond the $74,000 / 300 example.
    6. Transcript auto-transcription errors are visible (e.g. "Ballinger bands" for Bollinger Bands, "Dr. Atall" for Dr. et al.), so single-word transcript readings are not relied on where the chapter/description/on-screen text gives a clearer reading.
    7. The description promises "exact chart settings, clear buy and sell rules, stop loss and take-profit plans" — the settings and the four conditions are clear, but the trend definition, slope test and exit-plan choice are not exact as shown.
    
    C9 — What is NOT shown
    No formal backtest, no trade log, no dates or prices for the four examples, no higher-timeframe trend definition, no numeric slope test, no VWAP anchor, no Bollinger basis/source, no stop buffer, no Plan B trailing/exit trigger, no rule for a signal candle that also gaps or for overlapping signals, no rule for what happens if the higher timeframe changes direction while a trade is open, no session/time filter, no volatility filter, no maximum trades, and no code or settings file.
    
    C10 — Determinism assessment
    High for the four entry conditions (apart from slope), entry at close, stop at candle extreme, and 1:2 R target. Medium for risk (formula and 1% example are given, but 1% as a fixed rule is not). Low for the trend filter (undefined), the slope filter (visual only, no numeric test), VWAP anchor, and exit-plan selection. Overall this is the most codable of the three because the entry, stop and target are all numeric and stated on the same candle — but it still cannot be coded without inventing the trend definition, the slope test and the exit plan. Verdict: NEEDS-PINS.
    
    C11 — Implementability for Stratex demo-only
    Implementable in demo only after pins are resolved, as: 15-minute (or pinned 5-minute) bars, Bollinger Bands (20, 1, outer bands only), session/day VWAP (anchor pinned), 1-hour/4-hour trend filter (definition pinned), four-condition signal, entry at close, stop at candle extreme, target 1:2 R, Plan A or Plan B (pinned). The mock/illustrative nature of the video's charts means the video's examples must not be treated as market data. Stratex Bollinger/VWAP implementations must be checked for equivalence to the TradingView defaults the video relies on; equivalence: TO_BE_PINNED.
    
    C12 — Open pins
    See P1–P13 below. The blocking pins are P1 (trend definition), P3 (slope test) and P5 (exit plan).
    
    P1–P13 — Required-pins register, Candidate 2
    P1. Higher-timeframe trend definition: indicator / price test / lookback that makes 1-hour or 4-hour "bullish" vs "bearish" — TO_BE_PINNED.
    P2. Higher timeframe choice: 1-hour, 4-hour, either, or both must agree — TO_BE_PINNED.
    P3. Band-slope test: which band, lookback in candles, slope calculation, "flat" threshold, sign test — TO_BE_PINNED.
    P4. VWAP anchor/reset: session, daily, weekly or other; TradingView VWAP variant — TO_BE_PINNED.
    P5. Exit plan: Plan A full exit at 1:2 R vs Plan B partial + trail; if Plan B, partial fraction, stop-to-entry timing, trailing step and final exit trigger — TO_BE_PINNED.
    P6. Bollinger Bands basis/source (SMA/close or other) — TO_BE_PINNED.
    P7. Trading timeframe: 15-minute as primary vs 5-minute as an alternative/variant — TO_BE_PINNED.
    P8. Stop buffer: exact extreme vs extreme plus/minus a buffer; stop update before target — TO_BE_PINNED.
    P9. Target: exactly 1:2 R vs at least 1:2 R — TO_BE_PINNED.
    P10. Risk per trade: is 1% the fixed rule or only an example; position-size rounding/minimum — TO_BE_PINNED.
    P11. Boundary/equality rules: close exactly on a band, VWAP exactly equal to a band, open exactly on VWAP — TO_BE_PINNED.
    P12. Instruments beyond Bitcoin/Ethereum; spot vs perpetual; exchange/symbol mapping for Stratex demo — TO_BE_PINNED.
    P13. Handling of a trend-filter change mid-trade, overlapping signals, and session/time filter if any — TO_BE_PINNED.
    
    ================================================================
    CANDIDATE 3 — Wt6tmtNoTKo
    "EMA-13 + MA-100 Band Strategy That Almost Always Wins on Crypto" — CoinSwitch, Ahmed Ali Khan
    https://www.youtube.com/watch?v=Wt6tmtNoTKo
    16 Jun 2026, 12:10, 7,520 views, 258 likes. Channel: CoinSwitch, 243k subscribers.
    Chapters shown: 0:00 Precap: EMA Band Concept; 0:38 Introduction; 1:22 EMA Band Setup: 34 High + 34 Low; 1:59 MA-100 Setup; 4:10 Core Rule: MA-100 Determines Trade Side; 5:38 Sell Side: Entry, SL & Target (1:5 R:R); 8:00 BTC Sell Side Examples; 8:47 Buy Side Rules & Examples; 10:06 What to Avoid: Large Candles & Flat Band; 11:16 15-Min Chart Examples; 11:45 End.
    Verdict: NEEDS-PINS.
    Note on language: the video is listed as auto-dubbed; the transcript panel contains Hindi passages with English auto-dubbing. Wording below follows the chapters, the on-screen setup and the transcript's substantive rules; where the auto-dubbed transcript is garbled, that is flagged rather than paraphrased into a false precision.
    
    C1 — Description + codable rules
    A 5/10/15-minute intraday EMA-band strategy. Two EMA-34 lines form a band: EMA-34 of High (upper) and EMA-34 of Low (lower). MA-100 is the bias filter. As stated in the shortlist and in the video's core-rule chapter: MA-100 above the band = sell-only; MA-100 below the band = buy-only. The trade requires price to spend time inside the band and then break out of it (sell: break down below the band; buy: break up above the band, described in places as a retest/breakout after time inside). Stop-loss is at the swing high/low or above/below the band; target is stated as 1:5 R:R in the sell-side chapter heading and in one example, with other R figures mentioned elsewhere — see C4/C8. The video also says to avoid large candles and a flat band, and that the band should be slightly angled in the trade direction. No backtest is shown.
    
    C2 — Indicators + exact settings
    - EMA-34 (High): length 34, source High. Stated at 2:04–2:20: input 34, source High. Colour red in the example (cosmetic only).
    - EMA-34 (Low): length 34, source Low. Stated at 2:28–2:45: same settings, source Low.
    - The two EMAs together form the "EMA Band" / range. The video describes the lower line as showing the average of the previous 34 candles' lows and the upper line as showing the average of the previous 34 candles' highs.
    - MA-100: length 100, source Close, as stated at 3:00–3:07: input 100, source Close, colour white/different (cosmetic). Type: TO_BE_PINNED — the video calls it "Moving Average" and the chapter calls it "MA-100", but the auto-dubbed transcript at different points calls the same 100-period line "100 EMA" and "100 DMA". Whether it is a Simple Moving Average, an Exponential Moving Average, or another moving-average type is therefore not determined from the video as observed. Do not code it as SMA or as EMA until pinned.
    - No other indicator is used. No RSI, volume, ATR or other filter is stated.
    
    C3 — Entry rules
    Sell side, as stated at 4:10–7:57 (transcript, auto-dubbed):
    1. Bias: MA-100 must be above the EMA band (sell-only). The video also states, at 4:12, a price-vs-MA-100 formulation ("if we are below this 100 MA then we will only create selling positions; if above … only buying positions") — see C8; the two formulations are not the same test and are not reconciled.
    2. Price must trade inside the band / range for some time — "price must trade inside this range", "if one or two-three candles are trading [inside] then also [ok]". Minimum number of candles, minimum time, and what counts as inside (whole candle inside, close inside, any part inside): TO_BE_PINNED.
    3. Then a breakdown/breakout below the band: "price traded inside, then gave a breakdown, so we will sell." Whether the breakout is a close below the lower EMA-34 line, a close below the band, a wick below, or a retest of the band from above after breaking out: TO_BE_PINNED. The shortlist wording "retests the band from above after spending time inside it and then breaks out" and the transcript's "retracement … rejection" passage describe related but different sequences; the video does not give a single ordered trigger.
    4. At one point the video says to wait if MA-100 is still inside the band and to wait for a retracement, then sell after a rejection when MA-100 has moved outside/above the band. At another point it sells on the breakdown itself. Which sequence is the rule — breakdown alone, retracement + rejection, or both — TO_BE_PINNED.
    5. Entry price and entry candle: TO_BE_PINNED — close of the breakout candle, open of the next candle, price at the retest, or market price on the rejection candle is not stated.
    Buy side, as stated at 8:00–10:06, is the mirror in principle: MA-100 below the band (buy-only), price spends time inside the band, then moves/breaks up above the band. The same undefined "time inside", breakout/retest and entry-price questions apply. The video shows buy examples on BTC and ETH and says at 8:41–8:56 that a buy is not taken where MA-100 is not below the band (e.g. MA-100 above or inside the band), even if price moves up.
    Additional filters stated at 10:06–10:52: for a buy, the EMA band should be slightly angled up, not flat; for a sell, slightly angled down, not flat. No numeric slope/angle test is given. And: do not enter on a very large candle — "if such a big candle is formed, leave it; do not enter" — no size threshold is given. Both filters are visual only.
    Additional entry formulations explicitly stated in the live description (correction required by G2):
    The live description's "What you'll learn" list states:
    "Sell condition: price retests band from below + MA-100 above band + retest rejection"
    "Buy condition: price touches band from above + MA-100 below band + retest rejection"
    These are description-level rules and are recorded separately from the transcript and shortlist formulations. The sell description says the price retests the band from below, which is a further/different formulation from the shortlist's "retests the band from above" and from the transcript's breakdown-alone sequence. The buy description also states a touch-from-above and retest-rejection formulation. These description statements do not establish which entry sequence is the single coded rule and do not resolve the existing contradictions. The additional sell formulation and the buy formulation therefore remain subject to the entry-trigger pins.
    
    C4 — Exit / stop rules
    - Stop-loss, sell side (6:30–6:45): "two options: either above this swing high, or above the band." The video says the band stop is "better" in the presenter's view. Which option is the coded rule, how the swing high is defined (how many candles, which swing), and whether the stop is at the band line exactly or above it by an amount: TO_BE_PINNED.
    - Stop-loss, buy side: by mirror, below the swing low or below the band — the buy chapter does not separately state the two options in the transcript as observed; the mirror is inferred from the sell-side statement and the shortlist, and is therefore recorded as mirror-by-inference, not as a separately stated buy-side rule. Pin the buy-side stop definition explicitly.
    - Target: the chapter heading at 5:38 is "Sell Side: Entry, SL & Target (1:5 R:R)" and at 6:45–6:53 the video says of one example "approximately 1:5" was obtained. That is an example outcome / chapter label, not a demonstrated fixed-target rule with a worked calculation. Elsewhere, at 7:19, the video says of another sell "1, 1.5, 1:2 [are] मिलने लगे. Profit book [kar lo]" — i.e. 1:1.5 / 1:2 were mentioned as levels at which to book profit in that passage. Whether the target is fixed at 1:5 R, is approximately 1:5, is 1:1.5–1:2, or is discretionary/trailing: TO_BE_PINNED.
    - Description-level target statement (correction required by G2): The live description's "What you'll learn" list states: "Target: 1:5 R:R achievable with trailing and partial profit booking". This is an additional description-level 1:5 target statement. It does not resolve the conflict between the chapter heading/example's 1:5 wording and the 1:1.5 / 1:2 profit-booking passage at 7:19. The description does not define the trailing rule or partial-profit fraction, and does not select a single coded target.
    - Trailing / exit: at 6:53–7:11 the video says "you can trail" and exit when "you start seeing [higher highs / sideways / range-bound price] or this band [is crossed]" — the transcript is garbled at that point and no trailing step, trailing trigger or exit price is defined. Whether exit is at the 1:5 target, on a trail, on a band close, or on sideways price action: TO_BE_PINNED.
    - No fixed exit on a band close, no time exit, and no partial-profit rule with a stated fraction is given.
    
    C5 — Backtest / evidence as shown in the video
    No backtest is shown. No win rate, no number of trades, no period, no return, no drawdown, no trade log and no equity curve are given. The evidence is worked chart examples only, on ETH and BTC, on 5-minute and 15-minute charts, with on-screen annotations. The video ends by telling viewers to backtest it themselves ("sit and backtest, set the timeframe as per your [choice]") and to check on the CoinSwitch chart what risk-reward is being obtained at the time they watch. "Almost Always Wins" is the video's title wording only — CLAIM — NOT EVIDENCE, and it is not supported by any number shown in the video. No profit figure is claimed in the video as observed. Comments asking "where is the target?" and "what are the rules for the target?" are visible under the video; they are viewer questions, not video evidence, and they underline that the target is not clearly stated.
    
    C6 — Timeframe + instruments
    - Timeframes stated: 5 minutes, 10 minutes and 15 minutes. At 0:47 and 1:11: "whether you want to use a 5-minute timeframe, a 15-minute timeframe, or a 10-minute timeframe … on all three timeframes you get very good and high-probability trades." At 11:16–11:27: "10 minutes, 15 minutes, 5 minutes — on these you can practise / backtest comfortably." Which timeframe is the primary coded timeframe: TO_BE_PINNED — no single timeframe is selected.
    - Instruments shown: ETH/USDT on the CoinSwitch chart (on-screen ETH/USDT, 5-minute, in the precap) and BTC examples. The description hashtags include #Bitcoin, #Ethereum, #Dogecoin, #Solana, #POR and others. Which instruments the strategy is claimed for, and whether DOGE, SOL or others are in scope: TO_BE_PINNED — the worked examples are BTC and ETH only as observed.
    - The video is presented on the CoinSwitch chart. Exchange, spot vs perpetual, and Stratex symbol mapping: TO_BE_PINNED.
    - The video says to trade at times when the market has movement ("trade at the time when there is movement in the market, then you will get very good results", 11:52) — no session, time-of-day or volatility threshold is given.
    
    C7 — Risk / money management
    - None stated as a numeric rule. No risk per trade %, no position-size formula, no account-size example, no leverage, no maximum concurrent trades, no daily loss limit and no consecutive-loss rule are given.
    - The only risk-related statements are qualitative: avoid large candles because the stop becomes large; avoid flat bands; use a small stop or a band stop. No number is attached to "large" or "small".
    - Position size, risk % and capital: TO_BE_PINNED.
    
    C8 — Contradictions + unresolved source facts
    1. Title/description vs content — EMA-13 vs EMA-34: the title is "EMA-13 + MA-100 Band Strategy", the description says "This EMA Band strategy using EMA-13 High/Low and MA-100", and the description hashtags include #EMA13Strategy. The chapters, the on-screen setup and the transcript use EMA-34 throughout: chapter 1:22 is "EMA Band Setup: 34 High + 34 Low"; the transcript at 1:20–1:42 says "we are using two exponential moving averages. Their value will be 34 and 34"; the setup is input 34, source High, and input 34, source Low. Code to EMA-34 as shown in the video's setup, as the shortlist directs, and record EMA-13 as a title/description error, not as a setting. Whether the creator intended 13 or 34, and whether any 13-period line appears on screen: TO_BE_PINNED — no 13-period line is shown in the setup as observed.
    2. MA-100 type: "Moving Average" (chapter/setup) vs "100 EMA" vs "100 DMA" in the auto-dubbed transcript. SMA vs EMA is unresolved from the video as observed.
    3. Bias-filter contradiction: (a) price relative to MA-100 alone ("below 100 MA = sells only; above = buys only", 4:12–4:22 as auto-dubbed); vs (b) MA-100 relative to the band ("for buys MA-100 must be below the band; for sells MA-100 must be above the band", 4:55–5:40 and 8:12–8:23). These are different tests. The shortlist adopts (b). The video does not reconcile them, and does not state whether both must hold, or which one governs when they disagree.
    4. Entry-sequence contradiction: breakdown alone vs breakdown + wait for retracement + rejection after MA-100 exits the band. Both sequences are described; neither is marked as the single rule. The live description adds another formulation: "Sell condition: price retests band from below + MA-100 above band + retest rejection" and "Buy condition: price touches band from above + MA-100 below band + retest rejection". The description's sell wording ("retests band from below") is different from the shortlist's "retests the band from above" and from the transcript's breakdown-alone sequence. These three formulations are not reconciled, and the description does not establish which sequence is the coded entry rule.
    5. Target contradiction: 1:5 R:R in the chapter heading and one example ("approximately 1:5") vs 1:1.5 / 1:2 profit-booking mentioned at 7:19 for another example. No rule selects one target or explains when each applies. The live description adds: "Target: 1:5 R:R achievable with trailing and partial profit booking". This is a description-level 1:5 statement, but it does not resolve the conflict with the 1:1.5 / 1:2 profit-booking passage or define the trailing rule or partial-profit fraction.
    6. "Tells you exactly when the market is ranging, when it's trending, and which side to trade every single time" (description) vs the video's own qualitative, visual filters (time inside, flat vs angled band, large candle) with no numeric definitions. The "exactly" claim is not matched by exact rules in the video.
    7. "Almost Always Wins" (title) vs no win rate, no sample and no backtest shown. Unresolved and not endorsed.
    8. The video's own statement at 3:27–3:59 describes the EMA lines in a way that mixes "average of the previous 34 candles' lows/highs" with "lowest/highest price" wording in the auto-dub; the EMA-34 High/Low definition (EMA of the High series / EMA of the Low series) is the setup definition and is the one recorded in C2.
    
    C9 — What is NOT shown
    No backtest, no win rate, no trade count, no dates, no prices for the examples beyond the on-screen chart, no minimum time-inside-band, no breakout/retest definition, no entry price, no swing-high/low definition, no stop choice between the two options, no fixed target, no trailing rule, no large-candle threshold, no flat-band slope test, no risk %, no position sizing, no session/time rule, and no code or settings file.
    
    C10 — Determinism assessment
    High only for indicator lengths/sources (EMA-34 High, EMA-34 Low, MA-100 length 100, source Close) and for the bias direction in formulation (b). Low for everything that makes a trade: the trigger (time inside, breakout vs retest), entry price, stop choice, target, trailing, large-candle filter and flat-band filter are all qualitative or contradictory. A coder would have to invent the entry trigger, the stop, the target and all filter thresholds. This is the least deterministic of the three. Verdict: NEEDS-PINS.
    
    C11 — Implementability for Stratex demo-only
    Not implementable as a coded strategy from the video alone, even as a skeleton, without resolving the entry trigger. The only parts that can be carried forward without invention are the indicator definitions (EMA-34 High, EMA-34 Low, MA-100 length 100, source Close, MA type pinned) and the bias direction (MA-100 above band = sell-only, below = buy-only, subject to reconciling the price-vs-MA-100 formulation). Before any demo build: pin the entry trigger, entry price, stop option, target, trailing rule, large-candle threshold, flat-band test, timeframe, instruments and MA-100 type. The CoinSwitch chart shown in the video must be mapped to Stratex data; equivalence: TO_BE_PINNED. No live use is in scope.
    
    C12 — Open pins
    See P1–P13 below. The blocking pins are P1 (MA-100 type), P2/P3 (bias formulation), P4–P6 (entry trigger and entry price) and P8–P9 (stop and target).
    
    P1–P13 — Required-pins register, Candidate 3
    P1. MA-100 type: SMA vs EMA vs other moving-average type — TO_BE_PINNED.
    P2. Bias filter: MA-100 vs band (formulation b) vs price vs MA-100 (formulation a); whether both must hold — TO_BE_PINNED.
    P3. EMA period: confirm EMA-34 as coded (title/description EMA-13 recorded as an error) — TO_BE_PINNED for creator confirmation, though the video setup shows 34.
    P4. "Time inside the band": minimum candles/time, and what counts as inside (close / whole candle / any part) — TO_BE_PINNED.
    P5. Breakout/retest trigger: close beyond a band line, wick beyond, retest, rejection candle — definition and order — TO_BE_PINNED.
    P6. Entry price and entry candle: breakout-candle close, next open, retest price, or other — TO_BE_PINNED.
    P7. Band-slope / flat-band test: which line, lookback, slope threshold, "slightly angled" definition — TO_BE_PINNED.
    P8. Stop-loss: swing high/low vs band line; swing definition; buffer; buy-side stop definition — TO_BE_PINNED.
    P9. Target: 1:5 R vs 1:1.5 / 1:2 vs discretionary/trailing; is 1:5 exact or approximate — TO_BE_PINNED.
    P10. Trailing/exit rule: trailing step, trigger, and final exit condition — TO_BE_PINNED.
    P11. Large-candle filter: size threshold (ATR, % , candle range vs band width, or other) — TO_BE_PINNED.
    P12. Timeframe: 5 vs 10 vs 15 minutes as the single coded timeframe — TO_BE_PINNED.
    P13. Instruments, risk per trade %, position sizing, session/time rule, and Stratex symbol/data mapping — TO_BE_PINNED.
    
    ================================================================
    CROSS-CANDIDATE NOTES FOR STRATEX DEMO-ONLY
    - Common gaps across all three: no complete backtest with dates, capital, fees and a trade log is shown for any candidate except Candidate 1's summary figures (CLAIM — NOT EVIDENCE); no candidate gives a complete, numeric risk rule that is stated as the strategy's rule rather than as an example; no candidate gives a session/time filter; and no candidate supplies code or a settings file.
    - Candidate 2 is the only one with a stated position-size formula and a worked 1% example, and the only one whose entry, stop and target are all tied to the same signal candle. Candidate 1 is the only one with a 100-trade backtest summary as shown, but that summary has no dates, capital or trade log. Candidate 3 is the only one with no numeric evidence at all.
    - Do not mix rules across candidates (for example, do not apply Candidate 2's 1% risk or 1:2 R target to Candidate 1 or 3, and do not apply Candidate 1's SuperTrend settings to Candidate 3). Each P-register must be resolved per candidate.
    - All strategies are DEMO-ONLY research for Stratex. No live trading, no endorsement of any return, win-rate or "almost always wins" wording, and no use of a video profit claim as evidence is authorised by this research.
    
    FINAL VERDICTS
    Candidate 1, g-PLctW8aU0, DEMA + SuperTrend — NEEDS-PINS.
    Candidate 2, Q_ZBMYo8yfQ, BB + VWAP — NEEDS-PINS.
    Candidate 3, Wt6tmtNoTKo, EMA-34 Band + MA-100 — NEEDS-PINS.
    Ranking by determinism: 1) Candidate 2, BB + VWAP; 2) Candidate 1, DEMA + SuperTrend; 3) Candidate 3, EMA-34 Band + MA-100.
    
    Version 2 correction log
    G2 independent cross-check verdict: PASS-WITH-CORRECTIONS.
    1. Candidate 3, C1 — timeframe wording: changed "5–15-minute" to "5/10/15-minute" to reflect the three timeframes stated by the video: 5, 10 and 15 minutes.
    2. Candidate 3, C3/C4/C8 — omitted live-description statements: added the exact description lines:
    "Sell condition: price retests band from below + MA-100 above band + retest rejection"
    "Buy condition: price touches band from above + MA-100 below band + retest rejection"
    "Target: 1:5 R:R achievable with trailing and partial profit booking"
    The entry statements are recorded as additional description-level formulations, including the sell-side difference from the shortlist and transcript formulations. The target statement is recorded as an additional description-level 1:5 claim. These additions do not resolve the entry-sequence or target contradictions and do not resolve any pins.
    No other source text, metadata, C-sections, P-registers, cross-candidate notes, permanent-drop decisions, candidate verdicts or determinism rankings were changed.
    All three candidates remain NEEDS-PINS. The determinism ranking remains Candidate 2 first, Candidate 1 second, Candidate 3 third.
    End of Round 12 strategy research v2.
