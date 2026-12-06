Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation and independent verdict pending)
# The certify group was assessed 0/24 READY; this record is NOT READY and NOT claimable.
#
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 (v1.1) enum; value from the member's execution metadata in CERTIFY_DESIGNS.md.
# target_host: Oracle Server 1 — valid strict enum; value from the member's execution metadata (member-level governs over group labels).
# target_host note: Member route per source: the FK-cascade probe runs against Memora on Oracle Server 1:8002 (S1:8002), NOT against Sentinel S1:8008 or the S2 Sentinel service.
# scoreboard_tier: P1_UNIVERSE — valid tier; value from the member's execution metadata.
# priority: BLOCKED_SOURCE — no P0-P3 priority is stated for this member in the source; not invented.
#
# BLOCKED_SOURCE — UNRESOLVED Sentinel host discrepancy (source, carried as BLOCKED_SOURCE): the Group 4 header names Oracle Server 1:8008, but that cannot be used as the execution host for every member. The job instruction described Sentinel as running on S2, while the retained connector output for S2 recorded Sentinel.service as 'Loaded: masked; Active: inactive (dead)'. Neither host is a verified active Sentinel service. All four Sentinel members carry dependency_status BLOCKED on this discrepancy in the source (SEN-003's block rests on the unresolved group host attribution + the PR #633 SHA reconciliation, not on Sentinel service liveness).

task_id: TASK-SEN-003-CERTIFY-R1
legacy_id: TASK-SEN-003
title: Oracle FK-cascade hard-delete fix in Memora
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-SEN-003
source_record_url: null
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
lane: SENTINEL
affected_agents:
  - Sentinel
  - Memora
component: Memora Oracle FK-cascade hard-delete (SEN-003 fix in Memora)
task_type: certification
priority: BLOCKED_SOURCE
author: ChatGPT
worker_queue: SENTINEL
assigned_worker: ""

# Host and scoreboard
target_host: Oracle Server 1
scoreboard_tier: P1_UNIVERSE

# Problem and outcome
problem_statement: BLOCKED_SOURCE
user_impact: BLOCKED_SOURCE
desired_outcome: >-
  CERTIFY — resolve PR #633 merge SHA, backfill CI URLs and obtain named independent verdict (source Group 4 disposition).
original_claim: null
canonical_claim: >-
  When Memora performs a hard-delete operation on an eligible parent record in Oracle ADB under the SEN-003 … [truncated in page view] — claim rule truncated in the source page view; the missing words are NOT recovered and NOT invented.
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE

# Sizing and execution
estimated_worker_hours: 4.5
size_band: M
sizing_rationale: >-
  M — 3–6 hours. This is a focused Memora database re-probe, but the three PRs, omitted #633 SHA and multiple evidence pieces need reconciliation (source sizing text). Estimated hours recorded as the band midpoint; the source states the range only.
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: BLOCKED_SOURCE
test_fixtures: Disposable parent record with its required child records in an isolated test context, establishing the expected foreign-key relationships (source AC 1); the complete canonical 13-case regression set (source AC 4).
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — transcribed AS GIVEN in CERTIFY_DESIGNS.md.
# The source gives each AC as a single Given/When/Then/Fail sentence; sub-fields the
# source does not state separately (measurable_assertion) are marked BLOCKED_SOURCE.
acceptance_criteria:
  - ac_id: TASK-SEN-003-CERTIFY-R1-AC-01
    description: >-
      Disposable fixture establishes declared FK relationships before deletion
    given: >-
      the SEN-003 parent/child schema and the declared cascade relationships are identified
    when: >-
      a disposable parent record with its required child records is created in an isolated test context
    then: >-
      the fixture must establish the expected foreign-key relationships before deletion is attempted.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if the fixture does not represent the declared schema or if it uses unrelated or unverified relationships.
  - ac_id: TASK-SEN-003-CERTIFY-R1-AC-02
    description: >-
      Hard-delete removes parent and cascade children via the database relationship
    given: >-
      the valid disposable parent/child fixture exists
    when: >-
      Memora invokes the same hard-delete path covered by SEN-003
    then: >-
      the parent must be deleted and the declared cascade child rows must be removed by the database relationship (not by manual application deletion).
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if the parent remains, a required child remains, or the application manually deletes children in a way that masks a missing cascade.
  - ac_id: TASK-SEN-003-CERTIFY-R1-AC-03
    description: >-
      No orphan children remain; unrelated records unchanged
    given: >-
      the cascade operation has completed
    when: >-
      the relevant parent and child tables are queried
    then: >-
      no orphan child rows may remain for the deleted parent and unrelated records must remain unchanged.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if any orphan remains or if the operation deletes rows outside the disposable fixture.
  - ac_id: TASK-SEN-003-CERTIFY-R1-AC-04
    description: >-
      Complete canonical 13-case regression set re-executed
    given: >-
      the pre-audit reported a 13/13 live probe
    when: >-
      the current certification probe is run
    then: >-
      the complete canonical 13-case regression set must be re-executed or its exact fixture and result set must be reproduced and attached.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if only the historical 13/13 claim is cited, if any case is skipped without an explicit scope reason, or if the result set is prose-only.
  - ac_id: TASK-SEN-003-CERTIFY-R1-AC-05
    description: >-
      PR #633/#654/#657 lineage reconciled, including omitted #633 merge SHA
    given: >-
      PRs #633, #654 and #657 are part of the recorded fix history
    when: >-
      the member's source and validation lineage are reconciled
    then: >-
      each PR's merge identity and its relationship to the deployed SEN-003 code must be documented, including the omitted PR #633 merge SHA.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if the #633 SHA remains unresolved or if unrelated PRs are treated as substitutes.

# Dependencies
dependencies:
  - description: >-
      Memora active on S1:8002; actual SEN-003 schema and cascade constraints; isolated or disposable data context; PR #633/#654/#657 merge identities; deployed candidate e631c2e4 (to resolve to a full SHA).
    owning_lane: SENTINEL
dependency_status: >-
  BLOCKED — per source header note, SEN-003's block rests on the unresolved group host attribution + the PR #633 SHA reconciliation, not on Sentinel service liveness. Source-stated dependencies as listed in the deps field.

# Evidence notes (source five-evidence-pieces text, including any explicit
# CI/merge exemptions for ops_only / ci_only members — recorded here, NOT as route values)
evidence_notes: >-
  Five evidence pieces per source: (1) merged_commit_sha — resolve PRs #633, #654 and #657 to their actual merge commits and full SHAs; in particular backfill the omitted PR #633 merge SHA; verify which changes are contained in deployed candidate e631c2e4, resolve that candidate to a full SHA and record the ancestry/containment relationship. (2) ci_run_url — attach clickable passing validation-job URLs for the relevant PR merge SHA(s), including PR #633, #654 and #657 as applicable; re-run the validate pair on current main if the original runs cannot be located. (3) deploy_proof — reconcile deployed candidate e631c2e4 to its full SHA and attach deployment evidence showing the Memora service on S1:8002 contains the SEN-003 fix. (4) live_behavioral_probe — isolated parent/child fixture, hard-delete request, database before/after results, no-orphan check, and the 13-case regression results. (5) independent_verdict — the unnamed sen003-reverify3 crew is insufficient; obtain a named non-author verifier who was not the owner (muse_ai) and who independently reviews the probe and CI evidence.

# Live-proof route: 13 TASK-STANDARD-v1 keys. Only source-supported values are filled;
# every unsupported key is BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: >-
    TASK-SEN-003-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: >-
    Oracle Server 1
  target_service: >-
    Memora on Oracle Server 1:8002
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: >-
    Disposable parent record with its required child records in an isolated test context, establishing the expected foreign-key relationships (source AC 1); the complete canonical 13-case regression set (source AC 4).
  expected_observable_result: >-
    Run the FK-cascade probe against Memora on Oracle Server 1:8002, not against Sentinel S1:8008 or the S2 Sentinel service. Use disposable records or an isolated test context; verify parent deletion, cascade child removal, no orphans, and no unrelated deletions; re-run the 13-case set.
  verification_method: BLOCKED_SOURCE
  evidence_destination: BLOCKED_SOURCE
  safety_constraints: >-
    Use disposable records or an isolated test context (source route); no orphan child rows may remain and unrelated records must remain unchanged (source AC 3).
  cleanup_procedure: BLOCKED_SOURCE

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

End of TASK-SEN-003-CERTIFY-R1 record.
