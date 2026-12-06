Surge filing 2026-12-05. Source file: reviews/chatgpt-task-a-caller-migration-record-2026-12-04.md (programme reviews dir).
Design authored by the Dec-4 reviewer lanes (ChatGPT 2, per the
source file). Normalized to TASK-STANDARD-v1 shape by the surge preparer
2026-12-05. Substance not invented — gaps marked BLOCKED_SOURCE.
The source file is a structured extract; the full verbatim record text
lives only in the ChatGPT conversation named in the source file.
Acceptance criteria below carry only the gates the on-disk source
states.
Status: DRAFT — BLOCKED_SOURCE (unresolved order sources at execution
are named BLOCKED_SOURCE per the source). READY: NO. Claimable: false.

# RE-AUTHORED 2026-12-05 — surge normalization of the Dec-4 design summary.
# Not a recovered original. Original YAML is SOURCE_NOT_RECOVERABLE.
#
# Required carried-forward statement:
# "Re-authored 2026-12-05 from the Dec-4 design sources. Original YAML
# SOURCE_NOT_RECOVERABLE. Fidelity to the originals is not claimed."
#
# Design author: ChatGPT 2
# Gate status: DRAFT — BLOCKED_SOURCE
# READY: NO
# Claimable: false
#
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 enum; as stated in the source.
# target_host: Stratex-Server — valid strict enum; as stated in the source.
# scoreboard_tier: P0_SCOREBOARD — valid tier; as stated in the source.
# priority: P0 — as stated in the source.
#
# BLOCKED_SOURCE ITEMS
# Per the source: unresolved order sources found in the Phase 0
# inventory are named BLOCKED_SOURCE; a missing TASK A non-entry
# handoff for an operation a caller uses is a BLOCKER. RE-SPLIT RULE:
# if inventory finds additional deployed callers, unsupported order
# semantics, a missing TASK A non-entry handoff, or an
# unestablishable credential boundary — stop before partial cutover
# and spawn linked caller-specific records; never silently exceed 6h.
task_id: TASK-A-CALLER-MIGRATION-001
legacy_id: TASK-A-CALLER-MIGRATION-001
title: Migrate Every Deployed Stratex Order-Submitting Caller to TASK A Authorization
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-A-CALLER-MIGRATION-001
source_record_url: "https://chatgpt.com/c/6b126648-6380-83e8-9e16-8877ccf9f9d9"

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
component: Stratex caller migration to central risk authorization
task_type: migration
priority: P0
author: ChatGPT 2
worker_queue: STRATEX
assigned_worker: ""

# Host and scoreboard
target_host: Stratex-Server
scoreboard_tier: P0_SCOREBOARD

# Problem and outcome
problem_statement: >-
  Deployed Stratex callers submit orders outside the central risk
  engine. Every deployed order-submitting caller must be migrated to
  TASK A authorization so no direct order path remains.

user_impact: BLOCKED_SOURCE

desired_outcome: >-
  All deployed callers submit exactly the six authorization fields,
  consume TASK A's quantity verbatim or record its reason code, with
  NO rejection fallback to a direct path. After migration a caller
  holds no trading secret, no access to TASK A's credential and no
  privileged order-client path (verified in the deployed environment,
  not just code).

original_claim: null

canonical_claim: >-
  Every deployed Stratex order-submitting caller is migrated to TASK A
  authorization; zero unexplained order sources remain.

scope_in:
  - Phase 0 inventory: static deployed-tree search + runtime reconciliation against demo order history; a call site with no historical order is still inventoried.
  - Phase 1: ensemble (decl_0044 / strategy_ensemble_book_4023) first — manifest pins the exact deployed version + COMPLETE effective config (resolved defaults included); hash registered in TASK A's allowlist and verified (accept exact digest, reject changed/unregistered).
  - Phase 2: B0/B/E2 wired at their own deployment boundaries (entries disabled until adapter + registration + per-caller proof pass; never start a new caller on the legacy path).
  - Phase 3: any discovered callers (migrated or held unable to submit).
  - Non-entry operations (stops, exits, cancels) transfer to TASK A's owned execution/Algo interface.
  - config_hash = SHA-256(canonicalized parameter JSON + git commit SHA) — stack-wide definition per the coordinator note in the source.
scope_out:
  - Partial cutover when the RE-SPLIT RULE triggers.
  - Silently deleting a protection operation or leaving it direct when TASK A has no operational handoff for it (that is a BLOCKER).

expected_deliverables:
  - Caller inventory with zero unexplained order sources.
  - Ensemble manifest + verified config hash pinned.
  - Per-caller migration + permission-separation evidence.

# Sizing and execution
estimated_worker_hours: 6
size_band: L

sizing_rationale: >-
  Sizing CONFIRMED in the source: 6h maximum (L), conditional —
  inventory WP-1 1.00h, adapter/registration WP-2 0.75h, ensemble hash
  + first migration WP-3 1.00h, deployment-triggered wiring WP-4 1.50h
  (0.5h per caller), cutover/permission separation WP-5 0.75h, live
  proof/evidence WP-6 1.00h.

implementation_approach: >-
  Phases 0–3 as in scope_in. FTA-001's ensemble-spec dependency
  unblocks ONLY when the manifest + verified hash are pinned and
  available — a prose claim is insufficient.

affected_files_or_services:
  - Stratex daemon callers on Stratex-Server
  - TASK A authorization interface

test_fixtures: BLOCKED_SOURCE

resource_requirements:
  - Stratex-Server access.
  - Demo order history access for runtime reconciliation.

risk_level: CRITICAL

rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — the gates the on-disk source states, in source
# order. Full 8-field AC text: BLOCKED_SOURCE (conversation-only).
acceptance_criteria:
  - ac_id: TASK-A-CALLER-MIGRATION-001-AC-01
    description: Inventory completeness gate — zero unexplained order sources; unresolved sources are named BLOCKED_SOURCE.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-A-CALLER-MIGRATION-001-AC-02
    description: Contract compliance — callers submit exactly the six fields, consume TASK A's quantity verbatim or record its reason code; no rejection fallback to a direct path.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-A-CALLER-MIGRATION-001-AC-03
    description: Ensemble identity — manifest pins decl_0044's exact deployed version + complete effective config; hash registered in TASK A's allowlist and verified (accept exact digest, reject changed/unregistered).
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE
  - ac_id: TASK-A-CALLER-MIGRATION-001-AC-04
    description: Permission boundary verified in the deployed environment — after migration a caller holds no trading secret, no access to TASK A's credential, no privileged order-client path; removing an import is NOT sufficient if the caller can still read the secret.
    given: BLOCKED_SOURCE
    when: BLOCKED_SOURCE
    then: BLOCKED_SOURCE
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture: BLOCKED_SOURCE
    failure_condition: BLOCKED_SOURCE

# Dependencies
dependencies:
  - id: TASK-A-STRATEX-CENTRAL-RISK-001
    owning_lane: STRATEX
    service_resource: TASK A authorization interface + owned execution/Algo interface for non-entry operations
    required_state: OPERATIONAL
    exact_prerequisite: TASK A must be operational; if TASK A has no operational handoff for an operation a caller uses, that is a BLOCKER.
    independence: This record migrates callers; it does not implement TASK A.
dependency_status: >-
  Dependent on TASK A. B0's caller migration at its deployment boundary
  is owned by this record (per the TASK B0 record).

# Live-proof route: full 13-key route text lives only in the design
# conversation and is not on disk.
live_proof_route: BLOCKED_SOURCE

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

End of TASK-A-CALLER-MIGRATION-001 record.
