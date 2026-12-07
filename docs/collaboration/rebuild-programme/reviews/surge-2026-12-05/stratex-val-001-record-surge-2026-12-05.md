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
# task_class: research_only — valid TASK-STANDARD-v1.1 enum (offline
# historical research; production_verified stays false permanently).
# target_host: Stratex-Server — valid strict enum; as stated in the source.
# scoreboard_tier: P0_SCOREBOARD — valid tier (Stratex lane, P0).
# priority: P0 — source states CRITICAL; normalized to P0.

task_id: STRATEX-VAL-001
legacy_id: STRATEX-VAL-001
title: Historical Backtest Harness and Cost-Adjusted Strategy Evaluation
task_class: research_only

# Identity and lineage
legacy_source_ids:
  - STRATEX-VAL-001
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
component: Strategy validation — historical backtest harness
task_type: validation_research_infrastructure
priority: P0
author: ChatGPT 6
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  The existing strategy modules (B — Turtle Donchian; C — Double VWAP
  Retest; D — Bollinger Squeeze + RSI) require a common historical
  validation mechanism. A strategy must not be evaluated using
  candle-only execution assumptions that systematically produce
  favorable fills, zero commissions, zero slippage, ignored funding
  costs, randomized train/test splitting, future information in
  indicators or trade execution, in-sample results presented as
  out-of-sample evidence, a small sample represented as proof, or
  aggregated results that conceal a losing individual instrument.
  Build one reusable harness that evaluates B, C and D under the same
  accounting, cost, data-integrity and reporting standards.
user_impact: >-
  Without a cost-adjusted, reproducible harness, strategy promotion
  decisions rest on flattering backtests; per the source, a backtest
  can qualify a strategy for demo testing but can never establish
  that it is profitable or proven.
desired_outcome: >-
  A deterministic, reproducible, cost-adjusted backtest report per
  strategy-symbol combination (in-sample, out-of-sample, bull, bear
  and sideways slices) under the minimum closed-trade requirement of
  100 trades per strategy-symbol combination before any research
  verdict, with every report labelled BACKTEST_RESEARCH_ONLY.
original_claim: null
canonical_claim: >-
  When the Stratex validation engine evaluates a frozen strategy
  version against complete and verified historical Binance market
  data, the system must produce a deterministic, reproducible,
  cost-adjusted backtest report containing in-sample, out-of-sample,
  bull, bear and sideways results, satisfying the minimum
  closed-trade requirement of 100 trades per strategy-symbol
  combination before issuing any research verdict, and must not
  describe any strategy as profitable or proven.

scope_in:
  - Binance historical candle ingestion and strategy-specific timeframe support.
  - Data validation and provenance; in-sample/out-of-sample separation.
  - Bull/bear/sideways regime classification (proposed BTC benchmark — BLOCKED_SOURCE pending approval, BS-005).
  - Realistic execution and transaction-cost modeling (fee, slippage, funding).
  - Deterministic trade simulation; strategy-by-strategy metrics; the exact reporting table in AC-05.
  - Minimum 100-trade verdict gate; reproducible evidence storage.
scope_out:
  - Live exchange execution; strategy parameter optimization or automatic tuning.
  - Capital allocation decisions; claims of real-world profitability.
  - Modifying B, C or D strategy logic to improve results.
  - Automatically promoting a backtest-passing strategy to production.
expected_deliverables:
  - Reusable historical backtest harness evaluating B, C and D under one accounting/cost/data standard.
  - Machine-readable metrics JSON, CSV results table and rendered report per strategy-symbol combination.
  - Five-piece research evidence bundle as defined in the live_proof_route section.

# Sizing and execution
estimated_worker_hours: 8
size_band: L
sizing_rationale: >-
  Source estimate: 8 hours maximum (data adapter and validation
  1.5h; split and regime classification 1h; execution-cost model 2h;
  simulation and reproducibility checks 1.5h; metrics and sample
  gating 1h; evidence and regression tests 1h). Band L per
  TASK-STANDARD-v1 (6-8h). If the existing data infrastructure is
  insufficient, the missing dependency is recorded as BLOCKED_SOURCE;
  realistic cost modeling is not removed to fit the estimate.
implementation_approach: >-
  Per the source design: one harness over frozen strategy versions;
  chronological 70/30 in-sample/out-of-sample split is a PROPOSED
  policy (BLOCKED_SOURCE BS-004 — obtain approval before the first
  scored execution); proposed BTCUSDT daily regime classifier
  (close vs SMA(200) and its 20-candle slope) is BLOCKED_SOURCE
  BS-005 pending approval. Source status vocabulary (BLOCKED,
  BACKTEST_RUNNING, BACKTEST_RESEARCH_ONLY, INSUFFICIENT_SAMPLE,
  BACKTEST_REJECTED, DEMO_FORWARD_RUNNING, DEMO_FAILED,
  DEMO_VALIDATED, RETIRED, LIVE_CANARY_PENDING) governs all outputs;
  the word PROVEN is never used as a synonym for a successful backtest.
affected_files_or_services:
  - Stratex validation engine / backtest harness on Stratex-Server
  - Binance historical market data (candles, funding history)
  - Strategy signal modules B, C and D (evaluated, not modified)
test_fixtures:
  - Frozen strategy versions for B (BTCUSDT, ETHUSDT, 4H), C (15M; symbol universe BLOCKED_SOURCE BS-002), D (1H; symbol universe BLOCKED_SOURCE BS-002)
  - Historical candle datasets with recorded coverage percentage and source hash per combination
resource_requirements:
  - Stratex-Server access.
  - Binance historical market-data access.
  - Approved risk configuration (BLOCKED_SOURCE BS-012).
risk_level: CRITICAL
rollback_plan: >-
  Research-only harness: no live orders and no position state exist
  to roll back. On a failed or blocked run, preserve the run
  manifest, dataset manifest and gap report, mark the affected
  criterion BLOCKED/FAIL per the source, and do not issue a scored
  report from an incomplete dataset.

# BLOCKED_SOURCE register (from the source, BS-001..BS-013): market
# type (BS-001); C and D symbol universes (BS-002); historical date
# range (BS-003); IS/OOS proportion (BS-004); regime classification
# (BS-005); historical fee schedule (BS-006); slippage calibration
# (BS-007); funding source (BS-008); B strategy formula details
# (BS-009); C strategy formula details (BS-010); D strategy formula
# details (BS-011); risk-engine limits (BS-012); historical execution
# data granularity (BS-013). An unresolved BLOCKED_SOURCE item
# prevents a PASS decision for the affected acceptance criterion.

# Acceptance criteria — five criteria, as given in the source.
acceptance_criteria:
  - ac_id: STRATEX-VAL-001-AC-01
    description: >-
      Historical data completeness and provenance (AC-001 in source).
    given: >-
      The approved market type, symbol universe, historical date range and timeframes are configured.
    when: >-
      The backtest engine imports Binance candle data.
    then: >-
      It loads B at BTCUSDT and ETHUSDT on 4H candles, C on its approved symbols using 15M candles, and D on its approved symbols using 1H candles; preserves UTC timestamps, OHLCV values, source identity and original candle open times; detects duplicate, missing, malformed and out-of-order candles; and reconciles missing periods against the source before accepting the dataset.
    measurable_assertion: >-
      Zero unresolved duplicate candle timestamps; zero malformed accepted candles; zero silently ignored gaps; 100% of accepted candles have valid timestamps and OHLCV fields; all strategy-symbol-timeframe combinations have a recorded data-coverage percentage and source hash.
    evidence_to_capture:
      - Dataset manifest, ingestion log, gap report and data checksums.
    failure_condition: >-
      Any unresolved required candle gap, data corruption, missing approved market source, or missing instrument specification results in BLOCKED or FAIL. The engine must not silently produce a scored report.
  - ac_id: STRATEX-VAL-001-AC-02
    description: >-
      Correct chronological split and market-regime reporting (AC-002 in source).
    given: >-
      A complete approved historical dataset and frozen research split configuration.
    when: >-
      The engine constructs its evaluation periods.
    then: >-
      It separates the historical data into chronological in-sample and out-of-sample periods and assigns bull, bear and sideways regime labels to the evaluated trades.
    measurable_assertion: >-
      100% of scored trades are assigned to the correct chronological evaluation period; no randomized split is used; no strategy configuration is altered after out-of-sample evaluation begins; every reported result includes in-sample, out-of-sample and regime-specific trade counts; regime-specific reports clearly identify insufficient samples instead of presenting misleading verdicts.
    evidence_to_capture:
      - Split manifest, regime-label dataset, strategy configuration hashes and boundary-validation tests.
    failure_condition: >-
      Any look-ahead leakage, mixed train/test trade, post-hoc configuration change or unapproved regime convention blocks the report.
  - ac_id: STRATEX-VAL-001-AC-03
    description: >-
      Realistic execution, commission, slippage and funding accounting (AC-003 in source).
    given: >-
      A frozen strategy, verified market data and approved execution-cost configuration.
    when: >-
      The simulator executes a historical signal.
    then: >-
      It calculates trade results using a documented execution model accounting for commission on every applicable entry and exit fill, maker/taker treatment based on the simulated order type, slippage, funding at applicable funding events, price gaps through stops, partial fills and partial exits, and exchange precision and instrument filters; a signal at a completed candle close cannot fill at an earlier price, and a stop crossed by a gap must not automatically receive a favorable fill at the stop price.
    measurable_assertion: >-
      Every closed trade has a complete gross-to-net reconciliation; commission, slippage and funding are separately recorded; no trade receives zero costs unless an approved cost rule explicitly permits it; no stop gap receives an automatically favorable fill; cost calculations reconcile to the recorded position and fill quantities within exchange precision.
    evidence_to_capture:
      - Per-fill cost ledger, fee configuration, funding dataset, execution-model test output and gap scenarios.
    failure_condition: >-
      Missing costs, unexplained cost differences, favorable impossible fills, unsupported funding assumptions or unavailable execution calibration produce FAIL or BLOCKED.
  - ac_id: STRATEX-VAL-001-AC-04
    description: >-
      Deterministic strategy simulation (AC-004 in source).
    given: >-
      An identical candle dataset, frozen strategy configuration, cost model and simulator version.
    when: >-
      The same historical backtest is executed twice.
    then: >-
      The simulator produces identical signals, order decisions, fills, closed trades and metric results within the declared numerical precision.
    measurable_assertion: >-
      Identical input hashes; identical configuration hashes; identical trade counts; identical trade sequence and directions; identical exit classifications; identical metric outputs within defined rounding precision; automated tests detect future-data access and candle-boundary leakage.
    evidence_to_capture:
      - Two independent run manifests, output comparison and automated test report.
    failure_condition: >-
      Non-reproducible execution, look-ahead leakage, unexplained numerical differences or environment-dependent strategy decisions.
  - ac_id: STRATEX-VAL-001-AC-05
    description: >-
      Exact reporting table and 100-trade verdict gate (AC-005 in source).
    given: >-
      A strategy-symbol combination has completed a valid historical simulation.
    when: >-
      The reporting engine generates its result.
    then: >-
      It reports the six mandatory metrics (net expectancy after costs; profit factor; maximum drawdown; win rate; fee % of gross; consecutive-loss worst run) separately for in-sample, out-of-sample, aggregate results and every available regime slice, plus closed-trade count, strategy/version ID, symbol/timeframe, test window, gross PnL, total commission, total slippage, total funding, net PnL, maximum open exposure, data-coverage status and regime sample counts; every report displays 'BACKTEST_RESEARCH_ONLY — NOT PROVEN'.
    measurable_assertion: >-
      All six mandatory metrics appear in every required report with the correct calculation and reporting unit; minimum 100 fully closed out-of-sample trades per strategy x symbol combination (B separately for BTCUSDT and ETHUSDT) or the status is INSUFFICIENT_SAMPLE and no research verdict is issued; zero outputs claim a strategy is profitable, production-proven or live-validated solely from historical results.
    evidence_to_capture:
      - Machine-readable metrics JSON, CSV results table, rendered report, sample-gate tests and status-label tests.
    failure_condition: >-
      Missing metrics, incorrect calculations, concealed sample deficiencies or a profitability/proven label based on backtest evidence.

# Dependencies
dependencies:
  - id: TASK-B-STRATEX-TURTLE-DONCHIAN
    owning_lane: STRATEX
    service_resource: Strategy B signal module (Turtle Donchian, BTCUSDT/ETHUSDT 4H)
    required_state: FROZEN_VERSION_AVAILABLE
    exact_prerequisite: Frozen B strategy version with configuration hash, per the source depends_on.
    independence: The harness evaluates B; it does not modify B's logic.
  - id: TASK-C-STRATEX-DOUBLE-VWAP
    owning_lane: STRATEX
    service_resource: Strategy C signal module (Double VWAP Retest, 15M)
    required_state: FROZEN_VERSION_AVAILABLE
    exact_prerequisite: Frozen C strategy version; C symbol universe is BLOCKED_SOURCE BS-002.
    independence: The harness evaluates C; it does not modify C's logic. (TASK C was later CLOSED_DROPPED by the Dec-4 B0/C closure record; the harness design as authored still names it.)
  - id: TASK-D-BOLLINGER-RSI
    owning_lane: STRATEX
    service_resource: Strategy D signal module (Bollinger Squeeze + RSI, 1H)
    required_state: FROZEN_VERSION_AVAILABLE
    exact_prerequisite: Frozen D strategy version; D symbol universe is BLOCKED_SOURCE BS-002.
    independence: The harness evaluates D; it does not modify D's logic.
dependency_status: >-
  Source status: BLOCKED_PENDING_SOURCE_CONFIGURATION. The BS-001..
  BS-013 register above must be resolved or approved before a final
  verdict is possible for the affected criteria.

# Live-proof route (research-adapted per TASK-STANDARD-v1.1:
# deploy_proof -> artifact registration receipt; live_behavioral_probe
# -> reproducible-artifact replay receipt; production_verified false
# permanently for research_only).
live_proof_route:
  proof_route_id: STRATEX-VAL-001
  proof_mode: REPRODUCIBLE_ARTIFACT
  target_server: Stratex-Server
  target_service: Stratex validation engine (historical backtest harness)
  target_environment: Offline historical evaluation on Stratex-Server against verified Binance historical data; no live or demo order submission.
  entrypoint: >-
    Historical harness run over a frozen strategy version (source
    route text: 'Historical harness PASS -> freeze candidate version
    -> enter Task 002 demo forward validation. There is no direct
    route from historical PASS to live execution.')
  trigger: A frozen strategy version submitted for historical validation.
  input_fixture: Verified historical candle/funding datasets with manifest, coverage report and source hashes per strategy-symbol-timeframe combination.
  expected_observable_result: Deterministic cost-adjusted report with the six mandatory metrics per IS/OOS/regime slice and the 100-trade verdict gate applied; report labelled BACKTEST_RESEARCH_ONLY — NOT PROVEN.
  verification_method: Two independent runs over identical inputs must produce identical manifests and metrics (AC-004); sample-gate and status-label tests must pass (AC-005).
  evidence_destination: >-
    Source five-piece research evidence contract: (1) run manifest
    (Git SHA, strategy version, dataset hash, simulator version,
    configuration hash, market type, date range, run ID); (2)
    source-data bundle; (3) event ledger (every signal, indicator
    input, order decision, fill, stop, cost event, closed trade);
    (4) results bundle (six-metric tables, IS/OOS reports, three
    regime slices, sample-gate results, test output); (5) decision
    record (reviewer identity, timestamp, final status, unresolved
    BLOCKED_SOURCE items, checksums).
  safety_constraints: No live trading authorization arises from any backtest result; no strategy described as profitable or proven; unresolved BLOCKED_SOURCE prevents PASS for the affected criterion.
  cleanup_procedure: Preserve run artifacts and manifests; no exchange state is created, so no exchange cleanup applies.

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

End of STRATEX-VAL-001 record.
