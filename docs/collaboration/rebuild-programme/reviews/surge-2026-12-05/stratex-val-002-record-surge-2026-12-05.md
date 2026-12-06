Surge filing 2026-12-05. Source file: reviews/chatgpt-stratex-validation-designs-2026-12-04.md (programme reviews dir).
Design authored by the Dec-4 reviewer lanes (ChatGPT 6); normalized to
TASK-STANDARD-v1 shape by the surge preparer (Surge Preparer 8)
2026-12-05. Substance not invented — gaps marked BLOCKED_SOURCE.
Status: DRAFT. READY: NO. Claimable: false.

# RE-AUTHORED 2026-12-05 — surge normalization of the Dec-4 design sources.
# Not a recovered original. Original YAML is SOURCE_NOT_RECOVERABLE.
#
# Required carried-forward statement:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."
#
# Design author: ChatGPT 6
# Gate status: DRAFT
# READY: NO
# Claimable: false

# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum.
# target_host: Stratex-Server — valid strict enum; as stated in the source.
# scoreboard_tier: P0_SCOREBOARD — valid tier (Stratex lane, P0).
# priority: P0 — source states CRITICAL; normalized to P0.

task_id: STRATEX-VAL-002
legacy_id: STRATEX-VAL-002
title: Continuous Binance Demo Forward Test and Operational Proof
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - STRATEX-VAL-002
source_record_url: "https://chatgpt.com/c/6b1268f7-fdc0-83ee-88c9-0348b04ef7b8"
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
component: Strategy validation — demo forward test controller
task_type: validation_execution_reliability
priority: P0
author: ChatGPT 6
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  A historically convincing result does not demonstrate that the
  deployed strategy can operate safely. The demo test must establish
  that signals are translated into correct exchange orders, orders
  are not duplicated, stops actually protect the open position, the
  risk engine cannot be bypassed, exchange execution records
  reconcile with Stratex's ledger, trading costs and demo PnL are
  accurately represented, and the deployed strategy matches the
  strategy version that passed historical validation. A module that
  generates attractive demo PnL but mismanages stops, order state,
  risk or its ledger must fail validation.
user_impact: >-
  Demo validation is the only operational proof stage before any
  separate live authorization review; per the source, demo
  validation also does not establish live-market profitability.
desired_outcome: >-
  A fully reconciled forward-test record over at least 30
  consecutive calendar days and at least 100 fully closed trades per
  strategy-symbol combination, satisfying every execution-correctness,
  stop-discipline, risk-engine, ledger-truthfulness and
  demo-performance condition before DEMO_VALIDATED is assigned.
original_claim: null
canonical_claim: >-
  When the Stratex demo validation controller runs a frozen,
  historically qualified strategy version continuously against the
  approved Binance Demo environment, the system must produce a fully
  reconciled forward-test record over at least 30 consecutive
  calendar days and at least 100 fully closed trades per
  strategy-symbol combination, satisfying every
  execution-correctness, stop-discipline, risk-engine,
  ledger-truthfulness and demo-performance condition before
  assigning DEMO_VALIDATED.

scope_in:
  - Continuous Binance Demo execution with a frozen strategy version and parameters.
  - Order and fill reconciliation; stop protection monitoring.
  - Risk-engine invariant monitoring; position and exposure tracking.
  - Commission and funding reconciliation where supported.
  - Forward-test performance reporting; downtime and missed-event monitoring.
  - Demo pass/fail status generation.
scope_out:
  - Real-money execution; live capital allocation.
  - Increasing leverage or exposure to improve results.
  - Parameter optimization during the run; changing stop rules during validation.
  - Treating simulated execution as identical to live execution.
expected_deliverables:
  - Forward-test controller with deployment lock, running the frozen version continuously.
  - Reconciled execution/position/financial ledgers for the proof epoch.
  - Forward performance table and DEMO_VALIDATED / INSUFFICIENT_SAMPLE / DEMO_FAILED status record.

# Sizing and execution
estimated_worker_hours: 8
size_band: L
sizing_rationale: >-
  Source estimate: 8 hours maximum for validator implementation and
  activation (demo environment and credentials integration 1h;
  forward-test controller and deployment lock 1.5h; order and stop
  reconciliation 2h; risk and ledger invariants 1.5h; performance
  report and status logic 1h; activation and evidence tests 1h).
  Band L per TASK-STANDARD-v1 (6-8h). The 30-day/100-trade forward
  proof is a running validation process, not an 8-hour engineering
  deliverable; the estimate covers implementation and activation only.
implementation_approach: >-
  Per the source design: freeze the historically qualified version
  and configuration; run continuously on Binance Demo; group all
  partial fills/exits of one position into the same completed trade
  for sample counting; a partial exit is not another closed trade.
  If the demo environment does not provide sufficient funding
  records for a futures strategy, the ledger-truthfulness gate
  cannot be declared passed by silently omitting funding.
affected_files_or_services:
  - Stratex demo validation controller on Stratex-Server
  - Binance Demo API (demo product BLOCKED_SOURCE BS-101)
  - Stratex event ledger and risk engine
test_fixtures:
  - Frozen strategy versions qualified by STRATEX-VAL-001
  - Injected-failure tests for stop management (per AC-003 evidence)
  - Automated limit-breach tests for the risk engine (per AC-004 evidence)
resource_requirements:
  - Stratex-Server access.
  - Binance Demo API credentials (source depends_on).
  - Configured risk engine with approved numeric limits (BLOCKED_SOURCE BS-103).
risk_level: CRITICAL
rollback_plan: >-
  Demo-only execution. On a failed epoch (changed configuration,
  corrupted state, unreconciled restart), invalidate the proof
  epoch, preserve its deployment manifest and ledgers, and start a
  new epoch with a new deployment manifest; no compensating trades
  are placed to repair an epoch.

# BLOCKED_SOURCE register (from the source, BS-101..BS-109): Binance
# demo product (BS-101); trading universe (BS-102); numeric risk
# limits (BS-103); stop execution rule (BS-104); ledger source access
# (BS-105); demo funding (BS-106); partial-fill treatment (BS-107);
# availability threshold (BS-108); live canary limits (BS-109).

# Acceptance criteria — six criteria, as given in the source.
acceptance_criteria:
  - ac_id: STRATEX-VAL-002-AC-01
    description: >-
      Continuous running and frozen deployment (AC-001 in source).
    given: >-
      An approved strategy version and demo account.
    when: >-
      The forward-test controller activates that version.
    then: >-
      The exact strategy version runs continuously with its original configuration throughout the proof period.
    measurable_assertion: >-
      Minimum 30 consecutive calendar days; minimum 100 closed trades for each strategy-symbol combination; proposed runner availability >=99.5% (BLOCKED_SOURCE BS-108 pending approval); 100% of expected completed strategy candles processed or explicitly accounted for; zero unhandled missing market-data intervals; zero silent strategy restarts or state resets; no strategy-code or parameter modification during the measurement period; a code/configuration change, corrupted state or unreconciled restart invalidates the proof epoch and a new epoch starts with a new deployment manifest.
    evidence_to_capture:
      - Deployment manifest, uptime monitor, processed-candle counters, restart log, configuration hashes and trade-count report.
    failure_condition: >-
      Insufficient window, insufficient sample, undocumented restart, changed configuration or unreconciled missing market data.
  - ac_id: STRATEX-VAL-002-AC-02
    description: >-
      Execution correctness (AC-002 in source).
    given: >-
      A strategy produces an approved entry or exit signal.
    when: >-
      Stratex submits and manages the corresponding exchange orders.
    then: >-
      Every signal and every exchange order has traceable, consistent execution state.
    measurable_assertion: >-
      100% of generated signals recorded with signal IDs; 100% of submitted order intents have a corresponding exchange order ID or documented exchange rejection; zero unexplained exchange orders; zero duplicate exposure from replaying an already processed signal; zero fills missing from the Stratex event ledger; every rejection, partial fill, cancellation and replacement has a recorded reason and final state; idempotent client order identifiers (or equivalent) are used; after disconnects the controller reconciles exchange order state and does not blindly repeat uncertain submissions.
    evidence_to_capture:
      - Signal-to-order mapping, exchange order snapshots, fill ledger, duplicate-order tests and reconciliation report.
    failure_condition: >-
      Any unexplained duplicate, orphaned order, missing fill or incorrect strategy execution.
  - ac_id: STRATEX-VAL-002-AC-03
    description: >-
      Stop discipline and position protection (AC-003 in source).
    given: >-
      A strategy has an open position.
    when: >-
      Stratex manages the position and its protective stop (B: 2 x ATR(20); C: approved five-bar swing level; D: 2 x ATR(14), per the source).
    then: >-
      The position remains protected by the correct strategy-specific stop.
    measurable_assertion: >-
      100% of opened positions have an accepted protective stop; no position remains without confirmed protection for more than 2 seconds after its exchange fill; every stop's side, quantity and trigger price are correct after precision rounding; 100% of partial exits cause the remaining protected quantity to be checked and updated; zero accidental cancellation of the only protective stop; every triggered or rejected stop produces an auditable event; for multi-order stop replacement, protection is preserved until the replacement stop is confirmed.
    evidence_to_capture:
      - Position lifecycle trace, stop order history, trigger records, stop-to-position mapping and injected-failure test results.
    failure_condition: >-
      Any confirmed wrong-side stop, missing stop, unprotected exposure exceeding 2 seconds, incorrect stop quantity or stop-management logic that violates the strategy specification.
  - ac_id: STRATEX-VAL-002-AC-04
    description: >-
      Risk-engine compliance (AC-004 in source).
    given: >-
      An approved risk configuration and an order request from B, C or D.
    when: >-
      The risk engine evaluates the order.
    then: >-
      Every order passes all configured risk checks before execution.
    measurable_assertion: >-
      100% of orders pass the configured pre-trade risk validation; zero trades exceed the approved risk-per-trade limit; zero orders breach maximum notional or leverage constraints; zero trades bypass portfolio-level exposure checks; zero trades bypass daily loss and emergency kill-switch rules; rejected orders cannot subsequently be executed through a retry or alternate strategy path; every risk approval or rejection contains a reason code, configuration version and relevant calculated values. Source note: without approved numeric risk limits, AC-004 cannot pass — zero breaches of undefined limits is not evidence of compliance (BS-103).
    evidence_to_capture:
      - Risk-engine decision ledger, configured risk limits, rejected-order traces and automated limit-breach tests.
    failure_condition: >-
      Any confirmed risk-engine bypass, invalid approval, excess position risk, leverage breach or disabled mandatory protection.
  - ac_id: STRATEX-VAL-002-AC-05
    description: >-
      Ledger truthfulness and exchange reconciliation (AC-005 in source).
    given: >-
      Binance Demo reports trades, orders, commissions and applicable funding events.
    when: >-
      The Stratex ledger reconciles its internal records with exchange records.
    then: >-
      Every financial and position event is accounted for, with gross trading PnL, commission, slippage estimate, funding, net trading PnL, unrealized PnL and realized PnL distinguished; demo-generated records and independently calculated shadow estimates are visibly distinguished and an estimate is never displayed as an exchange-confirmed charge.
    measurable_assertion: >-
      100% of exchange fills map to internal ledger entries; 100% of order commissions accounted for; 100% of realized PnL entries reconcile after exchange precision normalization; 100% of applicable funding entries accounted for; no unexplained missing or additional trade; no duplicated commission or PnL event; no unresolved position-size discrepancy; every reconciliation difference has a recorded reason and resolution.
    evidence_to_capture:
      - Binance reconciliation extracts, internal ledger, per-event matching report, funding reconciliation and discrepancy-resolution log.
    failure_condition: >-
      Any unresolved financial or position discrepancy, unaccounted commission, missing applicable funding event, or misleading representation of estimated values as actual fills.
  - ac_id: STRATEX-VAL-002-AC-06
    description: >-
      Demo performance screen and validation status (AC-006 in source).
    given: >-
      The minimum forward-test window and sample requirements have been satisfied.
    when: >-
      The validation controller evaluates demo performance.
    then: >-
      It generates the same mandatory six-metric table used in Task 001, calculated from actual recorded demo fills and costs, and assigns DEMO_VALIDATED only when every condition passes.
    measurable_assertion: >-
      DEMO_VALIDATED requires: minimum forward-test window satisfied; at least 100 fully closed trades per strategy-symbol combination; all execution, stop, risk and ledger criteria pass; net expectancy after recorded costs greater than zero; net profit factor greater than 1.00; maximum drawdown within the approved configured strategy drawdown limit; evidence bundle complete and reviewed. Insufficient sample leaves the status INSUFFICIENT_SAMPLE. A successful demo screen is evidence of performance in that demo environment only.
    evidence_to_capture:
      - Forward performance table, complete position ledger, drawdown curve, risk configuration, sample count and validation status record.
    failure_condition: >-
      Any failed operational criterion, missing metric, insufficient sample, unapproved risk limit or failure of the specified performance screen.

# Dependencies
dependencies:
  - id: STRATEX-VAL-001
    owning_lane: STRATEX
    service_resource: Historical backtest harness and its metrics contract
    required_state: HISTORICALLY_QUALIFIED_FROZEN_VERSION
    exact_prerequisite: >-
      Task 001 completed for the strategy version under test (source depends_on: 'Task 001; approved strategy configurations; configured risk engine; Binance Demo API credentials').
    independence: VAL-002 consumes VAL-001's qualified frozen version; it does not re-run or alter the historical evaluation.
dependency_status: >-
  Source status: BLOCKED_PENDING_TASK_001_AND_RISK_CONFIGURATION.

# Live-proof route: all 13 TASK-STANDARD-v1 keys.
live_proof_route:
  proof_route_id: STRATEX-VAL-002
  proof_mode: SANDBOX_LIVE
  target_server: Stratex-Server
  target_service: Stratex demo validation controller (frozen strategy version on Binance Demo)
  target_environment: Binance Demo environment (exact demo product BLOCKED_SOURCE BS-101) driven from Stratex-Server; demo only, no real-money execution.
  entrypoint: >-
      Activation of the frozen, historically qualified strategy version by the forward-test controller with a deployment manifest (source route text: 'Task 002 PASS -> DEMO_VALIDATED -> separate production authorization review -> limited-capital live canary'; no automatic live promotion is permitted, and numeric live limits are BLOCKED_SOURCE in the source).
  trigger: Deployment-ready frozen version handed over from STRATEX-VAL-001.
  input_fixture: Frozen strategy version + configuration hash; approved demo account; configured risk engine; injected-failure and limit-breach test cases.
  expected_observable_result: At least 30 consecutive days and at least 100 fully closed trades per strategy-symbol combination, fully reconciled, with DEMO_VALIDATED assigned only when AC-001..AC-006 all pass.
  verification_method: Continuous uptime/candle counters, signal-to-order mapping, stop lifecycle traces, risk decision ledger and exchange-vs-ledger reconciliation over the whole epoch (AC-001..AC-005), then the six-metric performance screen (AC-006).
  evidence_destination: >-
    Source five-piece evidence contract: (1) deployment manifest
    (strategy/version, configuration hash, Git SHA, Binance demo
    product, environment, redacted account identifier, proof
    start/end); (2) continuous-running evidence; (3) execution and
    position ledger; (4) financial reconciliation; (5) signed proof
    decision (criterion-by-criterion PASS/FAIL/BLOCKED, reviewer,
    timestamp, evidence hashes, approved next state).
  safety_constraints: Demo only; no parameter or stop-rule changes during the run; no leverage/exposure increases to improve results; live canary requires separate approved capital/risk limits, production API permission confirmation, maximum notional/exposure controls, emergency-stop procedures and an explicit human go/no-go (all per the source).
  cleanup_procedure: At epoch end or invalidation, stop the controller, preserve the deployment manifest, ledgers and reconciliation bundle, and record the final validation status; no positions are carried into a new epoch without a new manifest.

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

End of STRATEX-VAL-002 record.
