# BB+RSI Research v2 — Corrected §5.3 (Gemini Round-8 DEFECT-01 Fix)
Filed: 2026-12-06 · Source: ChatGPT window, round 6, tab t1 (re-post, complete)
Store: ~/workspace/agents/d3d1b97d-a7e3-44b3-b33c-9541b63e0e3c/subagent-output/2ad75ff2-d22f-4f84-a5ef-1d3a5384c3aa-result-fc14408f0b0c.txt
Note: Gemini round-8 DEFECT-01 corrected — the §5.3 "No independent K/D crossover" Stochastic-record copy artifact is removed and replaced with Bollinger + RSI boundary conditions only. Verdict CONDITIONALLY IMPLEMENTABLE unchanged. DEFECT-03 (on-screen text gap) and DEFECT-04 (pin-to-timestamp mapping) remain OPEN, pending cue-level timestamps and frame verification. Applied to strategy-round17-bbrsi-research-v2-2026-12-06.md §5.3.

FIX-BEGIN
5.3 — Bollinger Band + RSI Confirmation Conditions
The baseline entry requires only the combined Bollinger Band and RSI conditions specified in §5.1 and §5.2.
Long: Price below the lower Bollinger Band AND RSI(13) below 25.
Short: Price above the upper Bollinger Band AND RSI(13) above 75.
No additional confirmation indicator is required beyond the combined Bollinger Band + RSI conditions.
No Stochastic crossover, MACD crossover, or other oscillator crossover is part of the baseline.
No additional confirmation requirement may be invented and attributed to the source transcript.
FIX-END
