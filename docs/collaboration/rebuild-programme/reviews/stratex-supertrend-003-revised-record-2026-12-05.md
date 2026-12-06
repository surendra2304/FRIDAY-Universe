# TASK-F-SUPERTREND-FRACTAL-003 (REVISED) — Complete Record

Coordinator header (filed 2026-12-05 ~06:04 IST):
- Source: Gemini 2 ("Trading Strategy Cross-Review", gemini.google.com/app/6eed60c5376d9ad4).
  Full revised record delivered as the task's final output 05:46–05:48 IST; two fragments
  were truncated in that delivery and recovered verbatim from the record's own screenshots
  in the Gemini thread (recovery job 05:50–06:00 IST) — both are spliced in below with
  no [UNRECOVERED] marker remaining. The recovery was from the Supertrend record's own
  §4 and §7, NOT from the MACD/VOLPROF template text.
- Recovered (1) §4 Anti-Hype sentence: "Strictly zero profitability, return, or
  alpha claims. Initial and ongoing runs are restricted entirely to execution and
  pipeline integrity verification per VAL-001."
- Recovered (2) §7 opening sentence: "Because the five house-decision parameters (§2),
  including the newly incorporated same-candle collision rule in BS-STF-04, require
  formal review and sign-off by the system owner or coordinator before implementation
  code can be written, design status remains strictly BLOCKED_SOURCE."
- The record applies all 6 Gemini-1 gate changes + the SUPERTREND-AMEND amendment
  (no time limit on holding, restored explicitly in §2(iv) + BS-STF-04, coupled with
  the stop-first same-candle collision rule). Register BS-STF-01..05 all PENDING HOUSE
  APPROVAL; design status remains BLOCKED_SOURCE. The record ends at §7 (no §8–§10
  in the delivery — same shape as the other strategy records).

TASK DESIGN RECORD: TASK-F-SUPERTREND-FRACTAL-003 (REVISED)

Task ID: TASK-F-SUPERTREND-FRACTAL-003
Task Class: STRATEGY_DESIGN_RESEARCH_ONLY
Framework Version: TASK-STANDARD-v1.1
Design Status: BLOCKED_SOURCE (Pending formal house decision on the five unpinned parameters, including updated collision rules and enforcement actions)
Execution Environment: Stratex-Server (demo-fapi only)
Target Tier: P1_UNIVERSE

§1. Source Attribution & Provenance

Source Reference: CoinDCX, "Supertrend + Williams Fractal Strategy" (Published 12 Mar 2026; URL: https://www.youtube.com/watch?v=ZinecOslkCQ; View count: 15,078).
Strategy Scope: 5-minute timeframe trading on Bitcoin. Execution Basis Note: The live demo feed utilizes BTCUSDT Perpetual Futures via demo-fapi, whereas the source video charted spot prices (spot is retained strictly as a reference).
Core Mechanics Verified from Source:
Indicators: Supertrend configured with standard parameters (10, 3) and Williams Fractal configured with a period of 3 (3 bars confirmed on each side).
Long Entry Rules: Wait for Supertrend to turn green. Designated Fractal Definition: Identify the designated bullish fractal as the first bullish fractal that forms after the first bearish fractal following the Supertrend flip. Place a pending buy stop entry order above that designated bullish fractal's high, plus a 0.02% price buffer.
Short Entry Rules (Mirrored): Supertrend red, skip initial fractals, enter below the designated bearish fractal's low minus buffer.
Stop Loss: Placed below the just-previous bearish fractal low (for longs) or above the just-previous bullish fractal high (for shorts).
Target & Exit Management: TP1 at 1R risk-reward: close 50% of position size and migrate stop loss to breakeven. TP2 at 2R risk-reward: close remaining position.
Pending Order Management: Pending breakout entry orders update dynamically to newer same-direction fractals if they form before execution.

§2. House-Decision Pins for Unstated / Undefined Parameters

The following parameters were unstated, qualitative, or undefined in the source video. Per stack rules, standard settings are not assumed to be the video's settings; each is established below as a recommended HOUSE_DECISION with explicit rationale.

(i) Static Asset Universe Selection — Video State: Qualitative and open-ended ("liquid, low manipulation altcoin universe"). House Options: (1) Dynamic top-20 market capitalization basket; (2) Fixed static asset pair (BTCUSDT only). Recommended Option (HOUSE_DECISION): Option 2 (Fixed static asset pair: BTCUSDT only). Reasoning: Aligns precisely with the verified asset context of the source demonstration, enforces strict determinism, and prevents survivorship bias or dynamic symbol churn.

(ii) Numerical Maximum Cap for Large-Stop Filter (Enforcement Action: Skip Trade) — Video State: Undefined (No numerical limit on excessive fractal stop distances). House Options: (1) No stop filter (trade all qualifying fractals regardless of width); (2) Maximum allowable stop distance capped at 1.5% of asset price, with enforcement action = Skip Trade (do not clamp). Recommended Option (HOUSE_DECISION): Option 2 (Maximum allowable stop distance capped at 1.5% of asset price; enforcement action = Skip Trade). Reasoning: Protects 0.1% risk sizing integrity by automatically bypassing trades where extreme volatility would make the fractal stop unusably wide.

(iii) Strict Mechanical Expiration / Cancellation Rule for Pending Breakout Orders — Video State: Unspecified (Mentioned that pending orders update to newer fractals, but cancellation/invalidation undefined). House Options: (1) Hold pending order indefinitely until filled or cancelled by Supertrend color flip; (2) Expire pending order after a fixed window of 12 candles starting from initial pending-order placement. Recommended Option (HOUSE_DECISION): Option 2 (Expire pending order after 12 candles starting from initial placement). Reasoning: Prevents stale breakout orders from executing long after momentum has faded following a fractal formation.

(iv) Maximum Holding Time, Stop/Target Collision & Same-Candle Collision Rule — Video State: Unspecified. House Options: (1) No time limit; rely entirely on TP/SL or Supertrend flip; (2) Same-candle collision rule: when stop and TP1/TP2 (or stop and Supertrend flip) are touched in the same 5-minute candle, the STOP triggers first. Recommended Option (HOUSE_DECISION), as amended by the coordinator ruling (SUPERTREND-AMEND): Option 2 (No time limit; exit governed exclusively by TP1/TP2, breakeven stop, or Supertrend color flip, coupled with the stop-first same-candle collision rule). Coordinator Ruling Integration: The "no time limit" component is explicitly restored alongside the stop-first same-candle collision rule. Holding time is governed entirely by TP1/TP2, breakeven migration, or Supertrend color flip without arbitrary time-based liquidations. Reasoning: Enforces strict risk conservatism in backtesting and live execution state models when intraday price action hits multiple levels within one bar; consistent with the Coral record's stop-first collision rule.

(v) Session Pin — Video State: Qualitative suggestions referencing Tokyo/London/New York windows without a hard structural rule. House Options: (1) Restrict execution strictly to London/New York overlap windows; (2) 24/7 continuous execution without session filtering. Recommended Option (HOUSE_DECISION): Option 2 (24/7 continuous execution). Reasoning: Crypto perpetual markets (Binance demo-fapi) trade continuously; filtering by traditional forex sessions would unnecessarily discard valid crypto breakout setups.

§3. TASK A Stop Governance & Architecture Adaptation

Mandate: In strict adherence to Stratex stack rules, no entry code or strategy logic shall compute, hold or manage protective stops.
Adaptation Mechanism: The strategy adapter identifies the active Williams Fractal low/high and Supertrend state, computing the initial stop and target parameters as intent; these are passed into TASK A's authorization contract: authorize_entry(strategy_id, symbol, side, entry_price, stop_price, config_hash).
Entry Code Isolation: Entry code computes no stop or target values at any point.
Algo Service Delegation: Upon fill confirmation, the initial fractal-low stop, the 50% partial reduce-only execution at TP1, the breakeven (stop-to-cost) migration and the TP2 target are managed by the Algo Service (POST /fapi/v1/algoOrder) for venue execution and monitoring.
Pending Order Updates: The Algo Service (never entry code) dynamically updates pending breakout orders to newer same-direction fractals before execution.

§4. Stack Compliance Block

Risk per Trade: 0.1% account risk maximum (enforced via position-sizing calculations based on entry-to-stop distance).
Portfolio Heat: 2% account-wide maximum active risk reservation (enforced centrally by TASK A).
Daily Drawdown Kill: 5% aggregate drawdown ceiling (enforced by stack breakers, including FTA-003).
Execution Environment: Demo-only (demo-fapi execution boundary; ALLOW_LIVE_TRADING = false).
Anti-Hype / Profitability Policy: Strictly zero profitability, return, or alpha claims. Initial and ongoing runs are restricted entirely to execution and pipeline integrity verification per VAL-001.
Config Hash Reproducibility: config_hash = SHA-256(canonicalized parameter JSON + git commit SHA). All five pinned house-decision parameters (Static universe, Stop filter cap with skip enforcement, Pending order 12-bar placement expiry, Same-candle collision stop-first rule, and Session scope) are fully immutable components of the canonicalized parameter block.

§5. Explicit Non-Adoptions

Supertrend-Line Stop Variant: The optional stop placement variant referencing the Supertrend line directly / fixed 0.1% stop-loss rule (referenced in external commentary) was not found in the source transcript and is explicitly excluded.
Dollar Order Size Examples: The source video's casual use of a $10 trigger/limit order size example is a conversational illustration, not a general Stratex risk rule. Stratex sizing is governed by the 0.1% risk rule in §4.

§6. Infrastructure Constraint: 5-Minute Timeframe Overhead

Design Constraint Note: Operating on a 5-minute timeframe (BTCUSDT) generates high-frequency candle generation, rapid fractal calculation updates, and increased websocket event overhead. This is recorded as a design constraint, not as a blocker to design.

§7. Blocked Source Register (BLOCKED_SOURCE)

Because the five house-decision parameters (§2), including the newly incorporated same-candle collision rule in BS-STF-04, require formal review and sign-off by the system owner or coordinator before implementation code can be written, design status remains strictly BLOCKED_SOURCE.

Register, all PENDING HOUSE APPROVAL:
BS-STF-01 — Static Asset Universe (BTCUSDT Only) — PENDING HOUSE APPROVAL — Formal sign-off on single-asset scoping.
BS-STF-02 — Large-Stop Filter Cap (1.5%) with Skip Action — PENDING HOUSE APPROVAL — Formal sign-off on stop width cap and trade-bypassing rule.
BS-STF-03 — Pending Order Expiry (12 Candles from Placement) — PENDING HOUSE APPROVAL — Formal sign-off on breakout order time-to-live clock.
BS-STF-04 — Holding Time (No Limit) & Same-Candle Collision Rule (Stop-First) — PENDING HOUSE APPROVAL — Formal sign-off on unconstrained holding duration and intra-candle collision resolution.
BS-STF-05 — Session Scope (24/7 Continuous Execution) — PENDING HOUSE APPROVAL — Formal sign-off on session filtering policy.
