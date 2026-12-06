# RE-AUTHORED 2026-12-05 — new work re-authored from the Dec-4 design sources.
# Not a recovered original. Original YAML is SOURCE_NOT_RECOVERABLE.
#
# Required carried-forward statement:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."
#
# Author: ChatGPT 6
# Gate status: DRAFT
# READY: NO
# Claimable: false
#
# SOURCE VERIFICATION SHEET
# Source 1:
#   ID: SRC-STA-ROUTES-2026-12-04
#   File: gemini-sta-amended-proof-routes-2026-12-04.md
#   SHA-256: ed0e41af57c0b2fdc2f89ed90751f353e4a1b52a2428afa633588eae94d856d8
#   Location: DEP-STA-002B heartbeat-preserving zero-order fixture definition.
#   Verification: SUPPLIED.
#
# Source 2:
#   ID: SRC-STA-FINAL-ROUTES-2026-12-04
#   File: gemini-vyr-gate-route-audit-and-sta-fta-amendments-2026-12-04.md
#   SHA-256: a73834eb7ab67ada4c759e84ee073d8ee4656f02b11b5a126b20da0900e4d517
#   Location: Final amended STA-002 route and Phase A requirements.
#   Verification: SUPPLIED.
#
# Source 3:
#   ID: SRC-STA-STANDALONE-2026-12-04
#   File: chatgpt-sta-records-2026-12-04.md
#   SHA-256: d8346b8be35fe08e3112d7dd9fa0188446da9771f19e95f62fddf35dc12f58b0
#   Location: STA-002 parent and companion fixture identification.
#   Verification: SUPPLIED AS DESIGN SUBSTANCE.
#
# Source 4:
#   ID: SRC-STA-INVENTORY-2026-12-05
#   File: sta-fta-source-inventory-verification-2026-12-05.md
#   SHA-256: 5c30959997fc956232d0b220dacec7544955400124b960d0c7ab07ca5c85f5e7
#   Location: §1.5, DEP-STA-002B identity and 4h sizing.
#   Verification: SUPPLIED.
#
# Source 5:
#   ID: SRC-STA-FILING-CHECKLIST-2026-12-05
#   File: sta-fta-filing-condition-checklist-2026-12-05.md
#   SHA-256: 38da0132df9c6a602856ce87d5196f639a7472c69070d7bbceda5cbfebf9e736
#   Location: §1 DEP fixture inventory, §3 C1-C8, §4 release order.
#   Verification: SUPPLIED.
#
# Source 6:
#   ID: SRC-TASK-STANDARD-V1
#   File: TASK-STANDARD-v1.md
#   SHA-256: 7f72ca10bbdb144dfd3584f33b6c61129016b3019bca7b338f9a08317325aa12
#   Location: Part A mandatory fields, sizing, AC schema and live-proof route.
#   Verification: SUPPLIED IN FULL.
#
# SOURCE CROSS-CHECK
#   Checklist ID: DEP-STA-002B — MATCH.
#   Fixture identity: heartbeat-preserving zero-order injection switch — MATCH.
#   Controlling sizing: 4h, M, from source inventory §1.5.
#   Sizing discrepancy:
#     ssta3-a amended-route summary states 3h.
#     Source inventory §1.5 states 4h.
#     The filed inventory is the controlling sizing source under the
#     coordinator's instruction. This record uses 4h/M and retains
#     the 3h source value as a documented discrepancy.
#   The discrepancy has not been silently overwritten or represented
#   as agreement between the sources.
#
# ENUM VERIFICATION
#   task_class: live_service — valid standard value.
#   target_host: Stratex-Server — valid strict-enum member and expected value.
#   scoreboard_tier: P0_SCOREBOARD — valid tier and expected value.
#   priority: P0 — valid standard priority.
#
# LINEAGE DECISIONS
#   source_board_state: null under coordinator disposition D-STA-002-02.
#   original_status: null under coordinator disposition D-STA-002-04.
#   original_evidence_summary: null under coordinator disposition D-STA-002-04.
#   recreation_batch: coordinator-assigned D-STA-002-03.
#   worker_queue: coordinator-assigned D-STA-002-05.
#
# BLOCKED_SOURCE REVIEW
#   The fixture identity and purpose are supplied by the Dec-4 design
#   sources. The parent route establishes the required zero-order,
#   daemon-up and unchanged-position observations.
#   No implementation mechanism or unsupported numeric heartbeat
#   interval is invented.
#   Unavailable original board state and evidence summary remain null
#   under explicit coordinator disposition.
#
# PROVENANCE STATEMENT:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."

task_id: TASK-DEP-STA-002B
legacy_id: DEP-STA-002B
title: Heartbeat-Preserving Zero-Order Injection Switch
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - DEP-STA-002B
  - STA-002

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
component: Stratex trading-liveness zero-order test fixture
task_type: test_fixture
priority: P0
author: ChatGPT 6
worker_queue: STRATEX
assigned_worker: ""

# Strict standard enum checks
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  TASK-STA-002 requires a controlled six-minute demonstration of
  zero-order inactivity while the trading daemon remains UP and
  the existing stale demo position book remains unchanged.
  Ordinary inactivity alone is insufficient if the test mechanism
  also interrupts the heartbeat or otherwise changes the failure
  conditions being monitored. A heartbeat-preserving zero-order
  injection switch is therefore required as a companion fixture.

user_impact: >-
  Without a controlled zero-order fixture that preserves heartbeat
  activity, the parent task cannot reliably distinguish an actual
  no-order trading condition from loss of daemon heartbeat or a
  test-induced process interruption. The fixture supports an
  observable and controlled demonstration of the parent Phase A
  alert behavior without generating artificial orders.

desired_outcome: >-
  Provide a test-scoped heartbeat-preserving zero-order injection
  switch on Stratex-Server that enables TASK-STA-002 to observe
  six minutes of zero-order inactivity while the daemon remains UP,
  heartbeat activity continues, and existing demo positions remain
  unchanged, without submitting live orders.

original_claim: >-
  Dec-4 fixture design description: heartbeat-preserving zero-order
  injection switch.

canonical_claim: >-
  When TASK-STA-002 activates the heartbeat-preserving zero-order
  injection switch on Stratex-Server, the fixture must preserve
  daemon heartbeat activity while the proof observes zero new orders
  and an unchanged existing position book, without submitting
  artificial live orders or changing the legacy positions.

scope_in:
  - Provide a test-scoped heartbeat-preserving zero-order injection switch.
  - Make the switch available to TASK-STA-002.
  - Support the six-minute Phase A zero-order observation.
  - Preserve daemon heartbeat activity during the controlled observation.
  - Permit verification that no new live orders were generated.
  - Permit verification that the existing position set remained unchanged.
  - Provide deactivation and cleanup after the parent proof.

scope_out:
  - Implementing the parent trading-liveness monitor.
  - Implementing the test-scoped 2m/5m threshold fixture.
  - Implementing the trailing-24-hour report trigger.
  - Placing artificial recovery orders.
  - Generating any live trade to demonstrate recovery.
  - Modifying or flattening the legacy position book.
  - Cancelling existing positions or orders as part of the fixture.
  - Implementing stale-book cleanup.
  - Changing production trading or heartbeat policy.
  - Replacing Phase A2 evaluation-stall proof or Phase B recovery proof.

expected_deliverables:
  - Heartbeat-preserving zero-order injection switch.
  - Controlled activation for TASK-STA-002 Phase A.
  - Observable heartbeat-preservation result.
  - Observable zero-new-order result.
  - Evidence that the existing position set remains unchanged.
  - Deactivation and cleanup procedure.

# Sizing and execution
estimated_worker_hours: 4
size_band: M

sizing_rationale: >-
  The controlling filed source inventory §1.5 assigns DEP-STA-002B
  4 hours and size band M. The filed checklist §1 independently
  records 4h. The earlier Dec-4 amended-route summary in ssta3-a
  states 3h for this fixture. These values conflict. Under the
  coordinator's instruction, the source inventory governs this
  re-authored record, so 4h/M is used while the earlier 3h value
  remains explicitly documented as a discrepancy. Neither value
  is silently overwritten or represented as recovered original
  sizing. The 4h assignment is not adjusted to force the historical
  80-hour programme total.

implementation_approach: >-
  Implement a test-scoped zero-order injection switch that preserves
  heartbeat activity during the parent no-order observation.
  Expose the control to TASK-STA-002 on Stratex-Server. The parent
  proof uses the switch during Phase A to observe six minutes of
  zero-order inactivity while the daemon remains UP. Verify heartbeat
  continuity, zero new orders and unchanged existing positions from
  observable runtime and exchange evidence. Deactivate the switch
  after the parent observation. The implementation must not create
  an artificial recovery order or modify the stale legacy book.

affected_files_or_services:
  - Stratex-Server trading daemon.
  - Stratex heartbeat monitoring.
  - Test-scoped zero-order injection control.
  - Binance demo-fapi order and position observations.
  - TASK-STA-002 Phase A proof path.

test_fixtures:
  - >-
    Heartbeat-preserving zero-order injection switch.
  - >-
    Existing stale demo position book used by TASK-STA-002,
    approximately thirty positions as described by the parent design.
  - >-
    Parent Phase A six-minute zero-order observation.
  - >-
    Parent baseline and post-observation daemon and exchange snapshots.

resource_requirements:
  - Stratex-Server access.
  - Access to the trading daemon's observable heartbeat state.
  - Access to daemon PID and uptime observations.
  - Access to Binance demo-fapi positionRisk observations.
  - Access to Binance demo-fapi allOrders observations.
  - Access to the parent TASK-STA-002 Phase A execution path.
  - No credential values embedded in this record.

risk_level: MEDIUM

rollback_plan: >-
  If the fixture interrupts heartbeat activity, produces an order,
  changes an existing position, or otherwise alters the parent proof
  conditions, stop the observation immediately. Deactivate the
  test-scoped switch, restore its pre-test state, and capture the
  daemon and exchange state. Do not submit a compensating or artificial
  recovery order. Do not initiate position cleanup. Preserve all
  observed failure evidence and return the fixture for remediation.

# Acceptance criteria
acceptance_criteria:

  # Source: ssta3-a, DEP-STA-002B fixture definition;
  # inv-b §1.5, companion identity and sizing;
  # ssta3-a, STA-002 Phase A route.
  - ac_id: DEP-STA-002B-AC-01
    description: >-
      Provide a controllable zero-order injection switch that can
      be used by the TASK-STA-002 Phase A proof.
    given: >-
      The fixture is installed or otherwise available for
      test-scoped activation on Stratex-Server, and the parent
      TASK-STA-002 Phase A proof context is available.
    when: >-
      The parent proof activates the heartbeat-preserving
      zero-order injection switch.
    then: >-
      The test-scoped switch enters its zero-order observation
      state and is available to the parent proof.
    measurable_assertion: >-
      The switch activation produces an observable state indicating
      that the test-scoped zero-order condition is active and
      available to TASK-STA-002. The activation is distinguishable
      from the ordinary production operating state.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      The switch cannot be activated, its active state cannot be
      observed, or the parent proof cannot use it. Capture the
      observed failure and do not mark the fixture ready.

  # Source: ssta3-a, STA-002 Phase A route;
  # ssta4-a, STA-002 route audit;
  # ssta5-a, late-November failure pattern;
  # ssta6-a, Phase A preservation and zero-live-order correction.
  - ac_id: DEP-STA-002B-AC-02
    description: >-
      Preserve daemon heartbeat activity during the controlled
      six-minute zero-order observation.
    given: >-
      The zero-order injection switch is active, the daemon is
      running on Stratex-Server, and the baseline daemon PID,
      uptime and existing demo position snapshot have been captured.
    when: >-
      TASK-STA-002 runs Phase A for six minutes with zero-order
      inactivity while the switch remains active.
    then: >-
      The daemon remains UP and heartbeat activity continues
      throughout the observation while the fixture maintains
      the zero-order condition.
    measurable_assertion: >-
      The observation spans six minutes. The daemon remains UP,
      its PID remains the captured baseline PID, and observable
      heartbeat activity continues during the observation.
      The heartbeat-preservation result and observation interval
      are captured. No unsupported heartbeat-period threshold
      is introduced.
    evidence_to_capture:
      - live_behavioral_probe
      - deploy_proof
      - independent_verdict
    failure_condition: >-
      The daemon stops, its PID changes, heartbeat activity ceases,
      or heartbeat preservation cannot be demonstrated during
      the six-minute zero-order observation. Stop the proof,
      preserve runtime evidence and do not file the record as READY.

  # Source: ssta3-a, STA-002 Phase A route;
  # ssta4-a, anti-fake evidence requirements;
  # ssta6-a, prohibition on artificial recovery orders and preservation
  # of the stale book before STA-003.
  - ac_id: DEP-STA-002B-AC-03
    description: >-
      Maintain zero new orders and preserve the existing position
      book during the parent Phase A observation.
    given: >-
      The parent baseline is captured, the heartbeat-preserving
      zero-order switch is active, and STA-003 cleanup has not run.
    when: >-
      TASK-STA-002 performs its six-minute Phase A zero-order
      inactivity observation.
    then: >-
      No new order is generated during the observation and the
      existing stale-book positions remain unchanged.
    measurable_assertion: >-
      The allOrders comparison shows exactly zero new orders
      attributable to Phase A, and the post-observation positionRisk
      snapshot matches the baseline position set. The daemon remains
      UP and the switch remains in its intended zero-order test state
      for the observation. No artificial recovery order is submitted.
    evidence_to_capture:
      - live_behavioral_probe
      - deploy_proof
      - independent_verdict
    failure_condition: >-
      Any new order appears, any existing baseline position changes,
      the heartbeat-preserving condition is lost, or the position
      comparison cannot be completed. Stop the proof, preserve the
      baseline and post-observation exchange evidence, and do not
      file the record as READY.

  # Source: ssta3-a, test fixture definition;
  # ssta3-a, production thresholds restored after parent proof;
  # ssta6-a, prohibition on artificial recovery orders.
  - ac_id: DEP-STA-002B-AC-04
    description: >-
      Deactivate the zero-order injection switch safely after
      the parent observation.
    given: >-
      The parent TASK-STA-002 Phase A observation has completed
      or has been stopped and its evidence has been captured.
    when: >-
      The test-scoped switch is deactivated and the fixture
      cleanup procedure is executed.
    then: >-
      The test-scoped zero-order injection state is no longer
      active and the fixture returns to its non-test state
      without submitting a recovery order or modifying positions.
    measurable_assertion: >-
      A post-cleanup fixture-state observation shows that the
      test-scoped switch is inactive. The post-cleanup allOrders
      and positionRisk observations show no order or position
      change caused by fixture cleanup.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      The test-scoped switch remains active, cleanup produces
      an order, an existing position is changed, or the resulting
      fixture state cannot be verified. Record the failure and
      do not release the fixture for further parent execution.

# Dependencies
dependencies:
  - id: TASK-STA-002
    owning_lane: STRATEX
    service_resource: Stratex trading-liveness monitor and Phase A proof
    required_state: FILED_AND_AVAILABLE
    exact_prerequisite: >-
      TASK-STA-002 must be filed with this companion and must provide
      the six-minute Phase A observation context in which the
      heartbeat-preserving zero-order switch is consumed.
    independence: >-
      This is a DEP companion fixture for TASK-STA-002. It does
      not independently deliver trading-liveness monitoring or
      an independently claimable outcome.

dependency_status: >-
  TASK-DEP-STA-002B files WITH TASK-STA-002 in the same filing step.
  It must immediately follow its parent in that filing step.
  It never files independently and must never be released or
  claimed as a standalone task. The fixture is used by the parent
  Phase A zero-order observation. No separate parent-independent
  release is authorized.

# Live-proof route: all 13 TASK-STANDARD-v1 route keys.
live_proof_route:
  proof_route_id: TASK-DEP-STA-002B
  proof_mode: SANDBOX_LIVE
  target_server: Stratex-Server
  target_service: >-
    Stratex trading daemon heartbeat and test-scoped
    heartbeat-preserving zero-order injection switch.
  target_environment: >-
    Stratex-Server live-service runtime with Binance USDⓈ-M
    perpetual futures demo observations through demo-fapi.
    Demo-only. The fixture must not submit orders or modify
    existing demo positions.
  entrypoint: >-
    The test-scoped heartbeat-preserving zero-order injection
    switch on Stratex-Server, invoked from the TASK-STA-002
    Phase A proof. Capture its activation state, observe the
    daemon PID, uptime and heartbeat during the six-minute
    zero-order interval, inspect allOrders and positionRisk,
    and deactivate the switch after the observation.
  trigger: >-
    Controlled activation for the six-minute TASK-STA-002
    Phase A zero-order inactivity observation, followed by
    fixture deactivation after the observation or an abort.
  input_fixture: >-
    Heartbeat-preserving zero-order injection switch;
    intact late-November stale demo position book;
    baseline daemon PID and uptime;
    baseline positionRisk snapshot;
    baseline allOrders timestamp;
    and the parent six-minute zero-order observation.
  expected_observable_result: >-
    The switch is observably active; the daemon remains UP with
    heartbeat activity continuing during the six-minute interval;
    exactly zero new orders are attributable to the observation;
    the existing position set remains unchanged; and the fixture
    can subsequently be deactivated without an order or position
    change.
  verification_method: >-
    Inspect the switch activation and deactivation states.
    Compare daemon PID and uptime before and after the observation.
    Capture heartbeat observations across the interval.
    Compare the baseline and post-observation allOrders records
    for new orders and the baseline and post-observation
    positionRisk snapshots for position changes. Verify the
    observation spans six minutes and inspect the cleanup result.
  evidence_destination: >-
    TASK-DEP-STA-002B execution evidence bundle attached to
    TASK-STA-002, containing switch activation/deactivation
    observations, daemon PID and uptime evidence, heartbeat
    observations, baseline and final allOrders records,
    and baseline and final positionRisk snapshots.
  safety_constraints: >-
    Stratex-Server only. Binance demo-fapi observations only.
    Preserve the legacy stale-book baseline. Do not submit an
    artificial recovery order or any live order for this fixture.
    Do not close, flatten, cancel or modify an existing position
    as part of the fixture. Do not run STA-003 before the parent
    STA-002 proof has completed. Stop and preserve evidence if
    the daemon heartbeat or baseline position set changes.
  cleanup_procedure: >-
    Deactivate the test-scoped zero-order injection switch,
    confirm that the switch is no longer active, compare
    allOrders and positionRisk against the baseline to verify
    that fixture cleanup has not generated an order or changed
    a position, and attach the cleanup evidence to TASK-STA-002.

# Filing conditions — checklist references
filing_conditions:
  C1: >-
    Superseded for this re-authoring programme by the approved plan:
    this record is new work, not a verbatim recovered original.
  C2: >-
    Required standard fields, task_class, target_host, priority,
    scoreboard_tier, worker_queue, claim, acceptance criteria,
    proof route, sizing, rollback, cleanup and evidence contract
    are populated. assigned_worker remains empty until claimed.
  C3: >-
    The fixture follows the Dec-4 DEP-STA-002B definition:
    heartbeat-preserving zero-order injection switch.
  C4: >-
    Fresh independent Law 8 gate review is required before pool
    admission. No gate pass is claimed.
  C5: >-
    The supplied fixture definition and parent route are the
    available design sources. No unsupported fixture requirements
    have been invented.
  C6: >-
    The fixture preserves the parent no-order demonstration.
    The 2m/5m test-scoped thresholds belong to DEP-STA-002A.
    No production no-order policy threshold is established here.
  C7: >-
    TASK-STA-002 is the required parent. This companion files
    with its parent and cannot be filed independently.
  C8: >-
    Filing requires the named single filer, backup-first procedure,
    new section and sections_index handling, YAML validation and
    span-hash verification under the programme filing procedure.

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
