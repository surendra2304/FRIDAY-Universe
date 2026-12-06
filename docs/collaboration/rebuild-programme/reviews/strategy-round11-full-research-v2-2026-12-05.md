FRIDAY Universe programme — Z AI reviewer lane 1 — STRATEGY RESEARCH ROUND 11, FULL RESEARCH v2
Date: 5 December 2026
Producer: Z AI lane 1
Verification date: 5 December 2026 (all C1 values below were re-checked on the live YouTube page on this date, and each video's full transcript and description were read on that page)
Scope: 3 shortlisted videos. None is from Rounds 8–10 and none is a permanent drop (68i_ROq2K3k, UmesZxd9U4o, ysyRcasvunM).
Demo-only research. NEVER adopt any profitability claim as fact. Every profit, win-rate and test figure below is reported as the video's claim only, never as a verified result.

Method note: For each candidate I opened the live YouTube page, expanded the description, opened "Show transcript", and read the transcript and description. Where a transcript line was truncated in the YouTube panel, I state that the value was not legibly stated and mark it TO_BE_PINNED rather than guessing it. Presenter names are marked NOT VERIFIED where no presenter name appears in the video transcript, description or on-screen credits as observed.

---

## CANDIDATE 1 — Video ID tQfZbC43uJc

### C1 — Identification, re-verified live 5 December 2026
- Exact title: "I Tested Supertrend + ATR + ADX… 184% Profit! (Full Strategy Breakdown)"
- Channel: Quant Tactics (12.1k subscribers as shown on the live page)
- Presenter: NOT VERIFIED — no presenter name appears in the transcript or description as observed.
- Published date: 27 Feb 2026
- Duration: 8:01 (live player total: 0:02 / 8:01)
- Views: 14,166 — DISCREPANCY TO NOTE: the brief supplied 14,536 views; the live YouTube page on 5 December 2026 showed 14,166 views. The live figure is used here as the verified figure.
- Likes: 304
- URL: https://www.youtube.com/watch?v=tQfZbC43uJc
- Description (first line, verbatim): "What happens when you combine Supertrend with EMA and ATR-ADX filters into a fully automated trading system? In this video, we'll build the entire strategy in Python, optimize it with Freqtrade, and test it on real market data to see if it can deliver consistent, profitable results."

### C2 — Exact entry rules, exit rules, stop-loss and take-profit as stated in the video
In the video's own words, in short:
- Long entry — all of the following must be true: "First, the closing price must be above the Supertrend line" (in an upward move); "Second, the price should also be above the 100 period EMA, which confirms we're in an uptrend"; "Third, we check if the ATR on the higher time frame, in this case, the 4hour chart, is above the [dynamic] threshold"; "And finally, we make sure the ADX [is above] the dynamic ADX threshold, which confirms that the trend is strong enough." "Once all these conditions [are] met, we enter a long position on the next candle."
- Short entry — mirror image: "First, the closing price must be below the super trend line"; "Second, the price should also be below the 100 period EMA, confirming a broader downtrend"; "Third, we check that the ATR on the higher time frame is above the dynamic ATR threshold"; "And finally, the ADX needs to be above the dynamic ADX threshold so we know the trend has strength." "Once all these conditions are met, we enter a short trade on the next candle."
- Exit / stop-loss: "For exiting the trade, we use the super trend line [as a] trailing stop. If the price closes below the super trend, we exit the trade and lock in our profits." For a short: "We use the super[trend as a] trailing stop. If the price closes above the super trend, we close the trade."
- Take-profit: No separate fixed take-profit is stated in the transcript. The exit is the Supertrend flip described above. Any fixed take-profit, minimal ROI or separate stop-loss percentage is TO_BE_PINNED (see C3 / C9).

### C3 — Every parameter value stated (exact numbers only; unstated = TO_BE_PINNED)
Stated:
- EMA: 100 period.
- Trading timeframe: 1 hour chart ("Even though we're trading on the 1 hour chart").
- Higher timeframe for ATR: 4 hour chart.
- ATR dynamic threshold: "quantile like the 40th percentile as a dynamic threshold" — "we'll only enter trades when volatility is higher than usual compared to recent [history]".
- ADX dynamic threshold: "When ATR is high, we require a higher ADX to confirm [the trend]. When ATR is low, we allow a lower ADX threshold."
- Entry timing: on the next candle after all conditions are met on a closed candle.
TO_BE_PINNED:
- Supertrend period — TO_BE_PINNED. Not stated in the transcript or description. A comment on the video itself asks: "what Supertrend period and multiplier d[o you use?]" — confirming this is unstated in the video as published.
- Supertrend multiplier — TO_BE_PINNED.
- ATR period — TO_BE_PINNED.
- ADX period — TO_BE_PINNED.
- Quantile lookback window for the 40th-percentile ATR threshold — TO_BE_PINNED (the percentile is stated; the window over which it is computed is not).
- Dynamic ADX threshold formula / mapping from ATR to ADX threshold — TO_BE_PINNED. The video states only the direction of the relationship, not a formula, a base value or a range.
- Freqtrade optimisation ranges, walk-forward window sizes, number of walk-forward folds / in-sample and out-of-sample split dates — TO_BE_PINNED. The video says it uses walk-forward analysis and that the goal is to "identify the optimal combination that maximizes profit while minimizing draw down", but no ranges, windows or dates are stated in the legible transcript.
- Fixed stop-loss percentage, minimal ROI, trailing-stop offset / positive offset, and any position-sizing rule — TO_BE_PINNED. Freqtrade code is visible on screen in the video, but the relevant values were blurred / not legible in the observed frames; they must not be quoted from that image.

### C4 — Codable core (minimal deterministic rule set)
Inputs: 1-hour OHLCV candles; 4-hour OHLCV candles for ATR; close price; Supertrend line (period TO_BE_PINNED, multiplier TO_BE_PINNED); EMA(100) on the 1-hour chart; ATR on the 4-hour chart; ADX (period TO_BE_PINNED); ATR 40th-percentile threshold (lookback TO_BE_PINNED); dynamic ADX threshold (formula TO_BE_PINNED).
Long condition (all must be true on a closed candle): close > Supertrend AND close > EMA(100) AND ATR(4h) > dynamic ATR threshold (40th percentile) AND ADX > dynamic ADX threshold. Then enter long at the open of the next candle.
Short condition (all must be true on a closed candle): close < Supertrend AND close < EMA(100) AND ATR(4h) > dynamic ATR threshold AND ADX > dynamic ADX threshold. Then enter short at the open of the next candle.
Exit long: close < Supertrend (Supertrend trailing stop). Exit short: close > Supertrend.
Outputs: long / short / flat signal per candle; no separate take-profit output is defined in the video.
This core is NOT implementable as stated until every TO_BE_PINNED item in C3 is resolved.

### C5 — What the video claims (the video's claim ONLY)
- "It delivered a 184% cumulative return with a maximum draw down of just 15%." Test conditions as stated in the video: "ARB perpetual futures using 13 months of out-of-sample data."
- "Monthly returns ranged from -9% to plus 42%."
- "And the strategy remained profitable in eight out of 13 months."
- "It executed an average of 3.1 trades per month, meaning the strategy stays selective, avoids overtrading."
- "The maxim[um losing streak] was 3 months, but the losses were relatively mild." (The exact noun before "was 3 months" was truncated in the transcript panel; the 3-month figure is quoted as stated, with that qualification.)
- "The strategy also performed well on ADA perpetual [futures], delivering a 91% cumulative return with a maximum draw down of only 11%."
- "Of course, back test results don't guarantee future performance" — the video's own caveat, quoted verbatim.
- No win rate is stated in the legible transcript for this strategy. Win rate is TO_BE_PINNED / not stated.
- None of the above is a verified result. All figures are the video's claims only.

### C6 — Determinism assessment
Mostly rule-shaped, but with material discretionary / undefined parts:
- Fully rule-based as stated: close vs Supertrend, close vs EMA(100), entry on the next candle, exit on a Supertrend flip on close.
- NOT rule-based as stated: the dynamic ATR threshold (percentile stated, lookback not stated); the dynamic ADX threshold (no formula, base or range); Supertrend period and multiplier; ATR and ADX periods; the optimisation / walk-forward procedure (described in words only, no windows or ranges); and the on-screen Freqtrade code, which is presented as the implementation but whose parameter values are not legibly stated in the transcript or description. A developer cannot reproduce the video's 184% claim from the video alone.

### C7 — Risks and failure modes stated or visible in the video
- Ranging / sideways markets: the video's stated reason for the ATR and ADX filters is to "filter out sideways markets" and "avoid entering trades during weak or ranging markets". It says: "We can't rely on the super trend alone."
- Low volatility / quiet markets: "When ATR is low, the market is likely quiet and rangi[ng]."
- Lag: Supertrend is described as using ATR to adjust for volatility and as "more responsive to realtime price action compared to traditional moving averages", but it remains a trend-following, lagging construction; entry is only on the next candle after a close, so a fast reversal can occur before entry.
- Overfitting risk: the video says walk-forward analysis is used to reduce "the risk of overfitting" and to avoid "optimizing once and hoping for the best" — i.e. the risk is acknowledged, not eliminated.
- Backtest-only evidence: the video's own caveat is that "back test results don't guarantee future performance". Monthly returns include a -9% month and 5 of 13 months were not profitable.
- Parameter sensitivity is visible, not quantified: the entire result depends on optimised parameters whose values and ranges are not stated in the video.

### C8 — Demo-only implementation notes
Programme demo constraints (from the programme brief, NOT from the video): venue Binance demo-fapi; risk limits 0.1% per trade, 2% heat cap, 5% drawdown kill, 3% daily breaker, 3x leverage. None of these limits is stated in the video; they must be imposed by the demo implementation, not inferred from the video.
What must be pinned before any implementation task is designed: Supertrend period and multiplier; ATR period; ADX period; ATR quantile lookback; dynamic ADX formula; Freqtrade optimisation ranges and walk-forward windows; fixed stop-loss / minimal ROI / trailing-stop parameters if any are to be used; the exact 13-month out-of-sample period; and whether the ADA 91% result used the same parameters as the ARB result.

### C9 — Source-code availability
No repository and no code pasted in the description. The description links to Patreon for "This Strategy File" and for a "Build an ETF Momentum Strategy with Python" post, and the video says "we've made it accessible with full code along with a complete [Freqtrade] and walk forward analysis cour[se] in the description below." The full code is therefore paywalled / Patreon-gated as presented, not freely available in the description. No GitHub link was observed.

### C10 — Timeframe(s)
Trading timeframe: 1 hour. Higher timeframe for ATR: 4 hour. No other timeframe is stated for entry.

### C11 — Asset(s) tested
ARB perpetual futures (primary, 13 months out-of-sample) and ADA perpetual futures (secondary confirmation). No spot, forex or equity test is stated. A comment asks "Can it be tested on ES or GC futures? Will it work just as well?" — that question is unanswered in the video as observed.

### C12 — Conflicting statements inside the video
- The title and opening describe "Supertrend + ATR + ADX", while the strategy as explained also depends on a 100 EMA trend filter; the EMA is a fourth, essential component, not a minor addition.
- The transcript's automatic transcription renders "Freqtrade" as "Fract Trade" / "Freck Trade"; this is a transcription artefact, not a substantive conflict, but the tool name should be read as Freqtrade.
- The video presents the system as "fully automated" while the parameter values needed to automate it are not stated in the video itself; the code that would resolve them is behind a Patreon link.
- No direct numerical contradiction was found between the spoken monthly range (-9% to +42%) and the on-screen monthly-return chart, whose bars are consistent with that range; individual monthly values on that chart were not legibly quotable and are not quoted here.

---

## CANDIDATE 2 — Video ID 8DY59qAj2ZA

### C1 — Identification, re-verified live 5 December 2026
- Exact title: "I TESTED Ichimoku Cloud Strategy 200 TIMES (Best Messy Indicator EVER) | Win Rate?"
- Channel: TRADING RUSH (verified channel; 352k subscribers as shown on the live page)
- Presenter: NOT VERIFIED — no presenter name appears in the transcript or description as observed.
- Published date: 12 Nov 2025
- Duration: 8:47 (live player total: 0:15 / 8:47)
- Views: 10,697 (matches the brief exactly)
- Likes: 250 (matches the brief exactly)
- URL: https://www.youtube.com/watch?v=8DY59qAj2ZA
- Description (first line, verbatim in substance): "What's the win rate of the Best Messy Trading Indicator Ever created? I tested the Ichimoku Kinko Hyo Trading Strategy 200 Times!"

### C2 — Exact entry rules, exit rules, stop-loss and take-profit as stated in the video
In the video's own words, in short:
- Long entry: "When the conversion line crosses above the baseline, something like this, it's an entry point to buy." "When the crossover happens, it has to be above the cloud, and that cloud has to be green. The entry candle's closing price should be above the conversion and the baseline. Also, the crossover should happen above the cloud." "Also, to make sure we take trades in a long uptrend, the price has to be above the 200 period moving average."
- Short entry: "The sell setup is really similar. The price has to be below the 200 period moving average to make sure it's a downtrend." "The conversion line has to cross below the baseline and that crossover has to happen below the red cloud. And [the entry candle's closing price should be below the conversion and the baseline]."
- Stop-loss: "As for the stop-loss, in a short setup, it goes above the baseline" and in a long setup "it goes below the baseline." Repeated later: "usually I set the stop-loss below the baseline."
- Take-profit: fixed reward-to-risk, not a cloud exit: "with a 1.5 to 1 reward risk ratio" / "with a 1.5:1 reward risk ratio". No trailing stop and no exit on a reverse crossover is stated.
- Market-regime condition for the extreme tests: trades were taken only in the filtered market (see C10/C11); the video says "you can only use the code or a trading bot in good market conditions and stop it in bad [market conditions]."

### C3 — Every parameter value stated (exact numbers only; unstated = TO_BE_PINNED)
Stated:
- Ichimoku settings as shown on the chart overlay: "Ichimoku 9 26 52 26" — i.e. Tenkan / conversion 9, Kijun / baseline 26, Senkou B 52, displacement 26, as displayed on screen.
- 200 period moving average (trend filter).
- Reward-to-risk: 1.5:1.
- Entry timeframe in the extreme tests: 30 minutes.
- Market-filter timeframe: 1 day.
- Number of trades in each extreme test: 100 trades in the extremely good market and 100 trades in the extremely bad market (200 total in this video).
- Break-even win rate at 1.5:1: 40%, as stated in the video ("remember that the break even win rate is 40%").
TO_BE_PINNED:
- Whether the "200 period moving average" is a simple moving average or an exponential moving average — TO_BE_PINNED. The transcript uses "200 period moving average" for the entry rule and, separately, "EMA on the 1-day time frame" for the market filter, without stating that EMA's period. See C12.
- The period of the 1-day EMA used to filter good vs bad markets — TO_BE_PINNED.
- The exact definition of "clearly staying above" the 1-day EMA — TO_BE_PINNED (how many candles, how far above, and how "clearly" is measured are not stated).
- The exact definition of the "red boxes" used to select trades in the bad-market test vs the good-market test — TO_BE_PINNED. The video says: "In the extremely good market test, I took a 100 trades where I didn't draw the red boxes. And in the extremely bad market test, I took 100 trades where I drew the red boxes." What a red box marks (a condition, a region, a manual exclusion) is not defined in the legible transcript.
- Entry execution timing (entry at the close of the crossover candle vs the open of the next candle) — TO_BE_PINNED. The entry candle's closing price is a condition, but the execution bar is not explicitly stated.
- The exact stop-loss distance: "below the baseline" / "above the baseline" is stated, but no offset in price, ATR or pips is stated — TO_BE_PINNED.
- Chikou Span / lagging span: removed from the settings for this strategy ("removing the leading span A, B, and the lagging span from its settings"), so it is not a condition; its displacement value, if it were to be restored, is TO_BE_PINNED.
- The maximum winning streak in the good-market test ("won [several] in a row and only lost three trades in a row") — the winning-streak number was truncated in the transcript panel and is TO_BE_PINNED / not legibly stated.

### C4 — Codable core (minimal deterministic rule set)
Inputs: 30-minute OHLCV candles; 1-day OHLCV candles for the market filter; Tenkan-sen (9), Kijun-sen (26), Senkou Span A and B forming the cloud (52 / displacement 26 as shown); 200-period moving average (type TO_BE_PINNED); 1-day EMA (period TO_BE_PINNED).
Long condition (all must be true): Tenkan crosses above Kijun; the crossover occurs above the cloud; the cloud is green; the crossover candle's close is above both Tenkan and Kijun; price is above the 200-period moving average; and the 1-day market filter says the market is good (definition TO_BE_PINNED). Then enter long.
Short condition (mirror): Tenkan crosses below Kijun; the crossover occurs below the cloud; the cloud is red; the crossover candle's close is below both Tenkan and Kijun; price is below the 200-period moving average; and the market filter condition (TO_BE_PINNED) is met. Then enter short.
Stop-loss long: below the Kijun-sen (baseline) at entry (offset TO_BE_PINNED). Stop-loss short: above the Kijun-sen (offset TO_BE_PINNED).
Take-profit: 1.5 times the stop-loss distance from the entry price (1.5:1 reward-to-risk).
Outputs: long / short entry, fixed stop-loss price, fixed take-profit price. No trailing or cloud-based exit is defined.
This core is NOT implementable as stated until the market-filter definition, the 200-period average type, the 1-day EMA period, the stop-loss offset and the entry execution bar are pinned.

### C5 — What the video claims (the video's claim ONLY)
- Prior test (mostly good market, before this video): "it got around a 53% win rate with a 1.5:1 reward risk ratio."
- Extremely good market, this video, 100 trades: "the Ichimoku cloud trading strategy got around a 58% win rate."
- Extremely bad market, this video, 100 trades: "the Ichimoku cloud got around a 39% win rate which is around the break even 40% win rate." The win rate "at one point went up to 46%" during that test.
- Comparison in the bad market, as claimed in the video: "The MACD strategy on the other hand in the same bad market [got a] lower 32% win rate."
- TR Score (the channel's own score, as claimed in the video): good market "35.6" in total — TO_BE_PINNED / not independently verified in this cross-check; bad market "17" in total. Sub-scores as legibly stated: good market — win rate 7.6 out of 10, easy to use 4 out of 10, quality of trades 9 out of 10; bad market — win rate TO_BE_PINNED / not independently verified in this cross-check, quality of trades 4 out of 10, consistency 1 out of 10. Other sub-scores (good-market consistency; bad-market easy to use) were truncated in the transcript panel and are not quoted here.
- The video's own summary claim: "even though the Ichimoku cloud is one of the ugliest things you will ever see in [trading], [it works] in both good and bad markets."
- None of the above is a verified result. All figures are the video's claims only, under the video's own test conditions (see C10/C11).

### C6 — Determinism assessment
Partly rule-based, with a discretionary regime gate at its centre:
- Fully rule-based as stated: Tenkan/Kijun crossover; crossover above/below the cloud; cloud colour (green/red); entry-candle close above/below Tenkan and Kijun; price above/below the 200-period moving average; stop-loss relative to the baseline; fixed 1.5:1 take-profit.
- Discretionary / undefined: the good-market vs bad-market filter ("clearly staying above" a 1-day EMA of unstated period); the "red boxes" used to select the 100 trades in each extreme test; and the video's own instruction to use a bot only in good conditions and stop it in bad conditions — which requires a trader to judge the regime in real time. The video itself flags a codability problem: "Normally, the pullback stop-loss is difficult to set using code or a script" (see C12).
- The removal of Leading Span A, Leading Span B and the lagging span from the settings is stated as a simplification ("We only need these three things" — the cloud, the conversion line and the baseline), but the cloud itself is formed from the leading spans, so a developer must pin exactly which plotted objects remain. At 1:05 the on-screen Ichimoku settings panel still shows Lagging Span, Leading Span A and Leading Span B ticked, while the transcript says they are being removed; the exact plotted objects remaining after removal are therefore TO_BE_PINNED / not visually confirmed in that frame, and the settings-panel frame should not be cited as showing the removal completed.

### C7 — Risks and failure modes stated or visible in the video
- Blind use in any market: "But remember that you can't get a high win rate if you blindly use it in any market condition."
- Bots in unfiltered markets: "trading bots get a much lower win rate [in the long run]. They get a break even win rate in the long run" when the good-market filter is not applied.
- Bad markets: even in the video's bad-market test the profit graph "went down" overall, despite a win rate near break-even; the video expects "around a break even win rate even if you take 100,000 trades" in an extremely bad market.
- Messy / lagging indicator: the video opens by calling Ichimoku "one of the best indicators ever created, but it sure does look like a bunch of garbage" and "an ugly mess"; it is a lagging, multi-line system, so crossovers can arrive late and whipsaw in choppy conditions.
- Easy-to-use penalty: the channel itself scores it only 4 out of 10 for easy to use, the lowest category alongside its other scores, because of the number of lines and conditions.
- Consecutive losses: the video notes other strategies "can have continuous lo[sses]" in a bad market and that Ichimoku "can also do that", although its extra filters and flatter profit graph made the drawdown "relatively lower than with other strategies".

### C8 — Demo-only implementation notes
Programme demo constraints (from the programme brief, NOT from the video): venue Binance demo-fapi; risk limits 0.1% per trade, 2% heat cap, 5% drawdown kill, 3% daily breaker, 3x leverage. None of these limits is stated in the video; they must be imposed by the demo implementation, not inferred from the video. Note in particular that the video's own risk is defined only as a distance to the Kijun-sen baseline; converting that distance into the programme's 0.1%-per-trade limit requires a position-sizing rule that the video does not state.
What must be pinned before any implementation task is designed: the 200-period average type (SMA vs EMA); the 1-day EMA period and the exact "clearly staying above" rule; the red-box selection rule; the stop-loss offset; the entry execution bar; whether shorts are to be tested at all in the demo (the extreme tests in the video were long-only — see C11); and whether the Chikou Span and leading spans are to be restored or left removed.

### C9 — Source-code availability
No repository and no strategy code in the description. The description links to the channel's website (https://tradingrush.net), its BackTester web app (https://tradingrush.net/backtester/), a free Trend Finder tool, a newsletter and a TR Score page. No Pine Script or Python code for this Ichimoku strategy was observed in the description. The video says "this entire strategy can be automated very easily" and "you can only use the code or a trading bot in good market conditions", but it does not publish that code in the description as observed.

### C10 — Timeframe(s)
Entry / execution timeframe in the extreme tests: 30 minutes. Market-filter timeframe: 1 day. The general rules section does not state a single timeframe; the 30-minute and 1-day timeframes are stated in the testing section.

### C11 — Asset(s) tested
- Extremely good market: "the gold USD chart because it has been in an excellent uptrend for a long while" — XAUUSD / Gold Spot vs U.S. Dollar, shown on screen as "Gold Spot / U.S. Dollar · 30 · OANDA".
- Extremely bad market: the asset is NOT named in the legible transcript. The video's opening chart is shown as "Euro / Japanese Yen · 30 · OANDA" (EURJPY), but that chart is not identified in the transcript as the bad-market test chart, so it must NOT be assumed to be the bad-market asset. Bad-market asset is TO_BE_PINNED.
- Prior mostly-good-market test: asset and timeframe are not restated in this video's legible transcript; they are TO_BE_PINNED for this round.
- The extreme tests were long-only: "I only took long trades on it with a 1.5 to 1 reward risk ratio" (good market). No short trades were taken in the 100-trade good-market or 100-trade bad-market tests as described, even though short rules are given in the rules section.

### C12 — Conflicting statements inside the video
- Automation: the video says "this entire strategy can be automated very easily" and, in the same passage, that "the pullback stop-loss is difficult to set using code or a script". Those two statements sit in tension; the transcript as shown does not resolve whether the difficulty is overcome by the fixed baseline stop-loss or remains a limitation.
- 200-period average vs 200 EMA: the entry rule says "200 period moving average"; the market-filter passage says "EMA on the 1-day time frame". The video does not state whether these are the same indicator or two different ones, nor the EMA's period.
- Good-market-only automation vs a 200-trade claim: the headline is "I TESTED Ichimoku Cloud Strategy 200 TIMES", but the 200 trades are split into two deliberately selected extreme regimes (100 good, 100 bad), and the video then advises using a bot only in good conditions — so the headline total is not a single unconditional 200-trade result.
- Score arithmetic: the good-market TR Score total is stated as 35.6 — TO_BE_PINNED / not independently verified in this cross-check — and the bad-market total as 17, but not all component sub-scores are legibly stated in the transcript, so the totals cannot be independently recomputed from the transcript as observed; they are quoted as the video's claims only.

---

## CANDIDATE 3 — Video ID ncJKep-6vU8

### C1 — Identification, re-verified live 5 December 2026
- Exact title: "Donchian Channel Crypto Trading Strategy That Works at Every Parameter"
- Channel: neurotrader (70k subscribers as shown on the live page)
- Presenter: NOT VERIFIED — no presenter name appears in the transcript or description as observed.
- Published date: 23 Jan 2023
- Duration: 8:26 (live player total: 0:08 / 8:26)
- Views: 22,782 (matches the brief exactly)
- Likes: 629 (matches the brief exactly)
- URL: https://www.youtube.com/watch?v=ncJKep-6vU8
- Description (first lines, verbatim): "Showing off a trend-following Donchian channel breakout trading strategy that has one parameter. The strategy has maintained a positive expectancy in the past regardless of the parameter value selected. Python code for the strategy is shown."

### C2 — Exact entry rules, exit rules, stop-loss and take-profit as stated in the video
In the video's own words, in short:
- Long entry: "the strategy takes a long position when the price closes above the upper channel line".
- Long exit / reversal: "this position is held until the price closes below the lower channel line once this downward breakout happens the position reverses the long position is closed and a short position is opened".
- Short entry / holding: "the short position is held until another upward breakout happens".
- Always in the market: "this strategy always has a position in the market either long [or] short".
- Stop-loss: No separate stop-loss is stated. The exit is the opposite breakout described above.
- Take-profit: No separate take-profit is stated. The exit is the opposite breakout described above.
- Channel definition: "channel which is the trailing highest high and lowest low with a set look back. I made two modifications to this [c]hannel first I use the close price only so we're looking at the highest close and the lowest close and the look back". "The second modification is only to make visualization more clear I lag the trailing highest and lowest close values by one bar and reduce the [l]ook [b]ack by one this way we can actually see the price close above the channel making the breakouts clearer".
- Signal timing in the Python implementation: "the signal column has a value of 1 or negative one for eac[h bar] denoting the strategy's position for the next bar".

### C3 — Every parameter value stated (exact numbers only; unstated = TO_BE_PINNED)
Stated:
- Lookback parameter (length): 72, as shown in the Pine Script code in the description ("length = input.int(72, minval=4)") and on the chart ("DC 72"). The video says: "I'm [choosing] three days as the look back" — 72 hours on a 1-hour timeframe, consistent with 72.
- Lookback range analysed: "from 12 to 672 which is 12 hours to four weeks".
- Minimum lookback in the Pine input: 4.
- Trading fee assumption: "trading fee is 0.1 percent of the order volume and to complete a trade we have to pay that twice onc[e]" (i.e. 0.2% per round trip).
- Average-trade guidance: "an average trade [return] of at least one percent is a good [t]arget to strongly overcome the effects of fees and slippage"; trades with a "percentage return [that] is positive but below about 0.2 percent we still lose because of fees".
- Pine Script code as shown in the description (exact): length = input.int(72, minval=4); lower = ta.lowest(close[1], length - 1); upper = ta.highest(close[1], length - 1); buy = ta.crossover(close, upper) and sig != 1; sell = ta.crossunder(close, lower) and sig != -1; sig is set to 1 on buy and -1 on sell. Note: this code is an indicator that plots "Long" / "Short" labels; it contains no position sizing, stop-loss, take-profit or strategy.* order logic.
TO_BE_PINNED:
- The exact average losing-trade percentage at the 72 lookback — TO_BE_PINNED. The transcript states the average winning trade (see C5) but the losing-trade figure was truncated in the transcript panel and is not quoted here.
- Sharpe ratio, Sortino ratio and profit factor at the 72 lookback — TO_BE_PINNED. The video shows these as graphs over the lookback range and defines them in words, but no numeric value at 72 is legibly stated in the transcript.
- The exact number of trades at the 72 lookback — TO_BE_PINNED (not legibly stated in the transcript).
- The exact end year of the backtest data — TO_BE_PINNED. The transcript states data "from January 1st 2018 to September 1" with the year truncated in the panel; do not assume 2022 or 2023.
- The exact list of multi-asset pairs tested — TO_BE_PINNED (see C11).
- The fixed amount subtracted for fees / slippage in the Python backtest ("subtract a fixed amount from the strategy return") — TO_BE_PINNED. The amount is not legibly stated in the transcript.
- Initial position at the start of the backtest (long, short, or flat until the first breakout) — TO_BE_PINNED. The video says the strategy "always has a position", but does not state the initial position.

### C4 — Codable core (minimal deterministic rule set)
Inputs: 1-hour OHLCV candles (close only for the channel); lookback length N (72 in the worked example; range analysed 12–672).
Definitions (exactly as in the description code): upper = highest close over the previous N-1 bars, lagged by one bar (ta.highest(close[1], length - 1)); lower = lowest close over the previous N-1 bars, lagged by one bar (ta.lowest(close[1], length - 1)).
Long: if close crosses above upper and the current signal state is not already long (sig != 1), set sig = 1 (long). Short: if close crosses below lower and the current signal state is not already short (sig != -1), set sig = -1 (short).
Position: the signal value (+1 or -1) is forward-filled and denotes the position for the next bar; the strategy is always in the market, long or short, and reverses on the opposite breakout. There is no separate stop-loss and no separate take-profit.
Outputs: position +1 (long) or -1 (short) per bar.
This is the most completely specified core of the three candidates. The remaining pins are the initial position, the fee/slippage amount in the Python backtest, and the numeric performance values at N = 72 listed in C3.

### C5 — What the video claims (the video's claim ONLY)
- "The strategy has maintained a positive expectancy in the past regardless of the parameter value selected" (description) and "nearly every look back value" (transcript, 0:07) — the video's claim, not a verified result.
- At the selected lookback of 72 (3 days): "having a win rate of about 36 percent" — TO_BE_PINNED / not independently verified in this cross-check; the transcript at 5:57–6:03 begins mid-sentence, "percent which I know sounds unappealing but the average winning trade gains 10 percent…", so "36" was not legibly readable. The average winning trade gains 10 percent is legible and confirmed. The losing-trade figure is not legibly stated and is not quoted.
- "The average hold time for a winner is more than twice as long as a loser."
- Maximum consecutive losers at the 72 lookback: 7 — TO_BE_PINNED / not independently verified in this cross-check; the transcript segments at 6:45 ("…I included the max number of consecutive losers…") and 6:53 ("not fun and not for the faint of heart…") are truncated in the panel, and the number 7 was not legibly readable.
- "The average winning trade gains 10 percent" (at the 72 lookback, as stated in the trade-statistics section).
- Multi-asset claim: "The Profit fac[tor is above 1] across the parameter space" for many cryptocurrency pairs, with the qualification that "the strategy struggles at lower lookbacks for algorand and Litecoin but o[therwise performs] at most lookbacks for many cryptocurrency pairs".
- Performance-metric definitions as stated in the video: "the profit factor is the sum of the winning returns divided by the sum of the losing [returns]"; Sharpe ratio is "the mean return divided by the standard deviation of returns"; Sortino ratio is "the mean return divided by the standard deviation of the losing [r]eturns"; annualisation is "by multiplying by the square root of the number of bars in a year".
- None of the above is a verified result. All figures are the video's claims only, under the video's own test conditions (1-hour Binance data, 0.1% fee per order, log returns, equity curve estimated by cumulative sum of strategy returns — the video itself says "this isn't a perfect [e]quity curve … it's a great estimate").

### C6 — Determinism assessment
Fully rule-based as stated, with two judgement points:
- Fully rule-based: close-only Donchian channel; lagged highest/lowest close; crossover / crossunder on close; state variable sig (+1 / -1) forward-filled; always-in reversal; position for the next bar; one parameter (N); fee assumption (0.1% per order) stated; backtest method described (rolling minimum/maximum, signal column, log return multiplied by the signal, fee subtracted).
- Judgement / unstated: the choice of N = 72 is explicitly arbitrary — "this decision is mostly arbitrary three days seems reasonable to me" — and the video says "it really doesn't matter in terms of performance what look back v[alue you choose]" within the plateau; and the initial position, the exact fee/slippage subtraction in Python, and the numeric Sharpe / Sortino / profit-factor values at N = 72 are not legibly stated. Those are pins, not discretion in the trading rule itself. No "looks good" entry filter is used.

### C7 — Risks and failure modes stated or visible in the video
- Low win rate is psychologically hard: "having a win rate of 35 percent is hard to live with", "losing seven trades in a row is not fun and not for the faint of heart" — the number seven / maximum consecutive losers figure is TO_BE_PINNED / not independently verified in this cross-check — "trading requires discipline".
- Fee cliff at low lookbacks: "this large [c]liff we see at the lower values of the parameter … is here solely because of tr[ading fees]"; average trades below about 0.2% lose after fees even when the gross return is positive.
- Always-in exposure: the strategy "always has a position in the market either long [or] short", so there is no flat / cash state and no separate stop-loss to cap a single adverse move; the only exit is the opposite breakout, which in a ranging market can produce repeated reversals.
- Trend-following asymmetry: "low win rate small losers [b]ig [w]inners"; the return distribution has "a positive skew" and "a fat tail" — the edge depends on capturing that tail, which the video says is "the entire purpose of trend following".
- Parameter risk is stated to be low but not zero: the video argues the strategy is hard to overfit because "either the [s]implicity of the strategy makes it difficult to overfit", while also showing that performance is not uniform — it "struggles at lower lookbacks for algorand and Litecoin".
- Backtest approximation: the equity curve is "a great estimate", not a perfect equity curve, and returns are log returns with a fixed fee/slippage subtraction, not live fills.

### C8 — Demo-only implementation notes
Programme demo constraints (from the programme brief, NOT from the video): venue Binance demo-fapi; risk limits 0.1% per trade, 2% heat cap, 5% drawdown kill, 3% daily breaker, 3x leverage. None of these limits is stated in the video; they must be imposed by the demo implementation, not inferred from the video. Note the conflict to resolve at design time: the video's system is always-in with no stop-loss, so the programme's 0.1%-per-trade risk limit and 5% drawdown kill cannot be taken from the video — they must be defined as demo overlays (for example, a maximum adverse excursion / kill rule), and that overlay must be recorded as a programme addition, not as part of the video's strategy.
What must be pinned before any implementation task is designed: initial position; the exact fee/slippage amount in the Python backtest; the numeric Sharpe / Sortino / profit-factor and trade-count values at N = 72; the exact backtest end date; the exact multi-asset list; and how the always-in rule interacts with the programme's heat cap, drawdown kill and daily breaker.

### C9 — Source-code availability
Pine Script indicator code is published in full in the video description (see C3 for the exact code lines). The description says "Python code for the strategy is shown" — the Python implementation is shown in the video and described in the transcript ("here's a python implementation of the strategy it starts by [c]omputing the rolling minimu[m] …"), but no Python code was observed pasted in the description as read on 5 December 2026. No repository link was observed. The Pine code is an indicator (plot / plotshape), not a strategy with orders.

### C10 — Timeframe(s)
1 hour, from Binance ("a one hour time frame from binance.com"). No other timeframe is used for entry. Annualisation in the video uses the square root of the number of bars in a year on that timeframe.

### C11 — Asset(s) tested
Primary: Bitcoin (BTCUSDT on Binance, 1-hour, as shown on screen). Multi-asset testing: "a variety of common cryptocurrency pairs" — Ethereum and Cardano trade statistics are shown, and Algorand and Litecoin are named as struggling at lower lookbacks. The full list of pairs and the exact per-asset statistics are not legibly stated in the transcript and are TO_BE_PINNED; do not assume a complete list from the chart tickers visible on screen.

### C12 — Conflicting statements inside the video
- Win rate: the trade-statistics section states "about 36 percent" — TO_BE_PINNED / not independently verified in this cross-check — while the later conclusion passage says "having a win rate of 35 percent is hard to live with". This is most plausibly rounding of the same figure, but the two numbers differ as stated and are both quoted here; the 36% figure is the one tied to the 72-lookback statistics.
- Title vs qualification: the title says the strategy "Works at Every Parameter", while the video itself shows profit factor below 1 at some low lookbacks for Algorand and Litecoin, a fee cliff at low lookbacks, and a description claim of "positive expectancy … regardless of the parameter value selected". The title is therefore broader than the video's own qualified results.
- "Python code for the strategy is shown" (description) vs the code actually published in the description, which is Pine Script only. The Python code is shown in the video, not pasted in the description as observed.
- No other direct numerical contradiction was found in the legible transcript.

---

## DETERMINISM RANKING (most fully rule-based first)

1. **Candidate 3 — Donchian Channel (ncJKep-6vU8) — most deterministic.** One parameter (N = 72 in the example), close-only channel, lagged highest/lowest close, explicit crossover / crossunder reversal, always-in state variable, position for the next bar, and the Pine code published in the description. The only material pins are the initial position, the Python fee/slippage amount and the numeric performance values at N = 72.
2. **Candidate 2 — Ichimoku Cloud (8DY59qAj2ZA) — second.** Entry, stop-loss and take-profit are all stated as explicit conditions (Tenkan/Kijun crossover, cloud colour and position, entry-candle close, 200-period average, baseline stop-loss, fixed 1.5:1 target), but the system cannot be run as stated without a discretionary good-market / bad-market regime judgement and the "red boxes" selection rule, and the 200-period average type and 1-day EMA period are unstated.
3. **Candidate 1 — Supertrend + ATR + ADX (tQfZbC43uJc) — least deterministic.** The entry/exit shape is rule-like, but the Supertrend period and multiplier, the ATR and ADX periods, the ATR quantile lookback and the dynamic ADX formula are all unstated, the optimisation / walk-forward procedure is described only in words, and the implementation code is behind a Patreon link rather than stated in the video.

All 3 candidates are NEEDS-PINS until every TO_BE_PINNED parameter is resolved from the video or a stated source. No candidate is cleared for implementation design on the evidence in this round alone.

---

## CONSOLIDATED TO_BE_PINNED LIST

Candidate 1 (tQfZbC43uJc):
- Supertrend period; Supertrend multiplier; ATR period; ADX period; ATR 40th-percentile lookback window; dynamic ADX threshold formula / base / range; Freqtrade optimisation ranges and walk-forward windows and dates; fixed stop-loss / minimal ROI / trailing-stop parameters if any; exact 13-month out-of-sample period; whether the ADA parameters match the ARB parameters; win rate (not stated).

Candidate 2 (8DY59qAj2ZA):
- 200-period moving average type (SMA vs EMA); 1-day EMA period; exact "clearly staying above" rule; red-box selection rule for the 100-trade tests; entry execution bar (close of crossover candle vs open of next candle); stop-loss offset from the baseline; bad-market asset name; prior mostly-good-market test asset and timeframe; maximum winning streak in the good-market test; good-market consistency sub-score and bad-market easy-to-use sub-score (truncated in transcript).
- Good-market TR Score total "35.6" and bad-market win-rate sub-score 4 out of 10 — TO_BE_PINNED / not independently verified in this cross-check; exact plotted objects remaining after removal of Leading Span A, Leading Span B and the lagging span — TO_BE_PINNED / not visually confirmed in the 1:05 settings-panel frame.

Candidate 3 (ncJKep-6vU8):
- Average losing-trade percentage at N = 72; Sharpe ratio, Sortino ratio and profit factor at N = 72; number of trades at N = 72; exact backtest end year (data "from January 1st 2018 to September 1", year not legibly stated); full multi-asset pair list and per-asset statistics; fixed fee/slippage amount subtracted in the Python backtest; initial position (long / short / flat) at the start of the backtest.
- Win rate of about 36 percent at N = 72 and maximum consecutive losers of 7 at N = 72 — TO_BE_PINNED / not independently verified in this cross-check.

Cross-candidate / programme pins (all candidates):
- How each video's exit / stop-loss maps onto the programme demo limits (0.1% per trade, 2% heat cap, 5% drawdown kill, 3% daily breaker, 3x leverage, Binance demo-fapi) — these limits are programme constraints, not video rules, and the mapping must be defined explicitly for each candidate before any implementation task is designed.
- Live-view discrepancy for Candidate 1: brief 14,536 views vs live 14,166 views on 5 December 2026 — live figure used; no other C1 discrepancy was found (Candidates 2 and 3 matched the brief exactly on views, likes, date and duration).

End of Round 11 full research v2.
