# TASK-DEP-FTA-001B — authored record (ChatGPT 6 lane, 2026-12-06)
Filed: 2026-12-06 (IST, main chat). Isolated canary round-trip helper, CONDITIONAL on FTA-001 Branch B; files WITH TASK-FTA-001. Status: DRAFT, claimable false — pending its Gemini gate.

# TASK-DEP-FTA-001B — authored 2026-12-06 from sfta1-a..sfta6-a.
# recreation_batch RECREATE-SURGE-2026-12-05 is used for these three
# records because they complete the FTA-001 pack family (the FTA-001
# surge record carries that batch); the FTA-003 pair used
# RECREATE-STAFTA-2026-12-05-PHASE-A, which is not used here.
# Isolated canary round-trip helper. CONDITIONAL on FTA-001 Branch B.
# Files WITH TASK-FTA-001, never independently claimable.
# Gate status: DRAFT — BLOCKED_SOURCE (see register)
# READY: NO
# Claimable: false
#
# Required carried-forward statement:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."
#
# Design sources: sfta2-a, sfta3-a, sfta4-a, sfta6-a.
# sfta2-a: DEP-FTA-001B 2h conditional. sfta3-a: DEP-FTA-001B
# isolated canary round-trip helper (2h, conditional); Branch B
# (pruned → UNRECONCILED printed, never ledger-substituted, canary
# round-trip then required). sfta4-a: if pruned, print UNRECONCILED
# for the smoke trade and run ONE fresh isolated canary round-trip
# to prove 1:1 reconciliation. sfta6-a: DEP-FTA-001B (2h
# conditional), ALL NINE RECORDS READY, no REVISE.
#
# BLOCKED_SOURCE REGISTER — TASK-DEP-FTA-001B
# BSR-001B-01: the exact canary instrument, size, side and venue
# parameters are not enumerated in the feed and remain
# BLOCKED_SOURCE; none are invented.
# BSR-001B-02: the exact executable command / API path for the
# canary helper beyond its definition is not enumerated in the
# feed and remains BLOCKED_SOURCE; no command is invented.
# BSR-001B-03: the exact canary trade identifiers and ledger
# linkage beyond the 1:1 reconciliation proof are not enumerated
# in the feed and remain BLOCKED_SOURCE.
#
# PROVENANCE STATEMENT:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."

task_id: TASK-DEP-FTA-001B
legacy_id: DEP-FTA-001B
title: Isolated Canary Round-Trip Helper
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - DEP-FTA-001B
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
  Binance demo prunes allOrders/userTrades/income history after
  7–30 days (and on resets), so the smoke trade's venue rows may
  already be pruned and its retroactive reconciliation may already
  be impossible (sfta4-a). In that Branch B case FTA-001 needs one
  fresh isolated canary round-trip to prove 1:1 reconciliation.

user_impact: >-
  Without a canary round-trip in Branch B, FTA-001 would have no
  proven 1:1 reconciliation when the smoke trade's venue rows are
  pruned, and the first report could not be counted.

desired_outcome: >-
  An isolated canary round-trip helper, used ONLY in FTA-001's
  Branch B (smoke trade's venue rows pruned), that runs ONE fresh
  isolated canary round-trip to prove 1:1 reconciliation.

original_claim: null

canonical_claim: >-
  In FTA-001 Branch B only, one fresh isolated canary round-trip
  proves 1:1 reconciliation between the venue records and the
  ledger for the canary trade.

scope_in:
  - Isolated canary round-trip, used only in FTA-001 Branch B.
  - One fresh canary round-trip proving 1:1 reconciliation.
  - Venue-to-ledger reconciliation evidence for the canary trade.
scope_out:
  - Use of the helper outside Branch B.
  - More than one canary round-trip under this helper in Branch B.
  - Use of the canary as a scorecard performance figure.
  - Independent filing or independent claimability of this DEP record.
  - Invented canary instrument, size, side or venue parameters.

expected_deliverables:
  - Isolated canary round-trip helper, available for FTA-001 Branch B.
  - One fresh isolated canary round-trip proving 1:1 reconciliation, when Branch B occurs.
  - Raw timestamped venue JSON for the canary round-trip.

# Sizing and execution
estimated_worker_hours: 2
size_band: S

sizing_rationale: >-
  2h, band S, conditional, as stated in sfta2-a, sfta3-a and
  sfta6-a for DEP-FTA-001B. Conditional on Branch B occurring:
  the helper is used only when the smoke trade's venue rows have
  been pruned. If Branch A applies, the helper is not used.

implementation_approach: >-
  In FTA-001 Branch B only — when the smoke trade's venue rows
  have been pruned and the smoke trade prints UNRECONCILED, never
  ledger-substituted — run ONE fresh isolated canary round-trip
  through this helper to prove 1:1 reconciliation between the
  venue records and the ledger for the canary trade. Do not use
  the helper outside Branch B and do not run more than one
  round-trip under it in Branch B. The exact canary instrument,
  size, side and venue parameters, the exact executable command
  and the exact canary identifiers remain BLOCKED_SOURCE as
  registered above; none are invented.

affected_files_or_services:
  - Stratex ensemble (decl_0044) on Stratex-Server
  - TASK-FTA-001 weekly venue-reconciled scorecard
  - Binance demo venue records for the canary round-trip
  - Trading ledger for the canary trade

test_fixtures:
  - >-
    The isolated canary round-trip helper itself, running one
    fresh isolated canary round-trip in FTA-001 Branch B.

resource_requirements:
  - Stratex-Server access.
  - Access to Binance demo venue records for the canary round-trip.
  - Access to the trading ledger for the canary trade.
  - Access to TASK-FTA-001 reconciliation for the 1:1 proof.

risk_level: CRITICAL

rollback_plan: >-
  If Branch B occurs and the canary round-trip does not prove 1:1
  reconciliation, stop and preserve the evidence: the smoke trade
  remains UNRECONCILED, never ledger-substituted, and the first
  report is not counted as reconciled. Do not use the helper
  outside Branch B. Do not run a second round-trip to replace a
  failed first one under this helper. This DEP record files with
  TASK-FTA-001 and is never independently claimable.

# Acceptance criteria
acceptance_criteria:
  - ac_id: TASK-DEP-FTA-001B-AC-01
    description: >-
      The helper is used only in FTA-001 Branch B, when the smoke
      trade's venue rows have been pruned.
    given: >-
      FTA-001's smoke-trade pre-check has recorded Branch B
      (venue rows pruned).
    when: >-
      The canary helper is invoked.
    then: >-
      It runs only in Branch B and only for the Branch B
      1:1 reconciliation proof.
    measurable_assertion: >-
      The pre-check records Branch B before the helper is used.
      No helper use is recorded in Branch A.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      The helper is used in Branch A, or used without a recorded
      Branch B pre-check. Record the failure and do not mark
      the record READY.
  - ac_id: TASK-DEP-FTA-001B-AC-02
    description: >-
      The helper runs ONE fresh isolated canary round-trip.
    given: >-
      Branch B has occurred.
    when: >-
      The helper runs.
    then: >-
      Exactly one fresh isolated canary round-trip is run.
    measurable_assertion: >-
      One canary round-trip is recorded, fresh and isolated.
      No second round-trip is recorded under this helper in
      Branch B.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Zero or more than one canary round-trip is run, or the
      round-trip is not fresh or not isolated. Record the
      failure and do not mark the record READY.
  - ac_id: TASK-DEP-FTA-001B-AC-03
    description: >-
      The canary round-trip proves 1:1 reconciliation between
      venue records and the ledger.
    given: >-
      One fresh isolated canary round-trip has been run.
    when: >-
      Its venue records and ledger record are reconciled.
    then: >-
      The reconciliation is 1:1 for the canary trade.
    measurable_assertion: >-
      The canary trade's venue records reconcile 1:1 to its
      ledger record. The evidence is raw timestamped venue JSON.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      The canary trade does not reconcile 1:1, or the evidence
      is not raw timestamped venue JSON. Record the failure
      and do not mark the record READY.
  - ac_id: TASK-DEP-FTA-001B-AC-04
    description: >-
      The helper files with TASK-FTA-001 and is never
      independently claimable; it is conditional on Branch B.
    given: >-
      TASK-FTA-001 is filed.
    when: >-
      This DEP record is filed.
    then: >-
      It files with TASK-FTA-001 in the same filing step, is
      never filed or made claimable independently, and is
      conditional on Branch B occurring.
    measurable_assertion: >-
      The filing record shows this DEP filed with TASK-FTA-001,
      not independently claimable, and conditional on Branch B.
    evidence_to_capture:
      - deploy_proof
      - independent_verdict
    failure_condition: >-
      This DEP record is filed or claimed independently of
      TASK-FTA-001, or is presented as unconditional. Record
      the failure and do not mark the record READY.

# Dependencies
dependencies:
  - id: TASK-FTA-001
    owning_lane: STRATEX
    service_resource: >-
      Weekly venue-reconciled scorecard and its Branch A / Branch
      B pre-check, through which the canary proof is used.
    required_state: FILED_AND_AVAILABLE
    exact_prerequisite: >-
      TASK-FTA-001 must be filed and available, and its
      smoke-trade pre-check must have recorded Branch B. The
      helper has no purpose outside that Branch B case.
    independence: >-
      The helper is a DEP companion and does not independently
      implement the scorecard or the reconciler.

dependency_status: >-
  TASK-DEP-FTA-001B must be filed WITH TASK-FTA-001 in the same
  filing step and must never be filed or made claimable
  independently. It is CONDITIONAL on Branch B occurring: it is
  used only when the smoke trade's venue rows have been pruned.
  Its dependency is TASK-FTA-001.

# Live-proof route: all 13 TASK-STANDARD-v1 keys.
live_proof_route:
  proof_route_id: TASK-DEP-FTA-001B
  proof_mode: SANDBOX_LIVE
  target_server: Stratex-Server
  target_service: >-
    Isolated canary round-trip helper for the Stratex ensemble
    (decl_0044) scorecard reconciliation in Branch B.
  target_environment: >-
    Stratex-Server live-service runtime with the Binance demo
    environment. The route must not use real-money execution.
  entrypoint: >-
    Canary round-trip helper entrypoint for TASK-DEP-FTA-001B.
    The exact executable command or API path is BLOCKED_SOURCE;
    it is not enumerated in sfta1-a..sfta6-a.
  trigger: >-
    FTA-001 Branch B: the smoke-trade pre-check records that the
    smoke trade's venue rows have been pruned.
  input_fixture: >-
    One fresh isolated canary trade, run as a round-trip through
    the helper in Branch B.
  expected_observable_result: >-
    One fresh isolated canary round-trip proving 1:1
    reconciliation between venue records and the ledger for the
    canary trade.
  verification_method: >-
    Record Branch B from the FTA-001 pre-check, run exactly one
    fresh isolated canary round-trip, and reconcile its venue
    records 1:1 to its ledger record using raw timestamped venue
    JSON.
  evidence_destination: >-
    TASK-DEP-FTA-001B execution evidence bundle containing the
    Branch B pre-check evidence and the canary round-trip 1:1
    reconciliation evidence.
  safety_constraints: >-
    Stratex-Server and Binance demo only. Branch B only. Exactly
    one fresh isolated round-trip. No canary parameter invented.
    This DEP record is never independently claimable.
  cleanup_procedure: >-
    The post-round-trip teardown procedure is BLOCKED_SOURCE
    where the feed supplies no substance; no teardown mechanism
    is invented. If the round-trip does not prove 1:1
    reconciliation, preserve the evidence and keep the smoke
    trade UNRECONCILED.

# Filing conditions — references to the filed checklist.
filing_conditions:
  C1: >-
    The original DEP-FTA-001B YAML is SOURCE_NOT_RECOVERABLE.
    This record is new work authored from the Dec-4 design
    sources, not a recovered original.
  C2: >-
    TASK-STANDARD-v1 fields, lineage, ownership, sizing,
    acceptance criteria, 13-key live-proof route, rollback
    and five-key evidence contract are represented. Historical
    source state and evidence remain null under coordinator
    dispositions.
  C3: >-
    Uses the canary round-trip helper definition from sfta3-a
    and sfta4-a: one fresh isolated round-trip, Branch B only,
    1:1 reconciliation proof.
  C4: >-
    Independent Law 8/gate review is required before pool
    admission. Gemini 2 gate (sfta6-a) found all nine FTA
    records READY with no REVISE, but remaining BLOCKED_SOURCE
    items in this record still require resolution before filing.
  C5: >-
    Source gaps are explicitly registered. Canary instrument,
    size, side and venue parameters, exact command and canary
    identifiers remain BLOCKED_SOURCE.
  C6: >-
    No unsupported numeric thresholds, time intervals or
    credential values have been invented.
  C7: >-
    TASK-DEP-FTA-001B (2h, conditional) files WITH TASK-FTA-001
    and is never independently claimable. Dependency:
    TASK-FTA-001. Conditional on Branch B.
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

End of TASK-DEP-FTA-001B record.
