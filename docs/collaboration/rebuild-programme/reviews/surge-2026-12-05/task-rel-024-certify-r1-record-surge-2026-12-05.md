Surge filing 2026-12-05. Source: CERTIFY_DESIGNS.md (Batch 1c certify designs, ChatGPT lane, 2026-12-03). Design authored by the Dec-4 reviewer lanes; normalized to TASK-STANDARD-v1 shape by the surge preparer; substance not invented — gaps marked BLOCKED_SOURCE.

# Gate status: DRAFT — NOT READY (certification evidence reconciliation and independent verdict pending)
# The certify group was assessed 0/24 READY; this record is NOT READY and NOT claimable.
#
# STRICT ENUM CHECK
# task_class: live_service — valid TASK-STANDARD-v1 (v1.1) enum; value from the member's execution metadata in CERTIFY_DESIGNS.md.
# target_host: Oracle Server 1 — valid strict enum; value from the member's execution metadata (member-level governs over group labels).
# scoreboard_tier: P1_UNIVERSE — valid tier; value from the member's execution metadata.
# priority: BLOCKED_SOURCE — no P0-P3 priority is stated for this member in the source; not invented.

task_id: TASK-REL-024-CERTIFY-R1
legacy_id: TASK-REL-024
title: Hybrid RRF graph-boost damping governs three-section search ranking
task_class: live_service

# Identity and lineage
legacy_source_ids:
  - TASK-REL-024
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
component: Memora search ranking (search_service.py hybrid RRF graph-boost damping)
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
  CERTIFY — CI URL and independent verdict pending; deployment reference to reconcile (source Group 3 disposition).
original_claim: null
canonical_claim: >-
  When Memora ranks three-section search results on Oracle Server 1:8002, the system must apply hybrid RRF graph-boost damping in search_service.py so that the damping directly governs ranking, satisfying the ranking assertion, without ranking that ignores the damping.
scope_in: BLOCKED_SOURCE
scope_out: BLOCKED_SOURCE
expected_deliverables: BLOCKED_SOURCE

# Sizing and execution
estimated_worker_hours: 2.5
size_band: S
sizing_rationale: >-
  S — 2–3 hours. Single-gap certification (source sizing text). Estimated hours recorded as the band midpoint; the source states the range only.
implementation_approach: BLOCKED_SOURCE
affected_files_or_services: search_service.py (named in the source claim rule); Memora service on Oracle Server 1:8002
test_fixtures: BLOCKED_SOURCE
resource_requirements: BLOCKED_SOURCE
risk_level: BLOCKED_SOURCE
rollback_plan: BLOCKED_SOURCE

# Acceptance criteria — transcribed AS GIVEN in CERTIFY_DESIGNS.md.
# The source gives each AC as a single Given/When/Then/Fail sentence; sub-fields the
# source does not state separately (measurable_assertion) are marked BLOCKED_SOURCE.
acceptance_criteria:
  - ac_id: TASK-REL-024-CERTIFY-R1-AC-01
    description: >-
      Ranking reflects RRF graph-boost damping
    given: >-
      Memora is live on Oracle Server 1:8002
    when: >-
      a three-section search is performed
    then: >-
      the ranking must reflect the RRF graph-boost damping.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if ranking is unchanged when damping is varied or if damping is not exercised.
  - ac_id: TASK-REL-024-CERTIFY-R1-AC-02
    description: >-
      Damping in search_service.py is the governing mechanism
    given: >-
      search_service.py is the governing code
    when: >-
      ranking is checked
    then: >-
      the damping in that file must be the mechanism.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if ranking is governed by a different mechanism.
  - ac_id: TASK-REL-024-CERTIFY-R1-AC-03
    description: >-
      Deployment reference reconciled to a clickable URL
    given: >-
      the deployment reference workflow_dispatch deploy ID 43616544913 is cited without a URL
    when: >-
      the evidence is assembled
    then: >-
      that reference must be reconciled to a clickable URL or replaced by a re-run validate pair.
    measurable_assertion: BLOCKED_SOURCE
    evidence_to_capture:
      - merged_commit_sha
      - ci_run_url
      - deploy_proof
      - live_behavioral_probe
      - independent_verdict
    failure_condition: >-
      Fail if the ID is left as prose-only.
  - ac_id: TASK-REL-024-CERTIFY-R1-AC-04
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
      Memora live on Oracle Server 1:8002; search_service.py RRF damping; merged SHA b9a33fb8 (to reconcile); deploy ID 43616544913 (to reconcile).
    owning_lane: MEMORA
dependency_status: >-
  Source-stated dependencies as listed; deployment reference workflow_dispatch deploy ID 43616544913 cited without a URL, to be reconciled.

# Evidence notes (source five-evidence-pieces text, including any explicit
# CI/merge exemptions for ops_only / ci_only members — recorded here, NOT as route values)
evidence_notes: >-
  Five evidence pieces per source: (1) merged_commit_sha — b9a33fb8 as stated; reconcile to a full SHA. (2) ci_run_url — re-run the validate pair on current main and link the run, or attach the original CI run URL; reconcile deploy ID 43616544913 to a clickable URL. (3) deploy_proof — deployment evidence that REL-024 is in live Memora on Oracle Server 1:8002 (Nov 14). (4) live_behavioral_probe — live search-ranking probe showing damping governs ranking. (5) independent_verdict — a named non-author verifier signs off.

# Live-proof route: 13 TASK-STANDARD-v1 keys. Only source-supported values are filled;
# every unsupported key is BLOCKED_SOURCE.
live_proof_route:
  proof_route_id: >-
    TASK-REL-024-CERTIFY-R1
  proof_mode: BLOCKED_SOURCE
  target_server: >-
    Oracle Server 1
  target_service: >-
    Memora on Oracle Server 1:8002 (search_service.py)
  target_environment: BLOCKED_SOURCE
  entrypoint: BLOCKED_SOURCE
  trigger: BLOCKED_SOURCE
  input_fixture: BLOCKED_SOURCE
  expected_observable_result: >-
    Live search-ranking probe on Oracle Server 1:8002 asserting the RRF graph-boost damping governs ranking; backfill the CI run URL.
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

End of TASK-REL-024-CERTIFY-R1 record.
