# Strategy Round 16 — shortlist (ChatGPT lane, Thinking mode)
Filed: 2026-12-06 (IST, main chat). Candidates: 1 Parabolic SAR + 200 EMA (rr8gRzM4Ngk, Data Trader), 2 MACD + 200 EMA (rf_EQvubKlk, TradingLab), 3 Keltner Channel strong-trend (iAgRoQFIqVE, TopDogTrading). All performance figures are the videos' own CLAIMs. Demo-only. Gemini cross-check launched 2026-12-06 in parallel; v1 full research follows the cross-check, as in Rounds 12/13/15.

ROUND 16 — YouTube Strategy Research — SHORTLIST OF 3 NEW CANDIDATES
DEMO-ONLY research programme. No real money. No profit promises. All performance claims below are labelled AS A CLAIM, never as fact. All three videos were opened and checked on YouTube on 6 Dec 2026. None of the video IDs is in the excluded list (68i_ROq2K3k, UmesZxd9U4o, ysyRcasvunM, NcRIA_Dj11w, MhwNXqVxOAo, -0oWb3Uv9FM, 4rn1vw3kGuU, 6Sh-FWxGvOo, ppuEOzpEYlg, 02movnUU5_s), and none is a strategy already covered (Ichimoku, Donchian, ORB, Bollinger+VWAP, DEMA+SuperTrend, Connors RSI, Heikin Ashi, EMA100+RSI14, Range Filter+VIDYA, ADX+DMI+OBV, Chandelier+ZLSMA). Ranked 1-3 by codeability and rule clarity.

RANK 1 — PARABOLIC SAR + 200 EMA
- Video ID: rr8gRzM4Ngk
- URL: https://www.youtube.com/watch?v=rr8gRzM4Ngk
- Exact title: BEST Parabolic SAR Indicator Strategy for Daytrading Crypto, Forex & Stocks (High Profit Strategy)
- Channel: Data Trader
- Published / views checked: 3 Sept 2021; 332,874 views
- Performance claim: "High Winrate" / "High Profit Strategy" in the title — CLAIM, not verified.
- Indicators / settings: Parabolic SAR, default settings (video: "leave it as it is"); 200-period EMA for long-term trend.
- Timeframe: No single timeframe is stated in the video. It is presented for day trading crypto, forex and stocks. For Binance USDT futures demo testing, use 15m as the test timeframe (adaptation, not a video claim).
- Entry rules — LONG: Close is above the 200 EMA AND the Parabolic SAR dot flips from above the candle to below the candle. SHORT: Close is below the 200 EMA AND the Parabolic SAR dot flips from below the candle to above the candle. Do not take a SAR signal against the 200 EMA trend.
- Exit rules: Stop loss at the Parabolic SAR dot value at entry (the video also uses the SAR dot as a trailing stop). Take profit = 1.5 x the stop-loss distance (1.5R). Alternative exit stated in the video: exit when the Parabolic SAR dot flips to the opposite side of the candle. The video also describes a secondary Parabolic SAR divergence variant; the core rule above is the codeable one.
- Why it is codeable: Every condition is a numeric comparison — price vs. 200 EMA, and SAR dot position (above/below close) changing on a closed candle. Stop and target are fixed multiples of a measured distance. No discretionary chart reading is needed for the core rule.

RANK 2 — MACD + 200 EMA
- Video ID: rf_EQvubKlk
- URL: https://www.youtube.com/watch?v=rf_EQvubKlk
- Exact title: BEST MACD Trading Strategy [86% Win Rate]
- Channel: TradingLab
- Published / views checked: 4 Oct 2021; 4,667,723 views
- Performance claim: "[86% Win Rate]" in the title — CLAIM, not verified.
- Indicators / settings: MACD, standard settings (fast 12, slow 26, signal 9), with MACD line, signal line, histogram and zero line; 200-period EMA (described in the video as a 200-day moving average).
- Timeframe: No single intraday timeframe is stated in the video; the examples use daily charts and a 200-day moving average. For Binance USDT futures demo testing, use 15m or 1h with a 200-period EMA (adaptation, not a video claim).
- Entry rules — LONG: MACD line crosses up over the signal line AND the cross happens below the zero line AND close is above the 200 EMA. SHORT: MACD line crosses down under the signal line AND the cross happens above the zero line AND close is below the 200 EMA. A cross on the wrong side of the zero line is not a trade.
- Exit rules: Stop loss below the 200 EMA for a long (above the 200 EMA for a short). Take profit = 1.5 x the stop-loss distance (1.5R). The video adds an "advanced confirmation" step — waiting for price to bounce at a prior support/resistance level before the MACD cross — which is discretionary; code the core MACD + 200 EMA rule first and treat the support/resistance step as optional, defined only as a prior swing low/high.
- Why it is codeable: The core entry is three numeric tests — MACD cross direction, MACD cross position vs. zero, and close vs. 200 EMA — and the exit is a fixed 1.5R target with a stop at the 200 EMA. No discretionary chart reading is needed for the core rule.

RANK 3 — KELTNER CHANNEL STRONG-TREND (FIRST-TOUCH + MIDLINE RETRACE)
- Video ID: iAgRoQFIqVE
- URL: https://www.youtube.com/watch?v=iAgRoQFIqVE
- Exact title: The ONLY Profitable Way to Trade Keltner Channels
- Channel: TopDogTrading
- Published / views checked: 31 Jul 2024; 62,693 views
- Performance claim: "The ONLY Profitable Way" in the title — CLAIM / marketing wording, not verified. No percentage return is claimed in the title.
- Indicators / settings: Keltner Channel, length 20, multiplier 2, ATR length 10, middle line = 20 EMA. Upper band = 20 EMA + (2 x ATR(10)); lower band = 20 EMA - (2 x ATR(10)). Bollinger Bands (20, 2 standard deviations) are used only for an optional early exit, not for the main entry.
- Timeframe: Daily (1D) in the on-screen example (Apple, NASDAQ); the description also says day trading and swing trading for options, crypto and stocks. For Binance USDT futures demo testing, use 1h or 4h (adaptation, not a video claim).
- Entry rules — LONG (strong uptrend): Price reaches/touches the upper Keltner Channel for the FIRST time in the move (not the second, third or later touch), signalling a strong trend has started; then wait for a pullback/retrace to the 20 EMA midline and enter long on the retrace. SHORT (mirror image): Price touches the lower Keltner Channel for the FIRST time, signalling a strong downtrend; then wait for a retrace up to the 20 EMA midline and enter short. Note: the presenter says he uses his own entry indicator for precise timing of the retrace entry; that precise timing is not fully specified in the video, so the codeable version must define the retrace entry as a close back at/above the midline for longs (at/below for shorts).
- Exit rules: Use the 20 EMA midline as the trailing stop — exit if price closes beyond the midline against the position. A first touch of the opposite Keltner band signals a new opposite trend and is also an exit/reversal signal. Optional early exit stated in the video: exit a long when price goes above the upper Bollinger Band (20, 2 SD); the video says this is statistically unusually high, with about a 2% chance of continuing — CLAIM, not verified.
- Why it is codeable: Settings are exact (20, 2, ATR 10, 20 EMA), and the trigger, retrace level and trailing stop are all numeric band/midline touches and closes. It ranks third only because the retrace entry needs a precise close-based definition to code, and the presenter's own entry indicator is not part of the stated rule.

EXCLUSIONS CHECK: None of rf_EQvubKlk, rr8gRzM4Ngk or iAgRoQFIqVE appears in the excluded-ID list, and none repeats a covered strategy. Keltner Channels are distinct from the covered Bollinger+VWAP strategy; Bollinger Bands appear in the Keltner video only as an optional early-exit filter.
