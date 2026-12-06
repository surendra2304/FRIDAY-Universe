# GATE — Round 15 #2 ADX + DMI + OBV research v1 (Gemini, 2-browser window tab t3)
Filed: 2026-12-06 ~03:59 IST (main chat, from the lane handoff text). Verdict: PROVISIONAL REVISE — v2 required, with BLOCKED_SOURCE-CONFIRMED escalation path. Conversation: https://gemini.google.com/app/0e0838cc47b30e60

GATE-BEGIN

GATE VERDICT

PROVISIONAL REVISE (with BLOCKED_SOURCE-CONFIRMED escalation path for complete source-strategy execution)

Provisional Status: This verdict is PROVISIONAL because it is issued against a condensed brief (pins P01–P33 summarized) rather than the full verbatim research artifact.

Why REVISE over BLOCKED_SOURCE-CONFIRMED at this stage: While the condensed record establishes that the source omits explicit stop-loss and exit rules (meaning the strategy cannot be recovered or gated as a complete end-to-end source strategy), the cross-check identified unexhausted primary/secondary surfaces (search-term synonyms, video chapters, pinned comments, creator replies, community posts, description links, on-screen trade-example annotations, blog images/tables/comments, and implied-exit analysis). Until those unchecked surfaces are verified and the unexpanded P01–P33 pins are audited in full text, declaring BLOCKED_SOURCE-CONFIRMED is premature; v1 fails the cross-check and requires a v2 revision before either confirming the partial-source boundary or formally locking BLOCKED_SOURCE-CONFIRMED for complete-strategy implementation.

1. CLASSIFICATION, TIER & SIZING

task_class: research_only

Reason: The artifact is a pre-implementation source extraction and verification brief (pins P01–P33) with no live service deployment, CI pipeline mutation, or production ops changes.

tier: P1_UNIVERSE

Reason: Strategy candidate research expands and qualifies the candidate universe prior to scoreboard (P0_SCOREBOARD), and exceeds pure repo/doc maintenance (P2_HYGIENE).

sizing: M (3–6h)

Reason: Executing v2 requires re-auditing the 10:26 video frame-by-frame for on-screen trade annotations, [and] P01–P33 [pins] to explicit proof routes, and drafting the revised gate record.

2. ACCEPTANCE-CRITERIA TABLE (8-FIELD GOVERNING STANDARD)
(Note: LMDX Law 7 applied in body/table text—comparison operators written in words rather than bare < or > symbols.)
ID | Statement | Evidence Type | Live Proof Route | Pass Threshold | Failure Action | Owner | Re-Probe Window
AC-01 | ADX/DMI/OBV Entry Rules Completeness: Exact entry conditions, indicator period settings, thresholds, [and crossover/confirmation rules] | Primary Source Quote + Pin Map | Verbatim transcript timestamps (0:00–10:26) + thesecretmindset.com/adx/ section anchors mapped to explicit pin IDs (P01–P33). | 100% of entry parameters (periods, crossover direction, OBV confirmation rule, candle close vs. intrabar) [verified] | Reject entry specification; flag missing parameter pin; return to research_only for v2 extraction. | Strategy Researcher | 24h (v2 draft)
AC-02 | Missing Source Stop-Loss Verification: Exhaustive audit confirms whether the source provides any explicit stop-loss rule | Negative-Search Audit Log + Full Surface Check | Transcript (0:00–10:26), video description, on-screen chart overlays, and thesecretmindset.com/adx/ text/images audited with full synonym set (stop, SL, invalidation, swing low/high, ATR, protect, cut, lose). | Zero source stop-loss rules found across all surfaces, explicitly documented with negative-search query log | If a stop rule is discovered in unchecked surfaces, re-pin and revise verdict; if confirmed absent, [escalate to BLOCKED_SOURCE-CONFIRMED for complete-strategy recovery] | Strategy Researcher | 24h (v2 draft)
AC-03 | Missing Source Exit Rule Verification: Exhaustive audit confirms whether the source defines any explicit exit rule | Negative-Search Audit Log + Chart Walkthrough Audit | Transcript (0:00–10:26), on-screen trade examples, and thesecretmindset.com/adx/ audited with full synonym set (exit, close, take profit, TP, target, trail, reverse, sell, cover). | Zero source exit rules found across all surfaces; explicit finding recorded that source strategy is [incomplete as a complete trade lifecycle] | If an exit rule is found in annotations/comments, extract and re-gate; otherwise block any source-labeled implementation requiring complete trade lifecycle. | Strategy Researcher | 24h (v2 draft)
AC-04 | 2:1 / 3:1 Risk-Reward Quote Classification: The 9:25–9:34 statement ("I personally go for a 2:1 or a 3:1 risk reward ratio") is pinned strictly as non-binding personal preference, not a source strategy rule. | Verbatim Timestamped Quote + Classification Tag | Video 4rn1vw3kGuU at 9:25–9:34 verbatim transcript + surrounding 30-second context (9:00–10:00). | Tagged PREFERENCE_NON_RULE; excluded from source rule set; never converted into a mandatory 2R or 3R exit rule under a [source] label. | Fail gate if 2:1 or 3:1 is encoded as a source exit rule; strip from source spec and reclassify as house assumption if used. | Gate Reviewer | Immediate (v2 gate)
AC-05 | Blog's 3 Stop Rules Quarantine: The 3 stop-loss rules appearing on thesecretmindset.com/adx/ are verified as belonging to other strategies on that page and are strictly quarantined from the ADX+DMI+OBV strategy | Structural DOM / Section Isolation Proof | thesecretmindset.com/adx/ headings, section boundaries, and surrounding copy for each of the 3 stop rules mapped to their actual [strategy sections] | All 3 blog stop rules mapped to non-ADX+DMI+OBV sections with URL/section proof; zero imported into [the ADX+DMI+OBV spec] | Reject artifact for cross-strategy contamination; delete imported stop rules and re-audit all blog [sections] | Strategy Researcher | 24h (v2 draft)
AC-06 | HP-EXIT-1 (Opposite DMI Cross) Segregation: HP-EXIT-1 is explicitly labeled HOUSE_PIN with LOW fidelity cost documented and zero attribution to the source creator. | Pin Provenance Tag + Fidelity Cost Rationale | Strategy spec pin table showing provenance=HOUSE_PIN, fidelity_cost=LOW, and mathematical/behavioral justification. | Tagged HOUSE_PIN; excluded from any source-only backtest; if adopted, entire strategy variant relabeled HOUSE_HYBRID. | Fail gate if labeled source or omitted from house-pin manifest. | Strategy Researcher | 24h (v2 draft)
AC-07 | HP-EXIT-2 (OBV/SMA Flip) Segregation: HP-EXIT-2 is explicitly labeled HOUSE_PIN with MODERATE/MEDIUM fidelity cost (introducing unverified SMA period parameter) documented and zero source attribution. | Pin Provenance Tag + Parameter Sensitivity Note | Strategy spec pin table showing provenance=HOUSE_PIN, fidelity_cost=MEDIUM (or explicit tier), and SMA parameter disclosure. | Tagged HOUSE_PIN; extra SMA degree of freedom explicitly flagged; strategy relabeled HOUSE_HYBRID if adopted. | Fail gate if SMA parameter is passed off as source-derived or fidelity cost is omitted. | Strategy Researcher | 24h (v2 draft)
AC-08 | HP-EXIT-3 (Fixed 2R + House Stop) Segregation: HP-EXIT-3 is explicitly labeled HOUSE_PIN with HIGH fidelity cost documented (compounding an unpinned house stop with a preference-derived target). | Pin Provenance Tag + Double-Invention Disclosure | Strategy spec pin table showing provenance=HOUSE_PIN, fidelity_cost=HIGH, and explicit note that 2R depends on an invented house stop. | Tagged HOUSE_PIN with HIGH fidelity cost; barred from source validation; relabels strategy as HOUSE_HYBRID if adopted. | Fail gate if HP-EXIT-3 cites 9:25–9:34 as source justification for 2R. | Gate Reviewer | Immediate (v2 gate)
AC-09 | HP-EXIT-4 (ADX Less Than 20/25) Segregation: HP-EXIT-4 is explicitly labeled HOUSE_PIN with fidelity cost documented (threshold ambiguity between 20 and 25 + non-source trend-exhaustion exit) | Pin Provenance Tag + Threshold Ambiguity Note | Strategy spec pin table showing provenance=HOUSE_PIN, explicit fidelity cost rating, and separation from entry ADX threshold. | Tagged HOUSE_PIN; threshold choice (20 vs 25) explicitly marked as house-chosen; strategy relabeled HOUSE_HYBRID if adopted. | Fail gate if ADX exit threshold is conflated with source entry threshold or missing explicit fidelity [cost rating]. | Strategy Researcher | 24h (v2 draft)
AC-10 | Cross-Check Gap 1 — Search-Term Synonyms: Transcript and blog text are re-queried using expanded trade-management synonym set | Search Query & Hit Log | Documented query log over full transcript (0:00–10:26) and blog text for: stop, SL, target, TP, take profit, close, exit, invalidat*, trail*, breakeven, BE, risk, reward, protect, cut, reverse, flip, loss, manage. | 100% of synonym terms executed against both sources with hit counts and timestamp/line citations logged | Reject v1; require v2 synonym search table before gate sign-off. | Strategy Researcher | 24h (v2 draft)
AC-11 | Cross-Check Gap 2 — Video Metadata & Community Surfaces: Video chapters, pinned comment, creator replies, community post, description links [audited] | Metadata & Social Surface Audit Log | Direct inspection log of YouTube watch page 4rn1vw3kGuU: chapter list, pinned comment, creator-badged comment replies, linked community post (if any), and [description links] | Every surface explicitly marked CHECKED_WITH_FINDINGS (with verbatim quotes) or CHECKED_EMPTY / NOT_PRESENT with capture timestamp. | Reject v1; block confirmation until all 5 YouTube secondary surfaces are logged. | Strategy Researcher | 24h (v2 draft)
AC-12 | Cross-Check Gap 3 — On-Screen Trade-Example Annotations: All chart walkthroughs and visual trade examples in 4rn1vw3kGuU are inspected frame-by-frame for visual SL/TP boxes, lines, or text callouts. | Timestamped Visual Frame Log | Frame-by-frame inspection log of every chart example in 0:00–10:26 recording presence/absence of TradingView Long/Short Position tools, horizontal SL/TP lines, and text [callouts] | Every trade example timestamped with explicit visual inventory (entry marker, stop line, target line, or NONE_SHOWN). | Reject v1; visual chart boxes often carry implicit SL/TP levels omitted from spoken narration. | Strategy Researcher | 24h (v2 draft)
AC-13 | Cross-Check Gap 4 — Blog Images, Tables & Comments: Non-body elements on thesecretmindset.com/adx/ (embedded chart images, parameter tables, and blog comment section) are audited. | Blog Non-Prose Asset Audit Log | Inspection log of all <img> assets (alt text + visual content), <table> elements, and comment threads on thesecretmindset.com/adx/. | 100% of images, tables, and comments inventoried and checked for ADX+DMI+OBV stop/exit rules; non-ADX [rules excluded] | Reject v1; require full blog DOM/asset audit in v2. | Strategy Researcher | 24h (v2 draft)
AC-14 | Cross-Check Gap 5 — Implied-Exit Question Resolution: Explicit analytical ruling on whether the entry [signal implies an exit] | Analytical Ruling + Rule-Logic Proof | Dedicated IMPLIED_EXIT_ANALYSIS section evaluating whether an opposite entry signal or indicator cross is implied by the source text [and logic] | Explicit, falsifiable ruling stating whether implied exit exists in source text (NO_IMPLIED_EXIT_IN_SOURCE vs. exact textual basis), separating logical inference from source fact. | Reject v1; leave no ambiguity between "creator forgot exits" and "creator implies reversal exit." | Strategy Researcher | 24h (v2 draft)

3. DEFECT LIST & GOVERNANCE RULINGS

A. Unresolved Pins & Condensed-Record Omissions

DEF-01 (Unverified Pin Range P01–P33): The condensed record references pins P01–P33 as a lump range without listing individual pin IDs, verbatim source quotes, or timestamps/URL anchors [for each pin].

DEF-02 (Missing Fidelity Cost Ratings on HP-EXIT-2 and HP-EXIT-4): The condensed record assigns lowest fidelity cost to HP-EXIT-1 and HIGH cost to HP-EXIT-3, but omits explicit fidelity cost ratings and rationales for HP-EXIT-2 (OBV/SMA flip—introduces an arbitrary SMA period) and HP-EXIT-4 (ADX less than 20/25—introduces an arbitrary threshold choice between 20 and 25).

DEF-03 (Unresolved Source Completeness Status): The record notes the absence of source stop-loss and [exit rules, without formally locking the disposition pending v2 surface checks].

B. House Pins Masquerading as Source (Contamination & Attribution Risks)

DEF-04 (HP-EXIT-3 Laundering the 9:25–9:34 Preference Quote as Source): HP-EXIT-3 (fixed 2R + house stop) pairs an invented stop-loss with a 2R take-profit inspired by the creator's 9:25–9:34 offhand remark ("I personally go for a 2:1 or a 3:1 risk reward ratio"). Because 2R is mathematically undefined without a stop-loss distance, and the creator stated 2:1 or 3:1 purely as personal preference (9:25–9:34), treating HP-EXIT-3 as partially source-backed is a house pin masquerading as source. Both the stop and the 2R execution rule are 100% house-constructed.

DEF-05 (Blog's 3 Stop Rules Contamination Risk): thesecretmindset.com/adx/ contains 3 stop-loss rules belonging to other strategies on the page. Importing any of these into the [ADX+DMI+OBV strategy would be cross-strategy contamination].

DEF-06 (Governance Ruling on Adopting Any HP-EXIT Candidate): Adopting ANY of HP-EXIT-1, HP-EXIT-2, HP-EXIT-3, or HP-EXIT-4 immediately converts the strategy into a HOUSE / HOUSE_HYBRID strategy. It cannot be gated, backtested, or promoted under a source / pure-source provenance label. If a pure-source strategy is required by the pipeline, this candidate must be halted [and escalated to] BLOCKED_SOURCE-CONFIRMED once v2 confirms the gaps remain empty.

C. Missing Proof Routes

DEF-07 (No Proof Route for Entry Rules): No timestamps (0:00–10:26) or blog section headers are attached to the ADX, DMI, or OBV entry conditions in the condensed brief [to prove them].

DEF-08 (No Proof Route for Negative Searches): Asserting NO source stop-loss and NO source exit rule lacks an auditable proof route (exact search terms executed, case/regex variants, and surface coverage [not logged]).

DEF-09 (No Proof Route for Quarantined Blog Stop Rules): The brief states the blog's 3 stop rules belong [to other strategies, without section-level proof on] thesecretmindset.com/adx/.

DEF-10 (No Proof Route for Unchecked Secondary Surfaces): Zero proof routes exist for video chapters, [pinned comment, creator replies, community post, description links, on-screen annotations, and blog images/tables/comments].

D. Cross-Check Satisfaction Ruling (v1 vs. v2)

DEF-11 (v1 FAILS PASS-WITH-CORRECTIONS — v2 IS REQUIRED): The condensed v1 record does not satisfy the prior cross-check's PASS-WITH-CORRECTIONS conditions. All five cross-check gaps remain open and unexecuted in v1:
Gap 1: Search-term synonyms were missed (exact-term search only).
Gap 2: Video chapters, pinned comment, creator replies, community post, and description links were unchecked.
Gap 3: On-screen trade-example annotations in the video were unchecked (critical because YouTube trading [videos often show SL/TP visually]).
Gap 4: Blog images, tables, and comments on thesecretmindset.com/adx/ were unchecked.
Gap 5: The implied-exit question was left unaddressed.
Action: v2 is mandatory to close Gaps 1–5 and expand P01–P33 before final gate disposition.

4. FULL-TEXT RE-GATE CHECKLIST (REQUIRED TO LIFT PROVISIONAL STATUS)

Before issuing a final non-provisional CONFIRMED (for HOUSE_HYBRID / partial-source entry extraction) or BLOCKED_SOURCE-CONFIRMED (for complete source-strategy recovery), the full-text re-gate must inspect:

Complete Pin Ledger (P01–P33): Every individual pin ID, verbatim quote, timestamp (0:00–10:26), or URL section anchor, and explicit provenance tag (SOURCE_RULE, SOURCE_PREFERENCE, EXCLUDED_OTHER_STRATEGY, or HOUSE_PIN).

Entry Rule Completeness Audit: Verification that ADX period/threshold, +DI/-DI crossover mechanics, OBV [confirmation and candle-close rules are fully specified].

Full Synonym Search Matrix: Executed query log across full transcript and blog text covering all stop [and exit synonyms].

Visual Frame Audit of Video Trade Examples: Timestamped log of every chart walkthrough in 4rn1vw3kGuU verifying whether visual SL/TP zones, horizontal lines, or text callouts appear on-screen.

YouTube Secondary Surface Log: Verification records for video chapters, pinned comment, creator replies, [community post and description links].

Blog Non-Prose Asset Audit: Inspection records for all images, diagrams, tables, and user/author comments on thesecretmindset.com/adx/, plus exact section citations isolating the 3 stop rules belonging to other strategies.

Implied-Exit Ruling: Written resolution confirming whether the source text implies any exit mechanism [or not].

Final Provenance & Disposition Lock: If v2 finds no valid stop-loss or exit rules across Gaps 1–5: formally lock BLOCKED_SOURCE-CONFIRMED for complete source-strategy recovery, OR re-scope and gate explicitly as a HOUSE_HYBRID strategy if a single HOUSE_PIN exit (HP-EXIT-1 through HP-EXIT-4) and house stop-loss are formally adopted under house-strategy governance.
GATE-END
