# TASK-STRAT-IMPL-SAR200EMA-001 — implementation record (ChatGPT lane 0330388d)
Filed: 2026-12-06 (IST, main chat). Authored from Round 16 research v1 (Parabolic SAR + 200 EMA, Data Trader rr8gRzM4Ngk). SOURCE rules R-01..R-15 with timestamps; HOUSE/PIN decisions labelled (PIN-1 close, PIN-2 no trailing, PIN-3 variant flip exit, PIN-5 15m); divergence strategy scoped OUT. Status: DRAFT, claimable false — its Gemini gate is running separately.

# TASK-STANDARD-v1 RECORD
## TASK-STRAT-IMPL-SAR200EMA-001

---

## 1. IDENTITY

- **task_id:** TASK-STRAT-IMPL-SAR200EMA-001
- **title:** Implement the Round 16 winner — Parabolic SAR + 200 EMA strategy (video rr8gRzM4Ngk, Data Trader)
- **record_type:** TASK-STANDARD-v1 implementation record
- **target_host:** Stratex-Server
- **scoreboard_tier:** P0_SCOREBOARD
- **created_at:** 2026-12-06
- **recreation_batch:** RECREATE-SURGE-2026-12-05
- **lifecycle_status:** DRAFT
- **claimable:** false
- **production_verified:** false
- **demo_only:** true — demo only; never promise profit; performance figures in sources are CLAIMs, not facts.

## 2. LINEAGE AND PROVENANCE

- **Parent research:** Round 16 Full Research v1 — Parabolic SAR + 200 EMA, video rr8gRzM4Ngk, produced in this conversation on 2026-12-06.
- **Source video:** "BEST Parabolic SAR Indicator Strategy for Daytrading Crypto, Forex & Stocks (High Profit Strategy)" — Data Trader (verified), video ID rr8gRzM4Ngk, published 3 September 2021, duration 10:54, https://www.youtube.com/watch?v=rr8gRzM4Ngk
- **Round 16 lineage:** Ranked #1 in the Round 16 shortlist, ahead of (2) MACD + 200 EMA — rf_EQvubKlk by TradingLab, and (3) Keltner Channel strong-trend — iAgRoQFIqVE by TopDogTrading. An independent Gemini cross-check PASSED all three WITH CORRECTIONS and confirmed #1 as the winner. This record implements the WINNER ONLY.
- **Provenance statement:** This record was authored 2026-12-06 from the Round 16 research v1 named above; it is NOT re-authored from the Dec-4 design sources. Fidelity to the VIDEO is via the research's timestamped pins (P01–P26 in the research v1). Every rule in this record carries its research pin and its label — SOURCE, HOUSE/PIN, or UNRESOLVED — exactly as in the research v1. No rule has been re-sourced, re-timestamped, or silently re-labelled in this record. The 1.5× take-profit pin was re-verified against the transcript in this continuation (00:06:15, 00:08:54, 00:09:32).
- **Research evidence base carried forward:** full timestamped transcript 00:00:00–00:10:53 (YouTubeToTranscript.com, timestamps ON, cross-checked word-for-word against YouTube's native transcript); video frames sampled at 3:22, 4:22–4:47, 5:32, 6:41, 7:11 and 8:31; video description read in full; FRIDAY x Claude x ChatGPT connector attempted (bridge endpoint https://friday-universe.duckdns.org/bridge/mcp — no YouTube transcript-fetch tool exposed; metadata only).

## 3. OWNERSHIP

- **Owner (role):** Stratex Strategy Research — coordinator / house
- **Implementer:** Stratex-Server implementation owner (to be assigned at build start; no individual is named in this record)
- **Reviewer:** Stratex coordinator (must verify pin labels against the research v1 before this record leaves DRAFT)
- **Accountability:** The owner is accountable for (a) keeping SOURCE / HOUSE/PIN / UNRESOLVED labels intact through implementation, (b) keeping the blocked_source_register open until a pin is closed by a named house decision, and (c) not promoting this record past DRAFT until the acceptance criteria in §8 pass with captured evidence.

## 4. PROBLEM / OUTCOME

- **Problem:** The Round 16 winner — Parabolic SAR + 200 EMA from video rr8gRzM4Ngk — exists only as a researched, timestamped rule set (research v1). It has no deterministic, codeable implementation on Stratex-Server, no wired house risk controls, and no sandbox proof. Several of its rules are UNRESOLVED in the source (which price is compared with the 200 EMA; entry confirmation; numeric SAR settings; timeframe; stop fixed-vs-trailing ambiguity), so an implementation that silently filled those gaps would not be a faithful implementation of the video.
- **Outcome (definition of done for this task):** A deterministic implementation of the Parabolic SAR + 200 EMA strategy on Stratex-Server, in the P0_SCOREBOARD tier, that:
  1. implements every SOURCE rule in §6 exactly as pinned in the research v1;
  2. implements every HOUSE/PIN decision in §6 labelled as a house decision, never as source;
  3. leaves every UNRESOLVED item in the blocked_source_register (§10) and does not code it as if it were source;
  4. uses the primary exit P14 (stop at SAR + take-profit 1.5× stop distance) and treats the opposite-SAR-flip exit only as the named variant VARIANT-EXIT-FLIP (PIN-3);
  5. wires in the house risk controls (0.1% per trade, heat cap 2%, daily breaker 3%, leverage ≤3x, demo only);
  6. passes every acceptance criterion in §8 in SANDBOX_LIVE proof, with evidence captured under the five evidence keys in §12 — all currently EVIDENCE-PENDING.
- **Non-outcome:** This task does not prove the strategy is profitable, does not produce a win rate, and does not authorise live trading. Any performance figure encountered is a CLAIM from the video, not a fact and not a target.

## 5. SCOPE

### 5.1 Scope IN

- Indicators: Parabolic SAR (platform default settings) + 200-period EMA (research P01, P02).
- Trend filter: price vs. 200 EMA, long-term up/down (P05, P06), with the comparison price fixed by HOUSE/PIN PIN-1: candle CLOSE (P07).
- Long entry (P08) and short entry (P09), trend-aligned only, with entry confirmation fixed by the HOUSE/PIN choice adopted from research P10 (see §6, PIN-H10).
- Primary exit: stop-loss at the Parabolic SAR at entry + take-profit at 1.5× stop-loss distance, exit on whichever is hit first (P14–P17).
- Named variant only: VARIANT-EXIT-FLIP — exit on the opposite SAR flip (P18, PIN-3) — recorded, separately flag-gated, never the primary exit.
- House risk controls: 0.1% risk per trade, heat cap 2%, daily breaker 3%, max leverage 3x, demo only (P23).
- Timeframe: 15-minute, as a HOUSE/PIN adaptation (PIN-5), on the forex instruments demonstrated in the video (P21, P22).
- Deterministic, reproducible implementation: same inputs produce the same signals, stops, targets and sizes; all house choices logged with their pin labels.
- SANDBOX_LIVE proof on Stratex-Server (§11) and evidence capture under §12.

### 5.2 Scope OUT

- **Parabolic SAR divergence strategy (research P24) — SCOPE OUT.** It is a SEPARATE strategy in the same video (7:06–9:35: line chart, divergence definition, bullish/bearish divergence, confirmation by SAR switch, SL at SAR, TP 1.5× SL). It is not part of the winner and must not be merged into the entry rules of this record. A divergence implementation, if ever wanted, is a separate task with its own record.
- **Naive SAR-only entry (research P12) — SCOPE OUT as an entry rule.** Dot-switches-below = long / above = short with no EMA filter is the beginner strategy the video criticises (1:54–2:08, problems at 2:08–3:44). It must not be implemented as an entry mode in this record.
- **Trailing stop — SCOPE OUT of the primary implementation (PIN-2).** A trailing stop is HOUSE/PIN if used at all; it is not a source rule. It is deleted from the primary specification. A trailing variant may only be added later as a separately named, separately gated HOUSE/PIN variant.
- **Stop discretion (research P20) — SCOPE OUT of the tested implementation (PIN-4).** "Adjust it depending on your personal risk tolerance" (6:35–6:53) is recorded as a SOURCE statement, but it is unquantified and is NOT implemented. The implementation tests stop-at-SAR only.
- **Range filter — SCOPE OUT; do not invent one (research P13).** The video states SAR "only works on trending markets" and gives many false signals in a range (2:08–3:05), but gives no ranging-market definition, ATR, ADX or chop threshold. No range filter is to be coded. The 200 EMA filter is the video's only stated answer to the ranging problem.
- **SAR dot-distance as a filter (research P04) — SCOPE OUT as a coded filter.** Dot-to-candle distance "reflects how strong the trend is" (1:06–1:14) is qualitative only; no threshold is given. It must not be coded as an entry or exit condition.
- **Crypto and stocks as implemented universes — SCOPE OUT as demonstrated scope.** The title claims "Crypto, Forex & Stocks", but the charts shown are forex only (AUD/JPY, USD/JPY, EUR/JPY). Crypto/stock extension is an extrapolation of a title CLAIM, not a demonstrated rule, and is not part of this implementation.
- **Live trading, real money, real brokerage connection — SCOPE OUT.** Demo only.
- **Backtest-result claims, win-rate claims, profit claims — SCOPE OUT.** No performance target is set by this record; the video gives no numeric win rate or return (see §9, research §6).
- **The MediaFire Excel backtesting sheet linked in the video description — SCOPE OUT.** Mentioned in the description; no results are in the video or description; the sheet was not downloaded or verified in the research v1 and is not a dependency of this record.

## 6. RULE SET CARRIED FROM RESEARCH v1 — SOURCE RULES AND HOUSE DECISIONS

Labels are carried verbatim from the research v1. SOURCE = presenter says/shows it, with timestamp. HOUSE/PIN = house/coordinator decision, never source. UNRESOLVED = not pinned by the video; listed in the blocked_source_register (§10).

### 6.1 SOURCE rules (implement as rules)

- **R-01 [P01 — SOURCE]:** Indicators are Parabolic SAR + 200-period EMA. "You need to combine the parabolic SAR with another indicator that can detect the long term trend … an example of that would be the 200 period exponential moving average" — 3:35–3:52. No other indicator is part of the winner.
- **R-02 [P02 — SOURCE, wording only]:** Parabolic SAR settings: "leave it as is, use the default settings" — 0:36–0:43. The numeric values are NOT source (see B-01 in §10).
- **R-03 [P03 — SOURCE]:** SAR dot below the candle = uptrend; dot above the candle = downtrend — 0:50–1:06.
- **R-04 [P05 — SOURCE]:** Trend filter, long side: price above the 200 EMA = long-term trend up — 3:52–4:09.
- **R-05 [P06 — SOURCE]:** Trend filter, short side: price below the 200 EMA = long-term trend down — 4:02–4:09.
- **R-06 [P08 — SOURCE]:** LONG entry: price above 200 EMA AND Parabolic SAR flips/moves below the candle, then take a long — 4:36–4:52. On-screen "Long/Buy" at 4:47 (AUD/JPY frame).
- **R-07 [P09 — SOURCE]:** SHORT entry: price below 200 EMA AND Parabolic SAR flips/moves above the candle, then take a short — 4:18–4:36.
- **R-08 [P11 — SOURCE, by construction]:** Only trend-aligned entries. The strategy is to "wait for the parabolic SAR to show the same signal as the long-term trend" — 4:09–4:18. No long against a down filter; no short against an up filter.
- **R-09 [P14 — SOURCE]:** PRIMARY EXIT: set the stop-loss at the Parabolic SAR and the take-profit at 1.5 times the stop-loss; "let your trades run until the price hits one of the target" — 5:56–6:28. Exit on whichever is hit first.
- **R-10 [P15 — SOURCE]:** Stop-loss, long: at the Parabolic SAR, below the entry candle — "if you enter a long position you set your stop loss below here at parabolic SAR" — 6:03–6:12 (EUR/JPY 1h chart, frame 6:41). No buffer or offset is stated.
- **R-11 [P16 — SOURCE in the video as a whole / symmetry in the main section]:** Stop-loss, short: at the Parabolic SAR, above the entry candle. Spoken for a short in the divergence section — "for your stop loss you can place it at the parabolic SAR" — 9:28–9:35; in the main section it rests on symmetry with R-10, not on a separately spoken short example. Record that basis in code comments.
- **R-12 [P17 — SOURCE]:** Take-profit: 1.5 times the stop-loss — 6:12–6:20; repeated 8:45–8:52 and 9:28–9:35. Read as 1.5× the stop-loss DISTANCE (entry − SL long; SL − entry short). That distance arithmetic is an interpretation, not a spoken formula; label it as such in code.
- **R-13 [P18 — SOURCE as a common method, REJECTED by the presenter]:** Exit on the opposite SAR flip — "let the trades run until the parabolic SAR switches positions so once it switches you can exit your trade" — 5:26–5:40 — is REJECTED because "the price had already made a significant downwards movement before the parabolic SAR displayed the exit signal meaning that you already lost a portion of your profits because of the late exit signal" — 5:40–5:56. It is VARIANT-EXIT-FLIP only (see H-04).
- **R-14 [P20 — SOURCE statement, NOT implemented]:** Stop discretion: if the SAR is "placed too far from the candle … you'll be risking a huge amount if the trade ends up being a loss so … you can just adjust it depending on your personal risk tolerance" — 6:28–6:53. Recorded; excluded from the tested implementation by PIN-4 (H-05).
- **R-15 [P13 — SOURCE warning]:** SAR "only works on trending markets"; in a ranging market it "will display many false signals" and "every signal that the indicator displays on this ranging market ends up being a loss" — 2:08–3:05. Warning only; no codeable filter exists (see B-03).

### 6.2 HOUSE/PIN decisions (house decisions, never source)

- **H-01 [PIN-1 — HOUSE/PIN]:** "Close vs price" for the trend filter. The video says only "the price is above / below the 200 EMA" (R-04/R-05) and never pins which price. HOUSE DECISION: compare the candle CLOSE with the 200 EMA. `trend_up = close > ema200`; `trend_down = close < ema200`; on equality, no signal. Label HOUSE/PIN wherever used.
- **H-02 [PIN-5 — HOUSE/PIN]:** Timeframe 15-minute. The video never states a timeframe in speech; its charts show "1", 1h and 2h. HOUSE DECISION: implement and test on 15-minute bars. The video's worked-example chart was recorded in the assignment as EUR/JPY 45-minute; that 45-minute value was NOT confirmed in the research v1's six sampled frames (EUR/JPY 1h at 6:41/7:11 and 2h at 3:22; USD/JPY 1h; AUD/JPY "1") and must not be presented as a verified SOURCE fact. The 15-minute choice stands as HOUSE/PIN either way.
- **H-03 [PIN-2 — HOUSE/PIN]:** Trailing stop. A trailing stop is HOUSE/PIN if used at all; it is not a source rule. DECISION for this record: DELETE it from the primary specification. No stop movement after entry. A trailing variant may only be added later as a separately named, separately gated HOUSE/PIN variant.
- **H-04 [PIN-3 — HOUSE/PIN]:** Opposite-SAR-flip exit is the video's REJECTED exit. DECISION: demote it to the named variant VARIANT-EXIT-FLIP, flag-gated OFF by default, never the primary exit. A run that uses it must be labelled as the variant run, not as the winner's run.
- **H-05 [PIN-4 — HOUSE/PIN]:** Stop discretion is recorded (R-14); the implementation tests stop-at-SAR only. DECISION: no discretionary stop adjustment is coded. A wide SAR stop is handled by position sizing under the house risk rule (smaller size), not by moving the stop.
- **H-06 [P10 — HOUSE/PIN, adopting the research v1 recommended choice]:** Entry confirmation. The video says "wait for it to go above / below the candle … once this happens you take a [long/short] position" (4:18–4:52) and never says "wait for the candle to close" or "enter intrabar". HOUSE DECISION (adopted): evaluate the filter and the SAR on a CLOSED bar and enter at the NEXT bar's open. An intrabar version is a different implementation and must be named as such if ever built.
- **H-07 [House risk — HOUSE/PIN, always]:** 0.1% risk per trade; heat cap 2%; daily breaker 3%; max leverage 3x; demo only. No risk percentage, position-size formula, heat, breaker or leverage is stated in the video. Position size = (0.1% × demo equity) / stop distance, subject to the heat cap, daily breaker and leverage cap. This formula is a house construction.
- **H-08 [P22 — HOUSE/PIN]:** Instrument universe for the implementation: forex JPY pairs as demonstrated (AUD/JPY, USD/JPY, EUR/JPY), 15-minute, OANDA/TradingView data as shown. The title's "Crypto, Forex & Stocks" is a CLAIM, not a demonstrated universe; crypto/stock extension is not in this record.
- **H-09 [P25 — HOUSE/PIN assumption]:** One position per instrument at a time; take every qualifying signal while flat; no pyramiding. The video states none of these; this is an explicit house assumption, recorded here so a test can be reproduced.
- **H-10 [P15/P19 — HOUSE/PIN reading]:** The stop is the SAR value AT ENTRY (fixed). The video says "set a stop loss at the parabolic SAR itself" and "let your trades run until the price hits one of the target" (5:56–6:28) but does not say "do not move it" or "move it with the SAR". DECISION: fixed at entry. Updating the stop to each new SAR dot would be a trailing stop and falls under H-03.

## 7. SIZING

- **Sizing band: L (Large)**
- **Rationale:** This is not a single-indicator port. It is a multi-component build with ambiguity that must be resolved in code and in proof: (1) two indicators with a platform-default dependency (SAR defaults, EMA 200); (2) a two-step entry (filter + flip) with a house confirmation rule that must be implemented and labelled; (3) a two-leg exit (fixed SAR stop + 1.5× target) plus a separately gated rejected-exit variant that must be kept out of the primary path; (4) a full house risk engine (per-trade risk, heat cap, daily breaker, leverage cap, demo-only guard) that does not exist in the source and must be built from scratch; (5) determinism/reproducibility requirements and a SANDBOX_LIVE proof run with evidence capture under five evidence keys; (6) a blocked_source_register that must stay open and be honoured through build and review. A band M would understate the risk-engine work, the variant gating, and the proof/evidence work. Band L is proposed on that basis; the coordinator may re-band only with a written rationale recorded against this record.
- **What band L does NOT include:** the divergence strategy (P24, scoped out), a trailing-stop variant, a range filter, crypto/stock universes, or live trading — each of those would be separate sizing.

## 8. IMPLEMENTATION APPROACH

1. **Pin-lock first.** Freeze §6 (R-01–R-15, H-01–H-10) and §10 (blocked_source_register) as the build specification. No implementation change may re-label a HOUSE/PIN item as SOURCE or fill an UNRESOLVED item without a new, written house decision recorded against this record.
2. **Indicators.** Implement Parabolic SAR at platform default settings (record the numeric defaults as platform defaults, not source — see B-01) and EMA(close, 200). Log indicator values per bar for audit.
3. **Signal engine (closed-bar, H-06).** On each closed 15-minute bar (H-02): compute `trend_up / trend_down` from close vs. EMA200 (H-01); detect a SAR flip to below the candle (long) or above the candle (short) — SAR below = SAR < bar low; SAR above = SAR > bar high. Enter at the next bar's open only when filter and flip agree (R-06/R-07/R-08). One position per instrument at a time (H-09).
4. **Order / exit engine (primary only).** On entry, set SL = SAR value at the entry bar (R-10/R-11, H-10, fixed) and TP = entry ± 1.5 × stop distance (R-12). Exit on the first touch of SL or TP (R-09). VARIANT-EXIT-FLIP (H-04) is implemented only behind a flag that defaults OFF and is excluded from the primary run.
5. **Risk engine (H-07).** Size every trade at 0.1% of demo equity / stop distance; enforce heat cap 2% across open risk, daily breaker 3% (halt new entries for the day), leverage ≤3x, demo-only mode. If stop distance ≤ 0 or the house risk rule cannot size the trade, skip the trade and log the skip.
6. **Guards.** Reject: entries against the filter; SAR-only entries; trailing-stop updates; discretionary stop moves; flip exits in the primary run. Each rejection is logged with the pin that forbids it.
7. **Proof.** Run the SANDBOX_LIVE proof route in §11 on Stratex-Server; capture evidence under §12; keep this record DRAFT (claimable false, production_verified false) until every acceptance criterion in §8 passes with evidence.

**Codeable specification (pseudocode, carried from research v1 §4, with house labels)**
```
# HOUSE/PIN: timeframe 15m (H-02); close vs EMA (H-01); closed-bar entry at next open (H-06)
per closed 15m bar, per instrument (forex JPY pairs, H-08):
  ema200 = EMA(close, 200)                 # SOURCE: 200-period EMA
  sar    = ParabolicSAR(default)           # SOURCE: "default settings"; numbers = platform default, not source (B-01)
  trend_up   = close > ema200              # SOURCE P05; comparison price HOUSE/PIN H-01
  trend_down = close < ema200              # SOURCE P06; comparison price HOUSE/PIN H-01
  sar_below = sar < bar_low                 # SOURCE P03
  sar_above = sar > bar_high                # SOURCE P03
  IF trend_up AND sar flips to sar_below:   enter LONG at next bar open    # SOURCE P08
  IF trend_down AND sar flips to sar_above: enter SHORT at next bar open   # SOURCE P09
  long:  sl = sar_at_entry; risk = entry - sl; tp = entry + 1.5 * risk     # SOURCE P15/P17
  short: sl = sar_at_entry; risk = sl - entry; tp = entry - 1.5 * risk     # SOURCE P16/P17
  exit on first touch of sl or tp            # SOURCE P14; NO flip exit (H-04), NO trailing (H-03)
  size = (0.1% * equity) / risk, capped by heat 2%, breaker 3%, leverage 3x, demo only  # HOUSE H-07
```

## 9. ACCEPTANCE CRITERIA

Each criterion has all 8 fields: ac_id / description / given / when / then / measurable_assertion / evidence_to_capture / failure_condition.

### AC-01 — Indicators present: Parabolic SAR (default) + 200 EMA
- **ac_id:** AC-01
- **description:** The implementation loads exactly the two SOURCE indicators — Parabolic SAR at platform default settings and a 200-period EMA — and no other indicator drives signals.
- **given:** A clean Stratex-Server sandbox with the implementation deployed and the research v1 pins loaded.
- **when:** The implementer inspects the indicator configuration and starts a sandbox run.
- **then:** The run uses Parabolic SAR (default) and EMA(200) only; no RSI, MACD, volume or ATR indicator influences entries or exits.
- **measurable_assertion:** Indicator list == {Parabolic SAR (default), EMA(200)}; EMA period == 200 on every instrument; SAR configuration is recorded as "platform default" with a note that the numeric AF values are not stated in the video (B-01).
- **evidence_to_capture:** Configuration dump / code listing showing indicator list, EMA period, and the SAR default note.
- **failure_condition:** Any third signal indicator is present, EMA period != 200, or SAR numeric values are presented as a SOURCE statement from the video.

### AC-02 — Trend filter uses CLOSE vs. 200 EMA (PIN-1, HOUSE/PIN)
- **ac_id:** AC-02
- **description:** The 200 EMA trend filter compares the candle CLOSE with the 200 EMA, labelled HOUSE/PIN (PIN-1), never as source.
- **given:** The signal engine from AC-01 on 15-minute bars.
- **when:** A bar closes with close above the EMA200, below it, and equal to it (three cases, synthetic or historical).
- **then:** trend_up is true only when close > EMA200; trend_down only when close < EMA200; no signal on equality.
- **measurable_assertion:** In all three cases the filter output matches the close comparison exactly (100% of checked bars); the code and the run log label the comparison "HOUSE/PIN PIN-1".
- **evidence_to_capture:** Filter test log for the three cases, plus the code line / log line carrying the HOUSE/PIN label.
- **failure_condition:** The filter uses open, high, low or intrabar price; or the comparison is labelled or documented as a SOURCE rule.

### AC-03 — Long entry: filter up AND SAR flips below the candle
- **ac_id:** AC-03
- **description:** A long is entered only when price (close) is above the 200 EMA and the SAR flips/moves below the candle, per research P08 (4:36–4:52).
- **given:** A sandbox series in which (a) close > EMA200 and the SAR flips below, (b) close > EMA200 but the SAR stays above, and (c) the SAR flips below while close < EMA200.
- **when:** Each case is replayed through the signal engine.
- **then:** A long is entered only in case (a), at the next bar's open (H-06); no long in (b) or (c).
- **measurable_assertion:** Long entries == 1 in case (a), 0 in cases (b) and (c); entry bar == first bar after the qualifying closed bar.
- **evidence_to_capture:** Entry log with bar timestamps, filter state, SAR side and entry price for all three cases.
- **failure_condition:** A long is entered in case (b) or (c), or the entry is taken intrabar before the bar closes.

### AC-04 — Short entry: filter down AND SAR flips above the candle
- **ac_id:** AC-04
- **description:** A short is entered only when price (close) is below the 200 EMA and the SAR flips/moves above the candle, per research P09 (4:18–4:36).
- **given:** A sandbox series in which (a) close < EMA200 and the SAR flips above, (b) close < EMA200 but the SAR stays below, and (c) the SAR flips above while close > EMA200.
- **when:** Each case is replayed through the signal engine.
- **then:** A short is entered only in case (a), at the next bar's open (H-06); no short in (b) or (c).
- **measurable_assertion:** Short entries == 1 in case (a), 0 in cases (b) and (c); entry bar == first bar after the qualifying closed bar.
- **evidence_to_capture:** Entry log with bar timestamps, filter state, SAR side and entry price for all three cases.
- **failure_condition:** A short is entered in case (b) or (c), or the entry is taken intrabar before the bar closes.

### AC-05 — Entry confirmation is the adopted HOUSE/PIN closed-bar rule (P10)
- **ac_id:** AC-05
- **description:** Entry confirmation follows the adopted house choice (H-06): evaluate on a CLOSED bar, enter at the next bar's open. The video does not state a confirmation rule (research P10 UNRESOLVED).
- **given:** A sandbox series in which the SAR flips intrabar but the bar closes with the SAR back on the other side.
- **when:** The bar is replayed intrabar and then to its close.
- **then:** No entry is taken on the intrabar flip; an entry is taken only if the SAR is still on the trend side at the bar's close.
- **measurable_assertion:** Entries on intrabar-only flips == 0; entries on closed-bar flips == 1 per qualifying flip; the confirmation rule is labelled HOUSE/PIN in code and logs.
- **evidence_to_capture:** Intrabar vs. close comparison log for the test series, plus the code comment carrying the HOUSE/PIN label and the P10 UNRESOLVED reference.
- **failure_condition:** An entry is taken intrabar, or the confirmation rule is documented as a SOURCE rule from the video.

### AC-06 — Primary exit: stop at SAR + TP 1.5× stop distance, first touch wins
- **ac_id:** AC-06
- **description:** Every primary trade exits on the first touch of either its stop-loss (at the entry-time SAR) or its take-profit (1.5× the stop distance), per research P14–P17 (5:56–6:28).
- **given:** A long and a short position opened under AC-03/AC-04, each with SL = entry-time SAR and TP = entry ± 1.5 × stop distance.
- **when:** Price is replayed so that (a) the stop is touched first, (b) the target is touched first, for each direction.
- **then:** The trade closes at the SL in (a) and at the TP in (b); no trade remains open after either level is touched.
- **measurable_assertion:** Exit price == SL in all (a) cases and == TP in all (b) cases (within the sandbox's stated tick/slippage handling, recorded in the log); TP distance / SL distance == 1.5 in every trade.
- **evidence_to_capture:** Trade ledger showing entry, SL, TP, exit price, exit reason (SL/TP) and the 1.5 ratio for each test trade.
- **failure_condition:** A trade exits at any other price, the TP/SL ratio != 1.5, or a trade stays open after SL or TP is touched.

### AC-07 — Opposite-SAR-flip exit is a named VARIANT only, never the primary (PIN-3)
- **ac_id:** AC-07
- **description:** The opposite-SAR-flip exit (research P18, 5:09–5:56) is the video's REJECTED exit and exists only as the named variant VARIANT-EXIT-FLIP, flag-gated OFF by default.
- **given:** The primary implementation from AC-06, with the variant flag at its default.
- **when:** A primary trade is replayed through an opposite SAR flip that occurs before SL or TP is touched.
- **then:** The primary trade does NOT exit on the flip; it remains open until SL or TP is touched. The variant, if enabled in a separate labelled run, exits on the flip and that run is labelled VARIANT-EXIT-FLIP.
- **measurable_assertion:** Primary-run exits on a flip == 0; variant flag default == OFF; any variant run is labelled VARIANT-EXIT-FLIP in its log and output.
- **evidence_to_capture:** Primary-run log showing a flip with no exit, plus the flag default and the variant-run label (if a variant run is executed).
- **failure_condition:** The primary run exits on a flip, the variant flag defaults ON, or a variant run is reported as the winner's (primary) result.

### AC-08 — No trailing stop in the primary (PIN-2)
- **ac_id:** AC-08
- **description:** No trailing stop is used in the primary implementation. The stop is fixed at the entry-time SAR value (H-10); a trailing stop is not a source rule (PIN-2).
- **given:** An open primary trade in which the SAR moves after entry.
- **when:** Subsequent bars print new SAR values while the trade is open.
- **then:** The stop-loss remains at the entry-time SAR value; it is not updated to any later SAR value.
- **measurable_assertion:** SL value after entry == SL value at entry in 100% of checked bars; stop-update events == 0 in the primary run.
- **evidence_to_capture:** Stop-history log for the open trade, showing a constant SL while SAR values change.
- **failure_condition:** The stop is moved to a later SAR value in the primary run, or a trailing stop is described as a SOURCE rule.

### AC-09 — Stop discretion is NOT implemented (PIN-4)
- **ac_id:** AC-09
- **description:** The presenter's discretionary stop adjustment (research P20, 6:28–6:53 — "adjust it depending on your personal risk tolerance") is recorded but NOT coded; the implementation tests stop-at-SAR only (PIN-4).
- **given:** An open trade whose entry-time SAR is far from the entry candle (wide stop distance).
- **when:** The trade is managed to its SL or TP.
- **then:** The stop is not moved or narrowed by any discretion rule; the wide distance is handled only by smaller position sizing under H-07.
- **measurable_assertion:** Stop-move events == 0 for wide-stop trades; position size for a wide-stop trade < position size for an otherwise identical narrow-stop trade at the same equity (size scales inversely with stop distance).
- **evidence_to_capture:** Wide-stop trade log showing an unmoved SL and the computed size, plus a code search showing no discretionary-adjustment rule.
- **failure_condition:** Any discretionary stop adjustment is coded or applied, or a wide stop is silently narrowed.

### AC-10 — Timeframe is the 15-minute HOUSE/PIN adaptation (PIN-5)
- **ac_id:** AC-10
- **description:** The implementation runs on 15-minute bars as a HOUSE/PIN adaptation (PIN-5). The video does not state a timeframe; its charts show "1", 1h and 2h.
- **given:** The deployed implementation and its configuration.
- **when:** The implementer inspects the bar configuration and the documentation.
- **then:** Bar timeframe == 15 minutes; the documentation labels 15-minute as HOUSE/PIN and does not present 45-minute (or any other timeframe) as a verified SOURCE fact.
- **measurable_assertion:** Configured timeframe == 15m on every instrument; documentation contains the HOUSE/PIN label for the timeframe and the P21 verification flag (45-minute not confirmed in the research v1's sampled frames).
- **evidence_to_capture:** Configuration dump showing 15m, plus the documentation passage carrying the HOUSE/PIN label and the verification flag.
- **failure_condition:** The timeframe is a different value, or any timeframe is documented as a SOURCE rule from the video.

### AC-11 — House risk controls are wired in (0.1% / 2% / 3% / ≤3x, demo only)
- **ac_id:** AC-11
- **description:** House risk is enforced on every trade: 0.1% risk per trade, heat cap 2%, daily breaker 3%, max leverage 3x, demo only (H-07). No risk rule exists in the video.
- **given:** A demo sandbox account with known equity and a series of qualifying signals, including enough signals to test the heat cap and a losing day to test the breaker.
- **when:** Trades are sized and executed through the risk engine.
- **then:** Each trade risks 0.1% of equity; total open risk never exceeds 2%; after a −3% day no new entries are taken that day; leverage never exceeds 3x; no live-trading path is enabled.
- **measurable_assertion:** Per-trade risk == 0.1% of equity (± rounding as recorded); max open heat ≤ 2%; entries after the daily −3% breaker == 0; max leverage ≤ 3x; live-mode flag == off.
- **evidence_to_capture:** Risk-engine log showing per-trade size/risk, heat over time, breaker trigger and halt, leverage per trade, and the demo-only flag.
- **failure_condition:** Any trade risks more than 0.1%, heat exceeds 2%, entries occur after the breaker, leverage exceeds 3x, or a live-trading path is enabled.

### AC-12 — No divergence strategy, no SAR-only entry, no range filter, no dot-distance filter
- **ac_id:** AC-12
- **description:** The scoped-out items stay out: no Parabolic SAR divergence condition (P24), no SAR-only entry (P12), no invented range filter (P13), no dot-distance threshold (P04).
- **given:** The deployed implementation and its code.
- **when:** A reviewer searches the code and the signal logic for divergence, SAR-only, range-filter and dot-distance conditions.
- **then:** None of those conditions exists in the signal or exit logic; the only entry conditions are R-06/R-07 with R-08, and the only primary exit conditions are R-09–R-12.
- **measurable_assertion:** Code search hits for divergence / SAR-only / range-filter / dot-distance conditions == 0 in the primary path; entry-condition count == 2 (long, short) as specified in §8.
- **evidence_to_capture:** Code-search results and a reviewer sign-off listing the searched terms and the zero-hit result.
- **failure_condition:** Any scoped-out condition is present in the primary path, or is present without a separate HOUSE/PIN variant record.

### AC-13 — Determinism and reproducibility
- **ac_id:** AC-13
- **description:** The implementation is deterministic: the same inputs produce the same signals, stops, targets and sizes.
- **given:** A fixed historical data set and fixed configuration on Stratex-Server.
- **when:** The same backtest / sandbox replay is run twice.
- **then:** Both runs produce identical trade lists (instruments, entry/exit bars and prices, SL/TP, sizes, exit reasons).
- **measurable_assertion:** Trade-list diff between the two runs == empty (0 differing trades).
- **evidence_to_capture:** Both run outputs (trade ledgers) and the diff result.
- **failure_condition:** Any difference between the two runs that is not explained by a recorded configuration change.

### AC-14 — Blocked source register is honoured; nothing UNRESOLVED is silently filled
- **ac_id:** AC-14
- **description:** Every UNRESOLVED item in the blocked_source_register (§10) remains unfilled as source; any closure is by a named, written house decision recorded against this record.
- **given:** The blocked_source_register (§10) and the implementation code and documentation.
- **when:** A reviewer traces each blocked item (B-01–B-07) into the code and docs.
- **then:** No blocked item appears in code or docs as a SOURCE rule; each item is either still open in the register or closed by a named house decision with its pin label.
- **measurable_assertion:** Blocked items presented as SOURCE == 0; blocked items with a named house closure or still-open status == 7 of 7.
- **evidence_to_capture:** Traceability matrix mapping B-01–B-07 to code/docs lines and to their register status.
- **failure_condition:** Any blocked item is coded or documented as source, or is filled without a recorded house decision.

### AC-15 — Demo-only and no profit promise
- **ac_id:** AC-15
- **description:** The implementation runs demo-only and makes no profit promise; every performance figure is treated as a CLAIM, not a fact.
- **given:** The deployed implementation, its user-facing output and its documentation.
- **when:** The implementer and reviewer inspect the run mode, the output and the docs.
- **then:** Demo-only mode is enforced; no output states or implies a win rate, return or profit for this strategy; the video's "high win rate" / "High Profit Strategy" wording is labelled CLAIM wherever it appears.
- **measurable_assertion:** Live-mode flag == off; occurrences of an unlabelled profit/win-rate claim in output or docs == 0.
- **evidence_to_capture:** Mode flag, output sample, and the docs passage labelling performance claims as CLAIMs.
- **failure_condition:** Live mode is enabled, or any output or doc presents a performance claim as a fact or a promise.

## 10. BLOCKED_SOURCE_REGISTER — UNRESOLVED ITEMS, NEVER SILENTLY FILLED

| ID | Item (research pin) | Status | What is blocked and what must happen |
|---|---|---|---|
| B-01 | P02 — SAR numeric settings: AF start 0.02 / increment 0.02 / max 0.2 | OPEN — platform default, labelled not-source | The video says only "default settings" (0:36–0:43). The numbers are the standard TradingView Parabolic SAR defaults, not spoken words. Implementation may use the platform default, but must label the numbers as platform default, not SOURCE. Closure requires a written note, not a re-reading of the video. |
| B-02 | P04 — SAR dot-distance as a trend-strength filter | OPEN — qualitative only, NOT a coded filter | "The further the dot is away from the candle the stronger the trend" (1:06–1:14) gives no threshold. No distance/ratio filter may be coded as source. Closure requires a named HOUSE/PIN threshold, recorded as house, if ever wanted. |
| B-03 | P13 — No range filter exists in the source | OPEN — scoped OUT, do not invent one | SAR "only works on trending markets" (2:08–3:05) but no ranging definition or threshold is given. No ATR/ADX/chop filter may be invented and called source. The 200 EMA filter is the video's only stated answer. |
| B-04 | P15/P19 — Stop fixed-at-entry vs. trailing ambiguity | OPEN as a source question; CLOSED for implementation by H-10 | The video does not say "do not move it" or "move it with the SAR". For this record the stop is FIXED at the entry-time SAR (H-10, HOUSE/PIN reading). A trailing reading remains a separate HOUSE/PIN variant (H-03), not a source closure. |
| B-05 | P10 — Entry confirmation (candle close vs. intrabar) | CLOSED for implementation by H-06 (HOUSE/PIN) | The video does not state a confirmation rule. Closed for this record by the adopted house choice: closed-bar evaluation, entry at next bar's open. The source question itself stays UNRESOLVED; only the implementation choice is closed, as HOUSE/PIN. |
| B-06 | P21 — Timeframe (video) / 45-minute record | OPEN as a source question; CLOSED for implementation by H-02 (HOUSE/PIN 15m) | No timeframe is stated in speech; charts show "1", 1h and 2h. The assignment's "EUR/JPY 45-minute" was NOT confirmed in the research v1's six sampled frames. Implementation uses 15m as HOUSE/PIN. The 45-minute value must not be presented as verified SOURCE. |
| B-07 | P07 (part) / P17 (part) / P23 / P25 / P26 — Comparison price, TP arithmetic, risk, re-entry, backtest results | PARTLY CLOSED by house decisions; REMAINDER OPEN | Comparison price closed by H-01 (close, HOUSE/PIN). TP distance arithmetic is an interpretation, labelled as such (R-12). Risk closed by H-07 (house risk). Re-entry/pyramiding closed by H-09 (house assumption). Backtest results: no figures exist in the video or description; the Excel sheet was not verified — remains OPEN and must not be quoted. |

## 11. DEPENDENCIES

- **D-01 — Research v1 (this record's parent):** Round 16 Full Research v1, Parabolic SAR + 200 EMA, video rr8gRzM4Ngk, 2026-12-06, in this conversation. Without it, no pin in §6 is traceable. Status: available (in-conversation record).
- **D-02 — Source video and transcript:** https://www.youtube.com/watch?v=rr8gRzM4Ngk and its timestamped transcript (YouTube native + YouTubeToTranscript.com). Status: available at authoring; re-verify if the video is removed or re-edited.
- **D-03 — Stratex-Server sandbox (target_host):** Sandbox environment with 15-minute forex data (AUD/JPY, USD/JPY, EUR/JPY) and a demo account for SANDBOX_LIVE proof. Status: required before §11 proof can run.
- **D-04 — Platform SAR defaults:** The TradingView/platform Parabolic SAR default settings used under B-01. Status: platform-defined; record the numeric defaults at build time.
- **D-05 — House risk policy:** 0.1% / 2% / 3% / ≤3x / demo only (H-07). Status: house policy, carried in this record; no video dependency.
- **D-06 — Coordinator review:** Pin-label review before this record leaves DRAFT (§3). Status: pending.
- **No dependency** on the MACD + 200 EMA video (rf_EQvubKlk), the Keltner Channel video (iAgRoQFIqVE), the Gemini cross-check document, or the MediaFire Excel sheet. None of those is required to implement this record.

## 12. LIVE_PROOF_ROUTE — 13 KEYS — proof_mode SANDBOX_LIVE

1. **proof_mode:** SANDBOX_LIVE
2. **environment:** Stratex-Server sandbox (demo only; no live-trading path enabled)
3. **target_host:** Stratex-Server
4. **route:** Deploy the §8 implementation to the sandbox → run the AC-01–AC-15 checks in §9 in order → capture evidence under §12 → coordinator review → record stays DRAFT until all criteria pass
5. **entry_command:** Deploy the implementation from its version-controlled source to the Stratex-Server sandbox and start a sandbox run on 15-minute forex data (AUD/JPY, USD/JPY, EUR/JPY) in demo mode (exact deploy command is host-specific and is to be recorded in the proof log at run time, not invented here)
6. **setup:** Load the §6 pin set (R-01–R-15, H-01–H-10) as the run configuration; set VARIANT-EXIT-FLIP flag OFF; set house risk (0.1% / 2% / 3% / ≤3x, demo only); load the blocked_source_register (§10) as the review checklist
7. **execution_steps:** (a) configuration check (AC-01, AC-10, AC-11); (b) synthetic filter/entry cases (AC-02, AC-03, AC-04, AC-05); (c) exit cases, long and short, SL-first and TP-first (AC-06); (d) flip-exposure and trailing-exposure checks (AC-07, AC-08, AC-09); (e) scoped-out code search (AC-12); (f) determinism re-run (AC-13); (g) register traceability and demo-only checks (AC-14, AC-15)
8. **expected_outcome:** Every acceptance criterion in §9 passes with its measurable assertion met; no primary trade exits on a flip; no stop is trailed or discretionarily moved; risk limits hold on every trade
9. **verification_method:** Direct inspection of sandbox logs, trade ledgers, configuration dumps and code search, compared criterion-by-criterion with §9 — not a summary claim by the implementer
10. **evidence_capture:** Capture under the five evidence keys in §13; each key must hold the artefacts named in the corresponding acceptance criteria
11. **rollback:** Disable the sandbox deployment and revert the record to DRAFT with the failing criterion and its evidence recorded; no promotion, no claim, and no production use on a failed proof
12. **timebox:** Proof run and evidence capture to be completed and reviewed before any promotion decision; no timebox in this record overrides a failing criterion
13. **owner:** Stratex Strategy Research — coordinator / house (see §3); implementer to be assigned at build start

## 13. EVIDENCE — FIVE EVIDENCE KEYS, ALL EVIDENCE-PENDING

- **EVIDENCE-TRANSCRIPT-PINS:** EVIDENCE-PENDING — research v1 pin traceability: transcript timestamps for R-01–R-15 and the HOUSE/PIN labels for H-01–H-10, as carried in §6.
- **EVIDENCE-CONFIG-CODE:** EVIDENCE-PENDING — configuration dump and code listing proving AC-01, AC-02, AC-10, AC-12 (indicators, close-vs-EMA filter, 15m timeframe, no scoped-out conditions).
- **EVIDENCE-SIGNAL-EXIT-LEDGER:** EVIDENCE-PENDING — sandbox signal, entry, stop, target and exit ledger proving AC-03, AC-04, AC-05, AC-06, AC-07, AC-08, AC-09 (entries, primary exits, no flip exit, no trailing, no discretionary move).
- **EVIDENCE-RISK-ENGINE:** EVIDENCE-PENDING — risk-engine log proving AC-11 (0.1% per trade, heat ≤2%, breaker 3%, leverage ≤3x, demo only) and AC-13 determinism re-run.
- **EVIDENCE-REVIEW-REGISTER:** EVIDENCE-PENDING — coordinator review sign-off and the B-01–B-07 traceability matrix proving AC-14 and AC-15 (blocked register honoured; demo-only, no profit promise).

## 14. LIFECYCLE

- **lifecycle_status:** DRAFT
- **claimable:** false
- **production_verified:** false
- **Promotion rule:** This record may leave DRAFT only when every acceptance criterion in §9 has passed in SANDBOX_LIVE proof with evidence captured under all five keys in §13, and the coordinator review (§3, D-06) has signed off. A failed criterion returns the record to DRAFT under the rollback in §12, key 11. No performance claim may be attached at promotion: the video gives no numeric win rate or return, and every performance figure in the source is a CLAIM, not a fact.

## 15. PERFORMANCE CLAIMS — CARRIED, NOT ADOPTED

- "Simple and high win rate" / "High Winrate Parabolic SAR Strategy" / "(High Profit Strategy)" — CLAIM, unquantified, no percentage in the video. Not a target, not a criterion, not a promise.
- "You can now safely trade the parabolic SAR while making sure that you're still aligned with the long term trend" (4:52–5:00) — CLAIM.
- "This trade ended up being profitable" (one divergence example, 9:28–9:35) — CLAIM, single example, no amount; and the divergence strategy is scoped out of this record in any case.
- Bitget sponsor claims ("up to $630", "over 1.5 million users", "ranked number 8 worldwide on coin market cap") — SPONSOR CLAIMS, not strategy results.
- No win rate, return, profit factor, drawdown or accuracy figure is set or expected by this record.

End of TASK-STRAT-IMPL-SAR200EMA-001 record.
