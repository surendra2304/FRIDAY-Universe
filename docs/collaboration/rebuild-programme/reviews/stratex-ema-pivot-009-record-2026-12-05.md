# TASK-F-EMA-PIVOT-009 — Three EMAs + Standard Pivot Points Strategy (DRAFT)

Coordinator header (filed 2026-12-05 ~05:00 IST from the CG2 browser handoff store file):
- Source: ChatGPT 2 ("Crypto Strategy Research", chatgpt.com/c/6b126648-6380-83e8-9e16-8877ccf9f9d9),
  Thinking mode ON. Draft produced as the task's output (chunks 1–8) + verification notes.
  Run 04:21–04:59 IST. Task ID TASK-F-EMA-PIVOT-009 is CONFIRMED by the coordinator
  (numbering: -008 MFI-EMA, -009 EMAs+Pivots; the record's PROVISIONAL status is now lifted
  on the ID only — the record itself stays DRAFT / BLOCKED_SOURCE / PENDING_HOUSE_APPROVAL).
- Record standard TASK-STANDARD-v1.1, class STRATEGY_DESIGN_RESEARCH_ONLY, DRAFT,
  BLOCKED_SOURCE, all 8 pins P1–P8 PENDING_HOUSE_APPROVAL, demo-fapi only, no profitability
  claim. Register BS-PIVOT-01..08, all PENDING_HOUSE_APPROVAL. AC-01..AC-10.
- PROVENANCE NOTE — CORRECTED 2026-12-05 ~05:13 IST (G2 fidelity verdict, filed as
  stratex-ema-pivot-009-fidelity-verdict-2026-12-05.md): §1.2's "02:22 — On-screen
  configuration slide" is CONFIRMED. G2's Round 7 statement that no slide could be
  confirmed at 2:22 was WRONG — a direct re-check at t=142s shows the slide verbatim
  ("Time Frame - 5 Mins / EMA- 9- 13- 21 / Pivots - Standard"); the earlier seek had
  landed on a presenter frame. The earlier DISPUTED note is WITHDRAWN.
- VENUE NOTE (G2 fidelity verdict): the §1 header's "Binance USDⓈ-M Futures" venue is
  UNCONFIRMED as a source fact (the video establishes no exchange/pair/contract;
  description lists BTC/ETH/XRP/Solana as chart scope) and sits in tension with §6.2's
  "no complete exchange symbol/contract mapping" — treat the venue as a HOUSE pin, not
  a source fact. AC-08's 3% daily breaker, 3× leverage maximum and isolated-margin rule
  are likewise UNCONFIRMED in the fidelity check (out-of-scope sections) and need
  verification against the stack template before gating. The transcript notes 10/15-min
  can be tried — that alternative-timeframe mention is NOT recorded in the record
  (completeness note, not a mismatch).
- P3 NOTE: P3 fixes ORDERING only (cost-to-cost first at 1.5R, then trailing, partial at
  2R) and does NOT invent the trailing rule — §3.4, §6.1, §6.3 require a separately frozen
  trail reference/update rule before trailing can be implemented. No symbol pin was set
  (unlike MFI-008); symbol/contract mapping is a §6.2/§6.3 release condition.
- Agent verification notes preserved at the end of this file: (a) ID provisional (now
  confirmed -009 by the coordinator); (b) chunk-labelling slip ("Chunk 1 of 3" vs "of 4",
  cosmetic); (c) §2 heading corrected P1–P4 → P1–P8; (d) source facts verified against
  the Round 7 corrected summary; 09:21/12:13/05:48 timestamps are cross-check-supplied,
  not independently re-read in that session; (e) P3 ordering-only + §6.2 completeness
  conditions; (f) no correction needed on decision-critical content.
- The MFI-EMA-008 re-output (Job 1 of the same CG2 task) is NOT in this file — its text
  lives only in the ChatGPT conversation; a final-message re-output is owed before filing.
- Next: G2 record-fidelity check of this draft against its Round 7 cross-check findings.

TASK-F-EMA-PIVOT-009 — Three EMAs + Standard Pivot Points Strategy
Record standard: TASK-STANDARD-v1.1
Task ID: TASK-F-EMA-PIVOT-009
Task class: STRATEGY_DESIGN_RESEARCH_ONLY
Status: DRAFT
Source status: BLOCKED_SOURCE
Pins: HOUSE_DECISION
Pin approval status: PENDING_HOUSE_APPROVAL — all eight pins P1–P8
Task ID status: PROVISIONAL — coordinator confirmation required
Execution environment: Binance USDⓈ-M Futures Demo (demo-fapi) only
Live-trading authority: None
Profitability status: Not established; no profitability, win-rate or edge claim permitted
§1. Source attribution and provenance
1.1 Primary source
Creator/channel: CoinSwitch
Presenter: Ahmed Ali Khan
Video title: "No One Shares This EMA + Pivot Crypto Strategy — But It Works Every Day"
URL: https://www.youtube.com/watch?v=qHVv_TUhVW4
Publication date: 22 May 2026
Duration: 15:11
Views recorded in the Round 7 source review: 14,393
Likes recorded in the Round 7 source review: 431
Channel subscribers recorded in the Round 7 source review: 243k
Execution/chart timeframe: 5 minutes
The title is promotional wording. It is not evidence of repeatability, profitability or an independently validated edge.
1.2 Timestamped source-navigation references
02:22 — On-screen configuration slide:
• Time Frame — 5 Mins.
• EMA — 9, 13, 21.
• Pivots — Standard.
05:48 — Pivot-input/session explanation:
• Previous-day high, low and close are identified as pivot inputs.
• The 05:30 IST session reference is stated.
• The source does not provide the pivot formula weights or a complete reproducible formula.
09:21 — Stop reference:
• The source description and this transcript reference identify the previous candle's low for the long stop.
• The description also identifies the previous candle's high for the short stop.
12:13 — Live BTC example:
• The long-stop wording refers to "this candle's OR previous candle's low".
• This conflicts with the more definite previous-candle-low wording.
• The variance is preserved. This design record does not claim the source has resolved it.
The description also specifies the previous candle's high for the short stop. The source review supports a live example in which either the current candle's low or the previous candle's low is considered for the long stop.
1.3 Verified source-rule summary
The source presents a 5-minute strategy combining:
• EMA(9), EMA(13) and EMA(21).
• Standard Pivot Points.
• EMA direction/alignment with a pivot breakout or rejection setup.
• Long and short entries only when EMA direction and the relevant pivot setup agree.
• A previous-candle stop reference: previous candle low for longs and previous candle high for shorts.
• Trailing management beginning at 1:1.5.
• Partial booking at 1:2.
• An exit may be considered when a candle is "big" or price moves "far" from the EMAs.
The source review does not establish numerical definitions for EMA trend/alignment, a complete Standard Pivot formula/session construction, partial quantity, big-candle size, EMA-distance threshold or entry fill. The conflicting stop wording at 09:21 and 12:13 remains unresolved.
1.4 Source-evidence limitations
The record does not infer:
• A pivot formula from the word "Standard".
• An EMA slope, spacing or trend-strength threshold.
• A numerical candle-size or EMA-distance threshold.
• A fixed partial-close percentage from one spoken "half quantity book" reference.
• A stop-candle resolution from the conflicting live-example wording.
• An execution price or order type not stated by the source.
• A symbol allowlist or contract specification from the BTC illustration.
1.5 Source-versus-HOUSE rule
SOURCE_PINNED records only what the supplied Round 7 corrected source review supports.
HOUSE_DECISION records proposed implementation choices needed to make the strategy deterministic. Every pin below remains PENDING_HOUSE_APPROVAL.

TASK-F-EMA-PIVOT-009 — CHUNK 2
§2. HOUSE-decision pins P1–P8
All options and proposed rules below are recommendations for explicit HOUSE review. None is approved by inclusion in this draft.
P1 — Stop candle reference
Source ambiguity:
• Description and transcript around 09:21 identify the previous candle's low for a long stop.
• The live BTC example around 12:13 says "this candle's OR previous candle's low".
• The description identifies the previous candle's high for a short stop.
• The long-side wording conflict is not resolved by this record.
Options:
• Option A: Use the immediately preceding completed 5-minute candle: its low for a long stop and its high for a short stop.
• Option B: Use the completed signal candle's low for a long stop and high for a short stop.
• Option C: Use the latest confirmed swing low/high, subject to a separately specified pivot algorithm and confirmation rule.
Recommended HOUSE option: A — immediately preceding completed candle.
Reasoning:
• It matches the more definite description and 09:21 long-stop wording.
• It gives a simple, reproducible reference for both directions.
• It avoids importing an additional swing-detection algorithm.
Proposed rule:
• Long stop reference = low of the immediately preceding completed 5-minute candle.
• Short stop reference = high of the immediately preceding completed 5-minute candle.
• Apply only after explicit HOUSE approval.
• Preserve the 12:13 live-example wording as conflicting source evidence.
• Neither side may activate while its stop convention remains unresolved.
Pin status: PENDING_HOUSE_APPROVAL.
P2 — Partial-close quantity at 1:2
Source ambiguity:
• The source describes partial booking at 1:2.
• "Half quantity book" is stated once in the reviewed source.
• The source does not provide a sufficiently complete, repeated execution specification establishing a fixed partial quantity.
Options:
• Option A: Close 25% of the original filled quantity at 2R.
• Option B: Close 50% of the then-open quantity at 2R.
• Option C: Close 75% of the original filled quantity at 2R.
• Option D: Do not implement a partial until the quantity is explicitly approved.
Recommended HOUSE option: B — close 50% of the then-open quantity at 2R.
Reasoning:
• It is consistent with the source's one "half quantity" statement.
• It leaves a defined runner for the trailing-management component.
• Defining the percentage against then-open quantity avoids ambiguity after any earlier reduction.
Proposed rule:
• At the first confirmed 2R event, request a 50% reduction of the then-open position quantity through TASK A.
• Reconcile actual filled quantity before updating the remaining position.
• Apply exchange quantity and step-size filters through the approved execution path.
• No strategy-side assumption of a completed partial is permitted without confirmed fills.
Pin status: PENDING_HOUSE_APPROVAL.
P3 — Trailing, cost-to-cost and partial ordering
Source ambiguity:
• Trailing is described as beginning from 1:1.5.
• Cost-to-cost protection is referenced in the reviewed source sequence.
• Partial booking is described at 1:2.
• The exact order and event precedence are not sufficiently pinned.
Options:
• Option A: At 1.5R, move the protective stop to entry first and then enable the approved trailing rule; partial at 2R.
• Option B: At 1.5R, begin trailing without an initial cost-to-cost transition; execute the partial at 2R.
• Option C: Execute the partial at 2R first, then move the remaining position's stop to cost and enable trailing.
Recommended HOUSE option: A — cost-to-cost first at 1.5R, then trailing; partial at 2R.
Reasoning:
• It gives priority to establishing the cost-to-cost protective transition before later management.
• It preserves the reviewed source's 1.5R trailing and 2R partial milestones.
• It avoids treating an unfilled partial request as protection for the remaining position.
Proposed rule:
• At the first confirmed 1.5R event, TASK A must confirm the stop-to-entry transition before trailing is treated as active.
• The trailing mechanism must use a separately frozen, explicit trail reference and update rule; this pin does not invent that missing formula.
• At the first confirmed 2R event, route the approved partial through TASK A.
• Reconcile the remaining quantity and retain verified protection.
• If the cost-to-cost transition cannot be confirmed, do not mark trailing as active.
Pin status: PENDING_HOUSE_APPROVAL.

TASK-F-EMA-PIVOT-009 — CHUNK 3
P4 — "Big candle" exit threshold
Source ambiguity:
• "Big candle" is a qualitative exit description.
• No candle-range, body-size, ATR multiple or other numerical threshold is supplied.
Options:
• Option A: A completed 5-minute candle whose high-low range is at least 1.5 × ATR(14).
• Option B: A completed candle whose body is at least 60% of its full high-low range.
• Option C: Do not implement a big-candle exit until a threshold is separately approved.
Recommended HOUSE option: A — full candle range at least 1.5 × ATR(14).
Reasoning:
• ATR normalizes candle size against recent volatility.
• It provides a reproducible threshold across different price levels.
• It avoids treating every large-looking candle as an exit without a defined comparison.
Proposed rule:
• Calculate ATR(14) on completed 5-minute candles using the frozen indicator implementation.
• A big-candle event occurs when the completed candle's high-low range is greater than or equal to 1.5 × ATR(14).
• Evaluate the event only after candle completion.
• Route any resulting close through TASK A; the strategy caller must not execute directly.
• The threshold is a HOUSE proposal, not a source-pinned parameter.
Pin status: PENDING_HOUSE_APPROVAL.
P5 — "Far from the EMAs" exit threshold
Source ambiguity:
• The source allows an exit when price moves "far" from the EMAs.
• No distance, volatility normalization, EMA reference or candle-completion rule is specified.
Options:
• Option A: Exit when the completed candle's close is at least 0.75 × ATR(14) from the nearest of EMA(9), EMA(13) and EMA(21).
• Option B: Use a 1.0 × ATR(14) distance from the nearest of the three EMAs.
• Option C: Use a fixed percentage distance from EMA(9).
• Option D: Do not implement this exit until a threshold is separately approved.
Recommended HOUSE option: B — 1.0 × ATR(14) from the nearest EMA.
Reasoning:
• ATR normalization avoids a fixed price-distance threshold.
• Measuring against the nearest EMA gives a defined interpretation of distance from the EMA group.
• A completed-candle rule avoids intrabar threshold flicker.
Proposed rule:
• Calculate ATR(14) and all three EMAs on completed 5-minute candles.
• Calculate the absolute distance from the candle close to each of EMA(9), EMA(13) and EMA(21).
• The condition is met when the smallest of those three distances is greater than or equal to 1.0 × ATR(14).
• Evaluate only at candle close.
• Route any resulting close through TASK A.
• This numerical threshold and calculation are HOUSE proposals, not source-pinned rules.
Pin status: PENDING_HOUSE_APPROVAL.
P6 — Standard Pivot formula and session construction
Source ambiguity:
• The source identifies Standard Pivot Points and previous-day high, low and close.
• The 05:30 IST session reference is stated around 05:48.
• The source does not provide formula weights or a complete reproducible formula.
• "Standard" alone is insufficient to establish which platform formula or session aggregation was used.
Options:
• Option A: Classic floor pivots, using the previous completed 05:30-to-05:30 IST session.
• Option B: Fibonacci pivots, using the same previous-session H/L/C inputs.
• Option C: Woodie pivots, using the same previous-session inputs.
• Option D: Reproduce a named chart-platform Standard Pivot implementation after its exact formula and session construction are specified.
Recommended HOUSE option: A — classic floor pivots with a fixed 05:30 IST session boundary.
Reasoning:
• It supplies a transparent, widely recognized mathematical definition.
• It makes the previous-session H/L/C inputs reproducible.
• It avoids silently relying on an unknown chart-platform default.
Proposed rule:
• Define each session in Asia/Kolkata time, beginning at 05:30:00 IST and ending immediately before the following session's 05:30:00 IST boundary.
• For the new session, use the high, low and final close of the immediately preceding completed session.
• Let H, L and C denote those previous-session values.
• Calculate:
P = (H + L + C) / 3
R1 = 2P - L
S1 = 2P - H
R2 = P + (H - L)
S2 = P - (H - L)
R3 = H + 2(P - L)
S3 = L - 2(H - P)
• Calculate levels once from the completed previous session and retain them for the following session.
• Do not substitute calendar-midnight daily candles, exchange defaults or a different timezone without a separate approval decision.
• The breakout/rejection trigger definition must also be made explicit in the frozen signal specification.
Pin status: PENDING_HOUSE_APPROVAL.

TASK-F-EMA-PIVOT-009 — CHUNK 4
P7 — EMA trend/alignment thresholds
Source ambiguity:
• EMA(9), EMA(13) and EMA(21) are specified.
• The source requires EMA direction/alignment to agree with the pivot setup.
• No slope lookback, minimum separation, monotonicity or numerical trend threshold is specified.
Options:
• Option A: Strict EMA ordering only: EMA(9) > EMA(13) > EMA(21) for longs, with the reverse for shorts.
• Option B: Strict EMA ordering plus all three EMAs moving monotonically in the trade direction across the last four completed 5-minute candles.
• Option C: Strict ordering, monotonic movement and a minimum EMA separation measured against ATR(14).
Recommended HOUSE option: B — strict ordering plus monotonic movement.
Reasoning:
• It makes "direction/alignment" more deterministic than ordering alone.
• It avoids inventing an additional minimum-separation threshold.
• It preserves the three source-stated EMA periods.
Proposed rule:
• Long alignment: EMA(9) > EMA(13) > EMA(21), and each EMA's value must increase monotonically over the last four completed 5-minute candles.
• Short alignment: EMA(9) < EMA(13) < EMA(21), and each EMA's value must decrease monotonically over the last four completed 5-minute candles.
• Evaluate the condition on completed candles only.
• Use the same frozen EMA calculation and candle series for signal generation and testing.
• The proposed monotonicity requirement is a HOUSE rule, not a source-stated threshold.
Pin status: PENDING_HOUSE_APPROVAL.
P8 — Entry reference and fill convention
Source ambiguity:
• The supplied source review does not pin whether entry is at the signal candle close, next candle open or a pivot-retest trigger.
• The source does not specify a market/limit order convention or permitted slippage.
Options:
• Option A: Enter at the signal candle close.
• Option B: Use the next 5-minute candle open as the reference and submit a market entry through TASK A.
• Option C: Place a limit order at the relevant pivot retest, with a separately defined expiry rule.
Recommended HOUSE option: B — next 5-minute candle open reference, market execution through TASK A.
Reasoning:
• It prevents retrospective entry at a completed signal candle's close.
• It provides a clear signal-to-execution sequence.
• It retains TASK A as the sole execution and quantity authority.
Proposed rule:
• Evaluate the strategy only after the qualifying 5-minute signal candle is complete.
• Submit the authorization request through TASK A for execution at the start of the immediately following candle.
• Treat that candle's opening price as the reference for signal/risk calculations, not as a guaranteed fill price.
• Actual quantity and order authorization remain exclusively with TASK A.
• Use the actual executable market reference, exchange filters, fees and conservative slippage assumptions.
• Do not backdate fills or assume execution at the signal candle close.
• A signal not executed within its approved next-candle window expires; it must not be revived later.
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
• Supply or override its own authorized position quantity.
The strategy submits an authorization request to TASK A. TASK A determines authorization, quantity or machine-readable rejection under the central risk policy.

TASK-F-EMA-PIVOT-009 — CHUNK 5
3.2 Stop convention and activation gate
The proposed stop references are subject to P1:
• Long: low of the immediately preceding completed 5-minute candle.
• Short: high of the immediately preceding completed 5-minute candle.
Neither convention is approved while P1 remains pending.
The long-side wording variance between the description/09:21 reference and the 12:13 live example must be explicitly accepted or replaced before the long side may activate.
No long or short side may activate until:
1. P1 has an explicit HOUSE decision covering that side.
2. The stop price is computable from completed market data.
3. The stop is supplied through the TASK A authorization path.
4. TASK A confirms authorization and calculates the permitted quantity.
5. Protective-stop placement is confirmed through the Binance Algo Service and reconciled against the actual open position.
3.3 Protective-stop lifecycle
Once P1 is approved:
1. The strategy calculates the approved stop reference using the frozen candle and price data.
2. It submits the stop reference as part of its TASK A authorization request.
3. TASK A performs risk sizing under the central limits.
4. TASK A alone submits and maintains the protective stop through the Binance Algo Service.
5. Stop placement must be confirmed and reconciled against the actual open position.
6. Partial fills must be reflected in the protected quantity.
7. If the protective stop cannot be verified, the position must not be treated as safely deployed. TASK A applies the existing protective failure and halt/reduction procedures.
8. Stop-to-cost and subsequent trailing-stop amendments are controlled by TASK A.
9. A stop is not cancelled merely because the strategy requests an exit. Cancellation follows confirmed exit fills and verified flat reconciliation.
3.4 Trailing, partial close and exit governance
• The 1.5R cost-to-cost and trailing transition is subject to P3.
• The 2R partial close is subject to P2.
• The "big candle" exit is subject to P4.
• The "far from the EMAs" exit is subject to P5.
• P3 must specify the trail reference and update rule before trailing can be implemented; no unstated trailing implementation is permitted.
• All reductions, closes and protective-stop amendments are routed through TASK A.
• TASK A reconciles actual filled quantity before updating the remaining position.
• A protective stop remains active until exit fills are confirmed and the position is reconciled flat.
• No blanket open-order cancellation may remove an active protective stop while a position remains open.
3.5 Order and stop proof
Required evidence for each Demo trade:
• TASK A authorization request and response.
• Approved strategy ID and config_hash.
• Exchange entry order identifier and actual fill details.
• Actual average entry price and filled quantity.
• Protective Algo Service order identifier and verified stop price/quantity.
• Reconciliation evidence that the stop is active while the position is open.
• 1.5R event and confirmed cost-to-cost/trailing amendment evidence, if triggered.
• 2R partial-close request and confirmed fill, if triggered.
• Big-candle or EMA-distance exit evidence, if triggered.
• Final exit order, confirmed fills and verified flat reconciliation.
A strategy log claiming an order, stop amendment, partial or exit occurred is not sufficient proof without the exchange or TASK A evidence identified in this section.
§4. Stratex stack and risk-policy block
This strategy inherits the central Stratex risk controls. No source-video setting or HOUSE pin overrides them.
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
Direct caller exchange access	Prohibited
Profitability/edge claims	Zero
4.1 Risk sizing and position authority
• The caller must not supply its own position quantity.
• TASK A calculates or rejects the authorized quantity using its latest verified equity, portfolio heat and approved stop distance.
• The equity/heat denominator remains the central risk engine's latest verified Binance totalMarginBalance, not availableBalance.
• Actual entry fill and protective-stop reconciliation are used to verify realised position risk.
• Any discrepancy breaching authorized risk limits invokes TASK A's existing protection and halt procedures.
• A source-video example, pivot distance or HOUSE parameter cannot justify exceeding central risk limits.
4.2 Drawdown and halt handling
• The 5% drawdown kill is a hard strategy-stack prohibition, not a tuning parameter.
• The existing 3% daily-loss circuit breaker remains an additional central constraint.
• HALTED state persists under the central risk policy.
• HALTED blocks new entries; it does not disable protection or reduce-only exits for an existing position.
• No restart, session rollover or 05:30 IST boundary may automatically re-arm the strategy after a central risk halt.
4.3 Config identity
The frozen strategy configuration must be hashed as:
config_hash = SHA-256(canonical_parameter_JSON + git_commit_SHA)
Implementation convention:
• Canonical parameter JSON uses the agreed canonicalization contract (JCS).
• Canonical JSON is UTF-8 encoded.
• The full Git commit SHA is included with the agreed newline separator.
• Hash output is lowercase hexadecimal.
• The hash identifies the complete frozen configuration, including all approved HOUSE pins, pivot formula/session, signal rules, stop rules, trailing/partial/exit rules and collision handling.
• No release config_hash may be assigned while a required pin remains pending approval.
• The exact hash representation must match the TASK A registration/wire contract; no silent alternate hashing or parameter transformation is permitted.

TASK-F-EMA-PIVOT-009 — CHUNK 6
§5. Non-adoptions, claim rejections and prohibited interpretations
5.1 Rejected marketing claims
The title phrase "No One Shares This EMA + Pivot Crypto Strategy — But It Works Every Day" is promotional wording.
It is not accepted as evidence that:
• The strategy works every day.
• The strategy has a positive expectancy or repeatable edge.
• The strategy consistently reaches its stated reward/risk milestones.
• Future results are likely to be positive.
5.2 No invented performance evidence
The supplied source record establishes no verified:
• Win rate.
• Backtest sample size.
• Reproducible backtest report.
• Independently validated expectancy.
• Drawdown series.
• Forward Demo performance.
• Statistical significance or edge evidence.
No such metric may be inferred from the title, selected chart examples, presenter statements or the strategy's reward/risk targets.
5.3 Non-adoptions
This draft does not adopt:
• Any live-trading route, mainnet endpoint or live credential.
• A pivot formula as source-pinned merely because the video says "Standard".
• An unapproved session boundary or timezone.
• A 50-period, 200-period or other EMA not in the 9/13/21 configuration.
• An unstated EMA slope, spacing or trend threshold.
• An unstated "big candle" or "far from EMAs" threshold.
• An assumed partial-close percentage as a source-pinned fact.
• An assumed trail reference, trailing distance or stop-update frequency.
• A stop-candle interpretation that erases the 12:13 long-stop wording conflict.
• An entry fill at the signal candle close without explicit approval.
• A symbol or contract mapping inferred solely from the live BTC illustration.
• Any creator profitability, win-rate or performance claim unsupported by reproducible independent testing.
5.4 Source rules versus HOUSE rules
The implementation must keep two distinct namespaces:
SOURCE_PINNED:
• 5-minute timeframe.
• EMA(9), EMA(13) and EMA(21).
• Standard Pivot Points as named by the source.
• EMA direction/alignment agreeing with a pivot breakout or rejection setup.
• Previous-candle low/high stop wording in the description.
• The conflicting 12:13 long-stop wording.
• Trailing beginning from 1:1.5.
• Partial booking at 1:2, including the single reviewed "half quantity book" statement.
• Qualitative "big candle" and "far from the EMAs" exit descriptions.
HOUSE_DECISION:
• P1–P8, only after explicit approval.
• Any exact formula, threshold, ordering, trail mechanics, fill convention or session construction proposed for the source's qualitative rules.
A HOUSE choice must never be written back into the source record as if the presenter stated it.
§6. BLOCKED_SOURCE register
Register status: Every item is PENDING_HOUSE_APPROVAL. Recommendations are not approvals. Overall source_status remains BLOCKED_SOURCE until the conflicting or missing design decisions are closed and the approved configuration is frozen.
Register ID	Pin	Blocker	Proposed resolution	Status
BS-PIVOT-01	P1	Long stop wording conflicts between description/09:21 and live example/12:13; short stop also needs an explicit frozen convention	Immediately preceding completed candle low for longs and high for shorts; preserve the conflict in the source evidence	PENDING_HOUSE_APPROVAL
BS-PIVOT-02	P2	Partial quantity at 2R is not fully pinned	Close 50% of then-open quantity at 2R	PENDING_HOUSE_APPROVAL
BS-PIVOT-03	P3	1.5R trailing, cost-to-cost and 2R partial ordering is unclear; trail reference and update rule are not specified	Cost-to-cost first at 1.5R, then activate the separately frozen trailing rule; partial at 2R	PENDING_HOUSE_APPROVAL
BS-PIVOT-04	P4	"Big candle" exit has no numerical threshold	Completed 5m candle range >= 1.5 × ATR(14)	PENDING_HOUSE_APPROVAL
BS-PIVOT-05	P5	"Far from the EMAs" has no numerical distance or reference definition	Completed close at least 1.0 × ATR(14) from the nearest of EMA(9), EMA(13) and EMA(21)	PENDING_HOUSE_APPROVAL
BS-PIVOT-06	P6	Standard Pivot formula and exact session construction are not specified	Classic floor pivots from the previous completed 05:30-to-05:30 IST session	PENDING_HOUSE_APPROVAL
BS-PIVOT-07	P7	EMA direction/alignment has no slope or separation threshold	Strict EMA(9)/EMA(13)/EMA(21) ordering plus monotonic movement across four completed 5m candles	PENDING_HOUSE_APPROVAL
BS-PIVOT-08	P8	Entry reference and order type are unstated	Next 5m candle open as reference; market execution through TASK A	PENDING_HOUSE_APPROVAL
6.1 Register closure requirements
A blocker may close only when:
1. The recommended HOUSE option is explicitly approved or replaced by another explicit HOUSE option.
2. The approved value and rationale are recorded in the task record.
3. The canonical parameter name, exact value and calculation are specified.
4. Corresponding code and test requirements are defined.
5. The distinction between source evidence and HOUSE decisions is preserved.
6. The approved value is included in the final canonical configuration and config_hash.
P3 cannot close with only an ordering decision if the trailing reference and update rule remain unspecified.
No implementation engineer may close a register item by silently selecting a default.
6.2 Additional source-completeness conditions
The supplied source review describes pivot breakout/rejection agreement but does not fully enumerate the candle-level rules for every qualifying breakout and rejection. The frozen signal specification must contain explicit, testable definitions for those setups. No trigger sequence may be invented and labelled SOURCE_PINNED.
The supplied record also does not establish a complete exchange symbol/contract mapping. Any eventual Demo activation requires a separately frozen symbol/contract specification and exchange metadata validation.
6.3 Source-status transition
source_status: BLOCKED_SOURCE remains in force until:
• P1–P8 have explicit HOUSE decisions.
• The long-stop source wording variance has an accepted, recorded disposition.
• P3 includes a complete trailing reference and update rule.
• Pivot breakout/rejection conditions are deterministic.
• The symbol/contract and session data requirements are validated.
• The approved configuration is frozen and independently reproducible.
A change to source_status: READY requires recorded approval and evidence. It cannot be inferred merely because a draft contains recommended settings.

TASK-F-EMA-PIVOT-009 — CHUNK 7
§7. Scope, non-scope and release boundaries
7.1 In scope
• Source-faithful strategy design and provenance.
• Explicit source-versus-HOUSE parameter separation.
• 5-minute EMA(9)/EMA(13)/EMA(21) signal specification.
• Standard Pivot formula and session specification after approval.
• Deterministic pivot breakout/rejection conditions.
• Long/short stop and target state-machine design.
• 1.5R trailing, cost-to-cost and 2R partial management.
• Big-candle and EMA-distance exit specification.
• TASK A authorization and Algo Service integration.
• Demo-only verification after all required decisions are approved.
• Canonical configuration and config_hash generation.
7.2 Out of scope
• Live trading or live exchange credentials.
• Mainnet endpoints or live order routing.
• Profitability, win-rate or edge validation claims.
• Optimization intended to select favourable historical parameters.
• Direct strategy-caller exchange execution.
• Unapproved pivot, EMA, candle-size, distance or trailing defaults.
• Treating promotional video claims as evidence.
7.3 Release gates
The design may progress only through these gates:
1. Source reconciliation: Preserve the source record, including the long-stop wording variance and all missing numerical definitions.
2. HOUSE approval: Approve or replace P1–P8 explicitly.
3. Signal specification: Freeze exact EMA alignment, pivot breakout/rejection and session rules.
4. Stop/management freeze: Freeze both stop conventions, trailing mechanics, partial quantity and exit thresholds.
5. Implementation verification: Test indicator parity, pivot calculation, candle timing, signals, stops, partials and exits.
6. TASK A integration verification: Prove authorization, risk sizing, Algo Service stop placement, amendments, reductions, exits and reconciliation.
7. Demo environment verification: Validate the approved symbols/contracts and demo-fapi routing.
8. Demo-only activation: Permitted only after every prior gate passes.
No gate is waived because the source title says the strategy "works every day".
§8. Acceptance criteria
AC-01 — Source fidelity
Given the verified source record, When the strategy specification is reviewed, Then it must reproduce the 5-minute timeframe, EMA(9)/EMA(13)/EMA(21), Standard Pivot designation, EMA/pivot agreement, stop descriptions and 1.5R/2R management without inventing source facts.
Evidence: Timestamped source-rule matrix with SOURCE_PINNED and HOUSE_DECISION labels.
Failure: A HOUSE value is represented as presenter-stated, or the 12:13 stop wording conflict is erased.
AC-02 — Pin approval
Given P1–P8 are recorded, When the design is submitted for approval, Then every pin must have an explicit approved value or explicit rejection/replacement decision.
Evidence: Approved pin register with decision, approver and date.
Failure: Any required value remains implied, defaulted or unapproved.
AC-03 — EMA trend determinism
Given completed 5-minute candles and the frozen EMA implementation, When a long or short candidate is evaluated, Then the approved EMA ordering and direction conditions must produce deterministic results.
Evidence: Unit tests for qualifying and non-qualifying EMA sequences.
Failure: An undefined slope, separation or trend interpretation can change the signal result.
AC-04 — Pivot setup determinism
Given frozen pivot levels and completed 5-minute candles, When a breakout or rejection setup is evaluated, Then the approved pivot trigger rules and EMA agreement conditions must produce deterministic long/short decisions.
Evidence: Tests for valid breakouts, valid rejections, failed setups and EMA/pivot disagreement.
Failure: A discretionary or unrecorded interpretation can activate a trade.
AC-05 — Stop validity
Given an approved long or short signal, When TASK A authorizes the entry, Then the approved stop price must be supplied, risk sizing must respect central limits, and the protective stop must be verified through Algo Service.
Evidence: Authorization record, Algo Service order record and position reconciliation.
Failure: A position can remain open without a verified protective stop.
AC-06 — Trailing and partial ordering
Given an approved position reaches 1.5R and subsequently 2R, When the approved P3/P2 sequence is applied, Then cost-to-cost protection, trailing activation and partial reduction must follow the frozen order and actual fills.
Evidence: Event sequence, stop amendment acknowledgements, partial fill and resulting position reconciliation.
Failure: Trailing is marked active before protection is confirmed, or a partial is inferred without a confirmed fill.
AC-07 — Qualitative exit replacement
Given the approved P4 and P5 thresholds, When a completed candle satisfies the big-candle or EMA-distance condition, Then the resulting exit must be deterministic and routed through TASK A.
Evidence: Indicator values, qualifying candle, exit request, exchange fills and flat reconciliation.
Failure: "Big" or "far" is evaluated using an undocumented discretionary threshold.
AC-08 — Risk and environment restrictions
Given any attempted activation, When the request reaches TASK A, Then the central 0.1% per-trade risk, 2% portfolio heat, 5% drawdown kill, existing 3% daily breaker, 3× leverage maximum and isolated-margin rule must remain enforced, with demo-fapi only.
Evidence: TASK A policy response, environment identity and exchange metadata validation.
Failure: Live/mainnet routing, risk-limit bypass or caller-supplied quantity authority.
AC-09 — Session and config reproducibility
Given the approved P6 formula/session and all approved parameters, When the same input candle data and configuration are processed, Then pivot levels and config_hash must be reproducible.
Evidence: Previous-session H/L/C inputs, session boundaries, pivot calculations, canonical JSON, full commit SHA, hash and independent reproduction.
Failure: Hidden timezone, formula, serialization or parameter defaults change the output.
AC-10 — Execution and protective proof
Given a Demo trade is authorized, When entry, stop, partial, trailing or exit events occur, Then each action must be evidenced through TASK A and exchange reconciliation, with protective orders retained until the position is confirmed flat.
Evidence: Authorization, order/fill identifiers, Algo Service evidence and final flat reconciliation.
Failure: Direct caller execution, unsupported stop cancellation or strategy logs used as the sole proof.

TASK-F-EMA-PIVOT-009 — CHUNK 8
§9. Required deliverables
1. Source attribution and timestamped rule matrix.
2. Approved HOUSE pin register P1–P8.
3. Canonical strategy parameter specification.
4. EMA trend/alignment and pivot breakout/rejection state-machine specification.
5. Approved Standard Pivot formula and 05:30 IST session specification.
6. Long/short stop and target state-machine specification.
7. Trailing, cost-to-cost, partial-close and exit-management specification.
8. TASK A authorization and Algo Service integration contract.
9. Test matrix covering EMA conditions, pivot setups, stop placement, 1.5R sequencing, 2R partials, big-candle/EMA-distance exits and invalidation.
10. Demo-only deployment checklist.
11. Canonical parameter JSON and reproducible config_hash after approval.
12. Evidence bundle proving risk enforcement, Demo environment, order fills, protective stops and exchange reconciliation.
§10. Final draft disposition
Current disposition: DRAFT — DESIGN ONLY — BLOCKED_SOURCE.
The source presents a 5-minute crypto strategy combining EMA(9), EMA(13), EMA(21) and Standard Pivot Points. It requires EMA direction/alignment to agree with a pivot breakout or rejection setup. The description supplies previous-candle stop references, and the reviewed management framework describes trailing from 1:1.5 and partial booking at 1:2.
The source does not fully determine the stop-candle interpretation, partial percentage, exact trailing/partial ordering, trailing mechanics, big-candle threshold, EMA-distance threshold, Standard Pivot formula/session construction, EMA trend thresholds or entry fill convention. The long-stop wording contains a specific unresolved conflict between the description/09:21 reference and the 12:13 live example.
The recommendations in P1–P8 are HOUSE proposals awaiting explicit approval. The additional breakout/rejection and symbol/contract completeness conditions must also be satisfied before implementation verification and Demo activation.
Until those decisions and release conditions are closed, this record does not authorize a frozen config, active long/short side or order activation.
Task ID status: TASK-F-EMA-PIVOT-009 remains provisional until confirmed by the coordinator.
Environment restriction: Binance USDⓈ-M Futures Demo (demo-fapi) only.
Profitability statement: No profitability, win-rate or edge claim is made or accepted by this design record.
Verification notes (my checks): (a) Task ID TASK-F-EMA-PIVOT-009 is provisional — the coordinator assigns numbering; the record itself states this in its header and §10. (b) ChatGPT delivered the draft in 4 chunks but labelled the first "Chunk 1 of 3" and the rest "of 4" — a labelling slip only; the record is complete and was consolidated unchanged into a canvas document, which I read back in full. (c) One correction was sent and applied: the §2 heading read "HOUSE-decision pins P1–P4" although the section contains P1–P8; ChatGPT corrected it to "§2. HOUSE-decision pins P1–P8" and confirmed no other changes. (d) Source facts verified against the Round 7 corrected summary in the conversation: CoinSwitch, Ahmed Ali Khan, title, URL qHVv_TUhVW4, 22 May 2026, 15:11, 14,393 views, 431 likes, 243k subscribers, 02:22 slide (5 Mins / EMA 9-13-21 / Pivots Standard), description previous-candle stop, trailing from 1:1.5, partial at 1:2, "half quantity book" stated once. The 09:21, 12:13 and 05:48 timestamps are cross-check-supplied (Gemini 2) as given in the instruction and were not independently re-read in this session; the stop conflict (description/09:21 previous candle low vs 12:13 "this candle's OR previous candle's low") is preserved unresolved. (e) Important completeness point: P3 fixes only the ordering (cost-to-cost first at 1.5R, then trailing, partial at 2R) and does NOT invent the trailing rule — §3.4, §6.1 and §6.3 all require a separately frozen trail reference/update rule before trailing can be implemented, and §6.2 adds deterministic breakout/rejection enumeration and a symbol/contract mapping as release-completeness conditions. Unlike the MFI record, no symbol pin was set; symbol/contract mapping is a §6.2/§6.3 release condition instead. (f) No correction was needed on any decision-critical content. No sign-in was requested on chatgpt.com; no credentials entered. Thinking mode stayed ON throughout. Both records are in the ChatGPT conversation (tab t21); the MFI YouTube page remains open in tab t25.
