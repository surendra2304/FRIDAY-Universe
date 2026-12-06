# TASK-DEP-FTA-001A — authored record (ChatGPT 6 lane, 2026-12-06)
Filed: 2026-12-06 (IST, main chat). Negative unreconciled ledger fixture; files WITH TASK-FTA-001, never independently claimable. Status: DRAFT, claimable false — pending its Gemini gate.

# TASK-DEP-FTA-001A — authored 2026-12-06 from sfta1-a..sfta6-a.
# recreation_batch RECREATE-SURGE-2026-12-05 is used for these three
# records because they complete the FTA-001 pack family (the FTA-001
# surge record carries that batch); the FTA-003 pair used
# RECREATE-STAFTA-2026-12-05-PHASE-A, which is not used here.
# Negative unreconciled ledger fixture. Files WITH TASK-FTA-001,
# never independently claimable.
# Gate status: DRAFT — BLOCKED_SOURCE (see register)
# READY: NO
# Claimable: false
#
# Required carried-forward statement:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."
#
# Design sources: sfta2-a, sfta3-a, sfta4-a, sfta6-a.
# sfta2-a: DEP-FTA-001A 1h; DEP-FTA-001A prints UNRECONCILED on every
# field. sfta3-a: DEP-FTA-001A negative unreconciled ledger fixture +
# isolated --append-test-fixture flag; negative fixture must print
# UNRECONCILED on every field. sfta4-a: add a negative fixture
# (ledger row with a mismatched/missing orderId) that must print
# UNRECONCILED. sfta6-a: DEP-FTA-001A (1h), ALL NINE RECORDS READY,
# no REVISE.
#
# BLOCKED_SOURCE REGISTER — TASK-DEP-FTA-001A
# BSR-001A-01: the exact ledger-row schema and the exact
# mismatched/missing orderId value used in the fixture are not
# enumerated in the feed and remain BLOCKED_SOURCE; no value is
# invented. The fixture is defined by its property: a ledger row
# with a mismatched or missing orderId.
# BSR-001A-02: the exact executable command / API path for the
# isolated --append-test-fixture flag beyond the flag name itself
# is not enumerated in the feed and remains BLOCKED_SOURCE.
# BSR-001A-03: the exact injection target / store is not
# enumerated in the feed and remains BLOCKED_SOURCE.
#
# PROVENANCE STATEMENT:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."

task_id: TASK-DEP-FTA-001A
legacy_id: DEP-FTA-001A
title: Negative Unreconciled Ledger Fixture
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - DEP-FTA-001A
source_record_url: "https://chatgpt.com/c/6b1268f7-fdc0-83ee-88c9-0348b04ef7b8"

source_board_state: null
original_status: null
original_evidence_summary: null

recreation_batch: RECREATE-SURGE-2026-12-05
record_disposition: ACTIVE_RECREATE
duplicate_of: null
supersedes: null
created_at: "2026-12-06"
schema_version: "1.0"

# Ownership
lane: STRATEX
affected_agents:
  - STRATEX
component: Ensemble forward-test scorecard (decl_0044)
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
  A clean-trade-only reconciliation never proves the UNRECONCILED
  fallback prints instead of silently using ledger math (sfta4-a).
  FTA-001 therefore needs a deliberately unreconcilable case: a
  ledger row with a mismatched or missing orderId.

user_impact: >-
  Without a negative fixture, the scorecard could silently
  substitute ledger math for an unreconcilable row and the
  UNRECONCILED fallback would remain unproven.

desired_outcome: >-
  A negative unreconciled ledger fixture, injected through an
  isolated --append-test-fixture flag, which the FTA-001
  reconciliation must print as UNRECONCILED on EVERY field.

original_claim: null

canonical_claim: >-
  A ledger row with a mismatched or missing orderId, injected
  through the isolated --append-test-fixture flag, must print
  UNRECONCILED on every field when reconciled through FTA-001.

scope_in:
  - Negative unreconciled ledger fixture: a ledger row with a mismatched or missing orderId.
  - Injection through the isolated --append-test-fixture flag.
  - UNRECONCILED on every field when reconciled through FTA-001.
scope_out:
  - Any ledger-derived value substituted for the fixture.
  - Use of the fixture as a scorecard figure.
  - Independent filing or independent claimability of this DEP record.
  - Any other fixture content beyond the mismatched/missing orderId property.

expected_deliverables:
  - Negative unreconciled ledger fixture, injectable through the isolated --append-test-fixture flag.
  - Evidence that the fixture prints UNRECONCILED on every field through FTA-001.
  - Evidence that no ledger math is silently substituted for the fixture.

# Sizing and execution
estimated_worker_hours: 2
size_band: S

sizing_rationale: >-
  [SUPERSEDED — see the band correction below] 1h, band S, as stated in sfta2-a and sfta6-a for DEP-FTA-001A.
  The fixture is a single deliberately unreconcilable ledger row
  with its isolated injection flag.
  Band correction 2026-12-06 (Gemini gate REVISE): 2h is the band S floor — fixture definition and construction, isolated injection via the test-fixture flag, one full FTA-001 reconciliation run against the fixture, and capture of the UNRECONCILED-on-every-field evidence cannot credibly fit in 1h; the Dec-4 design feed's 1h was the pack estimate and the standard's floor governs.

implementation_approach: >-
  Supply a ledger row with a mismatched or missing orderId as the
  negative fixture. Inject it through the isolated
  --append-test-fixture flag, so the injection is isolated from
  live scorecard data. Reconcile it through FTA-001: it must print
  UNRECONCILED on every field. The exact ledger-row schema, the
  exact mismatched/missing orderId value, the exact command beyond
  the flag name, and the exact injection target remain
  BLOCKED_SOURCE as registered above; none are invented.

affected_files_or_services:
  - Stratex ensemble (decl_0044) on Stratex-Server
  - TASK-FTA-001 weekly venue-reconciled scorecard
  - Ledger row used as the negative fixture

test_fixtures:
  - >-
    The negative unreconciled ledger fixture itself: a ledger row
    with a mismatched or missing orderId, injected through the
    isolated --append-test-fixture flag.

resource_requirements:
  - Stratex-Server access.
  - Access to the isolated --append-test-fixture flag.
  - Access to TASK-FTA-001 reconciliation for the fixture check.

risk_level: CRITICAL

rollback_plan: >-
  If the fixture prints any ledger-derived value instead of
  UNRECONCILED, or if the injection is not isolated, stop and
  preserve the evidence: do not count the fixture as a scorecard
  figure and do not present the FTA-001 UNRECONCILED fallback as
  proven. This DEP record files with TASK-FTA-001 and is never
  independently claimable.

# Acceptance criteria
acceptance_criteria:
  - ac_id: TASK-DEP-FTA-001A-AC-01
    description: >-
      The fixture is a ledger row with a mismatched or missing
      orderId, injected through the isolated --append-test-fixture
      flag.
    given: >-
      The negative fixture is prepared as a ledger row with a
      mismatched or missing orderId.
    when: >-
      It is injected through the isolated --append-test-fixture
      flag.
    then: >-
      The injection is isolated from live scorecard data and the
      fixture is available for reconciliation through FTA-001.
    measurable_assertion: >-
      The injected row carries a mismatched or missing orderId.
      The injection used the isolated --append-test-fixture flag.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      The row carries a matching orderId, or the injection was
      not through the isolated flag. Record the failure and do
      not mark the record READY.
  - ac_id: TASK-DEP-FTA-001A-AC-02
    description: >-
      The fixture prints UNRECONCILED on every field when
      reconciled through FTA-001.
    given: >-
      The negative fixture has been injected through the isolated
      flag.
    when: >-
      FTA-001 reconciles the fixture.
    then: >-
      Every field of the fixture prints UNRECONCILED.
    measurable_assertion: >-
      DEP-FTA-001A prints UNRECONCILED on every field. No field
      prints a ledger-derived value.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Any field prints a ledger-derived value instead of
      UNRECONCILED. Record the failure and do not mark the
      record READY.
  - ac_id: TASK-DEP-FTA-001A-AC-03
    description: >-
      No ledger math is silently substituted for the fixture.
    given: >-
      The negative fixture has been reconciled through FTA-001.
    when: >-
      The scorecard evidence for the fixture is inspected.
    then: >-
      The evidence shows UNRECONCILED on every field, with
      raw timestamped venue JSON and field-level labels where
      applicable, and no silent ledger substitution.
    measurable_assertion: >-
      The fixture evidence contains UNRECONCILED on every field
      and no ledger-derived figure for the fixture.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Ledger math is silently substituted for any fixture field.
      Record the failure and do not mark the record READY.
  - ac_id: TASK-DEP-FTA-001A-AC-04
    description: >-
      The fixture files with TASK-FTA-001 and is never
      independently claimable.
    given: >-
      TASK-FTA-001 is filed.
    when: >-
      This DEP record is filed.
    then: >-
      It files with TASK-FTA-001 in the same filing step and is
      never filed or made claimable independently.
    measurable_assertion: >-
      The filing record shows this DEP filed with TASK-FTA-001
      and not independently claimable.
    evidence_to_capture:
      - deploy_proof
      - independent_verdict
    failure_condition: >-
      This DEP record is filed or claimed independently of
      TASK-FTA-001. Record the failure and do not mark the
      record READY.

# Dependencies
dependencies:
  - id: TASK-FTA-001
    owning_lane: STRATEX
    service_resource: >-
      Weekly venue-reconciled scorecard reconciliation through
      which the negative fixture is checked.
    required_state: FILED_AND_AVAILABLE
    exact_prerequisite: >-
      TASK-FTA-001 must be filed and available; the fixture is
      checked through its reconciliation and has no purpose
      without it.
    independence: >-
      The fixture is a DEP companion and does not independently
      implement the scorecard or the reconciler.

dependency_status: >-
  TASK-DEP-FTA-001A must be filed WITH TASK-FTA-001 in the same
  filing step and must never be filed or made claimable
  independently. It supplies the negative unreconciled ledger
  fixture for the parent route. Its dependency is TASK-FTA-001.

# Live-proof route: all 13 TASK-STANDARD-v1 keys.
live_proof_route:
  proof_route_id: TASK-DEP-FTA-001A
  proof_mode: SANDBOX_LIVE
  target_server: Stratex-Server
  target_service: >-
    Negative unreconciled ledger fixture for the Stratex ensemble
    (decl_0044) scorecard reconciliation.
  target_environment: >-
    Stratex-Server live-service runtime with the Binance demo
    environment. The route must not use real-money execution.
  entrypoint: >-
    Isolated --append-test-fixture flag for TASK-DEP-FTA-001A.
    The exact executable command or API path beyond the flag name
    is BLOCKED_SOURCE; it is not enumerated in sfta1-a..sfta6-a.
  trigger: >-
    Injection of the negative fixture through the isolated
    --append-test-fixture flag, followed by reconciliation
    through TASK-FTA-001.
  input_fixture: >-
    A ledger row with a mismatched or missing orderId.
  expected_observable_result: >-
    The fixture prints UNRECONCILED on every field through
    FTA-001, with no ledger math silently substituted.
  verification_method: >-
    Inject the fixture through the isolated flag, reconcile it
    through TASK-FTA-001, and verify UNRECONCILED on every field
    and no ledger-derived value for the fixture.
  evidence_destination: >-
    TASK-DEP-FTA-001A execution evidence bundle containing the
    injection evidence and the UNRECONCILED-on-every-field
    evidence through TASK-FTA-001.
  safety_constraints: >-
    Stratex-Server and Binance demo only. Injection must be
    isolated. No ledger-derived value substituted for the
    fixture. This DEP record is never independently claimable.
  cleanup_procedure: >-
    The post-fixture teardown procedure is BLOCKED_SOURCE where
    the feed supplies no substance; no teardown mechanism is
    invented. If the fixture does not print UNRECONCILED on
    every field, preserve the evidence and do not present the
    FTA-001 fallback as proven.

# Filing conditions — references to the filed checklist.
filing_conditions:
  C1: >-
    The original DEP-FTA-001A YAML is SOURCE_NOT_RECOVERABLE.
    This record is new work authored from the Dec-4 design
    sources, not a recovered original.
  C2: >-
    TASK-STANDARD-v1 fields, lineage, ownership, sizing,
    acceptance criteria, 13-key live-proof route, rollback
    and five-key evidence contract are represented. Historical
    source state and evidence remain null under coordinator
    dispositions.
  C3: >-
    Uses the negative-fixture definition from sfta3-a and
    sfta4-a: a ledger row with a mismatched or missing orderId,
    isolated --append-test-fixture flag, UNRECONCILED on every
    field.
  C4: >-
    Independent Law 8/gate review is required before pool
    admission. Gemini 2 gate (sfta6-a) found all nine FTA
    records READY with no REVISE, but remaining BLOCKED_SOURCE
    items in this record still require resolution before filing.
  C5: >-
    Source gaps are explicitly registered. Ledger-row schema,
    exact orderId value, exact command beyond the flag name and
    injection target remain BLOCKED_SOURCE.
  C6: >-
    No unsupported numeric thresholds, time intervals or
    credential values have been invented.
  C7: >-
    TASK-DEP-FTA-001A files WITH TASK-FTA-001 and is never
    independently claimable. Dependency: TASK-FTA-001.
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

End of TASK-DEP-FTA-001A record.
