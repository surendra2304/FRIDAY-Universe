# FULL RESEARCH v1 — Round 16 #3 Keltner Channel Strong-Trend Strategy (ChatGPT, 2-browser window tab t2, round 4)
Filed: 2026-12-06 ~05:47 IST (main chat, from the lane handoff text). Source: TopDogTrading, video iAgRoQFIqVE. Verdict: CONDITIONALLY IMPLEMENTABLE. Keltner settings EMA 20 / ATR 10 / multiplier 2.0 (SOURCE from indexed notes — settings dialog NOT inspected, re-gate confirmation required). Entry: completed-candle close outside the band (breakout concept SOURCE; close-only HOUSE). Stop-loss: ATR-based, exact detail UNRESOLVED. Take-profit: UNRESOLVED (no rule stated). Exit: UNRESOLVED — NO_IMPLIED_EXIT_IN_SOURCE (band-return / opposite-band / fixed-R / trailing ATR all examined and rejected as source exits; recommended lowest-cost house exit NOT adopted). Timeframe 15-minute (SOURCE-visual, provisional). Instruments shown are forex, not crypto — no crypto validation claimed. Transcript PARTIAL (YouTubeToTranscript.com failed; Glasp excerpt only; no dialogue invented). Gemini full-text gate owed (round 7, tab t2).

RESEARCH-BEGIN

ROUND 16 #3 — KELTNER CHANNEL STRONG-TREND STRATEGY
FULL RESEARCH RECORD — V1

Source creator: TopDogTrading
Source video: Keltner Channel strong-trend strategy (TopDogTrading)
Video ID: iAgRoQFIqVE
Record version: V1
Date: 2026-12-06
Strategy classification: RESEARCH_ONLY
Tier: P1_UNIVERSE — house governance assignment, not a source statement (corrected 2026-12-06 ~06:04 IST per the Gemini round-7 gate DEFECT-01; the original header line "Tier: (not stated in the source material — do not invent; record as UNRESOLVED in the governing metadata)" is superseded — tier is a programme governance assignment, not a source fact).
Size: M (3–6h) — house estimate for research implementation, not a source statement
Candidate rank: Round 16 #3
Research scope: Full research v1. Demo-only, never promise profit. This record recovers the strategy from the accessible transcript and indexed notes; direct frame-by-frame chart inspection was not completed, so chart-derived items are labelled SOURCE-visual with re-gate confirmation required.

1. SOURCE IDENTIFICATION AND ACCESS
Materials checked: YouTube indexed listing and description (full description read); Glasp indexed transcript excerpt; secondary indexed notes (Video Highlight / LilysAI-style summary notes, flagged potentially inaccurate where they are AI summaries); YouTubeToTranscript.com (attempted — failed, see limitations).
Materials not verified: direct YouTube watch-page playback; frame-by-frame chart-header inspection; Keltner Channel settings dialog; any creator-provided settings file.
Transcript recovery: PARTIAL. YouTubeToTranscript.com returned an access error / no transcript. Glasp provided an excerpt only. The full verbatim timestamped transcript was NOT recovered. The pins below are therefore based on the recovered excerpt, the indexed notes, and the description — with provenance labelled per pin. No dialogue was invented.
Description (full, as read): the description identifies the video as a Keltner Channel strong-trend strategy, names the Keltner Channel as the central indicator, and links to the creator's trading resources. It does not state the Keltner settings, entry trigger, stop-loss or take-profit in text form. No performance numbers in the description are quoted as fact in this record; any such number is a CLAIM (see §7).

2. NUMBERED PARAMETER PINS — P01–P26
P01 — Strategy identity: Keltner Channel strong-trend strategy. Classification: SOURCE. V1 status: RETAINED.
P02 — Source identification: TopDogTrading, video iAgRoQFIqVE. Classification: SOURCE IDENTIFICATION. V1 status: RETAINED.
P03 — Strategy classification: RESEARCH_ONLY. Classification: HOUSE / RESEARCH GOVERNANCE. V1 status: PINNED.
P04 — Keltner Channel EMA period: 20. Classification: SOURCE. The indexed notes state EMA 20 as the Keltner Channel's middle-line period. V1 status: SOURCE — re-gate confirmation required (settings dialog not inspected).
P05 — Keltner Channel ATR period: 10. Classification: SOURCE. The indexed notes state ATR 10. V1 status: SOURCE — re-gate confirmation required.
P06 — Keltner Channel ATR multiplier: 2.0. Classification: SOURCE. The indexed notes state a 2.0 ATR multiplier for the upper and lower bands. V1 status: SOURCE — re-gate confirmation required.
P07 — Keltner Channel construction: middle line = EMA(20); upper band = EMA(20) + 2.0 × ATR(10); lower band = EMA(20) − 2.0 × ATR(10). Classification: SOURCE (from the stated settings) / HOUSE (the formula form is the standard Keltner construction applied to the stated numbers). V1 status: PINNED — formula is the standard construction; if the creator used a different construction, this pin must be corrected at re-gate.
P08 — Trend filter / strong-trend condition: price trading above the upper Keltner band indicates a strong uptrend; price trading below the lower band indicates a strong downtrend. Classification: SOURCE. V1 status: RETAINED — this is the strategy's central trend concept.
P09 — Entry trigger (long): price closes above the upper Keltner band in a strong uptrend, with the breakout confirmed on the completed candle. Classification: SOURCE (breakout concept) / HOUSE (close-only confirmation — the video does not explicitly state close-only vs intrabar; close-only is a house pin). V1 status: HOUSE PIN for the close-only element; SOURCE for the breakout-above-upper-band concept.
P10 — Entry trigger (short): price closes below the lower Keltner band in a strong downtrend, with the breakout confirmed on the completed candle. Classification: SOURCE (breakout concept) / HOUSE (close-only). V1 status: HOUSE PIN for the close-only element; SOURCE for the breakout-below-lower-band concept.
P11 — Entry execution: next-bar-open after the signal candle closes. Classification: HOUSE_PIN. The video does not state execution timing. V1 status: HOUSE_PIN — no lookahead; signal-bar close is not an assumed fill.
P12 — Trend filter (additional): no separate moving-average trend filter is stated in the accessible material. Classification: UNRESOLVED. The Keltner bands themselves are the trend filter. Do not add an EMA filter from general knowledge. V1 status: UNRESOLVED.
P13 — Stop-loss placement: ATR-based stop, exact placement UNRESOLVED in detail. The accessible material states that the stop is placed using ATR / outside the band, but does not pin the exact ATR multiple, the reference candle, or whether the stop is below the lower band, below the entry candle low, or at a fixed ATR distance. Classification: UNRESOLVED (detail). V1 status: UNRESOLVED — do not invent a stop multiple.
P14 — Take-profit: UNRESOLVED. No take-profit rule is stated in the accessible material. No fixed R target, no band-based target, and no trailing target is stated for this strategy. Classification: UNRESOLVED. V1 status: UNRESOLVED — do not invent a TP rule.
P15 — Exit rules (general): UNRESOLVED. No explicit exit rule is stated in the accessible material beyond the implication that the trend ends when price returns inside / through the bands. No trailing stop, no time-based exit, and no opposite-band exit is stated. Classification: UNRESOLVED. V1 status: UNRESOLVED — see §4 exit-rule analysis.
P16 — Timeframe: 15-minute. Classification: SOURCE-visual. The indexed notes / chart-header material identify a 15-minute chart. V1 status: PROVISIONAL SOURCE_VISUAL — re-gate confirmation required (chart header not directly inspected frame by frame).
P17 — Instrument universe (shown): the video shows forex / currency examples (the indexed notes name currency pairs; the exact pairs are not confirmed from the recovered excerpt). Classification: SOURCE (partial) — the video's shown instruments are forex, not crypto. V1 status: PARTIAL — do not claim a crypto universe; the title's strong-trend claim is not instrument-specific in the recovered material.
P18 — Instrument universe (title claim vs shown): the title claims a strong-trend strategy generally; the shown examples are forex. Classification: SOURCE (shown) vs TITLE CLAIM. Do not transfer the forex examples to crypto without a separate validation. V1 status: RECORDED AS A GAP.
P19 — Variants scoped out: any scalping, counter-trend, or mean-reversion use of the Keltner Channel is scoped OUT. Classification: SOURCE_SCOPE_EXCLUSION (house scoping, based on the video's strong-trend framing). V1 status: EXCLUDED.
P20 — Re-entry: UNRESOLVED. No re-entry rule is stated. Classification: UNRESOLVED. V1 status: UNRESOLVED — house default is one entry per setup, no re-entry, unless a source rule is recovered.
P21 — Pyramiding / adds: UNRESOLVED in the source; house default is no adds, no pyramiding. Classification: HOUSE_PIN (default). V1 status: HOUSE_PIN — no adds.
P22 — Session filter: UNRESOLVED. No session filter is stated. Classification: UNRESOLVED. V1 status: UNRESOLVED — do not invent a session.
P23 — House risk (always): 0.1% risk per trade; heat 2%; daily breaker 3%; leverage ≤3x; demo only. Classification: HOUSE_PIN (governance, not a source rule). V1 status: PINNED.
P24 — Keltner slope / band expansion: no slope or expansion filter is stated in the accessible material. Classification: UNRESOLVED. V1 status: UNRESOLVED — do not add a slope filter from general knowledge.
P25 — Confirmation indicator: no second confirmation indicator is stated for this strategy in the accessible material. Classification: UNRESOLVED. V1 status: UNRESOLVED — do not add an RSI/ADX/MACD confirmation from general knowledge.
P26 — Strong-trend definition: price outside the Keltner band (above upper for long, below lower for short) is the strong-trend definition used in this record. Classification: SOURCE (concept) / HOUSE (operationalisation as a completed-candle close outside the band). V1 status: PINNED — the close-only operationalisation is house.

3. STRATEGY SUMMARY (CODEABLE, IN BRIEF)
Long: completed candle closes above the upper Keltner band (EMA20 + 2.0 × ATR10); short: completed candle closes below the lower Keltner band (EMA20 − 2.0 × ATR10). Entry at the next candle open (HOUSE_PIN). Stop-loss: ATR-based, exact rule UNRESOLVED. Take-profit: UNRESOLVED. Exit: UNRESOLVED (see §4). One entry, no adds (HOUSE_PIN). Timeframe 15-minute (SOURCE-visual, provisional). House risk: 0.1% per trade, heat 2%, daily breaker 3%, leverage ≤3x, demo only.

4. EXIT-RULE ANALYSIS
4.1 What the source states: the source states a strong-trend entry (breakout outside the Keltner bands) and implies that the trend persists while price stays outside the bands. It does not state: a take-profit price or R target; a stop-loss multiple or placement; a trailing-stop rule; a time-based exit; an opposite-band exit; a band-return exit. The exit is therefore UNRESOLVED in the source.
4.2 Implied-exit test: the following were examined and rejected as source exits: price returning inside the bands (implied by the trend concept, but not stated as an exit instruction); opposite-band touch (not stated); a fixed R target (not stated); a trailing ATR stop (not stated). None is a documented source exit. Ruling: NO_IMPLIED_EXIT_IN_SOURCE for a mechanical exit rule. The trend-continuation concept is not an exit specification.
4.3 House-exit requirement: a codeable implementation cannot be completed without a house exit. The house exit is NOT adopted in this v1 record. Any future house exit must be labelled HOUSE_PIN with its fidelity cost, and must not be presented as the creator's rule. Recommended lowest-cost house exit (not adopted): exit on a completed-candle close back inside the Keltner bands (opposite to the entry direction). This reuses the source's own bands; it is still a house rule.

5. CODEABLE SPECIFICATION (FOR A DEVELOPER WITHOUT RE-WATCHING)
Indicators: Keltner Channel: EMA(20) middle; ATR(10); multiplier 2.0. Upper = EMA20 + 2.0 × ATR10; lower = EMA20 − 2.0 × ATR10. (SOURCE settings; formula is the standard construction.)
Long signal: completed candle close > upper band. Short signal: completed candle close < lower band. (Close-only is HOUSE_PIN.)
Execution: evaluate only completed candles; submit at the next candle open; no intrabar signals; no lookahead.
Stop-loss: UNRESOLVED — do not implement a stop from general knowledge; the developer must stop at this pin and request a house stop definition or a source recovery.
Take-profit: UNRESOLVED — do not implement a TP from general knowledge.
Exit: UNRESOLVED — do not implement an exit from general knowledge.
Position: one entry per setup; no adds; no pyramiding (HOUSE_PIN).
Timeframe: 15-minute (SOURCE-visual, provisional).
Risk: 0.1% risk per trade; heat 2%; daily breaker 3%; leverage ≤3x; demo only (HOUSE_PIN).
This specification is intentionally incomplete at the stop, target and exit pins. A developer must not fill those pins from general Keltner knowledge.

6. PERFORMANCE CLAIMS
Every performance number is attributed as the video's CLAIM. No win rate, return, or profitability figure is quoted as fact in this record. No performance number was recovered from the accessible transcript excerpt or description in a form that can be quoted with a timestamp; any creator performance representation is recorded as CLAIM — NOT ESTABLISHED — and requires exact quotation and timestamp verification before numerical reuse. No profitability promise is made. Demo-only.

7. HONEST VERDICT
CONDITIONALLY IMPLEMENTABLE. The entry concept (Keltner breakout, EMA 20 / ATR 10 / 2.0) is sufficiently defined for a research implementation, subject to the unresolved pins. The strategy is NOT fully implementable as a source-faithful system because the stop-loss detail, take-profit, and exit rules are UNRESOLVED. Unresolved pins: P13 (stop-loss detail), P14 (take-profit), P15 (exit rules), P20 (re-entry), P22 (session filter), P24 (slope/expansion filter), P25 (confirmation indicator), P12 (additional trend filter). The record is conditionally implementable only if those pins are resolved by source recovery or by explicitly labelled HOUSE_PIN adoptions.
Promotion: NOT READY. Backtest as a source-faithful reproduction: NOT READY until the stop, target and exit pins are resolved.

8. LIMITATIONS AND WHAT WAS NOT DONE
- The full verbatim timestamped transcript was NOT recovered (YouTubeToTranscript.com failed; Glasp excerpt only). No dialogue was invented.
- Direct frame-by-frame chart inspection was NOT completed. Timeframe (15-minute) and Keltner settings (EMA 20 / ATR 10 / 2.0) are from indexed notes and are labelled SOURCE with re-gate confirmation required; the settings dialog was not inspected.
- The description was read in full; it does not state settings, entry, stop or TP in text form.
- No performance number is quoted as fact.
- No stop, target or exit rule was invented from general Keltner knowledge.
- The instrument universe shown is forex; no crypto validation is claimed.
- Re-gate required: full transcript recovery; frame-by-frame chart-header and settings-dialog verification; source recovery of the stop, TP and exit rules (or explicit HOUSE_PIN adoptions).

RESEARCH-END
