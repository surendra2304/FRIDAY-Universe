Surge filing 2026-12-05. Source file: reviews/chatgpt-task-a-standalone-record-2026-12-04.md (programme reviews dir); full record also in reviews/chatgpt-stratex-implementation-pack-2026-12-04.md (TASK A section).
Design authored by the Dec-4 reviewer lanes (ChatGPT 2, per the
source file). Normalized to TASK-STANDARD-v1 shape by the surge preparer
2026-12-05. Substance not invented — gaps marked BLOCKED_SOURCE.
The standalone source is a structured extract; the full verbatim record
text lives in the ChatGPT conversation named in the source file and in
the implementation pack on disk. Acceptance criteria below carry the
substance the on-disk sources state.
Status: DRAFT — BLOCKED_SOURCE (source register BS-A01–BS-A16 open).
READY: NO. Claimable: false.

# RE-AUTHORED 2026-12-05 — surge normalization of the Dec-4 design sources.
# Not a recovered original. Original YAML is SOURCE_NOT_RECOVERABLE.
#
# Required carried-forward statement:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."
#
# Design author: ChatGPT 2
# Gate status: DRAFT — BLOCKED_SOURCE
# READY: NO
# Claimable: false
#
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum; as stated in the source.
# target_host: Stratex-Server — valid strict enum; as stated in the source.
# scoreboard_tier: P0_SCOREBOARD — valid tier; as stated in the source.
# priority: P0 — as stated in the source.
#
# BLOCKED_SOURCE ITEMS
# Source register BS-A01–BS-A16 (standalone record). Execution gates
# flagged in the source: runtime position-mode check; the durable
# HALTED-state store and the deployed strategy registry must be
# identified before the live probe is accepted. Coordinator flag carried
# in the source: conditional-order placement path (Binance Algo Service
# vs /fapi/v1/order) must be pinned consistently at gate.
task_id: TASK-A-STRATEX-CENTRAL-RISK-001
legacy_id: TASK-A-STRATEX-CENTRAL-RISK
title: Central Risk Engine and Mandatory Order-Control Enforcement (TASK A)
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-A-STRATEX-CENTRAL-RISK
source_record_url: "https://chatgpt.com/c/6b126648-6380-83e8-9e16-8877ccf9f9d9"

source_board_state: null
original_status: null
original_evidence_summary: null

recreation_batch: RECREATE-SURGE-2026-12-05
record_disposition: ACTIVE_RECREATE
duplicate_of: null
supersedes: null
created_at: "2026-12-05"
schema_version: "1.0"

# Ownership
lane: STRATEX
affected_agents:
  - STRATEX
component: Stratex daemon central risk engine
task_type: risk_engine
priority: P0
author: ChatGPT 2
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  The three strategy modules must not implement separate or inconsistent
  risk controls. Without one shared enforcement point, separate
  strategies could each pass their own checks while collectively
  exceeding portfolio heat, continuing after the daily loss threshold,
  increasing position size following losses, or creating positions
  without confirmed stop-loss protection. The Stratex daemon needs one
  central risk authority between every strategy's signal generation and
  exchange execution. (Implementation pack, TASK A §1.)

user_impact: >-
  Uncontrolled strategy order flow can exceed the owner's risk limits
  (0.1% per trade, 2% portfolio heat, 3% daily-loss breaker, 3x
  leverage) on the demo account and invalidate all forward-test
  evidence.

desired_outcome: >-
  One shared central risk engine enforcing the settled parameters for
  every Stratex order: risk_equity = totalMarginBalance from the latest
  verified snapshot before authorization (never availableBalance, never
  a stale cache; snapshot failure = rejection); risk 0.1%/trade with
  quantity derived from entry-to-stop distance, floored to step size,
  never rounded up, below-minimum = reject; portfolio heat ≤2%
  including pending-entry reservations, no netting of opposing
  exposures; daily-loss breaker 3% on adjusted daily PnL — on trip:
  persist HALTED first, cancel ENTRY orders only, close positions via
  reduceOnly market orders, cancel protective stops only after close
  fills confirm; HALTED persists across restarts and UTC rollover, no
  automatic re-arm.

original_claim: null

canonical_claim: >-
  When the Stratex daemon submits, modifies or manages a trading order
  under an account, position and risk state, the central risk engine
  must calculate and enforce the specified per-trade risk, portfolio
  heat, daily loss, leverage, margin and position-protection
  restrictions, producing an auditable accept, resize, reject or halt
  outcome, satisfying all configured risk limits and preventing any
  strategy from bypassing enforcement. (Implementation pack, TASK A
  claim.)

scope_in:
  - One shared risk evaluation and enforcement service within the Stratex daemon.
  - Authorization contract authorize_entry(strategy_id, symbol, side, entry_price, stop_price, config_hash) — quantity/notional/leverage/multiplier/add flags structurally ABSENT from the API.
  - One-use authorizations with risk reservation and fill reconciliation; machine-readable reason codes — the on-disk sources assert 31 enumerated codes (INVALID_REQUEST … RISK_ENGINE_UNAVAILABLE) but the enumeration itself is not carried in either on-disk source (implementation pack, TASK A; standalone extract): BLOCKED_SOURCE (source register BS-A01–BS-A16).
  - Structural bans: no add_position/pyramid/averaging-down/recovery-multiplier operations exist.
  - HOUSE SAFETY CONVENTION: one active position/reservation per symbol across the whole One-way account, across all strategy IDs.
  - Isolated margin enforced + verified per symbol; leverage ≤3x enforced + verified.
scope_out:
  - Hedge Mode closing adapter (verified One-way Mode is a deployment prerequisite; Hedge Mode returns POSITION_MODE_UNSUPPORTED).
  - Strategy signal logic (owned by TASK B / B0 / strategy records).

expected_deliverables:
  - Central risk engine enforcing the settled parameters for all callers.
  - Acceptance and blocker record: completed AC-A1–AC-A7 matrix, evidence references, outstanding BLOCKED_SOURCE items and authorized approval (implementation pack).

# Sizing and execution
estimated_worker_hours: 8
size_band: L

sizing_rationale: >-
  Sizing CONFIRMED in the source: 8h maximum (L), breakdown totals 8.0h;
  assumes the existing daemon + demo adapter are operational (missing
  infrastructure = separate dependency, not hidden work).

implementation_approach: >-
  Implement the shared risk engine per the settled parameters in
  desired_outcome. Position mode is a FACT TO RECOVER at execution
  (GET /fapi/v1/positionSide/dual).

affected_files_or_services:
  - Stratex daemon on Stratex-Server
  - Binance USDⓈ-M Futures Demo (demo-fapi)

test_fixtures: BLOCKED_SOURCE

resource_requirements:
  - Stratex-Server access.
  - Binance demo-fapi access.

risk_level: CRITICAL

rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — as given in the on-disk sources (standalone
# record AC-A1–AC-A7). Given/When/Then, measurable assertion, evidence
# and failure prose carried in from the implementation pack (TASK A
# §4) by the 2026-12-06 gate-REVISE fix, mapped by topic: record
# AC-A2 ← pack AC-A1; AC-A3 ← pack AC-A2 + AC-A6; AC-A4 ← pack AC-A3;
# AC-A5 ← pack AC-A5; AC-A7 ← pack AC-A7. Fields the pack genuinely
# lacks remain BLOCKED_SOURCE: AC-A1 (the pack carries no
# snapshot-preflight prose — the risk_equity definition is itself a
# BLOCKED_SOURCE note inside pack AC-A1) and AC-A6 given/when (the
# pack contains no restart prose; its persistence/re-arm statements
# are carried into AC-A6 from pack AC-A3).
acceptance_criteria:
  - ac_id: AC-A1
    description: Preflight/snapshot/config — risk equity taken from the latest verified totalMarginBalance snapshot before authorization; snapshot failure = rejection.
    given: As specified in the source record (standalone extract; implementation pack TASK A §4 AC-A1 "Enforce position sizing from stop distance").
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: AC-A2
    description: Quantity calculation — 0.1% risk per trade, quantity derived from entry-to-stop distance, floored to step size, never rounded up; below-minimum = reject (never enlarge risk).
    given: A valid account-risk input, proposed entry price, stop-loss price and verified exchange instrument metadata.
    when: A strategy requests a position.
    then: >-
      The risk engine must calculate the maximum permitted position
      using: risk_budget = 0.001 × risk_equity; stop_distance =
      abs(entry_price - stop_price); quantity = risk_budget /
      (stop_distance × contract_multiplier). The submitted quantity
      must be rounded down to exchange-permitted precision and must
      not produce planned entry-to-stop price risk greater than 0.1%
      of the selected risk equity.
    measurable_assertion: >-
      Every accepted entry has a recorded risk budget, entry, stop,
      contract multiplier, calculated quantity and resulting planned
      stop risk. Requests with invalid or missing stop distance are
      rejected. Requests that cannot satisfy the risk limit after
      exchange quantity rounding are rejected rather than rounded
      upwards.
    evidence_to_capture: >-
      Deterministic sizing test output; input/output fixtures;
      calculated risk budget; stop distance; quantity before and
      after exchange rounding; risk-engine decision log; demo order
      record where applicable.
    failure_condition: >-
      Any accepted order exceeds the 0.1% planned price-risk
      allowance, uses an unverified multiplier or quantity filter,
      or is accepted without a valid stop.
  - ac_id: AC-A3
    description: Heat rejection + no-add enforcement — portfolio heat ≤2% including pending-entry reservations; no netting of opposing exposures; unprotected or unclassified exposure blocks new entries; martingale and averaging down structurally prohibited.
    given: >-
      The current portfolio's recorded open-position risk and a new
      proposed position's calculated risk; and a previous losing
      trade, an existing losing position or a strategy request to
      increase exposure at a worse average entry price.
    when: >-
      The engine evaluates the additional exposure; and the strategy
      requests a new position or additional quantity.
    then: >-
      The resulting portfolio heat must never exceed 2%; and the
      engine must not increase risk in response to prior losses and
      must reject averaging-down exposure.
    measurable_assertion: >-
      An order that would take calculated heat above 2% is rejected.
      An order whose resulting calculated heat is within the 2%
      limit may be accepted, subject to all other controls. The
      reported heat must be reproducible from the recorded position
      and stop data. The configured per-trade risk allowance remains
      0.1% irrespective of consecutive losses or previous trade
      outcomes. An exposure-increasing request that averages down
      into a losing position is rejected. The engine produces a
      reason code for each rejection.
    evidence_to_capture: >-
      Portfolio heat calculation snapshots; individual position-risk
      records; new-order risk reservation; accepted/rejected
      decision logs; controlled demo account state before and after
      the request; sequential-loss test fixtures; calculated risk
      budgets before and after losses; attempted averaging-down
      request; rejection log; position and quantity snapshots.
    failure_condition: >-
      The engine accepts an order that takes calculated heat above
      2%, omits an existing position from the calculation, or cannot
      reproduce its heat calculation from recorded inputs. Position
      risk increases because of a previous loss, the engine enlarges
      quantity as a recovery mechanism, or an averaging-down request
      is accepted.
  - ac_id: AC-A4
    description: Breaker trip/latch/safe execution — 3% daily-loss breaker on adjusted daily PnL (external flows reconciled out; commission/funding not double-subtracted); on trip persist HALTED first, cancel ENTRY orders only, close via reduceOnly market orders, cancel protective stops only after close fills confirm.
    given: An active demo account, existing positions, outstanding entry orders and an authoritative daily-loss state.
    when: The recorded daily loss reaches or exceeds 3%.
    then: >-
      The engine must: activate the daily halt; cancel outstanding
      entry orders; submit reduce-only closing orders for open
      positions; refuse all new entry requests; preserve the
      disabled state across the next UTC day boundary; permit new
      entries only after an explicit re-arm.
    measurable_assertion: >-
      At the 3% trigger, the halt state changes to active; all
      identified outstanding entries receive cancellation requests;
      all identified open positions receive reduce-only closing
      requests; and subsequent entry requests are rejected.
      Advancing the simulated clock to the next UTC day does not
      clear the halt. An explicit authorized re-arm is required
      before entries are accepted.
    evidence_to_capture: >-
      Pre-trigger account state; daily-loss input; breaker
      transition event; exchange cancellation acknowledgements;
      reduce-only order acknowledgements and fills; post-trigger
      account position state; next-UTC-day test; explicit re-arm
      event; subsequent entry decision.
    failure_condition: >-
      The engine allows a new entry after the trigger, omits an
      outstanding entry from cancellation, attempts a non-reduce-only
      emergency close, silently clears the halt at UTC rollover, or
      reports successful closure without exchange confirmation.
  - ac_id: AC-A5
    description: Stop-confirmation gating — a position is not PROTECTED until the exchange confirms its stop.
    given: An accepted entry request.
    when: The exchange reports a position fill.
    then: >-
      The engine must establish and verify the corresponding
      protective stop-loss before considering the position protected
      or permitting continued normal operation. If protection cannot
      be confirmed, the engine must prevent further entries and
      initiate a reduce-only close of the unprotected exposure.
    measurable_assertion: >-
      Every open position recorded as protected has a matching
      exchange-confirmed stop-loss with the correct instrument, side
      and quantity coverage. Failed, rejected, missing or
      unconfirmed protective orders cannot be treated as successful
      protection.
    evidence_to_capture: >-
      Entry order and fill records; protective-stop request;
      exchange response; stop order identifier and state; matched
      position snapshot; induced stop-rejection test; emergency
      reduce-only closing requests and fills.
    failure_condition: >-
      Any open position is accepted as protected without an
      exchange-confirmed matching stop, or the engine continues
      opening new positions after a protection failure.
  - ac_id: AC-A6
    description: Restart persistence + explicit re-arm — HALTED persists across restarts and UTC rollover; no automatic re-arm; re-arm = explicit authorized record, not before the next UTC day for a daily-loss trip.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: >-
      The disabled state is preserved across the next UTC day
      boundary, and new entries are permitted only after an explicit
      re-arm (implementation pack, TASK A AC-A3).
    measurable_assertion: >-
      Advancing the simulated clock to the next UTC day does not
      clear the halt. An explicit authorized re-arm is required
      before entries are accepted (implementation pack, TASK A
      AC-A3).
    evidence_to_capture: >-
      Next-UTC-day test; explicit re-arm event; subsequent entry
      decision (implementation pack, TASK A AC-A3).
    failure_condition: >-
      The halt is silently cleared at UTC rollover (implementation
      pack, TASK A AC-A3).
  - ac_id: AC-A7
    description: Sole authorization path — the central risk engine is mandatory for all strategies; no strategy may bypass enforcement.
    given: An entry request originating from Turtle, Double VWAP or Bollinger + RSI.
    when: The request reaches Stratex order execution.
    then: It must pass through the same central risk evaluation and enforcement path.
    measurable_assertion: >-
      All three strategy-originated entry flows produce a central
      risk decision identifier before exchange submission. No
      strategy has a callable execution path that submits an entry
      without this decision.
    evidence_to_capture: >-
      Integration tests for all three strategy interfaces;
      decision-to-order correlation logs; code/dependency review;
      negative test demonstrating that a missing or denied risk
      authorization prevents exchange submission.
    failure_condition: >-
      A strategy can submit an order without a successful TASK A
      authorization, or uses a separate risk implementation with
      different limits.

# Dependencies
dependencies:
  []
dependency_status: >-
  None. TASK A is the shared prerequisite: TASK B, TASK C, TASK D, B0
  and the caller migration all depend on it (implementation pack
  delivery order).

# Live-proof route: route id and mode as given in the source; the full
# 13-key route text is in the source record / implementation pack.
live_proof_route:
  proof_route_id: PR-TASK-A-SANDBOX-LIVE-01
  proof_mode: SANDBOX_LIVE
  target_server: Stratex-Server
  target_service: Stratex daemon central risk engine
  target_environment: Binance USDⓈ-M Futures Demo (demo-fapi)
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    Authorized trade / over-heat rejection / breaker trip with
    protective stops surviving / restart persistence + re-arm
    (standalone record proof route summary).
  verification_method: BLOCKED_SOURCE
  evidence_destination: BLOCKED_SOURCE
  safety_constraints: Demo only. No mainnet trading or real-money execution.
  cleanup_procedure: BLOCKED_SOURCE

# Lifecycle and evidence
status: DRAFT
claimable: false
implemented: false
tested: false
merged: false
deployed: false
production_verified: false

evidence:
  merged_commit_sha: EVIDENCE-PENDING
  ci_run_url: EVIDENCE-PENDING
  deploy_proof: EVIDENCE-PENDING
  live_behavioral_probe: EVIDENCE-PENDING
  independent_verdict: EVIDENCE-PENDING

End of TASK-A-STRATEX-CENTRAL-RISK-001 record.
