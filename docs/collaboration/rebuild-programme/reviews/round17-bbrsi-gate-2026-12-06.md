# GATE — Round 17 #2 BB+RSI Mean Reversion research v1 (Gemini, 2-browser window tab t2, round 3)
Filed: 2026-12-06 ~04:31 IST (main chat, from the lane handoff text). Verdict: REVISE — PROVISIONAL (condensed brief, not a full-text verification). 17 defects: no verbatim transcript recovered (DEFECT-01); SOURCE pins rest on AI-summary notes, not verified frames (DEFECT-02–04); 8 HOUSE pins unfenced (DEFECT-05–12: BB SMA/Close, RSI Wilder's RMA/Close, 1H timeframe, close-only/next-bar-open, middle-band TP, 2x ATR(14) stop, squeeze filter, one-entry/no-adds); divergence scope-out unjustified (DEFECT-13); variants scope-out unjustified (DEFECT-14); missing pin-to-timestamp/frame-crop mapping (DEFECT-15); 'pretty high success rate' excerpt must be quarantined as UNPROVEN_CLAIM (DEFECT-16); classification/tier/sizing assigned by the gate (research_only / P1_UNIVERSE / M 3–6h) (DEFECT-17). A full-text re-gate checklist is included in the verdict. Conversation: https://gemini.google.com/app/84c549b2751e4f24

GATE-BEGIN

VERDICT: REVISE — PROVISIONAL

Provisional Basis: This verdict is issued against a condensed brief of Round 17 #2 BB+RSI Mean Reversion research v1 (TradingLab, video pCmJ8wsAS_w, filed 2026-12-06, 20,991 bytes). This is a PROVISIONAL gate on a condensed record, not a full-text verification of the complete 20,991-byte record, video transcript, or underlying frames.

Status Basis: The record is labelled "RESEARCH v1 PINNED, WITH SOURCE GAPS" and correctly disclaims profitability, but the core SOURCE pins rest on indexed timestamped notes (Glasp preview + Video Highlight AI summaries) that are flagged potentially inaccurate, without a recovered verbatim transcript or independently verified frames. Combined with the extensive HOUSE-pin scaffolding (including timeframe, execution timing, TP, stop, and squeeze filter), the record cannot pass to CONFIRMED until source verification is completed and HOUSE pins are formally fenced.

1. CLASSIFICATION, TIER, AND SIZING
Governance Attribute | Assigned Value | Rationale
task_class | research_only | The objective is to extract, pin, and formalize trading rules from an external video source (pCmJ8wsAS_w) for candidate evaluation, without deploying a live service, executing code, or modifying production systems. Underlying source artifact is a video_asset, governed under a research_only extraction workflow.
tier | P1_UNIVERSE | Candidate strategy intake for the research universe. Cannot be assigned P0_SCOREBOARD until parameters are source-verified, defects resolved, and independent backtest verification exists.
sizing | M (3-6h) | Requires full-video frame-by-frame audit, transcript recovery and verification across all named GAP ranges, and reconciliation of AI-summary notes against primary source frames.
2. DEFECT LIST

Every defect identified in the condensed record is cataloged below across unresolved pins, house-vs-source contamination, missing proof routes, and classification/sizing gaps:

[DEFECT-01 | UNRESOLVED PIN — Full Verbatim Transcript Not Recovered]:
Issue: The lane could NOT recover a full verbatim transcript — only one short excerpt ("pretty high success rate if you use it correctly") is available, and all other timestamp ranges are named GAPs.
Impact: The entire rule set lacks verbatim spoken evidence; no SOURCE pin can be independently audited from the primary spoken record.

[DEFECT-02 | SOURCE EVIDENCE RELIABILITY — AI-Summary Notes Not Independently Verified]:
Issue: SOURCE entries rest on indexed timestamped notes (Glasp preview + Video Highlight AI summaries), flagged potentially inaccurate, NOT independently verified frames.
Impact: AI-generated summaries may hallucinate, paraphrase, or misattribute indicator settings (e.g., BB 30 vs. 20, RSI 13 vs. 14, threshold values), introducing systemic risk into every SOURCE pin.

[DEFECT-03 | UNRESOLVED PIN — Bollinger Band Parameters (30, Std Dev 2) Require Frame Verification]:
Issue: BB 30, std dev 2 (00:33-01:08) is sourced from AI-summary notes, not from a verified chart header or indicator settings dialog.
Impact: Without frame crop verification, the BB length and deviation could be misread (e.g., 30 vs. 20 period), invalidating the strategy's core indicator.

[DEFECT-04 | UNRESOLVED PIN — RSI Parameters & Entry Thresholds (13, 70/30, Long <25 / Short >75) Require Frame Verification]:
Issue: RSI 13, refs 70/30, and entry thresholds long RSI below 25 / short above 75 (01:08-01:41, 03:17-03:52) are sourced from AI-summary notes, not from verified indicator legend crops or spoken transcript.
Impact: The asymmetric entry thresholds (25/75 vs. 30/70 reference lines) are the most distinctive rule in the strategy; if the AI summary misread them, the entire entry logic is wrong.

[DEFECT-05 | HOUSE PIN — BB Basis SMA & Price Close (Unverified)]:
Issue: BB basis SMA and price Close are HOUSE pins, not SOURCE-verified. TradingView defaults to SMA/Close, but the source video may use EMA or another price source.
Impact: House assumption masquerading as source if not explicitly labelled; backtest results will diverge from source if the basis differs.

[DEFECT-06 | HOUSE PIN — RSI Wilder's RMA & Close (Unverified)]:
Issue: RSI Wilder's RMA smoothing and Close price are HOUSE pins, not SOURCE-verified.
Impact: RSI values differ materially between Wilder's RMA and SMA smoothing; house choice must be explicitly fenced as an assumption.

[DEFECT-07 | HOUSE PIN — Timeframe 1H Not Established]:
Issue: Timeframe 1H is a HOUSE pin; the video timeframe is NOT established.
Impact: Timeframe is a first-order strategy parameter; an unverified 1H assumption makes all backtest results non-replicable against the source.

[DEFECT-08 | HOUSE PIN — Close-Only + Next-Bar-Open Execution (Repainting Consequence)]:
Issue: Close-only + next-bar-open execution is a HOUSE pin, not SOURCE-verified. If the source executes intrabar, the house rule changes signal timing and fill prices.
Impact: Execution timing must be explicitly fenced; otherwise, lookahead bias or repainting risk is introduced.

[DEFECT-09 | HOUSE PIN — TP = Middle Bollinger Band (Unverified)]:
Issue: TP = middle Bollinger Band is a HOUSE pin, not SOURCE-verified.
Impact: Take-profit is a core exit rule; a house TP converts the strategy from a source strategy to a house hybrid if not explicitly labelled.

[DEFECT-10 | HOUSE PIN — Stop = 2x ATR(14) (Unverified)]:
Issue: Stop = 2x ATR(14) is a HOUSE pin, not SOURCE-verified.
Impact: Stop-loss is a core risk rule; a house stop with an unverified ATR period (14) and multiplier (2x) introduces two additional unverified parameters.

[DEFECT-11 | HOUSE PIN — Squeeze Filter = BB Width ≤ Trailing 120-Bar 20th Percentile (Unverified)]:
Issue: Squeeze filter (BB width at/below trailing 120-bar 20th percentile) is a HOUSE pin, not SOURCE-verified.
Impact: The squeeze filter adds three unverified parameters (120-bar lookback, 20th percentile, BB width definition); if the source uses a different squeeze definition, the filter is entirely house-constructed.

[DEFECT-12 | HOUSE PIN — One Entry, No Adds, No Pyramiding (Unverified)]:
Issue: One entry, no adds, no pyramiding is a HOUSE pin, not SOURCE-verified.
Impact: Position-sizing rules must be explicitly fenced; otherwise, backtest position sizing may diverge from source intent.

[DEFECT-13 | DIVERGENCE SCOPED OUT — Bullish Divergence (05:39-06:40) Lacks Pivot/Confirmation Spec]:
Issue: Divergence (bullish, 05:39-06:40) is scoped OUT of the mechanical core with no pivot/confirmation spec.
Impact: If divergence is a material part of the source strategy, scoping it out without a pivot/confirmation specification leaves the core incomplete; if it is not material, the scope-out must be justified with source evidence.

[DEFECT-14 | VARIANTS SCOPED OUT — Bollinger-Only, MACD, Alternative Periods/Timeframes]:
Issue: Variants (Bollinger-only, MACD, alternative periods/timeframes) are scoped out without source evidence that they were explicitly excluded by the presenter.
Impact: Scope-outs must be justified; otherwise, they may hide alternative rules that are part of the source strategy.

[DEFECT-15 | MISSING PROOF ROUTES & PIN MAPPING GRANULARITY]:
Issue: Only one verbatim excerpt ("pretty high success rate if you use it correctly") is cited in the condensed record. Exact timestamps/frame crop IDs for the SOURCE pins (BB 30/2, RSI 13, 70/30 refs, 25/75 thresholds) and HOUSE pins are omitted from the condensed brief.
Impact: Live proof routes cannot be independently audited until individual pin-to-timestamp mappings are surfaced with frame crops.

[DEFECT-16 | UNSUBSTANTIATED CLAIM — "Pretty High Success Rate" Excerpt]:
Issue: The single recovered excerpt ("pretty high success rate if you use it correctly") is a qualitative, unquantified claim with no sample size, timeframe, asset class, or test window.
Impact: Must be quarantined strictly as an unproven marketing claim and excluded from acceptance thresholds or baseline performance expectations.

[DEFECT-17 | MISSING METADATA — Explicit Classification, Tier, and Sizing]:
Issue: The condensed record does not explicitly declare task_class, tier, or sizing. Under the Governing Standard, this intake must be classified as research_only (with video_asset source artifact dependency), assigned P1_UNIVERSE (candidate strategy extraction prior to P0_SCOREBOARD promotion), and sized at M (3-6h) to cover full-video frame audit, transcript recovery, and rule formalization.

3. ACCEPTANCE CRITERIA TABLE
ID | Statement | Evidence Type | Live Proof Route | Pass Threshold | Failure Action | Owner | Re-Probe Window
AC-01 | Full verbatim transcript must be recovered and verified against the video pCmJ8wsAS_w for all named GAP ranges, with every timestamped rule pinned to a verbatim spoken line or on-screen frame. | Transcript & Frame Audit | Video pCmJ8wsAS_w full transcript + frame crops for all GAP ranges | 100% of GAP ranges resolved with verbatim transcript or frame evidence | Hold strategy in REVISE; re-attempt transcript recovery via alternate sources (YouTube captions, Whisper, manual transcription) | Strategy Researcher | Within 48h of REVISE issuance
AC-02 | Bollinger Band parameters (30, std dev 2) must be verified from a frame crop of the chart header or indicator settings dialog (00:33-01:08), not from AI-summary notes alone. | Frame Crop | Video pCmJ8wsAS_w segment 00:33-01:08 chart header / indicator settings | 100% parameter match to on-screen legend (BB 30, Std Dev 2) with crop ID cited | Reject AI-summary-only parameter; re-crop indicator settings window in source video | Strategy Researcher | Within 48h of REVISE issuance
AC-03 | RSI parameters (13, refs 70/30) and entry thresholds (long RSI below 25 / short above 75) must be verified from frame crops of the RSI indicator legend and entry example charts (01:08-01:41, 03:17-03:52). | Frame Crop + Transcript Audit | Video pCmJ8wsAS_w segments 01:08-01:41 and 03:17-03:52 | RSI 13, refs 70/30, and 25/75 entry thresholds confirmed by chart visual with zero ambiguity | Hold in REVISE; re-inspect RSI legend and entry candle placement frames | Strategy Researcher | Within 48h of REVISE issuance
AC-04 | All HOUSE pins (BB SMA/Close, RSI Wilder's RMA/Close, 1H timeframe, close-only/next-bar-open, middle-band TP, 2x ATR(14) stop, squeeze filter, one-entry/no-adds) must be explicitly labelled HOUSE_PIN in the record with a fidelity-cost rating and fenced from source rules. | Pin Provenance Tag + Fidelity Cost Rationale | Strategy spec pin table showing provenance=HOUSE_PIN, fidelity_cost rating, and mathematical/behavioral justification for each HOUSE pin | 100% of HOUSE pins tagged HOUSE_PIN with explicit fidelity cost; zero HOUSE pins presented as SOURCE | Fail gate if any HOUSE pin is labelled SOURCE or omitted from house-pin manifest | Strategy Researcher | Within 48h of REVISE issuance
AC-05 | Timeframe (1H) must be verified from a chart header frame or explicitly flagged as HOUSE_PIN with a re-probe plan to establish the video timeframe. | Frame Crop / House Pin Tag | Video pCmJ8wsAS_w chart header inspection across video frames | Timeframe confirmed by chart header (1H) or explicitly flagged HOUSE_PIN with re-probe window | Hold in REVISE; inspect chart headers across multiple frames | Strategy Researcher | Within 48h of REVISE issuance
AC-06 | Divergence (bullish, 05:39-06:40) scope-out must be justified with source evidence or a pivot/confirmation spec must be added to the mechanical core. | Scope Justification / Rule Spec | Video pCmJ8wsAS_w segment 05:39-06:40 transcript + chart frames | Explicit source evidence that divergence is optional/illustrative, or a complete pivot/confirmation spec for divergence entries | Fail scope review; re-audit 05:39-06:40 segment for divergence rules | Strategy Researcher | Within 48h of REVISE issuance
AC-07 | Variants (Bollinger-only, MACD, alternative periods/timeframes) scope-outs must be justified with source evidence that the presenter explicitly excluded them. | Scope Justification | Video pCmJ8wsAS_w full transcript + variant segments | Explicit source evidence of variant exclusion, or variants reinstated as candidate rules | Fail scope review; re-audit full video for variant rules | Strategy Researcher | Within 48h of REVISE issuance
AC-08 | The "pretty high success rate" excerpt must be quarantined as an unverified marketing claim and excluded from strategy validation criteria. | Metadata & Claim Audit | Video pCmJ8wsAS_w title metadata vs. full transcript backtest/results disclosure check | Claim explicitly labeled UNPROVEN_CLAIM in record; 0 reliance on "pretty high success rate" in pass/fail thresholds | Reject record if the excerpt is cited as factual baseline or expected performance | Gate Reviewer | Immediate upon re-gate submission
AC-09 | The record's "RESEARCH v1 PINNED, WITH SOURCE GAPS" label and "not evidence of profitability" disclaimer must be preserved in all downstream uses until source gaps are closed. | Label & Disclaimer Audit | Strategy record header + downstream backtest reports | Label and disclaimer present verbatim in record and all derived artifacts; zero profitability claims | Block promotion to P0_SCOREBOARD if label/disclaimer is dropped | Gate Reviewer | Continuous until CONFIRMED
4. FULL-TEXT RE-GATE CHECKLIST (REQUIRED FOR PROVISIONAL CLEARANCE)

Because this gate was executed on a condensed brief, a full-text re-gate must inspect and verify the following items before changing status from PROVISIONAL / REVISE:

Complete Pin-by-Pin Audit: Verify every individual pin against verbatim transcript lines and exact MM:SS timestamps to ensure no rule nuances were dropped during condensation.

Transcript Recovery: Recover the full verbatim transcript of video pCmJ8wsAS_w via YouTube captions, Whisper transcription, or manual transcription, and resolve every named GAP range.

Frame-by-Frame Chart Inspection: Inspect chart headers, indicator legends, and entry example frames to verify BB 30/2, RSI 13, 70/30 refs, and 25/75 entry thresholds against primary source frames, not AI summaries.

HOUSE Pin Fencing: Verify that every HOUSE pin (BB SMA/Close, RSI Wilder's RMA/Close, 1H timeframe, close-only/next-bar-open, middle-band TP, 2x ATR(14) stop, squeeze filter, one-entry/no-adds) is explicitly labelled HOUSE_PIN with a fidelity-cost rating in the full 20,991-byte record.

Divergence & Variant Audit: Inspect the full transcript and chart trade-box graphics for divergence rules (05:39-06:40) and variant rules (Bollinger-only, MACD, alternative periods/timeframes) omitted from the condensed brief.

Backtest / Results Segment Check: Determine whether the video includes any end-of-video backtest table/spreadsheet substantiating the "pretty high success rate" excerpt (including asset, timeframe, sample size, and date range) or if the claim is pure qualitative marketing.

Instrument, Timeframe, and Session Scope: Check the full text for any stated market constraints (e.g., Forex, Crypto, Equities; 5m/15m/1H/Daily timeframe; session filters) not surfaced in the condensed summary.
GATE-END
