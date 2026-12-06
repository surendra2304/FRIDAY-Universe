Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation and independent verdict pending)
# The certify group was assessed 0/24 READY; this record is NOT READY and NOT claimable.
#
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 (v1.1) enum; value from the member's execution metadata in CERTIFY_DESIGNS.md.
# target_host: Oracle Server 1 — valid strict enum; value from the member's execution metadata (member-level governs over group labels).
# scoreboard_tier: P1_UNIVERSE — valid tier; value from the member's execution metadata.
# priority: BLOCKED_SOURCE — no P0-P3 priority is stated for this member in the source; not invented.

task_id: TASK-MEM-009-CERTIFY-R1
legacy_id: TASK-MEM-009
title: Systemic deploy/boot Alembic migration guard on Oracle Server 1
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-MEM-009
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
lane: MEMORA
affected_agents:
  - Memora
component: Memora deploy/boot Alembic migration guard (mem009.conf ExecStartPre)
task_type: certification
priority: BLOCKED_SOURCE
author: ChatGPT
worker_queue: MEMORA
assigned_worker: ""

# Host and scoreboard
target_host: Oracle Server 1
scoreboard_tier: P1_UNIVERSE

# Problem and outcome
problem_statement: BLOCKED_SOURCE
user_impact: BLOCKED_SOURCE
desired_outcome: >-
  CERTIFY — CI URL and independent verdict pending (source Group 3 disposition).
original_claim: null
canonical_claim: >-
  When Memora deploys or boots on Oracle Server 1, the system must run the Alembic migration guard, satisfying the migration-guard assertion, without booting on an unmigrated schema.
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE

# Sizing and execution
estimated_worker_hours: 4.5
size_band: M
sizing_rationale: >-
  M — 3–6 hours. Deploy/boot behaviour plus migration-guard and version reconciliation (source sizing text). Estimated hours recorded as the band midpoint; the source states the range only.
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: mem009.conf ExecStartPre (named in the source design); Memora service on Oracle Server 1:8002
test_fixtures: BLOCKED_SOURCE
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — transcribed AS GIVEN in CERTIFY_DESIGNS.md.
# The source gives each AC as a single Given/When/Then/Fail sentence; sub-fields the
# source does not state separately (measurable_assertion) are marked BLOCKED_SOURCE.
acceptance_criteria:
  - ac_id: TASK-MEM-009-CERTIFY-R1-AC-01
    description: >-
      Alembic migration guard runs on deploy/boot
    given: >-
      Memora deploys or boots on Oracle Server 1
    when: >-
      the boot sequence runs
    then: >-
      the Alembic migration guard must run.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if the guard is skipped or absent.
  - ac_id: TASK-MEM-009-CERTIFY-R1-AC-02
    description: >-
      Pending migration applied or boot fails safely
    given: >-
      the guard runs
    when: >-
      a migration is pending
    then: >-
      it must be applied or the boot must fail safely.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if the service boots on an unmigrated schema.
  - ac_id: TASK-MEM-009-CERTIFY-R1-AC-03
    description: >-
      mem009.conf ExecStartPre invokes the guard
    given: >-
      mem009.conf ExecStartPre is the stated mechanism
    when: >-
      the boot is inspected
    then: >-
      ExecStartPre must invoke the guard.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if ExecStartPre is absent or does not invoke the guard.
  - ac_id: TASK-MEM-009-CERTIFY-R1-AC-04
    description: >-
      alembic_version matches expected migration head
    given: >-
      the alembic_version lag closed by MEM-009
    when: >-
      the current version is checked
    then: >-
      it must match the expected migration head.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if the version lags without explanation.
  - ac_id: TASK-MEM-009-CERTIFY-R1-AC-05
    description: >-
      Certification evidence completeness (CI URL + independent verdict)
    given: >-
      the certification evidence is assembled
    when: >-
      the five evidence pieces are reviewed
    then: >-
      the CI run URL and independent verdict must be present.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if either is missing.

# Dependencies
dependencies:
  - description: >-
      Memora live on Oracle Server 1:8002; mem009.conf ExecStartPre; Alembic migration head; merged SHA eb6d74ca (to reconcile).
    owning_lane: MEMORA
dependency_status: >-
  Source-stated dependencies as listed.

# Evidence notes (source five-evidence-pieces text, including any explicit
# CI/merge exemptions for ops_only / ci_only members — recorded here, NOT as route values)
evidence_notes: >-
  Five evidence pieces per source: (1) merged_commit_sha — eb6d74ca as stated; reconcile to a full SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL. (3) deploy_proof — deployment evidence (mem009.conf ExecStartPre) that MEM-009 is in live Memora on Oracle Server 1 (Nov 17). (4) live_behavioral_probe — live deploy/boot probe showing the guard runs. (5) independent_verdict — a named non-author verifier signs off.

# Live-proof route: 13 TASK-STANDARD-v1 keys. Only source-supported values are filled;
# every unsupported key is BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: >-
    TASK-MEM-009-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: >-
    Oracle Server 1
  target_service: >-
    Memora on Oracle Server 1:8002
  target_environment: BLOCKED_SOURCE
  entrypoint: >-
    mem009.conf ExecStartPre invoking the Alembic migration guard (source-stated mechanism)
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    Live deploy/boot probe on Oracle Server 1:8002 asserting the Alembic migration guard runs; backfill the CI run URL.
  verification_method: BLOCKED_SOURCE
  evidence_destination: BLOCKED_SOURCE
  safety_constraints: BLOCKED_SOURCE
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

End of TASK-MEM-009-CERTIFY-R1 record.
