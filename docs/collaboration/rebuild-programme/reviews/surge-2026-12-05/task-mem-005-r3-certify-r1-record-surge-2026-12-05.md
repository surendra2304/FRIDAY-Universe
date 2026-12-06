Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation and independent verdict pending)
# The certify group was assessed 0/24 READY; this record is NOT READY and NOT claimable.
#
# STRICT ENUM CHECK
# task_class: ops_only — valid TASK-STANDARD-v1 (v1.1) enum; value from the member's execution metadata in CERTIFY_DESIGNS.md.
# target_host: Oracle Server 1 — valid strict enum; value from the member's execution metadata (member-level governs over group labels).
# scoreboard_tier: P1_UNIVERSE — valid tier; value from the member's execution metadata.
# priority: BLOCKED_SOURCE — no P0-P3 priority is stated for this member in the source; not invented.

task_id: TASK-MEM-005-R3-CERTIFY-R1
legacy_id: TASK-MEM-005-R3
title: One-time futuris / sentinel / cortex Agent rows exist in Oracle ADB (READ-ONLY row check)
task_class: ops_only

# Identity and lineage
legacy_source_ids:
  - TASK-MEM-005-R3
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
component: Memora Oracle ADB Agent rows (futuris / sentinel / cortex)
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
  CERTIFY — ops_only read-only row check and independent verdict pending (source Group 3 disposition).
original_claim: null
canonical_claim: >-
  When the verifier performs a read-only row check against Oracle ADB on Oracle Server 1:8002, the system must show that the one-time futuris, sentinel and cortex Agent rows exist, satisfying the row-existence assertion, without any code change, write, or seeding.
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE

# Sizing and execution
estimated_worker_hours: 2.5
size_band: S
sizing_rationale: >-
  S — 2–3 hours. A bounded read-only row check plus independent verdict (source sizing text). Estimated hours recorded as the band midpoint; the source states the range only.
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: BLOCKED_SOURCE
test_fixtures: BLOCKED_SOURCE
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — transcribed AS GIVEN in CERTIFY_DESIGNS.md.
# The source gives each AC as a single Given/When/Then/Fail sentence; sub-fields the
# source does not state separately (measurable_assertion) are marked BLOCKED_SOURCE.
acceptance_criteria:
  - ac_id: TASK-MEM-005-R3-CERTIFY-R1-AC-01
    description: >-
      futuris Agent row exists
    given: >-
      Oracle ADB is accessible read-only on Oracle Server 1:8002
    when: >-
      the Agent rows are queried
    then: >-
      the futuris row must exist.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if it is absent.
  - ac_id: TASK-MEM-005-R3-CERTIFY-R1-AC-02
    description: >-
      sentinel Agent row exists
    given: >-
      the same query
    when: >-
      the sentinel row is checked
    then: >-
      it must exist.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if it is absent.
  - ac_id: TASK-MEM-005-R3-CERTIFY-R1-AC-03
    description: >-
      cortex Agent row exists
    given: >-
      the same query
    when: >-
      the cortex row is checked
    then: >-
      it must exist.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if it is absent.
  - ac_id: TASK-MEM-005-R3-CERTIFY-R1-AC-04
    description: >-
      Read-only: no write, seeding or code change
    given: >-
      this is a read-only certification
    when: >-
      the check is performed
    then: >-
      no write, seeding, or code change may occur.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if any write is performed.
  - ac_id: TASK-MEM-005-R3-CERTIFY-R1-AC-05
    description: >-
      ops_only CI exemption recorded explicitly
    given: >-
      the ops_only exemption
    when: >-
      the evidence is assembled
    then: >-
      the explicit ops_only CI exemption must be recorded with its justification (in the source design).
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if a fictitious CI run is invented or the exemption is unrecorded.

# Dependencies
dependencies:
  - description: >-
      Read-only Oracle ADB access on Oracle Server 1:8002; the three Agent row identities.
    owning_lane: MEMORA
dependency_status: >-
  Source-stated dependencies as listed.

# Evidence notes (source five-evidence-pieces text, including any explicit
# CI/merge exemptions for ops_only / ci_only members — recorded here, NOT as route values)
evidence_notes: >-
  OPS_ONLY EXEMPTIONS (source, recorded in evidence notes, NOT as invented route values): (1) merged_commit_sha — N/A — explicit ops_only exemption; this is a one-time DB seeding record, not a code merge. (2) ci_run_url — N/A — explicit ops_only CI exemption; no PR/CI by design; record the exemption with its justification — do not invent a CI run. (3) deploy_proof — attach the original seeding operation record, where available, and the Nov 17 probe record (403 -> 200). (4) live_behavioral_probe — read-only row-check evidence (query, three rows, timestamps). (5) independent_verdict — a named non-author verifier signs off.

# Live-proof route: 13 TASK-STANDARD-v1 keys. Only source-supported values are filled;
# every unsupported key is BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: >-
    TASK-MEM-005-R3-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: >-
    Oracle Server 1
  target_service: >-
    Oracle ADB via Memora on Oracle Server 1:8002
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    Read-only row check against Oracle ADB on Oracle Server 1:8002; assert the three Agent rows exist; record the ops_only exemption explicitly. (Executed and probed 403 -> 200 on Oracle Server 1, Nov 17, as stated in the pre-audit — to be reconciled, not trusted as proof.)
  verification_method: BLOCKED_SOURCE
  evidence_destination: BLOCKED_SOURCE
  safety_constraints: >-
    Read-only certification: no write, seeding, or code change may occur (source AC 4).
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

End of TASK-MEM-005-R3-CERTIFY-R1 record.
