Filed: 2026-12-05 (IST, main chat). Source: ChatGPT 6 authoring lane, conversation https://chatgpt.com/c/6b13f457-1090-83e8-8c07-018be7e315a9 — STA-001A + DEP-STA-001A delivered in ONE message (deviation from the one-record-per-message instruction, accepted; each record carries its own markers + end line). Extracted from the browser-report store file; byte count and sha256 verified by the filer.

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
#
# SRC-001 — chatgpt-sta-records-2026-12-04.md
# SHA-256: d8346b8be35fe08e3112d7dd9fa0188446da9771f19e95f62fddf35dc12f58b0
# Location: STA-001A Position-Age Sentinel (read-only), 4h, 5 ACs.
# Verification: SUPPLIED AS DESIGN SUBSTANCE.
#
# SRC-002 — chatgpt-stratex-assurance-designs-2026-12-04.md
# SHA-256: 759de3d6c4d3a5160594b7e8de768da111eaf63bcccc7377333e65b8411e7827
# Location: STRATEX-STA-001 design, earliest-fill age calculation,
# add-on-fill age invariance, max-hold and UNKNOWN attribution requirements.
# Verification: SUPPLIED AS DESIGN SUBSTANCE.
#
# SRC-003 — gemini-sta-amended-proof-routes-2026-12-04.md
# SHA-256: ed0e41af57c0b2fdc2f89ed90751f353e4a1b52a2428afa633588eae94d856d8
# Location: STA-001 route and DEP-STA-001A fixture definition.
# Verification: SUPPLIED AS DESIGN SUBSTANCE.
#
# SRC-004 — gemini-sta-proof-route-audit-2026-12-04.md
# SHA-256: b2328e12014f3da7695df7cd82c3d7e312f25fcb376ca0b17e5876bac8198216
# Location: STA-001 canary proof corrections, max_age_seconds=60 test
# threshold, 90-second observation and observable flag requirements.
# Verification: SUPPLIED AS DESIGN SUBSTANCE.
#
# SRC-005 — gemini1-sta-gate-2026-12-04.md
# SHA-256: c89dcdf356fe43c0a2d8f02ab57079486327aaa39ab3619d8b060e9717ff4304
# Location: max-hold rulings, UNKNOWN attribution, 001A/001B split.
# Verification: SUPPLIED AS DESIGN SUBSTANCE.
#
# SRC-006 — gemini1-sta-consistency-check-2026-12-04.md
# SHA-256: 04c1161865258d1d391b05b1b15604fb07a5ff170f69007ecf1f6eebca42dfb9
# Location: 001A read-only age/flag mapping; 001B enforcement separation;
# canary-symbol disjointness and positionSide/dual pre-check.
# Verification: SUPPLIED AS DESIGN SUBSTANCE.
#
# SRC-007 — gemini-vyr-gate-route-audit-and-sta-fta-amendments-2026-12-04.md
# SHA-256: a73834eb7ab67ada4c759e84ee073d8ee4656f02b11b5a126b20da0900e4d517
# Location: final amended STA routes and fixture definitions.
# Verification: SUPPLIED AS OPERATIVE ROUTE DESIGN.
#
# SRC-008 — TASK-STANDARD-v1.md
# SHA-256: 7f72ca10bbdb144dfd3584f33b6c61129016b3019bca7b338f9a08317325aa12
# Location: Part A mandatory fields, task_class, target_host, sizing,
# evidence contract, acceptance criteria and live-proof route.
# Verification: SUPPLIED IN FULL.
#
# SRC-009 — sta-fta-source-inventory-verification-2026-12-05.md
# SHA-256: 5c30959997fc956232d0b220dacec7544955400124b960d0c7ab07ca5c85f5e7
# Location: §1.5 STA-001A identity and 4h sizing; DEP-STA-001A identity
# and 5h sizing.
# Verification: SUPPLIED.
#
# SRC-010 — sta-fta-filing-condition-checklist-2026-12-05.md
# SHA-256: 38da0132df9c6a602856ce87d5196f639a7472c69070d7bbceda5cbfebf9e736
# Location: §1 STA inventory, §3 C1-C8, §4 release order.
# Verification: SUPPLIED.
#
# SOURCE CROSS-CHECK
# Checklist identity: STA-001A — MATCH.
# Checklist title: Position-Age Sentinel (read-only) — MATCH.
# Checklist sizing: 4h, M — MATCH.
# Split mapping: 001A performs read-only age and flag proof.
# Enforcement and exit lifecycle belong to STA-001B and are excluded here.
#
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum.
# target_host: Stratex-Server — valid strict enum; expected value matches.
# scoreboard_tier: P0_SCOREBOARD — valid tier; expected value matches.
# priority: P0 — valid standard priority.
#
# LINEAGE DISPOSITIONS
# source_board_state: null — coordinator disposition D-STA-002-02.
# original_status: null — coordinator disposition D-STA-002-04.
# original_evidence_summary: null — coordinator disposition D-STA-002-04.
# recreation_batch: RECREATE-STAFTA-2026-12-05-PHASE-A.
# worker_queue: STRATEX.
# Original historical values are SOURCE_NOT_RECOVERABLE and are not inferred.
#
# BLOCKED_SOURCE REVIEW
# The supplied sources provide the 001A read-only design, age calculation,
# provisional alert values, UNKNOWN handling and split boundary.
# No missing production max-hold value is invented.
# The 60-second canary override is explicitly test-scoped, not production
# policy.
# No enforcement or position-exit mechanism is included in this record.

task_id: TASK-STA-001A
legacy_id: STRATEX-STA-001A
title: Position-Age Sentinel (Read-Only)
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - STRATEX-STA-001
  - STA-001A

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
component: Position-age reconciliation and read-only sentinel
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
  The Stratex trading system requires an independently observable,
  venue-reconciled position-age sentinel. Position age must be derived
  from the earliest surviving fill rather than being reset when additional
  quantity is added. Strategy max-hold conditions must produce OVERDUE
  flags without the read-only sentinel enforcing exits. Positions whose
  attribution is UNKNOWN, including decl_0044, must not receive an
  invented max-hold or an assumed exit instruction.

user_impact: >-
  Incorrect position-age calculation can conceal old positions when
  quantity is added. Incorrect attribution or assumed max-hold values
  can also produce unsafe intervention against positions whose strategy
  ownership or exit configuration has not been established.

desired_outcome: >-
  Provide a read-only Stratex position-age sentinel that reconciles
  observable demo-venue position information with the ledger, derives
  age from the earliest surviving fill, applies the explicitly accepted
  provisional max-hold alert values where applicable, and identifies
  UNKNOWN attribution without closing or modifying any position.

original_claim: null

canonical_claim: >-
  When the read-only position-age sentinel evaluates venue-observable
  Stratex demo positions and their surviving fill history, it must
  report venue-reconciled position ages anchored to the earliest
  surviving fill, preserve age when additional quantity is added,
  produce the specified OVERDUE flags for supported strategy
  classifications, and retain UNKNOWN attribution where ownership
  or max-hold is unresolved, without submitting orders, closing
  positions, or modifying position state.

scope_in:
  - Read Stratex demo-fapi position information.
  - Reconcile observed position information against available ledger data.
  - Derive position age from the earliest surviving fill.
  - Preserve the original age when additional quantity is added.
  - Apply the accepted HOUSE_PARAMETER_PROVISIONAL max-hold values
    for Turtle 4H and B0 1H as alert-only conditions.
  - Produce OVERDUE flags without enforcement.
  - Preserve decl_0044 as UNKNOWN attribution.
  - Exclude UNKNOWN-attribution positions from assumed max-hold
    and forced-exit decisions.
  - Perform the read-only canary age and flag proof.
  - Verify that canary symbols are disjoint from the legacy book symbols.
  - Verify positionSide/dual mode before interpreting canary positions.
  - Remove test-scoped sentinel overrides and verify production
    configuration restoration.

scope_out:
  - Closing any position.
  - Submitting native or forced exit orders.
  - Implementing NAT-EXIT or FRC-EXIT execution.
  - Reducing or adding demo position quantity.
  - Changing position mode or dual-side configuration.
  - Enforcing max-hold limits.
  - Making forced-exit decisions.
  - Assigning decl_0044 to an unverified strategy.
  - Inventing a max-hold for UNKNOWN attribution.
  - Implementing the separate enforcement and lifecycle task STA-001B.
  - Implementing stale-book cleanup or account-global flattening.

expected_deliverables:
  - Read-only venue-reconciled position-age observation.
  - Age calculation anchored to the earliest surviving fill.
  - Observable evidence that additional quantity does not reset age.
  - OVERDUE alert/flag behavior for supported strategy classifications.
  - UNKNOWN attribution handling for decl_0044.
  - Read-only canary proof on symbols disjoint from the legacy book.
  - PositionSide/dual pre-check evidence.
  - Test-override removal and production-configuration verification.
  - Evidence bundle for the five acceptance criteria.

# Sizing and execution
estimated_worker_hours: 4
size_band: M

sizing_rationale: >-
  The filed source inventory §1.5 and filing checklist §1 assign
  STA-001A Position-Age Sentinel (read-only) 4 focused hours and
  size band M. The work is bounded to venue-reconciled position-age
  observation, age/flag behavior, supported provisional alert
  classifications, UNKNOWN attribution handling, and the read-only
  canary proof. The enforcement and lifecycle work is assigned to
  STA-001B and is not included in this sizing.

implementation_approach: >-
  Implement a read-only position-age sentinel on Stratex-Server.
  Reconcile the observed demo venue position state with the available
  ledger and surviving fill history. Derive position age from the
  earliest surviving fill so that an additional fill or quantity
  increase does not reset the age. Apply the explicitly accepted
  HOUSE_PARAMETER_PROVISIONAL alert values only to their supported
  strategy classifications. Generate OVERDUE flags without executing
  exits. Retain UNKNOWN attribution where the source does not establish
  the position's strategy ownership or applicable max-hold.

  For the read-only canary proof, perform the required live demo-fapi
  position and positionSide/dual pre-check. Confirm that the selected
  canary symbols are disjoint from all symbols in the legacy book.
  Use the source-specified test-scoped max_age_seconds=60 override
  and 90-second observation for the canary age/flag proof. Do not
  perform any exit or position modification as part of this task.
  Remove the test override and verify the production configuration
  afterwards.

  The following max-hold values remain HOUSE_PARAMETER_PROVISIONAL,
  not recovered production policy:
    - Turtle 4H: 30 days.
    - B0 1H: 3 days.
  These values support OVERDUE alerting only. They do not authorize
  forced exits. No production max-hold is assigned to decl_0044.

affected_files_or_services:
  - Stratex-Server position-age sentinel.
  - Binance USDⓈ-M perpetual futures demo API (demo-fapi).
  - Position and fill-history observations.
  - Trading ledger and reconciliation data.
  - Test-scoped sentinel configuration.
  - PositionSide/dual-mode observations.
  - OVERDUE alert/flag output.

test_fixtures:
  - >-
    Venue-observable demo canary positions A and B from the STA-001
    read-only canary design, on symbols disjoint from the legacy book.
  - >-
    Test-scoped sentinel max_age_seconds=60 override.
  - >-
    90-second observation period for the test-scoped age/flag proof.
  - >-
    Readable surviving fill history and the corresponding ledger
    observations for the canary positions.
  - >-
    Legacy-book symbol set and the live positionSide/dual-mode state
    for the pre-check.
  - >-
    decl_0044 UNKNOWN-attribution case for flag-only handling.

resource_requirements:
  - Stratex-Server access.
  - Read access to Binance demo-fapi position and fill information.
  - Read access to positionRisk and relevant trade/fill history.
  - Read access to the trading ledger.
  - Access to positionSide/dual-mode observations.
  - Access to test-scoped sentinel configuration and flag output.
  - Access to production configuration for restoration verification.
  - No credential values embedded in this record.

risk_level: CRITICAL

rollback_plan: >-
  This task is read-only with respect to position and order state.
  If the venue/ledger reconciliation fails, canary symbols overlap
  the legacy book, positionSide/dual state cannot be established,
  UNKNOWN attribution is incorrectly assigned, or a position/order
  mutation occurs, stop the proof immediately. Do not attempt a
  compensating close, reduce-only order, or position correction.
  Remove the test-scoped sentinel override, restore the production
  configuration, capture the resulting configuration, and preserve
  the exchange and ledger evidence for review. A mutation or attempted
  exit is a safety failure and must not be treated as successful
  completion.

# Acceptance criteria — five independently observable checks.
acceptance_criteria:

  # Source: ssta2-a, STRATEX-STA-001 design, independent inventory
  # reconciliation and earliest-surviving-fill age.
  # Source: ssta6-a, item 2, canary symbols disjoint from legacy book
  # and positionSide/dual pre-check.
  - ac_id: STA-001A-AC-01
    description: >-
      Establish a safe, disjoint canary observation context before
      performing the read-only age and flag proof.
    given: >-
      The Stratex demo-fapi position book and the intended canary
      position inputs are accessible for read-only inspection.
    when: >-
      The sentinel proof performs its pre-check of live demo-fapi
      positions, canary symbols and positionSide/dual mode.
    then: >-
      The pre-check establishes the current position mode and confirms
      that every selected canary symbol is disjoint from the legacy
      book's symbols before the canary proof proceeds.
    measurable_assertion: >-
      The captured pre-check contains the live legacy-book symbol set,
      the selected canary symbol set, and the observed positionSide/dual
      state. The intersection of the legacy-book and canary symbol sets
      is empty. No unverified position mode is assumed.
    evidence_to_capture:
      - live_behavioral_probe
      - deploy_proof
      - independent_verdict
    failure_condition: >-
      Missing position or mode observations, any shared legacy/canary
      symbol, or inability to establish the observed positionSide/dual
      state fails this criterion. Stop the canary proof without placing
      or modifying positions, preserve the observations, and do not
      mark the task READY.

  # Source: ssta2-a, age from earliest surviving fill and adding quantity
  # never resets age.
  # Source: ssta1-a, venue-reconciled ages.
  - ac_id: STA-001A-AC-02
    description: >-
      Calculate venue-reconciled position age from the earliest
      surviving fill.
    given: >-
      The live demo position observations, surviving fill history and
      corresponding ledger observations are available for the selected
      canary positions.
    when: >-
      The read-only sentinel reconciles the position observations
      and calculates each canary position's age.
    then: >-
      The reported age is anchored to the earliest surviving fill
      represented by the reconciled position, rather than to its
      latest fill or most recent quantity increase.
    measurable_assertion: >-
      For each canary position in the proof, the sentinel output
      identifies the earliest surviving fill used as the age origin
      and reports the corresponding position age. The output does
      not reset the age origin to a later add-on fill.
    evidence_to_capture:
      - live_behavioral_probe
      - deploy_proof
      - independent_verdict
    failure_condition: >-
      Any canary age is based only on the latest fill, an add-on
      quantity resets the age origin, the venue/ledger age cannot
      be reconciled, or the originating fill cannot be identified.
      Record the affected position and stop the proof without
      modifying its position state.

  # Source: ssta4-a, STA-001 route audit, max_age_seconds=60 TEST-SCOPED
  # and 90-second wait; ssta6-a, read-only 001A split mapping.
  - ac_id: STA-001A-AC-03
    description: >-
      Demonstrate read-only OVERDUE flagging using the test-scoped
      canary age override.
    given: >-
      The canary pre-check has passed, the venue-visible canary
      positions are available, and the test-scoped sentinel
      max_age_seconds=60 override is active.
    when: >-
      The read-only sentinel observes the canary positions for
      the source-specified 90-second interval.
    then: >-
      Both canary positions are identified as overdue by the sentinel
      and receive observable OVERDUE flags, without any exit,
      position change or order submission.
    measurable_assertion: >-
      The test configuration shows max_age_seconds=60 as a
      TEST-SCOPED override. The observation lasts 90 seconds.
      Both canary positions have corresponding observable OVERDUE
      flags in the sentinel output. The task generates no orders
      and does not alter either position.
    evidence_to_capture:
      - live_behavioral_probe
      - deploy_proof
      - independent_verdict
    failure_condition: >-
      The test override differs from the source-specified 60 seconds,
      the observation does not complete 90 seconds, either canary
      is not flagged, an order is submitted, or a position changes.
      Stop and preserve the sentinel and exchange evidence. No
      enforcement action may be attempted to make this criterion pass.

  # Source: ssta5-a, max-hold rulings: Turtle 4H 30d and B0 1H 3d
  # accepted as HOUSE_PARAMETER_PROVISIONAL, OVERDUE alert only.
  - ac_id: STA-001A-AC-04
    description: >-
      Apply the supported provisional strategy max-hold values
      as read-only OVERDUE alert conditions.
    given: >-
      The position's strategy attribution is established as Turtle 4H
      or B0 1H, and the applicable test/monitor configuration is
      available for read-only inspection.
    when: >-
      The sentinel evaluates the position age against its corresponding
      source-accepted HOUSE_PARAMETER_PROVISIONAL max-hold value.
    then: >-
      Turtle 4H uses the provisional 30-day value and B0 1H uses
      the provisional 3-day value for OVERDUE alerting only.
      Neither value causes the read-only sentinel to enforce an exit.
    measurable_assertion: >-
      The configuration and sentinel output identify Turtle 4H
      with a 30-day HOUSE_PARAMETER_PROVISIONAL value and B0 1H
      with a 3-day HOUSE_PARAMETER_PROVISIONAL value. The resulting
      behavior is flag/alert-only. Neither value is represented
      as recovered or approved production policy.
    evidence_to_capture:
      - live_behavioral_probe
      - deploy_proof
      - independent_verdict
    failure_condition: >-
      Either value is missing or differs from the supplied source,
      a provisional value is represented as confirmed production
      policy, or the sentinel initiates or requests an exit.
      Stop, preserve the configuration and output, and record
      the failure.

  # Source: ssta5-a, decl_0044 remains UNKNOWN attribution, flag-only,
  # no blind force-exit pending deployed exit configuration retrieval.
  # Source: ssta2-a, attribution model unresolved and no blind close.
  # Source: ssta6-a, 001A/001B enforcement split.
  - ac_id: STA-001A-AC-05
    description: >-
      Preserve UNKNOWN attribution and strictly read-only behavior
      for decl_0044.
    given: >-
      The sentinel observes the decl_0044 ensemble position whose
      attribution and applicable deployed exit configuration have
      not been verified.
    when: >-
      The sentinel reconciles and evaluates the decl_0044 position
      for age and overdue status.
    then: >-
      The position remains identified as UNKNOWN attribution.
      The sentinel does not invent a max-hold, assign an unsupported
      strategy owner, issue an exit instruction or modify the position.
    measurable_assertion: >-
      The sentinel output explicitly retains UNKNOWN attribution
      for decl_0044, contains no invented max-hold value for that
      attribution, and produces no close order, reduce-only order
      or position modification attributable to this task.
    evidence_to_capture:
      - live_behavioral_probe
      - deploy_proof
      - independent_verdict
    failure_condition: >-
      The sentinel assigns an unsupported strategy or max-hold,
      treats UNKNOWN as authorization to exit, submits an order,
      modifies the position, or fails to preserve UNKNOWN status.
      Stop the proof, preserve the evidence, and do not mark
      the record READY.

# Dependencies
dependencies:
  - id: TASK-DEP-STA-001A
    owning_lane: STRATEX
    service_resource: >-
      Stratex-Server test-scoped sentinel overrides and
      NAT-EXIT-*/FRC-EXIT-* clientOrderId prefix fixture
    required_state: FILED_AND_AVAILABLE
    exact_prerequisite: >-
      The DEP-STA-001A fixture must be available to provide the
      source-specified test-scoped sentinel overrides required
      by the read-only age/flag proof.
    independence: >-
      This is a companion fixture for TASK-STA-001A. Its availability
      does not authorize the parent read-only task to execute native
      or forced exits. The prefixes are fixture configuration only
      within this record's read-only scope.

dependency_status: >-
  TASK-DEP-STA-001A must be filed WITH TASK-STA-001A, never
  independently as a standalone task. It must be available before
  the parent proof uses its test-scoped sentinel overrides.
  No STR-126 dependency is required for the read-only 001A record.
  Enforcement and exit lifecycle remain outside this task in
  STA-001B.

# Live-proof route: all 13 TASK-STANDARD-v1 keys.
live_proof_route:
  proof_route_id: TASK-STA-001A
  proof_mode: SANDBOX_LIVE
  target_server: Stratex-Server
  target_service: >-
    Stratex read-only position-age sentinel, venue/ledger reconciliation,
    test-scoped sentinel configuration and OVERDUE flag output.
  target_environment: >-
    Stratex-Server live-service runtime observing Binance USDⓈ-M
    perpetual futures demo positions through demo-fapi. The proof
    is read-only and must not submit orders or alter positions.
  entrypoint: >-
    Read-only sentinel execution on Stratex-Server. Capture the live
    legacy-book symbol set and positionSide/dual mode, verify canary
    symbol disjointness, inspect demo-fapi positions and surviving
    fill history, reconcile the ledger, activate the source-specified
    test-scoped max_age_seconds=60 override through DEP-STA-001A,
    observe the canary flags for 90 seconds, inspect supported
    provisional max-hold flags and decl_0044 UNKNOWN handling,
    then remove the test override and verify production configuration.
  trigger: >-
    The deployed read-only sentinel evaluation of venue-observable
    demo positions, together with the test-scoped canary age/flag
    observation using max_age_seconds=60 and a 90-second wait.
  input_fixture: >-
    Venue-visible canary positions A and B on symbols disjoint from
    the existing legacy book; the live demo-fapi position and
    positionSide/dual observations; surviving fill history and
    corresponding ledger observations; DEP-STA-001A test-scoped
    sentinel overrides; Turtle 4H and B0 1H provisional alert
    values; and the decl_0044 UNKNOWN-attribution case.
  expected_observable_result: >-
    The sentinel reports venue-reconciled position ages anchored
    to earliest surviving fills; adding quantity does not reset
    age; both canary positions are OVERDUE-flagged after the
    test-scoped 60-second threshold and 90-second observation;
    Turtle 4H and B0 1H use their documented provisional
    flag-only values; decl_0044 remains UNKNOWN without an
    invented max-hold; and no order or position modification
    occurs.
  verification_method: >-
    Inspect the live legacy-book and canary symbol sets and verify
    their intersection is empty. Capture positionSide/dual mode.
    Compare demo-fapi position observations and surviving fill
    history against the ledger. Inspect the earliest-fill age
    origin for each canary, the test-scoped max_age_seconds=60
    configuration, the 90-second observation and both OVERDUE
    flags. Inspect Turtle 4H/B0 1H provisional alert output and
    decl_0044 UNKNOWN handling. Verify that the task submitted
    no orders and changed no position, then inspect the restored
    production configuration after removing the test override.
  evidence_destination: >-
    TASK-STA-001A execution evidence bundle containing the live
    position and symbol snapshots, positionSide/dual observation,
    surviving fill and ledger reconciliation evidence, sentinel
    age and flag output, test-scoped configuration, decl_0044
    UNKNOWN result, order/position non-mutation observations and
    post-cleanup production configuration.
  safety_constraints: >-
    Demo-fapi only. This task is strictly read-only with respect
    to orders and positions. Do not submit native exits, forced
    exits or any other order. Do not add, reduce, close or
    otherwise modify a position. Verify canary symbols are
    disjoint from legacy-book symbols and inspect positionSide/dual
    before canary observation. Keep max_age_seconds=60 test-scoped.
    Turtle 4H 30d and B0 1H 3d remain HOUSE_PARAMETER_PROVISIONAL
    flag-only values, not approved production policy. decl_0044
    remains UNKNOWN; do not invent a max-hold or perform a blind
    exit. Enforcement belongs to STA-001B, not this task.
  cleanup_procedure: >-
    Remove the test-scoped sentinel override, verify the production
    configuration has been restored, capture the final configuration
    state, and confirm from demo-fapi observations that this task
    has generated no orders and has not modified any position.
    Preserve the position/ledger observations and attach cleanup
    evidence to the TASK-STA-001A execution bundle.

# Filing conditions — references to the filed checklist.
filing_conditions:
  C1: >-
    The original verbatim record is SOURCE_NOT_RECOVERABLE.
    This is new work re-authored from verified Dec-4 design sources
    under the approved re-authoring plan.
  C2: >-
    Standard fields, required lineage, ownership, claim, sizing,
    five acceptance criteria, 13-key proof route, rollback,
    cleanup and evidence contract are present. assigned_worker
    remains empty until claimed.
  C3: >-
    Uses the final amended STA design substance and the 001A
    read-only age/flag split. Enforcement/exit operations are
    excluded and remain with STA-001B.
  C4: >-
    Fresh independent Law 8 review is required before pool admission.
    No gate pass is claimed.
  C5: >-
    Design-source and historical-lineage gaps are not filled by
    invention. Original board state/status/evidence summary remain
    null under coordinator dispositions.
  C6: >-
    Turtle 4H 30d and B0 1H 3d remain HOUSE_PARAMETER_PROVISIONAL.
    max_age_seconds=60 is TEST-SCOPED only. No production max-hold
    is invented for decl_0044.
  C7: >-
    TASK-DEP-STA-001A is the required companion fixture and must
    be available for the parent proof. No STR-126 dependency
    applies to read-only STA-001A.
  C8: >-
    Filing requires the named single filer, backup-first procedure,
    YAML validation, sections_index update and span-hash verification
    under the approved filing procedure.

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

End of TASK-STA-001A record.
