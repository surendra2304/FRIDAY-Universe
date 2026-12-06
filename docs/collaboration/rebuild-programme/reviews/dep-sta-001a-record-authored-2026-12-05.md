Filed: 2026-12-05 (IST, main chat). Source: ChatGPT 6 authoring lane, conversation https://chatgpt.com/c/6b13f457-1090-83e8-8c07-018be7e315a9 — DEP-STA-001A + STA-001A delivered in ONE message (deviation from the one-record-per-message instruction, accepted; each record carries its own markers + end line). Extracted from the browser-report store file; byte count and sha256 verified by the filer.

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
# Location: STA-001A and STA-001B split; companion fixture identification.
# Verification: SUPPLIED AS DESIGN SUBSTANCE.
#
# SRC-002 — chatgpt-stratex-assurance-designs-2026-12-04.md
# SHA-256: 759de3d6c4d3a5160594b7e8de768da111eaf63bcccc7377333e65b8411e7827
# Location: STRATEX-STA-001 position-age sentinel design.
# Verification: SUPPLIED AS DESIGN SUBSTANCE.
#
# SRC-003 — gemini-sta-amended-proof-routes-2026-12-04.md
# SHA-256: ed0e41af57c0b2fdc2f89ed90751f353e4a1b52a2428afa633588eae94d856d8
# Location: DEP-STA-001A test-scoped sentinel overrides and
# NAT-EXIT-*/FRC-EXIT-* clientOrderId prefix fixture.
# Verification: SUPPLIED AS DESIGN SUBSTANCE.
#
# SRC-004 — gemini-sta-proof-route-audit-2026-12-04.md
# SHA-256: b2328e12014f3da7695df7cd82c3d7e312f25fcb376ca0b17e5876bac8198216
# Location: STA-001 canary test-scoped age override and proof corrections.
# Verification: SUPPLIED AS DESIGN SUBSTANCE.
#
# SRC-005 — gemini1-sta-consistency-check-2026-12-04.md
# SHA-256: 04c1161865258d1d391b05b1b15604fb07a5ff170f69007ecf1f6eebca42dfb9
# Location: final 001A/001B split mapping and canary pre-check requirements.
# Verification: SUPPLIED.
#
# SRC-006 — gemini-vyr-gate-route-audit-and-sta-fta-amendments-2026-12-04.md
# SHA-256: a73834eb7ab67ada4c759e84ee073d8ee4656f02b11b5a126b20da0900e4d517
# Location: final amended STA routes and DEP fixture definitions.
# Verification: SUPPLIED AS OPERATIVE ROUTE DESIGN.
#
# SRC-007 — TASK-STANDARD-v1.md
# SHA-256: 7f72ca10bbdb144dfd3584f33b6c61129016b3019bca7b338f9a08317325aa12
# Location: Part A mandatory fields, sizing, AC schema, evidence and route.
# Verification: SUPPLIED IN FULL.
#
# SRC-008 — sta-fta-source-inventory-verification-2026-12-05.md
# SHA-256: 5c30959997fc956232d0b220dacec7544955400124b960d0c7ab07ca5c85f5e7
# Location: §1.5 DEP-STA-001A identity and 5h sizing.
# Verification: SUPPLIED.
#
# SRC-009 — sta-fta-filing-condition-checklist-2026-12-05.md
# SHA-256: 38da0132df9c6a602856ce87d5196f639a7472c69070d7bbceda5cbfebf9e736
# Location: §1 STA companion inventory, §3 C1-C8 and §4 release order.
# Verification: SUPPLIED.
#
# SOURCE CROSS-CHECK
# Checklist ID: DEP-STA-001A — MATCH.
# Fixture identity: test-scoped sentinel overrides plus
# NAT-EXIT-*/FRC-EXIT-* clientOrderId prefixes — MATCH.
# Sizing: 5h, M — MATCH.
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
# SCOPE BOUNDARY
# This fixture belongs to TASK-STA-001A and must file with that parent.
# It does not independently implement position-age monitoring.
# The NAT-EXIT-*/FRC-EXIT-* prefixes are fixture configuration only here.
# This record does not authorize their use for exits.
# Actual enforcement and exit lifecycle belong to STA-001B.
#
# BLOCKED_SOURCE REVIEW
# The available design defines the fixture's purpose, test-scoped sentinel
# override, and the two clientOrderId prefix families. No additional
# override names, production thresholds or configuration paths are
# invented in this record.
#
# PROVENANCE STATEMENT:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."

task_id: TASK-DEP-STA-001A
legacy_id: DEP-STA-001A
title: Test-Scoped Sentinel Overrides and Exit-Prefix Fixture
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - DEP-STA-001A
  - STRATEX-STA-001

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
component: Position-age sentinel test configuration and prefix fixture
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
  The read-only position-age sentinel requires test-scoped configuration
  to prove age-based OVERDUE flagging without adopting test thresholds
  as production policy. The Dec-4 design also specifies distinct
  NAT-EXIT-* and FRC-EXIT-* clientOrderId prefix families for the
  STA-001 route family. These settings must be available as controlled
  fixture configuration without causing the read-only parent
  TASK-STA-001A to submit orders or perform position enforcement.

user_impact: >-
  Without isolated sentinel overrides, the parent read-only task cannot
  execute its specified canary age/flag proof. Without the specified
  prefix configuration being identifiable, the STA-001 split does not
  have its source-defined fixture values available for independent
  verification. Mixing test configuration with production policy or
  using exit prefixes to trigger activity in the read-only parent
  would undermine the safety boundary between STA-001A and STA-001B.

desired_outcome: >-
  Provide a Stratex-Server test-scoped sentinel configuration fixture
  exposing the source-specified max_age_seconds=60 canary override
  and the NAT-EXIT-*/FRC-EXIT-* clientOrderId prefix values, with
  verifiable separation from production configuration and safe
  cleanup. The fixture supports TASK-STA-001A but does not authorize
  exit execution.

original_claim: >-
  Dec-4 DEP-STA-001A design: test-scoped sentinel overrides and
  NAT-EXIT-*/FRC-EXIT-* clientOrderId prefixes.

canonical_claim: >-
  When TASK-STA-001A activates its companion fixture on Stratex-Server,
  the fixture must expose the source-specified test-scoped sentinel
  override and both source-specified clientOrderId prefix families,
  keep test configuration distinct from production settings, and
  permit cleanup and production-configuration verification without
  submitting orders or modifying positions.

scope_in:
  - Provide the test-scoped sentinel override required by STA-001A.
  - Expose the source-specified max_age_seconds=60 test override.
  - Expose the NAT-EXIT-* clientOrderId prefix value.
  - Expose the FRC-EXIT-* clientOrderId prefix value.
  - Keep the fixture configuration identifiable as test-scoped.
  - Make fixture settings accessible to TASK-STA-001A.
  - Allow inspection of the configured prefix values.
  - Support removal of test-scoped sentinel overrides.
  - Support verification that production configuration is restored.

scope_out:
  - Implementing the position-age sentinel itself.
  - Calculating venue-reconciled position ages.
  - Generating OVERDUE alerts independently of the parent.
  - Submitting native exit orders.
  - Submitting forced reduce-only exit orders.
  - Executing NAT-EXIT-* or FRC-EXIT-* order flows.
  - Modifying or closing demo positions.
  - Changing positionSide or dual-side configuration.
  - Assigning UNKNOWN-attribution positions to a strategy.
  - Setting production max-hold policy.
  - Implementing STA-001B enforcement or lifecycle handling.

expected_deliverables:
  - Test-scoped sentinel override fixture.
  - Configured max_age_seconds=60 test value.
  - NAT-EXIT-* clientOrderId prefix configuration.
  - FRC-EXIT-* clientOrderId prefix configuration.
  - Observable fixture configuration state.
  - Evidence that test values are distinct from production settings.
  - Cleanup procedure for the test-scoped sentinel overrides.
  - Production configuration restoration evidence.

# Sizing and execution
estimated_worker_hours: 5
size_band: M

sizing_rationale: >-
  The filed source inventory §1.5 assigns DEP-STA-001A five hours
  and size band M. The same identity and sizing are present in the
  filing checklist. The Dec-4 amended-route fixture definition
  specifies test-scoped sentinel overrides and NAT-EXIT-*/FRC-EXIT-*
  clientOrderId prefixes. The five-hour sizing is retained from the
  controlling inventory and is not adjusted to force the historical
  programme total.

implementation_approach: >-
  Provide an isolated test-scoped configuration fixture on Stratex-Server.
  It must expose the sentinel max_age_seconds=60 override for the
  parent read-only canary age/flag proof. It must also expose the
  NAT-EXIT-* and FRC-EXIT-* clientOrderId prefix values specified
  by the Dec-4 route design.

  The prefix values are configuration data in this fixture. Their
  presence does not authorize TASK-STA-001A to generate an exit order.
  The read-only parent must not invoke either exit path. Enforcement
  and execution using the prefixes are outside this companion's
  parent task scope and remain assigned to STA-001B.

  Preserve production configuration as the non-test baseline.
  Make test-scoped settings independently observable, and provide
  safe removal and production-restoration verification after
  the parent proof.

affected_files_or_services:
  - Stratex-Server sentinel configuration.
  - Position-age sentinel test configuration.
  - NAT-EXIT-* clientOrderId prefix configuration.
  - FRC-EXIT-* clientOrderId prefix configuration.
  - TASK-STA-001A read-only canary proof interface.
  - Production sentinel configuration requiring restoration.

test_fixtures:
  - >-
    Test-scoped max_age_seconds=60 sentinel override specified
    by the STA-001 route audit.
  - >-
    NAT-EXIT-* clientOrderId prefix value from the Dec-4 fixture design.
  - >-
    FRC-EXIT-* clientOrderId prefix value from the Dec-4 fixture design.
  - >-
    TASK-STA-001A read-only canary age/flag observation.

resource_requirements:
  - Stratex-Server access.
  - Access to the sentinel configuration interface.
  - Access to test-scoped configuration inspection.
  - Access to NAT-EXIT-* and FRC-EXIT-* prefix configuration.
  - Access to production sentinel configuration for restoration checks.
  - Access to the parent TASK-STA-001A proof context.
  - No credential values embedded in this record.

risk_level: CRITICAL

rollback_plan: >-
  If the fixture changes production configuration unexpectedly,
  activates an exit path, submits an order, or modifies a position,
  stop the fixture immediately. Do not attempt a compensating order
  or position correction. Deactivate the test-scoped sentinel override,
  restore the production configuration, capture the resulting
  configuration state and preserve all failure evidence. Prefix
  configuration must not be used to bypass the read-only boundary
  of TASK-STA-001A. Any exit execution is outside this task and
  must not be used to make the fixture pass.

# Acceptance criteria
acceptance_criteria:

  # Source: ssta3-a, DEP-STA-001A fixture definition;
  # ssta4-a, STA-001 canary route audit;
  # inv-b §1.5, DEP-STA-001A identity and sizing.
  - ac_id: DEP-STA-001A-AC-01
    description: >-
      Expose the source-specified test-scoped sentinel age override.
    given: >-
      The DEP-STA-001A fixture is available on Stratex-Server and
      the production sentinel configuration is preserved as the
      non-test baseline.
    when: >-
      The fixture is activated for the TASK-STA-001A read-only
      canary age/flag proof.
    then: >-
      The parent can inspect and use the source-specified
      max_age_seconds=60 test-scoped sentinel override.
    measurable_assertion: >-
      The active fixture configuration explicitly exposes
      max_age_seconds=60 and identifies it as test-scoped.
      The value is observable by the parent TASK-STA-001A proof.
      No different numerical age threshold is substituted.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      The override is missing, differs from 60 seconds, is not
      identifiable as test-scoped, or is unavailable to the
      parent task. Capture the configuration failure and do not
      mark this fixture ready.

  # Source: ssta3-a, DEP-STA-001A definition:
  # NAT-EXIT-*/FRC-EXIT-* clientOrderId prefixes.
  # Source: ssta6-a, enforcement split between 001A and 001B.
  - ac_id: DEP-STA-001A-AC-02
    description: >-
      Expose the two source-specified clientOrderId prefix values
      without activating exit behavior in the read-only parent.
    given: >-
      The fixture configuration is available for inspection on
      Stratex-Server and TASK-STA-001A is operating within its
      read-only scope.
    when: >-
      The fixture's clientOrderId prefix configuration is inspected.
    then: >-
      The configuration exposes the NAT-EXIT-* and FRC-EXIT-*
      prefix values from the Dec-4 fixture design as distinct
      configuration entries, without executing either exit path.
    measurable_assertion: >-
      Both prefix values are present and individually identifiable
      in the fixture configuration: NAT-EXIT-* and FRC-EXIT-*.
      Inspection of the prefix configuration causes zero order
      submissions and no position modification.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Either prefix is absent, either value differs from the
      source-defined prefix, the two entries cannot be independently
      identified, or inspection triggers exit behavior, an order
      submission or a position modification. Record the failure
      and do not mark the fixture ready.

  # Source: ssta3-a, DEP-STA-001A fixture definition;
  # ssta4-a, TEST-SCOPED max_age_seconds=60 route;
  # ssta3-a and ssta6-a, removal of overrides and production
  # configuration verification in the STA-001 route.
  - ac_id: DEP-STA-001A-AC-03
    description: >-
      Keep test-scoped sentinel configuration separate from
      production configuration.
    given: >-
      The production sentinel configuration has been captured
      before the fixture is activated.
    when: >-
      The fixture is activated and its test-scoped configuration
      is inspected alongside the production baseline.
    then: >-
      The source-specified test override is identifiable as a
      test setting and does not silently replace or redefine
      the production max-hold values.
    measurable_assertion: >-
      The pre-fixture production configuration and active
      test-scoped configuration are both captured. The
      max_age_seconds=60 value is identified as a test-scoped
      override, and the production configuration remains
      separately identifiable for restoration.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      The test override is silently applied as production policy,
      the production baseline cannot be identified, or the two
      configurations cannot be distinguished. Stop fixture use,
      preserve both configuration observations and do not
      mark the fixture ready.

  # Source: ssta3-a, final STA route, overrides removed and
  # PRODUCTION thresholds verified.
  # Source: ssta6-a, final route consistency requirements.
  - ac_id: DEP-STA-001A-AC-04
    description: >-
      Remove the test-scoped sentinel override and verify
      restoration of production configuration.
    given: >-
      TASK-STA-001A has completed or stopped its read-only canary
      proof, and the fixture remains available for cleanup.
    when: >-
      The fixture is deactivated and its cleanup procedure runs.
    then: >-
      The test-scoped sentinel override is removed and the
      production sentinel configuration is restored and verified.
    measurable_assertion: >-
      A post-cleanup configuration capture shows that the
      max_age_seconds=60 test override is no longer active
      and that the production sentinel configuration has
      been restored. The cleanup does not submit orders
      or modify positions.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      The test override remains active, the production configuration
      is not restored, the final configuration cannot be inspected,
      or cleanup submits an order or modifies a position. Record
      the failure and keep the fixture unavailable for further
      parent execution pending remediation.

# Dependencies
dependencies:
  - id: TASK-STA-001A
    owning_lane: STRATEX
    service_resource: Stratex-Server read-only position-age sentinel
    required_state: FILED_AND_AVAILABLE
    exact_prerequisite: >-
      TASK-STA-001A must be filed with this fixture and must
      provide the read-only canary age/flag proof context
      that consumes the test-scoped sentinel override.
    independence: >-
      DEP-STA-001A is a companion fixture and not an independently
      claimable monitoring outcome. It must be filed with
      TASK-STA-001A and cannot be released or executed standalone.

dependency_status: >-
  TASK-DEP-STA-001A files WITH TASK-STA-001A in the same filing
  step, immediately following its parent. It must never be filed
  independently, released independently or made independently
  claimable. The parent consumes this fixture for its read-only
  canary age/flag proof. This fixture does not authorize the
  parent to execute native or forced exits.

# Live-proof route: all 13 TASK-STANDARD-v1 keys.
live_proof_route:
  proof_route_id: TASK-DEP-STA-001A
  proof_mode: SANDBOX_LIVE
  target_server: Stratex-Server
  target_service: >-
    Stratex position-age sentinel test configuration, including
    test-scoped sentinel overrides and NAT-EXIT-*/FRC-EXIT-*
    clientOrderId prefix configuration.
  target_environment: >-
    Stratex-Server live-service runtime supporting the
    Binance USDⓈ-M perpetual futures demo proof through
    demo-fapi. This fixture is configuration-only and must
    not submit orders or modify positions.
  entrypoint: >-
    Stratex-Server deployed sentinel configuration interface.
    Activate the DEP-STA-001A fixture for TASK-STA-001A;
    inspect max_age_seconds=60 and both clientOrderId prefix
    entries; compare test configuration with the captured
    production baseline; deactivate the test override after
    the parent proof and inspect the restored configuration.
  trigger: >-
    Controlled activation for the TASK-STA-001A read-only
    canary age/flag proof, followed by configuration inspection
    and cleanup after completion or abort.
  input_fixture: >-
    Test-scoped max_age_seconds=60 sentinel override;
    NAT-EXIT-* clientOrderId prefix;
    FRC-EXIT-* clientOrderId prefix;
    production sentinel configuration baseline;
    and the parent TASK-STA-001A read-only proof context.
  expected_observable_result: >-
    The fixture exposes max_age_seconds=60 as a test-scoped
    sentinel override and makes both specified prefix values
    individually observable. Production configuration remains
    distinguishable from the test configuration. After cleanup,
    the test override is absent and production configuration
    is restored. No order or position modification occurs.
  verification_method: >-
    Capture the pre-activation production configuration.
    Activate the fixture and inspect the test-scoped
    max_age_seconds=60 override. Inspect both prefix entries
    against the source-defined NAT-EXIT-* and FRC-EXIT-* values.
    Compare test and production configuration observations.
    After the parent proof, deactivate the override, recapture
    configuration and verify production restoration. Inspect
    demo-fapi observations to establish that the fixture
    submitted no orders and modified no positions.
  evidence_destination: >-
    TASK-DEP-STA-001A execution evidence bundle attached to
    TASK-STA-001A, containing pre-activation production
    configuration, active test-scoped configuration,
    both prefix observations, fixture cleanup evidence,
    restored production configuration and non-mutation evidence.
  safety_constraints: >-
    Stratex-Server only. Demo-fapi context only. The fixture
    does not itself submit orders, close positions or alter
    position quantity. Do not invoke NAT-EXIT-* or FRC-EXIT-*
    execution through TASK-STA-001A. Enforcement belongs to
    STA-001B. Keep max_age_seconds=60 test-scoped; do not
    adopt it as a production max-hold. Preserve the production
    configuration and do not expose credentials.
  cleanup_procedure: >-
    Deactivate the test-scoped sentinel override, remove the
    test-only max_age_seconds=60 setting, verify that the
    production sentinel configuration has been restored,
    capture the final configuration, and confirm that cleanup
    has not submitted an order or modified a position.
    Attach the cleanup evidence to TASK-STA-001A.

# Filing conditions — references to the filed checklist.
filing_conditions:
  C1: >-
    The original verbatim fixture record is SOURCE_NOT_RECOVERABLE.
    This record is new work re-authored from verified Dec-4
    design sources under the approved plan.
  C2: >-
    Standard fields, identity/lineage, ownership, sizing,
    acceptance criteria, 13-key proof route, rollback,
    cleanup and five-key evidence contract are populated.
    assigned_worker remains empty until claimed.
  C3: >-
    The fixture uses the Dec-4 DEP-STA-001A definition:
    test-scoped sentinel overrides and NAT-EXIT-*/FRC-EXIT-*
    clientOrderId prefix configuration.
  C4: >-
    Fresh independent Law 8 gate review is required before
    pool admission. No gate pass is claimed.
  C5: >-
    No missing historical status or evidence is reconstructed.
    Historical lineage remains null under the coordinator
    dispositions.
  C6: >-
    max_age_seconds=60 is TEST-SCOPED only. This fixture
    does not introduce or approve production max-hold policy.
  C7: >-
    TASK-STA-001A is the required parent. This fixture must
    file WITH that parent and never independently.
  C8: >-
    Filing requires the named single filer, backup-first
    procedure, YAML validation, sections_index update
    and span-hash verification under the approved filing
    procedure.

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

End of TASK-DEP-STA-001A record.
