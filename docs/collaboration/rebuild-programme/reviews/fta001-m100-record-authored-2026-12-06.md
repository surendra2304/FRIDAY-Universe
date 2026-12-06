# TASK-FTA-001-M100 — authored record (ChatGPT 6 lane, 2026-12-06)
Filed: 2026-12-06 (IST, main chat). The 100-trade comparison milestone split out of TASK-FTA-001 per the Dec-4 sfta feed. Status: DRAFT, claimable false — pending its Gemini gate before any insertion into UNIVERSAL_TASKS.yaml.

# TASK-FTA-001-M100 — authored 2026-12-06 from sfta1-a..sfta6-a.
# recreation_batch RECREATE-SURGE-2026-12-05 is used for these three
# records because they complete the FTA-001 pack family (the FTA-001
# surge record carries that batch); the FTA-003 pair used
# RECREATE-STAFTA-2026-12-05-PHASE-A, which is not used here.
# 100-trade comparison milestone split OUT of FTA-001.
# Gate status: DRAFT — BLOCKED_SOURCE (see register)
# READY: NO
# Claimable: false
#
# Required carried-forward statement:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."
#
# Design sources: sfta2-a, sfta3-a, sfta4-a, sfta5-a, sfta6-a.
# sfta2-a: FTA-001-M100 2h milestone; activates only at 100 unique
# fully-closed venue-reconciled trades per version + config hash;
# below = INSUFFICIENT_SAMPLE. sfta3-a: FTA-001 closes WITHOUT the
# 100-trade comparison (moved to this milestone); live report prints
# INSUFFICIENT_SAMPLE below 100. sfta4-a: split the 100-trade
# comparison into a separate milestone (or prove the comparison logic
# on a frozen 100-trade fixture while live asserts
# INSUFFICIENT_SAMPLE). sfta5-a: FTA-001-M100 split approved.
# sfta6-a: ALL NINE RECORDS READY, no REVISE — FTA-001-M100 (2h).
# The frozen backtest reference pinned by hash: the hash VALUE is a
# retrieval item, BLOCKED_SOURCE (sfta2-a ensemble version + config
# manifest = BLOCKED_SOURCE retrieval).
#
# BLOCKED_SOURCE REGISTER — TASK-FTA-001-M100
# BSR-M100-01: the frozen backtest reference hash VALUE is
# BLOCKED_SOURCE retrieval; no hash is invented.
# BSR-M100-02: the ensemble version + config manifest and config
# hash are BLOCKED_SOURCE retrieval (sfta2-a); no version, config
# or hash is invented.
# BSR-M100-03: the exact comparison metrics, tolerances and verdict
# criteria for live versus BACKTEST_REFERENCE are not enumerated
# in sfta1-a..sfta6-a and remain BLOCKED_SOURCE; none are invented.
# BSR-M100-04: the exact executable entrypoint / command for running
# the comparison is not enumerated in the feed and remains
# BLOCKED_SOURCE; no command is invented.
# BSR-M100-05: the exact 100-trade accumulation store / query is
# not enumerated in the feed and remains BLOCKED_SOURCE.
#
# PROVENANCE STATEMENT:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."

task_id: TASK-FTA-001-M100
legacy_id: FTA-001-M100
title: 100-Trade Comparison Milestone (Ensemble Forward Test)
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - FTA-001-M100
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
task_type: milestone
priority: P0
author: ChatGPT 6
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  FTA-001 must not end at a 100-trade comparison: ending the route
  at 'after 100 trades compare to backtest' makes FTA-001
  uncloseable at deployment (sfta4-a). The 100-trade comparison is
  therefore split out as a separate milestone that activates only
  when 100 unique fully-closed venue-reconciled trades of one
  unchanged version and config hash have accumulated.

user_impact: >-
  If the comparison ran below 100 trades, or across a version or
  config change, or against an unpinned backtest reference, its
  result could not be trusted as a comparison of one unchanged
  forward record against one frozen reference.

desired_outcome: >-
  A milestone that activates only when FTA-001 has accumulated 100
  unique fully-closed venue-reconciled trades of ONE unchanged
  version + config hash. Below that it reports INSUFFICIENT_SAMPLE
  and does not run the comparison. When active, it performs the
  comparison of the live forward record against the
  BACKTEST_REFERENCE (the frozen backtest reference pinned by
  hash). The comparison itself is not performed in FTA-001.

original_claim: null

canonical_claim: >-
  The 100-trade comparison runs only when 100 unique fully-closed
  venue-reconciled trades of one unchanged version and config hash
  have accumulated; below that the milestone reports
  INSUFFICIENT_SAMPLE and does not run the comparison; when active
  it compares the live forward record against the frozen
  BACKTEST_REFERENCE pinned by hash.

scope_in:
  - Activation gate: 100 unique fully-closed venue-reconciled trades of one unchanged version + config hash.
  - INSUFFICIENT_SAMPLE reporting below 100, with no comparison run.
  - Comparison of the live forward record against BACKTEST_REFERENCE when active.
  - Frozen backtest reference pinned by hash.
scope_out:
  - Running the comparison below 100 trades.
  - Running the comparison across a version or config change.
  - Performing the comparison inside FTA-001.
  - Asserting a backtest reference hash value; the hash value is BLOCKED_SOURCE retrieval.
  - Inventing comparison metrics, tolerances or verdict criteria.

expected_deliverables:
  - Activation-gate evidence: count of unique fully-closed venue-reconciled trades for the current version + config hash.
  - INSUFFICIENT_SAMPLE report below 100, with no comparison run.
  - Comparison result against BACKTEST_REFERENCE, when active.
  - Evidence that the backtest reference used was the frozen reference pinned by hash.

# Sizing and execution
estimated_worker_hours: 2
size_band: S

sizing_rationale: >-
  2h, band S, as stated in sfta2-a and sfta6-a for FTA-001-M100.
  The milestone is the comparison only; FTA-001 (5h) carries the
  scorecard, pre-check, canary and negative-fixture work.

implementation_approach: >-
  Count unique fully-closed venue-reconciled trades accumulated
  by FTA-001 for one unchanged version + config hash. Below 100,
  report INSUFFICIENT_SAMPLE and do not run the comparison.
  At 100, activate and perform the comparison of the live forward
  record against the BACKTEST_REFERENCE, the frozen backtest
  reference pinned by hash. The hash value, the ensemble version +
  config manifest, the exact comparison metrics, tolerances and
  verdict criteria, and the executable entrypoint remain
  BLOCKED_SOURCE as registered above; none are invented.

affected_files_or_services:
  - Stratex ensemble (decl_0044) on Stratex-Server
  - TASK-FTA-001 weekly venue-reconciled scorecard
  - Frozen backtest reference (BACKTEST_REFERENCE)
  - 100-trade accumulation count for the current version + config hash

test_fixtures:
  - >-
    The 100 unique fully-closed venue-reconciled trades
    accumulated by FTA-001 for one unchanged version + config hash.
  - >-
    Frozen backtest reference pinned by hash; hash value
    BLOCKED_SOURCE retrieval.

resource_requirements:
  - Stratex-Server access.
  - Access to TASK-FTA-001 venue-reconciled trade records.
  - Access to the frozen backtest reference (hash value BLOCKED_SOURCE retrieval).
  - Access to the ensemble version + config manifest (BLOCKED_SOURCE retrieval).

risk_level: CRITICAL

rollback_plan: >-
  If the trade count is below 100, if the version or config has
  changed, or if the backtest reference hash cannot be verified,
  do not run the comparison: report INSUFFICIENT_SAMPLE and
  preserve the evidence. Do not run the comparison in FTA-001.
  Do not carry a comparison across a version/config change; a
  change starts a new epoch and a new accumulation.

# Acceptance criteria
acceptance_criteria:
  - ac_id: TASK-FTA-001-M100-AC-01
    description: >-
      Activation gate: the milestone activates only at 100 unique
      fully-closed venue-reconciled trades of one unchanged version
      + config hash.
    given: >-
      FTA-001 has accumulated venue-reconciled trades for the
      current version + config hash.
    when: >-
      The accumulated count of unique fully-closed
      venue-reconciled trades is checked.
    then: >-
      The milestone activates only when the count reaches 100
      for one unchanged version + config hash.
    measurable_assertion: >-
      The count is of unique fully-closed venue-reconciled trades
      only, for one unchanged version + config hash. Activation
      occurs at 100, not below.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      The milestone activates below 100, counts non-unique,
      non-closed or non-venue-reconciled trades, or activates
      across a version/config change. Record the failure and do
      not mark the record READY.
  - ac_id: TASK-FTA-001-M100-AC-02
    description: >-
      Below 100 trades the milestone reports INSUFFICIENT_SAMPLE
      and does not run the comparison.
    given: >-
      Fewer than 100 unique fully-closed venue-reconciled trades
      have accumulated for the current version + config hash.
    when: >-
      The milestone is checked.
    then: >-
      It reports INSUFFICIENT_SAMPLE and does not run the
      comparison.
    measurable_assertion: >-
      The report prints INSUFFICIENT_SAMPLE below 100 and no
      comparison result is produced.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      A comparison result is produced below 100, or
      INSUFFICIENT_SAMPLE is not reported. Record the failure
      and do not mark the record READY.
  - ac_id: TASK-FTA-001-M100-AC-03
    description: >-
      When active, the milestone compares the live forward record
      against the BACKTEST_REFERENCE, the frozen backtest
      reference pinned by hash.
    given: >-
      100 unique fully-closed venue-reconciled trades of one
      unchanged version + config hash have accumulated.
    when: >-
      The comparison is run.
    then: >-
      The live forward record is compared against the frozen
      BACKTEST_REFERENCE pinned by hash.
    measurable_assertion: >-
      The comparison uses the live forward record for the
      accumulated 100 trades and the frozen BACKTEST_REFERENCE.
      The reference hash is recorded as the pinned hash; its
      value is BLOCKED_SOURCE retrieval and is not invented.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      The comparison uses a different backtest reference, an
      unpinned reference, or a live record other than the
      accumulated 100 trades. Record the failure and do not
      mark the record READY.
  - ac_id: TASK-FTA-001-M100-AC-04
    description: >-
      Epoch discipline: a version/config change starts a new epoch
      and a new accumulation; no comparison is carried across it.
    given: >-
      A version or config change has occurred.
    when: >-
      The milestone is checked after the change.
    then: >-
      A new epoch starts, accumulation restarts, and no
      comparison from the previous epoch is carried across.
    measurable_assertion: >-
      Trades from before the change are not counted toward the
      new epoch's 100, and no comparison result from the
      previous epoch is presented as the new epoch's result.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Pre-change trades are counted in the new epoch, or a
      pre-change comparison is carried across. Record the
      failure and do not mark the record READY.

# Dependencies
dependencies:
  - id: TASK-FTA-001
    owning_lane: STRATEX
    service_resource: >-
      Weekly venue-reconciled scorecard and its accumulated
      fully-closed venue-reconciled trades.
    required_state: HARD_DEPENDENCY
    exact_prerequisite: >-
      TASK-FTA-001 must be filed and available, and must have
      accumulated the trades counted by the activation gate.
      This milestone does not perform FTA-001's scorecard work.
    independence: >-
      Separate milestone deliverable; FTA-001 does not perform
      the 100-trade comparison.

dependency_status: >-
  TASK-FTA-001 is a HARD dependency of TASK-FTA-001-M100. The
  milestone activates only on FTA-001's accumulated 100 unique
  fully-closed venue-reconciled trades of one unchanged version +
  config hash. It files as the FTA-001 pack family milestone and
  does not run inside FTA-001.

# Live-proof route: all 13 TASK-STANDARD-v1 keys.
live_proof_route:
  proof_route_id: TASK-FTA-001-M100
  proof_mode: SANDBOX_LIVE
  target_server: Stratex-Server
  target_service: >-
    100-trade comparison milestone for the Stratex ensemble
    (decl_0044) forward record against BACKTEST_REFERENCE.
  target_environment: >-
    Stratex-Server live-service runtime with the Binance demo
    environment. The route must not use real-money execution.
  entrypoint: >-
    Stratex-Server comparison entrypoint for TASK-FTA-001-M100.
    The exact executable command or API path is BLOCKED_SOURCE;
    it is not enumerated in sfta1-a..sfta6-a.
  trigger: >-
    Activation when FTA-001 has accumulated 100 unique
    fully-closed venue-reconciled trades of one unchanged version
    + config hash; below that, INSUFFICIENT_SAMPLE with no
    comparison.
  input_fixture: >-
    The 100 unique fully-closed venue-reconciled trades for one
    unchanged version + config hash, and the frozen backtest
    reference pinned by hash (hash value BLOCKED_SOURCE retrieval).
  expected_observable_result: >-
    Below 100, INSUFFICIENT_SAMPLE and no comparison result.
    At 100, a comparison of the live forward record against the
    frozen BACKTEST_REFERENCE.
  verification_method: >-
    Count unique fully-closed venue-reconciled trades for one
    unchanged version + config hash; verify INSUFFICIENT_SAMPLE
    below 100 with no comparison; when active, verify the
    comparison used the live forward record and the frozen
    BACKTEST_REFERENCE pinned by hash, and verify epoch
    discipline after any version/config change.
  evidence_destination: >-
    TASK-FTA-001-M100 execution evidence bundle containing the
    activation-gate count, the INSUFFICIENT_SAMPLE report where
    applicable, and the comparison result with the pinned
    reference when active.
  safety_constraints: >-
    Stratex-Server and Binance demo only. No comparison below
    100 trades. No comparison across a version/config change.
    No comparison inside FTA-001. No invented hash, metric,
    tolerance or verdict criterion.
  cleanup_procedure: >-
    The post-comparison teardown procedure is BLOCKED_SOURCE
    where the feed supplies no substance; no teardown mechanism
    is invented. If the gate, hash or epoch check fails, preserve
    the evidence and do not run the comparison.

# Filing conditions — references to the filed checklist.
filing_conditions:
  C1: >-
    The original FTA-001-M100 YAML is SOURCE_NOT_RECOVERABLE.
    This record is new work authored from the Dec-4 design
    sources, not a recovered original.
  C2: >-
    TASK-STANDARD-v1 fields, lineage, ownership, sizing,
    acceptance criteria, 13-key live-proof route, rollback
    and five-key evidence contract are represented. Historical
    source state and evidence remain null under coordinator
    dispositions.
  C3: >-
    The 100-trade comparison is split out of FTA-001 into this
    milestone, per sfta2-a, sfta3-a and sfta4-a.
  C4: >-
    Independent Law 8/gate review is required before pool
    admission. Gemini 2 gate (sfta6-a) found all nine FTA
    records READY with no REVISE, but remaining BLOCKED_SOURCE
    items in this record still require resolution before filing.
  C5: >-
    Source gaps are explicitly registered. Frozen backtest
    reference hash value, version + config manifest, comparison
    metrics / tolerances / verdict criteria, entrypoint and
    accumulation store remain BLOCKED_SOURCE.
  C6: >-
    No unsupported numeric thresholds, time intervals or
    credential values have been invented. The 100-trade
    activation threshold is retained as supplied.
  C7: >-
    TASK-FTA-001 is a HARD dependency. This milestone files
    with the FTA-001 pack family and does not run inside FTA-001.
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

End of TASK-FTA-001-M100 record.
