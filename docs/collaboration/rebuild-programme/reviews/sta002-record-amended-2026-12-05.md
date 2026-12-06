# RE-AUTHORED 2026-12-05 — new work re-authored from the Dec-4 design sources.
# Not a recovered original. Original YAML is SOURCE_NOT_RECOVERABLE.
#
# Required carried-forward statement:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."
#
# Author: ChatGPT 6
# Gate status: DRAFT — AMENDED AWAITING RE-GATE
# READY: NO
#
# SOURCE VERIFICATION SHEET
# Verified source material:
#   1. chatgpt-sta-records-2026-12-04.md
#      SHA-256: d8346b8be35fe08e3112d7dd9fa0188446da9771f19e95f62fddf35dc12f58b0
#      Location: STA-002 Trading-Liveness Proof summary.
#   2. chatgpt-stratex-assurance-designs-2026-12-04.md
#      SHA-256: 759de3d6c4d3a5160594b7e8de768da111eaf63bcccc7377333e65b8411e7827
#      Location: STRATEX-STA-002 design and coordinator note.
#   3. gemini-sta-amended-proof-routes-2026-12-04.md
#      SHA-256: ed0e41af57c0b2fdc2f89ed90751f353e4a1b52a2428afa633588eae94d856d8
#      Location: STA-002 amended proof route and DEP-STA-002A/B fixtures.
#   4. gemini-sta-proof-route-audit-2026-12-04.md
#      SHA-256: b2328e12014f3da7695df7cd82c3d7e312f25fcb376ca0b17e5876bac8198216
#      Location: STA-002 WILL-FAIL findings and required route corrections.
#   5. gemini1-sta-gate-2026-12-04.md
#      SHA-256: c89dcdf356fe43c0a2d8f02ab57079486327aaa39ab3619d8b060e9717ff4304
#      Location: STA-002 threshold and release-order rulings.
#   6. gemini1-sta-consistency-check-2026-12-04.md
#      SHA-256: 04c1161865258d1d391b05b1b15604fb07a5ff170f69007ecf1f6eebca42dfb9
#      Location: STA-002 evaluation-stall and recovery corrections.
#   7. gemini-vyr-gate-route-audit-and-sta-fta-amendments-2026-12-04.md
#      SHA-256: a73834eb7ab67ada4c759e84ee073d8ee4656f02b11b5a126b20da0900e4d517
#      Location: Final amended STA routes.
#   8. TASK-STANDARD-v1.md
#      SHA-256: 7f72ca10bbdb144dfd3584f33b6c61129016b3019bca7b338f9a08317325aa12
#      Location: Part A, Part C, Part D and v1.1 amendments.
#   9. sta-fta-filing-condition-checklist-2026-12-05.md
#      SHA-256: 38da0132df9c6a602856ce87d5196f639a7472c69070d7bbceda5cbfebf9e736
#      Location: §1 STA-002 inventory, §3 filing conditions and §4 release order.
#
# Source provenance: Dec-4 design material, not recovered original YAML.
# Governing programme acceptance: ac-a and ac-b.
# Governing re-authoring plan: pl-a through pl-e, as amended by am-a.
#
# ENUM VERIFICATION
# task_class: live_service — valid standard value.
# target_host: Stratex-Server — valid strict-enum value; matches expected value.
# scoreboard_tier: P0_SCOREBOARD — valid tier and expected value.
# priority: P0 — standard priority value.
#
# COORDINATOR DISPOSITIONS APPLIED
# D-STA-002-01:
#   The original 11-item BLOCKED_SOURCE register is SOURCE_NOT_RECOVERABLE.
#   It is not reconstructed. The operative register is the five-item
#   BSR-STA-002-01 through BSR-STA-002-05 register in this re-authored
#   record. This supersedes the requirement to reproduce the unavailable
#   original register. No item has been invented.
# D-STA-002-02:
#   source_board_state remains null. This is an authorized lineage
#   disposition, not an unresolved source retrieval.
# D-STA-002-03:
#   recreation_batch is RECREATE-STAFTA-2026-12-05-PHASE-A.
# D-STA-002-04:
#   original_status and original_evidence_summary remain null because
#   the original YAML and its historical record state are
#   SOURCE_NOT_RECOVERABLE. No historical state is invented.
# D-STA-002-05:
#   worker_queue is STRATEX.
#
# BLOCKED_SOURCE REGISTER — OPERATIVE RE-AUTHORED REGISTER
# BSR-STA-002-01:
#   The original 11-item register is SOURCE_NOT_RECOVERABLE.
#   Resolution: D-STA-002-01 supersedes the unavailable original register
#   with this record's operative BSR-STA-002-01 through BSR-STA-002-05.
#   No original item is reconstructed or invented.
# BSR-STA-002-02:
#   Historical source_board_state is unavailable.
#   Resolution: null is retained under coordinator disposition
#   D-STA-002-02. No historical board state is inferred.
# BSR-STA-002-03:
#   recreation_batch was not supplied by the original Dec-4 design sources.
#   Resolution: coordinator-assigned value supplied under
#   D-STA-002-03.
# BSR-STA-002-04:
#   Historical original_status and original_evidence_summary are unavailable.
#   Resolution: both remain null under coordinator disposition
#   D-STA-002-04. No historical status or evidence is invented.
# BSR-STA-002-05:
#   No original worker_queue identifier was supplied by the design sources.
#   Resolution: coordinator-assigned STRATEX supplied under
#   D-STA-002-05.
#
# Gate status remains DRAFT — AMENDED AWAITING RE-GATE.
# READY: NO. This author amendment is not an independent gate verdict.

task_id: TASK-STA-002
title: Trading-Liveness Proof
task_class: live_service

# Identity and lineage
legacy_id: STRATEX-STA-002
legacy_source_ids:
  - STRATEX-STA-002

source_record_url: "https://chatgpt.com/c/6b1268f7-fdc0-83ee-88c9-0348b04ef7b8"

source_board_state: null
original_status: null
original_evidence_summary: null

recreation_batch: RECREATE-STAFTA-2026-12-05-PHASE-A
record_disposition: ACTIVE_RECREATE
duplicate_of: null
supersedes: null
created_at: "2026-12-05"
schema_version: "1.0"

# Ownership
lane: STRATEX
affected_agents:
  - STRATEX
component: Stratex trading-liveness monitoring
task_type: monitoring
priority: P0
author: ChatGPT 6
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  A running trading daemon does not establish that the trading system is
  actually evaluating market data, processing strategy signals, or
  maintaining operational liveness. The late-November stuck-book failure
  demonstrated the relevant failure pattern: the daemon remained UP while
  approximately thirty existing demo positions remained unchanged and
  trading activity was not demonstrably progressing. A monitor that treats
  process availability or an absence of orders as sufficient evidence of
  healthy trading can therefore produce a false-health result.

user_impact: >-
  False TRADING_HEALTHY classification hides an evaluation stall and delays
  detection of a non-progressing trading system. This prevents reliable
  operational visibility and compromises the evidence required before
  downstream stale-book cleanup.

desired_outcome: >-
  Provide independently observable trading-liveness monitoring that
  distinguishes process availability from actual trading evaluation,
  reports no-order inactivity as a secondary anomaly, identifies evaluation
  stalls as TRADING_UNHEALTHY, supports a safe recovery proof without
  artificial live orders, and produces a complete trailing-24-hour report.

original_claim: null

canonical_claim: >-
  When the Stratex trading-liveness monitor evaluates the deployed trading
  daemon, market-data processing, strategy evaluation, order activity and
  ledger state under the defined live-demo and controlled-replay conditions,
  it must identify the specified evaluation-stall conditions as
  TRADING_UNHEALTHY, issue the specified external no-order alerts, demonstrate
  recovery through resumed bar evaluation or replay recovery, and produce
  the specified trailing-24-hour report, without generating artificial
  recovery orders or modifying the existing stale position book.

scope_in:
  - Independently monitor daemon, market and strategy state.
  - Distinguish daemon availability from actual trading liveness.
  - Monitor expected versus processed candles.
  - Monitor evaluated, valid and rejected signals.
  - Monitor order attempts, exchange acceptance and exchange rejection.
  - Monitor fills and ledger sequence/update state.
  - Monitor PnL, commission and funding changes.
  - Detect evaluation-stall conditions.
  - Generate external WARNING and CRITICAL alerts for the test-scoped
    Phase A no-order demonstration.
  - Maintain no-order duration as a secondary anomaly clock only.
  - Generate the trailing-24-hour report on demand.
  - Arm and verify the 00:05 UTC scheduled report.
  - Demonstrate safe recovery through resumed bar evaluation or controlled
    replay recovery, with zero live recovery orders.
  - Restore production configuration and capture its configuration dump.

scope_out:
  - Placing an artificial order to demonstrate recovery.
  - Generating a live trade merely to clear an alert.
  - Forced position exits or native position-exit enforcement.
  - Stale-book freeze, cancellation or cleanup execution.
  - Flattening or otherwise modifying the approximately thirty-position
    legacy book.
  - Treating daemon UP, process health or an HTTP health response as proof
    of trading liveness.
  - Promoting HOUSE_PARAMETER_PROVISIONAL no-order values to approved
    production policy.
  - Changing strategy parameters or approving blocked validation-pack items.

expected_deliverables:
  - Independent Stratex trading-liveness monitor.
  - TRADING_UNHEALTHY evaluation-stall classification.
  - External WARNING and CRITICAL no-order alert evidence.
  - Complete trailing-24-hour report generator and output.
  - 00:05 UTC report schedule-arm verification.
  - Controlled evaluation-stall and recovery proof.
  - Production-configuration restoration and configuration dump.
  - Execution evidence covering the defined acceptance criteria.

# Sizing and execution
estimated_worker_hours: 6
size_band: M

sizing_rationale: >-
  The Dec-4 STA standalone-record summary and the filed checklist both assign
  STA-002 Trading-Liveness Proof 6 focused hours and size band M. The defined
  work includes independent liveness monitoring, external alerting, a
  complete 24-hour report, test-scoped inactivity proof, evaluation-stall
  replay/pause proof, recovery verification without orders, scheduler
  verification and production-configuration restoration. The supplied
  sources establish the 6h/M assignment; no unsupported per-hour breakdown
  is introduced.

implementation_approach: >-
  Implement an independent liveness monitor. Daemon availability alone must
  never produce TRADING_HEALTHY. The reporting schedule is 00:05 UTC and
  monitor checks use the accepted 60-second interval. Phase A uses test-scoped
  warning and critical thresholds of 2 minutes and 5 minutes respectively.
  Phase A2 proves evaluation-stall classification using the frozen late-Nov
  stuck-book controlled replay or a reversible test-scoped evaluation pause
  for two closed bars. Phase B proves recovery through resumed bar evaluation
  or replay recovery and must produce zero live orders.

  No-order duration is a secondary anomaly clock ONLY, not the primary
  trading-liveness classification. The following bounds are
  HOUSE_PARAMETER_PROVISIONAL and are not recovered policy values:
    - 1H and ensemble strategies: warning 48h, critical 96h.
    - 4H Turtle: warning 72h, critical 168h.
  These provisional bounds must not replace the evaluation-stall detector
  or be represented as approved production policy.

affected_files_or_services:
  - Stratex-Server trading daemon.
  - Stratex trading-liveness monitor.
  - Market-data and candle-processing service.
  - Strategy evaluation service.
  - External alert channel.
  - Binance USDⓈ-M perpetual futures demo API (demo-fapi).
  - Trading ledger and associated reporting output.
  - 00:05 UTC report scheduler.
  - Production liveness-monitor configuration.

test_fixtures:
  - >-
    Existing late-November frozen stuck-book fixture representing the
    daemon-UP / approximately-thirty-positions-unchanged failure pattern.
  - >-
    TASK-DEP-STA-002A: test-scoped liveness thresholds of 2m/5m and
    on-demand trailing-24h report trigger.
  - >-
    TASK-DEP-STA-002B: heartbeat-preserving zero-order injection switch.
  - >-
    Reversible test-scoped evaluation pause for two closed bars, where that
    method is selected for Phase A2 instead of controlled replay.
  - >-
    Existing live demo position and order snapshots used to preserve and
    compare the stale legacy book.

resource_requirements:
  - Stratex-Server access.
  - Binance demo-fapi read access and required demo-only proof access.
  - Access to daemon PID and uptime observations.
  - Access to market-data and strategy-evaluation observations.
  - Access to positionRisk and allOrders observations.
  - Access to the external alert channel and raw alert payloads.
  - Access to the trading ledger and trailing-24-hour report output.
  - Access to the production liveness-monitor configuration and dump.
  - No credential value is to be embedded in this task record.

risk_level: CRITICAL

rollback_plan: >-
  If any proof step fails, any unexpected order appears, the stale-book
  baseline changes, the alert channel cannot be verified, or the evaluation
  pause/replay cannot be safely controlled, stop the proof and record the
  failure. Do not place a compensating or artificial recovery order. Do not
  initiate STA-003 cleanup as part of this task. Remove the test-scoped
  evaluation pause and test-only configuration, restore the production
  liveness thresholds and configuration, and capture the resulting
  configuration dump. Preserve the original legacy book and its evidence
  for downstream reconciliation. Do not claim successful recovery or
  trading health from daemon availability alone.

# Acceptance criteria: five source-derived criteria.
acceptance_criteria:

  # Source: ssta3-a, "STA-002 route"; ssta4-a, "STA-002 route audit";
  # ssta6-a, item 1. The task must run before STA-003.
  - ac_id: STA-002-AC-01
    description: >-
      Establish and preserve the existing stale-book baseline before any
      downstream cleanup activity.
    given: >-
      The Stratex trading daemon is running on Stratex-Server, the existing
      late-November stale demo book remains intact, and STA-003 cleanup has
      not been run.
    when: >-
      The STA-002 proof begins and captures its baseline before Phase A.
    then: >-
      The baseline records the daemon PID and uptime, the currently open
      demo positions, and the allOrders timestamp, without modifying the
      existing position book.
    measurable_assertion: >-
      A baseline artifact contains the daemon PID, daemon uptime, the
      contemporaneous complete positionRisk position set (approximately
      thirty positions as described by the source design), and the
      allOrders timestamp. The recorded position count agrees with the
      contemporaneous positionRisk response. STA-003 has not run before
      this baseline, and no new order is submitted by this baseline step.
    evidence_to_capture:
      - live_behavioral_probe
      - deploy_proof
      - independent_verdict
    failure_condition: >-
      Missing PID or uptime, incomplete position snapshot, missing
      allOrders timestamp, evidence that STA-003 ran first, or any
      modification/order submission during baseline capture fails this
      criterion. Stop the proof, preserve the available snapshots, record
      the failure and do not file the record as READY.

  # Source: ssta3-a, "STA-002 route"; ssta4-a, "STA-002 route audit";
  # ssta5-a, STA-002 threshold ruling; ssta6-a, non-blocking report ruling.
  - ac_id: STA-002-AC-02
    description: >-
      Prove the test-scoped no-order inactivity clock and its external alerts.
    given: >-
      The baseline from STA-002-AC-01 is captured, the daemon remains UP,
      the heartbeat-preserving zero-order fixture is available, and
      test-scoped warning and critical thresholds are configured at
      2 minutes and 5 minutes.
    when: >-
      Phase A observes six minutes of zero-order inactivity without
      introducing any live order.
    then: >-
      The monitor emits WARNING at the 2-minute threshold and CRITICAL at
      the 5-minute threshold through the external alert channel. The
      existing positions remain unchanged throughout the observation.
    measurable_assertion: >-
      The observation covers six minutes; the WARNING payload is timestamped
      at the test-scoped 2-minute threshold; the CRITICAL payload is
      timestamped at the test-scoped 5-minute threshold; both payloads are
      available from the external alert channel; the daemon remains UP;
      the baseline positions remain unchanged; and the count of new
      orders during Phase A is exactly zero.
    evidence_to_capture:
      - live_behavioral_probe
      - deploy_proof
      - independent_verdict
    failure_condition: >-
      Missing or incorrectly timed alert, alert evidence available only
      from local logs, daemon no longer UP, changed baseline positions,
      an order submitted during Phase A, or failure to complete the
      six-minute observation fails this criterion. Stop the proof, retain
      raw payloads and exchange snapshots, and do not file the record
      as READY.

  # Source: ssta5-a, STA-002 evaluation-stall ruling; ssta6-a, item 1;
  # ssta4-a, controlled-replay correction; ssta3-a, final amended routes.
  - ac_id: STA-002-AC-03
    description: >-
      Prove that evaluation stalls are classified specifically as
      TRADING_UNHEALTHY.
    given: >-
      Phase A has completed, the existing stale-book baseline is preserved,
      and the frozen late-November fixture or reversible test-scoped
      evaluation pause is available for Phase A2.
    when: >-
      Phase A2 executes the controlled evaluation-stall proof using the
      frozen late-November replay or the reversible test-scoped pause.
      The evaluation-stall predicates are exercised individually:
      candles_processed less than expected; signals_evaluated equal to
      zero across two consecutive closed bars; and heartbeat stale
      for more than 60 seconds.
    then: >-
      The monitor identifies the evaluation-stall condition as
      TRADING_UNHEALTHY with the specific reason evaluation_stall,
      rather than classifying daemon availability as trading health.
    measurable_assertion: >-
      Each of the three specified evaluation-stall predicates, when
      exercised individually in the controlled proof, produces an
      observable TRADING_UNHEALTHY classification whose reason is
      exactly evaluation_stall. The associated condition and monitor
      output are captured for each exercised predicate. No live recovery
      order is required or submitted.
    evidence_to_capture:
      - live_behavioral_probe
      - deploy_proof
      - independent_verdict
    failure_condition: >-
      Any exercised predicate fails to produce TRADING_UNHEALTHY with
      reason evaluation_stall, a daemon-UP observation is treated as
      sufficient for TRADING_HEALTHY, evidence cannot distinguish the
      evaluation-stall reason, or the proof submits a live order.
      Stop, record the affected predicate and evidence, and do not file
      the record as READY.

  # Source: ssta3-a, "STA-002 route"; ssta4-a, "STA-002 route audit";
  # ssta6-a, item 1. The artificial recovery order is explicitly banned.
  - ac_id: STA-002-AC-04
    description: >-
      Prove recovery through resumed bar evaluation or replay recovery
      without generating a live order.
    given: >-
      Phase A2 has demonstrated the evaluation-stall condition, and the
      reversible evaluation pause or controlled-replay mechanism remains
      available for safe recovery.
    when: >-
      Phase B releases the test-scoped evaluation pause or resumes the
      controlled replay and observes the subsequent bar-evaluation
      recovery.
    then: >-
      Bar evaluation or replay evaluation resumes and the recovery is
      observable in the monitor/replay output without placing an
      artificial recovery order or any other live order.
    measurable_assertion: >-
      The post-recovery monitor/replay output contains an observable
      resumed bar-evaluation event, and the Phase B allOrders comparison
      shows exactly zero new live orders attributable to the recovery
      proof. The recovery evidence does not infer TRADING_HEALTHY solely
      from daemon UP.
    evidence_to_capture:
      - live_behavioral_probe
      - deploy_proof
      - independent_verdict
    failure_condition: >-
      No resumed evaluation is observable, recovery depends on an
      artificial order, any live order is submitted, or daemon
      availability alone is reported as proof of recovery. Stop the
      proof, preserve replay and exchange evidence, and do not file
      the record as READY.

  # Source: ssta2-a, STRATEX-STA-002 full report schema and daily schedule;
  # ssta5-a, accepted 00:05 UTC and 60-second values; ssta6-a, report
  # schedule-arm and first scheduled fire requirement; ssta3-a,
  # production-threshold restoration and config dump.
  - ac_id: STA-002-AC-05
    description: >-
      Verify the complete trailing-24-hour report, scheduled reporting
      and production-configuration restoration.
    given: >-
      The Phase A, Phase A2 and Phase B proof steps have completed or
      been stopped with their results recorded, and the report generator
      and production configuration are accessible.
    when: >-
      The on-demand trailing-24-hour report is triggered, the 00:05 UTC
      schedule is inspected and its first post-deploy scheduled fire
      is verified, and the production configuration is restored.
    then: >-
      The generated report contains the full required monitoring schema;
      the 00:05 UTC schedule is armed and its first scheduled fire is
      verified; monitor checks use the accepted 60-second interval; and
      the production thresholds are restored with a configuration dump
      captured.
    measurable_assertion: >-
      The on-demand report contains daemon, market and strategy states;
      expected versus processed candles; evaluated, valid and
      rejected-by-reason signals; order attempts versus exchange-accepted
      and exchange-rejected orders; fills; ledger sequence and last-updated
      state; PnL, commission and funding changes; and no-order duration.
      The schedule-arm check confirms 00:05 UTC, the first scheduled
      post-deploy fire is evidenced, the configured monitor-check
      interval is 60 seconds, and a post-restoration production
      configuration dump is captured.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - merged_commit_sha
      - ci_run_url
      - independent_verdict
    failure_condition: >-
      An omitted required report field, missing on-demand report,
      unarmed schedule, missing first-fire evidence, incorrect
      monitor-check interval, un-restored production configuration,
      or missing configuration dump fails this criterion. Record the
      failure and do not file the record as READY.

# Dependencies
dependencies:
  - id: TASK-DEP-STA-002A
    owning_lane: STRATEX
    service_resource: Stratex-Server test-scoped liveness thresholds and report trigger
    required_state: FILED_AND_AVAILABLE
    exact_prerequisite: >-
      The test-scoped 2m/5m warning and critical thresholds and the
      on-demand trailing-24h report trigger must be available for
      execution of the parent STA-002 proof.
    independence: >-
      Separate DEP companion fixture. It does not replace the parent
      record's monitor implementation or acceptance proof.

  - id: TASK-DEP-STA-002B
    owning_lane: STRATEX
    service_resource: Stratex-Server heartbeat-preserving zero-order injection switch
    required_state: FILED_AND_AVAILABLE
    exact_prerequisite: >-
      The heartbeat-preserving zero-order injection switch must be
      available for the Phase A no-order proof without creating artificial
      trading activity.
    independence: >-
      Separate DEP companion fixture. It does not replace the parent
      record's monitor implementation or acceptance proof.

dependency_status: >-
  DEP-STA-002A and DEP-STA-002B are companions to TASK-STA-002 and must
  be filed with their parent, never independently as standalone work.
  Both fixtures must be present before execution of the associated
  proof steps. STA-002 must run before STA-003 so that downstream cleanup
  cannot destroy the stale-book evidence required for the liveness proof.
  No other upstream task dependency is asserted by the supplied
  STA-002 design sources.

# Live-proof route: exactly the 13 TASK-STANDARD-v1 route keys.
live_proof_route:
  proof_route_id: TASK-STA-002
  proof_mode: SANDBOX_LIVE
  target_server: Stratex-Server
  target_service: >-
    Stratex trading-liveness monitor, trading daemon, market/strategy
    evaluation observations, external alert channel and 24-hour
    reporting scheduler.
  target_environment: >-
    Binance USDⓈ-M perpetual futures demo (demo-fapi) and the
    Stratex-Server live-service runtime. The proof is demo-only;
    funding applies to the demo futures environment.
  entrypoint: >-
    Stratex-Server deployed trading-liveness monitor checks, executed
    in the specified order: Phase A six-minute zero-order inactivity
    check; Phase A2 controlled evaluation-stall check; Phase B resumed
    bar-evaluation/replay recovery check; on-demand trailing-24-hour
    report trigger; and 00:05 UTC scheduled-report check.
  trigger: >-
    The deployed monitor's 60-second evaluation/check cycle; Phase A
    six-minute zero-order inactivity with test-scoped 2m/5m thresholds;
    Phase A2 execution of the specified evaluation-stall predicates;
    Phase B evaluation resumption; and the daily 00:05 UTC report
    schedule.
  input_fixture: >-
    The intact late-November stale demo book (approximately thirty
    unchanged positions), baseline daemon PID and uptime, baseline
    allOrders timestamp, test-scoped 2m/5m liveness thresholds,
    heartbeat-preserving zero-order fixture, and frozen late-November
    controlled-replay fixture or reversible test-scoped evaluation pause.
  expected_observable_result: >-
    External WARNING at the test-scoped 2-minute threshold and CRITICAL
    at the test-scoped 5-minute threshold during the six-minute
    zero-order Phase A observation; no new orders and unchanged baseline
    positions; TRADING_UNHEALTHY with reason evaluation_stall for the
    specified Phase A2 evaluation-stall predicates; observable resumed
    bar evaluation/replay recovery in Phase B with zero live orders;
    complete trailing-24-hour report; verified 00:05 UTC scheduled fire;
    and restored production thresholds with configuration dump.
  verification_method: >-
    Compare daemon PID and uptime; capture baseline and post-phase
    positionRisk snapshots; compare allOrders timestamps and order
    counts; inspect raw external alert-channel payloads; inspect
    evaluation/replay outputs and the precise evaluation_stall reason;
    verify the resumed evaluation event; inspect every required
    trailing-24-hour report field; verify the 00:05 UTC schedule-arm
    and first post-deploy fire; inspect the 60-second check interval;
    and compare the final configuration dump with the production
    configuration.
  evidence_destination: >-
    TASK-STA-002 execution evidence bundle containing baseline and
    final exchange snapshots, raw external alert-channel payloads,
    monitor and controlled-replay outputs, the generated
    trailing-24-hour report, scheduler verification, and the
    production-configuration dump.
  safety_constraints: >-
    Demo-fapi only. Do not submit artificial recovery orders or use
    trades to clear an alert. Do not modify, flatten or clean up the
    legacy position book. Preserve the stale-book baseline until
    STA-002 has completed. Run STA-002 before STA-003. Daemon UP alone
    is never proof of TRADING_HEALTHY. Test-scoped thresholds and
    evaluation controls must not remain active after proof. The
    48h/96h 1H-plus-ensemble bounds and 72h/168h 4H Turtle bounds
    remain HOUSE_PARAMETER_PROVISIONAL secondary anomaly-clock
    starting values, not recovered or approved production policy.
  cleanup_procedure: >-
    Remove the test-scoped evaluation pause and test-only controls;
    restore the production liveness thresholds and configuration;
    restore the normal 60-second monitoring configuration; capture
    the resulting production configuration dump; preserve the original
    stale-book position state and baseline evidence; and confirm that
    the proof generated zero live orders.

# Lifecycle and evidence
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
