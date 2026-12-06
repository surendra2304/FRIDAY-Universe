# TASK-F-MFI-EMA-008 — MFI + 9 EMA Breakout Strategy (DRAFT)

Coordinator header (filed 2026-12-05 ~05:07 IST from the CG2 browser handoff store file):
- Source: ChatGPT 2 ("Crypto Strategy Research", chatgpt.com/c/6b126648-6380-83e8-9e16-8877ccf9f9d9),
  Thinking mode ON. Full record delivered as the task's final output (the method that
  works — conversation-reply re-outputs were summarised, final-message output arrives).
  Run 05:02–05:06 IST. This is the record whose 03:55 delivery was never on disk; the
  04:21 re-output (8 conversation chunks, 0 UNRECOVERED) is also in the conversation.
- Record standard TASK-STANDARD-v1.1, class STRATEGY_DESIGN_RESEARCH_ONLY, DRAFT,
  BLOCKED_SOURCE, 7 pins P1–P7 + sub-pin SP-MFI-01, all PENDING_HOUSE_APPROVAL,
  demo-fapi only, no profitability claim. Register BS-MFI-01..07 + BS-MFI-03-SP01.
  AC-01..AC-10. Task ID TASK-F-MFI-EMA-008 confirmed (numbering: -008 MFI, -009 PIVOT).
- G2 Round 7 cross-check (C3) confirmed the 7 pins + the swing-low sub-pin; lane
  verification notes: all decision-critical facts match the Round 7 verified source,
  no correction needed. §1.6 navigation timestamps beyond the re-verified set are
  ChatGPT's from the Round 7 transcript record (navigation references only).
- Activation gates in the record: long side must NOT activate while SP-MFI-01 is
  unresolved (§3.2); short entries BLOCKED until P3 is approved (§3.3). Gold excluded
  by HOUSE decision (source includes Gold). Garbled transcript figures at 06:05/07:12/
  08:21 are named as gaps and never quoted as prices (§1.7).
- Next: G2 record-fidelity check of this draft + TASK-F-EMA-PIVOT-009 against its
  Round 7 cross-check findings.
- FIDELITY VERDICT (G2, 2026-12-05 ~05:21 IST; filed as
  stratex-mfi-008-fidelity-verdict-2026-12-05.md): 1 minor MISMATCH only — §1.7's garbled
  price figure was listed at 06:54; the figure "435" is at 6:05 (at 6:54 the transcript has
  the contradictory retest sentence, correctly reported separately). CORRECTED in this
  record (§1.7, header, §5.3 list). All other source facts MATCH; all 7 pins + SP-MFI-01
  are correctly-labelled HOUSE proposals (UNCONFIRMED as source facts, none contradicted);
  all register blockers MATCH; AC-01..AC-08 and AC-10 MATCH; AC-09 SPLIT (the "existing
  daily breaker" is UNCONFIRMED — no value named — needs stack-template verification
  before gating). Venue + P7 USDT pair symbols are house pins, not source facts.

TASK-F-MFI-EMA-008 — MFI + 9 EMA Breakout Strategy

Record standard: TASK-STANDARD-v1.1
Task ID: TASK-F-MFI-EMA-008
Task class: STRATEGY_DESIGN_RESEARCH_ONLY
Status: DRAFT
Source status: BLOCKED_SOURCE
Pins: HOUSE_DECISION
Pin approval status: PENDING_HOUSE_APPROVAL — all seven pins and the stop-wording sub-pin
Execution environment: Binance USDⓈ-M Futures Demo (demo-fapi) only
Live-trading authority: None
Profitability status: Not established; no profitability or edge claim permitted

§1. Source attribution, provenance and verified strategy contract

1.1 Source identity
Field	Verified source information
Source channel	CoinSwitch
Presenter	Ahmed Ali Khan
Video title	This 1:3 Winning Strategy Gives Big Moves Every Time — MFI + 9 EMA Explained
Exact URL	https://www.youtube.com/watch?v=uF0d1UfsELo
Publication date	11 September 2026
Video duration	11:18
Execution timeframe	5 minutes
Strategy family	Money Flow Index + 9 EMA breakout
Source instruments	BTC, ETH, XRP and Gold
Stratex instrument restriction	Crypto instruments only; Gold excluded by HOUSE decision

The source was reviewed through the YouTube page, expanded description, transcript and on-screen settings/slides. The verified source facts below are the source record for this design. They must not be silently altered by implementation choices.

1.2 Verified indicator configuration
Component	Source-pinned value
Chart timeframe	5 minutes
EMA	Length 9
EMA colour	White
MFI	Length 14
MFI upper limit	50
MFI lower limit	Not configured as a separate threshold in the source; the source uses the 50 comparison for both directions

No additional EMA, MFI threshold, momentum indicator, volume threshold or higher-timeframe filter is source-pinned.

1.3 Verified long-entry rules

The source long setup is:
1. Use the 5-minute chart.
2. The breakout candle must close above EMA(9).
3. MFI(14) must be above 50 on that same breakout candle.
4. Both conditions must be satisfied simultaneously.
5. If MFI crosses 50 two or three candles after the EMA breakout, the setup is invalid. Skip the delayed trade.

The source identifies the breakout candle close and MFI condition as the joint signal. A later MFI confirmation must not be treated as a delayed entry opportunity.

Long source stop: The description and transcript references at approximately 04:49 and 06:29 identify the breakout candle low as the long stop. This is the primary stated long-stop rule, subject to the unresolved wording variance recorded under §2 and §6.

1.4 Verified short-entry rules

The source short setup is:
1. Use the 5-minute chart.
2. The breakdown candle must close below EMA(9).
3. MFI(14) must be below 50 on that same breakdown candle.
4. Both conditions must occur simultaneously.
5. If MFI confirms two or three candles later, skip the setup.

Short source stop: The description identifies a swing high. The transcript around 09:14 also describes the stop as “this candle's high”. These are not interchangeable definitions. No lookback or pivot-confirmation rule is stated. The conflict remains unresolved under P3.

1.5 Verified target and trade-management rules

The source describes:
• First profit objective: 1:1.5 reward-to-risk, with partial profit booking.
• After the first partial exit, trail the remaining position using EMA(9).
• Final objective: 1:3 reward-to-risk.

The source does not pin the percentage closed at 1:1.5. It also does not provide a complete mechanical EMA trailing-exit rule.

1.6 Source timestamps
Approximate timestamp	Source material
01:43	5-minute timeframe and strategy introduction
02:00	EMA(9) configuration
02:24	MFI(14), upper limit 50
03:26	MFI interpretation around 50
04:12	Long breakout and simultaneous MFI confirmation
04:49	Long stop identified as breakout candle low
05:28	False-signal and delayed-confirmation discussion
06:29	Long example / long stop confirmation
06:33	Long example and first reward-to-risk objective
06:54	Garbled contradictory transcript sentence; see §1.7
07:40	Short breakdown and simultaneous MFI confirmation
08:11	Short example and 1:3 management discussion
08:21	Garbled transcript price figures; see §1.7
09:14	Short stop wording, including “this candle's high”
Approximately 09:40	Live long example uses the wording “previous swing low”; see sub-pin
10:34	Published final chapter marker; video itself runs to 11:18

Timestamps are source-navigation references, not permission to infer missing rules from an illustration.

1.7 Transcript quality gaps — preserve verbatim uncertainty, do not infer prices

The automatic transcript contains unreliable numerical price transcription:
• 06:54: A contradictory sentence appears in the transcript: “this is not a trade ... you will go in a buy trade”. The sentence is not reliable enough to establish a rule.
• 06:05: Numerical price transcription is garbled ("435" — "yeh jo candle hai 435 ki").
• 07:12: Numerical price transcription is garbled.
• 08:21: Numerical price transcription is garbled.

These are recorded as transcript-quality gaps. Do not quote, use, reconstruct or encode these garbled figures as BTC, ETH, XRP or any other price levels. The strategy configuration must contain no values derived from those figures.

1.8 Source claims versus verified evidence

The title contains “1:3 Winning Strategy Gives Big Moves Every Time”. The description also promotes consistent 1:3 risk/reward.

These phrases are marketing claims, not empirical evidence.

The source does not provide a verified backtest report, a complete trade sample, a reproducible win rate or independently validated performance statistics. No profitability or edge claim is accepted by this record.

§2. HOUSE-DECISION pins

Rule: Source-stated parameters remain source-pinned. Any additional parameter required for deterministic implementation is a HOUSE decision. The recommendations below are proposals, not approved settings.

Every pin below remains PENDING_HOUSE_APPROVAL. No implementation may silently treat a recommendation as approved.

P1 — Partial-close percentage at 1:1.5

Source status: Partial profit at 1:1.5 is stated. Percentage is not stated.

Options considered:
• Option A: Close 25% at 1.5R; retain 75% as the runner.
• Option B: Close 50% at 1.5R; retain 50% as the runner.
• Option C: Close 75% at 1.5R; retain 25% as the runner.

Recommended HOUSE option: B — close 50% at 1.5R.

Reasoning:
• Provides a straightforward and symmetric split between realised partial profit and the remaining EMA-managed position.
• Leaves a meaningful runner for the source's 3R objective.
• Is straightforward to reconcile against actual filled position quantity.
• Avoids leaving a disproportionately small runner after the first target.

Proposed deterministic rule:

At the first verified 1.5R target event, close 50% of the currently open net position quantity. The remaining 50% becomes the runner and is managed under P2 and the 3R final objective.

Quantity must be rounded to the exchange step size. Before entry activation, validate that both the partial-close quantity and remaining quantity can satisfy the applicable exchange quantity and notional filters. If they cannot, reject the setup rather than silently changing the partial percentage.

The 1.5R trigger must be calculated from the approved entry and stop prices, using the actual filled entry average for the position's risk distance.

Pin status: PENDING_HOUSE_APPROVAL.

P2 — EMA(9) trailing exit rule

Source status: The source says to trail the remaining position using EMA(9). It does not define the exact exit trigger.

Options considered:
• Option A: Exit the runner on the first completed 5-minute candle closing beyond EMA(9) in the adverse direction.
• Option B: Require price to cross/re-enter EMA(9), then wait for an additional confirmation candle before exiting.
• Option C: Continuously move a protective stop to EMA(9) and allow an intrabar touch to trigger the exit.

Recommended HOUSE option: A — one completed adverse-side candle close.

Reasoning:
• Provides a deterministic, close-based condition.
• Avoids intrabar EMA movement and transient wick crossings.
• Avoids introducing an extra confirmation/re-entry delay that the source does not state.
• Allows the independent Algo Service protective stop to remain active while the strategy monitors the EMA exit.

Proposed deterministic rule:

After P1 has executed:
• Long runner: exit when a completed 5-minute candle closes strictly below the EMA(9) value applicable to that completed candle.
• Short runner: exit when a completed 5-minute candle closes strictly above the EMA(9) value applicable to that completed candle.
• No intrabar wick-only EMA crossing triggers this rule.
• A qualifying close generates a close instruction through TASK A; it does not authorise the strategy caller to submit an exchange order directly.
• The 3R full target remains active. Whichever valid exit condition is reached first governs the runner, subject to P6 collision handling.

Equality with EMA(9) does not trigger an exit under this proposed rule.

Pin status: PENDING_HOUSE_APPROVAL.

P3 — Short stop: swing-high lookback and confirmation

Source status: Short stop is described as a swing high. Transcript around 09:14 also says “this candle's high”. No lookback, pivot definition or confirmation rule is stated.

Options considered:
• Option A: High of the immediately preceding candle.
• Option B: Latest confirmed two-left/two-right pivot high.
• Option C: Highest high across a fixed rolling lookback window.

Recommended HOUSE option: B — confirmed 2-left/2-right pivot high.

Proposed deterministic rule:
• A swing high is a pivot high whose high is strictly greater than the highs of the two immediately preceding completed candles and the highs of the two immediately following completed candles.
• Only a pivot confirmed by completion of both right-side candles is eligible.
• Select the most recent eligible confirmed pivot high strictly before the short breakdown signal candle.
• Proposed search-back limit: 20 completed 5-minute candles before the signal candle.
• Proposed protective stop: one exchange tick above the selected pivot high, rounded in the protective direction.
• If no qualifying confirmed pivot exists within the proposed search-back window, reject the short setup.
• No future candle may be used to retrospectively identify a pivot that was not confirmed at the decision time.

Reasoning:
• Removes the ambiguity between a generic swing high and an immediately preceding candle high.
• Prevents look-ahead bias by requiring right-side confirmation before the pivot is used.
• Provides a fixed and auditable pivot algorithm.
• The bounded search-back prevents the use of an arbitrarily old swing.

The 2-left/2-right rule, 20-candle search-back and one-tick protective buffer are HOUSE proposals. None is claimed to be source-pinned.

Pin status: PENDING_HOUSE_APPROVAL.

P4 — Entry fill convention and order type

Source status: Signal is a completed breakout/breakdown candle close with simultaneous MFI confirmation. The exact fill price and order type are not pinned.

Options considered:
• Option A: Fill retrospectively at the breakout/breakdown candle close.
• Option B: Enter at the next 5-minute candle open using a market order.
• Option C: Place a limit order at or near the signal candle close.

Recommended HOUSE option: B — next 5-minute candle open, market execution.

Reasoning:
• The strategy only knows that the candle closed beyond EMA(9) after the candle has completed.
• Using the signal candle close as an assumed fill risks look-ahead or optimistic execution.
• A limit order can miss the move and would require an additional unpinned order-expiry/repricing policy.
• The next candle open is a reproducible backtest proxy for the first executable moment after confirmation.

Proposed deterministic rule:
• Evaluate the signal only after the breakout/breakdown candle is complete.
• Submit a market entry through TASK A at the first executable opportunity after the signal candle closes.
• Backtest reference: next 5-minute candle open, with applicable taker fees and conservative slippage.
• Do not backfill at the signal candle close.
• TASK A must use the current executable reference price for authorization, not a stale signal-candle close.
• If price movement changes the risk calculation or violates TASK A constraints, TASK A rejects the request.
• No direct exchange order permission is granted to the strategy caller.

Pin status: PENDING_HOUSE_APPROVAL.

P5 — Strong-candle minimum body/range threshold

Source status: The source's strong-breakout discussion does not provide a numerical body/range threshold suitable for an exact mechanical filter.

Options considered:
• Option A: No separate body/range filter.
• Option B: Minimum directional candle body of 50% of total candle range.
• Option C: Minimum directional candle body of 60% of total candle range.
• Option D: Minimum directional candle body of 70% of total candle range.

Recommended HOUSE option: C — 60% minimum body/range.

Proposed deterministic rule:

Let:
body_ratio = abs(close - open) / (high - low)

Long signal candle:
• close > open
• body_ratio >= 0.60
• close > EMA(9)
• MFI(14) > 50 on the same completed candle.

Short signal candle:
• close < open
• body_ratio >= 0.60
• close < EMA(9)
• MFI(14) < 50 on the same completed candle.

If high == low, the ratio is undefined and the candle cannot qualify.

Reasoning:
• Converts the discretionary notion of a “strong” breakout candle into a numerical condition.
• Excludes doji-like and weak-body candles.
• Is symmetric for long and short signals.
• Can be tested as an explicit HOUSE filter without claiming it came from the source.

The 60% threshold is not a source claim and must not be presented as one.

Pin status: PENDING_HOUSE_APPROVAL.

P6 — Same-bar stop/target collision precedence

Source status: The source does not specify the order of events when the stop and a target are both touched within the same candle.

Options considered:
• Option A: Stop-first.
• Option B: Target-first.
• Option C: Infer event order from a lower timeframe or tick data where available, otherwise stop-first.

Recommended HOUSE option: C — use finer data when reliably available; otherwise stop-first.

Reasoning:
• Uses more granular evidence only when the data is actually available and reliable.
• Avoids optimistic target-first assumptions when candle OHLC cannot reveal the intrabar sequence.
• Preserves a conservative deterministic fallback.

Proposed deterministic rule:
1. If reliable lower-timeframe or trade-level data establishes the event sequence, use that sequence.
2. If sequence cannot be established, treat the protective stop as occurring before the target.
3. Do not award a target fill merely because the candle's high/low crossed the target when the same candle also crossed the protective stop.
4. Apply adverse opening-gap execution treatment where price opens beyond the stop.
5. Preserve the evidence source and collision decision in the trade record.

Pin status: PENDING_HOUSE_APPROVAL.

P7 — Eligible symbols and exchange

Source status: The source includes BTC, ETH, XRP and Gold examples/discussion. Gold is not eligible for this crypto-only Stratex strategy stack.

Options considered:
• Option A: BTCUSDT only.
• Option B: BTCUSDT and ETHUSDT.
• Option C: BTCUSDT, ETHUSDT and XRPUSDT.
• Option D: All source-mentioned instruments, including Gold.

Recommended HOUSE option: C — BTCUSDT, ETHUSDT and XRPUSDT, subject to Demo exchange eligibility checks.

Reasoning:
• Retains the three crypto instruments named by the source.
• Avoids the source's non-crypto Gold instrument.
• Keeps the initial candidate universe finite and explicit.
• Allows eligibility to be checked against the actual Demo exchange metadata rather than inferred from video examples.

Proposed deterministic rule:
• Exchange: Binance USDⓈ-M Futures Demo only.
• Environment: demo-fapi.
• Initial allowlist: BTCUSDT, ETHUSDT, XRPUSDT.
• Gold and all tokenized non-crypto instruments are excluded.
• Each allowlisted symbol must pass current Demo exchange metadata and trading-status validation before activation.
• If a symbol is unavailable, suspended or fails applicable quantity, tick-size or notional filters, reject that symbol. Do not silently replace it with another market.
• No mainnet endpoint, live credentials or live order route is permitted.

Pin status: PENDING_HOUSE_APPROVAL.

Sub-pin SP-MFI-01 — Long-stop wording variance

Associated with: Stop governance and the source-stop rules reviewed alongside P1/P3.

Source statements:
• Description and transcript around 04:49 and 06:29: long stop is the breakout candle low.
• Live long example around 09:40: wording refers to the “previous swing low”.

These are different stop references. This record does not resolve the wording variance.

Options:
• Option A: Breakout candle low, as stated in the description and the earlier transcript references.
• Option B: Previous confirmed swing low, using a separately approved pivot definition.

Recommended HOUSE option: A — breakout candle low.

Reasoning:
• It is the directly stated long-stop rule in the description and in the transcript references at 04:49 and 06:29.
• It is immediately identifiable from the signal candle.
• It avoids adding an unpinned swing algorithm to the long side.

This is a recommendation only. The live-example wording remains recorded as conflicting source evidence and must not be erased or described as resolved.

Pin status: PENDING_HOUSE_APPROVAL.

§3. TASK A stop governance and execution authority

3.1 Authority boundary

TASK A — TASK-A-STRATEX-CENTRAL-RISK-001 — remains the sole authorization and execution gateway.

The strategy is not permitted to:
• Submit entries directly to Binance.
• Submit protective stops directly to Binance.
• Amend or cancel protective stops directly.
• Submit reduce-only exits directly.
• Bypass TASK A through a secondary execution client.

The caller submits a strategy authorization request to TASK A. TASK A determines authorization, quantity or machine-readable rejection under the central risk policy.

3.2 Long-stop governance

The long protective stop is based on the source's stated breakout-candle low, subject to SP-MFI-01.

Once the long-stop convention is explicitly frozen by HOUSE approval:
1. The approved long stop price is supplied through the TASK A authorization path.
2. TASK A calculates risk-compatible quantity within the portfolio limits.
3. TASK A submits and maintains the protective stop through the Binance Algo Service.
4. Stop placement must be confirmed and reconciled against the actual open position.
5. Partial fills must be reflected in the protected quantity.
6. If the required protective stop cannot be verified, the position must not be treated as safely deployed. TASK A applies the existing protective failure and halt/reduction procedures.
7. Following P1, the remaining position's stop-to-cost transition is also controlled by TASK A.
8. The protective stop is not cancelled merely because a strategy signal requests an exit. Cancellation follows confirmed exit fills and verified flat reconciliation.

Important: The long side must not be activated while the long-stop wording variance remains unresolved. The recommendation in SP-MFI-01 is not approval.

3.3 Short-stop governance

The source's short stop is not sufficiently defined to produce one reproducible stop price.

Until P3 is approved:
• Short entries are blocked.
• No short protective-stop price may be invented.
• The strategy caller cannot substitute the entry candle high, a rolling maximum or an unconfirmed swing.
• TASK A cannot govern a short Algo stop on the basis of an unresolved stop reference.

After P3 is approved, TASK A alone determines authorization and protective-stop submission through the Algo Service. The approved pivot algorithm and price buffer must be identical in the strategy calculation and the TASK A request.

3.4 EMA exit, partial close and Algo Service

• The 1.5R partial close is routed through TASK A.
• The break-even stop transition after P1 is routed through TASK A and maintained through Algo Service.
• The P2 EMA trailing exit is a strategy-generated close condition, not permission for direct exchange execution.
• TASK A handles the resulting reduce-only close and subsequent protective-stop lifecycle.
• The protective stop remains active until the exit fill is confirmed and the position is reconciled flat.
• No blanket open-order cancellation may remove an active protective stop while a position remains open.

3.5 Order and stop proof

Required evidence for each Demo trade:
• TASK A authorization request and response.
• Approved strategy ID and config_hash.
• Exchange entry order identifier and fill details.
• Actual average entry price and filled quantity.
• Protective Algo Service order identifier and verified stop price/quantity.
• Reconciliation evidence that the stop is active while the position is open.
• 1.5R partial-close order and confirmed fill.
• Stop-to-cost amendment evidence.
• EMA exit or 3R final target evidence, if triggered.
• Confirmed flat state and post-exit reconciliation.

No Demo deployment may rely solely on a strategy log claiming that a stop was placed.

§4. Stratex stack and risk-policy block

This strategy inherits the central Stratex risk controls. No source-video setting overrides them.

Control	Mandatory value
Risk per trade	0.1% maximum
Maximum portfolio heat	2%
Drawdown kill	5%
Daily-loss circuit breaker	Existing 3% central limit remains in force
Maximum leverage	3×
Margin mode	Isolated only
Protective stop	Mandatory and exchange-verified
Execution environment	Binance USDⓈ-M Futures Demo (demo-fapi) only
Mainnet/live execution	Prohibited
Direct caller exchange permissions	Prohibited
Gold	Excluded
Profitability/edge claims	Zero

4.1 Risk sizing and position authority

• The caller must not supply its own position quantity.
• TASK A calculates or rejects the authorized quantity using its verified equity, portfolio heat and approved stop distance.
• The equity/heat denominator remains the central risk engine's latest verified Binance totalMarginBalance, not availableBalance.
• Actual entry fill and protective-stop reconciliation must be used to verify realised position risk.
• Any discrepancy that breaches the authorized risk limits invokes TASK A's existing protection and halt procedures.
• The strategy cannot increase risk because a video example uses a larger position or wider stop.

4.2 Drawdown and halt handling

• The 5% drawdown kill is a hard strategy-stack prohibition, not a tuning parameter.
• The existing 3% daily-loss circuit breaker remains an additional central constraint.
• HALTED state persists under the central risk policy.
• HALTED blocks new entries; it does not disable protection or reduce-only exits for an existing position.
• No restart, session rollover or 05:30 boundary may automatically re-arm the strategy after a central risk halt.

4.3 Config identity

The frozen strategy configuration must be hashed as:

config_hash = SHA-256(canonical_parameter_JSON + git_commit_SHA)

Implementation convention:
• Canonical parameter JSON uses the agreed canonicalization contract (JCS).
• Canonical JSON is UTF-8 encoded.
• The full Git commit SHA is included with the agreed newline separator.
• Hash output is lowercase hexadecimal.
• Hash must identify the complete frozen strategy configuration, including all approved HOUSE pins, symbol allowlist, timeframe, indicator parameters, stop rules, target management and collision policy.
• No production-style config identity may be assigned while a required pin is still pending approval.
• The exact hash representation must match the TASK A registration/wire contract; no silent alternate hashing or parameter transformation is permitted.

§5. Non-adoptions, claim rejections and prohibited interpretations

5.1 Rejected marketing claims

The following phrases are not accepted as performance evidence:
• “1:3 Winning Strategy Gives Big Moves Every Time”.
• “Consistent 1:3 risk reward”.

They are promotional wording. They do not establish that the strategy has an edge, that the target is routinely achieved, or that future results are likely to be positive.

5.2 No invented performance evidence

The source provides no verified:
• Win rate.
• Backtest sample size.
• Reproducible backtest report.
• Independently validated expectancy.
• Drawdown series.
• Forward Demo performance.
• Statistical significance or edge evidence.

No such metric may be inferred from the title, selected chart examples, transcript language or risk/reward target.

5.3 Non-adoptions

This draft does not adopt:
• Gold or tokenized Gold.
• Any live-trading route or live credential.
• A 25-period or 50-period EMA.
• A different MFI length or a second MFI threshold.
• A delayed MFI confirmation entry.
• An assumed short-stop lookback.
• An assumed partial-close percentage as though it were source-pinned.
• An assumed EMA re-entry or trailing-stop rule as though it were source-pinned.
• An assumed candle-strength threshold as though it were source-pinned.
• Target-first handling when stop and target sequence cannot be established.
• Garbled transcript price figures at 06:05, 07:12 or 08:21.
• Any creator profitability or win-rate claim not supported by a reproducible independent test.

5.4 Source rules versus HOUSE rules

The implementation must keep two distinct namespaces:
• SOURCE_PINNED: 5-minute timeframe, EMA(9), MFI(14), 50 threshold, simultaneous breakout/breakdown confirmation, delayed-confirmation invalidation, source stop statements and source reward/management structure.
• HOUSE_DECISION: P1–P7 and SP-MFI-01, only after explicit approval.

A HOUSE choice must never be written back into the source record as if the presenter stated it.

§6. BLOCKED_SOURCE register

Register status: Every item is PENDING_HOUSE_APPROVAL. Recommendations are not approvals. The overall source_status remains BLOCKED_SOURCE until the conflicting or missing design decisions are closed and the approved configuration is frozen.

Register ID	Pin	Blocker	Proposed resolution	Status
BS-MFI-01	P1	Partial-close percentage at 1.5R is unstated	50% close; 50% runner	PENDING_HOUSE_APPROVAL
BS-MFI-02	P2	EMA(9) trailing exit trigger is unspecified	First completed adverse-side 5m close beyond EMA(9) exits runner	PENDING_HOUSE_APPROVAL
BS-MFI-03	P3	Short stop wording conflicts between swing high and “this candle's high”; no lookback is stated	Latest confirmed 2L/2R pivot high within proposed 20-bar search-back, plus one tick	PENDING_HOUSE_APPROVAL
BS-MFI-04	P4	Entry fill and order type are not pinned	Next 5m candle open reference; market execution through TASK A	PENDING_HOUSE_APPROVAL
BS-MFI-05	P5	“Strong candle” has no numerical threshold	Directional body at least 60% of full candle range	PENDING_HOUSE_APPROVAL
BS-MFI-06	P6	Same-bar stop/target event order is unspecified	Use reliable finer data if available; otherwise stop-first	PENDING_HOUSE_APPROVAL
BS-MFI-07	P7	Crypto symbol allowlist and exchange are not pinned by the source	Binance USD-M Futures Demo only; BTCUSDT, ETHUSDT and XRPUSDT subject to metadata validation; Gold excluded	PENDING_HOUSE_APPROVAL
BS-MFI-03-SP01	Sub-pin SP-MFI-01	Long stop wording differs: breakout candle low versus “previous swing low” in live example around 09:40	Recommend breakout candle low; preserve the source wording variance until House approval	PENDING_HOUSE_APPROVAL

6.1 Register closure requirements

A blocker may close only when:
1. The recommended HOUSE option is explicitly approved or replaced by another explicit HOUSE option.
2. The approved value and rationale are recorded in the task record.
3. The canonical parameter name and exact value are specified.
4. Any corresponding code/test requirement is defined.
5. The source/house distinction is preserved in the evidence.
6. The approved value is included in the final canonical configuration and config_hash.

No implementation engineer may close a register item by silently selecting a default.

6.2 Source-status transition

source_status: BLOCKED_SOURCE remains in force until the long-stop wording variance and short-stop convention are explicitly closed, all seven HOUSE pins are approved, and all required source ambiguities have an accepted disposition.

A change to source_status: READY requires recorded approval and evidence. It cannot be inferred merely because a draft contains recommended settings.

§7. Scope, non-scope and release boundaries

7.1 In scope

• Source-faithful strategy design.
• Explicit source-versus-HOUSE parameter separation.
• Deterministic 5-minute signal specification.
• Long and short state-machine design.
• Stop, target and partial-exit specification.
• TASK A authorization and stop-governance integration design.
• Demo-only test planning after all pins are approved.
• Config canonicalization and hash identity.

7.2 Out of scope

• Live trading.
• Live exchange credentials.
• Mainnet endpoints.
• Profitability or edge validation claims.
• Strategy optimization against historical data to select the most favourable parameters.
• Gold or any non-crypto instrument.
• Direct strategy-caller exchange execution.
• Approval of unresolved pin recommendations by implication.

7.3 Release gates

The design may progress only through these gates:
1. Source reconciliation: Complete and preserve the source record, including the long-stop wording variance and short-stop conflict.
2. HOUSE approval: Approve or replace P1–P7 and SP-MFI-01.
3. Specification freeze: Publish exact canonical parameter names and values.
4. Implementation verification: Test indicator parity, signal timing, stops, targets, collisions and invalidation.
5. TASK A integration verification: Prove authorization, risk sizing, protective Algo stop placement, partial reduction, stop-to-cost amendment, exit and reconciliation.
6. Demo-only activation: Only after all prior gates pass and only on demo-fapi.

No gate is waived because the source title claims a 1:3 strategy.

§8. Acceptance criteria

AC-01 — Source fidelity

Given the verified source record, When the strategy specification is reviewed, Then it must reproduce the 5-minute timeframe, EMA(9), MFI(14), 50 threshold, simultaneous long/short conditions, delayed-confirmation invalidation, stated stop descriptions and 1.5R/3R management without inventing missing source facts.

Evidence: Source-rule matrix with timestamps and source/house labels.

Failure: Any HOUSE value is represented as presenter-stated, or any garbled price figure is used as a parameter.

AC-02 — Pin approval

Given the register contains P1–P7 and SP-MFI-01, When this design is submitted for approval, Then every item must have an explicit approved value or an explicit rejection/replacement decision.

Evidence: Approved pin register with decision, approver and date.

Failure: Any required value remains implied, defaulted or unapproved.

AC-03 — Long signal determinism

Given completed 5-minute candles and the frozen EMA/MFI implementation, When a candidate long signal is evaluated, Then the same completed candle must close above EMA(9), have MFI(14) above 50, satisfy the approved candle-strength pin, and meet the approved execution conditions.

Evidence: Unit tests for qualifying and non-qualifying candles.

Failure: MFI confirmation on a later candle can revive an invalidated setup.

AC-04 — Short signal determinism

Given completed 5-minute candles and the frozen EMA/MFI implementation, When a candidate short signal is evaluated, Then the same completed candle must close below EMA(9), have MFI(14) below 50, satisfy the approved candle-strength pin, and meet the approved short-stop convention.

Evidence: Unit tests for qualifying and non-qualifying short setups.

Failure: A short signal can activate without an approved and computable protective stop.

AC-05 — Stop validity

Given an approved long or short signal, When TASK A authorizes the entry, Then the approved stop price must be supplied, risk sizing must respect the central limits, and the protective stop must be verified through Algo Service for the resulting position.

Evidence: Authorization record, Algo Service order record and position reconciliation.

Failure: A position can remain open without a verified protective stop.

AC-06 — Partial and runner management

Given an approved position reaches 1.5R, When P1 is activated, Then the approved partial percentage must be closed, the remaining quantity reconciled, and the stop-to-cost transition confirmed through TASK A.

Evidence: Partial fill, resulting net position and verified stop amendment.

Failure: Strategy logs claim partial execution without confirmed exchange fills.

AC-07 — EMA runner exit and 3R target

Given an open runner after the first partial exit, When the approved EMA trailing condition or 3R target is reached, Then the exit must be sent through TASK A and the position reconciled flat before protective-stop cancellation.

Evidence: EMA signal candle, target/exit event, reduce-only order, fill and flat reconciliation.

Failure: Direct caller order execution, unverified stop cancellation or an unrecorded exit.

AC-08 — Collision handling

Given stop and target levels are touched in the same candle, When intrabar order cannot be proven, Then the approved conservative collision rule must apply.

Evidence: Synthetic same-bar test cases.

Failure: Target-first optimistic accounting without event evidence.

AC-09 — Risk and environment restrictions

Given any attempted strategy activation, When the request reaches TASK A, Then it must be limited to the approved Demo symbols, enforce the central 0.1% per-trade risk and 2% heat limits, preserve the 5% drawdown kill and existing daily breaker, and use demo-fapi only.

Evidence: TASK A policy response, environment identity and exchange metadata validation.

Failure: Live/mainnet routing, Gold activation, risk-limit bypass or caller-supplied quantity authority.

AC-10 — Config identity

Given all pins have been approved and the parameter set is frozen, When the release configuration is built, Then config_hash must be reproducible from the canonical parameter JSON and full Git commit SHA under the agreed hash contract.

Evidence: Canonical JSON, commit SHA, hash output and independent reproduction.

Failure: Hash calculated before pin approval, missing parameter, non-canonical serialization or hidden default.

§9. Required deliverables

1. Source attribution and timestamped rule matrix.
2. Approved HOUSE pin register P1–P7 and SP-MFI-01.
3. Canonical strategy parameter specification.
4. Long/short signal state-machine specification.
5. Long/short stop and target state-machine specification.
6. TASK A authorization and Algo Service integration contract.
7. Test matrix covering signal timing, delayed confirmation, stop placement, partial exits, EMA trailing, target collision and invalidation.
8. Demo-only deployment checklist.
9. Canonical parameter JSON and reproducible config_hash after approval.
10. Evidence bundle proving risk enforcement, Demo environment and exchange reconciliation.

§10. Final draft disposition

Current disposition: DRAFT — DESIGN ONLY — BLOCKED_SOURCE.

The source provides a recognisable 5-minute MFI(14)/EMA(9) simultaneous-confirmation strategy, a long breakout-candle stop statement, a short swing-high stop statement and a 1.5R/3R management framework.

It does not fully determine the partial-close percentage, EMA trailing exit, short swing-high algorithm, entry execution convention, strong-candle threshold, same-bar collision handling or eligible Stratex symbols. The long-stop wording also has a separate unresolved variance.

The recommendations in P1–P7 and SP-MFI-01 are HOUSE proposals awaiting explicit approval. Until those decisions are closed, this record does not authorise a frozen config, an active short side, or order activation.

Environment restriction: Binance USDⓈ-M Futures Demo (demo-fapi) only.

Profitability statement: No profitability, win-rate or edge claim is made or accepted by this design record.
