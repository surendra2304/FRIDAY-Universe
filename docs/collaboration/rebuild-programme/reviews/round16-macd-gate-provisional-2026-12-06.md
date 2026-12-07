# PROVISIONAL GATE — Round 16 #2 MACD + 200 EMA research v1 (Gemini, 2-browser window tab t2, round 1)
Filed: 2026-12-06 ~03:59 IST (main chat, from the lane handoff text). RECOVERED 2026-12-06 ~05:06 IST from the main-chat transcript after the round-5 full-text gate overwrote this path — re-filed under a distinct name so both verdicts exist on disk. Verdict: REVISE (PROVISIONAL — condensed-brief gate). The full-text gate (round16-macd-gate-2026-12-06.md) supersedes it for the record's current state and corrects its exit/TP defect. Conversation: https://gemini.google.com/app/84c549b2751e4f24

GATE-BEGIN

VERDICT: REVISE — PROVISIONAL (CONDENSED BRIEF)

Status Basis: The filed record (Round 16 #2 full research v1: MACD + 200 EMA, TradingLab, video rf_EQvubKlk, pins P01–P27) cannot pass to execution (CONFIRMED) because critical strategy parameters remain unresolved, spoken audio contradicts on-screen indicator legends, and the exit/take-profit rule is completely absent. Furthermore, because this gate evaluates a condensed brief rather than the verbatim full-text transcript and complete frame-by-frame evidence log, this verdict is strictly PROVISIONAL and requires a full-text re-gate once defects are resolved.

1. DEFECT LIST

Every defect identified in the condensed record is cataloged below across unresolved pins, spoken-vs-legend conflicts, missing proof routes, and classification/sizing gaps:

[DEFECT-01 | UNRESOLVED PIN — 200-Period Filter Moving Average Type]:

Conflict: Chapter title labels the filter as 200 EMA, whereas spoken narration refers to a 200 day moving average (implying either SMA or daily timeframe vs. chart timeframe).

Impact: Moving average smoothing formula (Exponential vs. Simple) and timeframe anchor (chart-bar period vs. fixed daily period) are only partially resolved and non-executable without deterministic resolution.

[DEFECT-02 | UNRESOLVED PIN — 200-Period Filter Price Reference]:

Issue: The record states the comparison uses 'current price' without specifying whether price evaluation occurs at bar close (close), intrabar (high/low/last), or open, nor whether the entire candle body/wick must clear the 200-period line.

Impact: Introduces lookahead bias or intrabar repainting ambiguity in backtesting and live execution.

[DEFECT-03 | UNRESOLVED PIN — Long Stop-Loss Buffer]:

Issue: Long stop placement is anchored to 'below the 200 line' (SOURCE 4:56–5:03), but the exact offset/buffer (e.g., fixed pips/ticks, ATR multiple, swing-low offset, or exact 200 line - 1 tick) is UNRESOLVED.

Impact: Without a deterministic buffer, stop execution on exact touches of the 200-period line is undefined.

[DEFECT-04 | UNRESOLVED PIN — Short Stop-Loss Rule & Buffer]:

Issue: Short stop-loss placement is completely UNRESOLVED in the source record (marked inference only), lacking both an anchor (above the 200 line vs. recent swing high) and a buffer rule.

Impact: Asymmetry or unverified symmetry between long and short risk rules invalidates two-sided strategy replication.

[DEFECT-05 | MISSING SPECIFICATION — Exit / Take-Profit Rule]:

Issue: No take-profit target, risk-to-reward ratio, trailing stop, or signal-based exit condition is stated anywhere in the condensed record.

Impact: Trade lifecycle is incomplete; strategy cannot be simulated or audited without a defined exit mechanism.

[DEFECT-06 | SPOKEN-VS-LEGEND CONFLICT — MACD Construction]:

Conflict: On-screen indicator legend crop-verifies standard MACD 12/26/9 (12-period EMA, 26-period EMA, 9-period EMA signal), while presenter narration states '12 day MA / 26 day MA' (erroneously implying Simple Moving Averages locked to a daily timeframe).

Impact: Although the legend governs per standard, the spoken error must be explicitly logged as a superseded conflict in the research record so downstream implementers do not code daily SMAs.

[DEFECT-07 | UNSUBSTANTIATED CLAIM — '86% Win Rate' Title Claim]:

Issue: The video title claims an '86% Win Rate', which has zero backing metrics, sample size, timeframe, asset class, or test window in the condensed record.

Impact: Must be quarantined strictly as an unproven marketing claim and excluded from acceptance thresholds or baseline performance expectations.

[DEFECT-08 | MISSING PROOF ROUTES & PIN MAPPING GRANULARITY]:

Issue: Only one timestamp range (SOURCE 4:56-5:03 for long stop) is cited in the condensed record. Exact timestamps/frame crop IDs for pins P01–P27 (specifically the MACD legend crop, entry cross + zero-line filter demonstration, short entry example, and any exit/TP explanation) are omitted from the condensed brief.

Impact: Live proof routes cannot be independently audited until individual pin-to-timestamp mappings are surfaced.

[DEFECT-09 | MISSING METADATA — Explicit Classification, Tier, and Sizing]:

Issue: The condensed record does not explicitly declare task_class, tier, or sizing. Under the Governing Standard, this intake must be classified as research_only (with video_asset source artifact dependency), assigned P1_UNIVERSE (candidate strategy extraction prior to P0_SCOREBOARD promotion), and sized at M (3–6h) to cover full-video frame audit, conflict resolution, and rule formalization.

2. CLASSIFICATION, TIER, AND SIZING
Governance Attribute | Assigned Value | Rationale
task_class | research_only | The objective is extracting, verifying, and formalizing trading rules from an external video source (rf_EQvubKlk) prior to any live service deployment or CI code execution. (Note: Underlying source artifact is a video_asset, governed under research_only extraction workflow.)
tier | P1_UNIVERSE | Candidate strategy intake for the research universe. Cannot be assigned P0_SCOREBOARD until rules are deterministic, defects are resolved, and independent backtest verification exists.
sizing | M (3–6h) | Requires full-transcript verification across all 27 pins (P01–P27), frame-by-frame chart inspection for missing exit/TP and short-stop rules, and reconciliation of spoken-vs-legend discrepancies.
3. ACCEPTANCE CRITERIA TABLE
ID | Statement | Evidence Type | Live Proof Route | Pass Threshold | Failure Action | Owner | Re-Probe Window
AC-01 | MACD indicator parameters must follow the on-screen legend (12, 26, 9 standard EMA calculation on chart timeframe) and explicitly reject the presenter's spoken '12 day MA / 26 day MA' error. | Frame crop + transcript audit | Video rf_EQvubKlk indicator legend crop & audio transcript segment covering MACD setup (Pins P01–P27) | 100% parameter match to on-screen legend (12/26/9) with spoken conflict documented as superseded | Reject SMA/daily-locked implementation; re-crop indicator settings window in source video | Strategy Researcher | Within 24h of REVISE issuance
AC-02 | Entry signal triggers strictly on a MACD line / Signal line crossover filtered by zero-line location: Long requires crossover below the zero line; Short requires crossover above the zero line. | Annotated chart frame + rule spec | Video rf_EQvubKlk long and short entry example timestamps in full pin log | Both long (cross < 0) and short (cross > 0) conditions verified with zero ambiguity on bar-close evaluation | Hold strategy in REVISE; extract exact chart example frames showing cross vs. zero line | Strategy Researcher | Within 24h of REVISE issuance
AC-03 | Strategy specification must explicitly exclude histogram zero-cross/flip entries and MACD/signal zero-line crossover entries from triggering trades. | Negative test rule / code assertion | Strategy specification exclusion clause cross-checked against video rf_EQvubKlk entry demonstrations | 0 false triggers on histogram flips or zero-line crosses without a qualifying MACD/signal crossover | Fail logic review; add explicit boolean exclusion guards in strategy spec | Strategy Researcher | Within 24h of REVISE issuance
AC-04 | The 200-period trend filter type (EMA vs. SMA, chart-period vs. daily) and exact price reference (close vs. intrabar/wick) must be deterministically resolved. | Frame crop + chart overlay check | Video rf_EQvubKlk chapter title, 200-line legend label, and entry candle placement frames | Unambiguous MA formula, timeframe, and price-comparison point (close > 200 / close < 200) confirmed by chart visual | Block coding; inspect chart overlay curvature and legend text across multiple frames | Strategy Researcher | Within 24h of REVISE issuance
AC-05 | Long stop-loss placement (below the 200 line per SOURCE 4:56–5:03) must define a deterministic buffer/offset rule. | Timestamped video frame + spec | Video rf_EQvubKlk segment 4:56–5:03 and surrounding trade-setup frames | Exact stop anchor (200 line) plus explicit numeric/ATR/tick buffer rule verified against chart graphic | Hold in REVISE; re-inspect 4:56–5:03 graphic overlays or flag buffer as custom parameter | Strategy Researcher | Within 24h of REVISE issuance
AC-06 | Short stop-loss placement and buffer must be verified from direct video evidence rather than left as an unverified inference. | Timestamped video frame + spec | Video rf_EQvubKlk short-trade walkthrough frames in full pin log | Direct visual/spoken rule for short stop anchor and buffer documented, or explicitly flagged as SOURCE_OMITTED requiring controlled symmetry rule | Reject unverified inference; audit full video for any short-trade diagram | Strategy Researcher | Within 24h of REVISE issuance
AC-07 | Take-profit target and/or trade exit rule (fixed R:R, swing target, or indicator exit) must be extracted and fully specified. | Timestamped video frame + transcript | Video rf_EQvubKlk trade management / exit section across full transcript (Pins P01–P27) | Complete, deterministic exit/TP rule documented with timestamp citation, or confirmed absent (BLOCKED_SOURCE-CONFIRMED if video omits exits entirely) | Cannot promote past gate; re-audit full transcript and trade-example graphics for TP markers | Strategy Researcher | Within 24h of REVISE issuance
AC-08 | The '86% Win Rate' video title claim must be quarantined as an unverified marketing claim and excluded from strategy validation criteria. | Metadata & claim audit | Video rf_EQvubKlk title metadata vs. full transcript backtest/results disclosure check | Claim explicitly labeled UNPROVEN_CLAIM in record; 0 reliance on 86% figure in pass/fail thresholds | Reject record if 86% is cited as factual baseline or expected performance | Gate Reviewer | Immediate upon re-gate submission
4. FULL-TEXT RE-GATE CHECKLIST (REQUIRED FOR PROVISIONAL CLEARANCE)

Because this gate was executed on a condensed brief, a full-text re-gate must inspect and verify the following items before changing status from PROVISIONAL / REVISE:

Complete Pin-by-Pin Audit (P01–P27): Verify every individual pin against verbatim transcript lines and exact MM:SS timestamps to ensure no rule nuances were dropped during condensation.

Exit / Take-Profit & Risk-to-Reward Extraction: Inspect the full transcript and chart trade-box graphics (long/short position tools on TradingView) for Take-Profit levels, Risk:Reward ratios (e.g., 1:1.5, 1:2), or trailing exit rules omitted from the condensed brief.

Short-Side Walkthrough Verification: Check whether the video demonstrates a complete short trade setup (entry, stop-loss above 200 line, and TP) or only describes long setups verbally.

200-Period Filter Disambiguation: Inspect the top-left TradingView indicator legend across chart frames to verify whether the plotted line is EMA 200 or SMA 200, and inspect entry candles to verify if close above/below the line (or full candle clearance) is required.

Stop-Loss Buffer Inspection (4:56–5:03 and adjacent frames): Measure exact stop-loss placement relative to the 200 line on on-screen trade drawings to determine if a specific buffer (e.g., recent swing low/high vs. fixed offset below/above the 200 line) is shown visually.

Backtest / Results Segment Check: Determine whether the video includes any end-of-video backtest table/spreadsheet substantiating the '86% Win Rate' title claim (including asset, timeframe, sample size, and date range) or if the claim is pure clickbait.

Instrument, Timeframe, and Session Scope: Check the full text for any stated market constraints (e.g., Forex, Crypto, Equities; 5m/15m/1H/Daily timeframe; session filters) not surfaced in the condensed summary.

GATE-END