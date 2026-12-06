Filed: 2026-12-05 (IST, main chat). Source: ChatGPT 6 authoring lane, conversation https://chatgpt.com/c/6b13f457-1090-83e8-8c07-018be7e315a9 — FTA-003 + DEP-FTA-003A delivered in ONE message (deviation from the one-record-per-message instruction, accepted; each record carries its own markers + end line). The lane authored both records from the filed source-inventory and checklist summaries because the sfta1-a..sfta6-a design chunks had not been relayed to the lane at authoring time; the undetailed substance is honestly marked BLOCKED_SOURCE in each record's BSR register. An amendment after the sfta relay is expected and will supersede this record. Extracted from the browser-report store file; byte count and sha256 verified by the filer.

# RE-AUTHORED 2026-12-05 — new work re-authored from the Dec-4 design sources.
# Not a recovered original. Original YAML is SOURCE_NOT_RECOVERABLE.
#
# Required carried-forward statement:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."
#
# Author: ChatGPT 6
# Gate status: DRAFT — BLOCKED_SOURCE
# READY: NO
# Claimable: false
#
# SOURCE VERIFICATION SHEET
#
# SRC-FTA-001:
#   File: chatgpt-fta-records-2026-12-04.md
#   SHA-256: 3c27f9b77b3dc28fea8738ce4ed7d7a58a6e6ffb77fa31221f483552dbd957b9
#   Location: FTA-003 identity, title, 8h sizing and route summary.
#   Verification: SUPPLIED AS DESIGN SUBSTANCE.
#
# SRC-FTA-002:
#   File: gemini-fta-amended-proof-routes-2026-12-04.md
#   SHA-256: 088c1361bac45d3a18d8fa36c2ba1810e6a588a0a22deaf18020eb0d9202103b
#   Location: FTA-003 amended route and DEP-FTA fixture definitions.
#   Verification: OPERATIVE ROUTE SUPERSEDED FOR FTA-003.
#   The earlier one-PID FTA-003 route is not used.
#
# SRC-FTA-003:
#   File: gemini-fta-proof-route-audit-2026-12-04.md
#   SHA-256: 65d0e40356496ba43be9b13b0a9100ce38fab740c3932571f324394cb7d34ac2
#   Location: FTA route audit and required corrections.
#   Verification: SUPPLIED.
#
# SRC-FTA-004:
#   File: gemini1-fta-gate-2026-12-04.md
#   SHA-256: 5b563c346b02f02c72c1e71221d216b37da698a18e355e5dd488a499219be943
#   Location: FTA-003 PID contradiction and re-arm contract requirements.
#   Verification: SUPPLIED.
#
# SRC-FTA-005:
#   File: gemini-fta-gate-2026-12-04.md
#   SHA-256: 44936632156b7e1199988c760bc3a13538e02bfe3d275f60a304fd4968aaa621
#   Location: FTA gate status and route-coverage ordering caveat.
#   Verification: SUPPLIED.
#
# SRC-FTA-006:
#   File: gemini-vyr-gate-route-audit-and-sta-fta-amendments-2026-12-04.md
#   SHA-256: a73834eb7ab67ada4c759e84ee073d8ee4656f02b11b5a126b20da0900e4d517
#   Location: Operative FTA-003 A1 → B → A2 route re-amendment.
#   Verification: SUPPLIED AS OPERATIVE ROUTE DESIGN.
#
# SRC-FTA-007:
#   File: sta-fta-source-inventory-verification-2026-12-05.md
#   SHA-256: 5c30959997fc956232d0b220dacec7544955400124b960d0c7ab07ca5c85f5e7
#   Location: §1.1(c), §1.2 and §1.5; FTA-003 sizing and identity.
#   Verification: SUPPLIED.
#
# SRC-FTA-008:
#   File: sta-fta-filing-condition-checklist-2026-12-05.md
#   SHA-256: 38da0132df9c6a602856ce87d5196f639a7472c69070d7bbceda5cbfebf9e736
#   Location: §1 FTA inventory, §2 FTA gate, §3 C1-C8,
#   and §2 re-arm contract ratification.
#   Verification: SUPPLIED.
#
# SRC-FTA-009:
#   File: TASK-STANDARD-v1.md
#   SHA-256: 7f72ca10bbdb144dfd3584f33b6c61129016b3019bca7b338f9a08317325aa12
#   Location: Part A required fields, sizing, AC schema, evidence and route.
#   Verification: SUPPLIED IN FULL.
#
# SOURCE CROSS-CHECK
# Checklist identity: FTA-003 — MATCH.
# Title: Stop-and-Review Controller — MATCH.
# Sizing: 8h, L — MATCH.
# Operative route:
#   A1: in-halt assertions under PID_1.
#   B: controlled restart while HALTED; PID_2 != PID_1;
#      latch remains HALTED; second intent rejected.
#   A2: authorized re-arm under PID_2; first post-re-arm order
#       traced signal_id → clientOrderId → orderId → userTrades → ledger.
#
# SUPERSEDED ROUTE EXCLUSION
# The earlier one-PID FTA-003 route is superseded and is not used.
# The operative route is the A1 → B → A2 re-amendment from SRC-FTA-006.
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
# Historical values are SOURCE_NOT_RECOVERABLE and are not inferred.
#
# BLOCKED_SOURCE REGISTER
#
# BSR-FTA-003-01:
#   The exact event/condition that initially causes the controller to
#   enter HALTED is not enumerated in the supplied source inventory
#   description. The route begins with in-halt assertions under PID_1.
#   Resolution required: verified source text defining the initial halt
#   trigger. No threshold or trigger is invented.
#
# BSR-FTA-003-02:
#   The individual A1 in-halt assertions are summarized as in-halt
#   assertions under PID_1, but their complete assertion list is not
#   enumerated in the available source material.
#   Resolution required: operative A1 assertion list or written
#   coordinator decision specifying the accepted assertions.
#
# BSR-FTA-003-03:
#   The exact Stratex-Server controller entrypoint, command or API
#   invocation for executing the route is not enumerated in the
#   supplied inventory/checklist text.
#   Resolution required: verified executable entrypoint from the
#   operative route design.
#
# BSR-FTA-003-04:
#   The complete schema/content requirements for the "complete evidence
#   package" required for re-arm are not enumerated.
#   Resolution required: verified evidence-package schema. The requirement
#   for a complete signed package is retained; no member list is invented.
#
# BSR-FTA-003-05:
#   The post-A2 test teardown/final-state procedure is not defined in the
#   supplied route summary.
#   Resolution required: verified cleanup procedure. No automatic
#   re-halt, process reset, or other teardown mechanism is invented.
#
# These blockers do not change the known A1 → B → A2 route design.
# They prevent this re-authored record from being presented as READY.
#
# GATE / ROUTE-COVERAGE STATUS
# FTA-003's independent A1 → B → A2 route-coverage confirmation remains
# required under plan §4.4 and checklist §2. It has not been claimed as
# completed by this authoring record.
#
# PROVENANCE STATEMENT:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."

task_id: TASK-FTA-003
legacy_id: FTA-003
title: Stop-and-Review Controller
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - FTA-003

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
component: Stop-and-Review Controller
task_type: safety_controller
priority: P0
author: ChatGPT 6
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  The Stratex execution system requires a Stop-and-Review Controller
  whose HALTED state survives a controlled process restart. The earlier
  FTA-003 route contained a PID contradiction because it asserted halt
  persistence while keeping one unchanged PID. The operative route
  resolves that contradiction by separating the proof into A1 under
  PID_1, a controlled restart into PID_2 while the controller remains
  HALTED, and A2 under PID_2 after authorized re-arm. Re-arm must use
  the ratified authenticated signed-request contract and the first
  post-re-arm order must be traceable through the venue and ledger.

user_impact: >-
  If the halt latch does not persist across restart, or if an unauthorized
  or incomplete request can re-arm the controller, the stop-and-review
  safety boundary can be bypassed. Without a complete order-to-ledger
  trace after authorized re-arm, the controller's recovery behavior
  cannot be independently verified.

desired_outcome: >-
  Implement and verify the Stop-and-Review Controller's HALTED behavior,
  persistence across a controlled restart, rejection of a second
  entry intent while still HALTED, and controlled re-arm only through
  the ratified authenticated signed-request contract. After successful
  re-arm under PID_2, demonstrate the first post-re-arm order's complete
  trace from signal_id through clientOrderId, orderId, userTrades and
  the ledger.

original_claim: null

canonical_claim: >-
  When the Stratex Stop-and-Review Controller is HALTED under PID_1,
  undergoes a controlled restart into PID_2, and receives a subsequent
  re-arm request, the controller must preserve HALTED across the
  restart, reject the second intent while HALTED, accept re-arm only
  from an authorized identity through an authenticated signed request
  carrying the complete evidence package, and trace the first
  post-re-arm order through signal_id, clientOrderId, orderId,
  userTrades and the ledger, without permitting unauthenticated or
  incomplete re-arm.

scope_in:
  - Stop-and-Review Controller HALTED state.
  - In-halt assertions under PID_1.
  - Controlled restart while the controller is HALTED.
  - Observation of a new PID_2 distinct from PID_1.
  - Persistence of the HALTED latch across restart.
  - Rejection of the second intent while the controller remains HALTED.
  - Authorized re-arm under PID_2.
  - Re-arm authorization by the owner or coordinator acting under
    the owner's standing authority.
  - Authenticated signed-request requirement.
  - Complete evidence-package requirement.
  - Unauthenticated re-arm rejection with HTTP 401 or 403.
  - Incomplete evidence-package rejection with HTTP 400.
  - Preservation of HALTED state after unauthorized or incomplete requests.
  - First post-re-arm order trace through signal_id,
    clientOrderId, orderId, userTrades and ledger.
  - Evidence capture for the A1 → B → A2 route.

scope_out:
  - Changing trading strategy logic or strategy parameters.
  - Replacing the approved halt/re-arm authorization identities.
  - Exposing or storing credential values in task text, logs or evidence.
  - Re-arming through an unauthenticated or unsigned request.
  - Re-arming with an incomplete evidence package.
  - Using the superseded one-PID route.
  - Treating restart under the same PID as proof of restart persistence.
  - Using a health check or process-up state as a substitute for HALTED-latch evidence.
  - Changing STR-126 reconciliation design.
  - Implementing the STR-126 reconciliation records.
  - Treating STR-126 as a prerequisite for FTA-003.
  - Implementing FTA-001, FTA-001-M100 or FTA-002.
  - Treating route-coverage confirmation as complete before its independent confirmation record passes.

expected_deliverables:
  - Stop-and-Review Controller on Stratex-Server.
  - Observable HALTED-state assertions under PID_1.
  - Controlled restart evidence establishing PID_2 != PID_1.
  - Evidence that the HALTED latch persists across the restart.
  - Evidence that a second intent is rejected while the controller remains HALTED.
  - Authenticated signed-request re-arm authorization.
  - Evidence of rejection of unauthenticated requests with HTTP 401/403.
  - Evidence of rejection of incomplete requests with HTTP 400.
  - Evidence that unauthorized and incomplete requests leave the controller HALTED.
  - Successful authorized re-arm under PID_2.
  - First post-re-arm order trace:
    signal_id → clientOrderId → orderId → userTrades → ledger.
  - Evidence package for independent A1 → B → A2 route confirmation.

# Sizing and execution
estimated_worker_hours: 8
size_band: L

sizing_rationale: >-
  The filed source inventory §1.5 and filing checklist §1 assign
  FTA-003 Stop-and-Review Controller 8 focused hours and size band L.
  The assignment is retained without adjustment to force the historical
  80-hour programme total. The work covers HALTED-state behavior,
  controlled restart persistence, authorization-controlled re-arm,
  and first post-re-arm order reconciliation.

implementation_approach: >-
  Implement the Stop-and-Review Controller against the operative
  A1 → B → A2 route.

  A1:
    Begin with the controller HALTED under PID_1. Execute the
    source-defined in-halt assertions and preserve the controller
    state and PID evidence.

  B:
    Perform a controlled restart while the controller remains
    HALTED. Establish PID_2 and verify PID_2 != PID_1. Verify that
    the HALTED latch remains asserted under PID_2. Deliver the
    second intent through the DEP-FTA-003A fixture and demonstrate
    that the controller rejects it while still HALTED. This must
    happen before any authorized re-arm.

  A2:
    Submit an authorized re-arm request under PID_2. The authorized
    identities are the owner and the coordinator acting under the
    owner's standing authority. The request must be authenticated,
    signed and carry the complete evidence package. Unauthenticated
    requests receive HTTP 401 or 403; incomplete requests receive
    HTTP 400; both rejection cases leave the controller HALTED.
    Following an authorized re-arm, trace the first post-re-arm
    order through signal_id, clientOrderId, orderId, userTrades
    and the ledger.

  The re-arm credential value remains in CREDENTIALS/env and is
  execution-only. It must not be placed in this record or reproduced
  in task output. The owner may reverse the re-arm authorization
  at any time.

  The exact initial halt trigger, complete A1 assertion list,
  executable controller entrypoint and complete evidence-package
  schema remain BLOCKED_SOURCE as enumerated in the source register.
  They must be resolved from verified design material before
  execution-ready admission. No trigger, threshold, command or
  evidence-package member is invented.

affected_files_or_services:
  - Stratex-Server Stop-and-Review Controller.
  - HALTED latch/state persistence.
  - Controller process lifecycle and restart.
  - Entry-intent handling.
  - Authorized re-arm request handling.
  - Authentication and signed-request verification.
  - Binance USDⓈ-M perpetual futures demo execution path.
  - Order identification and venue trade-history reconciliation.
  - Trading ledger.

test_fixtures:
  - >-
    TASK-DEP-FTA-003A: test-token-gated entry-intent and
    reduce-only exit injector.
  - >-
    PID_1 controller process observation for Part A1.
  - >-
    Controlled restart resulting in PID_2 distinct from PID_1.
  - >-
    HALTED-state observation before and after restart.
  - >-
    Authorized signed re-arm request carrying the complete
    evidence package.
  - >-
    First post-re-arm order and its signal/order/trade/ledger
    identifiers.

resource_requirements:
  - Stratex-Server access.
  - Access to the Stop-and-Review Controller state and process identity.
  - Controlled restart capability for the controller.
  - Access to the test-token-gated DEP-FTA-003A fixture.
  - Access to the authenticated signed-request re-arm path.
  - Authorized owner/coordinator re-arm identity.
  - Access to demo-fapi order and userTrades observations.
  - Access to the trading ledger.
  - Credential material supplied only through the approved execution
    environment; never embedded in the record.

risk_level: CRITICAL

rollback_plan: >-
  If the HALTED latch does not persist across restart, the second
  intent is not rejected, an unauthorized or incomplete request
  changes the controller state, the re-arm authorization cannot
  be verified, or the first post-re-arm order cannot be reconciled,
  stop the route and preserve the evidence. Keep the controller
  HALTED after any failed or incomplete authorization attempt.
  Do not bypass the signed-request contract, insert credential
  material into logs or the record, or manually force re-arm.
  The owner may reverse an authorized re-arm. Do not invent an
  automatic restart or teardown mechanism that is not specified
  in the verified source. The unresolved post-A2 cleanup procedure
  remains BLOCKED_SOURCE pending a verified design decision.

# Acceptance criteria
acceptance_criteria:

  # Source: operative FTA-003 A1 → B → A2 route, as identified
  # in inv-a §1.1(c), inv-b §1.2 item 10 and ck-a §2.
  - ac_id: FTA-003-AC-01
    description: >-
      Establish the in-halt controller state and process identity
      for Part A1.
    given: >-
      The Stop-and-Review Controller is in its HALTED state and
      the initial process identity for the A1 leg is available.
    when: >-
      Part A1 performs the source-defined in-halt assertions
      under PID_1.
    then: >-
      The controller's HALTED state is observable under PID_1,
      and the A1 observations are recorded against that process
      identity before the controlled restart.
    measurable_assertion: >-
      The A1 evidence identifies PID_1 and records the controller
      state as HALTED under that PID. The evidence is captured
      before the B restart and before any authorized re-arm.
      The complete list of individual A1 assertions remains
      BLOCKED_SOURCE until its verified source text is supplied.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      PID_1 cannot be identified, the controller is not observed
      as HALTED, the evidence is captured only after restart,
      or the A1 assertion list cannot be verified against its
      source. Record the failed observation and do not mark
      the record READY.

  # Source: operative FTA-003 re-amendment, inv-a §1.1(c);
  # ck-a §2, A1→B→A2 route definition.
  - ac_id: FTA-003-AC-02
    description: >-
      Prove that the HALTED latch survives a controlled restart
      into a different process identity.
    given: >-
      Part A1 has established the controller in HALTED under
      PID_1, and no authorized re-arm has occurred.
    when: >-
      Part B performs a controlled restart while the controller
      remains HALTED, then submits the second intent before
      authorized re-arm.
    then: >-
      The restarted controller has PID_2 distinct from PID_1,
      the HALTED latch remains asserted, and the second intent
      is rejected while the controller remains HALTED.
    measurable_assertion: >-
      Both process identities are captured and PID_2 != PID_1.
      The controller state under PID_2 is HALTED after restart.
      The second intent is observably rejected before any
      authorized re-arm request is accepted.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      PID_2 equals PID_1, the HALTED latch is lost or cleared
      during restart, the second intent is accepted while
      HALTED, or the second-intent result is not captured
      before re-arm. Stop the route, preserve process and
      controller evidence, and do not mark the record READY.

  # Source: ck-a §2 re-arm contract ratification.
  # Source: inv-a FTA-003 operative re-amendment description.
  - ac_id: FTA-003-AC-03
    description: >-
      Enforce the ratified authenticated signed-request contract
      for re-arm under PID_2.
    given: >-
      Part B has completed, PID_2 is active, the controller
      remains HALTED, and the re-arm authorization identities
      are the owner or the coordinator acting under the owner's
      standing authority.
    when: >-
      Unauthenticated, incomplete and authorized signed re-arm
      requests are presented under PID_2.
    then: >-
      Unauthenticated requests are rejected with HTTP 401 or 403;
      incomplete requests are rejected with HTTP 400; both
      rejection cases leave the controller HALTED. Only an
      authenticated signed request from an authorized identity
      carrying the complete evidence package may authorize re-arm.
    measurable_assertion: >-
      The unauthenticated-request result is HTTP 401 or 403
      and the controller remains HALTED. The incomplete-package
      result is HTTP 400 and the controller remains HALTED.
      An authorized signed request carrying the complete
      evidence package is accepted under PID_2. The re-arm
      credential value is not exposed in the record or evidence.
      The detailed evidence-package member schema remains
      BLOCKED_SOURCE until supplied by a verified source.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      An unauthenticated request or incomplete package re-arms
      the controller, the specified rejection results are not
      observed, the request is not authenticated and signed,
      an unauthorized identity is accepted, or credential
      material is exposed. Stop and retain the evidence.
      The controller must remain HALTED after a failed request.

  # Source: operative FTA-003 route re-amendment in inv-a §1.1(c):
  # authorized re-arm under PID_2 and first order trace
  # signal_id → clientOrderId → orderId → userTrades → ledger.
  - ac_id: FTA-003-AC-04
    description: >-
      Trace the first post-re-arm order through its signal,
      client order, venue order, venue trade and ledger records.
    given: >-
      The authorized signed-request re-arm has been accepted
      under PID_2 and the controller has left HALTED through
      that authorized re-arm.
    when: >-
      The first post-re-arm order is produced and its identifiers
      and execution records are reconciled.
    then: >-
      The first order can be traced continuously from signal_id
      to clientOrderId, orderId, userTrades and the corresponding
      ledger record.
    measurable_assertion: >-
      The captured trace contains the signal_id, its associated
      clientOrderId, the corresponding orderId, the matching
      userTrades record and the corresponding ledger entry.
      The identifiers are linked in sequence and refer to the
      same first post-re-arm order. A missing or contradictory
      link is a failed reconciliation.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - merged_commit_sha
      - ci_run_url
      - independent_verdict
    failure_condition: >-
      The first post-re-arm order cannot be identified, any
      identifier link is missing or contradictory, userTrades
      cannot be correlated to the orderId, or the ledger record
      cannot be reconciled to the same order. Record the failed
      link and do not mark the record READY.

# Dependencies
dependencies:
  - id: TASK-DEP-FTA-003A
    owning_lane: STRATEX
    service_resource: >-
      Test-token-gated entry-intent and reduce-only exit injector
      for the Stop-and-Review Controller proof.
    required_state: FILED_AND_AVAILABLE
    exact_prerequisite: >-
      The companion injector fixture must be available to supply
      controlled entry-intent and reduce-only exit inputs during
      the FTA-003 A1 → B → A2 route.
    independence: >-
      The injector is a DEP companion and does not independently
      implement the Stop-and-Review Controller or authorize re-arm.

dependency_status: >-
  TASK-DEP-FTA-003A must be filed WITH TASK-FTA-003 in the same
  filing step and must never be filed or made claimable independently.
  It supplies the test-token-gated entry-intent and reduce-only exit
  injector for the parent route.

  FTA-003 runs in parallel with STR-126 under the approved release
  plan. STR-126 is not an FTA-003 dependency. FTA-001 and FTA-002
  remain downstream of FTA-003 route-coverage confirmation and are
  not authored by this record.

  The independent A1 → B → A2 route-coverage confirmation remains
  outstanding under plan §4.4. It is a required pre-filing and
  successor-release condition, not a claim that this dependency
  block has already passed.

# Live-proof route: all 13 TASK-STANDARD-v1 keys.
live_proof_route:
  proof_route_id: TASK-FTA-003
  proof_mode: SANDBOX_LIVE
  target_server: Stratex-Server
  target_service: >-
    Stratex Stop-and-Review Controller, HALTED latch, controlled
    process restart, authenticated re-arm path, entry-intent
    handling, demo-futures order execution and trading ledger.
  target_environment: >-
    Stratex-Server live-service runtime with the Binance USDⓈ-M
    perpetual futures demo environment (demo-fapi). The route
    must not use real-money execution. Re-arm credential values
    remain execution-only in CREDENTIALS/env.
  entrypoint: >-
    Stratex-Server Stop-and-Review Controller entrypoint for
    the A1 → B → A2 route. The exact executable command, API
    path or controller invocation is BLOCKED_SOURCE because
    it is not enumerated in the supplied source inventory text.
    It must be supplied from the verified operative route design
    before the route is considered READY.
  trigger: >-
    Begin with the controller HALTED under PID_1. Execute the
    in-halt assertions in A1; perform the controlled restart
    in B while HALTED; establish PID_2 != PID_1; verify latch
    persistence and rejection of the second intent; then execute
    A2 through the ratified authenticated signed-request
    authorization under PID_2.
    The exact initial halt trigger is BLOCKED_SOURCE and is
    not invented in this record.
  input_fixture: >-
    TASK-DEP-FTA-003A test-token-gated entry-intent and
    reduce-only exit injector; controller HALTED state under
    PID_1; controlled restart resulting in PID_2; second intent
    for the in-halt rejection proof; authorized signed re-arm
    request carrying the complete evidence package; and the
    first post-re-arm order.
    Exact evidence-package schema remains BLOCKED_SOURCE.
  expected_observable_result: >-
    A1 records the controller HALTED under PID_1. B establishes
    PID_2 != PID_1, demonstrates that the latch remains HALTED
    and proves that the second intent is rejected before re-arm.
    A2 proves that unauthenticated requests are rejected with
    HTTP 401/403 and incomplete requests with HTTP 400, with
    the controller remaining HALTED in both cases. An authorized
    signed request from the owner or coordinator acting under
    standing authority permits re-arm under PID_2. The first
    post-re-arm order is traced continuously through signal_id,
    clientOrderId, orderId, userTrades and the ledger.
  verification_method: >-
    Capture the A1 controller state and PID_1; capture the
    controlled restart and PID_2 and verify the identities differ;
    inspect the HALTED latch under PID_2; capture the second
    intent and its rejection before re-arm; inspect the signed
    authorization request and its authorization outcome; capture
    the specified HTTP rejection results and confirm HALTED
    persistence after rejected requests; then capture and
    reconcile the first post-re-arm order across signal_id,
    clientOrderId, orderId, userTrades and the ledger.
    Exact executable entrypoint and complete evidence-package
    schema remain BLOCKED_SOURCE.
  evidence_destination: >-
    TASK-FTA-003 execution evidence bundle containing A1
    controller/PID evidence, B restart and latch-persistence
    evidence, second-intent rejection evidence, A2 signed
    authorization and rejection results, authorized re-arm
    evidence, and the first post-re-arm order-to-ledger trace.
    The independent route-coverage confirmation record must
    be attached to the FTA-003 gate record before filing.
  safety_constraints: >-
    Stratex-Server and demo-fapi only. The one-PID route is
    superseded and prohibited. PID_2 must differ from PID_1.
    No re-arm before the B latch-persistence and second-intent
    rejection assertions have completed. Re-arm is permitted
    only through an authenticated signed request from the
    owner or coordinator acting under standing authority,
    carrying the complete evidence package. Unauthenticated
    requests receive HTTP 401/403; incomplete packages receive
    HTTP 400; the controller remains HALTED in either case.
    Re-arm credential value remains in CREDENTIALS/env and
    is execution-only. Never place it in this task record,
    logs or shared evidence. The owner may reverse the
    authorization at any time. Do not use health checks or
    process-up status as substitute proof of the HALTED latch.
  cleanup_procedure: >-
    The post-A2 test teardown and final controller-state
    procedure are BLOCKED_SOURCE because the operative route
    summary supplied here does not define them. Do not invent
    a reset, automatic re-halt, process stop or post-test
    order. If any route assertion or authorization check fails,
    preserve the evidence and keep the controller HALTED.
    Any post-success teardown must follow a verified written
    design procedure. Credential material must remain
    execution-only and must not enter the evidence bundle.

# Filing conditions — references to the filed checklist.
filing_conditions:
  C1: >-
    The original FTA-003 YAML is SOURCE_NOT_RECOVERABLE.
    This record is new work re-authored from the Dec-4 design
    sources, not a recovered original.
  C2: >-
    TASK-STANDARD-v1 fields, lineage, ownership, sizing,
    acceptance criteria, 13-key live-proof route, rollback
    and five-key evidence contract are represented. Historical
    source state and evidence remain null under coordinator
    dispositions.
  C3: >-
    Uses the operative FTA-003 A1 → B → A2 route re-amendment.
    The superseded one-PID route is excluded.
  C4: >-
    Independent Law 8/gate review is required before pool
    admission. No prior FTA gate verdict is assumed to cover
    the re-amended route.
  C5: >-
    Source gaps are explicitly registered. Exact initial
    halt trigger, A1 assertion list, executable entrypoint,
    evidence-package schema and post-A2 cleanup procedure
    remain BLOCKED_SOURCE.
  C6: >-
    No unsupported numeric thresholds, time intervals,
    authentication codes or credential values have been
    invented. The explicitly ratified HTTP rejection outcomes
    are retained as supplied.
  C7: >-
    TASK-DEP-FTA-003A is required and files with the parent.
    Independent A1 → B → A2 route-coverage confirmation
    under plan §4.4 must pass before FTA-003 filing.
  C8: >-
    Filing requires the named single filer, backup-first
    procedure, YAML validation, sections_index update and
    span-hash verification under the approved filing procedure.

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

End of TASK-FTA-003 record.
