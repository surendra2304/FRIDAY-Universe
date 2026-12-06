Surge filing 2026-12-05. Source file: reviews/chatgpt-stratex-validation-designs-2026-12-04.md (programme reviews dir).
Design authored by the Dec-4 reviewer lanes (ChatGPT 6); normalized to
TASK-STANDARD-v1 shape by the surge preparer (Surge Preparer 8)
2026-12-05. Substance not invented — gaps marked BLOCKED_SOURCE.
Status: DRAFT. READY: NO. Claimable: false.

# RE-AUTHORED 2026-12-05 — surge normalization of the Dec-4 design sources.
# Not a recovered original. Original YAML is SOURCE_NOT_RECOVERABLE.
#
# Required carried-forward statement:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."
#
# Design author: ChatGPT 6
# Gate status: DRAFT
# READY: NO
# Claimable: false

# STRICT ENUM CHECK
# task_class: ci_only — valid TASK-STANDARD-v1.1 enum; preparer
# normalization from the source target_host GitHub-CI and the CI
# promotion-blocking scope (runtime entry blocking is asserted via
# AC-005 evidence from the Stratex runtime). The v1 source
# assignment for task_class is BLOCKED_SOURCE; the ci_only value
# carried here is a PREPARER NORMALIZATION under TASK-STANDARD-v1.1,
# not a source-stated v1 classification.
# target_host: GitHub-CI — valid strict enum; as stated in the source.
# scoreboard_tier: P0_SCOREBOARD — valid tier (Stratex lane, P0).
# priority: P0 — source states CRITICAL; normalized to P0.

task_id: STRATEX-VAL-003
legacy_id: STRATEX-VAL-003
title: Strategy Failure Detection, Kill Rules and Retirement Governance
task_class: ci_only
task_class_provenance: PREPARER_NORMALIZATION_V1_1 — v1 source assignment BLOCKED_SOURCE

# Identity and lineage
legacy_source_ids:
  - STRATEX-VAL-003
source_record_url: "https://chatgpt.com/c/6b1268f7-fdc0-83ee-88c9-0348b04ef7b8"
source_board_state: null
original_status: null
original_evidence_summary: null
recreation_batch: RECREATE-SURGE-2026-12-05
record_disposition: ACTIVE_RECREATE
duplicate_of: null
supersedes: null
created_at: "2026-12-05"
schema_version: "1.0"

# Ownership
lane: STRATEX
affected_agents:
  - STRATEX
component: Strategy validation — kill and retirement governance
task_type: validation_risk_governance
priority: P0
author: ChatGPT 6
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: GitHub-CI
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  A strategy must not remain active forever because somebody
  believes that another parameter adjustment will eventually make it
  work. A failed version must not be repeatedly retested using the
  same failed evidence, silently modified, or reintroduced under a
  different display name. Stratex requires an objective decision
  mechanism that distinguishes a strategy that is not sufficiently
  tested, one that failed historical research, one that failed demo
  operation, one that exceeded its risk limits, and a strategy
  version that must be permanently retired from further promotion.
user_impact: >-
  Without objective kill rules, failed strategy versions consume
  demo capacity indefinitely and can be rebranded past their own
  failure evidence; retirement governance is the terminal control
  of the validation lifecycle (VAL-001 -> VAL-002 -> VAL-003).
desired_outcome: >-
  An objective retirement decision mechanism: predefined
  historical-performance, demo-performance, execution-integrity and
  risk-control failures produce a retirement decision, block the
  version from further promotion or new entries, preserve auditable
  evidence, and enforce the approved retirement workflow without
  allowing indefinite discretionary retuning.
original_claim: null
canonical_claim: >-
  When the Stratex validation controller detects a predefined
  historical-performance, demo-performance, execution-integrity or
  risk-control failure in a strategy version, the system must
  produce an objective retirement decision, prevent that version
  from further promotion or new entries, preserve auditable
  evidence and enforce the approved retirement workflow, satisfying
  the predefined failure thresholds without allowing indefinite
  discretionary retuning.

scope_in:
  - Historical rejection rules; demo rejection rules.
  - Immediate safety-kill conditions; drawdown and risk-limit enforcement.
  - Maximum strategy revision policy; version-level retirement records.
  - CI promotion blocking; strategy entry disablement.
  - Existing-position safety management; requalification workflow for genuinely new versions.
scope_out:
  - Automatic parameter optimization; automatic strategy redesign.
  - Automatic live execution.
  - Deleting historical results; hiding failed metrics.
  - Rebranding a failed strategy to bypass retirement.
  - Retrofitting a passing status after changing the evaluated version.
expected_deliverables:
  - Retirement rule evaluator and kill-state enforcement.
  - Immutable machine-readable retirement records with audit trail.
  - CI promotion blocking and runtime entry blocking for retired versions.

# Sizing and execution
estimated_worker_hours: 5
size_band: M
sizing_rationale: >-
  Source estimate: 5 hours (retirement rule evaluator 1.5h;
  kill-state enforcement and entry blocking 1h; revision-limit
  enforcement 1h; retirement record and audit output 0.75h; CI and
  state-transition tests 0.75h). Band M per TASK-STANDARD-v1 (3-6h).
implementation_approach: >-
  Per the source design: one controlled validation lifecycle state
  machine across VAL-001/002/003 (version created -> source check ->
  historical backtest -> demo forward -> kill/retirement states).
  The proposed revision policy (maximum two replacement versions
  after the baseline) requires explicit approval under BS-205 and is
  not treated as an approved limit until then.
affected_files_or_services:
  - Stratex validation controller (retirement/kill rules) via GitHub-CI
  - CI deployment pipeline (promotion blocking)
  - Stratex runtime entry path (retired-version signal rejection)
test_fixtures:
  - Injected kill-event tests (per AC-002 evidence)
  - Automated boundary tests for state transitions (per AC-001 evidence)
  - CI protection and restart tests (per AC-005 evidence)
resource_requirements:
  - GitHub-CI access for promotion-blocking tests.
  - Approved risk limits and validation thresholds (BLOCKED_SOURCE register below).
risk_level: CRITICAL
rollback_plan: >-
  Retirement records are immutable by design (AC-004); a wrongly
  retired version is corrected only through the authorized
  requalification workflow for a genuinely new version (fresh
  VAL-001 + VAL-002 evidence), never by editing or deleting the
  retirement record.

# BLOCKED_SOURCE register (from the source, BS-201..): maximum
# strategy drawdown (BS-201); maximum trade risk (BS-202); maximum
# portfolio exposure (BS-203); maximum daily loss (BS-204); revision
# limit approval (BS-205, named in AC-003 and the sizing section).
# BS-206 — Stratex runtime entry-blocking access/scope for AC-05
# (added at the 2026-12-06 gate revision).
# BS-207 — register completion: the source register beyond BS-205
# is not enumerated in the extracted source text; completion
# requires recovery from
# reviews/chatgpt-stratex-validation-designs-2026-12-04.md / its
# ChatGPT conversation — BLOCKED_SOURCE until recovered.
# Remaining register items beyond BS-204 were not enumerated in the
# extracted source text available to this preparer: BLOCKED_SOURCE.

# Acceptance criteria — five criteria, as given in the source.
acceptance_criteria:
  - ac_id: STRATEX-VAL-003-AC-01
    description: >-
      Objective historical and demo retirement conditions (AC-001 in source).
    given: >-
      A strategy version has a completed and valid historical or demo evaluation.
    when: >-
      The retirement controller evaluates its metrics against the mandatory thresholds.
    then: >-
      The correct state transition occurs automatically.
    measurable_assertion: >-
      At least 100 valid out-of-sample trades are required before a historical verdict; historical net expectancy <= 0 or profit factor <= 1.00 produces BACKTEST_REJECTED; the full demo window and 100-trade requirements are required before a demo performance verdict; demo net expectancy <= 0 or profit factor <= 1.00 produces DEMO_FAILED; a configured maximum drawdown breach produces the required kill action; an insufficient sample produces INSUFFICIENT_SAMPLE, not RETIRED.
    evidence_to_capture:
      - Historical metrics, demo metrics, threshold configuration, state transition event and automated boundary tests.
    failure_condition: >-
      A strategy receives the wrong status, a failed strategy is promoted, or a low-sample strategy is incorrectly judged using an unsupported verdict.
  - ac_id: STRATEX-VAL-003-AC-02
    description: >-
      Immediate safety kill enforcement (AC-002 in source).
    given: >-
      An immediate safety-kill condition occurs.
    when: >-
      The kill controller receives the verified incident event.
    then: >-
      It immediately blocks new entries and initiates the approved position-safety procedure.
    measurable_assertion: >-
      Zero new strategy entry orders after the kill state is activated; pending entry-order cancellation is recorded; protective-stop state is preserved and verified; existing positions are reconciled; the incident records the original order IDs, position and stop states, trigger condition and timestamps; the strategy cannot restart through a normal process restart or repeated signal.
    evidence_to_capture:
      - Injected kill-event tests, strategy state records, exchange order snapshots and emergency handling logs.
    failure_condition: >-
      Any new entry after kill activation, unprotected existing position, missing kill record or accidental deletion of required protective orders.
  - ac_id: STRATEX-VAL-003-AC-03
    description: >-
      Bounded revision and fresh-evidence enforcement (AC-003 in source).
    given: >-
      A strategy version has been rejected or retired.
    when: >-
      A new strategy configuration is submitted for validation.
    then: >-
      The system recognizes it as a new immutable version and applies the approved revision limit.
    measurable_assertion: >-
      Every parameter/logic revision has a new version ID and configuration hash; the original failed version remains immutable; reused out-of-sample evidence is rejected as fresh validation evidence; no more than two replacement versions are approved after the failed baseline under the proposed policy (BLOCKED_SOURCE BS-205 — the limit requires explicit approval); a further failed replacement results in retirement of the strategy family pending genuinely new research; CI blocks promotion of a prohibited strategy version.
    evidence_to_capture:
      - Strategy version history, configuration diffs, run manifests, holdout identifiers and CI rejection logs.
    failure_condition: >-
      Reuse of a failed holdout, untracked configuration changes, bypassed revision limit or promotion of a retired version.
  - ac_id: STRATEX-VAL-003-AC-04
    description: >-
      Retirement record and audit trail (AC-004 in source).
    given: >-
      The controller has detected a valid retirement event.
    when: >-
      The retirement state transition is committed.
    then: >-
      Stratex creates an immutable, machine-readable retirement record containing: strategy family ID, exact strategy version, symbol and timeframe, Git commit SHA, configuration hash, failure rule ID, exact failed metric or incident, required threshold and observed value, number of closed trades, historical or demo run IDs, incident timestamp, kill-action timestamp where applicable, existing position and order reconciliation status, reviewer identity, final decision and evidence hashes.
    measurable_assertion: >-
      100% of retirement transitions produce a retirement record; every record references a valid evidence bundle; every retirement decision can be reconstructed from the stored metrics and rule; historical retirement records cannot be silently overwritten; every override is separately attributable to an authorized reviewer.
    evidence_to_capture:
      - Retirement JSON record, audit log, referenced evidence hashes, reviewer approval and immutable-state test.
    failure_condition: >-
      Missing evidence, mutable retirement history, unverifiable threshold, missing decision authority or unexplained override.
  - ac_id: STRATEX-VAL-003-AC-05
    description: >-
      Promotion and operational blocking (AC-005 in source).
    given: >-
      A strategy version is marked RETIRED or HALTED_PENDING_REVIEW.
    when: >-
      An operator, deployment pipeline or automated process attempts to enable the strategy.
    then: >-
      Stratex rejects promotion of that version until the authorized requalification process has been completed.
    measurable_assertion: >-
      CI rejects deployment of retired versions; the runtime rejects new entry signals from a retired strategy; normal restarts cannot reactivate a retired version; existing positions and protective orders remain visible to the reconciliation system; a genuinely new version must pass Tasks 001 and 002 before a live authorization review.
    evidence_to_capture:
      - CI protection tests, runtime rejection logs, restart tests, open-position checks and requalification trace.
    failure_condition: >-
      Any retired version is reactivated through configuration drift, restart, deployment or alternate entry path.
    scope_note: >-
      The CI promotion-blocking leg of this criterion is within this
      record's scope; the runtime entry-blocking leg is BLOCKED_SOURCE
      (no carried source covers Stratex runtime access for this
      record) and is tracked as register item BS-206.

# Dependencies
dependencies:
  - id: STRATEX-VAL-001
    owning_lane: STRATEX
    service_resource: Task 001 metrics contract
    required_state: AVAILABLE
    exact_prerequisite: VAL-001's six-metric contract and status vocabulary, per the source depends_on.
    independence: VAL-003 consumes VAL-001 metrics; it does not recompute them.
  - id: STRATEX-VAL-002
    owning_lane: STRATEX
    service_resource: Task 002 forward-test ledger
    required_state: AVAILABLE
    exact_prerequisite: VAL-002's reconciled forward-test ledger and status records, per the source depends_on; approved risk limits are also required.
    independence: VAL-003 consumes VAL-002 evidence; it does not re-run the forward test.
dependency_status: >-
  Source status: BLOCKED_PENDING_VALIDATION_THRESHOLDS.

# Live-proof route: all 13 TASK-STANDARD-v1 keys. Preparer note: the
# source route text is a state outcome ('Retired strategy version ->
# permanent promotion block'); the executable proof is the CI +
# injected-incident test set in AC-001..AC-005, so proof_mode is
# CONTROLLED_REPLAY.
# proof_route_provenance: PROPOSED_DESIGN (preparer-constructed) —
# the source route is the state outcome only; this executable route
# is a proposal, not source text.
live_proof_route:
  proof_route_id: STRATEX-VAL-003
  proof_mode: CONTROLLED_REPLAY
  target_server: GitHub-CI
  target_service: Stratex validation controller retirement/kill rules + CI promotion gate
  target_environment: GitHub-CI test environment plus injected kill-event fixtures against the Stratex runtime state records; no live execution is authorized by this task.
  entrypoint: >-
      Retirement controller evaluation of a strategy version's VAL-001/VAL-002 evidence against the approved thresholds (source route text: 'Retired strategy version -> permanent promotion block. A replacement version requires fresh historical evidence and a fresh demo forward-test epoch. No strategy may move directly from BACKTEST_RESEARCH_ONLY or BACKTEST_REJECTED to live execution.').
  trigger: A completed historical or demo evaluation, a configured drawdown/risk-limit breach, or a verified safety incident event.
  input_fixture: Historical/demo metric bundles, threshold configuration, injected kill-event cases, retired-version deployment attempts.
  expected_observable_result: Correct state transition per AC-001; entries blocked and stops preserved on kill (AC-002); revision limit enforced (AC-003); an immutable retirement record per transition (AC-004); CI and runtime reject reactivation of retired versions (AC-005).
  verification_method: Automated boundary tests, injected kill-event tests, immutable-state test, CI protection tests, runtime rejection logs and restart tests, per the AC evidence lists.
  evidence_destination: >-
    Source five-piece evidence contract: (1) retirement trigger
    manifest; (2) underlying evidence (backtest/demo runs, metric
    tables, order/fill records, stops, risk checks, reconciliation
    results); (3) kill-action trace; (4) decision record (thresholds,
    actual values, rule result, reviewer, approved final status, any
    override); (5) audit and CI bundle (immutable retirement record,
    checksums, version history, CI tests, blocked-deployment evidence).
  safety_constraints: Existing positions and protective orders are never deleted by a kill; protective-stop state is preserved and verified; no automatic live execution; failed evidence is never deleted or hidden.
  cleanup_procedure: Test fixtures (injected incidents, retired-version deployment attempts) are removed after evidence capture; production retirement records and audit logs are preserved permanently.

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

End of STRATEX-VAL-003 record.
