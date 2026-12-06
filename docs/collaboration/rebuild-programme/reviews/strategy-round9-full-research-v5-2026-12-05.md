ROUND 9 VERSION 5 CHUNK 1
    
    ROUND 9 — CONSOLIDATED STRATEGY RESEARCH
    Version 5 — Final consolidated research document (corrected)
    Classification: STRATEGY DESIGN RESEARCH ONLY
    Status: All three candidates — NEEDS-PINS
    Research basis: Video-page metadata, descriptions, chapter information, transcript evidence and visible comments as recorded below. Candidate 1 and Candidate 3 retain their Version 3 evidence and C/P records. Candidate 2 incorporates Correction 3's full Hindi transcript review and translated evidence.
    Correction status: Version 4 incorporates Correction 1 (Candidate 1 transcript), Correction 2 (Candidate 3 transcript and pinned-comment evidence) and Correction 3 (Candidate 2 transcript and ranking). Candidate 3's pinned comment was verified on its YouTube page. The permanent drop UmesZxd9U4o (CoinSwitch, "Fix Your EMA Crossover Strategy with RSI") remains excluded and was not used in this research.
    
    Version 5 correction log
    Correction 1 — Applied. Candidate 1 (15-Min EMA), "1:2 minimum" quotation. Current text (in the Version 4 research): "09:57–10:08: 'On average whenever such moves come, you get 1:2 minimum' — CLAIM — NOT EVIDENCE." Corrected text: "09:57–10:08: the presenter presents 1:2 as the expected minimum outcome (paraphrase — the exact quoted wording was not confirmed in the transcript or the audio at 09:57–10:08, which cover the 1:2 cost-to-cost and part-booking management without that exact phrasing) — CLAIM — NOT EVIDENCE." Reason: Gemini 2 read the full Hindi transcript and listened to the auto-dubbed English audio at 09:57–10:08 twice; neither contains the quoted sentence verbatim. The substance (the presenter expects 1:2) is consistent with the video at 09:48–09:57, so this is a quotation-accuracy correction only. It does not change C5, the NEEDS-PINS verdict, or the ranking. Source: Gemini 2 cross-check verdict (PASS-WITH-CORRECTIONS, ranking AGREED 3 → 1 → 2, metadata 18/18 MATCH, drop UmesZxd9U4o NOT resurrected). In the Version 5 prose consolidation, the correction is applied to the "1:2 minimum" statement in the Candidate 1 evidence (3.1); C5 is unchanged.
    Observation — No change made. Candidate 3 snapshot values ("EMA 100 value 58,123.2" and "RSI value shown 60.58") could not be independently re-read at a single video second, because the TradingView legend values change as the presenter's cursor moves across candles within the 13:41–14:15 window (at 13:44 the RSI legend read 53.21). The EMA line value at the 18:55 candle is approximately 58,100–58,200, consistent with 58,123.2, and the indicator configuration is confirmed. Observation — no change made; values are plausible snapshots from a moment in the window, not independently re-read at a single second. Source: Gemini 2 cross-check verdict.
    
    1. Programme-wide boundaries
    This research does not authorize live trading, strategy deployment or exchange orders. The current research is design-only. Binance USDⓈ-M Futures Demo (demo-fapi) only. The following central controls apply regardless of what a source video recommends:
    • Maximum risk per trade: 0.1%.
    • Maximum portfolio heat: 2%.
    • Drawdown kill: 5%.
    • Daily-loss circuit breaker: 3%.
    • Maximum leverage: 3×.
    • Isolated margin only.
    • Protective stop mandatory and exchange-verified.
    • TASK-A-STRATEX-CENTRAL-RISK-001 (TASK A) is the sole authorization, quantity and execution gateway.
    • Strategy callers must not have direct exchange-order authority. No mainnet/live route is permitted.
    • Binance Algo Service exclusively manages protective stops. A protective stop must remain active until exit fills are confirmed and flat reconciliation succeeds.
    • The risk denominator is the latest verified Binance totalMarginBalance, not availableBalance.
    • Callers must not supply their own order quantity.
    • Only explicitly approved crypto symbols may be considered. Gold/PAXG, silver, crude oil, natural gas, commodities and US stocks are EXCLUDED.
    • Source claims about profitability, accuracy, win rate, expectancy, performance or trading edge are CLAIM — NOT EVIDENCE unless independently established by an approved validation process. Creator-selected chart examples, informal backtests, viewer observations and creator performance claims are not evidence of edge.
    • All pins below remain PENDING_HOUSE_APPROVAL. Recommendations are proposals, not approvals. No strategy may be treated as approved or ready for implementation, demo execution or live trading.
    
    2. Final candidate ranking
    Ranking is by determinism of the codable core, not by claimed profitability or expected returns.
    Rank 1 — Candidate 3 — EMA100 + RSI14 Rapid Reversal — Most explicit indicator configuration, directional conditions, RSI thresholds, engulfing confirmation, stop references and target-management outline. Several important interpretation and execution pins remain.
    Rank 2 — Candidate 1 — 10/20 EMA Pullback — Contains a usable EMA/trend/pullback concept and multi-timeframe workflow, but the source leaves important precedence, pullback, stop and entry details unresolved.
    Rank 3 — Candidate 2 — GMMA + Fibonacci Swing — A recognizable core exists, including the investor EMA lengths, GMMA touch, Fib levels, entries and targets. It ranks last because the swing definition is external, one entry stop is unstated, risk arithmetic conflicts, order/target allocation is garbled and trailing instructions are truncated.
    Final ranking confirmed: Candidate 3, Candidate 1, Candidate 2.
    
    ROUND 9 VERSION 5 CHUNK 2
    
    3. Candidate 1 — 10/20 EMA Pullback
    Source metadata
    • Title: "High Accuracy 15-Min EMA Strategy | Catch Big Pullbacks in Crypto | CoinDCX"
    • Channel: CoinDCX and Wise Stock Research
    • Presenter: Mukul Choudhary
    • URL: https://www.youtube.com/watch?v=zZ-4x1UUYXI
    • Published: 21 March 2026
    • Duration: 14:50
    • Views: 6,605
    • Likes: 220
    • Comments: 4; no pinned comment visible.
    • Transcript: Hindi, translated; full transcript evidence supplied in Correction 1.
    • On-screen chart: BTC/USDT, 1-hour, 6 March 2026; EMA Cross 10/20; current 67,991.7, high 73,539.1, low 67,712.3; chart timezone UTC+5:30.
    3.1 Transcript-level evidence and rules
    Accuracy and risk framing
    At 00:23–00:41 and 02:02–02:24, the presenter gives an example intended to show why accuracy alone is not the right measure: three winning trades of Rs100 each make Rs300, while a fourth losing trade of Rs400 leaves a net loss of Rs100. The example is illustrative, not a verified strategy result.
    Timeframes and market structure
    At 02:30–02:53, Bitcoin on the 1-hour chart is presented as the daily-driver timeframe; the presenter advises mastering 1-hour before using 1-minute or 5-minute charts. At 10:15–10:31, the presenter says the method can also be used on 15-minute charts, but with more noise.
    At 03:25–04:00, the presenter describes Dow Theory structure using lows, highs, higher lows and higher highs. At 04:00–04:32, a lower high and lower low are described as a change of character (ChoCH), followed by a correction after an upside liquidity grab/overbought condition.
    EMA setup and trend direction
    At 07:34–08:16, EMA Cross periods are set to 10 and 20, with 10 shown blue and 20 red. At 07:49–07:57, the presenter says other pairs such as 8/50 or 9/21 can be used, while 10/20 is the default.
    At 08:24–08:42, EMA10 above EMA20 is associated with buying dips; the opposite relationship is associated with shorting rises. The presenter also refers to W patterns and bullish engulfing candles for buys, and M patterns and bearish engulfing candles for shorts at 08:49–08:57.
    Short-side pullback and entry illustrations
    At 09:04–09:39, the presenter describes a short example involving a fall, trend, pullback and bear flag. The stop is described as above the 20 moving average. Targets may be the left-origin area or ratios of 1:1, 1:2 or 1:3.
    At 09:39–09:48, an example uses a 500-point stop and a first target of 500 points (1:1), after which the stop is reduced to 250 points and the position is managed toward 1:2 and 1:3.
    At 10:45–10:52, the presenter describes a 1-hour candle touching EMA10 or EMA20 (the transcript wording is garbled).
    At 11:31–12:02, a short example around 71,180–71,200 is described with a claimed 1,000-point move and a 400–500-point stop.
    At 12:21–12:58, the presenter describes a re-entry using the marked bar and 15-minute chart, near the marked high, with the stop above that high.
    At 14:45, entries are described on candle close.
    Other examples and claims
    At 06:33–06:49, the presenter refers to bullish engulfing/W-pattern buys and targets at the left area or higher. 09:57–10:08: the presenter presents 1:2 as the expected minimum outcome (paraphrase — the exact quoted wording was not confirmed in the transcript or the audio at 09:57–10:08, which cover the 1:2 cost-to-cost and part-booking management without that exact phrasing) — CLAIM — NOT EVIDENCE. At 13:17–13:54, the presenter describes reviewing January–December historical chart movement and marking large moves around 1-hour EMA crossovers.
    At 14:08–14:14, the presenter claims the strategy works perfectly in crypto because there are no gaps in crypto. This is a claim, not evidence.
    3.2 Candidate 1 — unresolved contradictions and ambiguities (C1–C12)
    All items remain UNRESOLVED.
    • C1 — Timeframe: Title emphasizes 15-minute, but 1-hour is called the daily driver and the presenter says to master 1-hour before using 1-minute or 5-minute charts.
    • C2 — EMA periods: 10/20 is the default, but 8/50 and 9/21 are also explicitly allowed.
    • C3 — Stop reference: Short stop is described as above EMA20 in one example and above the marked candle high in another. The two references are not reconciled.
    • C4 — Minimum stop: "Minimum 500 points" is stated alongside 400–500-point examples and a 350-to-500 adjustment. Point unit and applicability are not defined.
    • C5 — Target: Target may be the left-side move/origin area or a fixed R multiple (1:1, 1:2 or 1:3). "1:2 minimum on average" is a claim, not evidence.
    • C6 — Position management: Stop reduction to 250 after 1:1, then cost-to-cost plus partial at 1:2, then 1:3; the partial percentage and the order of the cost-to-cost move versus the partial booking are not fixed.
    • C7 — EMA pullback: The relevant touch may be EMA10 or EMA20; transcript wording is garbled.
    • C8 — Entry confirmation: W/bullish engulfing for buys, M/bearish engulfing for sells, bear flag, and candle-close entries are all mentioned without a single required confirmation rule.
    • C9 — Example arithmetic: The 71,180–71,200 and 70,540/71,148 references include a "6,700" figure that does not reconcile. Treat the figures as illustrative, not as verified price levels.
    • C10 — Symbols: Bitcoin is the chart example, while the presenter makes a broad "all things" claim. The source does not define an eligible symbol set.
    • C11 — Performance claims: "Perfectly" in crypto, "no gaps," "amazing strategy," and the 75%-accuracy illustration are not evidence of edge.
    • C12 — Structure precedence: Dow Theory higher-high/higher-low or lower-high/lower-low structure and EMA10/EMA20 direction are both used without a stated precedence rule when they conflict.
    3.3 Candidate 1 — HOUSE pins (P1–P12)
    All pins are PENDING_HOUSE_APPROVAL.
    • P1 — Timeframes: Freeze whether 1-hour is mandatory for trend/context and 15-minute is the execution timeframe, or whether 15-minute alone is permitted.
    • P2 — EMA periods: Freeze 10/20 or another permitted pair; the source's 8/50 and 9/21 alternatives must not be treated as approved options.
    • P3 — Trend precedence: Define how Dow structure and EMA relationship combine, including what happens when they conflict.
    • P4 — Pullback/zone marking: Freeze the exact moving-average touch and candle/zone-marking method.
    • P5 — Entry confirmation/fill: Freeze the required pattern or trigger, candle-close condition, entry reference and order/fill handling.
    • P6 — Stop and long-side mirror: Define the short stop reference and its long-side equivalent.
    • P7 — Minimum stop: Resolve whether a minimum stop exists, its unit and how it is applied without overriding TASK A's risk controls.
    • P8 — Target rule: Choose a deterministic target method, including whether the left-origin area or fixed R multiple governs.
    • P9 — Trade management: Freeze the stop reduction, cost-to-cost move, partial percentage and remaining-position management.
    • P10 — Symbols: Define the approved crypto-only symbol allowlist.
    • P11 — Sizing/risk/leverage: Use central programme controls and TASK A; source risk or sizing statements cannot override them.
    • P12 — Time/session filter: Define whether any time or session restriction exists; none is fully specified in the source.
    Candidate 1 verdict: NEEDS-PINS. The trend/pullback concept is identifiable, but the source does not yet define one deterministic, codable rule set. The EMA-length freedom, two stop references, two target sets and unspecified order of events leave the configuration unfreezable without House decisions.
    
    ROUND 9 VERSION 5 CHUNK 3
    
    4. Candidate 2 — GMMA + Fibonacci Swing
    Source metadata
    • Title: "The Swing Trading System That Runs Without You | GMMA + Fibonacci Strategy | CoinDCX"
    • Channel: CoinDCX and adib noorani
    • Presenter: Adib Noorani
    • URL: https://www.youtube.com/watch?v=8-05wMaNzaE
    • Published: 17 February 2026
    • Duration: 26:08
    • Views: 3,679
    • Likes: 110
    • Comments: 28; no pinned comment visible.
    • Transcript: Hindi, translated; full transcript read on the YouTube page and supplied in Correction 3.
    • Description/chapter references: GMMA at 01:40; Trader vs Investor EMAs at 02:35; Fibonacci settings at 03:31; 4-hour buy at 05:17; sell illustration at 20:17; live chart at 22:48.
    4.1 Candidate 2 — transcript-level evidence and rules
    GMMA configuration
    At 01:40–02:33, GMMA is described as Guppy Multiple Moving Average, consisting of multiple EMAs. The presenter says the inputs should not be changed.
    At 02:35–03:20, the presenter says not to change the inputs. In the Style settings, turn off all Trader EMAs and retain the Investor EMA group: 30, 35, 40, 45, 50 and 60. The Trader EMA lengths are not stated in this transcript; the Trader group is turned off. The Investor EMA group is the working set.
    At 06:34–06:54, bullish conditions are described as GMMA below price, with price above it; bearish conditions are the reverse.
    Fibonacci configuration and levels
    At 03:39–04:41, the presenter describes Fibonacci Retracement and says Fibonacci Extensions are used for targets. The retracement levels are configured in the Style settings.
    At 04:50–05:10, the presenter says to retain only 0.382, 0.618 and 0.786 among the active retracement levels. The 0 and 100 remain as anchors, as reiterated at 12:14–12:30.
    Pullback and GMMA 30 touch
    At 00:15–00:26, when price has run up in one move, wait for a pullback to at least touch the first GMMA line (GMMA 30, the topmost line).
    At 07:34–08:24, the presenter again says to wait for a pullback that touches the first/topmost GMMA line (GMMA 30), and says not to wait for that candle to close.
    Swing and Fibonacci anchors
    At 08:26–08:58, the Fib starting point is described as where price previously rose from the GMMA and ran up in one move.
    At 08:58–09:32, the presenter says to plot from swing low to swing high, but explains that the swing definition is in a separate video and is not stated here.
    At 09:32–09:55, the lowest point is described as the Fib starting point. The swing high becomes valid when price reaches it and the Fib is drawn from it.
    For the short-side illustration, at 20:17–22:18 the presenter says to draw the Fib from the highest point down to the lowest point.
    Trend-trading warning
    At 10:16–10:35, the presenter says this is not a reversal strategy and advises against reversal trading with it.
    At 11:02–11:17, the presenter says the method can be used for swing, positional, intraday or scalping, with the timeframe changed accordingly.
    Entry and target structure
    At 12:07–12:41, the two entry levels are identified as 0.618 and 0.786. The first target is 0.382. At 12:55–13:03, the second target is the topmost level where the Fib ended, identified as the 0 level (the swing high).
    At 13:19–14:08, buy limit and buy stop orders are explained. The presenter says the strategy is a limit-order strategy with pre-placed bracket orders.
    At 14:22–14:53, however, the presenter says waiting for a reversal at the level is better than placing orders in advance, because it improves the win ratio.
    4.2 Candidate 2 — transcript-level evidence and rules (continued)
    Risk statements and order splitting
    At 15:24–15:58, the presenter says, "I always talk about 1% risk" (15:42), and gives examples of Rs1 lakh capital with Rs1,000 risk per trade.
    At 16:06, the presenter first offers a Rs3,000/Rs7,000 split (30/70), then at 16:15–16:52 states the final split as 40% at 0.618 and 60% at 0.786. In the same passage, the presenter says the strategy follows a 2% risk rule (16:15), but gives an example of Rs20,000 risk on Rs1 lakh capital, which is 20%.
    For that Rs20,000 worked example, the stated 40/60 split gives Rs8,000 risk at 0.618 and Rs12,000 at 0.786. The presenter also describes two orders at each level (two orders of Rs4,000 risk at 0.618 and two orders of Rs6,000 risk at 0.786), for four orders totalling Rs20,000 risk.
    Stops, targets and trailing
    At 17:37–18:09, the presenter says that an order placed at 0.618 has its stop at 0.786 (17:44). The stop for the 0.786 order is pointed to on the chart and not named in the transcript.
    At 18:18–18:33, the presenter claims that hardly any loss will be seen by the end of ten trades and that the strategy can be left to run on its own. This is a claim, not evidence.
    At 19:02–19:19, the target assignment across the two orders at each level is garbled: the presenter describes TP1 and TP2 assignments that do not reconcile cleanly across the four orders.
    At 19:19–19:36, trailing is described as conditional on the trader being active. The presenter also says "You can trail from swing low..." and the sentence is truncated.
    Sell-side illustration
    At 20:02–20:17, the presenter explicitly declines to explain the sell rules separately, saying the viewer should mirror the buy explanation.
    At 20:17–22:18, the short illustration shows a downtrend, price touching GMMA 30 for the first time, and a Fib drawn from the highest point down.
    At 22:07–22:18, the presenter says that in the shown example there was no opportunity to sell because the level was not reached.
    Activity level and live-chart illustration
    At 22:26–22:34, the presenter says the trader does not need to remain active and can check the chart once or twice a day.
    At 22:48–24:54, the live-chart illustration shows the Trader EMAs turned off and Investor EMAs retained, with the Fib drawn on a 4-hour BTC chart.
    Timeframes and instruments
    At 25:02–25:41, the presenter says the method can be used on all instruments in the world. The presenter mentions Gold/PAXG as tradable. Gold/PAXG is EXCLUDED by the house stack.
    On-screen and viewer evidence
    • At 00:15, a "LONG TRADE ILLUSTRATION" slide shows Fibonacci START/END, ENTRY, SL, TP1 and TP2 labels.
    • At 23:33, a live illustration shows the Fib START/END, ENTRY, SL, TP1 and TP2 labels, with a chart price axis around 107,000–133,000.
    • Viewer @manijitkant1531 asks where the second Rs4,000 entry goes, reflecting confusion about the order split.
    • Viewer @Chhotatrader.32 says the targets are not understood.
    • Viewer @pratikbais88 calls it an "almost no loss strategy"; this is a viewer claim, not evidence.
    • Viewer @agharashid2 says the second part of the swing-identification video is pending.
    • Description-level material: The video description and chapters identify GMMA, Trader/Investor EMA groups, Fibonacci 0.618 and 0.786 entries, and the 4-hour swing timeframe.
    4.3 Candidate 2 — source rules that can be identified, without treating them as approved
    The source's recognizable signal-and-order concept is:
    1. Retain the Investor EMA group: 30, 35, 40, 45, 50 and 60; turn off Trader EMAs.
    2. Identify the broad direction: GMMA below price for bullish conditions, GMMA above price for bearish conditions.
    3. Wait for price to pull back to GMMA 30.
    4. Draw the Fibonacci retracement across a swing, but the precise swing-identification definition is external to this video.
    5. Keep the 0.382, 0.618 and 0.786 levels active, while 0 and 100 remain as anchors; turn 0.5 off.
    6. Use 0.618 and 0.786 as the two entry levels.
    7. Use 0.382 as TP1 and the 0 level/Fib end as TP2 for the buy illustration.
    8. The 0.618 entry's stop is stated as 0.786. The 0.786 entry's stop is not identified in the transcript.
    9. The presenter describes two orders at each entry level, but the TP assignment across those orders is garbled.
    10. Move the stop to cost-to-cost after TP1. A further trailing method is mentioned but cut off.
    This is a description of what can be recovered from the source, not a finished strategy specification.
    4.4 Candidate 2 — unresolved contradictions and ambiguities (C1–C12)
    All items remain UNRESOLVED. The C1 risk arithmetic issue is a source-internal error; Stratex's house risk rule governs regardless.
    • C1 — Risk arithmetic: "2% risk rule" (16:15) conflicts with the worked example of Rs20,000 risk on Rs1 lakh capital (16:25), which is 20%. The presenter also says "I always talk about 1% risk" (15:42) and "most of my strategies are 1% rule" (16:33). The house stack's 0.1% per-trade rule governs regardless.
    • C2 — Risk split: 30/70 (Rs3,000/Rs7,000) is offered first at 16:06, but 40/60 is the final instruction at 16:15–16:52.
    • C3 — Stop for 0.786 entry: The 0.618 order's stop is stated as 0.786 (17:44). The 0.786 order's stop is pointed to on the chart and not named in the transcript (17:53–18:02).
    • C4 — Swing definition: The presenter says the swing has a single definition, but that definition is in a separate video and is not stated here.
    • C5 — Fibonacci anchors: The start is described as where price last rose from GMMA and ran (08:36–08:50), and as the lowest point (09:32–09:55). The two descriptions are not reconciled.
    • C6 — Entry mode: The presenter calls the method a limit-order strategy with pre-placed bracket orders (13:59–14:08), but also says waiting for a reversal at the level is better (14:22–14:53).
    • C7 — Touch rule: The presenter says not to wait for the candle to close when GMMA 30 is touched (08:07–08:16), but does not define what counts as a touch (wick, body or close).
    • C8 — 0.5 level: The 0.5 level is turned off, and an explanation is promised (12:14–12:30) but never supplied in the transcript.
    • C9 — Sell rules: Separate sell rules are not stated. The source says to infer them by mirroring the buy explanation (20:02–20:17).
    • C10 — Trailing: "You can trail from swing low…" is truncated (19:10–19:19). The full trail reference and update rule are not supplied.
    • C11 — Order split/target assignment: Two orders per level are described (17:01–17:30), but which of the two orders receives TP1 versus TP2 is garbled and unresolved.
    • C12 — Timeframe: 4-hour is the primary setup (05:17 and description); daily is also said to work well (25:13–25:22); intraday and scalping are also mentioned (11:02–11:17). No single deployment timeframe is frozen.
    Claims, not evidence: The claims that losses are hardly seen after ten trades, that ten trades cannot end in an overall loss, and that the system runs without the trader are claims, not evidence.
    Instrument conflict: The presenter says all instruments in the world can be used (25:02) and mentions Gold/PAXG as tradable. Gold/PAXG is EXCLUDED by the house stack; only explicitly approved crypto symbols may be enabled.
    
    ROUND 9 VERSION 5 CHUNK 4
    
    4.5 Candidate 2 — HOUSE pins (P1–P13)
    All pins are PENDING_HOUSE_APPROVAL.
    • P1 — Risk percentage: Record and resolve the video's conflicting 1%, 2% and 20% statements. The source risk percentage is not adopted; the house 0.1% per-trade rule governs.
    • P2 — Risk split: Resolve 40/60 versus the earlier 30/70 alternative. The final source instruction is 40% at 0.618 and 60% at 0.786.
    • P3 — 0.786 stop: Specify the stop level for the 0.786 entry; the source does not name it.
    • P4 — Swing definition: Obtain and freeze the exact swing-identification rule. The source refers to a separate video but does not state it here.
    • P5 — Fib anchors: Freeze the start/end rules for both long and short setups, including how the "very fast" move is identified.
    • P6 — Entry mode: Decide whether entries use pre-placed limit orders, waiting for reversal confirmation, or a precisely defined combination.
    • P7 — GMMA 30 touch: Define whether a valid touch is a wick, candle body or close, while accounting for the source's instruction not to wait for the candle to close.
    • P8 — 0.5 level: Freeze whether 0.5 is disabled or enabled; the source leaves its rationale unexplained.
    • P9 — Sell rules: Write and freeze explicit short-side rules, including the stop and target references rather than relying on mirroring.
    • P10 — Trailing: Define the trailing reference, update timing and conditions for trailing. The source's "from swing low" instruction is truncated.
    • P11 — Order splitting and TP assignment: Freeze the number of orders at each level and explicitly allocate TP1/TP2 to each order.
    • P12 — Timeframe: Choose and freeze 4-hour versus daily versus any lower timeframe. The source does not provide a complete timeframe hierarchy.
    • P13 — Symbols: Restrict the candidate to the programme's approved crypto-only symbols. Exclude Gold/PAXG and all non-crypto instruments.
    Candidate 2 verdict: NEEDS-PINS. The broad GMMA/Fibonacci signal core is identifiable, including the retained EMA lengths, GMMA 30 touch, Fib levels and entry/target structure, but the external swing definition, the unstated 0.786 stop, the conflicting risk arithmetic and the truncated trailing instruction prevent a deterministic implementation without House decisions.
    
    5. Candidate 3 — EMA100 + RSI14 Rapid Reversal
    Source metadata
    • Title: "High Accuracy 5-Min Rapid Reversal Strategy Using EMA 100 & RSI 14"
    • Channel: CoinDCX and adib noorani
    • Presenter: Adib Noorani
    • URL: https://www.youtube.com/watch?v=NcRIA_Dj11w
    • Published: 28 November 2026
    • Duration: 26:03
    • Views: 14,692
    • Likes: 225
    • Transcript: Hindi, translated; full transcript read on the YouTube page and supplied in Correction 2.
    • Pinned comment: @CoinDCX, posted six days before the page review. It links the previous EMA and RSI videos and states: around 19:10, Adib refers to the 100 EMA (100-period EMA), matching the chart and setup rules (EMA Length: 100, RSI Length: 14 with 60/40 levels).
    • Pinned-comment interpretation: This is a clarification, not a correction of a spoken error. The transcript itself says "my 100 EMA" at 19:14.
    • Important distinction: This is not the permanent DROP video UmesZxd9U4o, "Fix Your EMA Crossover Strategy with RSI". That dropped candidate remains untouched and must not be resurrected.
    5.1 Transcript-level evidence and rules
    Strategy framing and indicator configuration
    At 00:06, the presenter says trading is a business of regret. At 00:39–00:48, he introduces an extended version of the earlier EMA + RSI trending strategy.
    At 02:24–03:13, the presenter describes combining RSI and EMA. The earlier strategy was a trend strategy using EMA 200 and RSI; this one is a reversal strategy using EMA 100 and RSI 14.
    At 03:43–04:13, the strategy is named Rapid Reversal with RSI. The presenter also says there is no holy grail and that stops will occur.
    At 04:13–04:20, EMA source is Close and length is changed from the default 9 to 100.
    At 04:47–05:25, RSI is configured as follows: length 14; SMA base; smoothing line 14; smoothing off; plot white; upper level changed from 70 to 60; lower level changed from 30 to 40; midline 50 remains.
    At 05:40–05:49, the presenter says any timeframe can be used and demonstrates 5-minute. The page title emphasizes 5-minute.
    Buy setup
    At 06:24–06:54, the buy condition is described as price below EMA100, RSI crossing above 40 with a candle close, and a bullish engulfing pattern. Entry is above the engulfing pattern.
    At 06:54–07:03, an additional condition is spoken: the candle should close above "it", but the reference is unclear.
    At 07:03–07:10, the presenter says the engulfing pattern may form on the candle after the RSI cross; "one candle here or there you can manage."
    Stop buffer and distance filter
    At 07:48–08:26, the presenter gives different buffers by trading style: Scalping: 0.01–0.03. Intraday: 0.03–0.05/0.06. Hourly: 0.1–0.15. Daily: at least 0.25%. For the demonstrated 5-minute setup, buffer is 0.03%. The BTC figures at 08:26 are garbled and must not be quoted as valid calculations.
    At 08:39–08:47, the buy stop is described as below the engulfing pattern's lowest point plus the buffer.
    At 09:05–09:58, the presenter gives a mandatory distance filter: the distance from entry to EMA100 must exceed the stop distance, at least 1:1, otherwise skip the trade.
    Buy targets and management
    At 08:51–08:59, the presenter says to book 50% at TP1 and let the remaining 50% run at cost-to-cost until it touches EMA100.
    At 11:22–11:42, he describes entering above the engulfing pattern, setting the stop below its lowest point plus buffer, and using a 1:1 target. He calls the 1:2 target the EMA100 line.
    At 11:51–12:08, he says to book 50% at 1:1, move the remaining 50% stop to cost, and wait for EMA100; a new trader may instead book at a fixed 1:2.
    At 20:26–20:34, he says that as soon as EMA100 is reached, book the remaining position at cost-to-cost whether or not 1:2 has been reached.
    Sell setup
    At 12:08–13:10, the sell setup is described as price above EMA100, RSI below 60 and a bearish engulfing pattern. A three-candle illustration is shown at 12:44. Entry is below the pattern. The stop is above the previous candle high (13:02). The presenter describes the 1:1 target and then waiting for EMA100 before 1:2, booking the remainder there.
    Chart and examples
    At 13:18–13:41, a chart example is dated Saturday, 21 November 2026, 5-minute, 6:55.
    At 13:41–14:15, the displayed chart check is BTC/USDT, 5-minute, Saturday 21 November 2026, 18:55; EMA100 Close 0, shown at 58,123.2; RSI14 60.58; levels shown at 80, 60 and 40; timezone UTC+5:30.
    At 15:21–15:52, RSI at 59.55 is inside the 60 level, but there is no red engulfing candle, so no sell is taken.
    At 15:59–16:46, RSI moves from 65 to inside 60. A four-candle engulfing example is called weak, but the presenter says an engulfing occurred.
    At 16:48–18:07, the distance filter prevents an entry because EMA100 would be reached before the trade has a suitable target distance; the presenter says EMA100 should be at least 1:1 away.
    At 18:23–19:06, RSI moves from 32.89 to 43.46, crossing above 40. A doji is shown. The presenter says it is not exactly a bullish engulfing because of the doji but accepts it; he later describes the candle close above the red candle as bullish engulfing.
    At 19:10–19:14, the presenter says "my 100 EMA", consistent with the pinned clarification.
    At 19:29–20:17, entry is above the pattern, stop below it plus buffer, and the EMA100 distance is checked against the stop distance.
    At 22:21–23:22, another buy example is discussed; the presenter says a weak bullish engulfing may be accepted, including a doji-accepted engulfing.
    At 23:39–23:48, he comments that textbook candles are like celebrities/models made up with makeup. A textbook pattern is rare in live trading.
    Source comments and claims
    At 05:57–06:15, the presenter says the method also works for stocks and indices, but advises avoiding the first minutes after gap-up/gap-down moves. Stocks, indices and all non-crypto instruments are EXCLUDED by the house stack.
    At 03:43–04:13, the presenter says there is no holy grail and that stops can occur. "Rapid Reversal" and "works wonderfully" are claims, not evidence.
    
    ROUND 9 VERSION 5 CHUNK 5
    
    5.2 Candidate 3 — unresolved contradictions and ambiguities (C1–C12)
    All items remain UNRESOLVED.
    • C1 — Buy-side close-above condition: At 06:54–07:03, the presenter adds that the candle should close above "it", but the reference is unclear.
    • C2 — Engulfing definition: The source shows or discusses different forms: a textbook pattern, a three-candle bearish illustration, a four-candle weak engulfing, and a doji-accepted engulfing. No single definition is frozen.
    • C3 — RSI-cross lag: The presenter allows the engulfing pattern to occur one candle after the RSI cross ("one candle here or there you can manage"), without a stated maximum lag.
    • C4 — TP2 selection: TP2 is described as EMA100 at 11:42, while new traders are told they may use a fixed 1:2 target at 11:59–12:08. The governing rule is not fixed.
    • C5 — Distance filter: The entry-to-EMA100 distance must be at least as large as the stop distance, but the exact measurement method (entry price versus pattern extreme, stop reference) is not fully specified. Viewer @Hungryboy875 questions the final example's EMA distance and stop distance.
    • C6 — Buffer schedule: Multiple buffer values are given for scalping, intraday, hourly and daily styles, including a 0.03% buffer for the demonstrated 5-minute setup. Which buffer governs a given deployment is not frozen.
    • C7 — Timeframe: The presenter says any timeframe works, demonstrates 5-minute and the title emphasizes 5-minute. The deployment timeframe is not frozen.
    • C8 — Stop reference: Buy stop is below the engulfing pattern's lowest point plus buffer. Sell stop is described as above the previous candle high, but the pattern-high alternative is also discussed. The governing reference is not frozen.
    • C9 — Pinned clarification: The pinned comment confirms EMA100 and the 14-period RSI with 60/40 levels. The transcript itself also says "my 100 EMA" at 19:14. The clarification does not change any rule.
    • C10 — Viewer sell-rule comment: Viewer @suragchorattilsuresh7713 says the sell-rule note has a mistake. The description's sell summary and spoken sell explanation at 12:08–13:10 agree with each other. The viewer comment is unresolved.
    • C11 — Instrument scope: The presenter says the method can work on stocks and indices, with a gap-up/gap-down caution. Stratex's crypto-only stack excludes stocks, indices and all non-crypto instruments.
    • C12 — "Rapid Reversal" and performance wording: The name and "works wonderfully" claim do not establish rapid execution, high win rate or positive expectancy.
    5.3 Candidate 3 — HOUSE pins (P1–P12)
    All pins are PENDING_HOUSE_APPROVAL.
    • P1 — Buy close-above reference: Resolve what "candle should close above it" refers to, or explicitly exclude that ambiguous phrase.
    • P2 — Engulfing definition: Freeze the bullish and bearish pattern definitions, candle count, doji treatment and any weak-pattern acceptance rule.
    • P3 — RSI-cross lag: Define the maximum number of candles allowed between the RSI threshold cross and the engulfing confirmation.
    • P4 — TP2: Choose EMA100 touch or fixed 1:2 as the governing rule, or define a deterministic choice between them.
    • P5 — Distance filter: Freeze the exact entry-to-EMA100 and stop-distance measurements and the comparison rule.
    • P6 — Buffer schedule: Resolve which buffer applies to the chosen timeframe/trading style and how it is calculated.
    • P7 — Sell stop/buffer: Freeze whether the sell stop is above the previous candle high, the pattern high or another reference, and the buffer that applies.
    • P8 — Timeframe: Choose and freeze the primary timeframe; any additional timeframe must have an explicit role.
    • P9 — Symbols: Apply the crypto-only approved-symbol allowlist; exclude stocks, indices and all non-crypto instruments.
    • P10 — Sizing/leverage/risk: Use the programme's central controls and TASK A. The video's buffer or risk examples cannot override them.
    • P11 — Entry fill: Define whether "above" or "below" the engulfing pattern means the pattern high/low, next-candle trigger or another executable reference.
    • P12 — Session/time filter: The source gives no complete session restriction. Decide whether there is no session filter or whether one applies.
    Candidate 3 verdict: NEEDS-PINS. It ranks first for determinism of the codable core, but its ambiguous close-above condition, engulfing definition, TP2 choice, distance-filter measurement and buffer schedule prevent a deterministic implementation without House decisions.
    
    6. Consolidated disposition
    Candidate 1 — 10/20 EMA Pullback — Full transcript-level evidence — P1–P12 — NEEDS-PINS
    Candidate 2 — GMMA + Fibonacci Swing — Full transcript-level evidence, including Correction 3 — P1–P13 — NEEDS-PINS
    Candidate 3 — EMA100 + RSI14 Rapid Reversal — Full transcript-level evidence, including pinned-comment clarification — P1–P12 — NEEDS-PINS
    Ranking remains: Candidate 3 first, Candidate 1 second, Candidate 2 third. The ranking reflects determinism of the codable core, not expected return or profitability.
    
    7. Programme decision and next-state requirements
    1. All three records remain research-only and NEEDS-PINS. No candidate is approved for implementation, demo execution or live trading by this document.
    2. Every listed house pin remains PENDING_HOUSE_APPROVAL. No recommendation in this research is an approved parameter.
    3. Do not convert incomplete source wording into executable rules. In particular, retain the unresolved contradictions and ambiguities as stated; do not resolve them by assumption.
    4. Do not adopt any creator or viewer performance assertion as evidence. Candidate 2's risk arithmetic conflict (1% vs 2% vs 20%) is a source-internal error; the house 0.1% per-trade rule governs regardless.
    5. Do not hash or freeze strategy configuration until the relevant pins have been approved and the exact parameter set is frozen.
    6. No strategy caller receives direct exchange-order authority. Any later implementation must continue to use TASK-A-STRATEX-CENTRAL-RISK-001 as the sole authorization, quantity and execution gateway, with protective stops governed by Algo Service on Binance USDⓈ-M Futures Demo (demo-fapi) only.
    Round 9 Version 5 final status: Candidate 3 — NEEDS-PINS; Candidate 1 — NEEDS-PINS; Candidate 2 — NEEDS-PINS. Ranking confirmed as 3 → 1 → 2, based only on determinism of the codable core.
    
    End of Version 5. No verdict changed. No ranking changed. One numbered correction applied (Correction 1, Candidate 1 "1:2 minimum" quotation). One observation recorded with no change (Candidate 3 snapshot values). UmesZxd9U4o remains a permanent drop and was not resurrected.
