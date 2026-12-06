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
#
# SOURCE VERIFICATION SHEET
# Source 1:
#   ID: SRC-STA-ROUTES-2026-12-04
#   File: gemini-sta-amended-proof-routes-2026-12-04.md
#   SHA-256: ed0e41af57c0b2fdc2f89ed90751f353e4a1b52a2428afa633588eae94d856d8
#   Location: DEP-STA-002A fixture definition.
#   Verification: SUPPLIED.
#
# Source 2:
#   ID: SRC-STA-FINAL-ROUTES-2026-12-04
#   File: gemini-vyr-gate-route-audit-and-sta-fta-amendments-2026-12-04.md
#   SHA-256: a73834eb7ab67ada4c759e84ee073d8ee4656f02b11b5a126b20da0900e4d517
#   Location: Final STA amended routes and report-trigger requirements.
#   Verification: SUPPLIED.
#
# Source 3:
#   ID: SRC-STA-STANDALONE-2026-12-04
#   File: chatgpt-sta-records-2026-12-04.md
#   SHA-256: d8346b8be35fe08e3112d7dd9fa0188446da9771f19e95f62fddf35dc12f58b0
#   Location: STA-002 record and companion fixture definitions.
#   Verification: SUPPLIED AS DESIGN SUBSTANCE.
#
# Source 4:
#   ID: SRC-STA-INVENTORY-2026-12-05
#   File: sta-fta-source-inventory-verification-2026-12-05.md
#   SHA-256: 5c30959997fc956232d0b220dacec7544955400124b960d0c7ab07ca5c85f5e7
#   Location: §1.5, DEP-STA-002A identity and 4h sizing.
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
#   Checklist ID: DEP-STA-002A — MATCH.
#   Checklist title/fixture: test-scoped liveness thresholds 2m/5m and
#     on-demand trailing-24h report trigger — MATCH.
#   Checklist sizing: 4h, M — MATCH.
#   Standard task_class live_service — valid.
#   Standard target_host Stratex-Server — valid enum member and expected value.
#   Standard scoreboard_tier P0_SCOREBOARD — valid tier and expected value.
#
# LINEAGE DECISIONS
#   source_board_state: null under coordinator disposition D-STA-002-02.
#   original_status: null under coordinator disposition D-STA-002-04.
#   original_evidence_summary: null under coordinator disposition D-STA-002-04.
#   recreation_batch: coordinator-assigned D-STA-002-03.
#   worker_queue: coordinator-assigned D-STA-002-05.
#
# BLOCKED_SOURCE REVIEW
#   The design fixture definition supplies the test thresholds and report
#   trigger. The STA-002 parent supplies their intended use. Three ACs can
#   be derived without inventing numerical thresholds.
#   The unavailable original board state and evidence summary remain null
#   under explicit coordinator disposition; they are not reconstructed.
#   No unresolved design-source gap is asserted for this fixture.
#
# PROVENANCE STATEMENT:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."

task_id: TASK-DEP-STA-002A
legacy_id: DEP-STA-002A
title: Test-Scoped Liveness Thresholds and Trailing-24h Report Trigger
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - DEP-STA-002A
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
component: Stratex trading-liveness test configuration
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
  TASK-STA-002 requires a controlled demonstration of its no-order
  warning and critical alert thresholds and an on-demand trailing-24-hour
  report. The parent proof needs a test-scoped configuration fixture
  that makes the warning and critical events observable at two minutes
  and five minutes respectively, and provides the on-demand report
  trigger without treating these test values as production policy.

user_impact: >-
  Without an isolated and reproducible fixture, the parent liveness proof
  cannot reliably demonstrate the no-order alert sequence or invoke its
  trailing-24-hour reporting path. Confusing test thresholds with
  production settings would also create a configuration-safety risk.

desired_outcome: >-
  Provide a Stratex-Server test-scoped fixture that exposes warning and
  critical no-order thresholds of 2 minutes and 5 minutes respectively
  and an on-demand trailing-24-hour report trigger for TASK-STA-002,
  while keeping the fixture distinct from production policy and
  permitting its removal after the parent proof.

original_claim: >-
  Dec-4 fixture design description: test-scoped liveness thresholds
  2m/5m plus an on-demand trailing-24h report trigger.

canonical_claim: >-
  When TASK-STA-002 invokes its test-scoped liveness fixture on
  Stratex-Server, the fixture must make the 2-minute warning threshold,
  the 5-minute critical threshold and the on-demand trailing-24-hour
  report trigger available to the parent proof, without representing
  the test values as production policy or leaving test-scoped
  configuration active after cleanup.

scope_in:
  - Provide the test-scoped warning threshold of 2 minutes.
  - Provide the test-scoped critical threshold of 5 minutes.
  - Provide the on-demand trailing-24-hour report trigger.
  - Make the fixture available to TASK-STA-002 on Stratex-Server.
  - Support the parent Phase A no-order alert proof.
  - Support the parent on-demand trailing-24-hour report proof.
  - Keep test-scoped values separate from production configuration.
  - Provide cleanup and restoration of production configuration.

scope_out:
  - Implementing the parent trading-liveness monitor.
  - Changing the approved production reporting schedule.
  - Changing the accepted 60-second monitor-check interval.
  - Setting or approving production no-order policy thresholds.
  - Implementing the heartbeat-preserving zero-order injection switch.
  - Generating artificial recovery orders.
  - Changing trading strategies or placing trades.
  - Executing stale-book cleanup or changing legacy positions.
  - Implementing the full trailing-24-hour report generator independently
    of its parent monitor.

expected_deliverables:
  - Test-scoped liveness threshold fixture.
  - Test-scoped warning threshold set to 2 minutes.
  - Test-scoped critical threshold set to 5 minutes.
  - On-demand trailing-24-hour report trigger.
  - Observable configuration and trigger verification.
  - Cleanup procedure removing test-scoped settings and restoring
    production configuration.

# Sizing and execution
estimated_worker_hours: 4
size_band: M

sizing_rationale: >-
  The filed source inventory §1.5 assigns DEP-STA-002A 4 hours and
  size band M. The filing checklist §1 independently lists the same
  fixture and sizing. This sizing is retained from the controlling
  inventory and is not adjusted to force the programme's historical
  80-hour total. The work covers the isolated threshold configuration,
  report-trigger availability, verification through the parent proof,
  and safe cleanup.

implementation_approach: >-
  Implement the test-scoped liveness configuration fixture on
  Stratex-Server. It must expose a warning threshold of 2 minutes
  and a critical threshold of 5 minutes for the parent STA-002
  no-order observation. Provide an on-demand trigger for the
  trailing-24-hour report used by the parent record. Verify both
  threshold settings and the trigger through the parent proof's
  observable outputs. Keep the settings test-scoped, do not convert
  them into production policy, and remove them after use.

affected_files_or_services:
  - Stratex-Server trading-liveness configuration.
  - Stratex trading-liveness monitor configuration interface.
  - On-demand trailing-24-hour report trigger.
  - TASK-STA-002 Phase A and report verification path.

test_fixtures:
  - >-
    Test-scoped warning threshold configured to 2 minutes.
  - >-
    Test-scoped critical threshold configured to 5 minutes.
  - >-
    On-demand trailing-24-hour report trigger used by TASK-STA-002.

resource_requirements:
  - Stratex-Server access.
  - Access to the trading-liveness configuration interface.
  - Access to the parent TASK-STA-002 Phase A proof.
  - Access to the parent trailing-24-hour report trigger and its output.
  - Access to the production configuration for restoration verification.
  - No credential values embedded in this record.

risk_level: MEDIUM

rollback_plan: >-
  On any fixture failure or unexpected effect, stop the fixture operation.
  Remove the test-scoped settings and trigger configuration, restore
  the production configuration, and capture the resulting configuration
  state. Do not substitute other thresholds, do not modify the production
  no-order policy, and do not create any order to demonstrate fixture
  behavior. Record the failure and preserve the observed configuration
  evidence.

# Acceptance criteria
acceptance_criteria:

  # Source: ssta3-a, new DEP fixture definition;
  # inv-b §1.5, DEP-STA-002A 4h definition;
  # ck-a §1 STA DEP fixture inventory;
  # ssta3-a STA-002 Phase A route.
  - ac_id: DEP-STA-002A-AC-01
    description: >-
      Make the test-scoped warning and critical thresholds available
      with their specified values to TASK-STA-002.
    given: >-
      The Stratex-Server liveness configuration fixture is installed
      or available for controlled activation, and production settings
      are preserved as the non-test baseline.
    when: >-
      The fixture is activated for the TASK-STA-002 Phase A no-order
      observation.
    then: >-
      The parent proof can observe a test-scoped warning threshold
      of 2 minutes and a test-scoped critical threshold of 5 minutes.
    measurable_assertion: >-
      The active test-scoped configuration explicitly exposes warning
      = 2 minutes and critical = 5 minutes. The two values are available
      to the parent proof as separate threshold settings, rather than
      being represented as a single combined duration.
    evidence_to_capture:
      - live_behavioral_probe
      - deploy_proof
      - independent_verdict
    failure_condition: >-
      Either threshold is missing, has a different value, cannot be
      distinguished from the other threshold, or cannot be consumed
      by the parent proof. Record the observed settings and failure;
      do not substitute an unsupported value or mark the fixture ready.

  # Source: ssta3-a, DEP-STA-002A fixture definition;
  # ssta3-a STA-002 Phase A route;
  # ssta5-a, accepted report and monitoring timing;
  # ssta6-a, report schedule and on-demand trigger consistency ruling.
  - ac_id: DEP-STA-002A-AC-02
    description: >-
      Expose the on-demand trailing-24-hour report trigger to TASK-STA-002.
    given: >-
      The test-scoped liveness fixture is available on Stratex-Server
      and the parent trading-liveness report path is accessible.
    when: >-
      TASK-STA-002 invokes the fixture's on-demand trailing-24-hour
      report trigger.
    then: >-
      The trigger invokes the parent reporting path for the trailing
      24-hour reporting window and makes its result available for
      verification by TASK-STA-002.
    measurable_assertion: >-
      An observable invocation of the on-demand trigger is captured,
      and the parent reporting path produces an identifiable
      trailing-24-hour report output. The output can be associated
      with the invocation. No report-generation latency threshold
      is introduced by this criterion.
    evidence_to_capture:
      - live_behavioral_probe
      - deploy_proof
      - independent_verdict
    failure_condition: >-
      The trigger cannot be invoked, the invocation produces no
      identifiable report output, the output cannot be associated
      with the invocation, or the reporting window is not the
      trailing 24 hours. Capture the failure and do not mark the
      fixture ready.

  # Source: ssta3-a, test-scoped DEP fixture definition;
  # ssta3-a, production thresholds restored + configuration dump;
  # ck-b §3 C6, accepted house values and prohibition on silently
  # treating provisional thresholds as recovered policy.
  - ac_id: DEP-STA-002A-AC-03
    description: >-
      Remove the test-scoped threshold configuration after use and
      preserve production configuration.
    given: >-
      The parent TASK-STA-002 proof has completed or has been stopped,
      and the test-scoped fixture has been activated.
    when: >-
      The fixture is deactivated and its cleanup procedure is executed.
    then: >-
      The test-scoped 2-minute and 5-minute settings are no longer
      active, and the production configuration is restored.
    measurable_assertion: >-
      A post-cleanup configuration capture shows that the test-scoped
      2-minute and 5-minute overrides are absent and the production
      configuration has been restored. The fixture is no longer active.
    evidence_to_capture:
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Either test-scoped threshold remains active, the production
      configuration is not restored, or the post-cleanup configuration
      cannot be verified. Record the failure and keep the fixture
      unavailable for further parent execution until remediation.

# Dependencies
dependencies:
  - id: TASK-STA-002
    owning_lane: STRATEX
    service_resource: Stratex trading-liveness monitor and report path
    required_state: FILED_AND_AVAILABLE
    exact_prerequisite: >-
      TASK-STA-002 must be filed with this companion and must provide
      the parent proof context that consumes the test-scoped 2m/5m
      thresholds and invokes the trailing-24-hour report trigger.
    independence: >-
      This record is a DEP companion to TASK-STA-002, not an independent
      monitoring outcome. It cannot be released, claimed, filed or
      executed as a standalone task.

dependency_status: >-
  TASK-DEP-STA-002A files WITH TASK-STA-002 in the same filing step.
  It must immediately follow the parent in that filing step. It never
  files independently and must never be made independently claimable.
  The fixture is consumed by the parent's Phase A and report proof.
  No separate parent-independent release is authorized.

# Live-proof route: all 13 TASK-STANDARD-v1 keys.
live_proof_route:
  proof_route_id: TASK-DEP-STA-002A
  proof_mode: SANDBOX_LIVE
  target_server: Stratex-Server
  target_service: >-
    Stratex trading-liveness configuration fixture and on-demand
    trailing-24-hour report trigger.
  target_environment: >-
    Stratex-Server live-service runtime. The parent STA-002 proof
    uses the Binance USDⓈ-M perpetual futures demo environment
    (demo-fapi); this configuration fixture does not submit orders.
  entrypoint: >-
    The Stratex-Server liveness configuration interface and the
    parent monitor's on-demand trailing-24-hour report trigger.
    Activate the fixture for the parent Phase A observation, inspect
    the exposed threshold settings, invoke the report trigger, and
    inspect the resulting parent report output.
  trigger: >-
    Controlled activation for TASK-STA-002 Phase A, followed by the
    parent proof's invocation of the on-demand trailing-24-hour
    report trigger.
  input_fixture: >-
    Test-scoped warning threshold of 2 minutes; test-scoped critical
    threshold of 5 minutes; the parent TASK-STA-002 liveness monitor;
    and the parent trailing-24-hour report path.
  expected_observable_result: >-
    The parent proof can read the distinct 2-minute warning and
    5-minute critical settings, and an on-demand invocation makes
    an identifiable trailing-24-hour report available for inspection.
    Cleanup removes the test-scoped settings and restores production
    configuration.
  verification_method: >-
    Inspect the active test-scoped configuration; verify the warning
    and critical values independently; invoke the on-demand report
    trigger through the parent proof; inspect the resulting report
    output and its trailing-24-hour coverage; then deactivate the
    fixture and inspect the production configuration to confirm the
    test-scoped values have been removed.
  evidence_destination: >-
    TASK-DEP-STA-002A execution evidence bundle attached to
    TASK-STA-002, containing the active threshold configuration,
    trigger invocation evidence, resulting report reference and
    post-cleanup production configuration capture.
  safety_constraints: >-
    Stratex-Server only. The fixture is test-scoped and is not a
    production-policy change. The warning and critical settings
    are the specified 2m/5m test values. Do not reinterpret the
    separate 48h/96h and 72h/168h HOUSE_PARAMETER_PROVISIONAL
    no-order secondary-clock values as part of this fixture.
    Do not submit orders or modify positions. Do not leave the
    test-scoped overrides active after the parent proof.
  cleanup_procedure: >-
    Deactivate the test-scoped fixture, remove its 2-minute and
    5-minute overrides and on-demand test trigger configuration,
    restore production configuration, capture the resulting
    configuration state, and attach the cleanup evidence to the
    parent TASK-STA-002 evidence bundle.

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
    The fixture definition follows the Dec-4 DEP-STA-002A design:
    test-scoped 2m/5m thresholds and on-demand trailing-24h report
    trigger.
  C4: >-
    Fresh independent gate review under Law 8 is required before
    pool admission. No gate pass is claimed.
  C5: >-
    No unsourced blocked-item list is reconstructed. The supplied
    design provides the fixture definition and parent usage.
  C6: >-
    The fixture's 2m/5m values are accepted test-scoped values.
    They are not the provisional 48h/96h and 72h/168h secondary
    no-order anomaly-clock values.
  C7: >-
    TASK-STA-002 is the required parent. This companion files
    with its parent and cannot be filed independently.
  C8: >-
    Filing requires the named single filer, backup-first procedure,
    new section and sections_index handling, YAML validation and
    span-hash verification under the programme filing procedure.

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
