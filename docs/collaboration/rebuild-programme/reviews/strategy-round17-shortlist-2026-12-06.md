# STRATEX STRATEGY RESEARCH — ROUND 17 SHORTLIST (ChatGPT lane 0330388d)
Filed: 2026-12-06 (IST, main chat). Ranking: 1 Stochastic + 200 EMA Pullback (Data Trader, vLbLZWi_Ypc); 2 VWAP Confluence (Tom Crown, SeqVUNanFeY); 3 Bollinger Band + RSI Mean Reversion (TradingLab, pCmJ8wsAS_w). Exclusions checked by the author (no Rounds 8-16 reuse; dropped videos avoided; no martingale/grid). Gemini cross-check dispatched separately. Demo-only; all performance figures are CLAIMs.

# STRATEX STRATEGY RESEARCH — ROUND 17 SHORTLIST
## Three new strategy candidates from YouTube strategy videos

**Demo-only research. Never promise profit. Every performance figure from any source is a CLAIM, not a fact.**

**Date:** 6 December 2026
**Round:** 17 — shortlist first, then cross-check, then full research on the winner (following the pattern of Rounds 8–16)
**Method in this round:** YouTube searches for rule-based strategies with explicit stop-loss logic; each candidate's full timestamped transcript read on YouTubeToTranscript.com (Stochastic, Bollinger + RSI, VWAP); video pages checked for title, channel, duration and views. Rule sketches below are as far as each video's public material shows — nothing has been filled from general knowledge, and anything the video does not pin is listed under "Pins full research would need to resolve".

**Exclusions compliance — checked, not assumed:**
- None of the three candidates reuses any strategy or video from Rounds 8–16. Excluded and avoided: Jaguar, Engulfing, Asia session, EMA100+RSI14, Connors RSI, BB+VWAP, Heikin Ashi, Donchian, Ichimoku, Supertrend, DEMA+SuperTrend, EMA-band, ORB, Turtle lines, Range Filter+VIDYA+Delta Volume, ADX+DMI+OBV, Chandelier+ZLSMA, Parabolic SAR+200EMA, MACD+200EMA, Keltner Channel, QQE/SSL/Waddah, 9/20 EMA, Williams %R+SMA.
- None of the three is one of the permanently-dropped videos 68i_ROq2K3k, UmesZxd9U4o or ysyRcasvunM.
- None of the three is NcRIA_Dj11w (Round 9 winner).
- Note on near-neighbours, stated openly: Candidate 1 uses a 200 EMA filter, as the Round 16 winner (Parabolic SAR + 200 EMA) did, but its signal oscillator is the Stochastic pullback, not the Parabolic SAR flip — it is a different strategy, not a reuse. Candidate 2 uses VWAP alone as a confluence level; BB+VWAP (excluded) is a different combination. Candidate 3 uses Bollinger Bands + RSI; BB+VWAP (excluded) is a different combination.
- No candidate contains any martingale, grid or averaging-down element. That was checked in each transcript; a strategy with such an element would have been DISQUALIFIED outright, and none was.

**House risk that would apply in full research (as in prior rounds):** 0.1% risk per trade, heat cap 2%, daily breaker 3%, max leverage 3x, demo only.

---

## RANKING

1. **Stochastic + 200 EMA Pullback — Data Trader — vLbLZWi_Ypc**
2. **VWAP Confluence (VWAP + Support/Resistance + Fibonacci) — Tom Crown — SeqVUNanFeY**
3. **Bollinger Band + RSI Mean Reversion — TradingLab — pCmJ8wsAS_w**

Ranking reasons are given at the end, after the three candidates.

---

## CANDIDATE 1 — RANK 1

**Strategy name:** Stochastic + 200 EMA Pullback (Easy Pullback Strategy)
**Video ID:** vLbLZWi_Ypc
**URL:** https://www.youtube.com/watch?v=vLbLZWi_Ypc
**Presenter / channel:** Data Trader (2.13M subscribers, as shown in search)
**Video:** "BEST Stochastic Indicator Strategy for Daytrading Forex & Stocks (Easy Pullback Strategy)" — 9 minutes 20 seconds, 656k views, 5 years ago (as shown in search)

**Rule sketch (one paragraph, as far as the video's public material shows):** The presenter first rejects trading the Stochastic alone — it can stay overbought in a strong uptrend and oversold in a strong downtrend, so its overbought/oversold signals alone are unreliable — and then gives a pullback strategy built on a 200-period EMA trend filter plus the Stochastic oscillator. Long: the price is above the 200 EMA (long-term uptrend) and the Stochastic falls into the oversold area; wait for the Stochastic to cross back inside the oversold lines, and then take a long position. Short (mirror image): the price is below the 200 EMA (long-term downtrend) and the Stochastic rises into the overbought area; wait for it to cross back inside the overbought lines, and then take a short position. Stop-loss: below the nearest swing low for a long, above the nearest swing high for a short. Take-profit: 2 times the stop-loss distance. The same video also shows two further variants — Stochastic with support/resistance trendlines, and Stochastic + MACD + 200 EMA — but the Stochastic + 200 EMA pullback is presented first and most fully, and is the candidate strategy here.

**Timeframe:** Not stated in the spoken transcript as read. No timeframe instruction occurs in the transcript; the examples are shown on forex/stock charts. Full research must confirm the timeframe from the chart frames, as it did in Round 16, and must not invent one.

**Why it is codeable and testable on a demo account:** This is the most completely specified of the three. It has a binary trend filter (price vs. 200 EMA), a numeric oscillator condition (oversold/overbought cross back inside), a symmetric long/short rule, an explicit stop-loss location (nearest swing low/high) and an explicit take-profit ratio (2× the stop distance). Each of those is a programmable condition, and a demo account can size positions from the stop distance under the house 0.1% risk rule. The long/short symmetry also makes it testable in both directions without a second rule set.

**Pins full research would need to resolve:**
- Stochastic settings: the transcript as read does not state the %K / %D periods or smoothing — it says only to use the default / standard Stochastic; full research must check whether the video states them on screen and, if not, record the platform default as not-source.
- Overbought/oversold levels: the standard 80/20 is implied by "oversold/overbought area" but the transcript does not quote the numbers; confirm from the chart or record as unresolved.
- Which price is compared with the 200 EMA (close vs. current price) — the same PIN-1-type question as Round 16; the video says "the price is above/below the 200 EMA" without pinning it.
- "Cross back inside the lines" — which line(s) must cross, and on candle close or intrabar; entry at the cross bar or the next bar's open.
- "Nearest swing low/high" — how a swing is defined (how many bars each side, which swing counts as "nearest"); no buffer above/below the swing is stated.
- Which of the video's three sub-strategies is the primary: the Stochastic + 200 EMA pullback, the trendline variant, or the Stochastic + MACD + 200 EMA variant. Full research must pin the first as primary and scope the other two out (or name them as variants), not merge them.
- Timeframe (see above); instrument universe (title says Forex & Stocks; charts shown must be checked).
- No position-sizing, risk-per-trade or re-entry rule is stated in the transcript as read.

**Red flags:**
- Performance wording is a CLAIM only: the video opens by calling it "a simple and high win rate Stochastic indicator strategy" — no win-rate number is given in the transcript as read. Never report that as a fact.
- The Stochastic can remain overbought/oversold in a strong trend — the presenter himself warns against trading it alone; the 200 EMA filter is the whole defence, so a test that drops the filter is not testing this strategy.
- No martingale, grid or averaging-down element was found in the transcript. No repainting allegation was found in the transcript as read; the Stochastic is a standard oscillator, not a repainting custom indicator — full research should still confirm the indicator is the standard TradingView Stochastic.
- The two extra variants in the same video are a scope risk: a careless full research could blend three strategies into one.

---

## CANDIDATE 2 — RANK 2

**Strategy name:** VWAP Confluence — VWAP + Support/Resistance + Fibonacci (intraday)
**Video ID:** SeqVUNanFeY
**URL:** https://www.youtube.com/watch?v=SeqVUNanFeY
**Presenter / channel:** Tom Crown (226K subscribers, as shown on the transcript page)
**Video:** "Master VWAP Trading Strategy In Under 10 Minutes" — 8 minutes 51 seconds, 629k views (as shown in search)

**Rule sketch (one paragraph, as far as the video's public material shows):** VWAP (Volume Weighted Average Price — typical price × volume, divided by total volume) resets with every new trading session and is used intraday, with its upper/lower bands disabled so only the VWAP line is shown. Price above the VWAP is considered bullish and price below it bearish, and the VWAP acts as a support/resistance level — but as an *area*, not a literal number, because price often fakes through it before respecting it — and the presenter stresses VWAP is a confluence tool only and "should not be used just by itself". Long: identify a broken resistance level that should now act as support, with the VWAP lining up at that level; set a buy order with the stop below the VWAP and target resistance levels above. Short (mirror image): after a breakdown to a new lower low with price below the VWAP, wait for a retracement to a resistance level where the 0.5 Fibonacci level, the VWAP and a horizontal level coincide, then enter (immediately at the area, or after a candlestick pattern forms), entering at the candle close, with stops just above and targeting support levels below. Later examples add the anchor period (session by default, weekly or monthly as an option, higher-timeframe VWAPs being more significant), a bullish hammer or a new lower low as the momentum-change signal, entry at the retest of a swing low plus a fair value gap, and a final sell on a break of the most recent swing low with stops just above the highs.

**Timeframe:** Intraday, session-anchored. The VWAP resets with each new trading session (00:01:14–00:01:21 in the transcript); no single bar timeframe (e.g. 5-minute, 15-minute) is stated. The anchor period is session by default, with weekly/monthly as options the presenter suggests trying. Full research must pin the bar timeframe and the primary anchor period.

**Why it is codeable and testable on a demo account:** The trend bias is binary and programmable (price above/below VWAP), the stop-loss form is explicit in every example (below the VWAP / just below the swing for longs; just above the high / above the swing for shorts), and the session-reset VWAP is a standard, deterministic calculation on intraday data — so a demo account can replay it bar by bar. It is the only candidate of the three whose stop is stated in every worked example. Its volume basis also makes it a genuinely different family from the two oscillator candidates, which is valuable for a shortlist.

**Pins full research would need to resolve:**
- Support/resistance levels: how a "key level" is defined and selected (which swing highs/lows, how many touches, how far back) — the video shows levels being drawn but does not give a coded definition; this is the largest gap.
- "Area, not a literal number": what tolerance around the VWAP / level counts as a touch or a hold; how a fake-through is distinguished from a break.
- Take-profit: "target resistance/support levels above/below" — which levels, in what order, and with what ratio; no fixed TP multiple (unlike Candidate 1's 2×) is stated anywhere in the transcript.
- Anchor period: session (default) vs. weekly vs. monthly, and whether one or two VWAPs are used — the video suggests combining them, which multiplies the pin set.
- Entry trigger: immediate order at the area vs. wait for a candlestick pattern (hammer, lower low, swing-low break) vs. enter at the candle close — the video offers these as alternatives in different examples, not as one rule.
- Fair value gap: introduced in one short example (re-test of a swing low and fair value gap) without a definition in the transcript as read.
- Timeframe (bar size) and instrument universe (stocks are the examples; forex/crypto applicability is not shown).

**Red flags:**
- Discretion is the core risk: level-picking, "area" tolerance, optional candlestick confirmation and optional Fibonacci confluence are all judgement calls in the video as presented. A full research that codes them without house pins would be inventing the strategy, not extracting it.
- No fixed take-profit ratio and no position-sizing rule are stated; "target your resistance levels" is not a codeable exit on its own.
- The presenter acknowledges VWAP fake-throughs ("price goes through the VWAP line faking you out") — a test must count those as losses, not explain them away.
- Performance wording is a CLAIM only: "complete high probability trading strategy" (00:00:06–00:00:12) — no win rate or backtest number is given in the transcript as read. The thumbnail's "CRAZY ENTRIES!" is marketing, not evidence.
- No martingale, grid or averaging-down element was found in the transcript. No repainting allegation was found; VWAP is session-anchored and recalculates intraday, which full research should note is not repainting in the usual sense — but the anchor-period choice changes the level, so it must be pinned.

---

## CANDIDATE 3 — RANK 3

**Strategy name:** Bollinger Band + RSI Mean Reversion
**Video ID:** pCmJ8wsAS_w
**URL:** https://www.youtube.com/watch?v=pCmJ8wsAS_w
**Presenter / channel:** TradingLab (2.06M subscribers, as shown in search)
**Video:** "Bollinger Band + RSI Trading Strategy That Actually Works" — 6 minutes 40 seconds, 1.8M views, 71K likes (as shown in search)

**Rule sketch (one paragraph, as far as the video's public material shows):** The presenter first rejects trading Bollinger Bands alone — in a strong trend, price can walk along the upper or lower band for a long time and "the first thing that you'll think of is the trend will reverse, but most of the time it just keeps going" — and then adds RSI as the timing filter. Settings are stated explicitly: Bollinger Bands length 30, standard deviation 2; RSI upper band 70, lower band 30, length 13 (changed from the default 14). Long: price is below the lower Bollinger Band AND the RSI is below 25. Short: price is above the upper Bollinger Band AND the RSI is above 75. He also shows a second, divergence variant: price makes a lower low while the RSI makes a higher low (RSI having previously been below 25 and price below the lower band) as a long signal, with the mirror image for shorts. In both cases the expected move is a return to the average (the middle band). The presenter warns against trading it when the market is sideways and the bands are squeezed skinny ("never trade trying to catch a falling knife").

**Timeframe:** Not stated in the spoken transcript as read. The worked example is Apple stock, but no bar timeframe is given. Full research must confirm the timeframe from the chart frames and must not invent one.

**Why it is codeable and testable on a demo account:** The indicator settings are the most explicitly stated of the three candidates (BB 30 / 2, RSI 13, bands 70/30, entry thresholds 25/75), the entry conditions are binary and symmetric (price outside a band AND RSI beyond a threshold), and the mean-reversion target — a return to the middle band — is at least a defined price level. A demo account could therefore code the entry exactly and test it, provided the missing exit rules below are closed by explicit house pins. Its popularity (1.8M views) also means the video is well documented and widely referenced.

**Pins full research would need to resolve:**
- Stop-loss and take-profit: NONE is stated in the transcript as read. No stop-loss location, no stop distance, no take-profit multiple and no exit price is given for either the main setup or the divergence variant. This is the candidate's largest gap and the reason it ranks last despite its explicit settings.
- Exit: is the exit the middle band (the "average" the price is expected to return to), the opposite band, or an RSI-level exit? The video says the price "goes back to the average" but does not state it as an exit rule.
- Entry thresholds vs. bands: RSI bands are set to 70/30 but entries use 25/75 — full research must confirm which numbers govern the entry and whether the 25/75 thresholds are on the RSI line or on the price.
- Entry timing: on the bar where price closes outside the band and RSI crosses the threshold, or on the next bar; and whether the price must be outside the band at the close or merely touch it intrabar.
- The divergence variant: is it a second strategy in the same video (like the Round 16 divergence section) or part of the same strategy? Full research must scope it as primary or variant, not merge it silently.
- The sideways/squeeze warning: "bands are skinny" has no numeric definition; no codeable squeeze filter is given.
- Timeframe (see above); whether the strategy is stocks-only as demonstrated or is claimed more broadly.

**Red flags:**
- MISSING STOP-LOSS — the most serious flag in this shortlist. A mean-reversion strategy that enters against a move, with no stated stop, is untestable as presented; full research would either have to invent a stop (house pin, labelled as such) or disqualify the candidate at the cross-check stage. This alone puts it third.
- Mean reversion fights momentum by construction: the presenter's own warning is that price can keep walking the band in a trend, and his squeeze warning ("never trade trying to catch a falling knife") is qualitative, with no coded filter.
- Performance wording is a CLAIM only: "pretty high success rate" and "a money making machine" are used in the transcript, with no number, backtest or trade count given. The title's "That Actually Works" is a claim, not evidence.
- No martingale, grid or averaging-down element was found in the transcript. No repainting allegation was found in the transcript as read; Bollinger Bands and RSI are standard, non-repainting indicators — full research should still confirm that.
- The divergence variant adds a second strategy inside the same video, the same scope risk as Candidate 1.

---

## RANKING WITH REASONS

**1 — Stochastic + 200 EMA Pullback (vLbLZWi_Ypc, Data Trader).** Ranked first because it is the most completely specified against the brief's preference for explicit stop-loss logic: a binary 200 EMA filter, a numeric Stochastic cross-back condition, symmetric long/short rules, an explicit stop (nearest swing low/high) and an explicit take-profit (2× the stop distance). It has no martingale/grid element, no repainting flag in the material read, and its gaps (Stochastic settings, swing definition, entry confirmation, timeframe) are narrow, named pins that full research can resolve — not missing exits. It also follows the Round 16 winner's proven pattern (trend filter + timing oscillator) with a different oscillator, so the research method is already proven on this shape.

**2 — VWAP Confluence (SeqVUNanFeY, Tom Crown).** Ranked second because its stop-loss form is explicit in every worked example and its trend bias is binary and deterministic, and because it is the only volume-based, intraday, session-anchored candidate — a genuinely different family. It ranks below Candidate 1 because its entry and exit depend on discretionary support/resistance levels, an undefined "area" tolerance, optional candlestick confirmation and a take-profit that is only "target the levels", with no ratio; full research would need more house pins, and more of the strategy would be house construction than source extraction. It ranks above Candidate 3 because it *has* a stop-loss in the video, while Candidate 3 has none.

**3 — Bollinger Band + RSI Mean Reversion (pCmJ8wsAS_w, TradingLab).** Ranked third despite the most explicit indicator settings (BB 30/2, RSI 13, entry RSI <25 / >75) and the highest view count (1.8M), because the video as read states no stop-loss and no take-profit for either its main setup or its divergence variant. A strategy that enters against a move with no stated stop cannot be tested as presented without inventing its exit, which is exactly what the shortlist brief asks full research to avoid. Its mean-reversion direction also carries the presenter's own "falling knife" warning with no coded filter. It is shortlisted because its entries *are* precisely specified and its exit gap is a named, resolvable pin — but if the cross-check cannot pin an exit from the source, it should be dropped rather than carried on an invented stop.

**Next step:** Cross-check all three (following the Rounds 8–16 pattern), then full research on the winner only. If the cross-check finds that Candidate 3's missing stop-loss cannot be resolved from the source, Candidate 3 should be dropped at that stage and not carried into full research on an invented exit.

**Sources checked for this shortlist (6 December 2026):**
- https://www.youtube.com/watch?v=vLbLZWi_Ypc and https://youtubetotranscript.com/transcript?v=vLbLZWi_Ypc
- https://www.youtube.com/watch?v=SeqVUNanFeY and https://youtubetotranscript.com/transcript?v=SeqVUNanFeY
- https://www.youtube.com/watch?v=pCmJ8wsAS_w and https://youtubetotranscript.com/transcript?v=pCmJ8wsAS_w
- YouTube searches: Stochastic oscillator / Bollinger Bands RSI / MACD RSI / Fibonacci retracement / VWAP strategy, stop loss and take profit (used for discovery only; only the three videos above are shortlisted).
