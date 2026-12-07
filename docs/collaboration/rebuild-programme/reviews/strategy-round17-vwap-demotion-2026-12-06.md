# DEMOTION RECORD — Round 17 #2 VWAP Confluence (ChatGPT, 2-browser window tab t5, round 4)
Filed: 2026-12-06 ~05:47 IST (main chat, from the lane handoff text). Disposition: DEMOTED — REMOVED FROM THE CANDIDATE POOL. All five defects verified 5/5 from the indexed listing/description, Glasp excerpt and LilysAI indexed notes (raw YouTube player and video frames NOT inspected — transcript/indexed-notes based): D-01 no coded key-level rule; D-02 no deterministic take-profit rule (target discussion exists at 03:14/04:21/06:11/07:17/07:51 but no executable target-selection/exit rule); D-03 discretionary entry (multiple alternatives, no single mechanical trigger); D-04 session anchor undefined for 24/7 crypto; D-05 volume source unpinned. Revised Round 17 ranking: 1 Stochastic, 2 BB+RSI, 3 VWAP DEMOTED (rank 3 shown for traceability only). Reactivation prohibited unless a future source supplies all five missing specifications. Gemini review of this demotion owed (round 7, tab t5).

DEMOTION-BEGIN

Round 17 #2 — VWAP Confluence
Formal candidate demotion record
Record date: 2026-12-06
Candidate: Round 17 #2 VWAP Confluence
Creator: Tom Crown
Video ID: SeqVUNanFeY
Original video title: Master VWAP Trading Strategy In Under 10 Minutes
Published: 2024-07-24
Research scope: Demo-only strategy research. No live-money deployment and no profit claims.
DEMOTED — REMOVED FROM THE CANDIDATE POOL

1. Source verification and access record
Materials checked:
1. YouTube indexed listing and description: the indexed listing identifies the exact video ID, title, creator and publication date. Its description names crypto trading venues, but does not specify which exchange or volume feed the VWAP calculation uses.
2. Glasp indexed transcript page: the page is explicitly associated with SeqVUNanFeY and confirms the video title, Tom Crown attribution and publication date. It provides a transcript excerpt.
3. LilysAI indexed notes and timestamped script: the indexed page provides a line-by-line script covering the video's VWAP explanation, key-level selection, entry examples, session VWAP and target discussion.
Materials not verified:
- The raw YouTube player page could not be opened directly during this check.
- The vidIQ transcript request was attempted, but the connected account had a zero-credit balance. No transcript was obtained through vidIQ.
- Video frames and chart settings were not independently inspected. The findings below are therefore transcript/indexed-notes based, not direct frame inspection.
- The FRIDAY x Claude x ChatGPT connector's available actions did not expose a video-transcript retrieval route. ~/workspace was not accessed.
Evidence standard: a defect is treated as verified where the indexed script either explicitly describes a discretionary process, or where a searched term / rule is absent from the accessible indexed material and no coded definition is supplied.

2. Five-defect verification
D-01 — No coded key-level definition — VERIFIED
The presenter delegates the identification of the supporting or resisting level to the trader:
- 02:55: instructs the viewer to identify a support level.
- 02:59: illustrates this with an old resistance level that has broken and may act as support.
- 03:06: describes VWAP lining up with the selected key level.
- 03:47–03:52: instructs the viewer to identify resistance and look for additional confluence, including a Fibonacci level.
- 05:41–05:53: uses a visually identified series of swing lows, Fibonacci alignment and nearby session VWAP as the example's point of interest.
These are examples and instructions to identify chart levels. They do not define a reproducible key-level rule — no parameters, no confirmation rule, no selection algorithm. Finding: a coder cannot determine which key level qualifies from the supplied source rules alone. Selecting a level requires human judgment or invented logic. Disposition: FAILED — NO CODED KEY-LEVEL RULE.
D-02 — No deterministic take-profit rule — VERIFIED WITH PRECISION
The presenter does mention where a trader might target:
- 03:14: target resistance levels above a long entry.
- 04:21: target lower support levels for a short.
- 06:11: target resistance levels above a bullish setup.
- 07:17: target lower levels for a bearish setup.
- 07:51: target downward after a short entry.
Consequently, it would be inaccurate to say the video never discusses targets. The defect is that the video does not define how to calculate or select the target level, which target to use when several levels exist, or what exit condition closes the trade. Finding: there is target discussion, but no complete, codeable take-profit rule. Because D-01 leaves the level undefined, the target is doubly unpinned. Disposition: FAILED — NO DETERMINISTIC TP RULE.
D-03 — Discretionary entry, with no single mechanical trigger — VERIFIED
The script presents multiple alternative entry decisions rather than one universal entry predicate:
- 04:00: offers either an immediate sell order at the identified area or waiting for a candlestick pattern.
- 04:21: describes entering at candle close after that example's price action.
- 05:58–06:04: describes waiting for a pattern, identifies a bullish hammer, and gives the choice to enter as it forms or after confirmation.
- 07:01–07:17: treats a lower low as a sign that bearish momentum has returned, then describes entry on a retest of the level.
The examples involve different discretionary choices: immediate entry, pattern confirmation, hammer entry, retest entry. Finding: implementing one of these alternatives as the strategy's universal entry condition would require the implementer to invent the choice. Disposition: FAILED — NO SINGLE MECHANICAL ENTRY TRIGGER.
D-04 — Session anchor is not defined for continuous 24/7 crypto — VERIFIED AS AN UNRESOLVED CRYPTO-SPECIFICATION DEFECT
The source explicitly relies on session anchoring:
- 01:14: describes VWAP as an intraday indicator that resets with each new trading session.
- 04:38–04:50: introduces the anchor-period setting and identifies "session" as the default.
- 05:24: demonstrates session VWAP together with monthly VWAP.
- 05:53: uses session VWAP as part of the example's point of interest.
The video description names crypto trading venues, but neither the indexed description nor the inspected script defines a session boundary, reset time, or time-zone convention for a 24/7 crypto market. This finding does not mean that a session-style VWAP can never be calculated for crypto. A 24/7 market has no natural session close, so the anchor must be defined explicitly — and it is not. Finding: the source's session anchor is undefined for the intended continuous crypto market as currently specified. Disposition: FAILED — NO CRYPTO-VALID SESSION DEFINITION.
D-05 — Volume source is unpinned — VERIFIED
At 00:37, the presenter describes VWAP calculation using typical price multiplied by volume and divided by total volume. 00:47–01:02 discusses volume and VWAP as a level where large orders may converge. That explains the general role of volume in VWAP; it does not identify the data source used for the calculation — exchange, aggregate feed, or indicator volume. The indexed video description lists crypto-related exchange options, but it does not specify which exchange or feed supplies the volume. Finding: the volume input is not reproducibly pinned. A coder would have to choose the venue, market and volume definition. Disposition: FAILED — VOLUME SOURCE UNSPECIFIED.

3. Consolidated defect register
- D-01: No coded key level — Verified — key-level selection requires human judgment or invented logic.
- D-02: No deterministic take-profit rule — Verified with precision — general target references exist, but no executable target-selection/exit rule.
- D-03: Discretionary entry — Verified — multiple alternatives; no single universal mechanical trigger.
- D-04: Session anchor undefined for 24/7 crypto — Verified — no venue/time-zone/reset convention for the intended market.
- D-05: Volume source unpinned — Verified — VWAP input cannot be reproduced consistently.
Cross-check result: FAILED — 5/5 DEFECTS RECORDED. These are independent implementation blockers. Solving only one or two would not make this candidate implementable.

4. Formal disposition
DEMOTED — REMOVED FROM THE CANDIDATE POOL. Round 17 #2 VWAP Confluence is removed from the active candidate pool. It is not to be: researched further as an active Round 17 candidate; implemented as a Stratex strategy; backtested as though the missing rules were source-defined; reintroduced through an undocumented house-rule patch; treated as an eligible candidate merely because VWAP itself is a well-known indicator. This is a terminal disposition for the present candidate and source record. It is not a request to re-research the same source as a candidate.
Reactivation is prohibited unless a future source supplies all five missing specifications: (1) a coded key-level definition, including the parameters and confirmation rules required to reproduce it; (2) a single mechanical entry trigger with unambiguous signal conditions and execution timing; (3) an explicit take-profit rule, including target selection and exit conditions; (4) a crypto-valid session or anchor definition, including the reset boundary and time convention; (5) a pinned volume source identifying the relevant venue/feed and market. All five must be evidenced by a future source. They must not be inferred, invented, or silently supplied as house rules.

5. Revised Round 17 ranking
- 1: Stochastic — retained at #1.
- 2: BB+RSI — retained at #2.
- 3: VWAP Confluence — DEMOTED — REMOVED FROM CANDIDATE POOL.
Rank 3 is shown for historical ranking traceability only. It is not an active candidate slot and does not imply a live candidate at that rank.

6. Reuse-table context and source traceability
- Video ID: SeqVUNanFeY — Source / candidate: Tom Crown — Master VWAP Trading Strategy In Under 10 Minutes; Round 17 #2 VWAP Confluence — Reuse-table classification: DEMOTED_CANDIDATE — Reuse status: NOT A REUSE — retained here solely as the source ID for the demotion record.
No claim is made that this source was reused from another candidate or round. Its inclusion in the reuse table is for traceability of the demotion only.

7. Final record status
- Candidate: Round 17 #2 VWAP Confluence
- Source: Tom Crown, video SeqVUNanFeY
- Five-defect cross-check: FAILED
- Disposition: DEMOTED — REMOVED FROM THE CANDIDATE POOL
- Further candidate research: PROHIBITED
- Implementation: PROHIBITED
- Promotion/revival: PROHIBITED UNLESS ALL FIVE FUTURE-SOURCE REQUIREMENTS ARE SATISFIED
- Revised ranking: 1 STOCHASTIC · 2 BB+RSI · 3 VWAP DEMOTED
- Research boundary: Demo-only. No live-money trading recommendation and no profit or performance claim.

DEMOTION-END
