# TASK-STRAT-IMPL-RANGEFILTER-001 — implementation record (ChatGPT lane 9acb990e)
Filed: 2026-12-06 (IST, main chat). Authored from Round 15 research v2. Verdict basis carried: CONDITIONALLY IMPLEMENTABLE — NOT READY FOR FAITHFUL IMPLEMENTATION; scaffolding only (resolved pins P04/P05/P09/P10/P14/P22); eleven blocking pins unresolved incl. Sensitivity. Status: DRAFT, claimable false — its Gemini gate is running separately.

# TASK-STRAT-IMPL-RANGEFILTER-001 — Implementation Record (TASK-STANDARD-v1)

**Schema:** TASK-STANDARD-v1 (v1.0, adopted 2026-12-03, plus v1.1 amendments).
**Thinking mode: ON. Demo-only research and implementation. Never a promise of profit. All source performance figures are CLAIMs.**

---

## 1. Identity / lineage

- **task_id:** TASK-STRAT-IMPL-RANGEFILTER-001
- **title:** Implement Range Filter + VIDYA + Delta Volume scaffolding (Round 15 winner) — faithful build BLOCKED on source pins
- **legacy_source_ids:** ROUND-15-v1 (Write Strategy Research, 2026-12-05); ROUND-15-v2 (Round 15 full research v2, 2026-12-06); PineTrades video MhwNXqVxOAo ("The Range Filter! The Most Accurate BUY SELL Indicator Of 2024")
- **source_record_url:** Round 15 full research v2, produced in this conversation on 2026-12-06 (no separate board URL exists for v2); source video https://www.youtube.com/watch?v=MhwNXqVxOAo
- **source_board_state:** NEW — no legacy board record. This task is created from Round 15 research v2, not recreated from a legacy board entry.
- **recreation_batch:** RECREATE-SURGE-2026-12-05
- **record_disposition:** ACTIVE_RECREATE
- **duplicate_of:** none
- **supersedes:** none (it does not supersede a prior implementation task; it implements the Round 15 winner research)
- **created_at:** 2026-12-06
- **schema_version:** TASK-STANDARD-v1 (v1.0 + v1.1 amendments)
- **provenance:** Authored 2026-12-06 from Round 15 research v2 (Round 15 full research v2, produced in this conversation from Round 15 v1 as corrected by the Gemini cross-check). Stated honestly: this record is derived from that v2 document, not from a fresh re-watch of the source video.
- **lineage:** Round 15 v1 (verdict: CONDITIONALLY IMPLEMENTABLE, NOT READY FOR FAITHFUL IMPLEMENTATION) → Gemini cross-check of the shortlist → Round 15 v2 (revised ranking; winner pin register corrected) → this implementation record.

## 2. Verdict basis (read first)

- **Verdict basis:** **CONDITIONALLY IMPLEMENTABLE — NOT READY FOR FAITHFUL IMPLEMENTATION.** This is the verdict of Round 15 research v2, carried into this record unchanged.
- **Plain statement:** **Implementation of the faithful strategy cannot start until the blocking pins resolve from the source.** The blocking pins are listed verbatim in substance in §9 (blocked_source_register). Until they resolve from the PineTrades source — not invented, not borrowed from another source, and not filled by a HOUSE-PIN presented as a source rule — there is no faithful strategy to implement.
- **What CAN be built now:** **Scaffolding only** — indicator plumbing built with the resolved pins only (P04 Range Filter "Buy Scientum Trader" version, P05 sampling period 100, P09 VIDYA BigBeluga version, P10 VIDYA length 34, P14 LONG Delta ≥ +20%, P22 target range 1R–1.5R), plus the pin register, the blocked-source register, house-risk wiring, and a sandbox proof route. **That scaffolding is scoped as scaffolding in this record, and is never presented as the strategy.** It must not be described, claimed or scored as the implemented Range Filter + VIDYA + Delta Volume strategy.
- **What must NOT be built under this record:** any faithful implementation of the strategy, any use of an unresolved pin value, any live trading, any real-money order, any backtest or profitability claim.

## 3. Ownership

- **lane:** STRATEX (one accountable lane)
- **affected_agents:** STRATEX
- **component:** Stratex strategy engine — new Range Filter + VIDYA + Delta Volume module (scaffolding only)
- **task_type:** implementation (scaffolding; faithful implementation explicitly excluded — see §2 and §7)
- **task_class:** live_service
- **priority:** P0
- **target_host:** Stratex-Server
- **scoreboard_tier:** P0_SCOREBOARD
- **author:** Muse (Head Manager) — authored 2026-12-06 from Round 15 research v2
- **worker_queue:** STRATEX
- **assigned_worker:** (empty — unclaimed)
- **dependencies:** see §8
- **dependency_status:** BLOCKED for faithful implementation (blocking source pins unresolved); scaffolding dependencies available (demo venue, central risk engine)

## 4. Problem / outcome

- **problem_statement:** Round 15 research v2 ranked Range Filter + VIDYA + Delta Volume (PineTrades, video MhwNXqVxOAo) as the #1 strategy candidate, but found it only CONDITIONALLY IMPLEMENTABLE and NOT READY FOR FAITHFUL IMPLEMENTATION: eleven pins are unresolved in the source, including the Range Filter "Sensitivity" (which appears zero times in the transcript/description), the range/multiplier values, the VIDYA colour-change rule, the Delta Volume length, the SHORT Delta threshold, entry timing and the swing definition. No executable faithful strategy exists on Stratex-Server, and building one now from the unresolved pins would invent the strategy rather than implement the source.
- **user_impact:** Surendra / Stratex cannot yet run the Round 15 winner faithfully. Without this record, the options are to build the wrong strategy from invented values, or to lose the research entirely. This record preserves the research, builds only what is honestly buildable now (scaffolding with resolved pins), and gates the faithful build on source resolution.
- **desired_outcome:** On Stratex-Server, scaffolding exists that (a) wires the three indicators' plumbing using only the resolved pins, (b) carries the full v2 pin register with labels, (c) carries the blocked-source register and enforces the gate that faithful implementation cannot start, (d) has house risk wired in, and (e) is proven in the sandbox only — with no live trading, no invented pin value, and no claim that the strategy itself is implemented.
- **original_claim (preserved):** The source video ("The Range Filter! The Most Accurate BUY SELL Indicator Of 2024", PineTrades, published December 18, 2024, 7:54, 158,936 views, 4,235 likes) presents the Range Filter + VIDYA + Delta Volume combination as a highly profitable strategy and demonstrates profitable examples. The video does not provide a sufficiently documented independent backtest, trade count or verified performance record. All performance figures are CLAIMs.
- **canonical_claim (rewritten, testable):** "When the Stratex scaffolding runs the resolved-pin configuration (P04/P05/P09/P10/P14/P22) under sandbox demo conditions, the system must produce observable Range Filter signals, VIDYA trend state and Delta Volume readings from the same candle feed, with house risk limits enforced and no live order submitted, satisfying the measurable assertions in §10, without using any unresolved pin value and without presenting the scaffolding as the implemented strategy."
- **expected_deliverables:**
  1. Scaffolding module on Stratex-Server: Range Filter adapter, VIDYA adapter, Delta Volume adapter, fed by one candle feed, using resolved pins only.
  2. Pin register (P01–P30, §9) carried in the implementation record and in code documentation, with SOURCE / HOUSE-PIN / UNRESOLVED labels.
  3. Blocked-source register (§9) with the gate enforced: faithful implementation cannot start while any blocking pin is unresolved.
  4. House-risk wiring: 0.1% risk per trade, portfolio heat 2%, daily breaker 3%, leverage ≤3x, demo only — enforced through the existing central risk engine.
  5. Sandbox proof run and its evidence (see §11 and §12); five evidence keys recorded as EVIDENCE-PENDING until produced.

## 5. Scope

- **scope_in:**
  - Indicator plumbing (scaffolding) for Range Filter ("Buy Scientum Trader" version, sampling period 100), VIDYA (BigBeluga version, length 34) and Delta Volume, using resolved pins P04/P05/P09/P10/P14/P22 only.
  - Carrying the full v2 pin register (P01–P30) with labels into the implementation.
  - Carrying the blocked-source register (P06, P07, P08, P11, P12, P13, P15, P18, P19, P24, P25) and the gate on faithful implementation.
  - House-risk wiring through the existing central risk engine (0.1% per trade, heat 2%, daily breaker 3%, leverage ≤3x, demo only).
  - Sandbox proof route (proof_mode SANDBOX_LIVE) on Stratex-Server against the Binance USD-M demo venue.
  - Documentation stating plainly that the scaffolding is not the strategy.
- **scope_out:**
  - Faithful implementation of the Range Filter + VIDYA + Delta Volume strategy (BLOCKED — see §2).
  - Any use of an unresolved pin value, including any Sensitivity value (50 and 1 are both UNRESOLVED — neither may be used), any range/multiplier value, any source input, any VIDYA colour-change rule, any Delta Volume length, any SHORT Delta threshold (a symmetric −20% must NOT be invented), any entry-timing, swing-definition, simultaneous-signal or re-entry rule.
  - Live trading, real money, production order submission, or any production deployment.
  - Backtesting, forward-testing for profitability, or any profitability / win-rate claim.
  - The video's linked "Sources" document (required sign-in, NOT accessed — must not be cited).
  - The #2 strategy (ADX + DMI + OBV) and the #3 strategy (Chandelier Exit + ZLSMA, cross-check FAIL) — out of scope for this record.
  - Any change to the central risk engine's limits (integration only; the limits are wired in, not redefined).

## 6. Sizing / execution

- **estimated_worker_hours:** 4 (range 3–5)
- **size_band:** M (3–6h)
- **sizing_rationale:** The work is bounded to scaffolding with six resolved pins, register carriage, risk wiring and one sandbox proof run. It is sized as M because the indicator adapters must be written and verified against one candle feed, but no faithful strategy logic, no unresolved-pin resolution and no live deployment are in scope. The faithful implementation is not sized here at all — it cannot be sized until the blocking pins resolve from the source.
- **implementation_approach:**
  1. Create the scaffolding module on Stratex-Server with three adapters (Range Filter, VIDYA, Delta Volume) behind one candle feed; configure only the resolved pins (P04/P05/P09/P10/P14/P22).
  2. Hard-code no unresolved value anywhere: no Sensitivity value, no range/multiplier, no source input, no VIDYA colour-change rule, no Delta Volume length, no SHORT Delta threshold, no entry timing, no swing definition, no simultaneous-signal or re-entry rule. Any code path that would need one of these must stop and record the missing pin instead of substituting a value.
  3. Emit observable indicator state (Range Filter signal, VIDYA trend state, Delta Volume reading) to sandbox logs; emit no order.
  4. Wire house risk through the existing central risk engine (0.1% per trade, heat 2%, daily breaker 3%, leverage ≤3x, demo only) and verify the engine rejects any order that would exceed a limit.
  5. Record the gate in the module documentation and in this record: faithful implementation cannot start while any blocking pin (§9) is unresolved.
  6. Run the sandbox proof route (§11) and file its evidence (§12).
- **affected_files_or_services:** Stratex-Server — strategy engine (new scaffolding module: Range Filter + VIDYA + Delta Volume adapters); central risk engine (integration only, no limit changes); sandbox / Binance USD-M demo venue connector. Exact repository paths are confirmed at claim time; no file path is invented in this record.
- **test_fixtures:** Sandbox candle feed (Binance USD-M demo venue); resolved-pin configuration (P04/P05/P09/P10/P14/P22); a fixture that asserts no unresolved pin value appears in configuration or code.
- **resource_requirements:** Stratex-Server sandbox access; Binance USD-M demo venue access; central risk engine (read/integration access). No live venue, no real funds.
- **risk_level:** HIGH — the risk is building the wrong strategy from unresolved pins and then treating it as the source strategy. Mitigated by the hard gate in §2/§9, by the "no unresolved value in code" rule, and by demo-only, no-live-order constraints.
- **rollback_plan:** Disable/remove the scaffolding module behind its feature flag (or revert the commit); confirm no live orders exist (none can be submitted from this module); purge any demo positions/orders created in the sandbox; archive the sandbox logs with the task evidence. No production rollback is involved because nothing in this record deploys to production.

## 7. House risk (wired in)

- **Risk per trade:** 0.1% — HOUSE-PIN (coordinator decision recorded OVER the source; never a source rule).
- **Portfolio heat:** 2% — HOUSE-PIN.
- **Daily breaker:** 3% — HOUSE-PIN.
- **Leverage:** ≤3x — HOUSE-PIN.
- **Venue:** demo only (Binance USD-M demo) — HOUSE-PIN.
- **Enforcement:** through the existing central risk engine, not through strategy-level settings. The scaffolding must not override, bypass or redefine any risk limit.

## 8. Dependencies

| ID | Owning lane | Service / resource | Required state | Exact prerequisite | Independence |
|---|---|---|---|---|---|
| DEP-01 | STRATEX (research) | Round 15 research v2 — blocking-pin resolution | Blocking pins P06, P07, P08, P11, P12, P13, P15, P18, P19, P24, P25 resolved FROM THE SOURCE | Source-derived values for every blocking pin, recorded with evidence, before faithful implementation may start | Scaffolding in this record does NOT depend on DEP-01; faithful implementation DOES and is gated on it |
| DEP-02 | STRATEX | Binance USD-M demo venue (sandbox) | Demo venue reachable from Stratex-Server | Demo/testnet access and a sandbox candle feed | Scaffolding proof run depends on DEP-02 |
| DEP-03 | STRATEX | Central risk engine | Operational on Stratex-Server | Risk engine available for integration; limits 0.1% / 2% / 3% / ≤3x enforceable | Scaffolding risk wiring depends on DEP-03 |
| DEP-04 | External (TradingView authors) | Indicator implementations: Range Filter ("Buy Scientum Trader"), VIDYA (BigBeluga), Delta Volume | Reimplementation verified against the resolved pins only | Adapter behaviour matches the resolved-pin specification; no unresolved parameter is assumed from the third-party implementation | Scaffolding depends on DEP-04 for adapter correctness; any third-party default that is not a resolved pin must NOT be adopted silently |

- **dependency_status:** BLOCKED for faithful implementation (DEP-01 unresolved); scaffolding dependencies (DEP-02, DEP-03, DEP-04) available.
- **No mocks as integration proof.** Sandbox proof must use the real sandbox venue connector and the real central risk engine.

## 9. Pin register and blocked-source register (carried from Round 15 research v2)

### 9.1 Winner pin register (P01–P30), each labelled SOURCE / HOUSE-PIN / UNRESOLVED

- **P01 — Strategy stack: Range Filter + VIDYA + Delta Volume — SOURCE.**
- **P02 — Source identity: PineTrades video MhwNXqVxOAo, "The Range Filter! The Most Accurate BUY SELL Indicator Of 2024," published December 18, 2024, 7:54, 158,936 views, 4,235 likes — SOURCE** (verified metadata).
- **P03 — Principal example timeframe/market: 5-minute chart, GBP/JPY forex example; presenter says the indicator can be applied to other securities and timeframes — SOURCE.**
- **P04 — Range Filter indicator version: "Buy Scientum Trader" version — RESOLVED — SOURCE.**
- **P05 — Range Filter sampling period: 100 — RESOLVED — SOURCE.**
- **P06 — Range Filter "Sensitivity": "Sensitivity" appears ZERO times in the transcript/description. Sensitivity 50 AND Sensitivity 1 are BOTH UNRESOLVED — neither may be used. — UNRESOLVED — BLOCKING.**
- **P07 — Range Filter range/multiplier values — UNRESOLVED.**
- **P08 — Range Filter source input (which price input the indicator uses) — UNRESOLVED.**
- **P09 — VIDYA version: the BigBeluga version ("Volumatic VIDYA" by BigBeluga) — PARTIALLY RESOLVED — SOURCE.**
- **P10 — VIDYA length: 34 — PARTIALLY RESOLVED — SOURCE.**
- **P11 — VIDYA remaining settings — UNRESOLVED.**
- **P12 — VIDYA colour-change rule (what exactly constitutes the green/red change and when it is read) — UNRESOLVED.**
- **P13 — Delta Volume length: 40 — UNRESOLVED.**
- **P14 — LONG entry Delta threshold: Delta ≥ +20% — RESOLVED — SOURCE (video 5:16–6:06).**
- **P15 — SHORT entry Delta threshold — UNRESOLVED.** The video says only "negative-moving." A symmetric −20% threshold must NOT be invented.
- **P16 — LONG entry (all three conditions must align): Range Filter prints a BUY signal after price closes above its high target range; VIDYA trend ribbon is green; Delta Volume is at least +20% — SOURCE.**
- **P17 — SHORT entry (mirror): Range Filter prints a SELL signal after price closes below its low target range; VIDYA trend ribbon is red; Delta Volume is negative-moving — SOURCE, with P15 UNRESOLVED.**
- **P18 — Entry timing and execution price (candle-close signal generation vs. actual order-fill timing) — UNRESOLVED.**
- **P19 — Swing definition (swing high/low for stops, defined without future-bar information) — UNRESOLVED.**
- **P20 — Stop-loss LONG: below the most recent swing low — SOURCE** (rule stated; the swing definition itself is P19, UNRESOLVED).
- **P21 — Stop-loss SHORT: above the most recent swing high — SOURCE** (same caveat as P20).
- **P22 — Target: RESOLVED AS A RANGE 1R–1.5R (no single value) — SOURCE.**
- **P23 — Opposite-signal exit: NOT in the video — no opposite-signal exit rule is carried.** If one were ever added it would be labelled HOUSE/PIN; none is adopted.
- **P24 — Multiple simultaneous signals — UNRESOLVED.**
- **P25 — Re-entry rules — UNRESOLVED.**
- **P26 — Repainting: alleged by one viewer comment, unproven — carry as an OPEN ALLEGATION, not a fact.** Status: viewer comment only; no evidence in the source establishes repainting.
- **P27 — House risk (always): 0.1% risk per trade, portfolio heat 2%, daily breaker 3%, leverage ≤3x, demo only — HOUSE-PIN.**
- **P28 — The video's linked "Sources" document: required sign-in and was NOT accessed — this record must not cite it.**
- **P29 — Cross-check values: any value Gemini proposed during the cross-check is a HOUSE/PIN candidate only — HOUSE-PIN note.** No such value is adopted as a source value in this record.
- **P30 — Scope/venue for any forward-testing: Binance USD-M demo futures only; demo-only research; no live deployment — HOUSE-PIN.**

### 9.2 Blocked-source register (ALL blocking unresolved pins — verbatim in substance)

**Implementation of the faithful strategy cannot start until these resolve from the source:**

- **P06 — Sensitivity (50 and 1 both UNRESOLVED — neither may be used; this BLOCKS faithful implementation).** "Sensitivity" appears ZERO times in the transcript/description. No Sensitivity value may be assumed, borrowed or invented.
- **P07 — Range Filter range/multiplier values — UNRESOLVED.**
- **P08 — Range Filter source input — UNRESOLVED.**
- **P11 — VIDYA remaining settings — UNRESOLVED.**
- **P12 — VIDYA colour-change rule — UNRESOLVED.**
- **P13 — Delta Volume length (40) — UNRESOLVED.**
- **P15 — SHORT Delta threshold — UNRESOLVED.** The video says only "negative-moving"; a symmetric −20% threshold must NOT be invented.
- **P18 — Entry timing — UNRESOLVED.**
- **P19 — Swing definition — UNRESOLVED.**
- **P24 — Multiple simultaneous signals — UNRESOLVED.**
- **P25 — Re-entry rules — UNRESOLVED.**

**Gate:** While any pin in this register is unresolved, the faithful strategy must not be implemented, and this record's scaffolding must not be presented as the strategy. Resolution must come from the PineTrades source, with evidence recorded; a HOUSE-PIN may never be presented as a source resolution.

## 10. Acceptance criteria (FULL 8 fields each)

### AC-01 — Scaffolding uses resolved pins only

- **ac_id:** AC-01
- **description:** The scaffolding module is configured and coded using only the resolved pins P04, P05, P09, P10, P14 and P22.
- **given:** The scaffolding module exists on Stratex-Server with its configuration and source under review.
- **when:** A reviewer inspects the module configuration and code for any indicator parameter value.
- **then:** Every indicator parameter value present is one of the resolved pins (P04, P05, P09, P10, P14, P22); no unresolved pin value appears anywhere.
- **measurable_assertion:** Zero unresolved pin values (including any Sensitivity value) are present in configuration or code — count = 0.
- **evidence_to_capture:** Configuration file(s) and a grep/search listing for the blocked values (Sensitivity, range/multiplier, source input, Delta length, −20%, swing, re-entry) showing no hits.
- **failure_condition:** Any unresolved pin value is found in configuration or code, or any Sensitivity value (50 or 1) is present.

### AC-02 — Blocked-source register and gate are present and enforced

- **ac_id:** AC-02
- **description:** The blocked-source register (§9.2) is carried in the implementation and the gate is enforced: faithful implementation cannot start while any blocking pin is unresolved.
- **given:** The scaffolding module and its documentation exist.
- **when:** A reviewer reads the module documentation and this record.
- **then:** The documentation states the gate in plain language (faithful implementation cannot start until the blocking pins resolve from the source) and lists all eleven blocking pins.
- **measurable_assertion:** All eleven blocking pins (P06, P07, P08, P11, P12, P13, P15, P18, P19, P24, P25) are listed, and the gate statement is present — 11/11.
- **evidence_to_capture:** Module documentation excerpt containing the gate statement and the eleven pins; this record.
- **failure_condition:** Any blocking pin is missing, or the gate statement is absent or weakened (e.g. scaffolding described as the strategy).

### AC-03 — House risk is wired in and enforced

- **ac_id:** AC-03
- **description:** House risk is wired through the existing central risk engine: 0.1% risk per trade, portfolio heat 2%, daily breaker 3%, leverage ≤3x, demo only.
- **given:** The scaffolding is connected to the central risk engine in the sandbox.
- **when:** A test order that would exceed any limit (risk per trade, heat, daily breaker or leverage) is submitted through the scaffolding path.
- **then:** The central risk engine rejects the order and the rejection is logged.
- **measurable_assertion:** 100% of limit-exceeding test orders are rejected (rejections / attempts = 1.0), and no limit-exceeding order reaches the demo venue.
- **evidence_to_capture:** Sandbox log showing the test orders, the engine rejections and the configured limits.
- **failure_condition:** Any limit-exceeding test order is not rejected, or any risk limit is defined at strategy level instead of through the central risk engine.

### AC-04 — Indicator plumbing produces observable state from one candle feed

- **ac_id:** AC-04
- **description:** In the sandbox, the three adapters produce observable Range Filter signals, VIDYA trend state and Delta Volume readings from the same candle feed.
- **given:** The scaffolding is running in the sandbox on the demo candle feed.
- **when:** Candles flow through the single shared feed.
- **then:** The sandbox log shows, for the same candles, a Range Filter signal state, a VIDYA trend state and a Delta Volume reading, with no order emitted.
- **measurable_assertion:** For every candle in the proof run, all three indicator states are present in the log (coverage = 100% of proof-run candles), and orders emitted = 0.
- **evidence_to_capture:** Sandbox log excerpt covering the proof-run candles with all three indicator states.
- **failure_condition:** Any adapter produces no state for a proof-run candle, adapters read different feeds, or any order is emitted.

### AC-05 — No live trading path exists

- **ac_id:** AC-05
- **description:** The scaffolding has no live trading path: no production order submission is enabled and no real money can move.
- **given:** The scaffolding module and its venue configuration exist.
- **when:** A reviewer inspects the venue configuration and order path.
- **then:** The only venue configured is the Binance USD-M demo venue; no production venue, production key or live order path is present or reachable.
- **measurable_assertion:** Production venues configured = 0; production credentials present = 0.
- **evidence_to_capture:** Venue configuration listing showing demo-only configuration.
- **failure_condition:** Any production venue or credential is present, or any code path can submit a live order.

### AC-06 — Scaffolding is not presented as the strategy

- **ac_id:** AC-06
- **description:** Everywhere the work is described — record, module documentation and proof evidence — the scaffolding is described as scaffolding, never as the implemented Range Filter + VIDYA + Delta Volume strategy, and the verdict basis (CONDITIONALLY IMPLEMENTABLE — NOT READY FOR FAITHFUL IMPLEMENTATION) is stated.
- **given:** The record, module documentation and proof evidence exist.
- **when:** A reviewer reads them.
- **then:** Each states that only scaffolding was built, that faithful implementation is blocked on the pins in §9.2, and that the verdict basis is CONDITIONALLY IMPLEMENTABLE — NOT READY FOR FAITHFUL IMPLEMENTATION.
- **measurable_assertion:** The verdict-basis statement and the scaffolding-only statement appear in the record, the module documentation and the proof evidence — 3/3 locations.
- **evidence_to_capture:** The relevant excerpts from the record, the module documentation and the proof evidence.
- **failure_condition:** Any of the three locations describes the scaffolding as the implemented strategy, or omits the verdict basis.

## 11. Live-proof route (13 keys)

- **proof_route_id:** PR-RANGEFILTER-001
- **proof_mode:** SANDBOX_LIVE
- **target_server:** Stratex-Server
- **target_service:** Stratex strategy engine — Range Filter + VIDYA + Delta Volume scaffolding module
- **target_environment:** Sandbox — Binance USD-M demo venue (demo only; no live venue)
- **entrypoint:** Sandbox strategy runner on Stratex-Server, running the scaffolding module against the demo venue connector
- **trigger:** Manual sandbox run of the scaffolding module on the demo candle feed (resolved-pin configuration only)
- **input_fixture:** Demo candle feed from the Binance USD-M demo venue; resolved-pin configuration (P04 "Buy Scientum Trader" version, P05 sampling period 100, P09 BigBeluga VIDYA version, P10 VIDYA length 34, P14 LONG Delta ≥ +20%, P22 target range 1R–1.5R); plus a limit-exceeding test order for AC-03
- **expected_observable_result:** Sandbox log shows, for the same candles, Range Filter signal state, VIDYA trend state and Delta Volume reading (AC-04); the central risk engine rejects the limit-exceeding test order (AC-03); zero orders are emitted (AC-04, AC-05)
- **verification_method:** Inspect the sandbox log for the three indicator states per candle and for the risk-engine rejection; inspect configuration for resolved pins only and demo-only venue (AC-01, AC-05); inspect documentation for the gate and verdict-basis statements (AC-02, AC-06). HTTP 200, /health or process-up is NEVER proof.
- **evidence_destination:** Task evidence store under TASK-STRAT-IMPL-RANGEFILTER-001 (sandbox logs, configuration listing, risk-engine rejection log, documentation excerpts); five production evidence keys recorded in §12
- **safety_constraints:** Demo only; no live venue; no real money; leverage ≤3x; risk limits 0.1% per trade, heat 2%, daily breaker 3% enforced by the central risk engine; no unresolved pin value may be entered at any point in the run
- **cleanup_procedure:** Stop the sandbox run; cancel/purge any demo positions or orders created in the sandbox (none are expected); archive the sandbox logs with the task evidence; confirm the demo account is flat

## 12. Lifecycle / evidence

- **lifecycle_state:** DRAFT
- **claimable:** false
- **production_verified:** false
- **implemented:** false
- **tested:** false
- **merged:** false
- **deployed:** false
- **Production evidence (five keys — all EVIDENCE-PENDING):**
  - **merged_commit_sha:** EVIDENCE-PENDING
  - **ci_run_url:** EVIDENCE-PENDING
  - **deploy_proof:** EVIDENCE-PENDING
  - **live_behavioral_probe:** EVIDENCE-PENDING
  - **independent_verdict (non-author):** EVIDENCE-PENDING
- **Evidence note:** This record is DRAFT and not claimable. It becomes claimable only when it reaches READY_POOL after Gemini review and application of required modifications, per the TASK STANDARD. It must never be labelled production-verified: production verification requires all five evidence pieces above, each with reference, timestamp and result, plus an independent (non-author) verdict. Research/backtest results are not production evidence. A merge is not a deploy, and unit tests are not live behaviour.
- **Failure history:** none recorded for this task.
- **Review modification history:** none yet — Gemini quality-gate review pending.

## 13. What happens next

1. Gemini quality-gate review of this record (per TASK STANDARD Part C); required modifications applied before pool admission.
2. On READY_POOL, a worker claims the scaffolding scope only (AC-01–AC-06, §11 proof route).
3. Faithful implementation remains gated on DEP-01: the blocking pins (P06, P07, P08, P11, P12, P13, P15, P18, P19, P24, P25) must resolve from the PineTrades source, with evidence, before any faithful-implementation task is created. That future task is a separate record; it does not inherit this record's scope or sizing.

**End of TASK-STRAT-IMPL-RANGEFILTER-001 record.**
