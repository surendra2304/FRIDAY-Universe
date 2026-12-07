# TASK-F-STOPHUNT-CONTROL-005 — Stop Hunt Test (Negative-Result Research Control Case)

Coordinator header (filed 2026-12-05 ~05:34 IST from the G2 browser handoff bodies):
- Source: Gemini 2 ("Trading Strategy Cross-Review", gemini.google.com/app/6eed60c5376d9ad4).
  Full record delivered as the task's final output 05:28–05:30 IST; two sentences were
  truncated in that delivery and recovered 05:31–05:33 IST.
- CORRECTION APPLIED AT FILING (G2's own correction, on re-read with screenshot enlarged):
  the first delivery's §3 "Adaptation Mechanism" paragraph ("The strategy adapter
  identifies the initial stop ... passed into TASK A ...") does NOT appear in the record —
  it was G2's reconstruction borrowed from the other records' template. The record's §3
  is headed "TASK A Stop Governance Note (Hypothetical Architecture)" and contains only a
  Mandate bullet and a Hypothetical Application bullet. §3 below is filed as those two
  bullets, with the Hypothetical Application sentence verbatim from the recovery. The
  first delivery's "Note:" line under §3 is dropped for the same reason (not in the record).
  The Mandate bullet is as delivered in the first output (not re-quoted in the recovery).
- §5 Control Purpose sentence recovered verbatim 05:31–05:33 IST and filed below.
- Delivered record ends at §6 (register). No §7–§10 (acceptance criteria etc.) were in the
  delivery — for a negative-result control case they may be N/A, but this is unconfirmed;
  flag at re-gating.
- Record standard TASK-STANDARD-v1.1, class STRATEGY_DESIGN_RESEARCH_ONLY, DRAFT,
  BLOCKED_SOURCE (Negative-Result Research Control Case; Non-Adopted), demo-fapi only,
  no profitability claim. Config hash UNCOMPUTABLE by design. Register BS-SHC-01..05 all
  PENDING HOUSE APPROVAL (retained as unpinned control items, no fix required).

TASK DESIGN RECORD: TASK-F-STOPHUNT-CONTROL-005 (DRAFT)

Task ID: TASK-F-STOPHUNT-CONTROL-005
Task Class: STRATEGY_DESIGN_RESEARCH_ONLY
Framework Version: TASK-STANDARD-v1.1
Design Status: BLOCKED_SOURCE (Negative-Result Research Control Case; Non-Adopted)
Execution Environment: Stratex-Server (demo-fapi only)
Target Tier: P1_UNIVERSE

§1. Source Attribution & Provenance

Source: ClickOptions, "The Stop Hunt Test" (Published 25 Sep 2026; Duration: 3:01), https://www.youtube.com/watch?v=GcPjwuVgmd8

Strategy Scope: Session liquidity sweep / stop hunt tested on 15-minute Bybit BTCUSDT candles.

Video-Reported Test Results (the video's own figures — labelled as the video's claims, never as our evidence):

Test Period: 10 Sep 2025 – 10 Sep 2026 (1-year window)
Total Trades: 185
Losses: 119 stopped out
Win Rate: 36%
Perpetual Account: $1,000 → $368 (−63% net return)
Maximum Drawdown: 85% worst drawdown

Core Mechanics Verified from Source (as coded in the video):
Session Pools: Mark Asia, Frankfurt, London and New York session highs/lows. A pool goes live only once its session has closed and expires exactly one day later.
Sweep Condition: A candle trades through a live pool within 90 minutes of a major session open; one pool, once.
Displacement: After the sweep, price must displace away from the level, large enough to leave a gap, followed in order by CISD (price closing back through the open of the last opposing-candle run) and MSS (most recent swing giving way).
Entry: Limit order resting in the earlier gap closed through by the displacement (inverted gap), not a market order; void if the stop is reached before the limit fills.
Stop: At the manipulation extreme (hunting wick).
Target: Fixed at 2.5× risk.
Skip Rule: Skip setups with a stop closer than 15 bps.
Position Closure: Any position still open after 2 days is forcibly closed.

§2. Five Unpinned Parameters (Reasons It Is NOT Designable)

(i) Minimum Displacement and Gap Size Quantification — Video State: Unquantified ("large enough to leave a gap"), lacks mathematical bounds.
(ii) CISD Candle-Run Definition — Video State: Incompletely specified, missing candle count and lookback criteria.
(iii) MSS Swing Algorithm — Video State: Undefined ("most recent swing giving way"), lacks a pivot/fractal lookback formula.
(iv) Major Session-Open List — Video State: Conflicting scope (description lists 4 sessions, spoken segment references 3).
(v) Execution Timeframe Pin — Video State: Taught on 1-minute while 5- and 15-minute variants are discussed interchangeably, no single fixed primary timeframe for hashing.

§3. TASK A Stop Governance Note (Hypothetical Architecture)

Mandate: In strict adherence to Stratex stack rules, no entry code or strategy logic shall compute, hold or manage protective stops.

Hypothetical Application: If this strategy were ever processed (which it is not), the stop loss anchored at the manipulation wick extreme would be registered as an intent parameter and delegated entirely to the Stratex Algo Service (POST /fapi/v1/algoOrder) for venue execution and monitoring. However, as established in §5, this control record is non-adopted.

§4. Stack Compliance Block

Risk per Trade: 0.1% account risk maximum (enforced via position-sizing calculations based on entry-to-stop distance).
Portfolio Heat: 2% account-wide maximum active risk reservation (enforced centrally by TASK A).
Daily Drawdown Kill: 5% aggregate drawdown ceiling (enforced by stack breakers, including FTA-003).
Execution Environment: Demo-only (demo-fapi execution boundary; ALLOW_LIVE_TRADING = false).
Anti-Hype / Profitability Policy: Strictly zero profitability, return, or alpha claims.
Config Hash Reproducibility: UNCOMPUTABLE — Because the record is a negative-result control and BLOCKED_SOURCE due to unpinned parameters (§2), a valid config_hash = SHA-256(canonicalized parameter JSON + git commit SHA) cannot and will not be generated.

§5. Explicit Non-Adoption

Non-Adoption Statement: The 1-minute version and all variants of this session liquidity sweep / stop hunt strategy are explicitly NOT adopted.

Control Purpose: This record serves exclusively as a negative-result research control case within the Stratex framework. It provides a documented baseline of structural failure (-63% net return, 36% win rate, 85% max drawdown per the video's reported test) against which all future viable strategy candidates must be contrasted.

§6. Blocked Source Register (BLOCKED_SOURCE)

Because the five unpinned parameters (§2) require formal review and sign-off, the record is BLOCKED_SOURCE. Register, all PENDING HOUSE APPROVAL:

BS-SHC-01 — Minimum Displacement & Gap Size Quantification — PENDING HOUSE APPROVAL — Retained as unpinned control item; no fix required.
BS-SHC-02 — CISD Candle-Run Mathematical Definition — PENDING HOUSE APPROVAL — Retained as unpinned control item; no fix required.
BS-SHC-03 — MSS Swing-Detection Algorithm — PENDING HOUSE APPROVAL — Retained as unpinned control item; no fix required.
BS-SHC-04 — Major Session-Open List Reconciliation — PENDING HOUSE APPROVAL — Retained as unpinned control item; no fix required.
BS-SHC-05 — Primary Execution Timeframe Pin — PENDING HOUSE APPROVAL — Retained as unpinned control item; no fix required.
