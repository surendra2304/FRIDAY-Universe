# Strategy Round 15 — shortlist (ChatGPT lane, Thinking mode)
Filed: 2026-12-05 (IST, main chat). Lane conversation: https://chatgpt.com/c/6b143cc2-8444-83e8-aad2-1a0773d8688c. The lane verified titles/channels/rounded view counts directly on YouTube; exact figures and rule parameters are ChatGPT web-research extractions (SocialCounts/Filmot), NOT end-to-end video watches — every candidate is NEEDS-PINS before coding, per the text. Ranking: 1 Range Filter + VIDYA + Delta Volume, 2 Chandelier Exit + ZLSMA, 3 ADX + DMI + OBV. Next step in the cycle: Gemini cross-check, then v2. Demo-only research; the videos' claims are labelled as claims in the text.

STRATEX STRATEGY RESEARCH — ROUND 15 SHORTLIST
Demo-only algorithmic trading system (Binance USD-M futures demo, demo-fapi). NO live money. NO profit promises. All candidates are research for demo forward-testing only.
Date: 5 December 2026. Excluded families (already covered in Rounds 1–14, NOT repeated): Jaguar, Engulfing, Asia session, EMA100+RSI14, Connors RSI, BB+VWAP, Heikin Ashi, Donchian, Ichimoku, Supertrend, DEMA+SuperTrend, EMA-band, ORB, Ghost, ATR breakout, Coral, MFI-EMA, MACD-MA, Volume Profile POC, Stop Hunt, Turtle/Donchian, Double VWAP, Bollinger-RSI.

RANKING (by rule-completeness and codeability, as produced in the ChatGPT conversation):
1. Range Filter + VIDYA + Delta Volume — Completeness 8/10, Codeability 8/10
2. Chandelier Exit + ZLSMA — Completeness 7/10, Codeability 8/10
3. ADX + DMI + OBV — Completeness 6/10, Codeability 7/10

CANDIDATE 1 — RANK 1: Range Filter + VIDYA + Delta Volume
Video: "The Range Filter! The Most Accurate BUY SELL Indicator Of 2024" — PineTrades — https://www.youtube.com/watch?v=MhwNXqVxOAo
Upload date: 18 December 2024 (ChatGPT/Filmot-sourced; YouTube showed only "1 yr ago"). Views: 158,936 (ChatGPT via SocialCounts; YouTube page showed 158k, 4.2k likes — consistent). Length 7:54 (ChatGPT-sourced). Timeframe 5-minute. Market GBP/JPY forex.
Rules as stated: Range Filter (Length 100, Sensitivity 50), VIDYA (Length 34), Delta Volume (Length 40). LONG: Range Filter green "B" AND Delta bar green AND VIDYA green/up. SHORT: mirror. Stop: below most recent swing low / above swing high. Target 1.5R; also exit on opposite Range Filter signal. Filter: never take a "B" against a red Delta bar or an "S" against a green one.
NEEDS-PINS: entry on signal-candle close vs next candle; Range Filter sensitivity contradiction (50 in the candidate vs "Sensitivity: 1" quoted from the description — resolve from the video); swing lookback; position sizing; whether Delta uses a ±20% threshold or colour only; trade management beyond 1.5R.
Codeability 8/10: deterministic; discretionary = swing definition, VIDYA colour-change definition, entry timing. Forex 5m behaviour does not transfer automatically to crypto perps — demo forward-test only.
Video's claims (NOT facts): title "Most Accurate BUY SELL Indicator Of 2024"; description claims "100% accurate… never lose any trade" — marketing, not evidence.

CANDIDATE 2 — RANK 2: Chandelier Exit + ZLSMA
Video: "300% Profit Waali Chandelier Exit Indicator Strategy ka Sach | 1 Year Backtest Shocked Me!" — Unfiltered Finance With Sahil — https://www.youtube.com/watch?v=-0oWb3Uv9FM
Upload date: 15 April 2026 (ChatGPT/Filmot-sourced; YouTube showed "7 mo ago"). Views: 135k rounded verified on YouTube (ChatGPT exact 132,049), 5.9k likes. Length 1:18 — a Short.
Timeframe: 4H per ChatGPT — WARNING: NOT confirmed; on-screen text read "Min scalping trading strategy Tested 200 Times", conflicting with 4H. Treat timeframe as NEEDS-PINS.
Rules as stated: Chandelier Exit (Length 22, ATR Period 22, ATR Multiplier 3), ZLSMA (Length 50, Close, Offset 0). LONG: close above ZLSMA AND Chandelier BUY. SHORT: mirror. Stop: last swing high/low. Target: 2R per extraction BUT the description says risk-reward 1:1.4–1.5 — conflict, NEEDS-PINS.
NEEDS-PINS: timeframe; parameters (ChatGPT-sourced, unverified on the page); target (2R vs 1:1.4–1.5); entry timing; swing lookback; whether BUY/SELL is Chandelier's own signal; full rules may live in a linked longer video.
Video's claims (NOT facts): "300% returns, 80% accuracy"; creator backtest claim ₹1,00,000 → ₹1,89,500, ~55% win rate, 17% max drawdown over 1 year — internally tense (80% advertised vs ~55% reported); claims only.

CANDIDATE 3 — RANK 3: ADX + DMI + OBV
Video: "ADX DMI Day Trading Strategy | How To Use The ADX Indicator" — The Secret Mindset — https://www.youtube.com/watch?v=4rn1vw3kGuU
Upload date: 14 July 2019 (ChatGPT/Filmot-sourced; YouTube showed "7 yr ago"). Views: 437k verified rounded on YouTube (ChatGPT exact 438,021), 9.5k likes. Length 10:31. Timeframes Daily main, 4H/1H mentioned. Markets forex (EUR/JPY) and stocks.
Rules as stated: ADX (14), DMI (14), OBV. LONG: ADX > 25 AND +DI > −DI AND OBV rising. SHORT: mirror with OBV falling. NO TRADE: ADX < 20; 20–25 grey zone has no rule. Stop: last swing high/low. Target 1.5R (description: "risk-reward 1:1.5"). Exit also on opposite DMI crossover.
NEEDS-PINS: exact OBV confirmation rule (no numeric rule extracted); grey-zone rule; swing lookback; entry timing; which timeframe Stratex pins; position sizing.
Codeability 7/10: ADX/DMI deterministic; OBV rule is the weak point; crypto OBV uses trade volume — demo forward-test only.
Video's claims (NOT facts): "30-50 pips per day" per ChatGPT's extraction; the description itself makes no quantified win-rate claim.

VERIFICATION NOTES (lane, 5 Dec 2026): ChatGPT conversation with Thinking ON; YouTube direct checks matched titles/channels/rounded views for all three; exact counts/dates/parameters are ChatGPT web-research figures, labelled as such; the lane did NOT watch the videos end-to-end. Alternatives surfaced but not chosen: TopDogTrading Keltner Channels (62k), TraderNick London Breakout (113k), Trading Steady London Breakout backtest (15k), Data Trader RSI Divergence (476k).
