Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation and independent verdict pending)
# The certify group was assessed 0/24 READY; this record is NOT READY and NOT claimable.
#
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 (v1.1) enum; value from the member's execution metadata in CERTIFY_DESIGNS.md.
# target_host: Oracle Server 1 — valid strict enum; value from the member's execution metadata (member-level governs over group labels).
# scoreboard_tier: P1_UNIVERSE — valid tier; value from the member's execution metadata.
# priority: BLOCKED_SOURCE — no P0-P3 priority is stated for this member in the source; not invented.

task_id: TASK-REL-013-CERTIFY-R1
legacy_id: TASK-REL-013
title: Oracle 23ai native vector search + /health readiness underpin three-section recall
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-REL-013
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
component: Memora three-section recall (Oracle 23ai native vector search, /health readiness)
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
  When Memora performs three-section recall on Oracle Server 1:8002, the system must produce recall underpinned by Oracle 23ai native vector search and /health readiness, satisfying the three-section recall assertion, without falling back to a non-vector or unhealthy path.
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE

# Sizing and execution
estimated_worker_hours: 2.5
size_band: S
sizing_rationale: >-
  S — 2–3 hours. Single-gap certification: CI URL + independent re-probe (source sizing text). Estimated hours recorded as the band midpoint; the source states the range only.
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
  - ac_id: TASK-REL-013-CERTIFY-R1-AC-01
    description: >-
      Three-section recall uses Oracle 23ai native vector search
    given: >-
      Memora is live on Oracle Server 1:8002
    when: >-
      a three-section recall is performed
    then: >-
      Oracle 23ai native vector search must be the mechanism used.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if recall uses a different mechanism or vector search is not exercised.
  - ac_id: TASK-REL-013-CERTIFY-R1-AC-02
    description: >-
      /health readiness
    given: >-
      /health is checked
    when: >-
      readiness is assessed
    then: >-
      /health must report ready.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if /health reports not-ready or is not checked live.
  - ac_id: TASK-REL-013-CERTIFY-R1-AC-03
    description: >-
      All three sections represented in recall results
    given: >-
      all three sections are queried
    when: >-
      recall results are returned
    then: >-
      all three sections must be represented.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if any section is missing or unrepresented.
  - ac_id: TASK-REL-013-CERTIFY-R1-AC-04
    description: >-
      Certification evidence completeness (CI URL + independent verdict)
    given: >-
      the certification evidence is assembled
    when: >-
      the five evidence pieces are reviewed
    then: >-
      the CI run URL and independent verdict must be present as backfilled in the source design.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if either is missing or represented only by prose.

# Dependencies
dependencies:
  - description: >-
      Memora live on Oracle Server 1:8002; Oracle 23ai vector search; /health endpoint; merged SHA 3058b718 (to reconcile, not to trust as proof).
    owning_lane: MEMORA
dependency_status: >-
  Source-stated dependencies as listed; certification pending CI backfill, SHA reconciliation, live re-probe and independent verdict.

# Evidence notes (source five-evidence-pieces text, including any explicit
# CI/merge exemptions for ops_only / ci_only members — recorded here, NOT as route values)
evidence_notes: >-
  Five evidence pieces per source: (1) merged_commit_sha — 3058b718 as stated in the pre-audit; reconcile it to a full SHA in the repository history. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL from the evidence pack; prose-only is not a pass. (3) deploy_proof — deployment evidence that REL-013 is in live Memora on Oracle Server 1:8002 (Nov 14 deployment as stated). (4) live_behavioral_probe — live vector-search recall probe (three-section results, /health readiness). (5) independent_verdict — a named non-author verifier signs off; muse_ai self-report is insufficient.

# Live-proof route: 13 TASK-STANDARD-v1 keys. Only source-supported values are filled;
# every unsupported key is BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: >-
    TASK-REL-013-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: >-
    Oracle Server 1
  target_service: >-
    Memora on Oracle Server 1:8002
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    Live vector-search recall probe on Oracle Server 1:8002 asserting three-section recall; backfill the CI run URL.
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

End of TASK-REL-013-CERTIFY-R1 record.
