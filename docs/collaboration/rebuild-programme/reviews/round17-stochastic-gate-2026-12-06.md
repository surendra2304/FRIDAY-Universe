# GATE — Round 17 #1 Stochastic + 200 EMA Pullback research v1 (Gemini, 2-browser window tab t1)
Filed: 2026-12-06 ~03:59 IST (main chat, from the lane handoff text). Verdict: REVISE (PROVISIONAL — condensed-brief gate; full-text re-gate owed). Conversation: https://gemini.google.com/app/ad3db6cd6844548b

GATE-BEGIN
VERDICT: REVISE (PROVISIONAL)

1. Task Classification, Tier, and Sizing

Task Class: research_only (Evaluates a structured trading strategy research brief derived from video assets).

Tier: P1_UNIVERSE (Evaluates strategy candidate records for inclusion in the core trading strategy scoreboard/universe).

Sizing: M=3-6h (Requires thorough parameter auditing, distinction of house pins from source-visual data, architectural diversity comparison against Round 16, and acceptance criteria verification).

2. Acceptance Criteria Table
ID | Statement | Evidence Type | Live Proof Route | Pass Threshold | Failure Action | Owner | Re-Probe Window
AC-01 | 80/20 oscillator levels | Source-Visual | Video timestamp 00:00-02:00 on-screen chart axis inspection | 100% visual match to chart axis markings | Flag as visual-only pin; require transcript corroboration | Quant Research Lead | 24h
AC-02 | %K/%D periods + smoothing configuration | Unresolved / House Pin | Configuration audit against TradingView / source code | Explicit source verbalization or documented house default disclaimer | Reject strategy backtest until parameters are verified or isolated via sweep | Quant/Backtest Lead | 24h
AC-03 | Close-vs-EMA filter condition | House / Pin Close | Strategy execution logs and Pine Script check | Exact adherence to house-defined close rule relative to 200 EMA | Halt deployment; refactor code to isolate house assumption | Strategy Engineer | 12h
AC-04 | Entry rule (cross back inside 80/20, NOT K/D cross) | Source-Visual / Logic | Backtest execution logs on 30m chart | 100% rule compliance isolating 80/20 re-entry from K/D cross | Flag logic mismatch; enforce strict 80/20 re-entry rule | Execution Lead | 24h
AC-05 | %K-line cross condition | House Pin | Strategy source code review | Clear documentation distinguishing house rule from source-visual entry | Require formal override documentation or remove rule | Strategy Engineer | 12h
AC-06 | Close-only + next-bar-open execution | House Pin | Execution simulation logs | Verification that orders execute on next-bar open following close condition | Correct execution timing model to eliminate lookahead bias | Quant Developer | 12h
AC-07 | Swing stop / 2x TP calculation (5-bar wick fractal) | House Pin | Backtest trade log audit | Consistent application of 5-bar fractal high/low for stop and 2x TP | Re-run backtest engine with audited fractal definition | Backtest Lead | 24h
AC-08 | 30m Timeframe | Source-Visual | Chart header inspection across video frames | 100% chart header validation | Flag as visual-only timeframe; confirm via author commentary audit | Data Analyst | 24h
AC-09 | Variant scope-out (trendline, MACD) | Explicitly Scoped Out | Scope compliance audit | Zero trades triggered using trendline or MACD variants | Remove any residual variant logic from core backtest script | Strategy Lead | 12h
AC-10 | One entry, no adds (averaging-down prohibition) | Core Rule Compliance | Position tracking logs | Zero multiple entries or position scaling per signal | Halt execution and flag risk violation if scaling occurs | Risk Manager | 12h
AC-11 | Diversity flag (Round 16 architecture match) | Architecture Comparison | Strategy correlation and logic diff against Round 16 winner | Documented architectural divergence or justification for oscillator swap | Block promotion to scoreboard if diversity threshold is breached | Research Director | 24h
3. Defect List

Unresolved Parameters (%K/%D periods + smoothing): Parameters are unstated in the source and rely on comments or TradingView defaults. Quoting TradingView 14/3/3 without source verbalization constitutes an unvalidated house pin.

House Pins Masquerading as Source: Close-vs-EMA condition, %K-line cross, close-only + next-bar-open execution, and the 5-bar wick fractal swing stop/TP are all house-defined logic rather than explicitly spoken source facts.

Diversity Architecture Overlap: The record notes that this strategy is materially the Round 16 winner's architecture with only the oscillator swapped. This raises a diversity flag requiring formal architectural review to prevent redundant strategy crowding.

Provisional Status Limitations: Because this gate is performed on a condensed brief (v1), source-visual items (80/20 levels, 30m timeframe) and implicit house assumptions cannot be cross-examined against full transcript timestamps or primary source video files.

4. Verdict & Full-Text Re-Gate Requirements

Verdict: REVISE (PROVISIONAL)

What a full-text re-gate must still check:

Complete transcript audit of video vLbLZWi_Ypc to verify whether %K/%D periods or oscillator settings were mentioned off-hand or in audio.

Frame-by-frame verification of chart headers and indicator settings dialogs in the raw source video.

Full code-level review of the house-pin implementations (fractal swing logic, next-bar-open execution timing) to ensure zero repainting or lookahead bias.

Quantitative correlation analysis against the Round 16 winner to resolve the diversity architecture conflict.
GATE-END
