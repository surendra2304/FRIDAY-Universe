Filed: 2026-12-05 (IST, main chat). Source: ChatGPT 6 authoring lane, conversation https://chatgpt.com/c/6b13f457-1090-83e8-8c07-018be7e315a9 — DEP-FTA-003A + FTA-003 delivered in ONE message (deviation from the one-record-per-message instruction, accepted; each record carries its own markers + end line). The lane authored both records from the filed source-inventory and checklist summaries because the sfta1-a..sfta6-a design chunks had not been relayed to the lane at authoring time; the undetailed substance is honestly marked BLOCKED_SOURCE in each record's BSR register. An amendment after the sfta relay is expected and will supersede this record. Extracted from the browser-report store file; byte count and sha256 verified by the filer.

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
#   Location: FTA programme and companion record inventory.
#   Verification: SUPPLIED AS DESIGN SUBSTANCE.
#
# SRC-FTA-002:
#   File: gemini-fta-amended-proof-routes-2026-12-04.md
#   SHA-256: 088c1361bac45d3a18d8fa36c2ba1810e6a588a0a22deaf18020eb0d9202103b
#   Location: DEP-FTA-003A fixture definition.
#   Verification: SUPPLIED AS DESIGN SUBSTANCE.
#
# SRC-FTA-003:
#   File: gemini-vyr-gate-route-audit-and-sta-fta-amendments-2026-12-04.md
#   SHA-256: a73834eb7ab67ada4c759e84ee073d8ee4656f02b11b5a126b20da0900e4d517
#   Location: Operative FTA-003 A1 → B → A2 route.
#   Verification: SUPPLIED AS OPERATIVE ROUTE DESIGN.
#
# SRC-FTA-004:
#   File: sta-fta-source-inventory-verification-2026-12-05.md
#   SHA-256: 5c30959997fc956232d0b220dacec7544955400124b960d0c7ab07ca5c85f5e7
#   Location: §1.1(c), §1.2 G3 and §1.5 DEP-FTA-003A.
#   Verification: SUPPLIED.
#   Fixture source is thin: one-line definition.
#
# SRC-FTA-005:
#   File: sta-fta-filing-condition-checklist-2026-12-05.md
#   SHA-256: 38da0132df9c6a602856ce87d5196f639a7472c69070d7bbceda5cbfebf9e736
#   Location: §1 FTA companion inventory, §3 C1-C8.
#   Verification: SUPPLIED.
#
# SRC-FTA-006:
#   File: TASK-STANDARD-v1.md
#   SHA-256: 7f72ca10bbdb144dfd3584f33b6c61129016b3019bca7b338f9a08317325aa12
#   Location: Part A required fields, sizing, AC schema, evidence and route.
#   Verification: SUPPLIED IN FULL.
#
# SOURCE CROSS-CHECK
# Checklist identity: DEP-FTA-003A — MATCH.
# Fixture definition: test-token-gated entry-intent and reduce-only
# exit injector — MATCH.
# Sizing: 4h, M — MATCH.
# Parent: TASK-FTA-003 — MATCH.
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
# BSR-DEP-FTA-003A-01:
#   The one-line fixture definition establishes that the injector is
#   test-token-gated but does not specify the token issuance, validation
#   interface, token format or exact rejection behavior.
#   Resolution: verified fixture authentication contract.
#
# BSR-DEP-FTA-003A-02:
#   The precise entry-intent and reduce-only exit event schemas,
#   including field names and required payload members, are not
#   enumerated in the supplied inventory description.
#   Resolution: verified injector event schema.
#
# BSR-DEP-FTA-003A-03:
#   The exact Stratex-Server executable entrypoint, command or API
#   path for the injector is not enumerated.
#   Resolution: verified executable fixture invocation route.
#
# BSR-DEP-FTA-003A-04:
#   The exact fixture teardown/deactivation mechanism is not defined
#   in the supplied one-line fixture definition.
#   Resolution: verified cleanup procedure.
#
# BSR-DEP-FTA-003A-05:
#   The fixture definition does not specify the complete test-token
#   authorization configuration or protected credential source.
#   Resolution: verified execution-time token configuration contract.
#   No token value or storage location is invented here.
#
# The fixture's purpose and parent relationship are supplied.
# The missing interface, payload and credential details are not guessed.
# This record remains DRAFT — BLOCKED_SOURCE.
#
# SUPERSEDED ROUTE EXCLUSION
# Parent FTA-003 uses the operative A1 → B → A2 re-amendment.
# The superseded one-PID route is not used by this fixture.
#
# PROVENANCE STATEMENT:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."

task_id: TASK-DEP-FTA-003A
legacy_id: DEP-FTA-003A
title: Test-Token-Gated Entry-Intent and Reduce-Only Exit Injector
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - DEP-FTA-003A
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
component: FTA-003 test-token-gated intent injector
task_type: test_fixture
priority: P0
author: ChatGPT 6
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  The FTA-003 Stop-and-Review Controller requires controlled
  entry-intent and reduce-only exit inputs for its A1 → B → A2
  proof route. The Dec-4 design identifies a dedicated test-token-gated
  entry-intent and reduce-only exit injector as the companion fixture.
  The supplied fixture definition establishes its two input purposes
  and token-gated nature, but does not provide the complete token
  contract, payload schemas or execution interface.

user_impact: >-
  Without the companion injector, FTA-003 cannot reliably exercise
  its intended entry-intent and reduce-only exit input paths through
  the controlled route. An injector that bypasses the controller's
  halt/re-arm boundary or operates outside its test-token gate would
  invalidate the safety proof.

desired_outcome: >-
  Provide a Stratex-Server test-token-gated fixture that supplies
  entry-intent and reduce-only exit inputs to TASK-FTA-003 for
  controlled A1 → B → A2 execution, without bypassing the parent
  controller's HALTED state or authorized re-arm contract.

original_claim: >-
  Dec-4 fixture design: test-token-gated entry-intent and
  reduce-only exit injector.

canonical_claim: >-
  When TASK-FTA-003 invokes its companion fixture with the required
  test-token authorization, the fixture must expose controlled
  entry-intent and reduce-only exit injection for the parent
  controller proof, preserving the distinction between the two
  input types and without bypassing the parent's HALTED-state
  or authorized re-arm controls.

scope_in:
  - Provide a test-token-gated entry-intent injector.
  - Provide a test-token-gated reduce-only exit injector.
  - Make the two injection capabilities independently identifiable.
  - Supply controlled test inputs to TASK-FTA-003.
  - Support the parent's A1 in-halt assertions.
  - Support the parent's B second-intent rejection proof.
  - Support the parent's A2 authorized re-arm and post-re-arm
    order-trace proof.
  - Preserve the parent controller as the authority for accepting
    or rejecting injected intents.
  - Keep test authorization material out of this record.

scope_out:
  - Implementing the FTA-003 Stop-and-Review Controller.
  - Implementing the parent's HALTED latch.
  - Implementing process restart or PID management.
  - Implementing the re-arm authentication contract.
  - Authorizing re-arm independently of TASK-FTA-003.
  - Bypassing the parent controller's HALTED state.
  - Making an ordinary entry intent equivalent to a reduce-only exit.
  - Generating unrestricted trading orders.
  - Introducing real-money execution.
  - Changing trading strategies or strategy parameters.
  - Inventing token-validation response codes or payload schemas
    absent from verified design sources.

expected_deliverables:
  - Test-token-gated entry-intent injection capability.
  - Test-token-gated reduce-only exit injection capability.
  - Separately identifiable injected input types.
  - Controlled integration with the parent TASK-FTA-003 route.
  - Observable parent-controller acceptance/rejection results.
  - Test-token handling that does not expose credential values.
  - Verified fixture cleanup procedure.
  - Evidence bundle filed with TASK-FTA-003.

# Sizing and execution
estimated_worker_hours: 4
size_band: M

sizing_rationale: >-
  The filed source inventory §1.5 assigns DEP-FTA-003A four hours
  and size band M. The checklist §1 independently lists the same
  fixture and sizing. This sizing is retained without adjustment
  to force the historical programme total. The available source
  supplies the fixture's two input capabilities and test-token-gated
  nature. The missing token and payload implementation details
  are registered as BLOCKED_SOURCE rather than invented.

implementation_approach: >-
  Provide the companion injector on Stratex-Server with two
  distinct controlled input capabilities: entry-intent injection
  and reduce-only exit injection. Both operations must pass through
  the fixture's test-token gate before they are made available to
  the parent FTA-003 proof.

  The entry-intent capability supplies an intent input to the
  Stop-and-Review Controller. The parent controller remains
  responsible for rejecting an intent while HALTED and for
  controlling subsequent processing after authorized re-arm.

  The reduce-only exit capability supplies a separately
  identifiable reduce-only exit input to the parent controller.
  It must not be converted into an unrestricted entry or ordinary
  exit input.

  The exact token-validation contract, event payload schemas,
  executable invocation interface and cleanup mechanism remain
  BLOCKED_SOURCE. Implementation must follow the verified
  source values when those are supplied; this record does not
  prescribe invented endpoints, field names, token formats
  or authentication response codes.

affected_files_or_services:
  - Stratex-Server FTA-003 companion fixture.
  - Test-token-gated entry-intent injection.
  - Test-token-gated reduce-only exit injection.
  - FTA-003 Stop-and-Review Controller input boundary.
  - Parent A1 → B → A2 route execution environment.

test_fixtures:
  - >-
    Test-token-gated entry-intent injector specified by the
    Dec-4 DEP-FTA-003A fixture definition.
  - >-
    Test-token-gated reduce-only exit injector specified by the
    Dec-4 DEP-FTA-003A fixture definition.
  - >-
    Parent FTA-003 HALTED controller state under PID_1.
  - >-
    Parent controlled restart and HALTED state under PID_2.
  - >-
    Parent authorized re-arm and first post-re-arm order-trace context.

resource_requirements:
  - Stratex-Server access.
  - Access to the FTA-003 controller input boundary.
  - Access to the test-token-gated fixture execution environment.
  - Access to the parent FTA-003 A1 → B → A2 route.
  - Protected execution-time test authorization material.
  - Demo-fapi environment for the parent demo-only proof.
  - No token or credential value embedded in this record.

risk_level: CRITICAL

rollback_plan: >-
  If the fixture does not enforce its test-token gate, delivers an
  incorrectly classified input, bypasses the parent controller's
  HALTED state, or produces behavior outside the parent route,
  stop fixture operation and preserve the observations. Do not
  bypass authorization, substitute an unrestricted order,
  or modify the parent controller state manually. The precise
  fixture deactivation mechanism is BLOCKED_SOURCE and must
  be taken from a verified implementation/fixture procedure.
  Do not invent a cleanup command or credential-handling process.
  Keep the fixture unavailable for further parent execution
  until its missing source details have been resolved.

# Acceptance criteria
acceptance_criteria:

  # Source: inv-a §1.1(c), operative FTA-003 design and fixture relationship.
  # Source: inv-b §1.2 item 4, DEP fixture definition.
  - ac_id: DEP-FTA-003A-AC-01
    description: >-
      Require test-token authorization for fixture injection operations.
    given: >-
      The DEP-FTA-003A fixture is deployed or available for
      controlled activation on Stratex-Server, and the parent
      TASK-FTA-003 proof context is available.
    when: >-
      An entry-intent or reduce-only exit injection operation
      is requested through the companion fixture.
    then: >-
      The requested injection operation is subject to the
      fixture's test-token gate before it can be supplied
      to the parent controller.
    measurable_assertion: >-
      The fixture exposes a test-token authorization gate that
      is required for both input capabilities. An operation
      without satisfied test-token authorization does not
      deliver an injection event to TASK-FTA-003. Exact token
      validation responses and token format remain BLOCKED_SOURCE.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Either injector operates without satisfying its test-token
      gate, the gate cannot be independently observed, or an
      unauthorized invocation delivers an event to the parent.
      Stop fixture use, record the result and do not mark the
      companion READY.

  # Source: inv-a §1.1(c), operative FTA-003 route.
  # Source: inv-b §1.2 item 4 and §1.5, entry-intent injector definition.
  - ac_id: DEP-FTA-003A-AC-02
    description: >-
      Supply a separately identifiable entry-intent input
      to the parent FTA-003 controller.
    given: >-
      The test-token gate is satisfied and the parent
      FTA-003 controller is available for its controlled
      A1 → B → A2 proof.
    when: >-
      The entry-intent injection capability is invoked.
    then: >-
      The fixture supplies an entry-intent input to the
      parent FTA-003 controller, where the parent controller
      determines whether that input is accepted or rejected.
    measurable_assertion: >-
      An entry-intent injection event is observable at the
      parent controller input boundary and is identifiable
      as an entry-intent rather than a reduce-only exit input.
      The event and corresponding parent-controller decision
      are captured. The exact event payload schema remains
      BLOCKED_SOURCE.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      No entry-intent event reaches the parent controller,
      the input cannot be identified as an entry intent,
      the fixture substitutes a different input type,
      or the injector bypasses the parent controller.
      Preserve the event and controller observations and
      do not mark the companion READY.

  # Source: inv-a §1.1(c), operative A1 → B → A2 route.
  # Source: inv-b §1.2 item 4 and §1.5, reduce-only exit injector definition.
  - ac_id: DEP-FTA-003A-AC-03
    description: >-
      Supply a separately identifiable reduce-only exit input
      to the parent FTA-003 controller.
    given: >-
      The test-token gate is satisfied and the fixture's
      reduce-only exit injection capability is available.
    when: >-
      The reduce-only exit injection capability is invoked.
    then: >-
      The fixture supplies a reduce-only exit input to the
      parent FTA-003 controller, distinct from the
      entry-intent injection capability.
    measurable_assertion: >-
      A reduce-only exit injection event is observable at
      the parent controller input boundary and is identifiable
      as a reduce-only exit input. It is not represented as
      an ordinary entry-intent. The event and corresponding
      parent-controller decision are captured. The precise
      event payload schema remains BLOCKED_SOURCE.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      No reduce-only exit event reaches the parent controller,
      the event cannot be identified as reduce-only, the event
      is delivered as an ordinary entry intent, or the fixture
      bypasses the parent controller. Preserve the observations
      and do not mark the companion READY.

  # Source: operative FTA-003 A1 → B → A2 route, inv-a §1.1(c).
  # Source: ck-a §2, HALTED persistence and second-intent rejection.
  - ac_id: DEP-FTA-003A-AC-04
    description: >-
      Preserve the parent controller's authority to reject
      injected intent while HALTED.
    given: >-
      The parent FTA-003 controller is HALTED under PID_2
      following the controlled restart in Part B, and the
      test-token gate for the second entry intent is satisfied.
    when: >-
      The fixture supplies the second entry-intent input
      to the parent controller before authorized re-arm.
    then: >-
      The parent controller, not the fixture, decides the
      input outcome and rejects the second intent while
      the HALTED latch remains asserted.
    measurable_assertion: >-
      The second entry-intent event is observable at the
      parent controller input boundary; the controller
      rejects it while HALTED under PID_2; and the fixture
      does not independently clear or bypass the HALTED
      latch. The parent decision and controller state
      are captured. The exact event payload schema remains
      BLOCKED_SOURCE.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      The fixture bypasses the parent controller, independently
      clears the HALTED state, causes the second intent to be
      accepted before authorized re-arm, or fails to preserve
      evidence of the parent decision. Stop fixture operation,
      preserve the route evidence, and do not mark the
      companion READY.

# Dependencies
dependencies:
  - id: TASK-FTA-003
    owning_lane: STRATEX
    service_resource: Stratex-Server Stop-and-Review Controller
    required_state: FILED_AND_AVAILABLE
    exact_prerequisite: >-
      TASK-FTA-003 must be filed with this companion and
      provide the parent A1 → B → A2 controller proof
      that consumes the test-token-gated entry-intent and
      reduce-only exit inputs.
    independence: >-
      This fixture is not independently useful or independently
      claimable. It supplies controlled inputs to the parent
      FTA-003 controller and does not implement the controller
      or independently authorize re-arm.

dependency_status: >-
  TASK-DEP-FTA-003A files WITH TASK-FTA-003 in the same filing
  step, immediately following its parent. It never files
  independently, is never independently claimable, and
  cannot be released separately. It exists solely to support
  the parent Stop-and-Review Controller's A1 → B → A2 proof.

# Live-proof route: all 13 TASK-STANDARD-v1 keys.
live_proof_route:
  proof_route_id: TASK-DEP-FTA-003A
  proof_mode: SANDBOX_LIVE
  target_server: Stratex-Server
  target_service: >-
    FTA-003 test-token-gated entry-intent and reduce-only
    exit injector and its parent Stop-and-Review Controller
    input boundary.
  target_environment: >-
    Stratex-Server live-service runtime in the Binance
    USDⓈ-M perpetual futures demo environment (demo-fapi).
    The fixture is for the parent demo-only proof.
    No real-money execution is authorized.
  entrypoint: >-
    The DEP-FTA-003A test-token-gated injector entrypoint
    on Stratex-Server. The exact command, API path or
    invocation interface is BLOCKED_SOURCE because it is
    not specified in the supplied one-line fixture definition.
    A verified executable entrypoint is required before
    this route can be READY.
  trigger: >-
    A test-token-gated request to inject an entry-intent
    or a reduce-only exit input into the parent TASK-FTA-003
    route. The parent route uses the entry-intent input
    during its HALTED-state/restart proof and requires the
    second intent to be rejected before authorized re-arm.
  input_fixture: >-
    The test-token-gated entry-intent injector and
    test-token-gated reduce-only exit injector specified
    by the Dec-4 DEP-FTA-003A definition. Exact token
    validation format and event payload schemas remain
    BLOCKED_SOURCE.
  expected_observable_result: >-
    Both injection capabilities are independently identifiable,
    require test-token authorization, and deliver their
    respective input types to the parent FTA-003 controller.
    The parent controller remains the authority for handling
    those inputs. During Part B, the second entry intent is
    rejected while the controller remains HALTED under PID_2.
    The injector does not bypass the parent re-arm contract.
  verification_method: >-
    Verify that the fixture's test-token gate is required
    for both operations; inspect the parent controller input
    observations to distinguish entry-intent from reduce-only
    exit input; capture the corresponding parent controller
    decisions; and verify that the second entry-intent
    supplied during Part B is rejected while the controller
    remains HALTED under PID_2. The executable injector
    entrypoint, token-validation contract and event payload
    schemas remain BLOCKED_SOURCE.
  evidence_destination: >-
    TASK-DEP-FTA-003A execution evidence bundle attached
    to TASK-FTA-003, containing fixture activation evidence,
    test-token gate observations, identifiable entry-intent
    and reduce-only exit input evidence, corresponding
    parent-controller decisions and cleanup evidence.
  safety_constraints: >-
    Stratex-Server and demo-fapi only. Test-token gate required.
    Never expose the test token or any credential value in
    this record or evidence. Never bypass the FTA-003
    controller's HALTED state or authorized signed-request
    re-arm contract. The parent controller decides whether
    an injected intent is accepted or rejected. Preserve
    the distinction between entry-intent and reduce-only
    exit inputs. Do not substitute an unrestricted order
    for the reduce-only exit input. Do not use real-money
    execution.
  cleanup_procedure: >-
    The exact injector deactivation and teardown procedure
    is BLOCKED_SOURCE because the supplied fixture definition
    does not specify it. Obtain the verified fixture cleanup
    procedure before execution-ready admission. Do not
    invent a deactivation command, token revocation procedure
    or controller reset. Preserve route and fixture evidence
    and ensure credential values are not included in the
    evidence bundle.

# Filing conditions — references to the filed checklist.
filing_conditions:
  C1: >-
    The original DEP-FTA-003A YAML is SOURCE_NOT_RECOVERABLE.
    This is new work re-authored from the Dec-4 fixture
    definition and parent route substance.
  C2: >-
    Standard identity/lineage, ownership, sizing, acceptance
    criteria, 13-key live-proof route, rollback, cleanup
    and five evidence keys are present. The record remains
    DRAFT — BLOCKED_SOURCE for the missing fixture details.
  C3: >-
    Uses the supplied test-token-gated entry-intent and
    reduce-only exit injector definition. No superseded
    one-PID route is used.
  C4: >-
    Fresh independent gate review is required before pool
    admission. No gate pass is claimed.
  C5: >-
    The one-line fixture definition is not expanded into
    invented token, payload, API or cleanup mechanisms.
    The five fixture-specific BLOCKED_SOURCE items above
    identify the missing source details.
  C6: >-
    No unverified threshold, polling interval, response
    code, token format or event schema is introduced.
  C7: >-
    TASK-FTA-003 is the required parent. This companion
    files WITH its parent and never independently.
  C8: >-
    Filing requires the named single filer, backup-first
    procedure, YAML validation, sections_index update
    and span-hash verification under the approved
    filing procedure.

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

End of TASK-DEP-FTA-003A record.
